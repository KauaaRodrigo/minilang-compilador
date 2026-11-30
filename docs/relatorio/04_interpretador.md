# Interpretador e tabela de símbolos (item e)

Implementação: `src/interpreter.py` (classes `TabelaSimbolos` e `Interpretador`). Testes: `tests/validos/test_interpreter_valido.py`, `tests/validos/test_lacos.py`, `tests/invalidos/test_interpreter_invalido.py` e `tests/invalidos/test_laco_infinito.py`.

O interpretador percorre a AST (*tree-walking*): `executar` trata os nós `Comando` e `avaliar` trata os nós `Expressao`. Não há fase de verificação estática de tipos: as restrições S1 a S5 de `docs/gramatica.md` §3 são verificadas durante a execução, no momento em que cada nó é visitado.

## 1. Tabela de símbolos

**Estrutura.** Como a MiniLang tem um único escopo global (blocos agrupam comandos, mas não criam escopo; escopo aninhado está fora do escopo do projeto), a tabela é um único mapeamento finito σ : Id ⇀ V, de identificadores para valores, implementado como um dicionário Python (`TabelaSimbolos._simbolos: dict[str, int | bool]`), isto é, uma tabela *hash*. A tabela não armazena o tipo em separado: o tipo de uma variável é o do último valor atribuído (tipagem dinâmica, §3 da gramática), e é obtido do próprio valor.

| Operação | Assinatura em `TabelaSimbolos` | Efeito | Custo médio |
|------|-----------|--------------------|----|
| inserção | `inserir(nome, valor, linha)` (alias `definir`) | σ ← σ[nome ↦ valor]; cria a entrada ou sobrescreve a existente; recusa valores que não sejam `int`/`bool` | O(1) |
| busca | `buscar(nome, linha)` | devolve σ(nome); se nome ∉ dom σ, lança `ErroSemantico("Variável 'nome' não definida.")` (S1) | O(1) |
| consulta de tipo | `tipo_de(nome, linha)` | `'bool'` ou `'int'`, conforme o valor armazenado | O(1) |
| auxiliares | `existe`, `estado`, `limpar` | pertinência, cópia do estado (para testes), esvaziamento antes de cada execução | O(1), O(n), O(n) |

**Suficiência para as verificações semânticas.** Cada restrição exige uma informação; a tabela fornece todas as que dependem de nomes:

- **S1 (definição antes do uso):** é exatamente o caso de falha de `buscar`. Toda leitura de variável (`Variavel` em `avaliar`) passa por `buscar`, inclusive nas três cláusulas do `for` e na condição do `while`; logo nenhuma leitura de nome indefinido escapa.
- **S2, S3 e S4 (tipos):** precisam do tipo de cada operando. Como o tipo de uma variável é o do valor que ela guarda, o valor devolvido por `buscar` basta. O interpretador distingue `bool` de `int` com `isinstance(v, bool)`, testado *antes* de `int`, porque em Python `bool` é subclasse de `int`.
- **S5 (divisão por zero):** depende só do valor do divisor, não da tabela.
- **Limite de iterações:** usa um contador local a cada ativação de laço, não a tabela.

Uma tabela de escopos empilhados seria necessária para funções ou blocos com variáveis locais, que estão fora do escopo da MiniLang. Um único dicionário é, portanto, suficiente e mínimo.

## 2. Semântica operacional

Usamos semântica natural (*big-step*), no estilo de Nielson e Nielson (2007). Valores: $V = \mathbb{Z} \cup \mathbb{B}$, com $\mathbb{B} = \{tt, ff\}$ disjunto de $\mathbb{Z}$ (na MiniLang, `true` não é o inteiro 1). Estado: $\sigma : Id \rightharpoonup V$ (a tabela de símbolos). Saída: $o$, sequência de linhas impressas. Os julgamentos são:

- $\langle e, \sigma\rangle \Downarrow v$ — a expressão $e$ avalia para $v$ no estado $\sigma$ (expressões não alteram o estado);
- $\langle c, \sigma, o\rangle \Downarrow \langle \sigma', o'\rangle$ — o comando $c$ leva o estado $\sigma$ e a saída $o$ a $\sigma'$ e $o'$;
- em ambos, a conclusão pode ser **erro**$(m)$, com a mensagem $m$ do catálogo do item (f).

**Expressões.**

$$\frac{}{\langle n, \sigma\rangle \Downarrow n}\;\textsc{Int}
\qquad
\frac{}{\langle \texttt{true}, \sigma\rangle \Downarrow tt}\;\textsc{True}
\qquad
\frac{x \in \mathrm{dom}\,\sigma}{\langle x, \sigma\rangle \Downarrow \sigma(x)}\;\textsc{Var}
\qquad
\frac{x \notin \mathrm{dom}\,\sigma}{\langle x, \sigma\rangle \Downarrow \mathbf{erro}(\text{S1})}\;\textsc{Var-Erro}$$

