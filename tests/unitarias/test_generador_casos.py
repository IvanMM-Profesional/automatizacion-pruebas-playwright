import json
from pathlib import Path

import pytest

from herramientas.generar_casos import (GeneradorSimulado, RevisionNoValida, anadir_aprobados, leer_historia,
                                        main, obtener_generador, proponer, revisar, validar_caso)

pytestmark = pytest.mark.unitaria

HISTORIA = Path(__file__).resolve().parents[2] / "datos" / "historias" / "HU-001-carrito.md"
RELOJ = lambda: "2026-12-01T10:00:00+00:00"  # noqa: E731


@pytest.fixture
def historia():
    return leer_historia(HISTORIA.read_text(encoding="utf-8"))


def test_lectura_de_historia(historia):
    assert historia["id"] == "HU-001"
    assert historia["enunciado"].startswith("Como cliente registrado")
    assert len(historia["criterios"]) == 4


def test_modo_simulado_por_defecto():
    assert isinstance(obtener_generador({}), GeneradorSimulado)


def test_propuesta_queda_pendiente_de_revision(historia):
    propuesta = proponer(historia, GeneradorSimulado(), RELOJ)
    assert propuesta["casos"]
    assert all(c["estado"] == "pendiente_revision" for c in propuesta["casos"])
    assert {c["tipo"] for c in propuesta["casos"]} == {"positivo", "negativo"}
    assert propuesta["generado_por"] == "simulado"


def test_cada_caso_se_apoya_en_un_criterio_literal(historia):
    propuesta = proponer(historia, GeneradorSimulado(), RELOJ)
    assert all(c["criterio"] in historia["criterios"] for c in propuesta["casos"])


class GeneradorConErrores:
    descripcion = "prueba"

    def generar(self, historia):
        bueno = {"titulo": "t", "tipo": "positivo", "precondiciones": ["p"], "pasos": ["s"],
                 "resultado_esperado": "r", "criterio": historia["criterios"][0]}
        inventado = {**bueno, "criterio": "Funcionalidad que la historia no menciona"}
        incompleto = {"titulo": "sin pasos"}
        return [bueno, inventado, incompleto, "texto suelto"]


def test_casos_no_validos_se_descartan_automaticamente(historia):
    propuesta = proponer(historia, GeneradorConErrores(), RELOJ)
    assert len(propuesta["casos"]) == 1
    assert len(propuesta["descartados_automaticamente"]) == 3


def test_validar_caso_detecta_tipo_no_valido(historia):
    caso = {"titulo": "t", "tipo": "exploratorio", "precondiciones": ["p"], "pasos": ["s"],
            "resultado_esperado": "r", "criterio": historia["criterios"][0]}
    assert "tipo no válido: exploratorio" in validar_caso(caso, historia["criterios"])


def test_revision_exige_revisor(historia):
    propuesta = proponer(historia, GeneradorSimulado(), RELOJ)
    with pytest.raises(RevisionNoValida):
        revisar(propuesta, {}, "  ")


def test_revision_rechaza_decisiones_no_validas(historia):
    propuesta = proponer(historia, GeneradorSimulado(), RELOJ)
    primero = propuesta["casos"][0]["id"]
    with pytest.raises(RevisionNoValida):
        revisar(propuesta, {primero: "aprobar_todo"}, "QA-01")
    with pytest.raises(RevisionNoValida):
        revisar(propuesta, {"HU-999-TC-01": "aprobar"}, "QA-01")


def test_solo_lo_aprobado_pasa_al_repositorio(historia, tmp_path):
    propuesta = proponer(historia, GeneradorSimulado(), RELOJ)
    ids = [c["id"] for c in propuesta["casos"]]
    decisiones = {ids[0]: "aprobar", ids[1]: "rechazar"}
    propuesta, aprobados = revisar(propuesta, decisiones, "QA-01", RELOJ)

    assert [c["id"] for c in aprobados] == [ids[0]]
    assert aprobados[0]["revisado_por"] == "QA-01"
    estados = {c["id"]: c["estado"] for c in propuesta["casos"]}
    assert estados[ids[0]] == "aprobado" and estados[ids[1]] == "rechazado"
    assert all(estados[i] == "pendiente_revision" for i in ids[2:])

    archivo = tmp_path / "aprobados.json"
    assert anadir_aprobados(aprobados, archivo) == 1
    assert anadir_aprobados(aprobados, archivo) == 0  # sin duplicados
    assert len(json.loads(archivo.read_text(encoding="utf-8"))) == 1


def test_linea_de_ordenes_generar(tmp_path, capsys):
    destino = tmp_path / "propuesta.json"
    assert main(["generar", str(HISTORIA), "--salida", str(destino)]) == 0
    assert "Pendientes de revisión" in capsys.readouterr().out
    assert json.loads(destino.read_text(encoding="utf-8"))["casos"]
