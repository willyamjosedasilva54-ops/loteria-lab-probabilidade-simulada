#!/usr/bin/env python3
"""Testes do estudo simulado. Rodar: python3 testes.py"""
import math
import random
from collections import Counter

from estudo_probabilidade import (
    METODOS, escolher, esperado, rodar_cenario, variancia,
)


def teste_formulas():
    assert esperado(36, 6) == 1.0
    assert math.isclose(esperado(24, 8), 64 / 24)
    # variância hipergeométrica conhecida: n=36,k=6
    assert math.isclose(variancia(36, 6), 6 * (1 / 6) * (5 / 6) * 30 / 35)


def teste_escolha_valida():
    rng = random.Random(1)
    freq, recentes, ultimo = Counter(), Counter(), {}
    for metodo in METODOS:
        escolha = escolher(metodo, 36, 6, freq, recentes, ultimo, 0, rng)
        assert len(escolha) == 6, metodo
        assert all(1 <= x <= 36 for x in escolha), metodo


def teste_sem_vazamento_e_reprodutivel():
    a = rodar_cenario(36, 6, aquecimento=100, avaliados=300, semente=99)
    b = rodar_cenario(36, 6, aquecimento=100, avaliados=300, semente=99)
    assert a == b  # mesma semente, mesmo resultado
    for linha in a:
        assert linha["sorteios"] == 300
        assert sum(linha["distribuicao"].values()) == 300
        assert 0 <= linha["maximo"] <= 6


def teste_media_perto_do_acaso():
    # Com 5000 sorteios, nenhum método deve fugir muito do esperado.
    for linha in rodar_cenario(36, 6, avaliados=5000, semente=42):
        assert abs(linha["z"]) < 3.5, linha


if __name__ == "__main__":
    teste_formulas()
    teste_escolha_valida()
    teste_sem_vazamento_e_reprodutivel()
    teste_media_perto_do_acaso()
    print("OK — 4 testes passaram")
