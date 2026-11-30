"""Gera docs/relatorio.pdf a partir de uma única fonte em Markdown.

Estrutura:
  Relatório (item g, 2 a 3 páginas, numeradas a partir de 1):
     docs/relatorio/06_analise_critica.md
  Apêndices técnicos (o que os itens b a f mandam incluir no PDF):
  b) docs/relatorio/01_analise_lexica.md
  c) docs/analise_sintatica.md
  d) docs/relatorio/03_ast.md
  e) docs/relatorio/04_interpretador.md
  f) docs/relatorio/05_catalogo_erros.md
  Referências: docs/relatorio/07_referencias.md

Requisitos: pandoc e XeLaTeX (TeX Live). Antes de gerar, rode
`python scripts/gerar_afd.py`, `python scripts/gerar_diagramas.py` e
`python scripts/gerar_arvores_sintaticas.py` se o código mudou.

Também copia o resultado para relatorio.pdf, na raiz (regra 8f do enunciado).

Uso (na raiz do repositório):  python scripts/gerar_relatorio.py
"""

import os
import re
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

RAIZ = Path(__file__).resolve().parent.parent
DOCS = RAIZ / "docs"
FONTE = DOCS / "relatorio"
# Primeiro o relatório de 2 a 3 páginas do item (g); depois, como apêndices,
# as seções técnicas que os itens (b) a (f) mandam incluir em docs/relatorio.pdf.
RELATORIO = FONTE / "06_analise_critica.md"
APENDICES = [
    FONTE / "01_analise_lexica.md",
    DOCS / "analise_sintatica.md",
    FONTE / "03_ast.md",
    FONTE / "04_interpretador.md",
    FONTE / "05_catalogo_erros.md",
]
REFERENCIAS = FONTE / "07_referencias.md"
SEPARADOR = r"""
\newpage
\thispagestyle{plain}
\vspace*{0.3\textheight}
\begin{center}
{\Huge\bfseries Apêndices técnicos\par}
\vspace{1em}
{\large Seções exigidas pelos itens (b) a (f) em \texttt{docs/relatorio.pdf}\par}
\end{center}
\addcontentsline{toc}{section}{Apêndices técnicos (itens b a f)}
\newpage
"""

CABECALHO = r"""
\usepackage{float}
\floatplacement{figure}{H}
\usepackage{fancyhdr}
\pagestyle{fancy}
\fancyhf{}
\fancyhead[L]{\small MiniLang --- Projeto da Unidade II}
\fancyhead[R]{\small\nouppercase{\leftmark}}
\fancyfoot[C]{\thepage}
\renewcommand{\headrulewidth}{0.4pt}
\fancypagestyle{plain}{\fancyhf{}\fancyfoot[C]{\thepage}\renewcommand{\headrulewidth}{0pt}}
\usepackage{etoolbox}
\AtBeginEnvironment{longtable}{\small}
\renewcommand{\arraystretch}{1.15}
\usepackage{caption}
\captionsetup[figure]{labelformat=empty,font=small}
% permite quebrar nomes longos de testes/funções em sublinhados
\DeclareRobustCommand{\_}{\textunderscore\allowbreak}
"""


def sem_front_matter(texto: str) -> str:
    """Remove o bloco YAML inicial (título de arquivo avulso)."""
    return re.sub(r"\A---\n.*?\n---\n", "", texto, flags=re.S)


def main() -> int:
    if shutil.which("pandoc") is None or shutil.which("xelatex") is None:
        print("É preciso ter pandoc e xelatex instalados.", file=sys.stderr)
        return 1
    with tempfile.TemporaryDirectory() as tmp:
        tmp = Path(tmp)
        def ler(arquivo: Path) -> str:
            texto = arquivo.read_text(encoding="utf-8").replace("\r\n", "\n")
            return sem_front_matter(texto).strip() + "\n\n\\newpage\n"

        partes = ["\\newpage\n\\pagenumbering{arabic}\n", ler(RELATORIO), SEPARADOR]
        partes += [ler(arquivo) for arquivo in APENDICES]
        partes.append(ler(REFERENCIAS))
        entrada = tmp / "relatorio.md"
        entrada.write_text("\n".join(partes), encoding="utf-8")
        cabecalho = tmp / "cabecalho.tex"
        cabecalho.write_text(CABECALHO, encoding="utf-8")
        comando = [
            "pandoc", str(entrada),
            "--from", "markdown+pipe_tables+grid_tables+subscript+superscript+tex_math_dollars",
            "--pdf-engine=xelatex",
            f"--resource-path={FONTE}{os.pathsep}{DOCS}",
            "--include-in-header", str(cabecalho),
            "--include-before-body", str(FONTE / "capa.tex"),
            "--toc", "--toc-depth=2",
            "-V", "documentclass=article",
            "-V", "papersize=a4",
            "-V", "fontsize=11pt",
            "-V", "lang=pt-BR",
            "-V", "geometry=margin=2.3cm",
            "-V", "mainfont=DejaVu Sans",
            "-V", "sansfont=DejaVu Sans",
            "-V", "monofont=DejaVu Sans Mono",
            "-V", "monofontoptions=Scale=0.86",
            "-V", "colorlinks=true",
            "-V", "linkcolor=black",
            "-V", "toccolor=black",
            "-V", "title-meta=MiniLang — Relatório final",
            "-V", "author-meta=Samy Rocha Guilherme Dos Santos; Ramiro Goes Lisboa; Kauã Rodrigo",
            "-o", str(DOCS / "relatorio.pdf"),
        ]
        subprocess.run(comando, check=True, cwd=RAIZ)
    # Regra 8(f) do enunciado: o PDF do relatório também é anexado na raiz.
    # A cópia é refeita a cada geração para nunca divergir de docs/relatorio.pdf.
    shutil.copyfile(DOCS / "relatorio.pdf", RAIZ / "relatorio.pdf")
    print("docs/relatorio.pdf gerado (cópia em relatorio.pdf, na raiz).")
    return 0


if __name__ == "__main__":
    sys.exit(main())
