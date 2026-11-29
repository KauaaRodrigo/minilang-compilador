# Diagnóstico e validação dos itens F e G

## Ponto de partida

O ZIP identifica a revisão 89975420de6d07b13ecd638c1c1412125ff330af do repositório KauaaRodrigo/minilang-compilador. O histórico consultado registra gramática/exemplos (1e177f4), lexer (2726d26), AST (77b1384) e interpretador (40d48b5). O PDF na raiz continha três páginas sobre análise léxica. Seus 45 testes históricos não são a contagem da revisão atual. Havia exemplos, diagramas DOT/PNG/SVG e testes diretos dos componentes. A AST do interpretador era construída à mão nos testes. Faltavam parser, execução de arquivos, catálogo integrado, diário e análise crítica. O README continha apenas o título.

## Inventário das alterações

| Caminho | Decisão e efeito |
|---|---|
| src/parser.py (novo) | Descida recursiva com um token de antecipação. As repetições aritméticas acumulam a árvore à esquerda. Os níveis de igualdade e ordem aceitam um operador cada, como na EBNF. O menos unário usa zero menos o operando. |
| src/__main__.py (novo) | Conecta leitura UTF-8, lexer, parser e interpretação. Converte exceções da linguagem em diagnóstico no terminal. |
| src/interpreter.py | Restringe max_iteracoes a inteiro não negativo. O construtor anterior aceitou 1.5 e infinito em reprodução isolada. Infinito tornava inatingível a guarda. A ordem dos laços e o limite padrão foram preservados. |
| requirements.txt | Corrige pyteste para pytest, já importado na suíte. |
| tests/invalidos/test_lexer_invalido.py | Fortalece três casos existentes com mensagens completas. |
| tests/invalidos/test_interpreter_invalido.py | Adiciona cinco programas desde a fonte com mensagens exatas e aplica uma guarda de teste aos laços infinitos preexistentes. |
| tests/invalidos/test_parser_invalido.py (novo) | Dez combinações de token esperado, encontrado e posição. Inclui as três cláusulas obrigatórias do for. |
| tests/invalidos/test_laco_infinito.py (novo) | Testa exceção, saída parcial, estado, limite zero e configuração. Uma subclasse de teste limita avaliações e delega a execução ao interpretador real. |
| tests/validos/test_parser_valido.py (novo) | Verifica forma da árvore, agrupamento, menos unário, blocos, booleanos e exemplo do vídeo. |
| tests/validos/test_lacos.py (novo) | Exercita 0, 1 e 4 voltas desde a fonte com limite exato. A atualização lê uma variável criada pelo corpo. |
| README.md e declaracao_IA.md | Instruções de execução, autoria rastreável e pendências da equipe. |
| docs/relatorio.pdf (novo) | Catálogo com diagnósticos reproduzidos, estratégias, análise crítica de duas páginas e seção léxica original em anexo. |
| docs/diario_de_bordo.md e este documento (novos) | Evidências e instruções de reprodução. |

## Execuções verificadas

| Cenário | Aprovados | Reprovados | Subtestes aprovados à parte |
|---|---:|---:|---:|
| Base intacta após instalar pytest | 77 | 0 | 8 |
| Apenas os casos novos | 34 | 0 | 5 |
| Suíte integrada | 111 | 0 | 13 |
| Mesmos 111 identificadores em ordem embaralhada, semente 29 | 111 | 0 | 13 |

O primeiro comando falhou por ausência do pytest no ambiente. Após instalar o pacote correto, todos os casos de base passaram. Um aviso de depreciação do plugin externo anyio apareceu com carregamento automático habilitado. A suíte também passou sem carregar plugins externos. Cada caso parametrizado conta como um teste. Os subtestes de unittest já pertencem aos respectivos testes.

```sh
python -m pytest -q
python -m pytest -q tests/invalidos
python -m pytest -q tests/validos/test_lacos.py tests/invalidos/test_laco_infinito.py
python -m pytest -q tests/validos/test_parser_valido.py tests/validos/test_lacos.py tests/invalidos/test_parser_invalido.py tests/invalidos/test_laco_infinito.py tests/invalidos/test_interpreter_invalido.py::TestDiagnosticosDesdeFonte
```

Para reproduzir a verificação de ordem com pytest 9, execute este trecho Python na raiz:

```python
import random
import subprocess
import sys

cmd = [sys.executable, "-m", "pytest", "--disable-plugin-autoload"]
coleta = subprocess.check_output(cmd + ["--collect-only", "-q"], text=True)
casos = [linha for linha in coleta.splitlines() if "::" in linha]
random.Random(29).shuffle(casos)
subprocess.run(cmd + ["-q", *casos], timeout=30, check=True)
```

A verificação em duas ordens oferece evidência de isolamento. Cada teste de execução cria sua máquina. Testes finitos e execuções em ordem diferente não constituem prova geral de correção. O limite é local a cada ativação de laço, não um orçamento global de tempo ou memória. O parser usa a pilha do Python para construções aninhadas. O intérprete dá linha, sem coluna, nos erros semânticos. O parser para no primeiro erro. A documentação de A a E preexistente e as exigências de vídeo, postagem e revisão individual devem ser conferidas pelo trio antes da submissão.
