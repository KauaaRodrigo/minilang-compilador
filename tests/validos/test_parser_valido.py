# Esperado: a AST e a árvore concreta refletem precedência/associatividade da
# tabela §2.2; while e for geram os nós com todos os campos; o exemplo produz
# 12 linhas. Todos os casos devem PASSAR (entradas válidas).
import random
from pathlib import Path

import pytest

from src.ast_nodes import (Atribuicao, Bloco, For, If, LiteralBool, LiteralInt,
                           OperacaoBinaria, Print, Programa, Variavel, While)
from src.interpreter import Interpretador
from src.lexer import tokenize
from src.parser import (analisar, arvore_sintatica, compactar_cadeias,
                        formatar_arvore, parse)


@pytest.mark.parametrize("fonte, raiz, filho, lado", [
    ("1 + 2 * 3", "+", "*", "direita"),
    ("(1 + 2) * 3", "*", "+", "esquerda"),
    ("8 - 3 - 1", "-", "-", "esquerda"),
    ("1 < 2 == true", "==", "<", "esquerda"),
])
def test_agrupamento(fonte, raiz, filho, lado):
    comando = parse(f"print({fonte});").comandos[0]
    assert isinstance(comando, Print)
    expr = comando.expressao
    assert isinstance(expr, OperacaoBinaria)
    assert expr.operador == raiz
    assert getattr(expr, lado).operador == filho


def test_unario_recursivo():
    comando = parse("print(--3);").comandos[0]
    assert isinstance(comando, Print)
    expr = comando.expressao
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


# ---------------------------------------------------------------------------
# Item (c): while, for e demais comandos desde a fonte
# ---------------------------------------------------------------------------


def _op(e, op, d):
    return OperacaoBinaria(e, op, d)


def test_while_gera_condicao_e_corpo():
    programa = parse("while (x > 0) { print(x); x = x - 1; }")
    assert programa == Programa([
        While(_op(Variavel("x"), ">", LiteralInt(0)),
              Bloco([Print(Variavel("x")),
                     Atribuicao("x", _op(Variavel("x"), "-", LiteralInt(1)))]))
    ])


def test_for_preserva_as_tres_clausulas_em_ordem():
    laco = parse("for (i = 0; i < 10; i = i + 2) { print(i); }").comandos[0]
    assert isinstance(laco, For)
    assert laco.inicializacao == Atribuicao("i", LiteralInt(0))
    assert laco.condicao == _op(Variavel("i"), "<", LiteralInt(10))
    assert laco.atualizacao == Atribuicao("i", _op(Variavel("i"), "+", LiteralInt(2)))
    assert laco.corpo == Bloco([Print(Variavel("i"))])


def test_lacos_aninhados_e_corpo_vazio():
    programa = parse("for (i=0; i<2; i=i+1) { while (false) { } }")
    externo = programa.comandos[0]
    assert isinstance(externo, For)
    interno = externo.corpo.comandos[0]
    assert interno == While(LiteralBool(False), Bloco([]))


def test_if_com_e_sem_else():
    com, sem = parse("if (a) { x = 1; } else { x = 2; } if (b) { }").comandos
    assert isinstance(com, If) and com.bloco_else == Bloco([Atribuicao("x", LiteralInt(2))])
    assert isinstance(sem, If) and sem.bloco_else is None


def test_linhas_dos_comandos_sao_registradas():
    programa = parse("x = 1;\nwhile (x < 3) {\n  x = x + 1;\n}\nfor (i=0;i<1;i=i+1) {}")
    assert [c.linha for c in programa.comandos] == [1, 2, 5]


@pytest.mark.parametrize("fonte, esperado", [
    ("16 / 4 / 2", ["2"]),          # (16/4)/2, não 16/(4/2)=8
    ("10 - 4 - 3", ["3"]),          # (10-4)-3, não 10-(4-3)=9
    ("2 * 3 + 4 * 5", ["26"]),
    ("2 * (3 + 4) * 5", ["70"]),
    ("-2 * 3", ["-6"]),
    ("1 + 2 < 4", ["true"]),        # soma liga mais forte que <
    ("1 < 2 == 3 < 4", ["true"]),   # (1<2) == (3<4)
])
def test_precedencia_e_associatividade_pela_execucao(fonte, esperado):
    assert Interpretador().interpretar(parse(f"print({fonte});")) == esperado


def _expr_aleatoria(rng, profundidade):
    if profundidade == 0 or rng.random() < 0.25:
        return str(rng.randint(0, 9))
    escolha = rng.random()
    if escolha < 0.15:
        return "-" + _expr_aleatoria(rng, profundidade - 1)
    if escolha < 0.30:
        return "(" + _expr_aleatoria(rng, profundidade - 1) + ")"
    op = rng.choice(["+", "-", "*"])
    return f"{_expr_aleatoria(rng, profundidade - 1)} {op} {_expr_aleatoria(rng, profundidade - 1)}"


