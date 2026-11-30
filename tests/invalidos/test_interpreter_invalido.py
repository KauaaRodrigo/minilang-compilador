# Esperado: ErroSemantico nas violações de tipos, nomes, divisão e laços, e em expressões profundas demais (sem traceback).
from __future__ import annotations

import sys
import unittest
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
from tests.invalidos.test_laco_infinito import InterpretadorVigiado
from src.interpreter import ErroSemantico, Interpretador


class TestInterpretadorInvalido(unittest.TestCase):
    """Testes de detecção de erros semânticos e proteção de laço infinito."""

    def setUp(self) -> None:
        self.interp = Interpretador(max_iteracoes=50)

    def test_variavel_nao_definida_em_expressao_print_e_condicao(self) -> None:
        prog_print = Programa((Print(Variavel("nao_existe", linha=4)),))
        with self.assertRaises(ErroSemantico) as ctx:
            self.interp.interpretar(prog_print)
        self.assertEqual(ctx.exception.linha, 4)
        self.assertIn("nao_existe", ctx.exception.mensagem)
        self.assertIn("linha 4", str(ctx.exception))

        prog_atrib = Programa((
            Atribuicao("x", OperacaoBinaria(Variavel("y", linha=2), "+", LiteralInt(1), linha=2), linha=2),
        ))
        with self.assertRaises(ErroSemantico) as ctx2:
            self.interp.interpretar(prog_atrib)
        self.assertEqual(ctx2.exception.linha, 2)
        self.assertIn("y", ctx2.exception.mensagem)

        prog_while = Programa((
            While(
                OperacaoBinaria(Variavel("z", linha=8), "<", LiteralInt(3), linha=8),
                Bloco((Print(LiteralInt(0)),)),
                linha=8,
            ),
        ))
        with self.assertRaises(ErroSemantico) as ctx3:
            self.interp.interpretar(prog_while)
        self.assertEqual(ctx3.exception.linha, 8)
        self.assertIn("z", ctx3.exception.mensagem)

    def test_variavel_de_controle_nao_definida_no_for(self) -> None:
        # for (i = 0; j < 5; i = i + 1) -> j não definida
        prog_cond = Programa((
            For(
                Atribuicao("i", LiteralInt(0), linha=3),
                OperacaoBinaria(Variavel("j", linha=3), "<", LiteralInt(5), linha=3),
                Atribuicao("i", OperacaoBinaria(Variavel("i"), "+", LiteralInt(1)), linha=3),
                Bloco((Print(Variavel("i")),), linha=3),
                linha=3,
            ),
        ))
        with self.assertRaises(ErroSemantico) as ctx:
            self.interp.interpretar(prog_cond)
        self.assertEqual(ctx.exception.linha, 3)
        self.assertIn("j", ctx.exception.mensagem)

        # for (i = 0; i < 2; i = k + 1) -> k não definida na atualização
        prog_atual = Programa((
            For(
                Atribuicao("i", LiteralInt(0), linha=6),
                OperacaoBinaria(Variavel("i"), "<", LiteralInt(2), linha=6),
                Atribuicao("i", OperacaoBinaria(Variavel("k", linha=6), "+", LiteralInt(1), linha=6), linha=6),
                Bloco((Print(Variavel("i")),), linha=6),
                linha=6,
            ),
        ))
        with self.assertRaises(ErroSemantico) as ctx2:
            self.interp.interpretar(prog_atual)
        self.assertEqual(ctx2.exception.linha, 6)
        self.assertIn("k", ctx2.exception.mensagem)

    def test_divisao_por_zero(self) -> None:
        prog_literal = Programa((
            Print(OperacaoBinaria(LiteralInt(10), "/", LiteralInt(0), linha=5), linha=5),
        ))
        with self.assertRaises(ErroSemantico) as ctx:
            self.interp.interpretar(prog_literal)
        self.assertEqual(ctx.exception.linha, 5)
        self.assertIn("zero", ctx.exception.mensagem.lower())

        # Divisor dinâmico avaliado para zero em tempo de execução
        prog_expr = Programa((
            Atribuicao("a", LiteralInt(7), linha=1),
            Atribuicao(
                "b",
                OperacaoBinaria(
                    LiteralInt(100),
                    "/",
                    OperacaoBinaria(Variavel("a"), "-", LiteralInt(7)),
                    linha=2,
                ),
                linha=2,
            ),
        ))
        with self.assertRaises(ErroSemantico) as ctx2:
            self.interp.interpretar(prog_expr)
        self.assertEqual(ctx2.exception.linha, 2)
        self.assertIn("zero", ctx2.exception.mensagem.lower())

    def test_tipo_incompativel_aritmetica_e_ordenacao(self) -> None:
        casos = [
            OperacaoBinaria(LiteralInt(1), "+", LiteralBool(True), linha=1),
            OperacaoBinaria(LiteralBool(False), "-", LiteralInt(2), linha=2),
            OperacaoBinaria(LiteralBool(True), "*", LiteralBool(False), linha=3),
            OperacaoBinaria(LiteralInt(10), "/", LiteralBool(True), linha=4),
            OperacaoBinaria(LiteralBool(False), "<", LiteralBool(True), linha=5),
            OperacaoBinaria(LiteralInt(1), "<=", LiteralBool(True), linha=6),
        ]
        for expr in casos:
            with self.subTest(operador=expr.operador, linha=expr.linha):
                with self.assertRaises(ErroSemantico) as ctx:
                    self.interp.interpretar(Programa((Print(expr),)))
                self.assertEqual(ctx.exception.linha, expr.linha)
                self.assertIn("Tipo incompatível", ctx.exception.mensagem)

    def test_tipo_incompativel_igualdade_heterogenea(self) -> None:
        # Bloqueia coerção implícita 1 == True / 0 != False do Python
        for op in ("==", "!="):
            with self.subTest(operador=op):
                prog = Programa((
                    Print(OperacaoBinaria(LiteralInt(1), op, LiteralBool(True), linha=7)),
                ))
                with self.assertRaises(ErroSemantico) as ctx:
                    self.interp.interpretar(prog)
                self.assertEqual(ctx.exception.linha, 7)
                self.assertIn("Tipo incompatível", ctx.exception.mensagem)

    def test_condicao_nao_booleana_if_while_for(self) -> None:
        prog_if = Programa((
            If(LiteralInt(1, linha=2), Bloco((Print(LiteralInt(0)),)), None, linha=2),
        ))
        with self.assertRaises(ErroSemantico) as ctx_if:
            self.interp.interpretar(prog_if)
        self.assertEqual(ctx_if.exception.linha, 2)

        prog_while = Programa((
            While(LiteralInt(0, linha=4), Bloco((Print(LiteralInt(0)),)), linha=4),
        ))
        with self.assertRaises(ErroSemantico) as ctx_while:
            self.interp.interpretar(prog_while)
        self.assertEqual(ctx_while.exception.linha, 4)

        prog_for = Programa((
            For(
                Atribuicao("i", LiteralInt(0), linha=6),
                OperacaoBinaria(Variavel("i", linha=6), "+", LiteralInt(1), linha=6),
                Atribuicao("i", OperacaoBinaria(Variavel("i"), "+", LiteralInt(1)), linha=6),
                Bloco((Print(Variavel("i")),), linha=6),
                linha=6,
            ),
        ))
        with self.assertRaises(ErroSemantico) as ctx_for:
            self.interp.interpretar(prog_for)
        self.assertEqual(ctx_for.exception.linha, 6)

    def test_laco_infinito_excede_max_iteracoes(self) -> None:
        interp_curto = InterpretadorVigiado(max_iteracoes=20)
        prog_while = Programa((
            While(LiteralBool(True), Bloco((Atribuicao("x", LiteralInt(1)),)), linha=9),
        ))
        with self.assertRaises(ErroSemantico) as ctx_w:
            interp_curto.interpretar(prog_while)
        self.assertEqual(ctx_w.exception.linha, 9)
        self.assertIn("20", ctx_w.exception.mensagem)

        prog_for = Programa((
            For(
                Atribuicao("i", LiteralInt(0)),
                OperacaoBinaria(Variavel("i"), ">=", LiteralInt(0)),
                Atribuicao("i", OperacaoBinaria(Variavel("i"), "+", LiteralInt(1))),
                Bloco((Print(LiteralInt(0)),), linha=12),
                linha=12,
            ),
        ))
        with self.assertRaises(ErroSemantico) as ctx_f:
            interp_curto.interpretar(prog_for)
        self.assertEqual(ctx_f.exception.linha, 12)
        self.assertIn("20", ctx_f.exception.mensagem)

        interp_zero = InterpretadorVigiado(max_iteracoes=0)
        with self.assertRaises(ErroSemantico):
            interp_zero.interpretar(
                Programa((While(LiteralBool(True), Bloco((Print(LiteralInt(0)),), linha=15), linha=15),))
            )

    def test_validacoes_configuracao_e_raiz_invalida(self) -> None:
        with self.assertRaises(ValueError):
            Interpretador(max_iteracoes=-1)
        with self.assertRaises(ValueError):
            Interpretador(max_iteracoes=True)
        with self.assertRaises(ErroSemantico):
            self.interp.interpretar(Bloco((Print(LiteralInt(0)),)))  # type: ignore[arg-type]




