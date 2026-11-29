# Esperado: cada laço imprime os valores anteriores ao incremento e termina em n.
import pytest

from src.interpreter import Interpretador
from src.parser import parse


@pytest.mark.parametrize("n", [0, 1, 4])
@pytest.mark.parametrize("tipo", ["while", "for"])
def test_quantidade_ordem_e_limite_exato(tipo, n):
    if tipo == "while":
        fonte = f"i=0; while(i<{n}) {{ print(i); i=i+1; }}"
    else:
        # A atualização lê passo, que só é definido pelo corpo.
        fonte = f"for(i=0; i<{n}; i=i+passo) {{ print(i); passo=1; }}"
    maquina = Interpretador(max_iteracoes=n)
    assert maquina.interpretar(parse(fonte)) == [str(i) for i in range(n)]
    assert maquina.tabela.buscar("i") == n
    if tipo == "for":
        assert maquina.tabela.existe("passo") == (n > 0)
