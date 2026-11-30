# Declaração de Uso de Inteligência Artificial Generativa

Em conformidade com a **Portaria CNPq nº 2.664, de 6 de março de 2026** (Art. 9º, I, alíneas c e d)
e as normas da disciplina Linguagens Formais e Compiladores (UNIT), declaramos abaixo o uso
de ferramentas de Inteligência Artificial Generativa (IAG) como apoio ao desenvolvimento:

| Ferramenta e Versão/Modelo | Etapa do Projeto | Finalidade Específica | Revisão e Validação Humana |
| :--- | :--- | :--- | :--- |
| Claude (Anthropic, Claude Opus 5.5) | Item (d) — AST | Estruturação inicial de `ast_nodes.py`, suíte `test_ast.py` e geração DOT | Verificado bloqueio de `bool` em `LiteralInt`, correção de escape \n no DOT, manutenção de `For` sem desugaring e validação com 14 testes unitários |
| Claude (Anthropic, Claude Opus 5.5) | Item (e) — Interpretador | Apoio na implementação de `interpreter.py` (tabela de símbolos e execução dos comandos) | Revisado por Kauã Rodrigo: leitura do código e execução da suíte de testes |

Os integrantes assumem integral responsabilidade técnica e intelectual por todo o código,
documentação e justificativas formais entregues neste repositório, estando aptos a defendê-los
individualmente na arguição oral.

## Complemento desta entrega

OpenAI Codex (GPT-6) examinou a cópia do projeto, implementou o parser e a execução de arquivos, elaborou testes e documentação dos itens F e G. Os testes automatizados e os dois exemplos foram executados na sessão de 29/11/2026. Revisão humana: Samy Rocha Guilherme Dos Santos revisou a integração do parser e a execução de arquivos (inclusive o menos unário como `0 - e`), e Kauã Rodrigo revisou a validação de `max_iteracoes` no interpretador, ambos lendo o código e executando a suíte de testes; as alterações foram aceitas. A ferramenta do item D foi identificada na tabela acima. A declaração anterior sobre a AST foi preservada.

## Complemento do item (c) — análise sintática

Claude (Anthropic, modelo Claude Opus 5.5) foi usado em 29/11/2026 para: (i) reestruturar `src/parser.py` com um método por não terminal da EBNF e a geração opcional da árvore sintática concreta; (ii) converter estouro de recursão em `ErroSintatico`; (iii) trocar o diagnóstico "esperado 'ID'" por "esperado atribuição" nas cláusulas do `for`; (iv) ampliar `tests/validos/test_parser_valido.py` e `tests/invalidos/test_parser_invalido.py`; (v) gerar os diagramas `docs/diagrams/arvore_*` com `scripts/gerar_arvores_sintaticas.py`; e (vi) redigir a seção "Análise sintática" (`docs/analise_sintatica.md`, incluída em `docs/relatorio.pdf`). Revisão humana: Kauã Rodrigo, responsável pelo item (c), leu o código e as justificativas e executou a suíte de testes; as alterações foram aceitas.

## Complemento — revisão e correção da entrega (29/11/2026)

Claude (Anthropic, modelo Claude Opus 5.5) foi usado em 29/11/2026 para auditar o repositório e corrigir os problemas encontrados: (i) converter em `ErroSemantico` o estouro de recursão do interpretador com expressões longas (`src/interpreter.py`) e acrescentar dois testes em `tests/invalidos/test_interpreter_invalido.py`; (ii) redigir as seções do relatório sobre a AST (item d) e sobre o interpretador, a tabela de símbolos e a semântica operacional (item e), e a seção de fundamentação teórica do item (g); (iii) reorganizar `docs/relatorio.pdf` em uma única fonte (`docs/relatorio/*.md`, `scripts/gerar_relatorio.py`), transcrevendo sem alteração de conteúdo as seções já existentes, exceto as correções pontuais registradas em `docs/validacao.md`; (iv) regenerar a figura do AFD a partir de `TRANSICOES` (`scripts/gerar_afd.py`); (v) corrigir referências cruzadas, contagens de testes e afirmações imprecisas nos documentos. Revisão humana: Kauã Rodrigo leu as alterações e as seções do relatório e executou a suíte de testes (157 aprovados); as alterações foram aceitas.

## Complemento dos itens (a) e (b) — gramática e lexer

Claude (Anthropic, modelo Claude Sonnet 5.5) foi usado por Ramiro Goes Lisboa como apoio no desenvolvimento dos itens (a) e (b), em 27/11/2026. A mensagem do commit `1e177f4` ("…e clica em 'Commit changes'. Me avisa quando terminar.") é um trecho dessa conversa colado por engano onde o mesmo usou o modelo para auxiliar na criação do repositório; o histórico não foi reescrito para preservar o registro. Detalhes da finalidade em cada artefato e da revisão.