class TestDiagnosticosDesdeFonte(unittest.TestCase):
    def test_catalogo_semantico(self):
        from src.parser import parse

        casos = [
            ("print(x);", "Variável 'x' não definida."),
            ("print(10 / 0);", "Divisão por zero."),
            ("while (10) { print(1); }",
             "Tipo incompatível em condição do laço 'while': esperado 'bool', obtido 'int'."),
            ("for (i=i+1; i<2; i=i+1) {}", "Variável 'i' não definida."),
            ("print(true + 1);", "Tipo incompatível em operando esquerdo de '+': esperado 'int', obtido 'bool'."),
        ]
        for fonte, mensagem in casos:
            with self.subTest(fonte=fonte):
                with self.assertRaises(ErroSemantico) as erro:
                    Interpretador().interpretar(parse(fonte))
                self.assertEqual(str(erro.exception), "Erro semântico (linha 1): " + mensagem)

    def test_expressao_longa_vira_erro_semantico_e_nao_traceback(self):
        # O parser aceita a soma (é iterativo), mas a AST tem 2000 níveis à
        # esquerda e avaliar() é recursivo: antes desta correção, o
        # RecursionError escapava como traceback do Python.
        from src.parser import parse

        programa = parse("x = " + " + ".join(["1"] * 2000) + ";")
        with self.assertRaises(ErroSemantico) as erro:
            Interpretador().interpretar(programa)
        self.assertIn("profundo demais", erro.exception.mensagem)

    def test_expressao_longa_no_terminal_retorna_codigo_1(self):
        import subprocess
        import tempfile

        with tempfile.TemporaryDirectory() as pasta:
            arquivo = Path(pasta) / "longa.ml"
            arquivo.write_text("x = " + " + ".join(["1"] * 2000) + ";", encoding="utf-8")
            resultado = subprocess.run(
                [sys.executable, "-m", "src", str(arquivo)],
                cwd=_RAIZ, capture_output=True, text=True, timeout=30,
                stdin=subprocess.DEVNULL,  # no Windows, herdar o stdin do pytest dá WinError 6
            )
        self.assertEqual(resultado.returncode, 1)
        self.assertIn("profundo demais", resultado.stderr)
        self.assertNotIn("Traceback", resultado.stderr)


if __name__ == "__main__":
    unittest.main()
