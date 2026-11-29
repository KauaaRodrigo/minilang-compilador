# Esperado: toda entrada abaixo é REJEITADA pelo parser com ErroSintatico; a
# mensagem aponta a primeira expectativa violada (produção da EBNF) e o token
# encontrado com linha e coluna. Os exemplos léxico/semânticos do item (a) não
# são erros sintáticos: o parser deve rejeitar o léxico via LexError e ACEITAR
# os semânticos (a rejeição deles cabe ao interpretador).
from pathlib import Path

import pytest

from src.lexer import LexError
from src.parser import ErroSintatico, parse

RAIZ = Path(__file__).resolve().parents[2]


def _mensagem(esperado, encontrado, linha, coluna):
    return (f"Erro sintático na linha {linha}, coluna {coluna}: "
            f"esperado {esperado}, encontrado {encontrado!r}.")


@pytest.mark.parametrize("fonte, esperado, encontrado, linha, coluna", [
    # expressões
    ("x = (1 + ;", "expressão", ";", 1, 10),
    ("print((10 + 2);", "')'", ";", 1, 15),
    ("x = 1 + * 2;", "expressão", "*", 1, 9),
    ("x=1<2<3;", "';'", "<", 1, 6),                   # relacional não associativo
    ("x=true==true==true;", "';'", "==", 1, 13),      # igualdade não associativa
    ("a = b = 1;", "';'", "=", 1, 7),                 # atribuição não é expressão
    ("x = (y = 2);", "')'", "=", 1, 8),
    # comandos
    ("x = 1", "';'", "EOF", 1, 6),
    ("print x;", "'('", "ID", 1, 7),
    ("}", "comando", "}", 1, 1),
    ("else { }", "comando", "else", 1, 1),
    ("{ x = 1;", "'}'", "EOF", 1, 9),
    ("if (x) print(x);", "'{'", "print", 1, 8),       # chaves obrigatórias
    ("if (true) {} else if (false) {}", "'{'", "if", 1, 19),  # não há else-if
    # while mal formado
    ("while x > 0 { }", "'('", "ID", 1, 7),
    ("while (x > 0) x = x - 1;", "'{'", "ID", 1, 15),
    ("while (true) {\n", "'}'", "EOF", 2, 1),
    # for mal formado (três cláusulas obrigatórias)
    ("for (i = 0; i < 10) { print(i); }", "';'", ")", 1, 19),
    ("for (i=0; true; ) {}", "atribuição", ")", 1, 17),
    ("for (;true;i=1) {}", "atribuição", ";", 1, 6),
    ("for (i=0;;i=1) {}", "expressão", ";", 1, 10),
    ("for (;;) {}", "atribuição", ";", 1, 6),
    ("for (print(i); i < 3; i = i + 1) {}", "atribuição", "print", 1, 6),
    ("for (i = 0; i < 3; 5) {}", "atribuição", "INT", 1, 20),
    ("for (i = 0; i < 3; i = i + 1;) {}", "')'", ";", 1, 29),
    ("for (i = 0; i < 10; i = i + 1)", "'{'", "EOF", 1, 31),
])
def test_primeiro_erro(fonte, esperado, encontrado, linha, coluna):
    with pytest.raises(ErroSintatico) as erro:
        parse(fonte)
    assert str(erro.value) == _mensagem(esperado, encontrado, linha, coluna)


def test_programa_invalido_do_repositorio():
    fonte = (RAIZ / "exemplos" / "programa_invalido.ml").read_text(encoding="utf-8")
    with pytest.raises(ErroSintatico) as erro:
        parse(fonte)
    assert str(erro.value) == _mensagem("';'", ")", 6, 19)


# Exemplos 2, 4 e 5 de docs/gramatica.md §4: não cabem ao parser rejeitar.
def test_exemplo_lexico_nao_chega_ao_parser():
    with pytest.raises(LexError):
        parse("x = 10;\ny = 3 @ x;")


@pytest.mark.parametrize("fonte", [
    "x = 5;\nwhile (x) { x = x - 1; }",                   # S4: condição int
    "for (i = 0; j < 3; i = i + 1) { print(i); }",        # S1: j indefinida
    "print(10 / 0);",                                     # S5
    "print(true + 1);",                                   # S2
])
def test_exemplos_semanticos_sao_sintaticamente_validos(fonte):
    parse(fonte)  # não pode levantar: a gramática livre de contexto aceita


def test_aninhamento_excessivo_vira_erro_sintatico_e_nao_traceback():
    with pytest.raises(ErroSintatico, match="aninhamento menor"):
        parse("x = " + "(" * 500 + "1" + ")" * 500 + ";")
