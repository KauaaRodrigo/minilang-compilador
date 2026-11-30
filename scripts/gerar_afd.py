"""Gera o diagrama do AFD do lexer (docs/diagrams/afd_lexer.dot e, se o
programa `dot` do Graphviz estiver instalado, .svg e .png) a partir da própria
tabela TRANSICOES de src/lexer.py. Assim a figura do relatório não pode
divergir do código: cada estado do dicionário vira um nó, inclusive os oito
estados de símbolo único (PLUS, MINUS, STAR, SEMI, LPAR, RPAR, LBRACE, RBRACE),
que são distintos porque emitem tokens diferentes.

Uso (na raiz do repositório):  python scripts/gerar_afd.py
"""

import shutil
import subprocess
import sys
from collections import defaultdict
from pathlib import Path

RAIZ = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(RAIZ))

from src.lexer import (  # noqa: E402
    ACEITACAO, DIGITO, ERROS_ESTADO, ESPACO, LETRA, NL, OUTRO, S0, TRANSICOES,
)

SAIDA = RAIZ / "docs" / "diagrams"
TODAS = [LETRA, DIGITO, ESPACO, NL, OUTRO] + list("+-*/<>=!;(){}")
NOMES = {LETRA: "letra", DIGITO: "dígito", ESPACO: "esp/tab", NL: "\\\\n", OUTRO: "outro"}


def _rotulo(classes: list[str]) -> str:
    conj = set(classes)
    faltam = [c for c in TODAS if c not in conj]
    if len(faltam) <= 2 and len(conj) > 4:
        return "exceto " + " ".join(NOMES.get(c, c) for c in faltam)
    return ", ".join(NOMES.get(c, c) for c in TODAS if c in conj)


def estados() -> list[str]:
    vistos = {S0}
    for (origem, _), destino in TRANSICOES.items():
        vistos.update((origem, destino))
    return sorted(vistos, key=lambda e: (e != S0, e))


def gerar_dot() -> str:
    arestas: dict[tuple[str, str], list[str]] = defaultdict(list)
    for (origem, cls), destino in TRANSICOES.items():
        arestas[(origem, destino)].append(cls)

    linhas = [
        "digraph AFD {",
        '  rankdir=LR; nodesep=0.18; ranksep=0.55;',
        '  node [fontname="DejaVu Sans", fontsize=10, shape=circle, margin=0.02];',
        '  edge [fontname="DejaVu Sans", fontsize=8];',
        '  inicio [shape=point, width=0.08];',
        f"  inicio -> {S0};",
    ]
    for e in estados():
        if e in ACEITACAO:
            token = ACEITACAO[e]
            sub = "descartado" if token is None else f"token {token}"
            linhas.append(f'  {e} [shape=doublecircle, label="{e}\\n{sub}"];')
        elif e in ERROS_ESTADO:
            linhas.append(f'  {e} [style=dashed, color=red, fontcolor=red];')
        else:
            linhas.append(f"  {e};")
    for (origem, destino), classes in arestas.items():
        rotulo = _rotulo(classes).replace('"', '\\"')
        linhas.append(f'  {origem} -> {destino} [label="{rotulo}"];')
    linhas.append("}")
    return "\n".join(linhas) + "\n"


def main() -> None:
    SAIDA.mkdir(parents=True, exist_ok=True)
    arquivo = SAIDA / "afd_lexer.dot"
    arquivo.write_text(gerar_dot(), encoding="utf-8")
    print(f"{arquivo.relative_to(RAIZ)}  ({len(estados())} estados)")
    dot = shutil.which("dot")
    if dot is None:
        print("Graphviz não encontrado: apenas o .dot foi gerado.")
        return
    for formato in ("svg", "png"):
        destino = arquivo.with_suffix(f".{formato}")
        opcoes = ["-Gdpi=200"] if formato == "png" else []
        subprocess.run([dot, f"-T{formato}", *opcoes, str(arquivo), "-o", str(destino)], check=True)
        print(destino.relative_to(RAIZ))


if __name__ == "__main__":
    main()
