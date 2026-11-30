"""Analisador sintático descendente recursivo preditivo (LL(1)) da MiniLang.

Técnica: cada não terminal da EBNF de docs/gramatica.md vira exatamente UM
método desta classe, com o mesmo nome. A escolha entre alternativas é feita
olhando só o token corrente (um token de antecipação), porque a gramática é
LL(1): não tem recursão à esquerda e os conjuntos FIRST das alternativas são
disjuntos (docs/gramatica.md, §2.3).

    EBNF                                           método
    programa   = { comando } ;                     programa()
    comando    = atribuicao ";" | impressao | ...  comando()
    atribuicao = ID "=" expressao ;                atribuicao()
    impressao  = "print" "(" expressao ")" ";" ;   impressao()
    condicional= "if" "(" expressao ")" bloco [ "else" bloco ] ;
    laco_while = "while" "(" expressao ")" bloco ;
    laco_for   = "for" "(" atribuicao ";" expressao ";" atribuicao ")" bloco ;
    bloco      = "{" { comando } "}" ;
    expressao  = igualdade ;
    igualdade  = relacional [ ( "==" | "!=" ) relacional ] ;
    relacional = soma [ ( "<" | ">" | "<=" | ">=" ) soma ] ;
    soma       = termo { ( "+" | "-" ) termo } ;
    termo      = unario { ( "*" | "/" ) unario } ;
    unario     = "-" unario | primario ;
    primario   = INT | "true" | "false" | ID | "(" expressao ")" ;

Tradução sistemática EBNF -> código:
    terminal "t"      -> self.consumir("t")
    não terminal N    -> self.N()
    { X }             -> while token ∈ FIRST(X): X
    [ X ]             -> if token ∈ FIRST(X): X
    X | Y             -> if/elif sobre FIRST(X), FIRST(Y)

Saídas:
    * a AST (src/ast_nodes.py), usada pelo interpretador;
    * opcionalmente, a ÁRVORE SINTÁTICA CONCRETA (NoSintatico), com um nó por
      produção aplicada e uma folha por token consumido. Ela existe para
      mostrar (relatório e testes) que o parser segue a gramática à risca.
"""
from __future__ import annotations

import functools
from dataclasses import dataclass, field
from typing import Optional

from src import ast_nodes as ast
from src.lexer import Token, tokenize


class ErroSintatico(Exception):
    """Primeiro token que impede a derivação, com o que a produção esperava."""

    def __init__(self, esperado: str, token: Token):
        self.esperado = esperado
        self.token = token
        super().__init__(
            f"Erro sintático na linha {token.linha}, coluna {token.coluna}: "
            f"esperado {esperado}, encontrado {token.tipo!r}."
        )


# --------------------------------------------------------------------------
# Árvore sintática concreta (parse tree)
# --------------------------------------------------------------------------
@dataclass
class NoSintatico:
    """Nó da árvore sintática concreta.

    rotulo : nome do não terminal (ex.: 'soma') ou tipo do token (ex.: '+').
    token  : preenchido apenas nas folhas (terminais).
    papel  : anotação didática opcional (ex.: 'inicialização' no for).
    """

    rotulo: str
    filhos: list["NoSintatico"] = field(default_factory=list)
    token: Optional[Token] = None
    papel: Optional[str] = None

    @property
    def eh_terminal(self) -> bool:
        return self.token is not None

    def folhas(self) -> list[str]:
        """Fronteira da árvore: os lexemas lidos da esquerda para a direita."""
        if self.token is not None:
            return [self.token.lexema]
        return [lex for filho in self.filhos for lex in filho.folhas()]

    def filhos_nao_terminais(self) -> list["NoSintatico"]:
        return [f for f in self.filhos if not f.eh_terminal]


def producao(nome: str):
    """Marca um método como a implementação do não terminal `nome`.

    Sem rastreamento, não faz nada além de chamar o método. Com rastreamento,
    abre um nó `nome` na árvore concreta, e tudo que o método consumir (tokens
    e subproduções) vira filho desse nó.
    """

    def decorador(metodo):
        @functools.wraps(metodo)
        def envolvido(self, *args):
            if self._pilha is None:
                return metodo(self, *args)
            no = NoSintatico(nome)
            self._pilha[-1].filhos.append(no)
            self._pilha.append(no)
            try:
                return metodo(self, *args)
            finally:
                self._pilha.pop()

        setattr(envolvido, "nao_terminal", nome)  # consultado por analisar()
        return envolvido

    return decorador


