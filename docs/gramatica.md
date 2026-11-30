# MiniLang — Definição formal da linguagem

> Documento `docs/gramatica.md` (itens **a** e **b** do projeto).
> A seção **5. Lexer** (tabela de tokens e tabela de transições) corresponde ao item **b**.

## 1. Alfabeto e tokens

### 1.1 Alfabeto de entrada Σ

Σ = **L** ∪ **D** ∪ **S** ∪ **B**, em que

| Símbolo | Conjunto | Definição |
|---|---|---|
| **L** | letras | `a`–`z`, `A`–`Z` e `_` |
| **D** | dígitos | `0`–`9` |
| **S** | símbolos | `+ - * / < > = ! ; ( ) { }` |
| **B** | brancos | espaço, tabulação (`\t`), retorno (`\r`) e fim de linha (`\n`) |

Qualquer outro caractere (por exemplo `@`, `#`, `$`, `&`, `%`) **não pertence a Σ** fora de comentários; dentro de comentários (`//…` e `/*…*/`) qualquer caractere é aceito.

### 1.2 Categorias de tokens (terminais da gramática)

| Categoria | Tokens |
|---|---|
| Palavras reservadas | `if` `else` `while` `for` `print` `true` `false` |
| Identificador | `ID` = `L (L | D)*` (que não seja palavra reservada) |
| Literal inteiro | `INT` = `D+` |
| Operadores aritméticos | `+` `-` `*` `/` |
| Operadores relacionais | `<` `>` `<=` `>=` `==` `!=` |
| Atribuição | `=` |
| Delimitadores | `;` `(` `)` `{` `}` |
| Ignorados pelo lexer | brancos, `// …` até o fim da linha, `/* … */` |

Observações de projeto:
* Os literais booleanos `true` e `false` são palavras reservadas, portanto não podem ser nomes de variáveis.
* `=` (atribuição) e `==` (igualdade) são tokens distintos; vale a regra da **maior correspondência** (maximal munch): `==` é lido como um único token.
* A tabela completa (tipo, padrão, exemplo) e o autômato do lexer estão na seção **5. Lexer**.

## 2. Gramática (EBNF)

Notação: `{ X }` = zero ou mais; `[ X ]` = opcional; `( X | Y )` = escolha; terminais entre aspas ou em MAIÚSCULAS (`ID`, `INT`).

```ebnf
programa      = { comando } ;

comando       = atribuicao ";"
              | impressao
              | condicional
              | laco_while
              | laco_for
              | bloco ;

atribuicao    = ID "=" expressao ;
impressao     = "print" "(" expressao ")" ";" ;

condicional   = "if" "(" expressao ")" bloco [ "else" bloco ] ;
laco_while    = "while" "(" expressao ")" bloco ;
laco_for      = "for" "(" atribuicao ";" expressao ";" atribuicao ")" bloco ;

bloco         = "{" { comando } "}" ;

(* expressões: um nível de produção por nível de precedência *)
expressao     = igualdade ;
igualdade     = relacional [ ( "==" | "!=" ) relacional ] ;
relacional    = soma [ ( "<" | ">" | "<=" | ">=" ) soma ] ;
soma          = termo { ( "+" | "-" ) termo } ;
termo         = unario { ( "*" | "/" ) unario } ;
unario        = "-" unario | primario ;
primario      = INT | "true" | "false" | ID | "(" expressao ")" ;
```

Decisões de projeto sobre os laços (conforme a especificação):
* `laco_while`: a condição é uma `expressao` (que deve ser booleana — restrição **semântica**, ver §3).
* `laco_for`: as **três cláusulas são obrigatórias**; a inicialização e a atualização são `atribuicao` (sem o `;` final, pois `;` aqui é separador) e a condição é `expressao`. Não há produção para cláusula vazia, então `for (;;)` é sintaticamente inválido.
* O corpo de `while`, `for` e `if/else` é sempre um `bloco` (chaves obrigatórias). Isso elimina a ambiguidade do *else* pendente.
* Atribuição é **comando**, não expressão; logo `a = b = 1;` e `x = (y = 2);` são sintaticamente inválidos.
* Não há escopo aninhado: um `bloco` apenas agrupa comandos, todas as variáveis vivem em um único espaço global.

