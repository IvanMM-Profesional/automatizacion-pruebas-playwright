from .base import PaginaBase


class PaginaDesplegable(PaginaBase):
    ruta = "/dropdown"

    @property
    def _lista(self):
        return self.page.locator("#dropdown")

    def opciones_seleccionables(self) -> list[str]:
        return [t.strip() for t in self._lista.locator("option:not([disabled])").all_inner_texts()]

    def seleccionar(self, texto: str) -> None:
        self._lista.select_option(label=texto)

    def seleccionada(self) -> str:
        return self._lista.locator("option:checked").inner_text().strip()
