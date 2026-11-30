# Análise léxica (item b)

Esta seção justifica, formalmente, que o lexer de `src/lexer.py` reconhece exatamente os tokens da MiniLang. As demais seções do relatório (análise sintática, AST, semântica, erros e análise crítica do uso de IA) estão nas seções seguintes deste documento. A tabela de tokens e a tabela de transições completas estão em `docs/gramatica.md`, seção "5. Lexer".

## 1. Especificação léxica: expressões regulares

Seja Σ o alfabeto de `docs/gramatica.md` §1.1, com L = `[A-Za-z_]`, D = `[0-9]`. Cada categoria de token é descrita por uma expressão regular, ou seja, por uma linguagem regular:

| Token | Expressão regular |
|---|---|
| `ID` | r~id~ = L (L ∪ D)\* |
| `INT` | r~int~ = D⁺ |
| operadores e delimitadores | r~op~ = `+` ∪ `-` ∪ `*` ∪ `/` ∪ `<` ∪ `>` ∪ `=` ∪ `<=` ∪ `>=` ∪ `==` ∪ `!=` ∪ `;` ∪ `(` ∪ `)` ∪ `{` ∪ `}` |
| brancos | r~ws~ = (espaço ∪ `\t` ∪ `\r` ∪ `\n`)⁺ |
| comentário de linha | r~lc~ = `//` (U − `\n`)\* |
| comentário de bloco | r~bc~ = `/*` (¬`*` ∪ `*`⁺ ¬(`*` ∪ `/`))\* `*`⁺ `/` |
| palavras reservadas | K = {`if`, `else`, `while`, `for`, `print`, `true`, `false`} (conjunto finito) |

Nas duas expressões de comentário, U denota o conjunto de todos os caracteres (Unicode), e não apenas Σ, porque comentários aceitam caracteres fora de Σ (`docs/gramatica.md` §1.1); ¬X abrevia U − X.

A especificação do lexer é a união R = r~id~ ∪ r~int~ ∪ r~op~ ∪ r~ws~ ∪ r~lc~ ∪ r~bc~, com a ressalva de que ID = L(r~id~) − K e de que `INT` não pode ser seguido de L ∪ D (§4).

Como as linguagens regulares são fechadas sob união, interseção, complemento e diferença com conjunto finito, ID = L(r~id~) − K é regular. O reconhecedor existe e é um AFD.

## 2. Das expressões regulares ao autômato

Seguimos a construção estudada na disciplina, em quatro passos:

1. **ER → AFN-ε (Thompson):** cada r~i~ vira um AFN-ε com um único estado inicial e um único final. A união de todos é obtida acrescentando um novo estado inicial com transições-ε para o inicial de cada AFN.
2. **AFN-ε → AFD (construção de subconjuntos):** cada estado do AFD é um conjunto de estados do AFN. O estado final de um conjunto é rotulado com o token de maior prioridade entre os finais que ele contém (prioridade: palavra reservada > `ID`; em todos os demais casos os padrões são disjuntos).
3. **Minimização:** estados indistinguíveis são fundidos. Resultam os estados `ID`, `INT`, `WS`, `SLASH`, `LT`, … da tabela.
4. **Partição do alfabeto em classes:** caracteres que têm o mesmo comportamento em todos os estados (as 52 letras e `_`, 53 caracteres; os 10 dígitos) são agrupados em uma única coluna, `letra` e `dígito`. A tabela fica com 18 colunas em vez de |Σ|.

O resultado é o AFD parcial M = (Q, Σ~c~, δ, S0, F) em que Σ~c~ é o conjunto das 18 classes. Ele está desenhado abaixo (estados de aceitação com círculo duplo; estados de erro, não aceitantes, tracejados em vermelho) e tabulado em `docs/gramatica.md`; o código usa essa mesma tabela (`TRANSICOES` em `lexer.py`, e a tabela do documento é gerada a partir dela por `tabela_de_transicoes_md()`).

![AFD do lexer da MiniLang. Os 26 estados de Q aparecem separadamente, inclusive os oito estados de símbolo único (`PLUS`, `MINUS`, `STAR`, `SEMI`, `LPAR`, `RPAR`, `LBRACE`, `RBRACE`), que são distinguíveis porque emitem tokens diferentes. A figura é gerada a partir de `TRANSICOES` por `python scripts/gerar_afd.py`.](../diagrams/afd_lexer.png){width=72%}

