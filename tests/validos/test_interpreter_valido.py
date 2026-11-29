from __future__ import annotations

import io
import sys
import unittest
from contextlib import redirect_stdout
from pathlib import Path

_RAIZ = Path(__file__).resolve().parents[2]
if str(_RAIZ) not in sys.path:
    sys.path.insert(0, str(_RAIZ))

from src.ast_nodes import (
    Atribuicao,
    Bloco,
    For,
    If,
    LiteralBool,
    LiteralInt,
    OperacaoBinaria,
    Print,
    Programa,
    Variavel,
    While,
)
from src.interpreter import Interpretador, TabelaSimbolos


class TestTabelaSimbolos(unittest.TestCase):
    """Testes unitários diretos da TabelaSimbolos."""

    def test_inserir_definir_buscar_atualizar(self) -> None:
        tabela = TabelaSimbolos()
        self.assertFalse(tabela.existe("x"))
        self.assertEqual(len(tabela), 0)

        tabela.inserir("x", 42)
        self.assertTrue(tabela.existe("x"))
        self.assertIn("x", tabela)
        self.assertEqual(tabela.buscar("x"), 42)
        self.assertEqual(tabela.tipo_de("x"), "int")

        tabela.definir("flag", True)
        self.assertEqual(tabela.buscar("flag"), True)
        self.assertEqual(tabela.tipo_de("flag"), "bool")

        # Reatribuição sobrescreve valor existente
        tabela.inserir("x", 99)
        self.assertEqual(tabela.buscar("x"), 99)
        self.assertEqual(tabela.estado(), {"x": 99, "flag": True})

        # Cópia retornada por estado() não deve mutar estado interno
        copia = tabela.estado()
        copia["x"] = -1
        self.assertEqual(tabela.buscar("x"), 99)

        tabela.limpar()
        self.assertEqual(len(tabela), 0)