$$\frac{\langle e_1, \sigma\rangle \Downarrow v_1 \quad \langle e_2, \sigma\rangle \Downarrow v_2 \quad v_1, v_2 \in \mathbb{Z} \quad \oplus \in \{+,-,*\}}{\langle e_1 \oplus e_2, \sigma\rangle \Downarrow v_1 \oplus v_2}\;\textsc{Arit}$$

$$\frac{\langle e_1, \sigma\rangle \Downarrow v_1 \quad \langle e_2, \sigma\rangle \Downarrow v_2 \quad v_1, v_2 \in \mathbb{Z} \quad v_2 \neq 0}{\langle e_1 / e_2, \sigma\rangle \Downarrow \operatorname{sinal}(v_1 v_2)\,\lfloor |v_1| / |v_2| \rfloor}\;\textsc{Div}$$

$$\frac{\langle e_1, \sigma\rangle \Downarrow v_1 \quad \langle e_2, \sigma\rangle \Downarrow v_2 \quad v_1, v_2 \in \mathbb{Z} \quad \mathrel{R} \in \{<,>,\le,\ge\}}{\langle e_1 \mathrel{R} e_2, \sigma\rangle \Downarrow (v_1 \mathrel{R} v_2)}\;\textsc{Ordem}$$

$$\frac{\langle e_1, \sigma\rangle \Downarrow v_1 \quad \langle e_2, \sigma\rangle \Downarrow v_2 \quad v_1, v_2 \text{ do mesmo tipo}}{\langle e_1 == e_2, \sigma\rangle \Downarrow (v_1 = v_2)}\;\textsc{Igual}$$

`!=` é análogo a `==`. Regras de erro: se $v_1$ ou $v_2$ não é inteiro em **Arit**, **Div** ou **Ordem**, o resultado é **erro**(S2/S3, "Tipo incompatível em operando … de 'op'"); se $v_2 = 0$ em **Div**, **erro**(S5, "Divisão por zero."); se os tipos diferem em **Igual**, **erro**(S3). A divisão trunca em direção a zero ($-7/2 = -3$). Os dois operandos são avaliados **da esquerda para a direita e antes** de qualquer verificação de tipo; se a avaliação de um operando dá erro, esse erro é o resultado (propagação). O menos unário é `0 - e` (seção "AST", §3).

**Comandos.**

$$\frac{\langle e, \sigma\rangle \Downarrow v}{\langle x = e,\, \sigma, o\rangle \Downarrow \langle \sigma[x \mapsto v],\, o\rangle}\;\textsc{Atrib}
\qquad
\frac{\langle e, \sigma\rangle \Downarrow v}{\langle \texttt{print}(e),\, \sigma, o\rangle \Downarrow \langle \sigma,\, o \cdot \mathit{fmt}(v)\rangle}\;\textsc{Print}$$

$$\frac{}{\langle \{\,\},\, \sigma, o\rangle \Downarrow \langle \sigma, o\rangle}\;\textsc{Bloco-Vazio}
\qquad
\frac{\langle c_1, \sigma, o\rangle \Downarrow \langle \sigma_1, o_1\rangle \quad \langle \{c_2 \ldots c_n\}, \sigma_1, o_1\rangle \Downarrow \langle \sigma', o'\rangle}{\langle \{c_1\, c_2 \ldots c_n\},\, \sigma, o\rangle \Downarrow \langle \sigma', o'\rangle}\;\textsc{Seq}$$

$$\frac{\langle e, \sigma\rangle \Downarrow tt \quad \langle b_1, \sigma, o\rangle \Downarrow \langle \sigma', o'\rangle}{\langle \texttt{if}(e)\, b_1\, \texttt{else}\, b_2,\, \sigma, o\rangle \Downarrow \langle \sigma', o'\rangle}\;\textsc{If-V}$$

$$\frac{\langle e, \sigma\rangle \Downarrow ff \quad \langle b_2, \sigma, o\rangle \Downarrow \langle \sigma', o'\rangle}{\langle \texttt{if}(e)\, b_1\, \texttt{else}\, b_2,\, \sigma, o\rangle \Downarrow \langle \sigma', o'\rangle}\;\textsc{If-F}$$