## 3. O lexer implementado e a relação com o AFD

O algoritmo de `Lexer.tokenize` é o laço clássico de maior correspondência:

```
enquanto há entrada:
    q ← S0; j ← i
    enquanto δ(q, classe(fonte[j])) está definida:  q ← δ(...); j ← j+1
    se q ∈ F:  emite token(q, fonte[i:j])    (ou descarta, se for branco/comentário)
    senão:     erro léxico (mensagem associada a q)
    i ← j
```

Os **tokens `while` e `for`** são reconhecidos assim: o AFD lê `while` pelo caminho S0 —letra→ `ID` (cada letra mantém o estado `ID`); ao parar, o lexema é consultado em K, e o tipo do token passa de `ID` para `while`. Isso equivale a um AFD em que cada palavra reservada tem sua própria cadeia de estados (K é finito) e que, na colisão, dá prioridade à palavra reservada; a consulta a K é apenas a forma compacta dessa construção (o AFD não cresce de 26 para cerca de 53 estados: os prefixos distintos das sete palavras reservadas acrescentariam 27 estados). Para `whiles`, `format` ou `if1` o AFD continua em `ID` além do prefixo; o lexema inteiro não está em K e o token é `ID`.

## 4. Justificativa formal

**Teorema 1 (correção e completude por token).** Para todo lexema w, δ\*(S0, w) ∈ F com rótulo t se, e somente se, w ∈ L(r~t~) (com ID = L(r~id~) − K e prioridade de K sobre ID).

*Demonstração (por tipo de token).* (⇐) Seja w = a~1~…a~n~ ∈ L(r~t~). Por indução em n, mostramos que existe um caminho em M rotulado por w até um estado de aceitação do tipo t:

- **ID:** a~1~ ∈ L, logo δ(S0, L) = `ID`; para cada a~k~ ∈ L ∪ D, δ(`ID`, a~k~) = `ID`. O estado `ID` é de aceitação. Se w ∈ K, o rótulo vira a própria palavra reservada (prioridade).
- **INT:** a~1~ ∈ D ⇒ `INT`; δ(`INT`, D) = `INT`.
- **Operadores:** cada símbolo de um caractere tem uma única transição de S0 para um estado de aceitação (`PLUS`, …, `SEMI`). Os de dois caracteres passam por um estado intermediário aceitante (`LT`, `GT`, `ASSIGN`) ou não aceitante (`BANG`): `<` → `LT` → `=` → `LE`; `!` → `BANG` → `=` → `NEQ`.
- **Brancos:** S0 → `WS`; δ(`WS`, branco) = `WS`.
- **Comentário de linha:** `/` → `SLASH`, `/` → `LINE_COMMENT`; δ(`LINE_COMMENT`, c) = `LINE_COMMENT` para todo c ≠ `\n`.
- **Comentário de bloco:** `/` → `SLASH`, `*` → `BLOCK`. Em `BLOCK`, todo caractere ≠ `*` permanece; `*` vai a `BLOCK_STAR`; em `BLOCK_STAR`, `*` permanece, `/` leva ao estado de aceitação `BLOCK_END`, e qualquer outro volta a `BLOCK`. Assim `BLOCK_END` é alcançado exatamente após uma ocorrência de `*`⁺`/` precedida pelo miolo, que é a forma de r~bc~.

(⇒) Em M, os caminhos que terminam em estado de aceitação foram todos enumerados acima; os estados de aceitação não têm outras entradas além das listadas (inspeção da tabela, `docs/gramatica.md`). Logo, todo lexema aceito com rótulo t pertence a L(r~t~). ∎

**Teorema 2 (determinismo e partição única).** δ é uma função parcial: cada par (estado, classe) tem no máximo um destino.

*Demonstração.* As classes particionam Σ (`classe(c)` retorna exatamente um valor para cada caractere), e `TRANSICOES` é um dicionário indexado por (estado, classe); cada chave existe uma vez. Logo não há duas transições de mesmo rótulo saindo de um mesmo estado, e M é determinístico. A partição de L, D, brancos e símbolos é disjunta por definição (L ∩ D = ∅ etc.). ∎

