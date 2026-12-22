# Loteria Lab — Estudo de Probabilidade com Dados Simulados

> Frequentes, recentes e atrasados acertam mais que o acaso?
> Testei com 15.000 sorteios simulados, sem vazamento de futuro.
> **Resposta curta: não.**

![Gráfico: média de acertos por método contra o esperado por acaso](resultados/grafico.svg)

Projeto educacional de probabilidade e ciência de dados dirigido por
**Willyam José da Silva**, diretor autodidata de Anaurilândia/MS, que
constrói projetos com assistentes de IA, testa no aparelho real e decide
os próximos passos. Este repositório é a versão de portfólio do estudo:
somente urnas abstratas simuladas — nenhum dado real, nenhum sorteio
real monitorado, nenhum palpite para aposta.

## O que este projeto demonstra

- **Desenho de experimento honesto:** controle aleatório e escolha fixa
  rodando nas mesmas condições que os métodos testados.
- **Walk-forward sem vazamento de futuro:** cada método escolhe usando
  só o histórico anterior; o sorteio é pontuado; só depois ele entra
  nas estatísticas. É o erro mais comum em backtest — e o mais fácil
  de cometer sem perceber.
- **Estatística com referência teórica:** esperado por acaso `k²/N`,
  variância hipergeométrica, escore z e intervalo de confiança de 95%.
- **Testes múltiplos na prática:** repetir o experimento com 100
  sementes mostra que |z| > 2 aparece ~5 vezes em 100 por método,
  mesmo sem nenhum efeito real.
- **Auditoria do próprio código:** a auditoria do projeto original
  encontrou viés de desempate pelo menor número, que congelava a
  escolha dos frequentes. Aqui o desempate é aleatório e semeado.
- **Reprodutibilidade:** mesma semente, mesmo resultado; só biblioteca
  padrão do Python, sem internet e sem dependências.

## A pergunta e o método

Três urnas abstratas (sortear k números de N, sem reposição):
**6 de 36**, **5 de 28** e **8 de 24** — propositalmente diferentes de
qualquer jogo real. Em cada uma, 5.000 sorteios avaliados após 500 de
aquecimento, com cinco estratégias escolhendo a cada sorteio:

| Método | Como escolhe |
|---|---|
| `aleatorio` | sorteio puro (controle) |
| `frequentes` | os que mais saíram em todo o histórico |
| `recentes` | os que mais saíram nos últimos 100 sorteios |
| `atrasados` | os que estão há mais tempo sem sair |
| `fixo` | sempre os mesmos primeiros números (controle) |

## Resultado

| Urna | Esperado por acaso | Frequentes | Recentes | Atrasados | Aleatório | Fixo |
|---|---|---|---|---|---|---|
| A (6 de 36) | 1,000 | 1,005 | 1,005 | 0,999 | 0,999 | 1,004 |
| B (5 de 28) | 0,893 | 0,889 | 0,909 | 0,892 | 0,903 | 0,901 |
| C (8 de 24) | 2,667 | 2,657 | 2,661 | 2,660 | 2,646 | 2,661 |

Nenhum método se separa do acaso (|z| máximo 1,48, dentro do ruído).
Na repetição com 100 sementes, |z| > 2 apareceu de 2 a 7 vezes por
método — compatível com os ~5 esperados por puro acaso. E numa urna
honesta as frequências já parecem desiguais: em 5.000 sorteios o
número mais frequente saiu 893 vezes e o menos frequente 774, com
esperado de 833,3 por número. Desigualdade aparente é o comportamento
normal do acaso, não sinal de padrão explorável.

**Conclusão:** frequentes, recentes e atrasados descrevem o passado da
urna; não alteram a probabilidade do próximo sorteio, que continua
`k/N` para cada número — tenha ele saído ontem ou há meses. Isso é a
falácia do jogador vista por dentro, com números.

## Como rodar

Funciona em qualquer Python 3.9+, inclusive no Termux do Android:

```bash
python3 testes.py                 # 4 testes
python3 estudo_probabilidade.py   # gera resultados/ (txt, csv, json, svg)
python3 estudo_probabilidade.py --sorteios 20000 --semente 123
```

## Estrutura

```text
estudo_probabilidade.py   simulação, estatística, relatório e gráfico
testes.py                 fórmulas, validade, reprodutibilidade, sanidade
resultados/               RELATORIO.txt, resultados.csv/json, grafico.svg
docs/                     artigo educacional explicando o estudo
conteudo/                 roteiro de vídeo curto, carrossel e posts prontos
RESUMO_COPIAVEL.txt       resumo do estudo para a equipe do projeto
PUBLICACAO_GITHUB.md      ficha de publicação deste repositório
```

## Origem e limites

O projeto original tinha banco histórico validado, coleta oficial,
validadores e governança de conferência (auditoria de 21/12/2026,
original preservado). Esta versão reaproveita o método de teste e
corrige o viés de desempate, mas não reaproveita dados reais nem serve
para apostar. Probabilidade não vira previsão — e demonstrar isso com
rigor é exatamente o valor do projeto.

## Licença

MIT — veja [LICENSE](LICENSE).
