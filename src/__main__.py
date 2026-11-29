"""Execução de um arquivo MiniLang: python -m src arquivo.ml."""
import argparse
import sys
from pathlib import Path

from src.interpreter import ErroSemantico, Interpretador
from src.lexer import LexError
from src.parser import ErroSintatico, parse


def main():
    argumentos = argparse.ArgumentParser(description="Executa um programa MiniLang.")
    argumentos.add_argument("arquivo", type=Path)
    arquivo = argumentos.parse_args().arquivo
    try:
        programa = parse(arquivo.read_text(encoding="utf-8"))
        Interpretador(emitir_stdout=True).interpretar(programa)
    except (OSError, UnicodeError, LexError, ErroSintatico, ErroSemantico) as erro:
        print(erro, file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
