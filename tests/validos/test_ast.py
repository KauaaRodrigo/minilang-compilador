"""Testes unitários da Árvore Sintática Abstrata (AST) — Item (d).

Verifica:
- Forma esperada da AST para 1 + 2 * 3 e (1 + 2) * 3 (construída à mão; a precedência
  em si, isto é, a entrada de texto gerar esta árvore, é verificada nos testes do parser)
- Construção de todos os nós (literais, variáveis, operadores, comandos, blocos)
- Estrutura obrigatória de While (condicao, corpo) e For (inicializacao, condicao, atualizacao, corpo)
- Rejeição estrutural de cláusulas ausentes ou inválidas em For/While/OperacaoBinaria
- Não instanciação direta das classes base abstratas (NoAST, Expressao, Comando)
- AST completa do programa válido de referência da MiniLang (incluindo ramo else)
- Preservação de igualdade estrutural independente do número de linha
"""

import unittest
from dataclasses import FrozenInstanceError

from src.ast_nodes import (
    Atribuicao,
    Bloco,
    Comando,
    Expressao,
    For,
    If,
    LiteralBool,
    LiteralInt,
    NoAST,
    OperacaoBinaria,
    Print,
    Programa,
    Variavel,
    While,
    formatar_ast,
    gerar_dot,
)


class TestASTExpressaoPrecedencia(unittest.TestCase):
    def test_precedencia_1_mais_2_vezes_3(self) -> None:
        # 1 + 2 * 3  ->  +(1, *(2, 3))
        ast_expr = OperacaoBinaria(
            esquerda=LiteralInt(1),
            operador="+",
            direita=OperacaoBinaria(
                esquerda=LiteralInt(2),
                operador="*",
                direita=LiteralInt(3),
            ),
        )
        self.assertIsInstance(ast_expr, Expressao)
        self.assertIsInstance(ast_expr, NoAST)
        self.assertEqual(ast_expr.operador, "+")
        self.assertEqual(ast_expr.esquerda, LiteralInt(1))
        direita = ast_expr.direita
        assert isinstance(direita, OperacaoBinaria)
        self.assertEqual(direita.operador, "*")
        self.assertEqual(direita.esquerda, LiteralInt(2))
        self.assertEqual(direita.direita, LiteralInt(3))
        self.assertTrue(ast_expr.eh_aritmetica())
        self.assertFalse(ast_expr.eh_relacional())

    def test_parenteses_1_mais_2_vezes_3_difere_estruturalmente(self) -> None:
        # (1 + 2) * 3  ->  *(+(1, 2), 3)
        sem_parenteses = OperacaoBinaria(
            LiteralInt(1), "+", OperacaoBinaria(LiteralInt(2), "*", LiteralInt(3))
        )
        com_parenteses = OperacaoBinaria(
            OperacaoBinaria(LiteralInt(1), "+", LiteralInt(2)), "*", LiteralInt(3)
        )
        self.assertNotEqual(sem_parenteses, com_parenteses)
        self.assertEqual(com_parenteses.operador, "*")
        esquerda = com_parenteses.esquerda
        assert isinstance(esquerda, OperacaoBinaria)
        self.assertEqual(esquerda.operador, "+")
        self.assertEqual(com_parenteses.direita, LiteralInt(3))

    def test_todos_operadores_relacionais_e_aritmeticos_validos(self) -> None:
        for op in ("+", "-", "*", "/"):
            no = OperacaoBinaria(LiteralInt(4), op, LiteralInt(2))
            self.assertTrue(no.eh_aritmetica())
        for op in ("<", ">", "<=", ">=", "==", "!="):
            no = OperacaoBinaria(Variavel("x"), op, LiteralInt(10))
            self.assertTrue(no.eh_relacional())

    def test_operador_fora_do_escopo_rejeitado(self) -> None:
        for op_invalido in ("&&", "||", "%", "**"):
            with self.assertRaises(ValueError):
                OperacaoBinaria(LiteralInt(1), op_invalido, LiteralInt(1))

    def test_operacao_binaria_rejeita_operandos_invalidos(self) -> None:
        with self.assertRaises(TypeError):
            OperacaoBinaria(1, "+", LiteralInt(2))  # type: ignore[arg-type]
        with self.assertRaises(TypeError):
            OperacaoBinaria(LiteralInt(1), "+", Print(LiteralInt(2)))  # type: ignore[arg-type]


