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
| tests/invalidos/test_parser_invalido.py (novo) | Dez combinações de token esperado, encontrado e posição (na revisão 6ed960a; no item (c), commit 4d58cef, o arquivo passou a 33 testes, 26 deles casos parametrizados de laços e expressões mal formados). Inclui as três cláusulas obrigatórias do for. |
| tests/invalidos/test_laco_infinito.py (novo) | Testa exceção, saída parcial, estado, limite zero e configuração. Uma subclasse de teste limita avaliações e delega a execução ao interpretador real. |
| tests/validos/test_parser_valido.py (novo) | Verifica forma da árvore, agrupamento, menos unário, blocos, booleanos e exemplo do vídeo. |
| tests/validos/test_lacos.py (novo) | Exercita 0, 1 e 4 voltas desde a fonte com limite exato. A atualização lê uma variável criada pelo corpo. |
| README.md e declaracao_IA.md | Instruções de execução, autoria rastreável e pendências da equipe. |
| docs/relatorio.pdf (novo) | Catálogo com diagnósticos reproduzidos, estratégias, análise crítica de duas páginas e seção léxica original em anexo. |
| docs/diario_de_bordo.md e este documento (novos) | Evidências e instruções de reprodução. |

## Execuções verificadas

As contagens abaixo referem-se à revisão 6ed960a. Após o item (c) (commit 4d58cef) a suíte passou a 155 testes e, após as correções de 29/11/2026 registradas no fim deste documento, a 157.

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

## Correções após a auditoria (29/11/2026)

Uma auditoria do repositório na revisão 630c5fc (feita com Claude, Anthropic, Claude Opus 5.5; ver `declaracao_IA.md`) identificou 25 problemas (E01 a E25). As correções abaixo foram feitas na mesma data. Trechos sem problema foram preservados; nas seções do relatório que já existiam, o texto foi transcrito para Markdown sem alteração, exceto nos pontos listados.

| ID | Problema | Ação |
|---|---|---|
| E01 | Relatório sem as seções dos itens (d) e (e) | Redigidas `docs/relatorio/03_ast.md` (definição dos nós, diagrama da AST com laço, árvore concreta × abstrata, Proposição 5) e `docs/relatorio/04_interpretador.md` (tabela de símbolos, semântica operacional de cada comando, Teorema 6). **Revisão humana pendente.** |
| E02 | Vídeo ausente | **Não corrigível aqui.** O README tem agora um campo "Vídeo: PENDENTE" para o link. |
| E03 | Diário em branco | Preenchido pelo grupo (revisão de Samy, branch `SamyGuilherme-patch-4`), convertido para tabelas Markdown e combinado com a Semana 4 detalhada. Falta registrar as revisões humanas. |
| E04 | Ferramenta do item (d) não informada | Preenchida pelo grupo: Claude (Anthropic, Claude Opus 5.5), também usado no item (e), agora declarado. |
| E05 | Análise crítica em voz de IA e sem revisão humana | Removida a dêixis "nesta sessão" (agora "na sessão de 29/11/2026"). Os casos concretos, o revisor e o motivo de cada reescrita **só o grupo pode fornecer**. |
| E06 | Histórico Git concentrado em ~47 h | **Não corrigível** (e não deve ser reescrito). |
| E07 | Mensagem do commit 1e177f4 indica uso de IA não declarado | Grupo confirmou: Claude Sonnet 5.5 nos itens (a) e (b); declarado em `declaracao_IA.md`, README e diário. Histórico não reescrito. |
| E08 | README sem declaração de IA | Seção de IA acrescentada ao README, com link para `declaracao_IA.md`. |
| E09 | Diário sem o uso de IA do item (c) e com contagem antiga | Duas linhas acrescentadas à tabela de evidências; a contagem 111 foi marcada como da revisão 6ed960a. |
| E10 | `RecursionError` com somas de ~500 parcelas | `Interpretador.interpretar` converte o estouro em `ErroSemantico`; dois testes novos (API e terminal); limitação (iv) em `analise_sintatica.md` e "Limites da adequação" na seção (e). |
| E11 | Falta seção explícita de fundamentação teórica | Subseção "Fundamentação teórica" no item (g), conceito a conceito, indicando aplicação ou descarte. O item (g) continua com menos de 3 páginas. |
| E12 | Contagens desatualizadas (77 → 111, 45, "dez combinações") | Cada número foi mantido e datado pela revisão; a contagem atual (157) foi acrescentada. |
| E13 | `relatorio.pdf` da raiz era só a seção léxica antiga | Agora é cópia do relatório completo, refeita automaticamente por `scripts/gerar_relatorio.py`. |
| E14 | Teorema 3 dizia "maior prefixo aceito" | Reescrito: maior prefixo com δ definida, erro sem retrocesso, com o exemplo `a /* b`. |
| E15 | Nomes divergentes e "Guiherme" | README e diário usam "Samy Rocha Guilherme Dos Santos, Ramiro Goes Lisboa e Kauã Rodrigo"; vírgula antes de "e" removida. **Grafia a confirmar pela integrante.** |
| E16 | Proposição 1 sem condição de profundidade | Condição acrescentada, com remissão à limitação (ii). |
| E17 | "Exigência" de usar só a biblioteca padrão | Reescrito como decisão do grupo ligada à regra 10. |
| E18 | "de 13 para ~30 estados" | "de 26 para cerca de 53 estados (27 prefixos)". |
| E19 | Figura do AFD fundia 8 estados | Figura regenerada a partir de `TRANSICOES` (`scripts/gerar_afd.py`, `docs/diagrams/afd_lexer.*`), com os 26 estados; `afd_lexer.png` da raiz removido. |
| E20 | "ver §4" em `gramatica.md` | "ver §3". |
| E21 | Resquícios "entregue à parte" e H1 no meio de `gramatica.md` | Observação reescrita; seção renomeada para "## 5. Lexer". |
| E22 | `\n` dentro de `esp/tab` | `\n` descrito como classe separada. |
| E23 | Σ’ indefinido | Substituído por U (todos os caracteres), definido abaixo da tabela. |
| E24 | Modelo "GPT-6" impreciso | **Não corrigível aqui** (só o grupo sabe o nome exato exibido na ferramenta). |
| E25 | Relatório com três estilos, sem capa, sumário e referências | Relatório único gerado de Markdown por `python scripts/gerar_relatorio.py`: capa e sumário; o relatório de 2 a 3 páginas do item (g) nas páginas 1–3; depois os apêndices técnicos exigidos pelos itens (b) a (f); por fim, as referências (com edição e editora, M6). |

