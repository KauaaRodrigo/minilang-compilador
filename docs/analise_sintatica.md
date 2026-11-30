---
title: "MiniLang — Relatório · Análise sintática (item c)"
---

# Análise sintática (item c)

Implementação: `src/parser.py`. Testes: `tests/validos/test_parser_valido.py` e `tests/invalidos/test_parser_invalido.py`. Diagramas: `docs/diagrams/arvore_*` (gerados pelo próprio parser com `python scripts/gerar_arvores_sintaticas.py`).

## 1. Técnica adotada: descendente recursivo preditivo (LL(1))

O parser é **descendente** (constrói a árvore da raiz `programa` para as folhas), **recursivo** (cada não terminal da EBNF é um método com o mesmo nome) e **preditivo** (decide qual produção aplicar olhando apenas o token corrente, sem retrocesso). A tradução da EBNF para código é mecânica:

| Construção EBNF | Código em `Parser` |
|---|---|
| terminal `"t"` | `self.consumir("t")` — casa ou levanta `ErroSintatico` |
| não terminal `N` | `self.N()` |
| repetição `{ X }` | `while token ∈ FIRST(X): X` |
| opção `[ X ]` | `if token ∈ FIRST(X): X` |
| alternativa `X | Y` | `if token ∈ FIRST(X) … elif token ∈ FIRST(Y) …` |

São 15 métodos para os 15 não terminais (`programa`, `comando`, `atribuicao`, `impressao`, `condicional`, `laco_while`, `laco_for`, `bloco`, `expressao`, `igualdade`, `relacional`, `soma`, `termo`, `unario`, `primario`). O decorador `@producao` registra essa correspondência; com `rastrear=True` ele monta a **árvore sintática concreta** (um nó por produção aplicada, uma folha por token), que é a árvore mostrada nas figuras deste relatório. Sem rastreamento, o parser devolve apenas a AST de `src/ast_nodes.py` (item d).

### 1.1 Por que a técnica é compatível com a gramática do item (a)

Um parser preditivo de um token só funciona se a gramática for LL(1). A gramática de `docs/gramatica.md` foi escrita para isso (§2.3):

1. **Sem recursão à esquerda.** Uma regra como `soma = soma "+" termo` faria `soma()` chamar `soma()` sem consumir nada — recursão infinita. Por isso a gramática usa repetição: `soma = termo { ("+" | "-") termo }`.
2. **FIRST disjuntos nas alternativas.** Em `comando`, FIRST(atribuicao) = {ID}, FIRST(impressao) = {print}, FIRST(condicional) = {if}, FIRST(laco_while) = {while}, FIRST(laco_for) = {for}, FIRST(bloco) = {`{`}. O método `comando()` é literalmente essa tabela de predição. O mesmo vale para `primario` ({INT}, {true}, {false}, {ID}, {`(`}) e `unario` ({`-`} contra FIRST(primario)).
3. **Repetições e opções sem conflito FIRST/FOLLOW.** O operador de `{ (+|-) termo }` não pertence a FOLLOW(soma) = {`<`, `>`, `<=`, `>=`, `==`, `!=`, `)`, `;`}; `else` não pertence a FOLLOW(condicional), pois o `bloco` fecha com `}` e não há `if` sem chaves — **não existe o problema do else pendente**.

### 1.2 Como `while` e `for` são tratados

As palavras reservadas `while` e `for` são tokens próprios (item b), então pertencem a FIRST de uma única alternativa de `comando`: ver `while` já decide a produção inteira.

`laco_while()` executa exatamente a sequência `consumir("while")`, `consumir("(")`, `expressao()`, `consumir(")")`, `bloco()` e devolve `While(condicao, corpo)`.

`laco_for()` executa `consumir("for")`, `consumir("(")`, `atribuicao()`, `consumir(";")`, `expressao()`, `consumir(";")`, `atribuicao()`, `consumir(")")`, `bloco()` e devolve `For(inicializacao, condicao, atualizacao, corpo)`. Dois detalhes de projeto:

