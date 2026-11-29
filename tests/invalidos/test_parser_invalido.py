# Esperado: cada tupla fixa a primeira expectativa violada e o token com sua posição.
import pytest

from src.parser import ErroSintatico, parse


@pytest.mark.parametrize("fonte, esperado, encontrado, linha, coluna", [
    ("x = (1 + ;", "expressão", ";", 1, 10),
    ("print((10 + 2);", "')'", ";", 1, 15),
    ("for (i = 0; i < 10) { print(i); }", "';'", ")", 1, 19),
    ("for (i=0; true; ) {}", "'ID'", ")", 1, 17),
    ("for (;true;i=1) {}", "'ID'", ";", 1, 6),
    ("for (i=0;;i=1) {}", "expressão", ";", 1, 10),
    ("while (true) {\n", "'}'", "EOF", 2, 1),
    ("x=1<2<3;", "';'", "<", 1, 6),
    ("x=true==true==true;", "';'", "==", 1, 13),
    ("}", "comando", "}", 1, 1),
])
def test_primeiro_erro(fonte, esperado, encontrado, linha, coluna):
    with pytest.raises(ErroSintatico) as erro:
        parse(fonte)
    assert str(erro.value) == (
        f"Erro sintático na linha {linha}, coluna {coluna}: "
        f"esperado {esperado}, encontrado {encontrado!r}."
    )
