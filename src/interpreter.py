from __future__ import annotations

from typing import Optional, Union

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
)

Valor = Union[int, bool]

_OPERADORES_ARITMETICOS = frozenset({"+", "-", "*", "/"})
_OPERADORES_ORDEM = frozenset({"<", ">", "<=", ">="})
_OPERADORES_IGUALDADE = frozenset({"==", "!="})


class ErroSemantico(Exception):
    """Exceção lançada quando ocorre erro semântico em tempo de execução."""

    def __init__(self, mensagem: str, linha: Optional[int] = 0) -> None:
        self.mensagem: str = mensagem
        self.linha: int = linha if linha is not None else 0
        texto = (
            f"Erro semântico (linha {self.linha}): {mensagem}"
            if self.linha > 0
            else f"Erro semântico: {mensagem}"
        )
        super().__init__(texto)


class TabelaSimbolos:
    """Tabela de símbolos para o escopo global único da MiniLang."""

    def __init__(self) -> None:
        self._simbolos: dict[str, Valor] = {}

    def inserir(self, nome: str, valor: Valor, linha: Optional[int] = 0) -> None:
        """Insere ou atualiza o valor de um identificador na tabela de símbolos."""
        if not isinstance(nome, str) or not nome:
            raise ErroSemantico("Identificador inválido para atribuição.", linha=linha)
        if not isinstance(valor, int):  # Em Python, bool é subclasse de int; cobre int e bool
            raise ErroSemantico(
                f"Tipo inválido ao atribuir '{nome}': esperado 'int' ou 'bool'.",
                linha=linha,
            )
        self._simbolos[nome] = valor

    def definir(self, nome: str, valor: Valor, linha: Optional[int] = 0) -> None:
        """Alias para inserir(nome, valor, linha)."""
        self.inserir(nome, valor, linha=linha)

    def buscar(self, nome: str, linha: Optional[int] = 0) -> Valor:
        """Recupera o valor associado a um identificador ou lança ErroSemantico."""
        if nome not in self._simbolos:
            raise ErroSemantico(f"Variável '{nome}' não definida.", linha=linha)
        return self._simbolos[nome]

    def existe(self, nome: str) -> bool:
        """Indica se o identificador já foi definido na tabela."""
        return nome in self._simbolos

    def tipo_de(self, nome: str, linha: Optional[int] = 0) -> str:
        """Retorna 'bool' ou 'int' para um identificador existente."""
        valor = self.buscar(nome, linha=linha)
        return "bool" if isinstance(valor, bool) else "int"

    def estado(self) -> dict[str, Valor]:
        """Retorna cópia superficial do estado atual das variáveis."""
        return dict(self._simbolos)

    def limpar(self) -> None:
        """Remove todos os símbolos armazenados."""
        self._simbolos.clear()

    def __contains__(self, nome: object) -> bool:
        return nome in self._simbolos

    def __len__(self) -> int:
        return len(self._simbolos)

    def __repr__(self) -> str:
        return f"TabelaSimbolos({self._simbolos!r})"


