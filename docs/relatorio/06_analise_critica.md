# Relatório: análise crítica do uso de IA (item g)

## O que a IA ajudou a construir?

A MiniLang permite confrontar uma especificação formal com uma implementação que imprime resultados observáveis. A questão desta análise é determinar onde o copiloto ajudou e que tipo de erro exigiu intervenção humana. A declaração da equipe, a revisão 8997542 e as execuções desta entrega têm alcances diferentes como evidência.

### Da linguagem formal ao programa executável

O lexer resolve uma questão de reconhecimento regular. Para cada classe de caractere há, no máximo, uma transição a partir do estado atual. Sua saída retém posições, o que permite ao parser explicar em que ponto uma sequência deixou de corresponder à gramática. A estrutura recursiva de blocos e parênteses exige memória para os delimitadores em aberto. Na descida recursiva, as próprias chamadas mantêm essa informação. Um token de antecipação distingue os inícios de comando.

A árvore representa decisões que continuam relevantes após descartar a pontuação. Em `1 + 2 * 3`, o nó `soma` recebe o produto à direita. Em `(1 + 2) * 3`, o produto recebe a soma à esquerda. No interpretador, visitar um nó `Variavel` consulta a tabela global. Uma atribuição modifica essa tabela após avaliar a expressão. O significado operacional de um `for` resulta da ordem de suas operações, inclusive do novo estado em que a próxima condição será avaliada. Testar a forma da árvore e também a saída separa erros de agrupamento de erros de execução.

### Fundamentação teórica

A tabela relaciona cada decisão de implementação ao conceito da disciplina que a fundamenta, indicando como o conceito foi aplicado ou por que uma alternativa foi descartada.

| Conceito da disciplina | Como foi aplicado ou por que foi descartado |
|------------|--------------------------------------|
| Expressões regulares, AFN-ε (Thompson), construção de subconjuntos e minimização | Cada token tem uma ER; a tabela `TRANSICOES` é o AFD resultante, com 26 estados e 18 classes de caracteres. Foi **descartado** implementar o lexer com o módulo `re` ou com um gerador (lex/flex): o enunciado pede a tabela de transições derivada, e o `re` ficou apenas como oráculo no teste de equivalência. |
| Maior correspondência e prioridade entre padrões | `<=` e `whiles` são lidos inteiros; `while` vence `ID` por prioridade. O "número seguido de letra" (`1x`) é tratado por um estado de erro, `E_NUM`, porque um AFD sem lookahead não exprime "não seguido de letra". |
| Gramáticas livres de contexto, EBNF e ambiguidade | Precedência codificada em níveis de produção; associatividade pela forma (repetição à esquerda, recursão à direita, opcional para não associativo). A ambiguidade do *else* pendente foi **eliminada** na própria gramática, com chaves obrigatórias, em vez de resolvida por convenção. |
| Análise LL(1): FIRST, FOLLOW e eliminação de recursão à esquerda | A gramática foi escrita sem recursão à esquerda e com FIRST disjuntos, o que permite o parser descendente recursivo preditivo, sem retrocesso. A análise **LR/LALR** foi **descartada** (Apêndice "Análise sintática", §5): reconheceria mais gramáticas, mas a MiniLang já é LL(1) e o LR exigiria gerador ou tabela grande. |
| Autômatos de pilha e limites das linguagens regulares | Parênteses e blocos balanceados não formam linguagem regular, então não podem ficar no lexer; a pilha de chamadas do parser faz o papel da pilha do autômato. O limite físico dessa pilha é convertido em diagnóstico, não em *traceback*. |
| Árvore sintática concreta × abstrata | A AST descarta pontuação, cadeias unitárias e parênteses sem perder significado (Apêndice "AST", Proposição 5). O *desugaring* de `for` em `while` foi **descartado** para manter as três cláusulas explícitas e o diagnóstico específico do laço. |
| Tabela de símbolos | Um único dicionário, porque há um único escopo; uma pilha de escopos foi **descartada** por não haver funções nem escopo aninhado. |
| Semântica operacional e verificação de tipos | O interpretador implementa regras *big-step* (Apêndice "Interpretador", §2), uma por ramo do código. A verificação **estática** de tipos foi **descartada** em favor da dinâmica, coerente com a tipagem dinâmica da linguagem; o custo é que um erro num ramo não executado fica latente. |
| Indecidibilidade do problema da parada | Não há como detectar laços infinitos em geral; por isso o interpretador impõe um limite de iterações por ativação de laço, que também protege a suíte de testes. |
| Tratamento e recuperação de erros | O lexer oferece modo pânico opcional (descarta o lexema inválido). No parser, o modo pânico foi **descartado**: `;` também separa cláusulas do `for`, e a sincronização produziria erros em cascata (item f). |

