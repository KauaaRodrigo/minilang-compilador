"""Gera as árvores sintáticas CONCRETAS do item (c) a partir do próprio parser.

Saída em docs/diagrams/arvore_*.{txt,dot} e, se o `dot` do Graphviz estiver
instalado, .svg e .png. Uso (na raiz):  python scripts/gerar_arvores_sintaticas.py

As árvores de expressão são completas (um nó por produção aplicada). As dos
laços têm as cadeias de produções unitárias abreviadas (A ⇒⁺ B) para caber
na página; o texto .txt completo de cada uma também é gravado.
"""
import shutil
import subprocess
import sys
from pathlib import Path

RAIZ = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(RAIZ))

from src.parser import (arvore_para_dot, arvore_sintatica,  # noqa: E402
                        compactar_cadeias, formatar_arvore)

SAIDA = RAIZ / "docs" / "diagrams"

CASOS = [
    ("arvore_1_mais_2_vezes_3", "1 + 2 * 3", "expressao", False),
    ("arvore_parenteses_1_mais_2_vezes_3", "(1 + 2) * 3", "expressao", False),
    ("arvore_while", "while (x > 0) { x = x - 1; }", "comando", True),
    ("arvore_for", "for (i = 0; i < 3; i = i + 1) { print(i); }", "comando", True),
]


def main() -> None:
    SAIDA.mkdir(parents=True, exist_ok=True)
    tem_dot = shutil.which("dot") is not None
    for nome, fonte, simbolo, compactar in CASOS:
        arvore = arvore_sintatica(fonte, simbolo)
        (SAIDA / f"{nome}.txt").write_text(
            f"// {fonte}\n{formatar_arvore(arvore)}\n", encoding="utf-8")
        desenho = compactar_cadeias(arvore) if compactar else arvore
        dot = SAIDA / f"{nome}.dot"
        dot.write_text(arvore_para_dot(desenho) + "\n", encoding="utf-8")
        if tem_dot:
            for formato in ("svg", "png"):
                extra = ["-Gdpi=170"] if formato == "png" else []
                subprocess.run(["dot", f"-T{formato}", *extra, str(dot), "-o",
                                str(dot.with_suffix(f".{formato}"))], check=True)
        print(f"{nome}: {fonte}")
    if not tem_dot:
        print("Graphviz ausente: apenas .txt e .dot foram gerados.")


if __name__ == "__main__":
    main()
