#!/usr/bin/env python3
"""
Loteria Lab — estudo de probabilidade com dados SIMULADOS.

Objetivo educacional: testar, sem vazamento de futuro (walk-forward),
se estratégias baseadas no passado (frequentes, recentes, atrasados)
superam o acaso num sorteio abstrato e uniforme de k números em N.

Não usa nenhum dado real, não consulta nenhum sorteio real e não gera
palpite para aposta. Os cenários são urnas abstratas (k de N).
Somente biblioteca padrão. Roda no Termux e em qualquer Python 3.9+.
"""
from __future__ import annotations

import argparse
import csv
import json
import math
import random
import statistics
from collections import Counter, deque
from pathlib import Path

METODOS = ("aleatorio", "frequentes", "recentes", "atrasados", "fixo")

# Urnas abstratas — propositalmente diferentes de qualquer jogo real.
CENARIOS = (
    {"nome": "Urna A (6 de 36)", "n": 36, "k": 6},
    {"nome": "Urna B (5 de 28)", "n": 28, "k": 5},
    {"nome": "Urna C (8 de 24)", "n": 24, "k": 8},
)


def esperado(n: int, k: int) -> float:
    """Acertos esperados por acaso: cada um dos k escolhidos acerta com p=k/n."""
    return k * k / n


def variancia(n: int, k: int) -> float:
    """Variância hipergeométrica dos acertos de uma escolha fixa."""
    p = k / n
    return k * p * (1 - p) * (n - k) / (n - 1)


def escolher(metodo, n, k, freq, recentes, ultimo, passo, rng):
    """Escolhe k números usando SOMENTE o histórico anterior ao sorteio.

    Desempate aleatório (semeado): a auditoria do projeto original achou
    viés de desempate pelo menor número, que congelava o palpite.
    """
    numeros = list(range(1, n + 1))
    if metodo == "aleatorio":
        return set(rng.sample(numeros, k))
    if metodo == "fixo":
        return set(range(1, k + 1))
    if metodo == "frequentes":
        chave = lambda x: freq[x]  # noqa: E731
    elif metodo == "recentes":
        chave = lambda x: recentes[x]  # noqa: E731
    elif metodo == "atrasados":
        # maior atraso = menor último passo em que saiu
        chave = lambda x: -ultimo.get(x, -10**9)  # noqa: E731
    else:
        raise ValueError(f"método desconhecido: {metodo}")
    # embaralha antes de ordenar: empate vira sorteio, não "menor número"
    rng.shuffle(numeros)
    numeros.sort(key=chave, reverse=True)
    return set(numeros[:k])


def rodar_cenario(n, k, aquecimento=500, avaliados=5000, janela=100, semente=42):
    """Walk-forward: pontua primeiro, só depois atualiza as estatísticas."""
    rng = random.Random(semente)
    freq = Counter()
    recentes = Counter()
    fila = deque(maxlen=janela)
    ultimo = {}
    passo = 0

    def registrar(sorteio):
        nonlocal passo
        freq.update(sorteio)
        if len(fila) == janela:
            recentes.subtract(fila[0])
        fila.append(sorteio)
        recentes.update(sorteio)
        for x in sorteio:
            ultimo[x] = passo
        passo += 1

    for _ in range(aquecimento):
        registrar(set(rng.sample(range(1, n + 1), k)))

    acertos = {m: [] for m in METODOS}
    for _ in range(avaliados):
        escolhas = {
            m: escolher(m, n, k, freq, recentes, ultimo, passo, rng)
            for m in METODOS
        }
        sorteio = set(rng.sample(range(1, n + 1), k))
        for m in METODOS:
            acertos[m].append(len(escolhas[m] & sorteio))
        registrar(sorteio)  # futuro só entra DEPOIS da pontuação

    esp, var = esperado(n, k), variancia(n, k)
    linhas = []
    for m in METODOS:
        dados = acertos[m]
        media = statistics.fmean(dados)
        erro = math.sqrt(var / len(dados))
        linhas.append({
            "metodo": m,
            "sorteios": len(dados),
            "media_acertos": round(media, 4),
            "esperado_acaso": round(esp, 4),
            "diferenca": round(media - esp, 4),
            "z": round((media - esp) / erro, 2),
            "ic95": [round(media - 1.96 * erro, 4), round(media + 1.96 * erro, 4)],
            "maximo": max(dados),
            "distribuicao": dict(sorted(Counter(dados).items())),
        })
    return linhas


