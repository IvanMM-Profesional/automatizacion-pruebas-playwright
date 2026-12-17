import json
from pathlib import Path

import pytest

RAIZ = Path(__file__).resolve().parent


@pytest.fixture(scope="session")
def datos() -> dict:
    return json.loads((RAIZ / "datos" / "casos_ui.json").read_text(encoding="utf-8"))


@pytest.fixture(scope="session")
def browser_context_args(browser_context_args):
    # Idioma y tamaño fijos para que las ejecuciones sean comparables.
    return {**browser_context_args, "locale": "es-ES", "viewport": {"width": 1280, "height": 800}}