### 2.1 Como a precedência e a associatividade foram codificadas

A precedência está na **profundidade** da produção: quanto mais fundo está o operador na cadeia `expressao → igualdade → relacional → soma → termo → unario → primario`, mais forte ele liga. A associatividade está na **forma** da produção:

* `{ op operando }` (repetição) produz árvore que cresce à esquerda ⇒ **associatividade à esquerda** (`soma`, `termo`);
* `unario = "-" unario` é recursiva à direita ⇒ **associatividade à direita**;
* `[ op operando ]` (no máximo uma ocorrência) ⇒ **não associativo**: `1 < 2 < 3` e `a == b == c` não pertencem à linguagem.

### 2.2 Tabela de precedência e associatividade

Do nível mais forte (1) ao mais fraco (6):

| Nível | Operadores | Aridade | Associatividade | Produção | Exemplo e agrupamento |
|---|---|---|---|---|---|
| 1 | `( )` agrupamento, literais, `ID` | — | — | `primario` | `(1 + 2) * 3` ⇒ soma agrupada primeiro |
| 2 | `-` (negação) | unário prefixo | direita | `unario` | `- - 3` ≡ `-(-3)` |
| 3 | `*` `/` | binário | esquerda | `termo` | `8 / 4 / 2` ≡ `(8 / 4) / 2` |
| 4 | `+` `-` | binário | esquerda | `soma` | `9 - 3 - 1` ≡ `(9 - 3) - 1` |
| 5 | `<` `>` `<=` `>=` | binário | não associativo | `relacional` | `a < b < c` é **erro sintático** |
| 6 | `==` `!=` | binário | não associativo | `igualdade` | `a < b == true` ≡ `(a < b) == true` |

A atribuição `=` não aparece na tabela: é um comando (nível de `comando`), não um operador de expressão.

### 2.3 Verificação de que a gramática é LL(1)

A gramática não é recursiva à esquerda (a recursão em `soma`/`termo` foi substituída por repetição) e, nas escolhas, os conjuntos FIRST são disjuntos:

| Escolha | FIRST das alternativas |
|---|---|
| `comando` | `ID` / `print` / `if` / `while` / `for` / `{` |
| `primario` | `INT` / `true` / `false` / `ID` / `(` |
| `unario` | `-` / {`INT`, `true`, `false`, `ID`, `(`} |
| `[ "else" bloco ]` | `else`; FOLLOW(`condicional`) não contém `else` (o `bloco` é delimitado por chaves), logo não há conflito |
| `{ comando }` em `programa` | FIRST(`comando`) vs. FOLLOW = {`$`} |
| `{ comando }` em `bloco` | FIRST(`comando`) vs. FOLLOW = {`}`} |

Isso torna a gramática adequada para um analisador descendente recursivo preditivo (item **c**).

## 3. Restrições semânticas (não expressas pela gramática)

A gramática é livre de contexto e não consegue exprimir as regras abaixo. Elas são verificadas pelo interpretador (item **e**).

| Código | Restrição |
|---|---|
| **S1** | Toda variável deve ser atribuída antes de ser lida (inclusive nas três cláusulas do `for` e na condição do `while`). |
| **S2** | Operandos de `+ - * /` e do `-` unário devem ser inteiros. |
| **S3** | Operandos de `< > <= >=` devem ser inteiros; operandos de `==` e `!=` devem ter o mesmo tipo. |
| **S4** | A condição de `if`, `while` e `for` deve ser do tipo booleano. |
| **S5** | Divisão por zero é proibida. |

Os tipos da linguagem são `int` e `bool`; o tipo de uma variável é o do último valor atribuído (tipagem dinâmica).

O operador `/` é **divisão inteira com truncamento em direção a zero**: `7 / 2` = `3` e `-7 / 2` = `-3` (e não `-4`, como daria o `//` do Python).

