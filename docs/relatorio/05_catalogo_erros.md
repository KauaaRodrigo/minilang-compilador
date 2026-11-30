# Catálogo de erros (item f)

## Quando o texto não forma tokens (erros léxicos)

Catálogo reproduzido pela cadeia de execução da revisão F/G. As posições começam em 1. Para experimentar um caso, copie a primeira coluna para um arquivo UTF-8 e execute `python -m src caso.ml`.

+--------------------------+------------------------------------+------------------------------------------+
| Código MiniLang          | Mensagem exata do lexer            | Causa e regra de reconhecimento          |
+==========================+====================================+==========================================+
| ```                      | Erro léxico na linha 1, coluna 7:  | Em S0, a classe `OUTRO` não tem          |
| y = 3 @ x;               | caractere inválido '@'             | transição. Fora de um comentário, `@`    |
| ```                      |                                    | não inicia token da linguagem.           |
+--------------------------+------------------------------------+------------------------------------------+
| ```                      | Erro léxico na linha 1, coluna 1:  | `INT` reconhece `[0-9]+`. A letra após o |
| 1x                       | número malformado '1x'             | dígito leva a `E_NUM` e invalida o       |
| ```                      | (identificador não pode começar    | lexema inteiro. Um `ID` deve começar por |
|                          | com dígito)                        | letra ASCII ou sublinhado.               |
+--------------------------+------------------------------------+------------------------------------------+
| ```                      | Erro léxico na linha 2, coluna 1:  | O prefixo `/*` leva a `BLOCK`. Sem `*/`  |
| x = 1;                   | comentário de bloco não fechado    | antes do fim da entrada, o AFD não       |
| /* comentário sem        | (esperado '\*/')                   | alcança `BLOCK_END`, único estado final  |
| fim                      |                                    | desse comentário.                        |
| y = 2;                   |                                    |                                          |
| ```                      |                                    |                                          |
+--------------------------+------------------------------------+------------------------------------------+

### O ponto de parada do autômato

O lexer mantém um estado e a posição inicial de cada lexema. As expressões regulares descrevem as formas aceitas. A tabela de transições determina como tratar cada classe de caractere. Nos três casos acima, a varredura termina fora dos estados de aceitação. No comentário, a mensagem aponta a abertura que ficou sem par, mesmo que o arquivo termine em outra linha.

### Recuperação disponível

No terminal, a primeira `LexError` encerra a análise. Para inspecionar mais erros, crie `Lexer(fonte)` e chame `tokenize(recuperar=True)`. A instância registra as exceções em `erros`, descarta um caractere sem transição ou o trecho malformado já consumido e continua até EOF. O avanço assegura progresso. Descartar `1x` inteiro evita uma segunda queixa artificial sobre `x`. Um comentário aberto consome todo o sufixo, impossibilitando recuperar comandos ali contidos.

Evidência executável: `tests/invalidos/test_lexer_invalido.py`. A seção léxica está na seção "Análise léxica (item b)" deste relatório.

## Quando a sequência viola a gramática (erros sintáticos)

O parser consome a lista terminada em EOF. Cada chamada corresponde a uma produção da EBNF. O diagnóstico identifica a primeira expectativa que o token corrente impede de satisfazer.

+--------------------------+------------------------------------+------------------------------------------+
| Código MiniLang          | Mensagem exata do parser           | Produção e motivo formal                 |
+==========================+====================================+==========================================+
| ```                      | Erro sintático na linha 1, coluna  | Em `soma`, `+` exige um `termo` à        |
| x = (1 + ;               | 10: esperado expressão, encontrado | direita. O token `;` não inicia `unario` |
| ```                      | ';'.                               | nem `primario`. A violação ocorre antes  |
|                          |                                    | de verificar o fechamento do grupo.      |
+--------------------------+------------------------------------+------------------------------------------+
| ```                      | Erro sintático na linha 1, coluna  | `impressao` exige `print ( expressão )   |
| print((10 + 2);          | 15: esperado ')', encontrado ';'.  | ;`. O único `)` já fechou o grupo        |
| ```                      |                                    | interno. Falta o delimitador próprio de  |
|                          |                                    | `print`.                                 |
+--------------------------+------------------------------------+------------------------------------------+
| ```                      | Erro sintático na linha 1, coluna  | `laco_for` exige `atribuição ; expressão |
| for (i = 0; i < 10) {    | 19: esperado ';', encontrado ')'.  | ; atribuição`. O `)` tenta encerrar o    |
| print(i); }              |                                    | cabeçalho antes do segundo separador e   |
| ```                      |                                    | da atualização.                          |
+--------------------------+------------------------------------+------------------------------------------+

