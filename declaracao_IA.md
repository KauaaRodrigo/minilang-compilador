# Declaração de Uso de Inteligência Artificial Generativa

Em conformidade com a **Portaria CNPq nº 2.664, de 6 de março de 2026** (Art. 9º, I, alíneas c e d)
e as normas da disciplina Linguagens Formais e Compiladores (UNIT), declaramos abaixo o uso
de ferramentas de Inteligência Artificial Generativa (IAG) como apoio ao desenvolvimento:

| Ferramenta e Versão/Modelo | Etapa do Projeto | Finalidade Específica | Revisão e Validação Humana |
| :--- | :--- | :--- | :--- |
| [Preencher: ex. Gemini / ChatGPT / Claude] | Item (d) — AST | Estruturação inicial de `ast_nodes.py`, suíte `test_ast.py` e geração DOT | Verificado bloqueio de `bool` em `LiteralInt`, correção de escape \n no DOT, manutenção de `For` sem desugaring e validação com 14 testes unitários |

Os integrantes assumem integral responsabilidade técnica e intelectual por todo o código,
documentação e justificativas formais entregues neste repositório, estando aptos a defendê-los
individualmente na arguição oral.

## Complemento desta entrega

OpenAI Codex (GPT-6) examinou a cópia do projeto, implementou o parser e a execução de arquivos, elaborou testes e documentação dos itens F e G. Os testes automatizados e os dois exemplos foram executados durante esta sessão. O aceite destas alterações, a revisão individual do código e a identificação da ferramenta anterior do item D estão PENDENTES DE PREENCHIMENTO PELO GRUPO. A declaração anterior sobre a AST foi preservada.

## Complemento do item (c) — análise sintática

Claude (Anthropic, modelo Claude Opus 5.5) foi usado em 29/11/2026 para: (i) reestruturar `src/parser.py` com um método por não terminal da EBNF e a geração opcional da árvore sintática concreta; (ii) converter estouro de recursão em `ErroSintatico`; (iii) trocar o diagnóstico "esperado 'ID'" por "esperado atribuição" nas cláusulas do `for`; (iv) ampliar `tests/validos/test_parser_valido.py` e `tests/invalidos/test_parser_invalido.py`; (v) gerar os diagramas `docs/diagrams/arvore_*` com `scripts/gerar_arvores_sintaticas.py`; e (vi) redigir a seção "Análise sintática" (`docs/analise_sintatica.md`, anexada ao final de `docs/relatorio.pdf`). A revisão humana, a conferência das provas formais e o aceite destas alterações estão PENDENTES DE PREENCHIMENTO PELO GRUPO.