### Caso 1 · LiteralInt e a fronteira entre bool e int

Trecho preservado da AST: `isinstance(self.valor, bool) or not isinstance(self.valor, int)`. A declaração anterior atribui à assistência de IA a estruturação inicial da AST e registra revisão do bloqueio de `bool`. Em Python, `isinstance(True, int)` é verdadeiro. Aceitar esse valor no construtor permitiria rotular um booleano como inteiro, contrariando os domínios da MiniLang. O teste `test_literais_e_imutabilidade` exige `TypeError` para `LiteralInt(True)`. Kauã Rodrigo, responsável pelo item (d), revisou o trecho lendo o código e executando a suíte de testes, e o aceitou. A redação original da sugestão da IA não foi preservada.

### Caso 2 · Preservação das três cláusulas do for

A declaração registra a manutenção de `For` sem *desugaring*. O trecho adotado tem os campos `inicializacao`, `condicao`, `atualizacao` e `corpo`. Essa representação torna explícita a diferença entre o passo escrito no cabeçalho e os comandos do bloco. O teste estrutural verifica as cláusulas obrigatórias. O teste desde a fonte verifica se a atualização observa uma variável definida no corpo. Kauã Rodrigo revisou a escolha da mesma forma e manteve os quatro campos. Não foi preservado registro de uma proposta de tradução para `while`.

## Integração, falhas e evidência

A contribuição da sessão de 29/11/2026 com o Codex pode ser examinada diretamente nos arquivos gerados. Para o trabalho anterior, a atribuição de autoria se limita ao que o próprio repositório registra.

### Caso 3 · Menos unário sem ampliar a AST

Na sessão de 29/11/2026, o Codex propôs em `Parser.unario` a construção `OperacaoBinaria(LiteralInt(0), "-", operando)`, com a linha do operador. O trecho foi incorporado ao código entregue. A EBNF admite a recursão `"-" unario`, enquanto a AST disponível oferece uma operação binária. Para todo inteiro n, seu oposto tem o mesmo valor que `0 - n`. Um operando booleano infringe a exigência de inteiro na operação. O teste `test_unario_recursivo` compara a árvore de `--3` com `0 - (0 - 3)`. Uma segunda verificação executa `-7 / 2` e espera `-3`. Samy Rocha Guilherme Dos Santos, responsável pela integração, revisou o trecho lendo o código e executando a suíte, e o aceitou.

### Caso 4 · Um limite que pode nunca ser atingido

O construtor anterior rejeitava `bool` e valores negativos, mas aceitou `1.5` e `float("inf")` na reprodução. Com infinito, um contador inteiro jamais alcança o limite. O Codex propôs exigir um `int` não negativo antes de executar o laço. Essa correção foi incorporada e os testes cobrem os dois valores anteriores, o limite zero e o limite exato. O defeito está comprovado no código de base. O histórico consultado não permite atribuir à IA a autoria do defeito, nem identificar uma intervenção humana sobre ele. Kauã Rodrigo, responsável pelo item (e), revisou a correção lendo o código e executando a suíte, e a aceitou.

### Análise crítica e conclusão

A utilidade observável do copiloto concentrou-se na ligação entre componentes e na elaboração de testes que discriminam comportamentos próximos. Um teste que só conte voltas pode aprovar uma atualização antecipada. Fazer o passo ler uma variável definida no corpo torna essa inversão observável. A execução partiu de 77 testes aprovados e chegou a 111 (revisão 6ed960a; a suíte atual tem 157 testes). Isso amplia a evidência sobre o comportamento, embora não meça horas economizadas nem demonstre correção para todos os programas.

A fronteira entre tipos do Python e da MiniLang e a representação dos laços foram pontos de revisão humana registrados. A documentação preserva o resultado dessas decisões, mas não permite reconstruir um erro específico de um modelo a partir de seu prompt original. A conclusão sobre falhas atribuíveis à IA é, portanto, mais limitada que a conclusão sobre sua utilidade. A revisão humana registrada consistiu em ler o código e executar a suíte de testes; não houve reprodução manual separada de cada caso, e as redações originais das sugestões não foram preservadas. Essa é a principal limitação desta análise: o grupo consegue mostrar que o resultado final é verificável e testado, mas não consegue reconstruir com precisão o que a IA errou na primeira versão. Numa próxima entrega, guardar a sugestão original junto do commit que a corrige resolveria isso.

Fontes primárias: enunciado da Unidade II (UNIT), `docs/gramatica.md`, `declaracao_IA.md`, código e testes do repositório KauaaRodrigo/minilang-compilador. A trilha de commits e os comandos reproduzíveis constam de `docs/validacao.md`.
