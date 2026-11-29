# Esperado: LexError no modo estrito e diagnósticos acumulados no modo de recuperação.
"""Testes do lexer com entradas INVÁLIDAS.

Resultado esperado: cada entrada abaixo levanta LexError com a mensagem
indicada (e a posição de início do lexema inválido). Todos os testes passam.
"""
import pytest

from src.lexer import LexError, Lexer, tokenize


def erro(fonte):
    with pytest.raises(LexError) as e:
        tokenize(fonte)
    return e.value


def test_caractere_invalido_arroba():
    e = erro("y = 3 @ x;")
    assert str(e) == "Erro léxico na linha 1, coluna 7: caractere inválido '@'"
    assert (e.linha, e.coluna) == (1, 7)


@pytest.mark.parametrize("c", list("#$%&?^~|\\\"'`.,:[]"))
def test_outros_caracteres_fora_do_alfabeto(c):
    assert "caractere inválido" in erro(f"x = 1 {c} 2;").mensagem


def test_numero_seguido_de_letra_1x():
    e = erro("1x")
    assert str(e) == ("Erro léxico na linha 1, coluna 1: número malformado '1x' "
                      "(identificador não pode começar com dígito)")
    assert (e.linha, e.coluna) == (1, 1)


def test_numero_malformado_maior():
    assert "número malformado '123abc9'" in erro("a = 123abc9;").mensagem


def test_comentario_de_bloco_nao_fechado():
    e = erro("x = 1;\n/* comentário sem fim\n y = 2;")
    assert str(e) == "Erro léxico na linha 2, coluna 1: comentário de bloco não fechado (esperado '*/')"
    assert (e.linha, e.coluna) == (2, 1)       # posição do '/*'


def test_comentario_de_bloco_fechado_pela_metade():
    assert "não fechado" in erro("/* abre e termina com * ").mensagem
    assert "não fechado" in erro("/*").mensagem
    assert "não fechado" in erro("/*/").mensagem   # '/*/' NÃO fecha o comentário


def test_exclamacao_isolada():
    assert "'!' isolado" in erro("x = !y;").mensagem


def test_erro_em_laco_for():
    assert "número malformado" in erro("for (i = 0; i < 10x; i = i + 1) { }").mensagem


def test_modo_recuperacao_coleta_varios_erros_e_continua():
    lx = Lexer("a = 1 @ 2;\nb = 3x;\nc = !d;")
    toks = lx.tokenize(recuperar=True)
    assert [e.coluna for e in lx.erros] == [7, 5, 5]
    assert [e.linha for e in lx.erros] == [1, 2, 3]
    # os tokens válidos ao redor dos erros foram preservados
    assert toks[0].lexema == "a" and toks[-1].tipo == "EOF"
