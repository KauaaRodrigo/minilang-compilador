"""Análise descendente recursiva da EBNF de docs/gramatica.md."""
from src import ast_nodes as ast
from src.lexer import Token, tokenize


class ErroSintatico(Exception):
    def __init__(self, esperado: str, token: Token):
        self.esperado = esperado
        self.token = token
        super().__init__(
            f"Erro sintático na linha {token.linha}, coluna {token.coluna}: "
            f"esperado {esperado}, encontrado {token.tipo!r}."
        )


class Parser:
    """Consome a sequência terminada em EOF fornecida pelo lexer."""

    def __init__(self, tokens: list[Token]):
        self.tokens = tokens
        self.indice = 0

    @property
    def atual(self):
        return self.tokens[self.indice]

    def consumir(self, tipo):
        token = self.atual
        if token.tipo != tipo:
            raise ErroSintatico(repr(tipo), token)
        self.indice += 1
        return token

    def programa(self):
        comandos = []
        while self.atual.tipo != "EOF":
            comandos.append(self.comando())
        return ast.Programa(comandos, linha=1)

    def atribuicao(self):
        nome = self.consumir("ID")
        self.consumir("=")
        return ast.Atribuicao(nome.lexema, self.expressao(), linha=nome.linha)

    def entre_parenteses(self):
        self.consumir("(")
        expr = self.expressao()
        self.consumir(")")
        return expr

    def bloco(self):
        abertura = self.consumir("{")
        comandos = []
        while self.atual.tipo not in ("}", "EOF"):
            comandos.append(self.comando())
        self.consumir("}")
        return ast.Bloco(comandos, linha=abertura.linha)

    def comando(self):
        tipo, linha = self.atual.tipo, self.atual.linha
        if tipo == "{":
            return self.bloco()
        if tipo == "ID":
            comando = self.atribuicao()
            self.consumir(";")
            return comando
        if tipo == "print":
            self.consumir("print")
            valor = self.entre_parenteses()
            self.consumir(";")
            return ast.Print(valor, linha=linha)
        if tipo in ("if", "while"):
            self.consumir(tipo)
            condicao = self.entre_parenteses()
            corpo = self.bloco()
            if tipo == "while":
                return ast.While(condicao, corpo, linha=linha)
            alternativo = None
            if self.atual.tipo == "else":
                self.consumir("else")
                alternativo = self.bloco()
            return ast.If(condicao, corpo, alternativo, linha=linha)
        if tipo == "for":
            self.consumir("for")
            self.consumir("(")
            inicio = self.atribuicao()
            self.consumir(";")
            condicao = self.expressao()
            self.consumir(";")
            passo = self.atribuicao()
            self.consumir(")")
            return ast.For(inicio, condicao, passo, self.bloco(), linha=linha)
        raise ErroSintatico("comando", self.atual)

    def binaria(self, operando, operadores, repetir=True):
        esquerda = operando()
        while self.atual.tipo in operadores:
            op = self.consumir(self.atual.tipo)
            esquerda = ast.OperacaoBinaria(esquerda, op.tipo, operando(), linha=op.linha)
            if not repetir:
                break
        return esquerda

    def expressao(self):
        return self.binaria(self.relacional, ("==", "!="), repetir=False)

    def relacional(self):
        return self.binaria(self.soma, ("<", "<=", ">", ">="), repetir=False)

    def soma(self):
        return self.binaria(self.termo, ("+", "-"))

    def termo(self):
        return self.binaria(self.unario, ("*", "/"))

    def unario(self):
        token = self.atual
        if token.tipo == "-":
            self.consumir("-")
            return ast.OperacaoBinaria(ast.LiteralInt(0, linha=token.linha), "-",
                                      self.unario(), linha=token.linha)
        if token.tipo == "(":
            return self.entre_parenteses()
        if token.tipo == "INT":
            self.consumir("INT")
            return ast.LiteralInt(int(token.lexema), linha=token.linha)
        if token.tipo in ("true", "false"):
            self.consumir(token.tipo)
            return ast.LiteralBool(token.tipo == "true", linha=token.linha)
        if token.tipo == "ID":
            self.consumir("ID")
            return ast.Variavel(token.lexema, linha=token.linha)
        raise ErroSintatico("expressão", token)


def parse(fonte: str) -> ast.Programa:
    return Parser(tokenize(fonte)).programa()
