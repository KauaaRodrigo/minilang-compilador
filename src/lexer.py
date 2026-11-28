"""Lexer da MiniLang baseado em um AFD (autômato finito determinístico) explícito.

O reconhecimento é dirigido por uma TABELA DE TRANSIÇÕES (dicionário
TRANSICOES) derivada à mão das expressões regulares de cada token
(ver docs/gramatica.md, seção "Lexer", e docs/relatorio.pdf).

Estratégia: maior correspondência (maximal munch). A partir do estado inicial
o autômato consome caracteres enquanto houver transição; ao parar, olha o
estado em que está:
  * estado de aceitação  -> emite o token (ou descarta, se for branco/comentário);
  * estado de erro/não aceitação -> LexError com a mensagem associada ao estado.
"""
from dataclasses import dataclass

# --------------------------------------------------------------------------
# Classes de caracteres (o alfabeto Σ particionado)
# --------------------------------------------------------------------------
LETRA, DIGITO, ESPACO, NL = "LETRA", "DIGITO", "ESPACO", "NL"
OUTRO = "OUTRO"  # qualquer caractere fora de Σ (ex.: @)


def classe(c: str) -> str:
    if c.isascii() and (c.isalpha() or c == "_"):
        return LETRA
    if c in "0123456789":
        return DIGITO
    if c in " \t\r":
        return ESPACO
    if c == "\n":
        return NL
    if c in "+-*/<>=!;(){}":
        return c          # símbolos têm classe própria (o próprio caractere)
    return OUTRO


# --------------------------------------------------------------------------
# Estados do AFD
# --------------------------------------------------------------------------
S0 = "S0"                       # estado inicial
# aceitação -> tipo de token (None = descartado: brancos/comentários)
ACEITACAO = {
    "ID": "ID",
    "INT": "INT",
    "PLUS": "+", "MINUS": "-", "STAR": "*", "SLASH": "/",
    "LT": "<", "LE": "<=", "GT": ">", "GE": ">=",
    "ASSIGN": "=", "EQ": "==", "NEQ": "!=",
    "SEMI": ";", "LPAR": "(", "RPAR": ")", "LBRACE": "{", "RBRACE": "}",
    "WS": None,                 # sequência de brancos
    "LINE_COMMENT": None,       # // ... (até o fim da linha)
    "BLOCK_END": None,          # /* ... */
}
# estados de NÃO aceitação que carregam um diagnóstico
ERROS_ESTADO = {
    "BANG": "'!' isolado (esperado '!=')",
    "E_NUM": "número malformado",
    "BLOCK": "comentário de bloco não fechado",
    "BLOCK_STAR": "comentário de bloco não fechado",
}

# --------------------------------------------------------------------------
# Tabela de transições  δ(estado, classe) -> estado   (parcial)
# --------------------------------------------------------------------------
TRANSICOES: dict[tuple[str, str], str] = {}


def _t(origem, classes, destino):
    for c in classes:
        TRANSICOES[(origem, c)] = destino


# estado inicial
_t(S0, [LETRA], "ID")
_t(S0, [DIGITO], "INT")
_t(S0, [ESPACO, NL], "WS")
_t(S0, ["+"], "PLUS")
_t(S0, ["-"], "MINUS")
_t(S0, ["*"], "STAR")
_t(S0, ["/"], "SLASH")
_t(S0, ["<"], "LT")
_t(S0, [">"], "GT")
_t(S0, ["="], "ASSIGN")
_t(S0, ["!"], "BANG")
_t(S0, [";"], "SEMI")
_t(S0, ["("], "LPAR")
_t(S0, [")"], "RPAR")
_t(S0, ["{"], "LBRACE")
_t(S0, ["}"], "RBRACE")
# identificadores e números
_t("ID", [LETRA, DIGITO], "ID")
_t("INT", [DIGITO], "INT")
_t("INT", [LETRA], "E_NUM")           # 1x  -> erro léxico
_t("E_NUM", [LETRA, DIGITO], "E_NUM")  # consome o resto do "lexema" malformado
# brancos
_t("WS", [ESPACO, NL], "WS")
# operadores de 2 caracteres
_t("LT", ["="], "LE")
_t("GT", ["="], "GE")
_t("ASSIGN", ["="], "EQ")
_t("BANG", ["="], "NEQ")
# '/' : divisão ou início de comentário
_t("SLASH", ["/"], "LINE_COMMENT")
_t("SLASH", ["*"], "BLOCK")
# comentário de linha: qualquer coisa exceto \n
_todas = [LETRA, DIGITO, ESPACO, OUTRO] + list("+-*/<>=!;(){}")
_t("LINE_COMMENT", _todas, "LINE_COMMENT")
# comentário de bloco
_t("BLOCK", [c for c in _todas + [NL] if c != "*"], "BLOCK")
_t("BLOCK", ["*"], "BLOCK_STAR")
_t("BLOCK_STAR", ["*"], "BLOCK_STAR")
_t("BLOCK_STAR", ["/"], "BLOCK_END")
_t("BLOCK_STAR", [c for c in _todas + [NL] if c not in "*/"], "BLOCK")

