"""Gera os diagramas da AST (docs/diagrams/*.dot) e, se o binário `dot` do
Graphviz estiver instalado, os respectivos .svg e .png.

Uso (na raiz do repositório):  python scripts/gerar_diagramas.py
Não requer o pacote Python `graphviz`; apenas o programa `dot` (opcional).
"""

import shutil
import subprocess
import sys
from pathlib import Path

RAIZ = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(RAIZ))

from src.ast_nodes import (  # noqa: E402
    Atribuicao, Bloco, For, If, LiteralInt, OperacaoBinaria, Print, Programa,
    Variavel, While, gerar_dot,
)

SAIDA = RAIZ / "docs" / "diagrams"


def _mais_um(nome: str) -> Atribuicao:
    return Atribuicao(nome, OperacaoBinaria(Variavel(nome), "+", LiteralInt(1)))


# Programa de referência do enunciado (idêntico ao de tests/validos/test_ast.py).
PROGRAMA_LACO = Programa([
    Atribuicao("x", LiteralInt(10)),
    Atribuicao("y", OperacaoBinaria(LiteralInt(2), "*",
                                    OperacaoBinaria(Variavel("x"), "+", LiteralInt(5)))),
    While(OperacaoBinaria(Variavel("x"), ">", LiteralInt(0)),
          Bloco([Print(Variavel("x")),
                 Atribuicao("x", OperacaoBinaria(Variavel("x"), "-", LiteralInt(1)))])),
    Atribuicao("soma", LiteralInt(0)),
    For(Atribuicao("i", LiteralInt(0)),
        OperacaoBinaria(Variavel("i"), "<", LiteralInt(5)),
        _mais_um("i"),
        Bloco([Atribuicao("soma", OperacaoBinaria(Variavel("soma"), "+", Variavel("i")))])),
    If(OperacaoBinaria(Variavel("soma"), ">", LiteralInt(20)),
       Bloco([Print(Variavel("soma"))]),
       Bloco([Print(LiteralInt(0))])),
])

DIAGRAMAS = {
    "ast_1_mais_2_vezes_3": OperacaoBinaria(
        LiteralInt(1), "+", OperacaoBinaria(LiteralInt(2), "*", LiteralInt(3))),
    "ast_parenteses_1_mais_2_vezes_3": OperacaoBinaria(
        OperacaoBinaria(LiteralInt(1), "+", LiteralInt(2)), "*", LiteralInt(3)),
    "ast_programa_laco": PROGRAMA_LACO,
}


def main() -> None:
    SAIDA.mkdir(parents=True, exist_ok=True)
    dot = shutil.which("dot")
    for nome, no in DIAGRAMAS.items():
        arq = SAIDA / f"{nome}.dot"
        arq.write_text(gerar_dot(no), encoding="utf-8")
        print("escrito:", arq.relative_to(RAIZ))
        if dot:
            for fmt in ("svg", "png"):
                subprocess.run([dot, f"-T{fmt}", str(arq), "-o", str(SAIDA / f"{nome}.{fmt}")], check=True)
        else:
            print("  (binário 'dot' não encontrado: .svg/.png não regenerados)")


if __name__ == "__main__":
    main()