$\mathit{fmt}$ escreve inteiros em decimal e booleanos como `true`/`false`. Sem `else`, **If-F** termina em $\langle \sigma, o\rangle$. Um bloco é a sequência de seus comandos; `Programa` é executado como um bloco a partir de $\langle \emptyset, \varepsilon\rangle$, e cada chamada a `interpretar` recomeça desse estado. Se $\langle e, \sigma\rangle \Downarrow v \in \mathbb{Z}$ na condição, o resultado é **erro**(S4).

**Laços.** Seja $N$ o limite de iterações (`max_iteracoes`, padrão 10 000) e $W_k$ o laço `while (e) b` depois de $k$ execuções do corpo nesta ativação; `while (e) b` é $W_0$.

$$\frac{\langle e, \sigma\rangle \Downarrow ff}{\langle W_k, \sigma, o\rangle \Downarrow \langle \sigma, o\rangle}\;\textsc{While-F}
\qquad
\frac{\begin{array}{c}\langle e, \sigma\rangle \Downarrow tt \quad k < N \quad \langle b, \sigma, o\rangle \Downarrow \langle \sigma_1, o_1\rangle\\ \langle W_{k+1}, \sigma_1, o_1\rangle \Downarrow \langle \sigma', o'\rangle\end{array}}{\langle W_k, \sigma, o\rangle \Downarrow \langle \sigma', o'\rangle}\;\textsc{While-V}$$

$$\frac{\langle e, \sigma\rangle \Downarrow tt \quad k = N}{\langle W_k, \sigma, o\rangle \Downarrow \mathbf{erro}(\text{limite})}\;\textsc{While-Lim}
\qquad
\frac{\langle e, \sigma\rangle \Downarrow v \in \mathbb{Z}}{\langle W_k, \sigma, o\rangle \Downarrow \mathbf{erro}(\text{S4})}\;\textsc{While-Tipo}$$

Em palavras: *testa a condição; se for falsa, termina; se for verdadeira, executa o corpo e repete*. A condição é testada antes de cada volta, inclusive da primeira (o laço pode não executar nenhuma vez), e precisa ser booleana em todas as avaliações.

Para `for (a; e; u) b`, seja $F_k$ o laço depois de $k$ voltas:

$$\frac{\langle a, \sigma, o\rangle \Downarrow \langle \sigma_0, o_0\rangle \quad \langle F_0, \sigma_0, o_0\rangle \Downarrow \langle \sigma', o'\rangle}{\langle \texttt{for}(a; e; u)\, b,\, \sigma, o\rangle \Downarrow \langle \sigma', o'\rangle}\;\textsc{For}
\qquad
\frac{\langle e, \sigma\rangle \Downarrow ff}{\langle F_k, \sigma, o\rangle \Downarrow \langle \sigma, o\rangle}\;\textsc{For-F}$$

$$\frac{\begin{array}{c}\langle e, \sigma\rangle \Downarrow tt \quad k < N \quad \langle b, \sigma, o\rangle \Downarrow \langle \sigma_1, o_1\rangle\\ \langle u, \sigma_1, o_1\rangle \Downarrow \langle \sigma_2, o_2\rangle \quad \langle F_{k+1}, \sigma_2, o_2\rangle \Downarrow \langle \sigma', o'\rangle\end{array}}{\langle F_k, \sigma, o\rangle \Downarrow \langle \sigma', o'\rangle}\;\textsc{For-V}$$

com **For-Lim** e **For-Tipo** análogas às do `while`. Em palavras: *executa a inicialização (uma vez); testa a condição; se verdadeira, executa o corpo, depois a atualização, e repete; se falsa, termina*. A atualização é avaliada no estado deixado pelo corpo, por isso pode ler variáveis criadas nele (teste `test_quantidade_ordem_e_limite_exato`). O `for` equivale a `a; while (e) { b; u }`, mas é executado sem essa tradução (seção "AST", §4).

**Propagação de erros.** Se qualquer premissa resulta em **erro**$(m)$, a conclusão também é **erro**$(m)$ e nenhuma premissa posterior é avaliada. Os efeitos já realizados não são desfeitos: as linhas impressas antes do erro continuam na saída da máquina (e no terminal) e as atribuições anteriores continuam na tabela.

**Correspondência com o código.**

| Regras | Código em `src/interpreter.py` |
|-----------|----------------|
| Int, True, Var, Var-Erro | `avaliar` (`LiteralInt`, `LiteralBool`, `Variavel` → `tabela.buscar`) |
| Arit, Div, Ordem, Igual e seus erros | `_avaliar_operacao_binaria`, `_exigir_int`, `_divisao_inteira` |
| Atrib, Print, Seq, Bloco-Vazio | `executar` (`Atribuicao` → `tabela.inserir`; `Print`; `Programa`/`Bloco`) |
| If-V, If-F e erro S4 | `_executar_if` + `_exigir_bool` |
| While-F, While-V, While-Lim, While-Tipo | `_executar_while`: avalia e exige `bool`, sai se falsa, compara o contador com `max_iteracoes`, executa o corpo |
| For, For-F, For-V, For-Lim, For-Tipo | `_executar_for`: inicialização, depois o mesmo laço, com a atualização após o corpo |

