from .base import PaginaBase


class PaginaCargaDinamica(PaginaBase):
    """Elemento que se crea en el DOM tras una carga asíncrona."""

    ruta = "/dynamic_loading/2"

    def iniciar(self) -> None:
        self.page.locator("#start button").click()

    def mensaje_final(self, tiempo_maximo_ms: int = 15_000) -> str:
        # Espera explícita a un estado observable; nunca pausas fijas.
        final = self.page.locator("#finish h4")
        final.wait_for(state="visible", timeout=tiempo_maximo_ms)
        return final.inner_text().strip()
