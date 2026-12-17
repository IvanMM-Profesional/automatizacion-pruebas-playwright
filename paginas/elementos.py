from .base import PaginaBase


class PaginaElementos(PaginaBase):
    ruta = "/add_remove_elements/"

    @property
    def _anadidos(self):
        return self.page.locator("#elements button")

    def anadir(self, veces: int = 1) -> None:
        boton = self.page.get_by_role("button", name="Add Element")
        for _ in range(veces):
            boton.click()

    def eliminar_primero(self) -> None:
        self._anadidos.first.click()

    def numero_anadidos(self) -> int:
        return self._anadidos.count()
