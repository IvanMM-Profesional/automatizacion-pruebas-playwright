"""Acceso.

Política del repositorio: ninguna credencial se guarda en el código ni en los datos.
- El caso negativo usa un usuario inexistente.
- El caso positivo solo se ejecuta si las credenciales llegan por variables de entorno
  (en CI, como secretos del repositorio). Sin ellas, la prueba se omite y lo indica.
"""

import os

import pytest

from paginas import PaginaLogin

pytestmark = pytest.mark.ui


@pytest.mark.regresion
def test_usuario_inexistente_es_rechazado(page, datos):
    d = datos["login"]
    pagina = PaginaLogin(page).abrir()
    pagina.entrar(d["usuario_inexistente"], d["clave_cualquiera"])
    assert d["aviso_usuario_invalido"] in pagina.aviso()
    assert not pagina.en_area_segura()


@pytest.mark.skipif(not (os.getenv("DEMO_USUARIO") and os.getenv("DEMO_CLAVE")),
                    reason="Credenciales de demostración no definidas en el entorno (DEMO_USUARIO / DEMO_CLAVE).")
def test_acceso_correcto(page, datos):
    pagina = PaginaLogin(page).abrir()
    pagina.entrar(os.environ["DEMO_USUARIO"], os.environ["DEMO_CLAVE"])
    assert datos["login"]["aviso_entrada_correcta"] in pagina.aviso()
    assert pagina.en_area_segura()
