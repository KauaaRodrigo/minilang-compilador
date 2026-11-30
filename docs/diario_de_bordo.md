# Diário de bordo | MiniLang

**Disciplina:** Linguagens Formais e Compiladores — UNIT  
**Projeto:** Desenvolvimento da linguagem MiniLang  
**Integrantes:** Samy Rocha Guilherme Dos Santos, Ramiro Goes Lisboa e Kauã Rodrigo  
**Repositório:** https://github.com/KauaaRodrigo/minilang-compilador  

## Evidências para conciliação

Esta seção reúne as principais alterações efetivamente registradas no repositório, organizadas cronologicamente. Além dos commits individuais, foram registrados os momentos em que as alterações foram integradas à branch principal por meio de pull requests.

### 1. Histórico de alterações e contribuições

| Data e horário (Brasília) | Integrante / autor registrado | Commit / registro | Alteração realizada |
|---|---|---|---|
| 27/11/2026 — 21:23:55 | Ramiro Goes Lisboa (Ramiro1221) | 1e177f4 | Criação da gramática formal EBNF e dos exemplos válidos e inválidos da MiniLang. |
| 27/11/2026 — 21:27:37 | Ramiro Goes Lisboa (Ramiro1221) | 2726d26 | Implementação do lexer com AFD, testes léxicos e inclusão do diagrama do autômato e do relatório inicial. |
| 27/11/2026 — 21:30:37 | Ramiro Goes Lisboa (Ramiro1221) | c6e515d | Complementação da gramática com a seção referente ao lexer. |
| 27/11/2026 — 21:32:18 | Ramiro Goes Lisboa (Ramiro1221) | f61b3b2 | Inclusão do arquivo requirements.txt, inicialmente com a dependência escrita como pyteste. |
| 29/11/2026 — 16:48:40 | Kauã Rodrigo (KauaaRodrigo) | 77b1384 | Implementação da AST, validação estrutural, representação textual, geração DOT, testes e diagramas. |
| 29/11/2026 — 16:49:06 | Integração por Kauã Rodrigo | PR #1 / 968fcae | Integração das alterações da AST e dos diagramas à branch principal. |
| 29/11/2026 — 18:01:38 | Integração por Kauã Rodrigo | PR #2 / 8997542 | Integração da implementação do interpretador à branch principal. |
| 29/11/2026 — 18:02:02 | Kauã Rodrigo (KauaaRodrigo) | 40d48b5 | Implementação do interpretador e dos testes válidos e inválidos correspondentes. |
| 29/11/2026 — 19:19:04 | Samy Rocha Guilherme Dos Santos (SamyGuilherme) | fd30102 | Atualização do README, documentação da equipe, complemento da declaração de IA e correção de pyteste para pytest. |
| 29/11/2026 — 19:19:57 | Samy Rocha Guilherme Dos Santos (SamyGuilherme) | 452cda6 | Integração inicial do parser e da execução de arquivos MiniLang, com alterações em src/parser.py, src/interpreter.py e criação de src/__main__.py. |
| 29/11/2026 — 19:20:31 | Samy Rocha Guilherme Dos Santos (SamyGuilherme) | 2f384d2 | Ampliação dos testes de erros léxicos, sintáticos e semânticos e criação dos testes de limite de iterações e laços infinitos. |
| 29/11/2026 — 19:20:41 | Samy Rocha Guilherme Dos Santos (SamyGuilherme) | 73092d3 | Inclusão e revisão de testes válidos para o parser e para os comandos de repetição. |
| 29/11/2026 — 19:20:52 | Samy Rocha Guilherme Dos Santos (SamyGuilherme) | 6ed960a | Publicação do catálogo de erros, diário de bordo e documento de validação dos itens F e G. |
| 29/11/2026 — 19:21:39 | Integração por SamyGuilherme | PR #3 / e85acf1 | Integração dos itens F e G à branch principal. |
| 29/11/2026 — 19:23:11 | SamyGuilherme | e58b308 | Atualização do README, com revisão dos integrantes e das informações sobre o vídeo. |
| 29/11/2026 — 19:26:34 | SamyGuilherme | 83547d5 | Limpeza e ajustes adicionais no README. |
| 29/11/2026 — 19:35:25 | Integração por Kauã Rodrigo | PR #5 / 75d7f28 | Integração da segunda revisão do README. |
| 29/11/2026 — 19:36:25 | Integração por Kauã Rodrigo | PR #4 / c35191b | Integração dos ajustes anteriores do README. |
| 29/11/2026 — 20:14:51 | Integração por Kauã Rodrigo | PR #6 / 0c920fc | Integração da implementação da análise sintática e dos respectivos documentos e diagramas. |
| 29/11/2026 — 20:15:16 | Kauã Rodrigo (KauaaRodrigo) | 4d58cef | Registro da implementação do parser, da documentação de análise sintática, das árvores sintáticas e da atualização do relatório. |
| 29/11/2026 — 20:22 | Kauã Rodrigo (KauaaRodrigo) | 630c5fc | Atualização dos nomes no diário de bordo. |
| 29/11/2026 — noite | Grupo, com apoio do Claude Opus 5.5 | auditoria | Correções após a auditoria do repositório (interpretador, documentação, relatório reorganizado, diário). Lista completa em `docs/validacao.md`. |

