import pytest

from paginas import PaginaCargaDinamica, PaginaElementos

pytestmark = pytest.mark.ui


@pytest.mark.regresion
def test_carga_dinamica_muestra_mensaje(page, datos):
    pagina = PaginaCargaDinamica(page).abrir()
    pagina.iniciar()
    assert pagina.mensaje_final() == datos["carga_dinamica"]["mensaje_esperado"]


def test_anadir_y_eliminar_elementos(page, datos):
    veces = datos["elementos"]["anadir"]
    pagina = PaginaElementos(page).abrir()
    assert pagina.numero_anadidos() == 0
    pagina.anadir(veces)
    assert pagina.numero_anadidos() == veces
    pagina.eliminar_primero()
    assert pagina.numero_anadidos() == veces - 1