class TestASTLacosEComandos(unittest.TestCase):
    def test_classes_base_abstratas_nao_instanciaveis(self) -> None:
        with self.assertRaises(TypeError):
            NoAST()  # type: ignore[abstract]
        with self.assertRaises(TypeError):
            Expressao()  # type: ignore[abstract]
        with self.assertRaises(TypeError):
            Comando()  # type: ignore[abstract]

    def test_while_com_condicao_e_corpo(self) -> None:
        no_while = While(
            condicao=OperacaoBinaria(Variavel("x"), "<", LiteralInt(10)),
            corpo=Bloco(
                [
                    Atribuicao(
                        "x",
                        OperacaoBinaria(Variavel("x"), "+", LiteralInt(1)),
                    )
                ]
            ),
        )
        self.assertIsInstance(no_while, Comando)
        assert isinstance(no_while.condicao, OperacaoBinaria)
        self.assertEqual(no_while.condicao.operador, "<")
        self.assertEqual(len(no_while.corpo.comandos), 1)
        self.assertIsInstance(no_while.corpo.comandos[0], Atribuicao)

    def test_while_rejeita_condicao_ou_corpo_invalidos(self) -> None:
        cond_valida = OperacaoBinaria(Variavel("x"), "<", LiteralInt(10))
        corpo_valido = Bloco([])

        with self.assertRaises(TypeError):
            While(None, corpo_valido)  # type: ignore[arg-type]
        with self.assertRaises(TypeError):
            While(Print(LiteralInt(1)), corpo_valido)  # type: ignore[arg-type]
        with self.assertRaises(TypeError):
            While(cond_valida, None)  # type: ignore[arg-type]
        with self.assertRaises(TypeError):
            While(cond_valida, Print(LiteralInt(1)))  # type: ignore[arg-type]

    def test_for_com_tres_clausulas_obrigatorias(self) -> None:
        # for (i = 0; i < 10; i = i + 1) { print(i); }
        no_for = For(
            inicializacao=Atribuicao("i", LiteralInt(0)),
            condicao=OperacaoBinaria(Variavel("i"), "<", LiteralInt(10)),
            atualizacao=Atribuicao(
                "i", OperacaoBinaria(Variavel("i"), "+", LiteralInt(1))
            ),
            corpo=Bloco([Print(Variavel("i"))]),
        )
        self.assertIsInstance(no_for, Comando)
        self.assertIsInstance(no_for.inicializacao, Atribuicao)
        self.assertEqual(no_for.inicializacao.identificador, "i")
        self.assertIsInstance(no_for.condicao, OperacaoBinaria)
        self.assertIsInstance(no_for.atualizacao, Atribuicao)
        self.assertIsInstance(no_for.corpo, Bloco)
        self.assertEqual(len(no_for.corpo.comandos), 1)

    def test_for_rejeita_clausulas_vazias_ou_invalidas(self) -> None:
        init = Atribuicao("i", LiteralInt(0))
        cond = OperacaoBinaria(Variavel("i"), "<", LiteralInt(5))
        atual = Atribuicao("i", OperacaoBinaria(Variavel("i"), "+", LiteralInt(1)))
        corpo = Bloco([])

        with self.assertRaises(TypeError):
            For(None, cond, atual, corpo)  # type: ignore[arg-type]
        with self.assertRaises(TypeError):
            For(init, None, atual, corpo)  # type: ignore[arg-type]
        with self.assertRaises(TypeError):
            For(init, cond, None, corpo)  # type: ignore[arg-type]
        with self.assertRaises(TypeError):
            For(init, cond, atual, None)  # type: ignore[arg-type]
        # Inicialização não pode ser Print, deve ser Atribuicao
        with self.assertRaises(TypeError):
            For(Print(LiteralInt(0)), cond, atual, corpo)  # type: ignore[arg-type]

    def test_if_com_else_vazio_e_sem_else(self) -> None:
        cond = OperacaoBinaria(Variavel("soma"), ">", LiteralInt(20))
        if_else_vazio = If(cond, Bloco([Print(Variavel("soma"))]), Bloco([]))
        if_sem_else = If(cond, Bloco([Print(Variavel("soma"))]))

        assert if_else_vazio.bloco_else is not None
        self.assertEqual(len(if_else_vazio.bloco_else.comandos), 0)
        self.assertIsNone(if_sem_else.bloco_else)

    def test_literais_e_imutabilidade(self) -> None:
        lit_true = LiteralBool(True)
        lit_false = LiteralBool(False)
        self.assertTrue(lit_true.valor)
        self.assertFalse(lit_false.valor)

        # bool não pode ser aceito como LiteralInt (em Python bool é subclasse de int)
        with self.assertRaises(TypeError):
            LiteralInt(True)  # type: ignore[arg-type]
        with self.assertRaises(TypeError):
            LiteralBool(1)  # type: ignore[arg-type]

        no = LiteralInt(42)
        with self.assertRaises(FrozenInstanceError):
            no.valor = 99  # type: ignore[misc]

        bloco = Bloco([Print(LiteralInt(1))])
        self.assertIsInstance(bloco.comandos, tuple)
        with self.assertRaises(AttributeError):
            bloco.comandos.append(Print(LiteralInt(2)))  # type: ignore[attr-defined]