### 2. Arquivos efetivamente modificados por integrante

**Ramiro Goes Lisboa — itens A e B**

Os registros de 27/11/2026 mostram as seguintes alterações:

* docs/gramatica.md — definição da gramática EBNF, alfabeto, tokens, precedência, associatividade e restrições semânticas.
* exemplos/programa_valido.ml — criação de um programa de referência com atribuições, expressões, while, for e if/else.
* exemplos/programa_invalido.ml — criação de exemplo com erro sintático em um laço for.
* src/lexer.py — implementação do analisador léxico.
* tests/validos/test_lexer_valido.py — testes de entradas léxicas válidas.
* tests/invalidos/test_lexer_invalido.py — testes de entradas léxicas inválidas.
* afd_lexer.png — diagrama do autômato finito determinístico.
* relatorio.pdf — relatório inicial.
* requirements.txt — inclusão da dependência de testes.

O commit c6e515d complementou posteriormente a documentação da gramática com informações sobre o lexer.

**Kauã Rodrigo — itens C, D e E**

Os registros de 29/11/2026 mostram as seguintes alterações:

* src/ast_nodes.py — implementação dos nós da árvore sintática abstrata.
* tests/validos/test_ast.py — testes unitários da AST.
* scripts/gerar_diagramas.py — script para geração dos diagramas.
* docs/diagrams/ast_1_mais_2_vezes_3.dot
* docs/diagrams/ast_1_mais_2_vezes_3.png
* docs/diagrams/ast_1_mais_2_vezes_3.svg
* docs/diagrams/ast_parenteses_1_mais_2_vezes_3.dot
* docs/diagrams/ast_parenteses_1_mais_2_vezes_3.png
* docs/diagrams/ast_parenteses_1_mais_2_vezes_3.svg
* docs/diagrams/ast_programa_laco.dot
* docs/diagrams/ast_programa_laco.png
* docs/diagrams/ast_programa_laco.svg
* src/interpreter.py — implementação do interpretador.
* tests/validos/test_interpreter_valido.py — testes de execução válida.
* tests/invalidos/test_interpreter_invalido.py — testes de execução inválida.
* docs/analise_sintatica.md — documentação da análise sintática.
* scripts/gerar_arvores_sintaticas.py — script de geração das árvores sintáticas.
* Arquivos .dot, .png, .svg e .txt em docs/diagrams/, com representações de expressões, for, while e agrupamentos por parênteses.
* docs/relatorio.pdf — atualização do relatório com a análise sintática.

**Samy Rocha Guilherme Dos Santos — itens F e G e integração**

Os registros de 29/11/2026 mostram as seguintes alterações:

* src/parser.py — integração inicial do parser.
* src/__main__.py — criação da entrada para execução de arquivos MiniLang.
* src/interpreter.py — ajustes de integração e validação do limite de iterações.
* tests/validos/test_lacos.py — testes de laços com diferentes quantidades de iterações.
* tests/validos/test_parser_valido.py — testes de programas sintaticamente válidos.
* tests/invalidos/test_parser_invalido.py — testes de erros sintáticos.
* tests/invalidos/test_lexer_invalido.py — ampliação dos testes de erros léxicos.
* tests/invalidos/test_interpreter_invalido.py — ampliação dos testes de erros semânticos.
* tests/invalidos/test_laco_infinito.py — testes específicos de limite de iterações e laços infinitos.
* README.md — instruções de instalação, execução, testes e organização do projeto.
* requirements.txt — correção da dependência pyteste para pytest.
* declaracao_IA.md — complemento das informações referentes ao uso de inteligência artificial.
* docs/relatorio.pdf — atualização do relatório.
* docs/diario_de_bordo.md — criação e organização do diário.
* docs/validacao.md — documentação das alterações, decisões técnicas e resultados dos testes.

