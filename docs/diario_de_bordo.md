# Diário de bordo | MiniLang

O histórico disponível comprova marcos, mas não informa em que semana letiva ocorreram as atividades. Vincular cada evidência à semana correta é responsabilidade do trio. Um commit não comprova reunião, duração ou divisão de tarefas.

**Integrantes:** Samy Rocha Guilherme Dos Santos, Ramiro Goes Lisboa e Kauã Rodrigo.

## Evidências para conciliação

| Origem | Registro verificável |
|---|---|
| Git, 27/11/2026 (horário de Brasília) | 1e177f4 introduz gramática/exemplos, 2726d26 registra lexer/testes, c6e515d documenta a seção do lexer e f61b3b2 adiciona requirements. |
| Git, 29/11/2026 (Brasília) | 77b1384 registra AST e diagramas. 40d48b5 registra o interpretador. A cópia anexada corresponde ao merge 8997542. |
| Declaração original | Registra a revisão do bloqueio de bool, do escape de rótulo DOT e da estrutura de For. Nome da ferramenta anterior em aberto. |
| Sessão com o Codex, 29/11/2026 | Codex (GPT-6) integrou o parser, validou as mensagens, corrigiu o limite e a dependência de testes e produziu documentação. Base: 77 aprovados. Entrega: 111 aprovados (contagem da revisão 6ed960a). Arquivos e comandos em validacao.md. Revisão humana desta entrega em aberto. |
| Item (c), 29/11/2026 (commit 4d58cef) | Claude (Anthropic, Claude Opus 5.5) reestruturou o parser, ampliou os testes de parsing, gerou as árvores `docs/diagrams/arvore_*` e redigiu `docs/analise_sintatica.md`. Suíte: 155 aprovados. Revisão humana em aberto (ver declaracao_IA.md). |
| Revisão da entrega, 29/11/2026 | Claude (Anthropic, Claude Opus 5.5) auditou o repositório, corrigiu o estouro de recursão do interpretador, redigiu as seções (d), (e) e a fundamentação teórica do relatório e reorganizou o PDF. Suíte: 157 aprovados. Revisão humana em aberto (ver declaracao_IA.md e validacao.md). |

No histórico Git, o autor registrado para 1e177f4 e 2726d26 é Ramiro1221. O autor registrado para 77b1384 e 40d48b5 é Kauã Rodrigo. Os merges 968fcae e 8997542 identificam as branches de origem Ramiro1221/Letra-D e Ramiro1221/Letra-E. Esses metadados documentam as contribuições visíveis no Git. A distribuição das tarefas fora do repositório depende do relato de cada integrante.

Os registros consultados concentram-se em duas datas. O modelo abaixo permite completar o que de fato ocorreu usando anotações, versões e confirmações dos integrantes. Preservar lacunas quando não houver registro.

## Semana 1

| Campo | Registro do grupo |
|---|---|
| Período e objetivos | PENDENTE DE PREENCHIMENTO PELO GRUPO |
| Atividades desenvolvidas | PENDENTE DE PREENCHIMENTO PELO GRUPO |
| Arquivos modificados e commits | PENDENTE DE PREENCHIMENTO PELO GRUPO |
| Testes realizados e resultados | PENDENTE DE PREENCHIMENTO PELO GRUPO |
| Problemas encontrados | PENDENTE DE PREENCHIMENTO PELO GRUPO |
| Soluções adotadas e justificativa | PENDENTE DE PREENCHIMENTO PELO GRUPO |
| Participação e responsabilidades dos três integrantes | PENDENTE DE PREENCHIMENTO PELO GRUPO |
| Utilização de IA, ferramenta e finalidade | PENDENTE DE PREENCHIMENTO PELO GRUPO |
| Revisões humanas, responsáveis e evidências | PENDENTE DE PREENCHIMENTO PELO GRUPO |

## Semana 2

| Campo | Registro do grupo |
|---|---|
| Período e objetivos | PENDENTE DE PREENCHIMENTO PELO GRUPO |
| Atividades desenvolvidas | PENDENTE DE PREENCHIMENTO PELO GRUPO |
| Arquivos modificados e commits | PENDENTE DE PREENCHIMENTO PELO GRUPO |
| Testes realizados e resultados | PENDENTE DE PREENCHIMENTO PELO GRUPO |
| Problemas encontrados | PENDENTE DE PREENCHIMENTO PELO GRUPO |
| Soluções adotadas e justificativa | PENDENTE DE PREENCHIMENTO PELO GRUPO |
| Participação e responsabilidades dos três integrantes | PENDENTE DE PREENCHIMENTO PELO GRUPO |
| Utilização de IA, ferramenta e finalidade | PENDENTE DE PREENCHIMENTO PELO GRUPO |
| Revisões humanas, responsáveis e evidências | PENDENTE DE PREENCHIMENTO PELO GRUPO |

## Semana 3