class TestASTProgramaCompletoEMetadados(unittest.TestCase):
    def test_igualdade_estrutural_ignora_linha(self) -> None:
        com_linha = Atribuicao("x", LiteralInt(10, linha=1), linha=1)
        sem_linha = Atribuicao("x", LiteralInt(10))
        self.assertEqual(com_linha, sem_linha)
        self.assertEqual(com_linha.linha, 1)
        self.assertIsNone(sem_linha.linha)

    def test_programa_completo_com_while_e_for(self) -> None:
        programa = Programa(
            [
                Atribuicao("x", LiteralInt(10)),
                Atribuicao(
                    "y",
                    OperacaoBinaria(
                        LiteralInt(2),
                        "*",
                        OperacaoBinaria(Variavel("x"), "+", LiteralInt(5)),
                    ),
                ),
                While(
                    condicao=OperacaoBinaria(Variavel("x"), ">", LiteralInt(0)),
                    corpo=Bloco(
                        [
                            Print(Variavel("x")),
                            Atribuicao(
                                "x",
                                OperacaoBinaria(Variavel("x"), "-", LiteralInt(1)),
                            ),
                        ]
                    ),
                ),
                Atribuicao("soma", LiteralInt(0)),
                For(
                    inicializacao=Atribuicao("i", LiteralInt(0)),
                    condicao=OperacaoBinaria(Variavel("i"), "<", LiteralInt(5)),
                    atualizacao=Atribuicao(
                        "i", OperacaoBinaria(Variavel("i"), "+", LiteralInt(1))
                    ),
                    corpo=Bloco(
                        [
                            Atribuicao(
                                "soma",
                                OperacaoBinaria(Variavel("soma"), "+", Variavel("i")),
                            )
                        ]
                    ),
                ),
                If(
                    condicao=OperacaoBinaria(Variavel("soma"), ">", LiteralInt(20)),
                    bloco_then=Bloco([Print(Variavel("soma"))]),
                    bloco_else=Bloco([Print(LiteralInt(0))]),
                ),
            ]
        )

        self.assertEqual(len(programa.comandos), 6)
        self.assertIsInstance(programa.comandos, tuple)
        no_if = programa.comandos[5]
        assert isinstance(no_if, If)
        self.assertEqual(no_if.bloco_else, Bloco([Print(LiteralInt(0))]))

        texto = formatar_ast(programa)
        self.assertIn("Programa(6 cmd)", texto)
        self.assertIn("While", texto)
        self.assertIn("For", texto)
        self.assertIn("inicializacao:", texto)
        self.assertIn("atualizacao:", texto)

        dot = gerar_dot(programa)
        self.assertTrue(dot.startswith("digraph AST {"))
        self.assertIn("For", dot)
        self.assertIn("While", dot)


if __name__ == "__main__":
    unittest.main(verbosity=2)