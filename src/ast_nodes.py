"""Definição formal dos nós da Árvore Sintática Abstrata (AST) da MiniLang.

Este módulo implementa a hierarquia de classes da AST utilizando dataclasses
imutáveis (frozen=True), classes base abstratas (NoAST, Expressao, Comando) e
validação estrutural em tempo de instanciação (__post_init__).

Compatibilidade:
- Python 3.10+ (compatível com Google Colab Python 3.11–3.13)
- Sem dependências externas (apenas biblioteca padrão)
"""

from __future__ import annotations

from abc import ABC, abstractmethod
from collections.abc import Sequence
from dataclasses import dataclass, field
from typing import Optional

OPERADORES_ARITMETICOS: frozenset[str] = frozenset({"+", "-", "*", "/"})
OPERADORES_RELACIONAIS: frozenset[str] = frozenset({"<", ">", "<=", ">=", "==", "!="})
OPERADORES_VALIDOS: frozenset[str] = OPERADORES_ARITMETICOS | OPERADORES_RELACIONAIS


@dataclass(frozen=True)
class NoAST(ABC):
    """Classe base abstrata para todos os nós da AST da MiniLang.

    O atributo opcional `linha` é keyword-only e excluído da comparação
    estrutural (`compare=False`), permitindo que o parser armazene a posição
    no código-fonte para diagnóstico de erros semânticos (itens e/f) sem
    quebrar a igualdade estrutural em testes unitários da AST.
    """

    linha: Optional[int] = field(default=None, kw_only=True, compare=False)

    @abstractmethod
    def rotulo_no(self) -> str:
        """Retorna o identificador sintático curto do nó da AST."""


@dataclass(frozen=True)
class Expressao(NoAST, ABC):
    """Classe base abstrata para nós que avaliam para um valor (int ou bool)."""


@dataclass(frozen=True)
class Comando(NoAST, ABC):
    """Classe base abstrata para instruções e blocos executáveis."""


@dataclass(frozen=True)
class LiteralInt(Expressao):
    """Representa um literal inteiro (ex.: 42)."""

    valor: int

    def __post_init__(self) -> None:
        if isinstance(self.valor, bool) or not isinstance(self.valor, int):
            raise TypeError(
                f"LiteralInt espera um inteiro (int), recebeu {type(self.valor).__name__}."
            )

    def rotulo_no(self) -> str:
        return f"LiteralInt({self.valor})"


@dataclass(frozen=True)
class LiteralBool(Expressao):
    """Representa um literal booleano (true ou false)."""

    valor: bool

    def __post_init__(self) -> None:
        if not isinstance(self.valor, bool):
            raise TypeError(
                f"LiteralBool espera um booleano (bool), recebeu {type(self.valor).__name__}."
            )

    def rotulo_no(self) -> str:
        return f"LiteralBool({'true' if self.valor else 'false'})"


@dataclass(frozen=True)
class Variavel(Expressao):
    """Representa a referência (r-value) a uma variável em uma expressão."""

    nome: str

    def __post_init__(self) -> None:
        if not isinstance(self.nome, str) or not self.nome.strip():
            raise ValueError("Variavel.nome deve ser uma string não vazia.")

    def rotulo_no(self) -> str:
        return f"Variavel({self.nome!r})"


@dataclass(frozen=True)
class OperacaoBinaria(Expressao):
    """Representa uma operação aritmética ou relacional binária."""

    esquerda: Expressao
    operador: str
    direita: Expressao

    def __post_init__(self) -> None:
        if not isinstance(self.esquerda, Expressao):
            raise TypeError(
                f"OperacaoBinaria.esquerda deve ser Expressao, recebeu {type(self.esquerda).__name__}."
            )
        if not isinstance(self.direita, Expressao):
            raise TypeError(
                f"OperacaoBinaria.direita deve ser Expressao, recebeu {type(self.direita).__name__}."
            )
        if self.operador not in OPERADORES_VALIDOS:
            raise ValueError(
                f"Operador inválido para MiniLang: {self.operador!r}. "
                f"Permitidos: {sorted(OPERADORES_VALIDOS)}."
            )

    def eh_aritmetica(self) -> bool:
        return self.operador in OPERADORES_ARITMETICOS

    def eh_relacional(self) -> bool:
        return self.operador in OPERADORES_RELACIONAIS

    def rotulo_no(self) -> str:
        return f"OperacaoBinaria({self.operador!r})"


