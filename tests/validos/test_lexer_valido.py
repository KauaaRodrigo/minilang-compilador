"""Testes do lexer com entradas VÁLIDAS (e de borda).

Resultado esperado: todos passam (pytest tests/validos/test_lexer_valido.py).
"""
import random
import re

import pytest

from src.lexer import PALAVRAS_RESERVADAS, tokenize


def tipos(fonte):
    return [t.tipo for t in tokenize(fonte)]


def test_vazio_so_eof():
    assert tipos("") == ["EOF"]
    assert tipos("   \n\t ") == ["EOF"]


def test_atribuicao_simples():
    assert tipos("x = 10;") == ["ID", "=", "INT", ";", "EOF"]


@pytest.mark.parametrize("palavra", sorted(PALAVRAS_RESERVADAS))
def test_palavras_reservadas(palavra):
    toks = tokenize(palavra)
    assert toks[0].tipo == palavra and toks[0].lexema == palavra


def test_while_e_for_sao_palavras_reservadas_e_nao_ids():
    assert tipos("while for") == ["while", "for", "EOF"]


def test_prefixo_de_palavra_reservada_e_identificador():
    # maior correspondência: 'whiles', 'format', 'if1' NÃO são palavras reservadas
    for lex in ["whiles", "format", "if1", "print_", "True", "_for"]:
        t = tokenize(lex)[0]
        assert (t.tipo, t.lexema) == ("ID", lex)


def test_operadores_de_dois_caracteres_maior_correspondencia():
    assert tipos("<= >= == !=") == ["<=", ">=", "==", "!=", "EOF"]
    assert tipos("< > = !=") == ["<", ">", "=", "!=", "EOF"]
    assert tipos("===") == ["==", "=", "EOF"]      # '==' e depois '='
    assert tipos("<==") == ["<=", "=", "EOF"]


def test_inteiros():
    t = tokenize("0 007 42 123456789")
    assert [x.lexema for x in t[:-1]] == ["0", "007", "42", "123456789"]
    assert all(x.tipo == "INT" for x in t[:-1])


def test_divisao_nao_e_comentario():
    assert tipos("8 / 4") == ["INT", "/", "INT", "EOF"]
    assert tipos("8/4") == ["INT", "/", "INT", "EOF"]


def test_comentario_de_linha_e_bloco_sao_ignorados():
    assert tipos("x = 1; // comentário @ # $ 1x\ny = 2;") == \
        ["ID", "=", "INT", ";", "ID", "=", "INT", ";", "EOF"]
    assert tipos("a /* @ ** / *\n multi */ b") == ["ID", "ID", "EOF"]
    assert tipos("/**/") == ["EOF"]
    assert tipos("/***/") == ["EOF"]
    assert tipos("// só comentário sem quebra no fim") == ["EOF"]


def test_posicoes_linha_coluna():
    t = tokenize("x = 1;\n  y")
    assert (t[0].linha, t[0].coluna) == (1, 1)
    y = t[4]
    assert (y.tipo, y.linha, y.coluna) == ("ID", 2, 3)


def test_laco_for_completo():
    src = "for (i = 0; i < 10; i = i + 1) { print(i); }"
    assert tipos(src) == ["for", "(", "ID", "=", "INT", ";", "ID", "<", "INT", ";",
                          "ID", "=", "ID", "+", "INT", ")", "{", "print", "(", "ID",
                          ")", ";", "}", "EOF"]


def test_laco_while_completo():
    src = "while (x > 0) { x = x - 1; }"
    assert tipos(src)[:3] == ["while", "(", "ID"]


def test_programa_valido_do_arquivo_de_exemplo():
    import pathlib
    p = pathlib.Path(__file__).parents[2] / "exemplos" / "programa_valido.ml"
    if p.exists():
        assert tipos(p.read_text(encoding="utf-8"))[-1] == "EOF"


# ---------------------------------------------------------------------------
# Equivalência com um lexer de REFERÊNCIA baseado em expressões regulares.
# Evidência empírica de que o AFD implementado reconhece exatamente os tokens
# definidos pelas ERs (a prova formal está no relatório, seção "Análise léxica").
# ---------------------------------------------------------------------------
ER_REF = re.compile(r"""
    (?P<WS>[ \t\r\n]+)
  | (?P<LC>//[^\n]*)
  | (?P<BC>/\*(?:[^*]|\*+[^*/])*\*+/)
  | (?P<BAD>/\*)
  | (?P<NUM>[0-9]+(?![A-Za-z_0-9]))
  | (?P<ID>[A-Za-z_][A-Za-z_0-9]*)
  | (?P<OP2><=|>=|==|!=)
  | (?P<OP1>[+\-*/<>=;(){}])
""", re.X)


def lexer_referencia(src):
    """Retorna (lista de (tipo, lexema), houve_erro)."""
    pos, out = 0, []
    while pos < len(src):
        m = ER_REF.match(src, pos)
        if not m:
            return out, True
        k, lex = m.lastgroup, m.group()
        if k == "BAD":          # '/*' sem '*/' correspondente: erro léxico
            return out, True
        if k == "NUM":
            out.append(("INT", lex))
        elif k == "ID":
            out.append((PALAVRAS_RESERVADAS.get(lex, "ID"), lex))
        elif k in ("OP1", "OP2"):
            out.append((lex, lex))
        pos = m.end()
    return out, False


def lexer_afd(src):
    from src.lexer import LexError
    try:
        return [(t.tipo, t.lexema) for t in tokenize(src)[:-1]], False
    except LexError:
        return None, True


def test_equivalencia_com_er_de_referencia_aleatoria():
    rnd = random.Random(2026)
    pedacos = ["x", "ab", "_i", "if", "else", "while", "for", "print", "true", "false",
               "0", "12", "7x", "+", "-", "*", "/", "<", ">", "=", "!", "==", "!=", "<=",
               ">=", ";", "(", ")", "{", "}", " ", "\n", "//", "/*", "*/", "@", "#", "1", "z9"]
    for _ in range(3000):
        src = "".join(rnd.choice(pedacos) for _ in range(rnd.randint(0, 12)))
        ref, ref_erro = lexer_referencia(src)
        # '!' isolado e '/*' não fechado são erros no AFD; no regex de referência
        # também não casam nenhum padrão -> mesmo veredito.
        obt, obt_erro = lexer_afd(src)
        assert ref_erro == obt_erro, repr(src)
        if not ref_erro:
            assert ref == obt, repr(src)
