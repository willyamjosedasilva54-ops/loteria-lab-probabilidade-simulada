#!/usr/bin/env python3
"""Gera capa de portfólio e artes do carrossel educacional (PNG).

Requer Pillow apenas para gerar as artes; o estudo em si não precisa.
Uso: python3 conteudo/gerar_artes.py
"""
from pathlib import Path
import textwrap

from PIL import Image, ImageDraw, ImageFont

BASE = Path(__file__).resolve().parent
ARTES = BASE / "artes"
FONTE_B = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"
FONTE = "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"
FUNDO = (16, 20, 24)
ROXO = (124, 92, 255)
AMARELO = (255, 209, 102)
BRANCO = (242, 242, 242)
CINZA = (184, 192, 200)


def fonte(tamanho, negrito=False):
    return ImageFont.truetype(FONTE_B if negrito else FONTE, tamanho)


def bolas(d, x, y, raio, numeros):
    for i, n in enumerate(numeros):
        cx = x + i * (raio * 2 + 18)
        cor = ROXO if i % 2 == 0 else AMARELO
        d.ellipse([cx - raio, y - raio, cx + raio, y + raio], fill=cor)
        texto = str(n)
        f = fonte(int(raio * 0.9), True)
        caixa = d.textbbox((0, 0), texto, font=f)
        d.text((cx - (caixa[2] - caixa[0]) / 2, y - (caixa[3] - caixa[1]) / 2 - 2),
               texto, font=f, fill=(16, 20, 24))


def texto_quebrado(d, x, y, texto, f, cor, largura_chars, espacamento=14):
    for linha in textwrap.wrap(texto, largura_chars):
        d.text((x, y), linha, font=f, fill=cor)
        y += f.size + espacamento
    return y


def capa():
    img = Image.new("RGB", (1280, 640), FUNDO)
    d = ImageDraw.Draw(img)
    d.rectangle([0, 0, 1280, 14], fill=ROXO)
    bolas(d, 110, 110, 42, ['k', 'N', '%', 'z', '?'])
    d.text((64, 190), "Loteria Lab", font=fonte(84, True), fill=BRANCO)
    d.text((64, 292), "Estudo de probabilidade com dados simulados",
           font=fonte(40, True), fill=AMARELO)
    texto_quebrado(d, 64, 368,
                   "Frequentes, recentes e atrasados contra o puro acaso: "
                   "15.000 sorteios, sem vazamento de futuro, código aberto.",
                   fonte(32), CINZA, 52)
    d.text((64, 548), "Willyam José da Silva · diretor autodidata",
           font=fonte(28), fill=CINZA)
    img.save(ARTES / "capa_portfolio.png")


TELAS = [
    ("Número atrasado\nestá \"para sair\"?",
     "Testei 15.000 sorteios simulados. A resposta incomoda."),
    ("O teste",
     "Urnas abstratas (6 de 36, 5 de 28, 8 de 24) e cinco estratégias "
     "escolhendo antes de cada sorteio: frequentes, recentes, atrasados, "
     "aleatório e fixo. Sem olhar o futuro. Sem trapaça."),
    ("O esperado",
     "A matemática promete antes da simulação: acertos esperados = k²/N. "
     "Na urna 6 de 36, o esperado é exatamente 1,000 acerto por sorteio, "
     "para qualquer estratégia."),
    ("O resultado",
     "Frequentes 1,005 · Recentes 1,005 · Atrasados 0,999 · "
     "Aleatório 0,999 · Fixo 1,004. Todo mundo colado no acaso. "
     "Nenhum método se separou."),
    ("A armadilha",
     "Repetindo com 100 sementes, o \"sinal de vitória\" aparece umas 5 "
     "vezes em 100 por método, só por acaso. Quem vende método mostra a "
     "janela que funcionou e esconde as outras 95."),
    ("A lição",
     "A urna não tem memória e não te deve nada. Número atrasado não "
     "está para sair; número quente não está quente. Isso é a falácia "
     "do jogador. Código aberto para reproduzir."),
]


def carrossel():
    for i, (titulo, corpo) in enumerate(TELAS, 1):
        img = Image.new("RGB", (1080, 1350), FUNDO)
        d = ImageDraw.Draw(img)
        d.rectangle([0, 0, 1080, 16], fill=ROXO if i % 2 else AMARELO)
        bolas(d, 120, 130, 38, [i, 'k', 'N'])
        y = 250
        for linha in titulo.split("\n"):
            d.text((72, y), linha, font=fonte(76, True), fill=BRANCO)
            y += 96
        texto_quebrado(d, 72, y + 36, corpo, fonte(44), CINZA, 30, 20)
        # barras encostando na linha do acaso (motivo visual do estudo)
        base_y, linha_y = 1130, 940
        for j, h in enumerate([185, 190, 182, 186, 188]):
            x = 120 + j * 170
            d.rounded_rectangle([x, base_y - h, x + 96, base_y], radius=10,
                                fill=ROXO if j % 2 == 0 else AMARELO)
        for x in range(90, 990, 36):
            d.line([x, linha_y, x + 20, linha_y], fill=AMARELO, width=4)
        d.text((72, 1240), f"Loteria Lab · probabilidade simulada · {i}/6",
               font=fonte(30), fill=CINZA)
        img.save(ARTES / f"carrossel_{i:02d}.png")


if __name__ == "__main__":
    ARTES.mkdir(parents=True, exist_ok=True)
    capa()
    carrossel()
    print("artes geradas em", ARTES)