class TestInterpretadorValido(unittest.TestCase):
    """Testes de execução válida para expressões, comandos e programas MiniLang."""

    def setUp(self) -> None:
        self.interp = Interpretador()

    def test_expressoes_aritmeticas_e_divisao_inteira(self) -> None:
        # 1 + 2 * 3 == 7 e (1 + 2) * 3 == 9
        expr1 = OperacaoBinaria(
            LiteralInt(1),
            "+",
            OperacaoBinaria(LiteralInt(2), "*", LiteralInt(3)),
        )
        expr2 = OperacaoBinaria(
            OperacaoBinaria(LiteralInt(1), "+", LiteralInt(2)),
            "*",
            LiteralInt(3),
        )
        neg_7 = OperacaoBinaria(LiteralInt(0), "-", LiteralInt(7))
        neg_2 = OperacaoBinaria(LiteralInt(0), "-", LiteralInt(2))
        prog = Programa((
            Print(expr1),
            Print(expr2),
            Print(OperacaoBinaria(LiteralInt(10), "-", LiteralInt(4))),
            Print(OperacaoBinaria(LiteralInt(7), "/", LiteralInt(2))),
            Print(OperacaoBinaria(neg_7, "/", LiteralInt(2))),
            Print(OperacaoBinaria(LiteralInt(7), "/", neg_2)),
            Print(OperacaoBinaria(neg_7, "/", neg_2)),
            Print(OperacaoBinaria(LiteralInt(0), "/", LiteralInt(5))),
        ))
        self.assertEqual(
            self.interp.interpretar(prog),
            ["7", "9", "6", "3", "-3", "-3", "3", "0"],
        )

    def test_operadores_relacionais_e_igualdade(self) -> None:
        prog = Programa((
            Print(OperacaoBinaria(LiteralInt(3), "<", LiteralInt(5))),
            Print(OperacaoBinaria(LiteralInt(5), ">", LiteralInt(3))),
            Print(OperacaoBinaria(LiteralInt(4), "<=", LiteralInt(4))),
            Print(OperacaoBinaria(LiteralInt(4), ">=", LiteralInt(5))),
            Print(OperacaoBinaria(LiteralInt(10), "==", LiteralInt(10))),
            Print(OperacaoBinaria(LiteralInt(10), "!=", LiteralInt(5))),
            Print(OperacaoBinaria(LiteralBool(True), "==", LiteralBool(True))),
            Print(OperacaoBinaria(LiteralBool(True), "!=", LiteralBool(False))),
        ))
        self.assertEqual(
            self.interp.interpretar(prog),
            ["true", "true", "true", "false", "true", "true", "true", "true"],
        )

    def test_atribuicao_bloco_e_escopo_global_unico(self) -> None:
        prog = Programa((
            Atribuicao("x", LiteralInt(10)),
            Bloco((
                Atribuicao("x", OperacaoBinaria(Variavel("x"), "+", LiteralInt(5))),
                Atribuicao("y", LiteralBool(False)),
            )),
            Print(Variavel("x")),
            Print(Variavel("y")),
        ))
        saida = self.interp.interpretar(prog)
        self.assertEqual(saida, ["15", "false"])
        self.assertEqual(self.interp.tabela.estado(), {"x": 15, "y": False})

    def test_if_com_e_sem_else(self) -> None:
        prog = Programa((
            Atribuicao("x", LiteralInt(5)),
            If(
                OperacaoBinaria(Variavel("x"), ">", LiteralInt(10)),
                Bloco((Print(LiteralInt(1)),)),
                None,
            ),
            If(
                OperacaoBinaria(Variavel("x"), "==", LiteralInt(5)),
                Bloco((Print(LiteralInt(2)),)),
                Bloco((Print(LiteralInt(3)),)),
            ),
            If(
                LiteralBool(False),
                Bloco((Print(LiteralInt(4)),)),
                Bloco((Print(LiteralInt(5)),)),
            ),
        ))
        self.assertEqual(self.interp.interpretar(prog), ["2", "5"])

    def test_while_zero_uma_e_varias_iteracoes(self) -> None:
        prog = Programa((
            Atribuicao("a", LiteralInt(0)),
            While(
                OperacaoBinaria(Variavel("a"), "<", LiteralInt(0)),
                Bloco((Print(LiteralInt(99)),)),
            ),
            Atribuicao("b", LiteralInt(0)),
            While(
                OperacaoBinaria(Variavel("b"), "<", LiteralInt(1)),
                Bloco((
                    Print(Variavel("b")),
                    Atribuicao("b", OperacaoBinaria(Variavel("b"), "+", LiteralInt(1))),
                )),
            ),
            Atribuicao("c", LiteralInt(3)),
            While(
                OperacaoBinaria(Variavel("c"), ">", LiteralInt(0)),
                Bloco((
                    Print(Variavel("c")),
                    Atribuicao("c", OperacaoBinaria(Variavel("c"), "-", LiteralInt(1))),
                )),
            ),
        ))
        self.assertEqual(self.interp.interpretar(prog), ["0", "3", "2", "1"])

    def test_for_zero_uma_e_varias_iteracoes_e_ordem_clausulas(self) -> None:
        prog = Programa((
            # 0 iterações: inicialização i = 10 ocorre mesmo sem entrar no corpo
            For(
                Atribuicao("i", LiteralInt(10)),
                OperacaoBinaria(Variavel("i"), "<", LiteralInt(5)),
                Atribuicao("i", OperacaoBinaria(Variavel("i"), "+", LiteralInt(1))),
                Bloco((Print(Variavel("i")),)),
            ),
            Print(Variavel("i")),
            # 1 iteração
            For(
                Atribuicao("j", LiteralInt(0)),
                OperacaoBinaria(Variavel("j"), "<", LiteralInt(1)),
                Atribuicao("j", OperacaoBinaria(Variavel("j"), "+", LiteralInt(1))),
                Bloco((Print(Variavel("j")),)),
            ),
            # N iterações (3 vezes)
            For(
                Atribuicao("k", LiteralInt(1)),
                OperacaoBinaria(Variavel("k"), "<=", LiteralInt(3)),
                Atribuicao("k", OperacaoBinaria(Variavel("k"), "+", LiteralInt(1))),
                Bloco((Print(Variavel("k")),)),
            ),
        ))
        self.assertEqual(self.interp.interpretar(prog), ["10", "0", "1", "2", "3"])
        self.assertEqual(self.interp.tabela.buscar("i"), 10)
        self.assertEqual(self.interp.tabela.buscar("j"), 1)
        self.assertEqual(self.interp.tabela.buscar("k"), 4)

    def test_lacos_aninhados_e_limite_exato_max_iteracoes(self) -> None:
        interp_exato = Interpretador(max_iteracoes=5)
        prog = Programa((
            Atribuicao("total", LiteralInt(0)),
            For(
                Atribuicao("i", LiteralInt(0)),
                OperacaoBinaria(Variavel("i"), "<", LiteralInt(5)),
                Atribuicao("i", OperacaoBinaria(Variavel("i"), "+", LiteralInt(1))),
                Bloco((
                    Atribuicao("j", LiteralInt(0)),
                    While(
                        OperacaoBinaria(Variavel("j"), "<", LiteralInt(2)),
                        Bloco((
                            Atribuicao(
                                "total",
                                OperacaoBinaria(Variavel("total"), "+", LiteralInt(1)),
                            ),
                            Atribuicao(
                                "j",
                                OperacaoBinaria(Variavel("j"), "+", LiteralInt(1)),
                            ),
                        )),
                    ),
                )),
            ),
        ))
        interp_exato.interpretar(prog)
        self.assertEqual(interp_exato.tabela.buscar("total"), 10)

        interp_zero = Interpretador(max_iteracoes=0)
        self.assertEqual(
            interp_zero.interpretar(
                Programa((While(LiteralBool(False), Bloco((Print(LiteralInt(1)),))),))
            ),
            [],
        )

    def test_programa_referencia_completo_com_while_e_for(self) -> None:
        # Equivale ao programa válido de referência (exemplos/programa_valido.ml)
        prog = Programa((
            Atribuicao("x", LiteralInt(10, linha=1), linha=1),
            Atribuicao(
                "y",
                OperacaoBinaria(
                    LiteralInt(2, linha=2),
                    "*",
                    OperacaoBinaria(Variavel("x", linha=2), "+", LiteralInt(5, linha=2), linha=2),
                    linha=2,
                ),
                linha=2,
            ),
            While(
                OperacaoBinaria(Variavel("x", linha=3), ">", LiteralInt(0, linha=3), linha=3),
                Bloco((
                    Print(Variavel("x", linha=4), linha=4),
                    Atribuicao(
                        "x",
                        OperacaoBinaria(Variavel("x", linha=5), "-", LiteralInt(1, linha=5), linha=5),
                        linha=5,
                    ),
                ), linha=3),
                linha=3,
            ),
            Atribuicao("soma", LiteralInt(0, linha=7), linha=7),
            For(
                Atribuicao("i", LiteralInt(0, linha=8), linha=8),
                OperacaoBinaria(Variavel("i", linha=8), "<", LiteralInt(5, linha=8), linha=8),
                Atribuicao(
                    "i",
                    OperacaoBinaria(Variavel("i", linha=8), "+", LiteralInt(1, linha=8), linha=8),
                    linha=8,
                ),
                Bloco((
                    Atribuicao(
                        "soma",
                        OperacaoBinaria(Variavel("soma", linha=9), "+", Variavel("i", linha=9), linha=9),
                        linha=9,
                    ),
                ), linha=8),
                linha=8,
            ),
            If(
                OperacaoBinaria(Variavel("soma", linha=11), ">", LiteralInt(20, linha=11), linha=11),
                Bloco((Print(Variavel("soma", linha=12), linha=12),), linha=11),
                Bloco((Print(LiteralInt(0, linha=14), linha=14),), linha=13),
                linha=11,
            ),
        ))
        saida = self.interp.interpretar(prog)
        self.assertEqual(saida, ["10", "9", "8", "7", "6", "5", "4", "3", "2", "1", "0"])
        self.assertEqual(
            self.interp.tabela.estado(),
            {"x": 0, "y": 30, "soma": 10, "i": 5},
        )

    def test_emitir_stdout_e_executar_incremental(self) -> None:
        interp_stdout = Interpretador(emitir_stdout=True)
        buffer = io.StringIO()
        with redirect_stdout(buffer):
            interp_stdout.executar(Atribuicao("a", LiteralInt(42)))
            interp_stdout.executar(Print(Variavel("a")))
            interp_stdout.executar(Print(LiteralBool(True)))
        self.assertEqual(interp_stdout.saida, ["42", "true"])
        self.assertEqual(buffer.getvalue().splitlines(), ["42", "true"])


if __name__ == "__main__":
    unittest.main()