### 3. Pull requests e integração

O histórico também registra as seguintes integrações:

| PR | Título | Responsável pela abertura | Resultado |
|---|---|---|---|
| #1 | AST e diagramas do MiniLang | Ramiro1221 | Integrado à main |
| #2 | Implementação do interpretador | Ramiro1221 | Integrado à main |
| #3 | Entrega dos itens F e G da MiniLang | SamyGuilherme | Integrado à main |
| #4 | Ajustes no README | SamyGuilherme | Integrado à main |
| #5 | Limpeza do README | SamyGuilherme | Integrado à main |
| #6 | Implementação do parser — Letra C | Kauã Rodrigo | Integrado à main |

As integrações demonstram que o desenvolvimento foi realizado em partes e posteriormente reunido na branch principal. Também houve revisão e ajustes de documentação depois da integração dos itens F e G.

### 4. Evidências de validação

O arquivo docs/validacao.md registra as seguintes execuções:

| Cenário documentado | Testes aprovados | Testes reprovados |
|---|---|---|
| Base existente, após instalação do pytest | 77 | 0 |
| Somente os novos casos | 34 | 0 |
| Suíte integrada | 111 | 0 |
| Suíte integrada em ordem embaralhada, semente 29 | 111 | 0 |
| Após o item C (commit 4d58cef) | 155 | 0 |
| Após as correções da auditoria, em Python 3.10, 3.11, 3.12 e 3.13 | 157 | 0 |

A documentação também registra 13 subtestes aprovados à parte.

Entre os comportamentos cobertos estão:

* Reconhecimento de tokens válidos e identificação de caracteres inválidos.
* Verificação da estrutura sintática dos comandos.
* Identificação de cláusulas ausentes em comandos for.
* Verificação de variáveis não inicializadas.
* Identificação de condições com tipos incompatíveis.
* Verificação de divisão por zero.
* Execução de laços while com zero, uma e várias iterações.
* Execução de laços for com zero, uma e várias iterações.
* Verificação da ordem de inicialização, condição, corpo e atualização dos laços.
* Identificação de laços infinitos por meio do limite de iterações.
* Verificação das mensagens de erro e da saída parcial em situações inválidas.

As quatro primeiras linhas referem-se à revisão 6ed960a; as duas últimas, às revisões posteriores. Os resultados são os registrados no documento de validação da entrega. A contagem deve ser novamente executada após qualquer alteração posterior no código.

### 5. Evidências de utilização de inteligência artificial

A declaração `declaracao_IA.md` registra as seguintes utilizações de ferramentas de IA:

* Itens C, D e E — Claude (Anthropic, Claude Opus 5.5): apoio na implementação do parser, da AST e do interpretador. No item C, reestruturação do parser, diagnósticos sintáticos, testes, árvores sintáticas e `docs/analise_sintatica.md`. No item D, a declaração também registra a revisão do bloqueio de `bool` em `LiteralInt`, do escape de quebra de linha no DOT e da manutenção da estrutura de `For`.
* Itens F e G — OpenAI Codex (GPT-6): integração do parser e da execução de arquivos, ampliação dos testes e documentação dos itens F e G.
* Revisão da entrega, 29/11/2026 — Claude (Anthropic, Claude Opus 5.5): auditoria do repositório, correção do estouro de recursão do interpretador, redação das seções D e E e da fundamentação teórica do relatório, e reorganização do PDF.
* Itens A e B — Claude (Anthropic, Claude Sonnet 5.5): apoio a Ramiro no desenvolvimento da gramática e do lexer. A mensagem do commit `1e177f4` contém, por engano, um trecho dessa conversa.

## Semana 1

