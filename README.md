# MiniLang | Linguagens Formais e Compiladores · UNIT

Compilador-intérprete didático em Python. A partir da raiz, com Python 3.10 ou superior, use um ambiente virtual e execute:

```sh
python -m pip install -r requirements.txt
python -m pytest -q
python -m src exemplos/programa_valido.ml
python -m src exemplos/programa_invalido.ml
```

O exemplo válido imprime 30, os números de 10 a 1 e 0, um por linha. O inválido escreve em stderr e retorna código 1. O núcleo usa a biblioteca padrão. O pytest executa tanto os testes parametrizados quanto os de unittest. Ambiente verificado: Python 3.12.14 e pytest 9.2.0.

## Organização

O lexer produz tokens com posição. O parser consome os tokens e constrói a AST. O interpretador percorre a árvore, atualiza a tabela global e registra a saída. Para uso em Python:

```python
from src.parser import parse
from src.interpreter import Interpretador

maquina = Interpretador(max_iteracoes=3)
assert maquina.interpretar(parse("for(i=0;i<3;i=i+1){print(i);}")) == ["0", "1", "2"]
```

- [Gramática e tokens](docs/gramatica.md)
- [Análise sintática — item (c)](docs/analise_sintatica.md) (árvores geradas por `python scripts/gerar_arvores_sintaticas.py`)
- [Relatório integrado, catálogo e análise crítica](docs/relatorio.pdf)
- [Diário de quatro semanas](docs/diario_de_bordo.md)
- [Diagnóstico, alterações e reprodução dos testes](docs/validacao.md)

## Equipe, vídeo e IA

**Integrantes**

- Samy Rocha Guiherme Dos Santos
- Ramiro Goes Lisboa
- Kauã Rodrigo