## 4. Programas de exemplo

São 5 programas: 1 válido e 4 inválidos (1 léxico, 1 sintático em laço, 2 semânticos), cobrindo as três categorias de erro.

### Exemplo 1 — VÁLIDO (`exemplos/programa_valido.ml`)

```
x = 10;
y = 2 * (x + 5);
print(y);
while (x > 0) { print(x); x = x - 1; }
soma = 0;
for (i = 0; i < 5; i = i + 1) { soma = soma + i; }
if (soma > 20) { print(soma); } else { print(0); }
```

**Justificativa.** Pertence a `L(programa)`: cada linha é um `comando` derivável (`atribuicao ";"`, `impressao`, `laco_while`, `laco_for`, `condicional`). O `for` tem as três cláusulas: `i = 0` (`atribuicao`), `i < 5` (`expressao`) e `i = i + 1` (`atribuicao`). Em `2 * (x + 5)` o agrupamento por parênteses (`primario`) faz a soma ser calculada antes do produto. Semanticamente (S1–S5): `x`, `i` e `soma` são atribuídas antes de lidas; `x > 0`, `i < 5` e `soma > 20` são booleanas; não há divisão. Saída esperada: `30`, `10 … 1` (dez linhas) e `0`.

### Exemplo 2 — INVÁLIDO LÉXICO

```
x = 10;
y = 3 @ x;
```

**Justificativa.** O caractere `@` não pertence a Σ (§1.1) e não casa com nenhum padrão de token: no autômato do lexer não há transição a partir do estado inicial com `@`. O erro ocorre antes mesmo da análise sintática, na linha 2, coluna 7. (A restrição violada é a definição do alfabeto/tokens, não uma produção da EBNF.)

### Exemplo 3 — INVÁLIDO SINTÁTICO: laço `for` mal formado (`exemplos/programa_invalido.ml`)

```
soma = 0;
for (i = 0; i < 10) { soma = soma + i; }
```

**Justificativa.** Violada a produção `laco_for = "for" "(" atribuicao ";" expressao ";" atribuicao ")" bloco`. Após `atribuicao ";" expressao` o analisador precisa consumir o segundo `";"`, mas encontra `")"`. Como as três cláusulas são obrigatórias nesta versão, a falta da atualização torna a cadeia não derivável (`for (;;)` e `for (i = 0; ; i = i + 1)` falhariam do mesmo modo, pois `expressao` e `atribuicao` não derivam a cadeia vazia).

### Exemplo 4 — INVÁLIDO SEMÂNTICO: condição de `while` não booleana

```
x = 5;
while (x) { x = x - 1; }
```

**Justificativa.** Sintaticamente correto: `x` é um `primario`, logo uma `expressao` válida na posição da condição de `laco_while`. Viola a restrição **S4**: a condição deve ser `bool`, mas `x` é `int`. A gramática livre de contexto não distingue tipos, por isso o erro só é detectável na fase semântica.

### Exemplo 5 — INVÁLIDO SEMÂNTICO: variável de controle do `for` não definida

```
for (i = 0; j < 3; i = i + 1) { print(i); }
```

**Justificativa.** Sintaticamente correto (as três cláusulas estão presentes e bem formadas). Viola a restrição **S1**: a condição lê `j`, que nunca foi atribuída antes da avaliação (a inicialização define apenas `i`). Detectar isso exige a tabela de símbolos; a gramática não o impede.

### Resumo

| # | Categoria | Válido? | Regra violada |
|---|---|---|---|
| 1 | — | sim | — |
| 2 | Léxico | não | `@` ∉ Σ (sem token correspondente) |
| 3 | Sintático (laço) | não | produção `laco_for` (falta 2º `;`/atualização) |
| 4 | Semântico | não | S4 (condição não booleana) |
| 5 | Semântico (laço) | não | S1 (variável não definida) |

## 5. Lexer

Implementação: `src/lexer.py` — um **AFD explícito dirigido por tabela** com a regra da **maior correspondência** (maximal munch).

