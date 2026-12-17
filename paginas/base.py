"""Clase base de los page objects.

Los selectores viven en los page objects y nunca en las pruebas: si la interfaz
cambia, se corrige en un solo sitio.
"""

from playwright.sync_api import Page


class PaginaBase:
    ruta: str = "/"

    def __init__(self, page: Page) -> None:
        self.page = page

    def abrir(self) -> "PaginaBase":
        # La URL base se define en pytest.ini (base_url) y la aplica pytest-playwright.
        self.page.goto(self.ruta)
        return self

    def titulo_cabecera(self) -> str:
        return self.page.locator("h3").first.inner_text().strip()