## 3. Justificativa formal

Chamamos de **programa válido** um programa léxica e sintaticamente correto cuja execução, a partir do estado vazio, não viola nenhuma das restrições S1 a S5 e não excede o limite de iterações. Como a verificação é dinâmica, a definição se refere às construções efetivamente executadas: um erro num ramo nunca visitado não torna o programa inválido (item f, "Interrupção e estado observável").

**Teorema 6 (adequação do interpretador).** Seja p a AST de um programa aceito pelo parser. (i) Se $\langle p, \emptyset, \varepsilon\rangle \Downarrow \langle \sigma, o\rangle$, então `interpretar(p)` devolve $o$ e deixa a tabela igual a $\sigma$. (ii) Se $\langle p, \emptyset, \varepsilon\rangle \Downarrow \mathbf{erro}(m)$, então `interpretar(p)` lança `ErroSemantico` com a mensagem $m$. (iii) Exatamente um dos dois casos ocorre, e `interpretar(p)` sempre termina.

*Demonstração.* (i) e (ii), por indução estrutural na AST, com indução interna em $N - k$ para os laços (bem fundada, pois $0 \le k \le N$). Cada ramo de `executar`/`avaliar` implementa uma única regra da §2 (tabela acima), avalia as premissas na mesma ordem da regra e constrói o mesmo resultado. Nas regras de laço, o código testa a condição, exige `bool`, sai se ela é falsa, compara `iteracoes` com `max_iteracoes` e só então executa o corpo (e, no `for`, a atualização), incrementando o contador: é exatamente a sequência de premissas de While-V/For-V, com While-Lim/For-Lim quando $k = N$. `executar` e `avaliar` não capturam exceções; logo um `ErroSemantico` lançado numa premissa sobe sem alteração, como na regra de propagação. Pela hipótese de indução aplicada aos filhos, cada caso produz o resultado da regra.

(iii) A semântica é determinística: para cada forma de nó e cada valor das premissas, exatamente uma regra se aplica (as regras de cada construção têm premissas mutuamente exclusivas: $tt$, $ff$ ou inteiro; $k < N$ ou $k = N$). Ela também é total sobre ASTs finitas: cada expressão é avaliada por recursão em subárvores estritamente menores, e cada ativação de laço executa no máximo $N$ voltas antes de While-Lim/For-Lim. Logo toda execução termina com um resultado ou com um erro. ∎

**Consequência para as entradas exigidas pelo enunciado.**

- *Laço com condição não booleana:* While-Tipo/For-Tipo. `while (10) {…}` termina com "Tipo incompatível em condição do laço 'while': esperado 'bool', obtido 'int'." sem executar o corpo (testes `test_condicao_nao_booleana_if_while_for` e `test_catalogo_semantico`).
- *Variável de controle não definida:* Var-Erro numa das cláusulas. Em `for (i = 0; j < 3; i = i + 1)`, a condição lê `j` ∉ dom σ; em `for (i = i + 1; …)`, a própria inicialização lê `i` antes de defini-lo (teste `test_variavel_de_controle_nao_definida_no_for`).
- *Programas válidos com laços:* zero, uma e N voltas, para `while` e `for`, com o limite exato (testes `test_while_zero_uma_e_varias_iteracoes`, `test_for_zero_uma_e_varias_iteracoes_e_ordem_clausulas` e `test_quantidade_ordem_e_limite_exato`); laço infinito interrompido pelo limite (`tests/invalidos/test_laco_infinito.py`).

**Limites da adequação, declarados.** (1) Pela indecidibilidade do problema da parada, nenhum interpretador consegue decidir, em geral, se um laço termina; o limite $N$ troca essa impossibilidade por uma restrição explícita: um programa que precisaria de mais de $N$ voltas numa ativação é rejeitado, ainda que terminasse. $N$ é configurável (`Interpretador(max_iteracoes=…)`). (2) `executar` e `avaliar` são recursivos: uma AST muito profunda (por exemplo, uma soma com cerca de 500 parcelas, que o parser aceita) esgota a pilha do Python; o `RecursionError` é convertido em `ErroSemantico` ("profundo demais para o interpretador"), sem *traceback* (teste `test_expressao_longa_vira_erro_semantico_e_nao_traceback`). Fora desses dois limites de recursos, o teorema vale como enunciado.