* `atribuicao = ID "=" expressao` **não inclui o `;`**. No comando simples, quem consome o `;` é `comando` (`atribuicao ";"`); dentro do `for`, o `;` é separador de cláusulas e é consumido por `laco_for`. Se `atribuicao` incluísse o `;`, a atualização `i = i + 1` exigiria um `;` antes do `)`.
* As três cláusulas são **obrigatórias porque nenhuma delas é anulável**: FIRST(atribuicao) = {ID} e FIRST(expressao) = {`-`, INT, true, false, ID, `(`}; nenhum contém `;` ou `)`. Logo `for (;;)`, `for (i = 0; i < 10)` e `for (i = 0; ; i = i + 1)` falham na primeira cláusula ausente, sem nenhuma regra especial no código.

## 2. Árvores sintáticas de `1 + 2 * 3` e `(1 + 2) * 3`

![Árvore concreta de 1 + 2 * 3](diagrams/arvore_1_mais_2_vezes_3.png){width=30%} ![Árvore concreta de (1 + 2) * 3](diagrams/arvore_parenteses_1_mais_2_vezes_3.png){width=36%}

*Figura 1 — esquerda: `1 + 2 * 3`; direita: `(1 + 2) * 3`. Caixas são não terminais; elipses são tokens.*

**Por que são diferentes.** Em `1 + 2 * 3`, o `*` está dentro do segundo `termo`, filho do nó `soma` que contém o `+`. Como o interpretador avalia os filhos antes do pai, `2 * 3` é calculado primeiro: 1 + 6 = **7**. Em `(1 + 2) * 3` não há `+` no nível de `soma`: o único `termo` contém o `*`, e o `+` só aparece *abaixo* dele, porque `primario → "(" expressao ")"` reinicia a cadeia de precedência a partir de `expressao`. Assim, 1 + 2 é calculado primeiro: 3 × 3 = **9**. As frases diferem só pelos parênteses, mas as árvores atribuem operandos diferentes ao `*` — e é a árvore, não a ordem dos caracteres, que determina o significado. Na AST (que descarta parênteses e cadeias unitárias), as duas viram:

```
1 + 2 * 3          OperacaoBinaria('+')            (1 + 2) * 3     OperacaoBinaria('*')
                   ├── LiteralInt(1)                               ├── OperacaoBinaria('+')
                   └── OperacaoBinaria('*')                        │   ├── LiteralInt(1)
                       ├── LiteralInt(2)                           │   └── LiteralInt(2)
                       └── LiteralInt(3)                           └── LiteralInt(3)
```

Os parênteses somem da AST sem perda de informação, porque o agrupamento que eles impõem já está codificado na forma da árvore.

## 3. Árvores sintáticas de `while` e `for`

![Árvore concreta do while](diagrams/arvore_while.png){width=72%}

*Figura 2 — `while (x > 0) { x = x - 1; }`. Cadeias de produções unitárias estão abreviadas como `A ⇒⁺ B` (ex.: `expressao ⇒⁺ relacional` resume expressao → igualdade → relacional). A versão completa está em `docs/diagrams/arvore_while.txt`.*

![Árvore concreta do for](diagrams/arvore_for.png){width=100%}

*Figura 3 — `for (i = 0; i < 3; i = i + 1) { print(i); }`. As três cláusulas aparecem destacadas: **inicialização** (azul, `atribuicao`), **condição** (amarelo, `expressao`) e **atualização** (verde, `atribuicao`), seguidas do **corpo** (rosa, `bloco`). Os dois `;` e os parênteses são filhos diretos de `laco_for`, não das cláusulas.*

O teste `test_arvore_do_for_destaca_as_tres_clausulas` verifica que os filhos de `laco_for` são exatamente `for ( atribuicao ; expressao ; atribuicao ) bloco` e que as folhas de cada cláusula são `i = 0`, `i < 3` e `i = i + 1`.

