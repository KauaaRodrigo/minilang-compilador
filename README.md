# MiniLang | Linguagens Formais e Compiladores · UNIT

Compilador-intérprete didático em Python. A partir da raiz, com Python 3.10 ou superior, use um ambiente virtual e execute:

```sh
python -m pip install -r requirements.txt
python -m pytest -q
python -m src exemplos/programa_valido.ml
python -m src exemplos/programa_invalido.ml
```

O exemplo válido imprime 30, os números de 10 a 1 e 0, um por linha. O inválido escreve em stderr e retorna código 1. O núcleo usa a biblioteca padrão. O pytest executa tanto os testes parametrizados quanto os de unittest. Ambiente verificado: Python 3.12.14 e pytest 9.2.0. Em 29/11/2026 a suíte também foi executada em ambientes virtuais limpos com Python 3.10.20, 3.11.18, 3.12.3 e 3.13.18 (pytest 9.2.0), e no Windows com Python 3.14.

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
- [Relatório: análise léxica, sintática, AST, interpretador, catálogo de erros e análise crítica](docs/relatorio.pdf) (gerado por `python scripts/gerar_relatorio.py`)
- [Diário de bordo semanal](docs/diario_de_bordo.md)
- [Diagnóstico, alterações e reprodução dos testes](docs/validacao.md)

## Equipe, vídeo e IA

**Integrantes**

- Samy Rocha Guilherme Dos Santos
- Ramiro Goes Lisboa
- Kauã Rodrigo

**Vídeo:** PENDENTE — inserir aqui o link público (ou publicar `docs/apresentacao.mp4`).

**Uso de IA generativa** (detalhes, etapas e revisão humana em [`declaracao_IA.md`](declaracao_IA.md)):

- Itens (a) e (b), gramática e lexer: Claude (Anthropic, Claude Sonnet 5.5).
- Itens (c), (d) e (e), parser, AST e interpretador, e revisão/correção da entrega em 29/11/2026: Claude (Anthropic, Claude Opus 5.5).
- Integração do parser, execução de arquivos e itens (f) e (g): OpenAI Codex (GPT-6).