def repeticoes(n, k, vezes=20, avaliados=2000, semente_base=1000):
    """Repete o experimento com sementes diferentes.

    Mostra o efeito de testes múltiplos: mesmo sem nenhum efeito real,
    de vez em quando algum método passa de |z| = 2 só por acaso.
    """
    zs = {m: [] for m in METODOS}
    for i in range(vezes):
        for linha in rodar_cenario(n, k, avaliados=avaliados,
                                   semente=semente_base + i):
            zs[linha["metodo"]].append(linha["z"])
    return {
        m: {
            "z_medio": round(statistics.fmean(v), 2),
            "vezes_abs_z_maior_2": sum(1 for z in v if abs(z) > 2),
            "de": vezes,
        }
        for m, v in zs.items()
    }


def qui_quadrado_frequencias(n, k, sorteios=5000, semente=7):
    """Frequências de uma urna honesta também parecem 'desiguais'.

    Compara o qui-quadrado observado com a distribuição do próprio
    qui-quadrado em simulações da mesma urna (percentil empírico).
    """
    def estatistica(rng):
        freq = Counter()
        for _ in range(sorteios):
            freq.update(rng.sample(range(1, n + 1), k))
        esp = sorteios * k / n
        return sum((freq[x] - esp) ** 2 / esp for x in range(1, n + 1)), freq

    rng = random.Random(semente)
    observado, freq = estatistica(rng)
    simulados = sorted(estatistica(random.Random(50_000 + i))[0]
                       for i in range(200))
    percentil = 100 * sum(1 for s in simulados if s <= observado) / len(simulados)
    mais = max(freq, key=freq.get)
    menos = min(freq, key=freq.get)
    return {
        "sorteios": sorteios,
        "esperado_por_numero": round(sorteios * k / n, 1),
        "mais_frequente": {"numero": mais, "vezes": freq[mais]},
        "menos_frequente": {"numero": menos, "vezes": freq[menos]},
        "qui_quadrado": round(observado, 1),
        "graus_liberdade": n - 1,
        "percentil_entre_urnas_honestas": round(percentil, 1),
    }


def grafico_svg(resultados, caminho):
    """Gráfico simples: média de acertos por método x esperado por acaso."""
    largura, altura = 880, 590
    partes = [
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{largura}" '
        f'height="{altura}" font-family="sans-serif">',
        f'<rect width="{largura}" height="{altura}" fill="#101418"/>',
        '<text x="24" y="34" fill="#f2f2f2" font-size="19" '
        'font-weight="bold">Média de acertos por método (dados simulados)</text>',
        '<text x="24" y="56" fill="#b8c0c8" font-size="13">'
        'Linha tracejada = esperado por puro acaso. Barra encostando nela '
        '= método sem vantagem.</text>',
    ]
    y = 92
    for cenario in resultados["cenarios"]:
        esp = cenario["linhas"][0]["esperado_acaso"]
        escala = 520 / max(esp * 1.6, 1)
        partes.append(
            f'<text x="24" y="{y}" fill="#f2f2f2" font-size="15" '
            f'font-weight="bold">{cenario["nome"]} — esperado {esp:.2f}</text>')
        y += 8
        x0 = 210
        x_esp = x0 + esp * escala
        for linha in cenario["linhas"]:
            y += 24
            w = linha["media_acertos"] * escala
            partes.append(
                f'<text x="24" y="{y + 4}" fill="#d7dde3" font-size="13">'
                f'{linha["metodo"]}</text>')
            partes.append(
                f'<rect x="{x0}" y="{y - 10}" width="{w:.1f}" height="15" '
                f'rx="3" fill="#7c5cff"/>')
            partes.append(
                f'<text x="{x0 + w + 8:.1f}" y="{y + 4}" fill="#d7dde3" '
                f'font-size="13">{linha["media_acertos"]:.3f} '
                f'(z={linha["z"]:+.2f})</text>')
        partes.append(
            f'<line x1="{x_esp:.1f}" y1="{y - 5 * 24 + 14}" x2="{x_esp:.1f}" '
            f'y2="{y + 10}" stroke="#ffd166" stroke-width="2" '
            'stroke-dasharray="5 4"/>')
        y += 34
    partes.append("</svg>")
    Path(caminho).write_text("\n".join(partes), encoding="utf-8")