# FIRST(comando): o token corrente decide, sozinho, qual alternativa aplicar.
FIRST_COMANDO = frozenset({"ID", "print", "if", "while", "for", "{"})
FIRST_PRIMARIO = frozenset({"INT", "true", "false", "ID", "("})
OPS_IGUALDADE = ("==", "!=")
OPS_RELACIONAIS = ("<", "<=", ">", ">=")
OPS_SOMA = ("+", "-")
OPS_TERMO = ("*", "/")


class Parser:
    """Consome a sequência terminada em EOF fornecida pelo lexer."""

    def __init__(self, tokens: list[Token], rastrear: bool = False):
        self.tokens = tokens
        self.indice = 0
        # Pilha de nós abertos da árvore concreta; None = sem rastreamento.
        self._raiz = NoSintatico("<raiz>")
        self._pilha: Optional[list[NoSintatico]] = [self._raiz] if rastrear else None

    # ------------------------------------------------------------------ util
    @property
    def atual(self) -> Token:
        return self.tokens[self.indice]

    def consumir(self, tipo: str) -> Token:
        """Casa o terminal `tipo` com o token corrente ou falha."""
        token = self.atual
        if token.tipo != tipo:
            raise ErroSintatico(repr(tipo), token)
        self.indice += 1
        if self._pilha is not None:
            self._pilha[-1].filhos.append(NoSintatico(token.tipo, token=token))
        return token

    def _anotar(self, papel: str) -> None:
        """Anota o último filho do nó aberto (só tem efeito com rastreamento)."""
        if self._pilha is not None:
            self._pilha[-1].filhos[-1].papel = papel

    @property
    def arvore(self) -> Optional[NoSintatico]:
        """Árvore concreta da última análise (None se não rastreada)."""
        if self._pilha is None or not self._raiz.filhos:
            return None
        return self._raiz.filhos[0]

    # ------------------------------------------------------------ comandos
    @producao("programa")
    def programa(self) -> ast.Programa:
        # programa = { comando } ;      FOLLOW(programa) = { EOF }
        comandos = []
        while self.atual.tipo != "EOF":
            comandos.append(self.comando())
        return ast.Programa(comandos, linha=1)

    @producao("comando")
    def comando(self) -> ast.Comando:
        # Escolha preditiva: FIRST das seis alternativas são disjuntos.
        tipo = self.atual.tipo
        if tipo == "ID":
            comando = self.atribuicao()
            self.consumir(";")
            return comando
        if tipo == "print":
            return self.impressao()
        if tipo == "if":
            return self.condicional()
        if tipo == "while":
            return self.laco_while()
        if tipo == "for":
            return self.laco_for()
        if tipo == "{":
            return self.bloco()
        raise ErroSintatico("comando", self.atual)

    @producao("atribuicao")
    def atribuicao(self) -> ast.Atribuicao:
        # atribuicao = ID "=" expressao ;   (sem o ";": no for ele é separador)
        # Só o for chega aqui sem saber se há um ID (comando() já testou FIRST);
        # "esperado atribuição" explica melhor ao aluno do que "esperado 'ID'".
        if self.atual.tipo != "ID":
            raise ErroSintatico("atribuição", self.atual)
        nome = self.consumir("ID")
        self.consumir("=")
        return ast.Atribuicao(nome.lexema, self.expressao(), linha=nome.linha)

    @producao("impressao")
    def impressao(self) -> ast.Print:
        inicio = self.consumir("print")
        self.consumir("(")
        valor = self.expressao()
        self.consumir(")")
        self.consumir(";")
        return ast.Print(valor, linha=inicio.linha)

    @producao("condicional")
    def condicional(self) -> ast.If:
        inicio = self.consumir("if")
        self.consumir("(")
        condicao = self.expressao()
        self._anotar("condição")
        self.consumir(")")
        entao = self.bloco()
        self._anotar("então")
        senao = None
        if self.atual.tipo == "else":          # [ "else" bloco ]
            self.consumir("else")
            senao = self.bloco()
            self._anotar("senão")
        return ast.If(condicao, entao, senao, linha=inicio.linha)

    @producao("laco_while")
    def laco_while(self) -> ast.While:
        inicio = self.consumir("while")
        self.consumir("(")
        condicao = self.expressao()
        self._anotar("condição")
        self.consumir(")")
        corpo = self.bloco()
        self._anotar("corpo")
        return ast.While(condicao, corpo, linha=inicio.linha)

    @producao("laco_for")
    def laco_for(self) -> ast.For:
        # As três cláusulas são obrigatórias: atribuicao e expressao não
        # derivam a cadeia vazia, então "for (;;)" falha já no primeiro ";".
        inicio = self.consumir("for")
        self.consumir("(")
        inicializacao = self.atribuicao()
        self._anotar("inicialização")
        self.consumir(";")
        condicao = self.expressao()
        self._anotar("condição")
        self.consumir(";")
        atualizacao = self.atribuicao()
        self._anotar("atualização")
        self.consumir(")")
        corpo = self.bloco()
        self._anotar("corpo")
        return ast.For(inicializacao, condicao, atualizacao, corpo, linha=inicio.linha)

    @producao("bloco")
    def bloco(self) -> ast.Bloco:
        # bloco = "{" { comando } "}" ;   FOLLOW de { comando } aqui é { "}" }.
        # Testar "}"/EOF (em vez de FIRST(comando)) faz um token estranho cair
        # em comando() e gerar "esperado comando", diagnóstico mais preciso.
        abertura = self.consumir("{")
        comandos = []
        while self.atual.tipo not in ("}", "EOF"):
            comandos.append(self.comando())
        self.consumir("}")
        return ast.Bloco(comandos, linha=abertura.linha)

    # ----------------------------------------------------------- expressões
    def _binaria(self, operando, operadores, associativo: bool) -> ast.Expressao:
        """Implementa  X { op X }  (associativo=True)  ou  X [ op X ]  (False).

        No caso { op X }, o laço reaproveita a árvore já construída como filho
        ESQUERDO do novo operador: a - b - c  vira  ((a - b) - c), isto é,
        associatividade à esquerda sem recursão à esquerda na gramática.
        """
        esquerda = operando()
        while self.atual.tipo in operadores:
            op = self.consumir(self.atual.tipo)
            esquerda = ast.OperacaoBinaria(esquerda, op.tipo, operando(), linha=op.linha)
            if not associativo:
                break  # [ op X ]: no máximo uma ocorrência
        return esquerda

    @producao("expressao")
    def expressao(self) -> ast.Expressao:
        return self.igualdade()

    @producao("igualdade")
    def igualdade(self) -> ast.Expressao:
        return self._binaria(self.relacional, OPS_IGUALDADE, associativo=False)

    @producao("relacional")
    def relacional(self) -> ast.Expressao:
        return self._binaria(self.soma, OPS_RELACIONAIS, associativo=False)

    @producao("soma")
    def soma(self) -> ast.Expressao:
        return self._binaria(self.termo, OPS_SOMA, associativo=True)

    @producao("termo")
    def termo(self) -> ast.Expressao:
        return self._binaria(self.unario, OPS_TERMO, associativo=True)

    @producao("unario")
    def unario(self) -> ast.Expressao:
        # unario = "-" unario | primario ;  recursão à DIREITA: --3 = -(-3).
        if self.atual.tipo == "-":
            menos = self.consumir("-")
            operando = self.unario()
            # A AST não tem nó unário: -e é representado por 0 - e, que tem o
            # mesmo valor para todo inteiro e o mesmo erro de tipo para bool.
            return ast.OperacaoBinaria(ast.LiteralInt(0, linha=menos.linha), "-",
                                       operando, linha=menos.linha)
        return self.primario()

    @producao("primario")
    def primario(self) -> ast.Expressao:
        token = self.atual
        if token.tipo == "INT":
            self.consumir("INT")
            return ast.LiteralInt(int(token.lexema), linha=token.linha)
        if token.tipo in ("true", "false"):
            self.consumir(token.tipo)
            return ast.LiteralBool(token.tipo == "true", linha=token.linha)
        if token.tipo == "ID":
            self.consumir("ID")
            return ast.Variavel(token.lexema, linha=token.linha)
        if token.tipo == "(":
            self.consumir("(")
            expr = self.expressao()
            self.consumir(")")
            return expr
        raise ErroSintatico("expressão", token)


