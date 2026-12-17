import pytest

from paginas import PaginaAlertas

pytestmark = pytest.mark.ui


@pytest.mark.regresion
def test_alerta_simple(page, datos):
    esperado = datos["alertas"]
    pagina = PaginaAlertas(page).abrir()
    assert pagina.alerta() == esperado["mensaje_alerta"]
    assert pagina.resultado() == esperado["resultado_alerta"]


@pytest.mark.parametrize("aceptar, clave", [
    (True, "resultado_confirmar_aceptar"),
    (False, "resultado_confirmar_cancelar"),
])
def test_confirmacion(page, datos, aceptar, clave):
    pagina = PaginaAlertas(page).abrir()
    pagina.confirmar(aceptar)
    assert pagina.resultado() == datos["alertas"][clave]


def test_prompt(page, datos):
    esperado = datos["alertas"]
    pagina = PaginaAlertas(page).abrir()
    pagina.escribir_en_prompt(esperado["texto_prompt"])
    assert pagina.resultado() == esperado["resultado_prompt"]
