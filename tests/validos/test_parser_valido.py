# Esperado: a árvore reflete os agrupamentos e o exemplo produz 12 linhas.
from pathlib import Path

import pytest

from src.ast_nodes import LiteralInt, OperacaoBinaria
from src.interpreter import Interpretador
from src.parser import parse


@pytest.mark.parametrize("fonte, raiz, filho, lado", [
    ("1 + 2 * 3", "+", "*", "direita"),
    ("(1 + 2) * 3", "*", "+", "esquerda"),
    ("8 - 3 - 1", "-", "-", "esquerda"),
    ("1 < 2 == true", "==", "<", "esquerda"),
])
def test_agrupamento(fonte, raiz, filho, lado):
    expr = parse(f"print({fonte});").comandos[0].expressao
    assert isinstance(expr, OperacaoBinaria)
    assert expr.operador == raiz
    assert getattr(expr, lado).operador == filho


def test_unario_recursivo():
    expr = parse("print(--3);").comandos[0].expressao
    zero = LiteralInt(0)
    assert expr == OperacaoBinaria(zero, "-", OperacaoBinaria(zero, "-", LiteralInt(3)))


@pytest.mark.parametrize("fonte, esperado", [
    ("", []),
    ("{ ok = true; } if (ok) { print(false); }", ["false"]),
    ("print(-7 / 2);", ["-3"]),
])
def test_programas(fonte, esperado):
    assert Interpretador().interpretar(parse(fonte)) == esperado


def test_programa_do_video():
    arquivo = Path(__file__).resolve().parents[2] / "exemplos" / "programa_valido.ml"
    maquina = Interpretador()
    assert maquina.interpretar(parse(arquivo.read_text(encoding="utf-8"))) == [
        "30", "10", "9", "8", "7", "6", "5", "4", "3", "2", "1", "0"
    ]
    assert maquina.tabela.estado() == {"x": 0, "y": 30, "i": 5, "soma": 10}