# --------------------------------------------------------------------------
# API pública
# --------------------------------------------------------------------------
def analisar(fonte: str, simbolo: str = "programa", rastrear: bool = False):
    """Deriva `fonte` a partir do não terminal `simbolo` e exige EOF no final.

    Retorna (ast, arvore_concreta). A árvore é None se rastrear=False.
    Ex.: analisar("1 + 2 * 3", "expressao", rastrear=True)
    """
    parser = Parser(tokenize(fonte), rastrear=rastrear)
    metodo = getattr(parser, simbolo, None)
    if metodo is None or getattr(metodo, "nao_terminal", None) != simbolo:
        raise ValueError(f"{simbolo!r} não é um não terminal da MiniLang.")
    try:
        resultado = metodo()
    except RecursionError:
        # Cada nível de parênteses gasta ~18 quadros da pilha do Python (cada
        # bloco, ~4). Sem isto, ~54 parênteses aninhados derrubariam o compilador
        # com um traceback em vez de um diagnóstico da linguagem.
        raise ErroSintatico("aninhamento menor (limite de profundidade excedido)",
                            parser.atual) from None
    parser.consumir("EOF")
    return resultado, parser.arvore


def parse(fonte: str) -> ast.Programa:
    """Fonte MiniLang -> AST (nó Programa)."""
    return analisar(fonte)[0]


