from .base import PaginaBase


class PaginaLogin(PaginaBase):
    ruta = "/login"

    def entrar(self, usuario: str, clave: str) -> None:
        self.page.locator("#username").fill(usuario)
        self.page.locator("#password").fill(clave)
        self.page.locator("button[type=submit]").click()

    def aviso(self) -> str:
        return self.page.locator("#flash").inner_text().strip()

    def en_area_segura(self) -> bool:
        return self.page.url.rstrip("/").endswith("/secure")
