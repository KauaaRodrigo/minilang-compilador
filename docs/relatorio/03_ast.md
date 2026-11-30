# Árvore sintática abstrata (item d)

Implementação: `src/ast_nodes.py`. Testes: `tests/validos/test_ast.py`. Diagramas: `docs/diagrams/ast_*` (gerados por `python scripts/gerar_diagramas.py`).

## 1. Definição formal dos nós

A AST é definida como um tipo algébrico: uma família de classes imutáveis (`@dataclass(frozen=True)`) com três classes base abstratas. `NoAST` é a raiz da hierarquia; `Expressao` agrupa os nós que produzem um valor (`int` ou `bool`); `Comando` agrupa os nós que alteram o estado ou a saída. Em notação de gramática abstrata:

```
Programa   ::= Programa(comandos: Comando*)
Comando    ::= Atribuicao(identificador: str, expressao: Expressao)
             | Print(expressao: Expressao)
             | If(condicao: Expressao, bloco_then: Bloco, bloco_else: Bloco?)
             | While(condicao: Expressao, corpo: Bloco)
             | For(inicializacao: Atribuicao, condicao: Expressao,
                   atualizacao: Atribuicao, corpo: Bloco)
             | Bloco(comandos: Comando*)
Expressao  ::= LiteralInt(valor: int) | LiteralBool(valor: bool)
             | Variavel(nome: str)
             | OperacaoBinaria(esquerda: Expressao, operador: Op, direita: Expressao)
Op         ::= + | - | * | / | < | > | <= | >= | == | !=
```

Todo nó tem ainda o campo opcional `linha` (só por palavra-chave e excluído da comparação, `compare=False`). Ele serve aos diagnósticos semânticos, mas não participa da igualdade estrutural: duas árvores com a mesma forma são iguais mesmo vindas de linhas diferentes (teste `test_igualdade_estrutural_ignora_linha`).

| Nó | Campos | Produção EBNF de origem | Restrições verificadas na construção (`__post_init__`) |
|--------|----------|-------------|----------------|
| `Programa` | `comandos` | `programa = { comando }` | lista ou tupla de `Comando`; normalizada para tupla |
| `Bloco` | `comandos` | `bloco = "{" { comando } "}"` | idem; pode ser vazio |
| `Atribuicao` | `identificador`, `expressao` | `atribuicao = ID "=" expressao` | nome não vazio; `expressao` é `Expressao` |
| `Print` | `expressao` | `impressao` | `expressao` é `Expressao` |
| `If` | `condicao`, `bloco_then`, `bloco_else` | `condicional` | blocos são `Bloco`; `bloco_else` pode ser `None` |
| `While` | `condicao`, `corpo` | `laco_while` | `condicao` é `Expressao`; `corpo` é `Bloco` |
| `For` | `inicializacao`, `condicao`, `atualizacao`, `corpo` | `laco_for` | as quatro partes são obrigatórias; inicialização e atualização são `Atribuicao` |
| `LiteralInt` | `valor` | `primario → INT` | `int` e **não** `bool` (em Python, `True` é instância de `int`) |
| `LiteralBool` | `valor` | `primario → "true" \| "false"` | `bool` |
| `Variavel` | `nome` | `primario → ID` | nome não vazio |
| `OperacaoBinaria` | `esquerda`, `operador`, `direita` | `igualdade`, `relacional`, `soma`, `termo` e `unario → "-" unario` (como `0 - e`) | operandos são `Expressao`; operador ∈ Op |

As restrições de construção tornam inválidas, já na criação da árvore, formas que a gramática não gera: um `For` sem atualização, um `While` cujo corpo não é bloco ou um `LiteralInt(True)` (testes `test_for_rejeita_clausulas_vazias_ou_invalidas`, `test_while_rejeita_condicao_ou_corpo_invalidos` e `test_literais_e_imutabilidade`). Os campos de `While` e `For` são exatamente os pedidos pelo enunciado: condição e corpo; inicialização, condição, atualização e corpo.

## 2. AST de um programa completo com laço

O programa de referência do enunciado (o mesmo de `docs/gramatica.md` §4, exemplo 1, sem o `print(y)` extra de `exemplos/programa_valido.ml`) produz a árvore abaixo. A figura é gerada pelo script a partir de uma AST montada à mão, e o teste `test_programa_completo_com_while_e_for` verifica a mesma estrutura; a AST que o parser devolve para esse texto é igual à da figura (`parse(fonte) == PROGRAMA_LACO`).

![Figura 4 — AST do programa de referência: `x = 10; y = 2 * (x + 5); while (x > 0) {…} soma = 0; for (i = 0; i < 5; i = i + 1) {…} if (soma > 20) {…} else {…}`. Os rótulos das arestas são os nomes dos campos; no `For`, as quatro arestas são `inicializacao`, `condicao`, `atualizacao` e `corpo`.](../diagrams/ast_programa_laco.png){width=100%}

## 3. Árvore concreta × árvore abstrata

A **árvore sintática concreta** (seção "Análise sintática", figuras 1 a 3) registra a derivação completa: um nó para cada produção aplicada e uma folha para cada token. A **árvore sintática abstrata** guarda só o que o significado do programa exige. Para o programa da figura acima, a árvore concreta gerada por `arvore_sintatica()` tem 153 nós internos e 82 folhas (os 82 tokens), enquanto a AST tem 47 nós.

O que a AST elimina, e por que isso não perde informação:

1. **Tokens de pontuação e palavras reservadas** (`;`, `(`, `)`, `{`, `}`, `=`, `if`, `else`, `while`, `for`, `print`). Cada um é determinado pela produção usada: um nó `While` sempre veio de `"while" "(" expressao ")" bloco`. Saber o tipo do nó é saber quais tokens estavam lá.
2. **Cadeias de produções unitárias** (`expressao → igualdade → relacional → soma → termo → unario → primario`). Um nó com um único filho e sem operador não calcula nada: seu valor é o do filho.
3. **Parênteses de agrupamento.** `primario → "(" expressao ")"` só existe para forçar a forma da árvore. Na AST, essa forma fica gravada diretamente na posição dos nós: em `(1 + 2) * 3`, a soma é filha esquerda do produto.
4. **A forma "achatada" das repetições.** `soma = termo { ("+" | "-") termo }` gera na árvore concreta um nó com filhos `termo + termo - termo`. O parser converte essa lista em operações binárias aninhadas à esquerda; a associatividade à esquerda, que estava implícita na regra de avaliação da repetição, passa a estar explícita na forma da AST (Proposição 3 da seção "Análise sintática").
5. **O menos unário como nó próprio.** `"-" e` é representado por `OperacaoBinaria(LiteralInt(0), "-", e)`, porque para todo inteiro n vale −n = 0 − n.

O que a AST **preserva**: os operadores e a ordem dos operandos; os nomes das variáveis e os valores dos literais; a ordem dos comandos em `Programa` e `Bloco`; a presença ou ausência de `else`; o papel de cada cláusula do `for`, em campos nomeados; e a linha de origem, para diagnósticos.

## 4. Justificativa formal: a AST preserva a semântica

Seja T(w) a árvore concreta de um programa w e α a função de abstração implementada pelo parser (T(w) ↦ AST). Defina ⟦·⟧~C~ como o significado dirigido pela sintaxe sobre a árvore concreta, regra a regra (por exemplo, o valor de `soma` com filhos t~0~ op~1~ t~1~ … op~k~ t~k~ é ((t~0~ op~1~ t~1~) …) op~k~ t~k~; o valor de `primario → "(" e ")"` é o valor de e; um nó unitário tem o valor do filho), e ⟦·⟧~A~ como a semântica operacional da AST (seção "Interpretador", §2).

**Proposição 5 (preservação).** Para todo programa w aceito pelo parser e todo estado inicial σ, ⟦T(w)⟧~C~(σ) = ⟦α(T(w))⟧~A~(σ): mesma saída, mesmo estado final ou o mesmo tipo de erro semântico.

*Demonstração* (indução estrutural na árvore concreta, um caso por produção).

- *Unitárias e parênteses.* ⟦A → B⟧~C~ = ⟦B⟧~C~ e ⟦primario → ( e )⟧~C~ = ⟦e⟧~C~; α devolve α(B) e α(e), respectivamente. Pela hipótese de indução, os valores coincidem.
- *Repetições.* Para `soma`/`termo`, ⟦·⟧~C~ é a dobra à esquerda dos operandos; α constrói `OperacaoBinaria(… OperacaoBinaria(α(t₀), op₁, α(t₁)) …, opₖ, α(tₖ))`, cuja avaliação (filhos antes do pai, esquerda antes da direita) é exatamente essa dobra (invariante da Proposição 3).
- *Não associativos.* `igualdade`/`relacional` têm no máximo um operador, e α produz no máximo um nó `OperacaoBinaria`, com os mesmos operandos.
- *Menos unário.* ⟦"-" e⟧~C~ = −v se ⟦e⟧~C~ = v é inteiro, e erro de tipo S2 se v é booleano. ⟦0 − α(e)⟧~A~ = 0 − v = −v no primeiro caso e erro S2 no segundo. O valor e a classe do erro coincidem; só o texto do diagnóstico difere ("operando direito de '-'"), o que não afeta a execução.
- *Comandos.* `Atribuicao`, `Print`, `If`, `While`, `For` e `Bloco` guardam exatamente os não terminais do lado direito da produção de origem (tabela da §1), em campos nomeados e na ordem do texto; os terminais descartados são constantes de cada produção (item 1 da §3). Logo a regra semântica de cada comando pode ser escrita sobre a AST sem consultar a árvore concreta, e a hipótese de indução se aplica aos filhos.
- *Sequências.* `Programa` e `Bloco` preservam a ordem dos comandos, e a semântica de uma sequência depende só dessa ordem.

Como todo caso preserva o significado, α preserva-o na árvore inteira. ∎

**Corolário (o que α não preserva, e por que não importa).** α não é injetiva: `x = (1 + 2);` e `x = 1 + 2;` têm a mesma AST. As duas árvores concretas diferem apenas em parênteses redundantes, que não mudam o significado. Logo nenhuma informação necessária à execução é perdida: a AST identifica programas que diferem só na sintaxe concreta, não programas com significados diferentes.

**Evidência executável.** `test_precedencia_1_mais_2_vezes_3` e `test_parenteses_1_mais_2_vezes_3_difere_estruturalmente` mostram que o agrupamento fica gravado na forma da árvore; `test_for_com_tres_clausulas_obrigatorias` verifica os quatro campos do `For`; `test_programa_completo_com_while_e_for` verifica a árvore da figura; e os testes do interpretador executam essas árvores e conferem a saída.

A decisão de **não** traduzir `for` para `while` (o *desugaring* `a; while (e) { b; u }`) é discutida no Caso 2 da análise crítica. Semanticamente, as duas formas seriam equivalentes; manter o nó `For` preserva a correspondência com o código-fonte, permite que o diagnóstico do limite de iterações cite o laço `'for'` e deixa explícito, nos campos, o que é passo do cabeçalho e o que é corpo.