def test_precedencia_confere_com_referencia_em_500_expressoes():
    """Para + - * e menos unário, Python usa a mesma precedência e
    associatividade da tabela §2.2; logo os valores devem coincidir."""
    rng = random.Random(2026)
    for _ in range(500):
        fonte = _expr_aleatoria(rng, 5)
        obtido = Interpretador().interpretar(parse(f"print({fonte});"))
        assert obtido == [str(eval(fonte))], fonte


# ---------------------------------------------------------------------------
# Árvore sintática concreta
# ---------------------------------------------------------------------------
NAO_TERMINAIS = {"programa", "comando", "atribuicao", "impressao", "condicional",
                 "laco_while", "laco_for", "bloco", "expressao", "igualdade",
                 "relacional", "soma", "termo", "unario", "primario"}


def _rotulos(no):
    return [f.rotulo for f in no.filhos]


def _descer(no, *caminho):
    for rotulo in caminho:
        (no,) = [f for f in no.filhos if f.rotulo == rotulo]
    return no


def test_arvore_concreta_1_mais_2_vezes_3():
    soma = _descer(arvore_sintatica("1 + 2 * 3", "expressao"), "igualdade", "relacional", "soma")
    # soma -> termo "+" termo : o "+" fica no nível mais alto
    assert _rotulos(soma) == ["termo", "+", "termo"]
    assert soma.filhos[0].folhas() == ["1"]
    assert _rotulos(soma.filhos[2]) == ["unario", "*", "unario"]
    assert soma.filhos[2].folhas() == ["2", "*", "3"]


def test_arvore_concreta_parenteses_1_mais_2_vezes_3():
    soma = _descer(arvore_sintatica("(1 + 2) * 3", "expressao"), "igualdade", "relacional", "soma")
    # soma -> termo (um só): o "*" é que fica no nível mais alto
    assert _rotulos(soma) == ["termo"]
    termo = soma.filhos[0]
    assert _rotulos(termo) == ["unario", "*", "unario"]
    primario = _descer(termo.filhos[0], "primario")
    assert _rotulos(primario) == ["(", "expressao", ")"]
    assert primario.filhos[1].folhas() == ["1", "+", "2"]


def test_arvore_do_for_destaca_as_tres_clausulas():
    laco = _descer(arvore_sintatica("for (i = 0; i < 3; i = i + 1) { print(i); }"),
                   "comando", "laco_for")
    assert _rotulos(laco) == ["for", "(", "atribuicao", ";", "expressao", ";",
                              "atribuicao", ")", "bloco"]
    papeis = {f.papel: f.folhas() for f in laco.filhos if f.papel}
    assert papeis == {
        "inicialização": ["i", "=", "0"],
        "condição": ["i", "<", "3"],
        "atualização": ["i", "=", "i", "+", "1"],
        "corpo": ["{", "print", "(", "i", ")", ";", "}"],
    }


def test_arvore_do_while():
    laco = _descer(arvore_sintatica("while (x > 0) { x = x - 1; }"), "comando", "laco_while")
    assert _rotulos(laco) == ["while", "(", "expressao", ")", "bloco"]
    assert [f.papel for f in laco.filhos] == [None, None, "condição", None, "corpo"]


def test_fronteira_da_arvore_e_a_entrada():
    """Propriedade da derivação: lendo as folhas da esquerda para a direita
    obtém-se exatamente a sequência de tokens do programa."""
    arquivo = Path(__file__).resolve().parents[2] / "exemplos" / "programa_valido.ml"
    fonte = arquivo.read_text(encoding="utf-8")
    arvore = arvore_sintatica(fonte)
    assert arvore.folhas() == [t.lexema for t in tokenize(fonte)[:-1]]

    def internos(no):
        if not no.eh_terminal:
            yield no
            for f in no.filhos:
                yield from internos(f)

    assert {n.rotulo for n in internos(arvore)} <= NAO_TERMINAIS


def test_rastrear_nao_altera_a_ast():
    fonte = "x = 2 * (3 + 4); for (i=0;i<x;i=i+1) { print(-i); }"
    assert analisar(fonte, rastrear=True)[0] == parse(fonte)


def test_compactacao_e_formatacao():
    arvore = compactar_cadeias(arvore_sintatica("print(7);"))
    texto = formatar_arvore(arvore)
    assert "expressao ⇒⁺ primario" in texto
    assert "INT '7'" in texto


def test_simbolo_inicial_invalido():
    with pytest.raises(ValueError):
        analisar("1", "consumir")