### Tabela de tokens (tipo, padrão, exemplo)


| Tipo | Padrão (expressão regular) | Exemplo |
|---|---|---|
| `if` `else` `while` `for` `print` `true` `false` (palavras reservadas) | literais `if`, `else`, `while`, `for`, `print`, `true`, `false` | `while`, `for` |
| `ID` | `[A-Za-z_][A-Za-z_0-9]*` menos as palavras reservadas | `soma`, `_i2`, `whiles` |
| `INT` | `[0-9]+` (não pode ser seguido de letra, `_` ou dígito) | `0`, `42`, `007` |
| `+` `-` `*` `/` | `\+`, `-`, `\*`, `/` | `+` |
| `<` `>` `<=` `>=` | `<`, `>`, `<=`, `>=` | `<=` |
| `=` `==` `!=` | `=`, `==`, `!=` | `==` |
| `;` `(` `)` `{` `}` | `;`, `\(`, `\)`, `\{`, `\}` | `;` |
| (ignorado) espaço | `[ \t\r\n]+` | ` ` |
| (ignorado) comentário de linha | `//[^\n]*` | `// nota` |
| (ignorado) comentário de bloco | `/\*([^*]\|\*+[^*/])*\*+/` | `/* nota */` |

Regras de desambiguação: (1) **maior correspondência** — `<=` vence `<`, `==` vence `=`, `whiles` vence `while`; (2) **prioridade** — a palavra reservada vence `ID` quando o lexema inteiro é igual a ela (`while`, `for`, …).

Erros léxicos reconhecidos:

| Situação | Exemplo | Mensagem |
|---|---|---|
| caractere fora de Σ | `@` | `caractere inválido '@'` |
| número seguido de letra | `1x` | `número malformado '1x'` |
| `!` sem `=` | `!x` | `'!' isolado (esperado '!=')` |
| `/*` sem `*/` | `/* abc` | `comentário de bloco não fechado` |

### Classes de caracteres

O alfabeto é particionado em classes que se comportam igualmente em todos os estados: `letra` = `[A-Za-z_]`, `dígito` = `[0-9]`, `esp/tab` = espaço, `\t`, `\r`; `\n` forma uma classe separada porque encerra o comentário de linha; cada símbolo `+ - * / < > = ! ; ( ) { }` (classe unitária) e `outro` (qualquer caractere fora de Σ).

### Estados

| Estado | Significado | Aceita? |
|---|---|---|
| `S0` | inicial | não |
| `ID`, `INT` | identificador/palavra reservada; inteiro | sim (`ID`, `INT`) |
| `E_NUM` | dígitos seguidos de letra (`1x…`) | **não** (erro: número malformado) |
| `WS` | sequência de brancos | sim (descartado) |
| `PLUS` `MINUS` `STAR` `SLASH` | `+ - * /` | sim (`SLASH` também é prefixo de comentário) |
| `LT` `GT` `ASSIGN` | `<` `>` `=` (prefixos de `<=`, `>=`, `==`) | sim |
| `LE` `GE` `EQ` `NEQ` | `<=` `>=` `==` `!=` | sim |
| `BANG` | `!` sozinho | **não** (erro) |
| `SEMI` `LPAR` `RPAR` `LBRACE` `RBRACE` | `; ( ) { }` | sim |
| `LINE_COMMENT` | `//` e o que vier até `\n` | sim (descartado) |
| `BLOCK` | dentro de `/* … ` | **não** (se o texto acabar aqui: não fechado) |
| `BLOCK_STAR` | dentro de `/* …` logo após um `*` | **não** |
| `BLOCK_END` | `*/` consumido | sim (descartado) |

### Tabela de transições δ(estado, classe)

`—` = sem transição (o autômato para; se o estado atual é de aceitação, emite-se o token; senão há erro léxico). Estados terminais sem saída (`PLUS`, `LE`, `SEMI`, `BLOCK_END`, …) são omitidos das linhas por não terem nenhuma transição; as de `BLOCK`/`BLOCK_STAR`/`LINE_COMMENT` completam a tabela abaixo.