def arvore_sintatica(fonte: str, simbolo: str = "programa") -> NoSintatico:
    """Fonte MiniLang -> árvore sintática concreta."""
    arvore = analisar(fonte, simbolo, rastrear=True)[1]
    if arvore is None:  # não ocorre: com rastreamento, a produção sempre abre um nó
        raise RuntimeError("árvore sintática não foi construída")
    return arvore


def compactar_cadeias(no: NoSintatico) -> NoSintatico:
    """Abrevia cadeias de produções unitárias (A -> B -> C com filho único).

    expressao -> igualdade -> ... -> primario vira um só nó 'expressao ⇒⁺ primario'.
    Serve apenas para desenhar árvores grandes (laços); não altera a análise.
    """
    if no.eh_terminal:
        return NoSintatico(no.rotulo, token=no.token, papel=no.papel)
    topo, atual = no, no
    while len(atual.filhos) == 1 and not atual.filhos[0].eh_terminal:
        atual = atual.filhos[0]
    rotulo = topo.rotulo if atual is topo else f"{topo.rotulo} ⇒⁺ {atual.rotulo}"
    return NoSintatico(rotulo, [compactar_cadeias(f) for f in atual.filhos], papel=topo.papel)


def formatar_arvore(no: NoSintatico, prefixo: str = "", ultimo: bool = True,
                    raiz: bool = True) -> str:
    """Árvore concreta em texto indentado (formato usado no relatório)."""
    if no.token is not None:
        if no.rotulo in ("ID", "INT"):
            texto = f"{no.rotulo} {no.token.lexema!r}"
        else:
            texto = f'"{no.rotulo}"'
    else:
        texto = no.rotulo
    if no.papel:
        texto += f"   ⟵ {no.papel}"
    conector = "" if raiz else ("└── " if ultimo else "├── ")
    linhas = [prefixo + conector + texto]
    novo_prefixo = "" if raiz else prefixo + ("    " if ultimo else "│   ")
    for i, filho in enumerate(no.filhos):
        linhas.append(formatar_arvore(filho, novo_prefixo, i == len(no.filhos) - 1, False))
    return "\n".join(linhas)


CORES_PAPEL = {
    "inicialização": "#BFDBFE",
    "condição": "#FDE68A",
    "atualização": "#BBF7D0",
    "corpo": "#FBCFE8",
    "então": "#FBCFE8",
    "senão": "#E9D5FF",
}


def arvore_para_dot(no: NoSintatico, titulo: str = "") -> str:
    """Árvore concreta em DOT (Graphviz). Terminais em elipse, produções em caixa."""
    linhas = [
        "digraph ArvoreSintatica {",
        '    graph [ordering=out, nodesep=0.25, ranksep=0.35, fontname="Helvetica"];',
        '    node [fontname="Helvetica", fontsize=11];',
        '    edge [fontname="Helvetica", fontsize=9, arrowsize=0.6];',
    ]
    if titulo:
        linhas.append(f'    labelloc=t; label="{titulo}";')
    contador = 0

    def esc(texto: str) -> str:
        return texto.replace("\\", "\\\\").replace('"', '\\"')

    def visitar(atual: NoSintatico) -> str:
        nonlocal contador
        ident = f"n{contador}"
        contador += 1
        if atual.token is not None:
            rotulo = atual.token.lexema
            linhas.append(f'    {ident} [label="{esc(rotulo)}", shape=ellipse, '
                          f'style=filled, fillcolor="#F3F4F6", fontname="Courier-Bold"];')
        else:
            cor = CORES_PAPEL.get(atual.papel or "", "#FFFFFF")
            rotulo = esc(atual.rotulo) + (f"\\n[{esc(atual.papel)}]" if atual.papel else "")
            linhas.append(f'    {ident} [label="{rotulo}", shape=box, '
                          f'style="rounded,filled", fillcolor="{cor}"];')
        for filho in atual.filhos:
            linhas.append(f"    {ident} -> {visitar(filho)};")
        return ident

    visitar(no)
    linhas.append("}")
    return "\n".join(linhas)