def relatorio_texto(resultados):
    L = []
    L.append("LOTERIA LAB — ESTUDO DE PROBABILIDADE (DADOS SIMULADOS)")
    L.append("Urnas abstratas, nenhum dado real, nenhum palpite para aposta.")
    L.append("")
    for cenario in resultados["cenarios"]:
        L.append(f"== {cenario['nome']} ==")
        for linha in cenario["linhas"]:
            L.append(
                f"  {linha['metodo']:11s} média {linha['media_acertos']:.3f} | "
                f"acaso {linha['esperado_acaso']:.3f} | "
                f"diferença {linha['diferenca']:+.3f} | z={linha['z']:+.2f} | "
                f"máx {linha['maximo']}")
        L.append("")
    rep = resultados["repeticoes"]
    L.append(f"== Repetição do experimento ({rep['vezes']} sementes, "
             f"{rep['cenario']}) ==")
    for metodo, dados in rep["por_metodo"].items():
        L.append(f"  {metodo:11s} z médio {dados['z_medio']:+.2f} | "
                 f"|z|>2 em {dados['vezes_abs_z_maior_2']} de {dados['de']} "
                 "repetições (esperado por acaso: ~5 em 100 por método)")
    L.append("")
    q = resultados["frequencias"]
    L.append("== Frequências numa urna honesta ==")
    L.append(f"  {q['sorteios']} sorteios simulados; esperado por número: "
             f"{q['esperado_por_numero']}")
    L.append(f"  mais frequente: nº {q['mais_frequente']['numero']} "
             f"({q['mais_frequente']['vezes']}x) | menos frequente: "
             f"nº {q['menos_frequente']['numero']} "
             f"({q['menos_frequente']['vezes']}x)")
    L.append(f"  qui-quadrado {q['qui_quadrado']} (gl={q['graus_liberdade']}), "
             f"percentil {q['percentil_entre_urnas_honestas']} entre urnas "
             "honestas simuladas — desigualdade aparente é normal.")
    L.append("")
    L.append("LEITURA HONESTA")
    L.append("- Frequentes, recentes e atrasados descrevem o passado da urna;")
    L.append("  não mudam a probabilidade do próximo sorteio, que continua")
    L.append("  k/N para cada número, tenha ele saído ontem ou há meses.")
    L.append("- |z| abaixo de ~2 é ruído. Com vários métodos e cenários,")
    L.append("  algum |z|>2 aparece por acaso (testes múltiplos).")
    L.append("- O valor do projeto é o método: dados validados, teste sem")
    L.append("  vazamento de futuro, controle aleatório e conclusão honesta.")
    return "\n".join(L) + "\n"


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--sorteios", type=int, default=5000,
                        help="sorteios avaliados por cenário (padrão 5000)")
    parser.add_argument("--semente", type=int, default=42)
    parser.add_argument("--saida", default="resultados",
                        help="pasta de saída (padrão: resultados/)")
    args = parser.parse_args()

    resultados = {"cenarios": []}
    for i, cenario in enumerate(CENARIOS):
        linhas = rodar_cenario(cenario["n"], cenario["k"],
                               avaliados=args.sorteios,
                               semente=args.semente + i)
        resultados["cenarios"].append({**cenario, "linhas": linhas})

    resultados["repeticoes"] = {
        "cenario": CENARIOS[0]["nome"],
        "vezes": 100,
        "por_metodo": repeticoes(CENARIOS[0]["n"], CENARIOS[0]["k"], vezes=100, avaliados=1000),
    }
    resultados["frequencias"] = qui_quadrado_frequencias(
        CENARIOS[0]["n"], CENARIOS[0]["k"])

    saida = Path(args.saida)
    saida.mkdir(parents=True, exist_ok=True)
    (saida / "resultados.json").write_text(
        json.dumps(resultados, ensure_ascii=False, indent=2), encoding="utf-8")
    with open(saida / "resultados.csv", "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow(["cenario", "metodo", "sorteios", "media_acertos",
                    "esperado_acaso", "diferenca", "z", "maximo"])
        for cenario in resultados["cenarios"]:
            for linha in cenario["linhas"]:
                w.writerow([cenario["nome"], linha["metodo"],
                            linha["sorteios"], linha["media_acertos"],
                            linha["esperado_acaso"], linha["diferenca"],
                            linha["z"], linha["maximo"]])
    texto = relatorio_texto(resultados)
    (saida / "RELATORIO.txt").write_text(texto, encoding="utf-8")
    grafico_svg(resultados, saida / "grafico.svg")
    print(texto)


if __name__ == "__main__":
    main()
