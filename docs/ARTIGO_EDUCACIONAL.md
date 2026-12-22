# Número atrasado está "para sair"? Testei 15.000 sorteios simulados

*Um estudo de probabilidade com dados simulados — sem sorteio real,
sem palpite, sem promessa. Só método.*

Todo mundo já ouviu alguma versão destas frases:

- "Esse número está atrasado, já já ele sai."
- "Joga nos que mais saem, eles estão quentes."
- "Olha o padrão dos últimos sorteios."

Elas parecem fazer sentido porque nosso cérebro é uma máquina de achar
padrão. A pergunta é: elas sobrevivem a um teste honesto?

Eu dirijo projetos de tecnologia de forma autodidata, trabalhando com
assistentes de IA, e resolvi responder com código em vez de opinião.
Este artigo explica o estudo em linguagem simples. O código completo,
os dados e os testes estão neste repositório.

## A urna abstrata

Em vez de usar qualquer jogo real, criei urnas imaginárias: sortear
6 números de 36, 5 de 28 e 8 de 24, sem reposição, tudo com a mesma
chance. É o sorteio mais honesto possível — e é justamente por isso
que ele é um bom laboratório: se uma estratégia "funciona" aqui, onde
sabemos que não há truque nenhum, ela está medindo ruído.

Em cada urna rodei 5.000 sorteios avaliados. A cada sorteio, cinco
estratégias escolhiam seus números **antes** de a urna girar:

1. **Aleatório** — chute puro, o controle do experimento.
2. **Frequentes** — os números que mais saíram em todo o histórico.
3. **Recentes** — os que mais saíram nos últimos 100 sorteios.
4. **Atrasados** — os que estão há mais tempo sem sair.
5. **Fixo** — sempre os mesmos números, outro controle.

## A regra de ouro: nada de olhar o futuro

O erro mais comum nesse tipo de teste é deixar a estratégia enxergar,
sem querer, informação do sorteio que ela deveria prever. Chama-se
vazamento de futuro, e ele faz qualquer método parecer genial.

Aqui a ordem é rígida: a estratégia escolhe com o passado, o sorteio
acontece, pontuamos os acertos, e **só depois** esse sorteio entra
nas estatísticas. Em ciência de dados isso se chama walk-forward, e é
a diferença entre um teste de verdade e uma ilusão bem formatada.

Também corrigi um defeito que a auditoria do meu projeto original
tinha encontrado: quando dois números empatavam em frequência, o
código antigo escolhia sempre o menor, e a escolha congelava. Agora o
desempate é sorteado, com semente fixa para o estudo ser reproduzível.

## O que o acaso promete

Antes de simular, dá para calcular o esperado na ponta do lápis. Se a
urna sorteia k números de N, cada número escolhido acerta com chance
k/N. Com k escolhidos, o esperado é **k²/N** acertos por sorteio.

Na urna de 6 em 36: 36/36 = **1,000 acerto esperado**. Nem mais, nem
menos — para qualquer estratégia, se a urna for honesta.

## O resultado

| Urna | Esperado | Frequentes | Recentes | Atrasados | Aleatório | Fixo |
|---|---|---|---|---|---|---|
| 6 de 36 | 1,000 | 1,005 | 1,005 | 0,999 | 0,999 | 1,004 |
| 5 de 28 | 0,893 | 0,889 | 0,909 | 0,892 | 0,903 | 0,901 |
| 8 de 24 | 2,667 | 2,657 | 2,661 | 2,660 | 2,646 | 2,661 |

Olhe a coluna dos atrasados: 0,999, 0,892, 2,660. Colada no esperado.
Número atrasado não está "para sair": a urna não tem memória, não tem
dívida com ninguém. A chance de cada número continua k/N, tenha ele
saído ontem ou há três meses. Isso tem nome: **falácia do jogador**.

E os frequentes? Também colados. Número "quente" é só um número que
teve sorte no passado — o passado não esquenta a urna.

## "Mas eu vi um método funcionar!"

Provavelmente viu. Eu também vi — no meu próprio estudo. Repetindo o
experimento com 100 sementes diferentes, o sinal estatístico que
muita gente usaria para declarar vitória (|z| maior que 2) apareceu
de 2 a 7 vezes por método. O esperado por puro acaso é ~5 em 100.

Esse é o efeito dos **testes múltiplos**: se você testa métodos,
janelas e cenários suficientes, algum deles vai "funcionar" por
acaso. Quem vende método costuma mostrar só a janela que funcionou e
esconder as outras 95. Um teste honesto mostra todas.

O mesmo vale para as frequências: em 5.000 sorteios de uma urna
honesta, o número mais frequente saiu 893 vezes e o menos frequente
774, com esperado de 833,3. Uma tabela de frequências **sempre**
parece desigual — é assim que o acaso se parece de perto. Desigualdade
aparente não é padrão explorável; é ruído com boa apresentação.

## O que eu aprendi dirigindo este estudo

1. **Controle é tudo.** Sem o aleatório e o fixo rodando junto, qualquer
   número bonito vira "prova".
2. **Vazamento de futuro é silencioso.** Ele não aparece como erro;
   aparece como resultado bom demais.
3. **Auditar o próprio código paga.** O viés de desempate estava lá,
   congelando escolhas, e só apareceu porque procuramos.
4. **Conclusão honesta também é entrega.** "Não funciona, e aqui está a
   prova reproduzível" vale mais que um método mágico sem teste.

## Para reproduzir

```bash
python3 testes.py
python3 estudo_probabilidade.py
python3 estudo_probabilidade.py --sorteios 20000 --semente 123
```

Só biblioteca padrão do Python, roda até no Termux do celular, sem
internet. Troque a semente, aumente os sorteios, tente a sua própria
estratégia — o laboratório está aberto. Se um dia alguma estratégia
se separar do acaso de forma consistente, com controle e sem
vazamento, aí sim teremos uma descoberta. Até lá, a urna continua
sem memória — e a matemática continua de pé.

---

*Willyam José da Silva — diretor autodidata de projetos de tecnologia,
Anaurilândia/MS. Estudo educacional com dados simulados; não é
recomendação de aposta.*
