from .base import PaginaBase


class PaginaCasillas(PaginaBase):
    ruta = "/checkboxes"

    @property
    def _casillas(self):
        return self.page.locator("#checkboxes input[type=checkbox]")

    def numero(self) -> int:
        return self._casillas.count()

    def marcada(self, indice: int) -> bool:
        return self._casillas.nth(indice).is_checked()

    def marcar(self, indice: int) -> None:
        self._casillas.nth(indice).check()

    def desmarcar(self, indice: int) -> None:
        self._casillas.nth(indice).uncheck()
