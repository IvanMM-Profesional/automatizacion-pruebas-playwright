import pytest

from paginas import PaginaTablas

pytestmark = pytest.mark.ui


@pytest.mark.regresion
def test_tabla_estructura_y_total(page, datos):
    esperado = datos["tablas"]
    pagina = PaginaTablas(page).abrir()
    assert set(esperado["cabeceras_obligatorias"]).issubset(pagina.cabeceras())
    importes = pagina.importes(esperado["columna_importe"])
    assert len(importes) == esperado["filas"]
    assert sum(importes) == pytest.approx(esperado["total_importe"])


def test_tabla_ordenacion_por_importe(page, datos):
    columna = datos["tablas"]["columna_importe"]
    pagina = PaginaTablas(page).abrir()
    antes = pagina.importes(columna)
    pagina.ordenar_por(columna)
    despues = pagina.importes(columna)
    assert despues == sorted(antes)