## 4. Justificativa formal

Sejam G a gramática do item (a) e L(G) a linguagem gerada a partir de `programa`.

**Proposição 1 (o parser reconhece exatamente L(G)).** Para toda sequência de tokens w cuja profundidade de aninhamento não exceda o limite de recursão do Python (ver limitação (ii) na seção 5), `parse` termina sem erro se e somente se `programa ⇒* w`.

*(⇒, correção)* Cada método só retorna depois de consumir, na ordem, os símbolos do lado direito de uma produção do seu não terminal (seção 1). Por indução na profundidade das chamadas, o nó criado por um método N tem como filhos exatamente o lado direito de uma produção de N, e suas folhas são os tokens consumidos durante a chamada. Logo a árvore concreta é uma árvore de derivação de G, e sua fronteira é w. O teste `test_fronteira_da_arvore_e_a_entrada` verifica essa propriedade no programa válido do item (a): as folhas da árvore, lidas da esquerda para a direita, são exatamente os lexemas do lexer.

*(⇐, completude)* Suponha `programa ⇒* w`. Em toda decisão o parser escolhe a alternativa cujo FIRST contém o token corrente (ou sai da repetição/opção quando o token está em FOLLOW). Como G é LL(1) (seção 1.1), essa é a única alternativa compatível com qualquer derivação de w; portanto, por indução no comprimento da derivação mais à esquerda, o parser reproduz essa derivação passo a passo e nunca encontra um token inesperado. Esse é o resultado clássico de correção de analisadores preditivos para gramáticas LL(1) (Aho, Lam, Sethi e Ullman, *Compiladores*, cap. 4). Como corolário, G é **não ambígua**: cada w tem uma única árvore.

*(Terminação)* Toda repetição do parser consome ao menos um token por volta. Entre dois consumos, as chamadas seguem a cadeia estrita `expressao → igualdade → relacional → soma → termo → unario → primario` (ou `comando → …`), que não volta a um não terminal anterior sem antes consumir `(`, `{` ou `-` — consequência da ausência de recursão à esquerda. Logo o parser termina, em tempo O(n) no número de tokens.

**Proposição 2 (precedência).** Numere os níveis da tabela §2.2: `igualdade` (6), `relacional` (5), `soma` (4), `termo` (3), `unario` (2), `primario` (1). Um operador de nível k só aparece como filho direto do nó do não terminal de nível k. Em qualquer subárvore sem parênteses, um nó de nível k só tem descendentes de níveis < k, pois cada produção de nível k usa apenas o nível k−1 (ou o próprio nível 2, em `unario`). A única produção que volta ao nível 6 é `primario → "(" expressao ")"`. Portanto, sem parênteses, **um operador mais forte fica sempre abaixo de um mais fraco** na árvore e é avaliado primeiro. Os testes `test_agrupamento` e `test_precedencia_e_associatividade_pela_execucao` verificam os casos da tabela; `test_precedencia_confere_com_referencia_em_500_expressoes` compara o resultado de 500 expressões aleatórias com `+`, `-`, `*`, menos unário e parênteses com a avaliação do Python, que segue a mesma tabela para esses operadores.

**Proposição 3 (associatividade).**