| Campo | Registro do grupo |
|---|---|
| Período e objetivos | PENDENTE DE PREENCHIMENTO PELO GRUPO |
| Atividades desenvolvidas | PENDENTE DE PREENCHIMENTO PELO GRUPO |
| Arquivos modificados e commits | PENDENTE DE PREENCHIMENTO PELO GRUPO |
| Testes realizados e resultados | PENDENTE DE PREENCHIMENTO PELO GRUPO |
| Problemas encontrados | PENDENTE DE PREENCHIMENTO PELO GRUPO |
| Soluções adotadas e justificativa | PENDENTE DE PREENCHIMENTO PELO GRUPO |
| Participação e responsabilidades dos três integrantes | PENDENTE DE PREENCHIMENTO PELO GRUPO |
| Utilização de IA, ferramenta e finalidade | PENDENTE DE PREENCHIMENTO PELO GRUPO |
| Revisões humanas, responsáveis e evidências | PENDENTE DE PREENCHIMENTO PELO GRUPO |

## Semana 4

| Campo | Registro do grupo |
|---|---|
| Período e objetivos | 25/11 a 29/11/2026. Construir a MiniLang de ponta a ponta (itens a a g) e preparar a entrega e o vídeo (item h). |
| Atividades desenvolvidas | (a) gramática EBNF, precedência e exemplos; (b) lexer com AFD e testes; (c) parser descendente recursivo e árvores sintáticas; (d) AST e diagramas; (e) interpretador e tabela de símbolos; (f) catálogo de erros; (g) testes de laços, relatório e diário. Item (h), vídeo: em produção em 29/11. |
| Arquivos modificados e commits | 27/11, Ramiro1221: `1e177f4` gramática e exemplos (`docs/gramatica.md`, `exemplos/`); `2726d26` lexer e testes (`src/lexer.py`, `tests/*/test_lexer_*`); `c6e515d` seção Lexer; `f61b3b2` requirements. 29/11, Kauã Rodrigo: `77b1384` AST e diagramas (`src/ast_nodes.py`, `tests/validos/test_ast.py`, PR #1); `40d48b5` interpretador (`src/interpreter.py`, PR #2); `4d58cef` parser do item (c) (`src/parser.py`, testes de parsing, `docs/analise_sintatica.md`). 29/11, SamyGuilherme: `452cda6` integração do parser e `src/__main__.py`; `fd30102` dependência de testes; `2f384d2` e `73092d3` testes de diagnósticos e laços; `6ed960a` catálogo, diário e validação (PR #3); `e58b308` e `83547d5` README. |
| Testes realizados e resultados | `python -m pytest -q`: 77 aprovados após lexer, AST e interpretador (`8997542`); 111 após os itens (f) e (g) (`6ed960a`); 155 após o item (c) (`4d58cef`); 157 após as correções de 29/11, sem reprovações, em Python 3.10 a 3.13. `python -m src exemplos/programa_valido.ml` imprime 30, 10 a 1 e 0; `programa_invalido.ml` retorna código 1 com "Erro sintático na linha 6, coluna 19: esperado ';', encontrado ')'." |
| Problemas encontrados | (1) `requirements.txt` com "pyteste" em vez de `pytest`; (2) `max_iteracoes` aceitava `1.5` e `float("inf")`, e com infinito o limite de laço nunca era atingido; (3) no `for` mal formado, o parser dizia "esperado 'ID'" em vez de "esperado atribuição"; (4) aninhamento profundo derrubava o parser, e somas com ~500 parcelas derrubavam o interpretador, com *traceback* do Python; (5) a mensagem do commit `1e177f4` saiu com texto de chat colado por engano. |
| Soluções adotadas e justificativa | (1) dependência corrigida, senão a suíte não roda (regra 10); (2) exigir `int` não negativo, com testes para `1.5`, infinito, zero e limite exato; (3) mensagem alinhada à produção `laco_for`, que espera uma atribuição; (4) `RecursionError` convertido em `ErroSintatico`/`ErroSemantico`, com testes, para o usuário receber um diagnóstico da linguagem; (5) histórico mantido como está e uso de IA registrado em `declaracao_IA.md`. |
| Participação e responsabilidades dos três integrantes | Ramiro Goes Lisboa: itens (a) e (b). Kauã Rodrigo: itens (c), (d) e (e). Samy Rocha Guilherme Dos Santos: itens (f) e (g), integração do parser à execução de arquivos e README. |
| Utilização de IA, ferramenta e finalidade | Claude (Anthropic, Claude Opus 5.5): apoio nos itens (c), (d) e (e); revisão e correção da entrega em 29/11. OpenAI Codex (GPT-6): integração do parser, execução de arquivos, testes e documentação dos itens (f) e (g). Detalhes em `declaracao_IA.md`. |
| Revisões humanas, responsáveis e evidências | Registrado na declaração: revisão do item (d) (bloqueio de `bool` em `LiteralInt`, escape `\n` no DOT, `For` sem *desugaring*, validada com 14 testes). PREENCHER: quem revisou cada item, o que conferiu e qual teste ou execução comprova. |