| Campo | Registro do grupo |
|---|---|
| Período e objetivos | Etapa inicial de preparação do projeto. O objetivo era compreender a proposta da atividade, estudar os fundamentos de linguagens formais e compiladores e entender quais componentes seriam necessários para construir a MiniLang. O período exato precisa ser conciliado com o calendário da disciplina. |
| Atividades desenvolvidas | A equipe precisava compreender como uma linguagem de programação é processada e quais etapas seriam necessárias para transformar o código-fonte em instruções executáveis. O estudo dos conceitos de alfabeto, tokens, gramática, análise léxica, análise sintática, árvore sintática e interpretação serviu como base para o planejamento. |
| Arquivos modificados e commits | Não foram identificados commits no histórico consultado que possam ser atribuídos com segurança a esta semana. |
| Testes realizados e resultados | Não há registro de execução de testes associado a este período no histórico disponível. |
| Problemas encontrados | A principal dificuldade prevista nesta etapa era compreender a relação entre os diferentes componentes de um compilador e como organizar o projeto para que as etapas fossem compatíveis. |
| Soluções adotadas e justificativa | A equipe organizou as responsabilidades por partes do trabalho, buscando separar as tarefas sem perder a visão geral da arquitetura da linguagem. |
| Participação e responsabilidades dos três integrantes | Ramiro ficou responsável pelas questões A e B; Kauã, pelas questões C, D e E; e Samy, pelas questões F e G. A distribuição foi utilizada como referência para organizar o desenvolvimento posterior. |
| Utilização de IA, ferramenta e finalidade | Não há evidência no histórico do repositório que permita associar uma ferramenta específica a esta semana. |
| Revisões humanas, responsáveis e evidências | Sem registro no repositório para esta semana. |

## Semana 2

| Campo | Registro do grupo |
|---|---|
| Período e objetivos | Etapa de planejamento da linguagem e aprofundamento dos conceitos necessários para a implementação. O objetivo era transformar os requisitos do trabalho em uma estrutura que pudesse ser desenvolvida e testada. |
| Atividades desenvolvidas | A equipe precisava definir quais construções seriam suportadas pela MiniLang, como atribuições, operações matemáticas, expressões booleanas, condicionais e estruturas de repetição. Também era necessário compreender a importância da gramática e da definição dos tokens para que a implementação tivesse regras claras. |
| Arquivos modificados e commits | Não foram identificados commits que possam ser atribuídos com segurança a esta semana. As primeiras alterações verificáveis no histórico disponível aparecem em 27/11/2026. |
| Testes realizados e resultados | Não há resultados de testes associados especificamente a este período no histórico consultado. |
| Problemas encontrados | Um dos desafios do planejamento era garantir que a gramática, a estrutura da AST e o interpretador utilizassem regras compatíveis. Também seria necessário prever como os erros seriam identificados e apresentados. |
| Soluções adotadas e justificativa | A equipe manteve a divisão das responsabilidades e organizou o desenvolvimento em componentes. A separação entre análise léxica, análise sintática, representação interna, interpretação e validação permitiu trabalhar em partes que posteriormente seriam integradas. |
| Participação e responsabilidades dos três integrantes | Ramiro concentrou-se nas questões A e B; Kauã, nas questões C, D e E; e Samy, nas questões F e G. A integração entre as partes permaneceu como responsabilidade compartilhada. |
| Utilização de IA, ferramenta e finalidade | Não há evidência suficiente para registrar ferramenta, modelo ou finalidade específica nesta semana. |
| Revisões humanas, responsáveis e evidências | A confirmação das atividades de planejamento e dos estudos realizados depende do relato dos três integrantes. O histórico Git não permite estabelecer datas ou horários dessas atividades. |

## Semana 3