@dataclass(frozen=True)
class Bloco(Comando):
    """Representa um bloco delimitado por chaves `{ ... }`, podendo ser vazio."""

    # Aceita qualquer sequência na construção; é normalizada para tupla em __post_init__.
    comandos: Sequence[Comando] = field(default_factory=tuple)

    def __post_init__(self) -> None:
        if not isinstance(self.comandos, (list, tuple)):
            raise TypeError("Bloco.comandos deve ser uma lista ou tupla de Comando.")
        tupla_cmds = tuple(self.comandos)
        for idx, cmd in enumerate(tupla_cmds):
            if not isinstance(cmd, Comando):
                raise TypeError(
                    f"Bloco.comandos[{idx}] deve ser Comando, recebeu {type(cmd).__name__}."
                )
        object.__setattr__(self, "comandos", tupla_cmds)

    def rotulo_no(self) -> str:
        return f"Bloco({len(self.comandos)} cmd)"


@dataclass(frozen=True)
class Atribuicao(Comando):
    """Representa uma atribuição de expressão a um identificador (`x = expr;`)."""

    identificador: str
    expressao: Expressao

    def __post_init__(self) -> None:
        if not isinstance(self.identificador, str) or not self.identificador.strip():
            raise ValueError("Atribuicao.identificador deve ser uma string não vazia.")
        if not isinstance(self.expressao, Expressao):
            raise TypeError(
                f"Atribuicao.expressao deve ser Expressao, recebeu {type(self.expressao).__name__}."
            )

    def rotulo_no(self) -> str:
        return f"Atribuicao(identificador={self.identificador!r})"


@dataclass(frozen=True)
class Print(Comando):
    """Representa o comando de saída `print(expr);`."""

    expressao: Expressao

    def __post_init__(self) -> None:
        if not isinstance(self.expressao, Expressao):
            raise TypeError(
                f"Print.expressao deve ser Expressao, recebeu {type(self.expressao).__name__}."
            )

    def rotulo_no(self) -> str:
        return "Print"


@dataclass(frozen=True)
class If(Comando):
    """Representa o condicional `if (condicao) { bloco_then } [else { bloco_else }]`."""

    condicao: Expressao
    bloco_then: Bloco
    bloco_else: Optional[Bloco] = None

    def __post_init__(self) -> None:
        if not isinstance(self.condicao, Expressao):
            raise TypeError(
                f"If.condicao deve ser Expressao, recebeu {type(self.condicao).__name__}."
            )
        if not isinstance(self.bloco_then, Bloco):
            raise TypeError(
                f"If.bloco_then deve ser Bloco, recebeu {type(self.bloco_then).__name__}."
            )
        if self.bloco_else is not None and not isinstance(self.bloco_else, Bloco):
            raise TypeError(
                f"If.bloco_else deve ser Bloco ou None, recebeu {type(self.bloco_else).__name__}."
            )

    def rotulo_no(self) -> str:
        return "If"


@dataclass(frozen=True)
class While(Comando):
    """Representa o laço `while (condicao) { corpo }`."""

    condicao: Expressao
    corpo: Bloco

    def __post_init__(self) -> None:
        if not isinstance(self.condicao, Expressao):
            raise TypeError(
                f"While.condicao deve ser Expressao, recebeu {type(self.condicao).__name__}."
            )
        if not isinstance(self.corpo, Bloco):
            raise TypeError(
                f"While.corpo deve ser Bloco, recebeu {type(self.corpo).__name__}."
            )

    def rotulo_no(self) -> str:
        return "While"


