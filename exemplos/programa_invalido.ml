// programa_invalido.ml - ERRO SINTÁTICO: laço for mal formado.
// Resultado esperado: erro sintático na linha 6 - o for exige TRÊS cláusulas
// ("inicialização; condição; atualização"); aqui falta a atualização
// (o parser espera ';' após a condição e encontra ')').
soma = 0;
for (i = 0; i < 10) {
    soma = soma + i;
}
