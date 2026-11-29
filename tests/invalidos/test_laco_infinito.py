# Esperado: zero ou três impressões antes da exceção. Uma guarda independente
# faz o teste falhar mesmo se a proteção do interpretador for removida.
import pytest

from src.interpreter import ErroSemantico, Interpretador
from src.parser import parse


class InterpretadorVigiado(Interpretador):
    def __init__(self, max_iteracoes):
        super().__init__(max_iteracoes=max_iteracoes)
        self.avaliacoes = 0

    def avaliar(self, no):
        self.avaliacoes += 1
        if self.avaliacoes > 500:
            raise AssertionError("O programa ultrapassou o orçamento de avaliações do teste.")
        return super().avaliar(no)


@pytest.mark.parametrize("limite", [0, 3])
@pytest.mark.parametrize("tipo, fonte", [
    ("while", "while(true){print(1);}"),
    ("for", "for(i=0;true;i=i+1){print(1);}"),
])
def test_interrompe_antes_do_proximo_corpo(tipo, fonte, limite):
    maquina = InterpretadorVigiado(limite)
    with pytest.raises(ErroSemantico) as erro:
        maquina.interpretar(parse(fonte))
    assert str(erro.value) == (
        f"Erro semântico (linha 1): Limite máximo de iterações ({limite}) "
        f"excedido no laço '{tipo}'."
    )
    assert maquina.saida == ["1"] * limite
    if tipo == "for":
        assert maquina.tabela.buscar("i") == limite


@pytest.mark.parametrize("limite", [float("inf"), 1.5, True, -1])
def test_limite_deve_ser_inteiro_nao_negativo(limite):
    with pytest.raises(ValueError, match="inteiro não negativo"):
        Interpretador(max_iteracoes=limite)