### Por que interromper no primeiro erro

A execução exige uma AST completa. O parser lança `ErroSintatico` com a expectativa e o token original, que conserva tipo, lexema, linha e coluna. O terminal imprime a mensagem e retorna 1. Nenhum comando do programa é executado quando o parsing falha. Essa decisão preserva o primeiro ponto de divergência e evita que o restante de um cabeçalho seja reinterpretado como comandos independentes.

Uma alternativa seria o modo pânico, descartando tokens até `;`, `}` ou EOF. Na MiniLang, `;` também separa cláusulas do `for` e `}` fecha blocos potencialmente aninhados. Uma retomada confiável precisaria respeitar esse contexto e impedir a execução de subárvores incompletas. Aqui o aluno corrige a primeira ocorrência e executa novamente. O custo é receber um só diagnóstico sintático por execução.

### Ligação com o exemplo do vídeo

No arquivo distribuído, quatro linhas de comentário e a atribuição de `soma` antecedem o `for`. A mesma divergência passa para a linha 6, coluna 19. Mesmo após inserir apenas o segundo `;`, ainda falta uma atribuição. Os testes cobrem as duas formas, além do fim de arquivo dentro de bloco e de comparações encadeadas.

## Quando a árvore não pode executar (erros semânticos)

Os cinco programas têm tokens e estrutura válidos. A falha surge ao avaliar um nó alcançado pelo fluxo de execução. A AST conserva a linha de origem. A exceção semântica não dispõe de coluna.

+--------------------------+------------------------------------+------------------------------------------+
| Programa MiniLang        | Mensagem exata do interpretador    | Operação e restrição violada             |
+==========================+====================================+==========================================+
| ```                      | Erro semântico (linha 1): Variável | S1. Ao avaliar o argumento de `Print`, a |
| print(x);                | 'x' não definida.                  | busca de `x` na tabela global falha. O   |
| ```                      |                                    | nome ainda não recebeu valor.            |
+--------------------------+------------------------------------+------------------------------------------+
| ```                      | Erro semântico (linha 1): Divisão  | S5. Os operandos são inteiros, mas o     |
| print(10 / 0);           | por zero.                          | divisor avaliado é zero. A divisão       |
| ```                      |                                    | inteira não está definida nesse ponto.   |
+--------------------------+------------------------------------+------------------------------------------+
| ```                      | Erro semântico (linha 1): Tipo     | S4. A condição tem tipo `int`. O teste   |
| while (10) { print(1);   | incompatível em condição do laço   | anterior à entrada no corpo exige        |
| }                        | 'while': esperado 'bool', obtido   | `bool`; nenhuma impressão ocorre.        |
| ```                      | 'int'.                             |                                          |
+--------------------------+------------------------------------+------------------------------------------+
| ```                      | Erro semântico (linha 1): Variável | S1. Na inicialização, a leitura de `i`   |
| for (i=i+1; i<2;         | 'i' não definida.                  | no lado direito precede a escrita no     |
| i=i+1) {}                |                                    | lado esquerdo. A máquina começa com      |
| ```                      |                                    | tabela vazia.                            |
+--------------------------+------------------------------------+------------------------------------------+
| ```                      | Erro semântico (linha 1): Tipo     | S2. O operador `+` exige dois inteiros.  |
| print(true + 1);         | incompatível em operando esquerdo  | O operando esquerdo é `bool`. A MiniLang |
| ```                      | de '+': esperado 'int', obtido     | distingue os dois tipos mesmo no         |
|                          | 'bool'.                            | hospedeiro Python.                       |
+--------------------------+------------------------------------+------------------------------------------+

### Interrupção e estado observável

Atribuir significa avaliar o lado direito e só então inserir ou atualizar a associação nome–valor. Ao surgir uma `ErroSemantico`, o nó inválido não produz valor. Propagar a exceção evita inventar um resultado para prosseguir. Impressões e atribuições anteriores continuam observáveis na máquina, sem desfazer efeitos prévios. Uma nova chamada a `interpretar` reinicia a tabela e a saída. Um erro num ramo nunca visitado pode permanecer latente.

As regras S1 a S5 estão em `docs/gramatica.md`. Os casos partindo do texto estão em `TestDiagnosticosDesdeFonte`. Os testes diretos com AST também verificam o diagnóstico isoladamente.