* *Esquerda* (`+ -`, `* /`). Em `_binaria`, a repetição `X { op X }` mantém o invariante: após k voltas, `esquerda` é a AST de `((x₀ op₁ x₁) op₂ x₂) … opₖ xₖ`. Base: k = 0, `esquerda = x₀`. Passo: a volta k+1 cria `OperacaoBinaria(esquerda, opₖ₊₁, xₖ₊₁)`, com a árvore anterior como filho **esquerdo**. Logo `10 - 4 - 3` é `(10 - 4) - 3 = 3`, e não `10 - (4 - 3) = 9`. A gramática não tem recursão à esquerda, mas a AST produzida é a de associatividade à esquerda.
* *Direita* (`-` unário). `unario = "-" unario` é recursiva à direita: `--3` gera `-(-3)` (teste `test_unario_recursivo`).
* *Não associativos* (`<` … `>=`, `==` `!=`). `X [ op X ]` admite no máximo um operador. Em `1 < 2 < 3`, `relacional()` retorna após `1 < 2`; o segundo `<` não pertence a FOLLOW(relacional) nem a FIRST de nada que o chamador espere, e a primeira expectativa violada é o `;` do comando: *esperado ';', encontrado '<'*. A cadeia não está em L(G), como definido no item (a).

**Proposição 4 (while e for).** Pela Proposição 1, `while` e `for` são aceitos exatamente quando seguem suas produções. Uma vez que o token `for` é lido, `laco_for` exige a sequência completa de nove símbolos; como nenhuma cláusula é anulável (seção 1.2), **qualquer cláusula ausente produz erro**, e a mensagem indica qual: `atribuição` para a primeira e a terceira, `expressão` para a segunda e `';'`/`')'` para separadores. Os campos da AST (`inicializacao`, `condicao`, `atualizacao`, `corpo`) recebem os resultados das chamadas na ordem em que aparecem no texto, o que é verificado em `test_for_preserva_as_tres_clausulas_em_ordem`.

### 4.1 Rejeição das entradas inválidas do item (a)

| Exemplo (docs/gramatica.md §4) | Resultado no parser | Por quê |
|---|---|---|
| 2 — léxico (`y = 3 @ x;`) | `LexError`; o parser não é chamado | `@` ∉ Σ: o erro acontece antes, no lexer |
| 3 — `for (i = 0; i < 10) {…}` (`exemplos/programa_invalido.ml`) | `Erro sintático na linha 6, coluna 19: esperado ';', encontrado ')'.` | `laco_for` exige o 2º `;` após a condição |
| 4 — `while (x) {…}` | **aceito** | S4 é restrição semântica (tipo); a gramática livre de contexto não vê tipos |
| 5 — `for (i = 0; j < 3; …)` | **aceito** | S1 depende da tabela de símbolos; rejeitado pelo interpretador (item e) |

Aceitar os exemplos 4 e 5 não é falha: é a divisão correta de responsabilidades entre as fases, e `test_exemplos_semanticos_sao_sintaticamente_validos` garante que o parser não os rejeita por engano. Além do exemplo 3, a suíte rejeita outros laços mal formados com mensagem e posição exatas: `for (;;)`, `for (i=0;;i=1)`, `for (i=0; true; )`, `for (print(i); …)`, `for (…; 5)`, `for (…; i = i + 1;)`, `for (…)` sem corpo, `while x > 0 {…}` sem parênteses e `while (…) x = x - 1;` sem chaves (26 casos parametrizados no total).

**Estratégia de diagnóstico.** O parser para no **primeiro** erro, informando a expectativa da produção e o token encontrado, com linha e coluna. A justificativa está no catálogo do item (f): na MiniLang, `;` também separa as cláusulas do `for` e `}` fecha blocos aninhados, então o modo pânico tradicional (sincronizar em `;`/`}`) reinterpretaria o resto de um cabeçalho de `for` como comandos soltos e geraria erros em cascata falsos.

## 5. Comparação com uma técnica alternativa: análise ascendente LR

A alternativa estudada na disciplina é a análise **ascendente** (*bottom-up*) da família LR — SLR(1), LALR(1) e LR(1) canônico —, normalmente gerada por ferramentas como Yacc/Bison ou PLY/Lark em Python. O parser LR lê os tokens empilhando-os (*shift*) e substitui um lado direito completo pelo seu não terminal (*reduce*), guiado por uma tabela ACTION/GOTO construída a partir dos itens LR.