| estado | `letra` | `dígito` | `esp/tab` | `\n` | `+` | `-` | `*` | `/` | `<` | `>` | `=` | `!` | `;` | `(` | `)` | `{` | `}` | `outro` |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| `S0` | ID | INT | WS | WS | PLUS | MINUS | STAR | SLASH | LT | GT | ASSIGN | BANG | SEMI | LPAR | RPAR | LBRACE | RBRACE | — |
| `ID` | ID | ID | — | — | — | — | — | — | — | — | — | — | — | — | — | — | — | — |
| `INT` | E_NUM | INT | — | — | — | — | — | — | — | — | — | — | — | — | — | — | — | — |
| `E_NUM` | E_NUM | E_NUM | — | — | — | — | — | — | — | — | — | — | — | — | — | — | — | — |
| `WS` | — | — | WS | WS | — | — | — | — | — | — | — | — | — | — | — | — | — | — |
| `LT` | — | — | — | — | — | — | — | — | — | — | LE | — | — | — | — | — | — | — |
| `GT` | — | — | — | — | — | — | — | — | — | — | GE | — | — | — | — | — | — | — |
| `ASSIGN` | — | — | — | — | — | — | — | — | — | — | EQ | — | — | — | — | — | — | — |
| `BANG` | — | — | — | — | — | — | — | — | — | — | NEQ | — | — | — | — | — | — | — |
| `SLASH` | — | — | — | — | — | — | BLOCK | LINE_COMMENT | — | — | — | — | — | — | — | — | — | — |
| `LINE_COMMENT` | LINE_COMMENT | LINE_COMMENT | LINE_COMMENT | — | LINE_COMMENT | LINE_COMMENT | LINE_COMMENT | LINE_COMMENT | LINE_COMMENT | LINE_COMMENT | LINE_COMMENT | LINE_COMMENT | LINE_COMMENT | LINE_COMMENT | LINE_COMMENT | LINE_COMMENT | LINE_COMMENT | LINE_COMMENT |
| `BLOCK` | BLOCK | BLOCK | BLOCK | BLOCK | BLOCK | BLOCK | BLOCK_STAR | BLOCK | BLOCK | BLOCK | BLOCK | BLOCK | BLOCK | BLOCK | BLOCK | BLOCK | BLOCK | BLOCK |
| `BLOCK_STAR` | BLOCK | BLOCK | BLOCK | BLOCK | BLOCK | BLOCK | BLOCK_STAR | BLOCK_END | BLOCK | BLOCK | BLOCK | BLOCK | BLOCK | BLOCK | BLOCK | BLOCK | BLOCK | BLOCK |

Linhas omitidas (todas as colunas `—`): `PLUS`, `MINUS`, `STAR`, `LE`, `GE`, `EQ`, `NEQ`, `SEMI`, `LPAR`, `RPAR`, `LBRACE`, `RBRACE`, `BLOCK_END`. Casos particulares lidos na tabela:

* `S0 --letra--> ID`, `ID --letra|dígito--> ID`: ER `L(L|D)*`.
* `INT --letra--> E_NUM`: é o que detecta `1x`.
* `SLASH --/--> LINE_COMMENT` e `SLASH --*--> BLOCK`: a divisão e os dois comentários compartilham o prefixo `/`.
* `BLOCK_STAR --*--> BLOCK_STAR` e `BLOCK_STAR --/--> BLOCK_END`: tratam `**/` e `***/` corretamente; `/*/` **não** fecha o comentário (de `BLOCK`, o `/` leva a `BLOCK`).

### Como a tabela foi derivada

Cada ER do quadro de tokens foi convertida em autômato (Thompson → subconjuntos → minimização) e os autômatos foram unidos a partir de um único estado inicial; estados equivalentes e prefixos comuns (`/`, `<`, `=`, `!`) foram fundidos. A construção e a prova estão em `docs/relatorio.pdf`, seção "Análise léxica".