**Teorema 3 (segmentação única e terminação).** A sequência de tokens produzida para qualquer entrada é única, e o lexer termina em tempo O(n).

*Demonstração.* *Unicidade*: em cada posição i o lexer consome o **maior** prefixo para o qual δ\* está definida; se o estado em que o autômato para é de aceitação, emite o token correspondente; se não é, há erro léxico, sem retrocesso a um prefixo aceito mais curto. Como o AFD é determinístico e a prioridade entre K e ID é fixa, esse prefixo, o estado de parada e o rótulo são únicos. A ausência de retrocesso é intencional: em `a /* b`, o maior prefixo *aceito* a partir do `/` seria o próprio `/`, mas o lexer reporta comentário de bloco não fechado, que é o diagnóstico útil (ver "Erros como complemento", abaixo). *Terminação*: o estado S0 não é de aceitação e, se nenhuma transição sai de S0, o ramo de erro avança 1 caractere (`j = i + 1`); se alguma transição existe, o laço interno consome pelo menos 1. Logo i cresce estritamente a cada iteração. *Custo*: cada caractere é lido no laço interno uma única vez (o lexer não volta atrás; o lexema reconhecido é o consumido), portanto O(n). ∎

**Por que "maior correspondência" é necessária.** Sem ela, `<=` seria `<` seguido de `=`, e `whiles` seria `while` seguido de `s`. O AFD só *para* quando não há transição, então ele lê `<=` por inteiro; de `LT` existe a transição `=`. O teste `test_operadores_de_dois_caracteres_maior_correspondencia` cobre `===` → `==` `=` e `<==` → `<=` `=`.

**Caso `1x` (por que é erro léxico e não `INT` seguido de `ID`).** Pela definição de R, um `INT` não pode ser seguido de L ∪ D. Isso é um *contexto à direita* (lookahead), que um AFD puro sem lookahead exprime com um estado de erro: `INT` —letra→ `E_NUM` (não aceitante), que continua consumindo letras e dígitos para reportar o lexema malformado inteiro (`123abc9`) em uma única mensagem. Se o lexer devolvesse `INT(1) ID(x)`, o parser rejeitaria a cadeia, mas com um diagnóstico pior ("esperado `;`") em vez do verdadeiro: um número mal escrito.

**Erros como complemento.** Uma entrada é rejeitada exatamente quando o laço interno para em um estado não aceitante: S0 (nenhum caractere consumido, ex.: `@`), `E_NUM` (`1x`), `BANG` (`!` sem `=`) ou `BLOCK`/`BLOCK_STAR` (fim da entrada dentro de `/* …`: comentário não fechado). Esses são todos os estados não aceitantes de M (Q − F); portanto toda cadeia que o AFD não consegue aceitar termina em um deles, e a mensagem de erro é função do estado de parada.

**Estratégia de diagnóstico.** Por padrão o lexer para no primeiro erro (`LexError` com linha e coluna do início do lexema). Com `recuperar=True`, usa o modo pânico: registra o erro, descarta apenas o lexema inválido e continua a partir do ponto em que o autômato parou, o que permite reportar vários erros de uma só vez sem erros em cascata (o lexema malformado `1x` é descartado inteiro, não em dois pedaços).

## 5. Evidência experimental

- `tests/validos/test_lexer_valido.py` (entradas válidas e de borda: palavras reservadas `while`/`for`, prefixos de palavras reservadas, operadores compostos, comentários `/**/` e `/***/`).
- `tests/invalidos/test_lexer_invalido.py` (`@`, `1x`, comentário não fechado, `!` isolado, `/*/`, modo de recuperação).
- **Teste de equivalência:** 3000 cadeias aleatórias formadas por fragmentos da linguagem são lexadas pelo AFD e por um lexer de referência escrito diretamente com as ERs da §1 (módulo `re`). Em todas, ambos concordam quanto a haver erro e, sem erro, quanto à sequência de pares (tipo, lexema). Isso é evidência empírica complementar à prova (ela não a substitui).

Resultado da suíte quando esta seção foi escrita: `python -m pytest tests -q` → 45 passed. A suíte atual do repositório tem 157 testes (ver `docs/validacao.md`).