Correções adicionais encontradas durante a revisão: (1) a limitação de aninhamento do parser é de 54 parênteses (cerca de 250 blocos), não "cerca de 100", em Python 3.10 a 3.13; texto e comentário de `src/parser.py` corrigidos; (2) `gramatica.md` §3 passa a especificar que `/` trunca em direção a zero (M1); (3) na seção léxica, "S0 →ID→ ID" foi corrigido para "S0 —letra→ ID".

Execuções após as correções (ambientes virtuais limpos, pytest 9.2.0): Python 3.10.20, 3.11.18, 3.12.3 e 3.13.18 → **157 passed, 13 subtests passed** em todos. A ordem embaralhada (semente 29, procedimento acima) também passa. Os dois exemplos continuam produzindo a saída descrita no README.

## Segunda auditoria (29/11/2026, após o merge do PR #9)

Verificações: suíte completa; análise estática com pyright (modo `standard`, o mesmo de `.vscode/settings.json`) e pyflakes; 70 000 entradas aleatórias (sopa de tokens, sopa de caracteres e programas estruturados) passadas por lexer, parser, interpretador e árvore concreta, procurando qualquer exceção que não fosse `LexError`, `ErroSintatico` ou `ErroSemantico` (nenhuma encontrada); regeneração dos diagramas (saídas textuais idênticas); conferência de README, declaração, diário e validação.

| Problema | Arquivo | Correção |
|---|---|---|
| Teste do terminal falhava no Windows com `WinError 6` (o processo filho herdava o stdin capturado pelo pytest). Pela regra 10, testes que não rodam podem zerar a nota. | `tests/invalidos/test_interpreter_invalido.py` | `stdin=subprocess.DEVNULL` na chamada a `subprocess.run`. |
| 8 erros de tipo apontados pelo Pylance/pyright: acesso a `token.lexema` sem descartar `None`, atributo `nao_terminal` atribuído a função, chamada de método possivelmente `None`, retorno `Optional` em `arvore_sintatica`, chave `None` em `CORES_PAPEL.get`. Nenhum mudava o comportamento, mas apareciam como erro no editor. | `src/parser.py` | Verificações explícitas de `None` (`if token is not None`), `setattr`, guarda em `analisar` e `arvore_sintatica`, `papel or ""`. |
| 2 erros de tipo: `.expressao` acessado em `Comando` sem verificar que é `Print`. | `tests/validos/test_parser_valido.py` | `assert isinstance(comando, Print)` antes do acesso. |
| Import não usado (`Comando`). | `src/interpreter.py` | Removido. |
| `afd_lexer.png` antigo, com os 8 estados fundidos (E19), voltou à raiz no merge da branch `Letra-C`. | raiz | Removido de novo; a figura correta está em `docs/diagrams/afd_lexer.png`. |

Resultado: pyright 0 erros, pyflakes 0 avisos, 157 testes aprovados em Python 3.10 a 3.13 (Linux) e 3.14 (Windows).

Revisões humanas registradas pelo grupo após esta auditoria: Kauã Rodrigo (AST e interpretador; casos 1, 2 e 4 do relatório) e Samy Rocha Guilherme Dos Santos (integração do parser; caso 3), por leitura do código e execução da suíte. Os quatro casos do relatório, a declaração e a Semana 4 do diário foram atualizados com essas informações.