PALAVRAS_RESERVADAS = {
    "if": "if", "else": "else", "while": "while", "for": "for",
    "print": "print", "true": "true", "false": "false",
}


# --------------------------------------------------------------------------
# Tokens e erros
# --------------------------------------------------------------------------
@dataclass(frozen=True)
class Token:
    tipo: str      # 'ID', 'INT', 'EOF' ou o próprio símbolo/palavra reservada
    lexema: str
    linha: int
    coluna: int

    def __repr__(self):
        return f"Token({self.tipo!r}, {self.lexema!r}, {self.linha}:{self.coluna})"


class LexError(Exception):
    def __init__(self, mensagem: str, linha: int, coluna: int):
        super().__init__(f"Erro léxico na linha {linha}, coluna {coluna}: {mensagem}")
        self.mensagem, self.linha, self.coluna = mensagem, linha, coluna


# --------------------------------------------------------------------------
# Lexer
# --------------------------------------------------------------------------
class Lexer:
    def __init__(self, fonte: str):
        self.fonte = fonte
        self.erros: list[LexError] = []

    def tokenize(self, recuperar: bool = False) -> list[Token]:
        """Retorna a lista de tokens terminada por EOF.

        recuperar=False: levanta LexError no primeiro erro.
        recuperar=True : modo pânico - registra o erro em self.erros, descarta o
                         lexema inválido e continua (diagnóstico de vários erros).
        """
        fonte, n = self.fonte, len(self.fonte)
        i, linha, col = 0, 1, 1
        tokens: list[Token] = []
        self.erros = []

        while i < n:
            estado, j = S0, i
            while j < n:                                   # maior correspondência
                prox = TRANSICOES.get((estado, classe(fonte[j])))
                if prox is None:
                    break
                estado, j = prox, j + 1

            lexema = fonte[i:j]
            if estado in ACEITACAO:
                tipo = ACEITACAO[estado]
                if tipo == "ID":
                    tipo = PALAVRAS_RESERVADAS.get(lexema, "ID")
                if tipo is not None:
                    tokens.append(Token(tipo, lexema, linha, col))
            else:
                if estado == S0:           # nenhum caractere consumido
                    j = i + 1
                    lexema = fonte[i]
                    msg = f"caractere inválido {lexema!r}"
                elif estado == "E_NUM":
                    msg = f"número malformado {lexema!r} (identificador não pode começar com dígito)"
                elif estado in ("BLOCK", "BLOCK_STAR"):
                    msg = "comentário de bloco não fechado (esperado '*/')"
                else:
                    msg = f"{ERROS_ESTADO[estado]}: {lexema!r}"
                erro = LexError(msg, linha, col)
                if not recuperar:
                    raise erro
                self.erros.append(erro)

            # atualiza posição (linha/coluna) com o trecho consumido
            for ch in fonte[i:j]:
                if ch == "\n":
                    linha, col = linha + 1, 1
                else:
                    col += 1
            i = j

        tokens.append(Token("EOF", "", linha, col))
        return tokens


def tokenize(fonte: str, recuperar: bool = False) -> list[Token]:
    return Lexer(fonte).tokenize(recuperar)


def tabela_de_transicoes_md() -> str:
    """Gera a tabela de transições em Markdown (usada em docs/gramatica.md)."""
    estados = [S0, "ID", "INT", "E_NUM", "WS", "LT", "GT", "ASSIGN", "BANG", "SLASH",
               "LINE_COMMENT", "BLOCK", "BLOCK_STAR"]
    cols = [LETRA, DIGITO, ESPACO, NL, "+", "-", "*", "/", "<", ">", "=", "!",
            ";", "(", ")", "{", "}", OUTRO]
    nome = {LETRA: "letra", DIGITO: "dígito", ESPACO: "esp/tab", NL: "\\n", OUTRO: "outro"}
    linhas = ["| estado | " + " | ".join(f"`{nome.get(c, c)}`" for c in cols) + " |",
              "|---|" + "---|" * len(cols)]
    for e in estados:
        cel = [TRANSICOES.get((e, c), "—") for c in cols]
        linhas.append(f"| `{e}` | " + " | ".join(cel) + " |")
    return "\n".join(linhas)


if __name__ == "__main__":
    import sys
    texto = open(sys.argv[1], encoding="utf-8").read() if len(sys.argv) > 1 else sys.stdin.read()
    for t in tokenize(texto):
        print(t)
