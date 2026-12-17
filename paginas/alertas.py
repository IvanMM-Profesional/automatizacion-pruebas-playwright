from .base import PaginaBase


class PaginaAlertas(PaginaBase):
    ruta = "/javascript_alerts"

    def _pulsar_con_dialogo(self, boton: str, aceptar: bool, texto: str | None = None) -> str:
        mensajes: list[str] = []

        def gestionar(dialogo):
            mensajes.append(dialogo.message)
            if aceptar:
                dialogo.accept(texto) if texto is not None else dialogo.accept()
            else:
                dialogo.dismiss()

        self.page.once("dialog", gestionar)
        self.page.get_by_role("button", name=boton).click()
        return mensajes[0] if mensajes else ""

    def alerta(self) -> str:
        return self._pulsar_con_dialogo("Click for JS Alert", aceptar=True)

    def confirmar(self, aceptar: bool) -> str:
        return self._pulsar_con_dialogo("Click for JS Confirm", aceptar=aceptar)

    def escribir_en_prompt(self, texto: str) -> str:
        return self._pulsar_con_dialogo("Click for JS Prompt", aceptar=True, texto=texto)

    def resultado(self) -> str:
        return self.page.locator("#result").inner_text().strip()
