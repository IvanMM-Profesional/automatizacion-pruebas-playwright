import pytest

from paginas import PaginaCasillas, PaginaDesplegable

pytestmark = pytest.mark.ui


@pytest.mark.regresion
def test_casillas_estado_inicial(page, datos):
    pagina = PaginaCasillas(page).abrir()
    esperado = datos["casillas"]
    assert pagina.numero() == esperado["numero"]
    assert [pagina.marcada(i) for i in range(pagina.numero())] == esperado["estado_inicial"]


def test_casillas_cambian_de_estado(page):
    pagina = PaginaCasillas(page).abrir()
    pagina.marcar(0)
    pagina.desmarcar(1)
    assert pagina.marcada(0) is True
    assert pagina.marcada(1) is False


@pytest.mark.regresion
def test_desplegable_opciones(page, datos):
    pagina = PaginaDesplegable(page).abrir()
    assert pagina.opciones_seleccionables() == datos["desplegable"]["opciones"]


@pytest.mark.parametrize("opcion", ["Option 1", "Option 2"])
def test_desplegable_seleccion(page, opcion):
    pagina = PaginaDesplegable(page).abrir()
    pagina.seleccionar(opcion)
    assert pagina.seleccionada() == opcion