| Critério | Descendente recursivo LL(1) (adotado) | LR (SLR/LALR) |
|---|---|---|
| Classe de gramáticas | LL(1): exige eliminar recursão à esquerda e fatorar prefixos | Bem maior (toda LL(1) é LR(1)); aceita recursão à esquerda diretamente |
| Associatividade à esquerda | Obtida pelo laço de `_binaria` (Proposição 3) | Natural: `soma → soma + termo` |
| Precedência | Codificada em níveis de produção | Níveis ou diretivas `%left`/`%prec` que resolvem conflitos da tabela |
| Implementação | À mão, só biblioteca padrão (~450 linhas com comentários e utilitários de desenho) | Requer gerador e tabela (ou centenas de estados à mão) |
| Rastreabilidade código ↔ gramática | Um método por não terminal | A lógica fica na tabela gerada; o código é o motor genérico |
| Mensagens de erro | "esperado X" vem direto da produção corrente | O estado LR mistura vários itens; a mensagem precisa ser construída |
| Depuração por aluno iniciante | Passo a passo com depurador comum | Conflitos *shift/reduce* exigem entender itens LR |

**Vantagens do LR que abrimos mão.** O LR reconhece mais gramáticas e permitiria escrever a EBNF com recursão à esquerda, mais próxima da definição matemática da associatividade; com um gerador, mudanças na gramática não exigem reescrever código.

**Por que não foi escolhido.** (1) A gramática da MiniLang **já é LL(1)** (§2.3 de `gramatica.md`), então o poder extra do LR não seria usado. (2) O objetivo do projeto é didático — fazer o aluno *enxergar* o compilador de ponta a ponta —, e no descendente recursivo cada produção é um método legível, de modo que a árvore da Figura 3 pode ser seguida linha a linha no código. (3) O projeto roda só com a biblioteca padrão — uma decisão do grupo, que reduz o risco de o repositório não executar na correção (regra 10 do enunciado); um gerador LR seria uma dependência a mais, ou uma tabela grande escrita à mão e difícil de defender na arguição. (4) O diagnóstico "esperado ';' após a condição do for" sai direto da produção corrente, o que é o principal requisito dos itens (c) e (f).

Uma segunda alternativa, o LL(1) **dirigido por tabela** (pilha explícita e tabela M[A, a]), aceita a mesma classe de gramáticas e seria equivalente em poder. O descendente recursivo usa a **pilha de chamadas do Python** como a pilha do autômato de pilha — que é necessária, pois a linguagem dos parênteses e chaves balanceados não é regular (lema do bombeamento) e por isso não pode ser tratada pelo AFD do lexer. Preferimos a forma recursiva pela legibilidade.

**Limitações conhecidas.** (i) O parser reporta um erro sintático por execução. (ii) A profundidade de aninhamento é limitada pela pilha do Python: a partir de 54 parênteses aninhados (ou cerca de 250 blocos), medidos em Python 3.10 a 3.13 com o limite padrão de recursão, o `RecursionError` é convertido em `ErroSintatico` ("esperado aninhamento menor"), em vez de derrubar o programa com um *traceback* (teste `test_aninhamento_excessivo_vira_erro_sintatico_e_nao_traceback`). Nesse caso a entrada pode pertencer a L(G) e ainda assim ser rejeitada; por isso a Proposição 1 é enunciada com essa condição. (iii) O menos unário é representado na AST como `0 - e` (não há nó unário); o valor é o mesmo para todo inteiro e o erro de tipo para `bool` é preservado, mas a mensagem menciona o "operando direito de '-'". (iv) O interpretador também é recursivo: uma soma longa como `x = 1 + 1 + … + 1;`, que o parser aceita por ser iterativo nas repetições, gera uma AST com um nível por parcela; a partir de cerca de 500 parcelas o `RecursionError` é convertido em `ErroSemantico` ("profundo demais para o interpretador"), também sem *traceback* (teste `test_expressao_longa_vira_erro_semantico_e_nao_traceback`).
