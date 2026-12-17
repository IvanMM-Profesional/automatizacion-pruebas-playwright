import re

from playwright.sync_api import expect

from .base import PaginaBase


class PaginaTablas(PaginaBase):
    ruta = "/tables"

    def _tabla(self):
        return self.page.locator("#table1")

    def cabeceras(self) -> list[str]:
        return [t.strip() for t in self._tabla().locator("thead th").all_inner_texts()]

    def columna(self, nombre: str) -> list[str]:
        indice = self.cabeceras().index(nombre) + 1
        return [t.strip() for t in self._tabla().locator(f"tbody tr td:nth-child({indice})").all_inner_texts()]

    def importes(self, nombre: str) -> list[float]:
        return [float(v.replace("$", "").replace(",", "")) for v in self.columna(nombre)]

    def ordenar_por(self, nombre: str) -> None:
        cabecera = self._tabla().locator("thead th", has_text=nombre)
        cabecera.click()
        # La web ordena de forma diferida y marca la cabecera al terminar:
        # se espera a esa señal observable, no a un tiempo fijo.
        expect(cabecera).to_have_class(re.compile(r"headerSort(Up|Down)"))