@dataclass(frozen=True)
class For(Comando):
    """Representa o laço `for (inicializacao; condicao; atualizacao) { corpo }`.

    Conforme a especificação da MiniLang, as três cláusulas de cabeçalho e o
    corpo são obrigatórios (sem cláusulas vazias).
    """

    inicializacao: Atribuicao
    condicao: Expressao
    atualizacao: Atribuicao
    corpo: Bloco

    def __post_init__(self) -> None:
        if not isinstance(self.inicializacao, Atribuicao):
            raise TypeError(
                "For.inicializacao é obrigatória e deve ser Atribuicao, "
                f"recebeu {type(self.inicializacao).__name__}."
            )
        if not isinstance(self.condicao, Expressao):
            raise TypeError(
                "For.condicao é obrigatória e deve ser Expressao, "
                f"recebeu {type(self.condicao).__name__}."
            )
        if not isinstance(self.atualizacao, Atribuicao):
            raise TypeError(
                "For.atualizacao é obrigatória e deve ser Atribuicao, "
                f"recebeu {type(self.atualizacao).__name__}."
            )
        if not isinstance(self.corpo, Bloco):
            raise TypeError(
                "For.corpo é obrigatório e deve ser Bloco, "
                f"recebeu {type(self.corpo).__name__}."
            )

    def rotulo_no(self) -> str:
        return "For"


@dataclass(frozen=True)
class Programa(NoAST):
    """Nó raiz da AST contendo a sequência de comandos de nível superior."""

    # Aceita qualquer sequência na construção; é normalizada para tupla em __post_init__.
    comandos: Sequence[Comando] = field(default_factory=tuple)

    def __post_init__(self) -> None:
        if not isinstance(self.comandos, (list, tuple)):
            raise TypeError("Programa.comandos deve ser uma lista ou tupla de Comando.")
        tupla_cmds = tuple(self.comandos)
        for idx, cmd in enumerate(tupla_cmds):
            if not isinstance(cmd, Comando):
                raise TypeError(
                    f"Programa.comandos[{idx}] deve ser Comando, recebeu {type(cmd).__name__}."
                )
        object.__setattr__(self, "comandos", tupla_cmds)

    def rotulo_no(self) -> str:
        return f"Programa({len(self.comandos)} cmd)"


def formatar_ast(
    no: NoAST, prefixo: str = "", ultimo: bool = True, rotulo: str = ""
) -> str:
    """Retorna uma representação textual hierárquica da AST para inspeção."""
    conector = "" if prefixo == "" and not rotulo else ("└── " if ultimo else "├── ")
    cabecalho = f"{rotulo}: " if rotulo else ""

    if isinstance(no, LiteralInt):
        texto = f"LiteralInt({no.valor})"
        filhos: list[tuple[str, NoAST]] = []
    elif isinstance(no, LiteralBool):
        texto = f"LiteralBool({'true' if no.valor else 'false'})"
        filhos = []
    elif isinstance(no, Variavel):
        texto = f"Variavel({no.nome!r})"
        filhos = []
    elif isinstance(no, OperacaoBinaria):
        texto = f"OperacaoBinaria({no.operador!r})"
        filhos = [("esquerda", no.esquerda), ("direita", no.direita)]
    elif isinstance(no, Atribuicao):
        texto = f"Atribuicao(identificador={no.identificador!r})"
        filhos = [("expressao", no.expressao)]
    elif isinstance(no, Print):
        texto = "Print"
        filhos = [("expressao", no.expressao)]
    elif isinstance(no, If):
        texto = "If"
        filhos = [("condicao", no.condicao), ("bloco_then", no.bloco_then)]
        if no.bloco_else is not None:
            filhos.append(("bloco_else", no.bloco_else))
    elif isinstance(no, While):
        texto = "While"
        filhos = [("condicao", no.condicao), ("corpo", no.corpo)]
    elif isinstance(no, For):
        texto = "For"
        filhos = [
            ("inicializacao", no.inicializacao),
            ("condicao", no.condicao),
            ("atualizacao", no.atualizacao),
            ("corpo", no.corpo),
        ]
    elif isinstance(no, Bloco):
        texto = f"Bloco({len(no.comandos)} cmd)"
        filhos = [(f"[{i}]", cmd) for i, cmd in enumerate(no.comandos)]
    elif isinstance(no, Programa):
        texto = f"Programa({len(no.comandos)} cmd)"
        filhos = [(f"[{i}]", cmd) for i, cmd in enumerate(no.comandos)]
    else:
        raise TypeError(f"Nó AST desconhecido: {type(no).__name__}")

    linhas = [f"{prefixo}{conector}{cabecalho}{texto}"]
    if prefixo == "" and not rotulo:
        novo_prefixo = ""
    else:
        novo_prefixo = prefixo + ("    " if ultimo else "│   ")

    for i, (nome_campo, filho) in enumerate(filhos):
        eh_ultimo = i == len(filhos) - 1
        linhas.append(formatar_ast(filho, novo_prefixo, eh_ultimo, nome_campo))
    return "\n".join(linhas)