| Campo | Registro do grupo |
|---|---|
| Período e objetivos | Marcos de desenvolvimento verificáveis em 27/11/2026. O objetivo era estabelecer a definição formal da linguagem, implementar o reconhecimento dos elementos do código-fonte e preparar os exemplos necessários para demonstrar o funcionamento da MiniLang. A correspondência exata com a semana letiva deve ser confirmada pelo grupo. |
| Atividades desenvolvidas | Nesta etapa, o desenvolvimento passou a gerar os primeiros componentes verificáveis no repositório. Ramiro registrou a definição da gramática EBNF, os exemplos válidos e inválidos e a implementação do lexer com autômato finito determinístico. Também foram adicionados testes para entradas válidas e inválidas. A gramática recebeu posteriormente uma seção complementar sobre o lexer. |
| Arquivos modificados e commits | 27/11/2026, 21:23:55 — Ramiro (1e177f4): docs/gramatica.md, exemplos/programa_invalido.ml e exemplos/programa_valido.ml. 21:27:37 — Ramiro (2726d26): afd_lexer.png, relatorio.pdf, src/__init__.py, src/lexer.py, tests/__init__.py, tests/invalidos/test_lexer_invalido.py e tests/validos/test_lexer_valido.py. 21:30:37 — Ramiro (c6e515d): atualização de docs/gramatica.md com a seção do lexer. 21:32:18 — Ramiro (f61b3b2): criação de requirements.txt. |
| Testes realizados e resultados | Foram criados testes para o reconhecimento de tokens válidos e inválidos. O histórico de validação posterior registra uma base de 77 testes aprovados após a instalação da dependência correta. Não há um resultado de execução independente associado a cada commit desta semana. |
| Problemas encontrados | Durante a preparação do ambiente, foi identificada uma inconsistência no nome da dependência registrada em requirements.txt: o arquivo foi inicialmente criado com pyteste, embora a suíte utilizasse pytest. A incompatibilidade foi corrigida posteriormente, em 29/11/2026. |
| Soluções adotadas e justificativa | A gramática foi documentada em EBNF, com separação das produções e definição dos níveis de precedência e associatividade. O lexer foi implementado para reconhecer os tokens e registrar posições, permitindo que as etapas posteriores recebessem informações estruturadas. A inclusão de exemplos válidos e inválidos facilitou a verificação do comportamento esperado. |
| Participação e responsabilidades dos três integrantes | Ramiro: contribuições diretamente comprovadas nos commits de gramática, exemplos, lexer, testes léxicos, diagrama e relatório. Kauã: sua responsabilidade estava concentrada nas questões C, D e E, mas não há commit identificado nesta data. Samy: sua responsabilidade estava concentrada nas questões F e G, mas não há commit identificado nesta data. A ausência de commit não permite concluir que não houve atividades fora do repositório. |
| Utilização de IA, ferramenta e finalidade | Claude (Anthropic, Claude Sonnet 5.5), usado por Ramiro como apoio na gramática e no lexer. A mensagem do commit `1e177f4` contém, por engano, um trecho dessa conversa. |
| Revisões humanas, responsáveis e evidências | Os commits de Ramiro constituem evidência das alterações publicadas. A revisão humana dos testes e a validação individual das decisões técnicas precisam ser confirmadas pelo grupo. |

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
| Revisões humanas, responsáveis e evidências | Registrado na declaração: revisão do item (d) (bloqueio de `bool` em `LiteralInt`, escape `\n` no DOT, `For` sem *desugaring*, validada com 14 testes). Kauã Rodrigo revisou a AST e o interpretador (itens d e e), inclusive o bloqueio de `bool` em `LiteralInt`, o `For` com quatro campos e a validação de `max_iteracoes`; Samy Rocha Guilherme Dos Santos revisou a integração do parser e a execução de arquivos, inclusive o menos unário como `0 - e`. Kauã também revisou o parser do item (c) e as correções da auditoria de 29/11. Em todos os casos a revisão consistiu em ler o código e executar a suíte (157 aprovados ao final), e as alterações foram aceitas. |

## Considerações finais

Ao longo do desenvolvimento da MiniLang, conseguimos transformar os conceitos estudados na disciplina de Linguagens Formais e Compiladores em uma implementação prática, composta por diferentes etapas que precisaram funcionar de maneira integrada.

O histórico do repositório demonstra a evolução do projeto desde a definição da gramática e a implementação do lexer até a construção da AST, do interpretador, do parser e dos testes. Também demonstra que o trabalho foi desenvolvido em partes e que as alterações foram posteriormente reunidas na branch principal por meio de pull requests.

Uma das principais dificuldades foi garantir a compatibilidade entre os componentes. A implementação de cada parte precisava respeitar as regras definidas anteriormente, pois um problema na identificação dos tokens ou na análise sintática poderia comprometer a execução do programa.

Outro aprendizado importante foi perceber que os testes precisam verificar não apenas situações em que tudo funciona corretamente, mas também os casos em que o programa recebe instruções inválidas. Os testes de erros léxicos, sintáticos e semânticos, além dos testes de laços e limites de iteração, ajudaram a verificar esses comportamentos.

Também reconhecemos que a organização do grupo poderia ter sido melhor ao longo do período disponível. O histórico mostra uma concentração significativa de alterações nos dias 27 e 29 de novembro de 2026. Isso exigiu maior dedicação na reta final, principalmente na integração, na documentação e na preparação dos materiais de entrega.

Apesar dessa dificuldade, a divisão das responsabilidades permitiu que cada integrante contribuísse com partes diferentes do projeto. A integração dessas contribuições foi essencial para chegar à implementação final.

Concluímos o trabalho com uma compreensão mais ampla do funcionamento de uma linguagem de programação e da relação entre gramática, análise léxica, análise sintática, AST, interpretação, testes e tratamento de erros.

O desenvolvimento também mostrou a importância de manter um histórico de alterações, documentar decisões técnicas e validar o comportamento do programa antes da entrega.