class Interpretador:
    """Interpretador tree-walk sobre a AST da linguagem MiniLang."""

    def __init__(self, max_iteracoes: int = 10_000, emitir_stdout: bool = False) -> None:
        if type(max_iteracoes) is not int or max_iteracoes < 0:
            raise ValueError("max_iteracoes deve ser um inteiro não negativo.")
        self.max_iteracoes: int = max_iteracoes
        self.emitir_stdout: bool = emitir_stdout
        self.tabela: TabelaSimbolos = TabelaSimbolos()
        self.saida: list[str] = []

    def reiniciar(self) -> None:
        """Reinicia a tabela de símbolos e a lista de saídas capturadas."""
        self.tabela.limpar()
        self.saida.clear()

    def interpretar(self, programa: Programa) -> list[str]:
        """Reinicia o estado, executa o nó raiz Programa e retorna a saída gerada."""
        if not isinstance(programa, Programa):
            raise ErroSemantico(
                f"Raiz inválida para interpretação: esperado 'Programa', obtido '{type(programa).__name__}'.",
                linha=programa.linha if isinstance(programa, NoAST) else 0,
            )
        self.reiniciar()
        try:
            self.executar(programa)
        except RecursionError:
            # executar/avaliar são recursivos: uma soma com centenas de parcelas
            # gera uma AST com centenas de níveis à esquerda (o parser é
            # iterativo e a aceita). Sem esta conversão, o limite de recursão do
            # Python derrubaria o programa com um traceback em vez de um
            # diagnóstico da linguagem.
            raise ErroSemantico(
                "Expressão ou bloco aninhado profundo demais para o interpretador "
                "(limite de recursão excedido).",
                linha=0,
            ) from None
        return list(self.saida)

    def executar(self, no: NoAST) -> None:
        """Executa recursivamente um nó de comando da AST."""
        if isinstance(no, Programa):
            for comando in no.comandos:
                self.executar(comando)
        elif isinstance(no, Bloco):
            for comando in no.comandos:
                self.executar(comando)
        elif isinstance(no, Atribuicao):
            valor = self.avaliar(no.expressao)
            self.tabela.inserir(no.identificador, valor, linha=no.linha)
        elif isinstance(no, Print):
            valor = self.avaliar(no.expressao)
            texto = self._formatar_valor(valor)
            self.saida.append(texto)
            if self.emitir_stdout:
                print(texto)
        elif isinstance(no, If):
            self._executar_if(no)
        elif isinstance(no, While):
            self._executar_while(no)
        elif isinstance(no, For):
            self._executar_for(no)
        else:
            linha_erro = no.linha if isinstance(no, NoAST) else 0
            raise ErroSemantico(
                f"Nó de comando não suportado: '{type(no).__name__}'.",
                linha=linha_erro,
            )

    def _executar_if(self, no: If) -> None:
        linha_cond = (
            no.condicao.linha
            if no.condicao.linha is not None and no.condicao.linha > 0
            else no.linha
        )
        condicao = self._exigir_bool(
            self.avaliar(no.condicao),
            "condição do comando 'if'",
            linha_cond,
        )
        if condicao:
            self.executar(no.bloco_then)
        elif no.bloco_else is not None:
            self.executar(no.bloco_else)

    def _executar_while(self, no: While) -> None:
        iteracoes = 0
        linha_cond = (
            no.condicao.linha
            if no.condicao.linha is not None and no.condicao.linha > 0
            else no.linha
        )
        while True:
            condicao = self._exigir_bool(
                self.avaliar(no.condicao),
                "condição do laço 'while'",
                linha_cond,
            )
            if not condicao:
                break
            if iteracoes >= self.max_iteracoes:
                raise ErroSemantico(
                    f"Limite máximo de iterações ({self.max_iteracoes}) excedido no laço 'while'.",
                    linha=no.linha,
                )
            self.executar(no.corpo)
            iteracoes += 1

    def _executar_for(self, no: For) -> None:
        self.executar(no.inicializacao)
        iteracoes = 0
        linha_cond = (
            no.condicao.linha
            if no.condicao.linha is not None and no.condicao.linha > 0
            else no.linha
        )
        while True:
            condicao = self._exigir_bool(
                self.avaliar(no.condicao),
                "condição do laço 'for'",
                linha_cond,
            )
            if not condicao:
                break
            if iteracoes >= self.max_iteracoes:
                raise ErroSemantico(
                    f"Limite máximo de iterações ({self.max_iteracoes}) excedido no laço 'for'.",
                    linha=no.linha,
                )
            self.executar(no.corpo)
            self.executar(no.atualizacao)
            iteracoes += 1

    def avaliar(self, no: Expressao) -> Valor:
        """Avalia recursivamente uma expressão da AST e retorna int ou bool."""
        if isinstance(no, LiteralInt):
            return no.valor
        if isinstance(no, LiteralBool):
            return no.valor
        if isinstance(no, Variavel):
            return self.tabela.buscar(no.nome, linha=no.linha)
        if isinstance(no, OperacaoBinaria):
            return self._avaliar_operacao_binaria(no)
        linha_erro = no.linha if isinstance(no, NoAST) else 0
        raise ErroSemantico(
            f"Nó de expressão não suportado: '{type(no).__name__}'.",
            linha=linha_erro,
        )

    def _avaliar_operacao_binaria(self, no: OperacaoBinaria) -> Valor:
        esq = self.avaliar(no.esquerda)
        dir_ = self.avaliar(no.direita)
        op = no.operador

        if op in _OPERADORES_ARITMETICOS:
            esq_int = self._exigir_int(esq, f"operando esquerdo de '{op}'", no.linha)
            dir_int = self._exigir_int(dir_, f"operando direito de '{op}'", no.linha)
            if op == "+":
                return esq_int + dir_int
            if op == "-":
                return esq_int - dir_int
            if op == "*":
                return esq_int * dir_int
            if dir_int == 0:
                raise ErroSemantico("Divisão por zero.", linha=no.linha)
            return self._divisao_inteira(esq_int, dir_int)

        if op in _OPERADORES_ORDEM:
            esq_int = self._exigir_int(esq, f"operando esquerdo de '{op}'", no.linha)
            dir_int = self._exigir_int(dir_, f"operando direito de '{op}'", no.linha)
            if op == "<":
                return esq_int < dir_int
            if op == ">":
                return esq_int > dir_int
            if op == "<=":
                return esq_int <= dir_int
            return esq_int >= dir_int

        if op in _OPERADORES_IGUALDADE:
            if type(esq) is not type(dir_):
                raise ErroSemantico(
                    f"Tipo incompatível na comparação '{op}': "
                    f"não é permitido comparar '{self._nome_tipo(esq)}' com '{self._nome_tipo(dir_)}'.",
                    linha=no.linha,
                )
            if op == "==":
                return esq == dir_
            return esq != dir_

        raise ErroSemantico(f"Operador binário desconhecido: '{op}'.", linha=no.linha)

    def _exigir_int(self, valor: Valor, contexto: str, linha: Optional[int]) -> int:
        if isinstance(valor, bool) or not isinstance(valor, int):
            raise ErroSemantico(
                f"Tipo incompatível em {contexto}: esperado 'int', obtido '{self._nome_tipo(valor)}'.",
                linha=linha,
            )
        return valor

    def _exigir_bool(self, valor: Valor, contexto: str, linha: Optional[int]) -> bool:
        if not isinstance(valor, bool):
            raise ErroSemantico(
                f"Tipo incompatível em {contexto}: esperado 'bool', obtido '{self._nome_tipo(valor)}'.",
                linha=linha,
            )
        return valor

    @staticmethod
    def _divisao_inteira(dividendo: int, divisor: int) -> int:
        quociente = abs(dividendo) // abs(divisor)
        if (dividendo < 0) ^ (divisor < 0):
            return -quociente
        return quociente

    @staticmethod
    def _nome_tipo(valor: Valor) -> str:
        return "bool" if isinstance(valor, bool) else "int"

    @staticmethod
    def _formatar_valor(valor: Valor) -> str:
        if isinstance(valor, bool):
            return "true" if valor else "false"
        return str(valor)