def gerar_dot(no: NoAST) -> str:
    """Gera representação em linguagem DOT (Graphviz) sem dependências externas."""
    linhas = [
        "digraph AST {",
        "    rankdir=TB;",
        '    node [shape=box, style="rounded,filled", fontname="Helvetica", fontsize=11];',
        '    edge [fontname="Helvetica", fontsize=9];',
    ]
    contador = 0

    def escapar(texto: str) -> str:
        return texto.replace("\\", "\\\\").replace('"', '\\"')

    def visitar(atual: NoAST) -> str:
        nonlocal contador
        node_id = f"n{contador}"
        contador += 1

        if isinstance(atual, Programa):
            label = "Programa"
            fill = "#E8EEF5"
            filhos: list[tuple[str, NoAST]] = [
                (f"cmd[{i}]", c) for i, c in enumerate(atual.comandos)
            ]
        elif isinstance(atual, Bloco):
            label = "Bloco {}" if not atual.comandos else "Bloco"
            fill = "#F3F4F6"
            filhos = [(f"cmd[{i}]", c) for i, c in enumerate(atual.comandos)]
        elif isinstance(atual, Atribuicao):
            label = f"Atribuicao\\n{escapar(atual.identificador)} ="
            fill = "#DBEAFE"
            filhos = [("expressao", atual.expressao)]
        elif isinstance(atual, Print):
            label = "Print"
            fill = "#DBEAFE"
            filhos = [("expressao", atual.expressao)]
        elif isinstance(atual, If):
            label = "If"
            fill = "#FEF3C7"
            filhos = [("condicao", atual.condicao), ("then", atual.bloco_then)]
            if atual.bloco_else is not None:
                filhos.append(("else", atual.bloco_else))
        elif isinstance(atual, While):
            label = "While"
            fill = "#FCE7F3"
            filhos = [("condicao", atual.condicao), ("corpo", atual.corpo)]
        elif isinstance(atual, For):
            label = "For"
            fill = "#FCE7F3"
            filhos = [
                ("inicializacao", atual.inicializacao),
                ("condicao", atual.condicao),
                ("atualizacao", atual.atualizacao),
                ("corpo", atual.corpo),
            ]
        elif isinstance(atual, OperacaoBinaria):
            label = f"Op: {escapar(atual.operador)}"
            fill = "#DCFCE7"
            filhos = [("esq", atual.esquerda), ("dir", atual.direita)]
        elif isinstance(atual, Variavel):
            label = f"Var: {escapar(atual.nome)}"
            fill = "#EDE9FE"
            filhos = []
        elif isinstance(atual, LiteralInt):
            label = f"Int: {atual.valor}"
            fill = "#EDE9FE"
            filhos = []
        elif isinstance(atual, LiteralBool):
            label = f"Bool: {'true' if atual.valor else 'false'}"
            fill = "#EDE9FE"
            filhos = []
        else:
            raise TypeError(f"Nó desconhecido: {type(atual).__name__}")

        linhas.append(f'    {node_id} [label="{label}", fillcolor="{fill}"];')
        for edge_label, filho in filhos:
            child_id = visitar(filho)
            linhas.append(f'    {node_id} -> {child_id} [label="{edge_label}"];')
        return node_id

    visitar(no)
    linhas.append("}")
    return "\n".join(linhas)