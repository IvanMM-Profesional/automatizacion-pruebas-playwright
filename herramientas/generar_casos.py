"""Generación asistida de casos de prueba a partir de una historia de usuario.

Flujo con revisión humana obligatoria:

    1. generar  -> casos/propuestos/<historia>.json   (estado: pendiente_revision)
    2. revisar  -> una persona aprueba o rechaza cada caso
    3. solo los aprobados pasan a casos/aprobados.json, con revisor y fecha

Modo por defecto: SIMULADO (sin claves ni red), basado en los criterios de aceptación.
Modo opcional con modelo real:  GENERADOR_LLM=claude  [GENERADOR_LLM_MODELO=claude-opus-5-5]

Uso:
    python -m herramientas.generar_casos generar datos/historias/HU-001-carrito.md
    python -m herramientas.generar_casos revisar casos/propuestos/HU-001-carrito.json --revisor QA-01
"""

from __future__ import annotations

import argparse
import json
import os
import re
import sys
from datetime import datetime, timezone
from pathlib import Path
from typing import Any, Callable, Mapping

RAIZ = Path(__file__).resolve().parent.parent
CARPETA_PROPUESTOS = RAIZ / "casos" / "propuestos"
ARCHIVO_APROBADOS = RAIZ / "casos" / "aprobados.json"
MODELO_POR_DEFECTO = "claude-opus-5-5"

CAMPOS_CASO = ("titulo", "tipo", "precondiciones", "pasos", "resultado_esperado", "criterio")
TIPOS_VALIDOS = ("positivo", "negativo", "limite")

ESQUEMA_CASOS = {
    "type": "object",
    "properties": {
        "casos": {
            "type": "array",
            "items": {
                "type": "object",
                "properties": {
                    "titulo": {"type": "string"},
                    "tipo": {"type": "string", "enum": list(TIPOS_VALIDOS)},
                    "precondiciones": {"type": "array", "items": {"type": "string"}},
                    "pasos": {"type": "array", "items": {"type": "string"}},
                    "resultado_esperado": {"type": "string"},
                    "criterio": {"type": "string"},
                },
                "required": list(CAMPOS_CASO),
                "additionalProperties": False,
            },
        }
    },
    "required": ["casos"],
    "additionalProperties": False,
}


# --- lectura de la historia ----------------------------------------------------

def leer_historia(texto: str) -> dict[str, Any]:
    """Extrae identificador, enunciado y criterios de aceptación de una historia en Markdown."""
    id_match = re.search(r"\b(HU-\d+)\b", texto)
    enunciado = re.search(r"(Como .+?(?:quiero|necesito).+?(?:para|de modo que).+?)(?:\n\n|$)", texto, re.S | re.I)
    criterios: list[str] = []
    en_criterios = False
    for linea in texto.splitlines():
        if re.match(r"^#*\s*criterios de aceptaci[oó]n", linea.strip(), re.I):
            en_criterios = True
            continue
        if en_criterios:
            if linea.startswith("#"):
                break
            m = re.match(r"^\s*(?:[-*]|\d+[.)])\s+(.+)$", linea)
            if m:
                criterios.append(m.group(1).strip())
    return {
        "id": id_match.group(1) if id_match else "HU-SIN-ID",
        "enunciado": " ".join(enunciado.group(1).split()) if enunciado else "",
        "criterios": criterios,
    }


# --- generadores ---------------------------------------------------------------

class GeneradorSimulado:
    descripcion = "simulado"

    def generar(self, historia: dict[str, Any]) -> list[dict[str, Any]]:
        casos = []
        for criterio in historia["criterios"]:
            casos.append({
                "titulo": f"Verificar: {criterio}",
                "tipo": "positivo",
                "precondiciones": ["Usuario en la pantalla afectada por la historia"],
                "pasos": [f"Reproducir la situación descrita: {criterio}"],
                "resultado_esperado": criterio,
                "criterio": criterio,
            })
            if re.search(r"\b(si|solo|cuando|no|máximo|mínimo|al menos)\b", criterio, re.I):
                casos.append({
                    "titulo": f"Comprobar el caso contrario: {criterio}",
                    "tipo": "negativo",
                    "precondiciones": ["Usuario en la pantalla afectada por la historia"],
                    "pasos": ["Provocar la situación en la que la condición NO se cumple"],
                    "resultado_esperado": "El sistema no aplica el comportamiento descrito y lo comunica claramente",
                    "criterio": criterio,
                })
        return casos


class GeneradorClaude:
    def __init__(self, modelo: str = MODELO_POR_DEFECTO) -> None:
        import anthropic  # importación diferida: el modo simulado no la necesita

        self._cliente = anthropic.Anthropic()
        self.modelo = modelo
        self.descripcion = f"claude:{modelo}"

    def generar(self, historia: dict[str, Any]) -> list[dict[str, Any]]:
        respuesta = self._cliente.beta.messages.create(
            model=self.modelo,
            max_tokens=8000,
            system=("Eres un analista de QA. A partir de la historia de usuario, propones casos de prueba "
                    "concretos y verificables, en español. Cada caso se apoya en un criterio de aceptación "
                    "literal. No inventes funcionalidades que la historia no menciona. Incluye casos "
                    "negativos y de límite cuando el criterio lo permita."),
            messages=[{"role": "user", "content": json.dumps(historia, ensure_ascii=False)}],
            output_config={"effort": "medium", "format": {"type": "json_schema", "schema": ESQUEMA_CASOS}},
            betas=["server-side-fallback-2026-07-01"],
            fallbacks="default",
        )
        if respuesta.stop_reason == "refusal":
            raise RuntimeError("El modelo ha declinado la petición.")
        texto = next(b.text for b in respuesta.content if b.type == "text")
        return json.loads(texto)["casos"]


def obtener_generador(entorno: Mapping[str, str] | None = None):
    entorno = os.environ if entorno is None else entorno
    if entorno.get("GENERADOR_LLM", "simulado").strip().lower() == "claude":
        return GeneradorClaude(entorno.get("GENERADOR_LLM_MODELO", MODELO_POR_DEFECTO))
    return GeneradorSimulado()


# --- validación y propuesta ----------------------------------------------------

def validar_caso(caso: Any, criterios: list[str]) -> list[str]:
    """Devuelve los problemas encontrados; lista vacía si el caso es válido."""
    if not isinstance(caso, dict):
        return ["no es un objeto"]
    problemas = [f"falta {c}" for c in CAMPOS_CASO if not caso.get(c)]
    if caso.get("tipo") and caso["tipo"] not in TIPOS_VALIDOS:
        problemas.append(f"tipo no válido: {caso['tipo']}")
    if caso.get("criterio") and caso["criterio"] not in criterios:
        problemas.append("el criterio no es literal de la historia")
    return problemas


def _ahora() -> str:
    return datetime.now(timezone.utc).isoformat(timespec="seconds")


def proponer(historia: dict[str, Any], generador, ahora: Callable[[], str] = _ahora) -> dict[str, Any]:
    validos, descartados = [], []
    for caso in generador.generar(historia):
        problemas = validar_caso(caso, historia["criterios"])
        if problemas:
            descartados.append({"caso": caso, "problemas": problemas})
        else:
            validos.append(caso)
    casos = [
        {**caso, "id": f"{historia['id']}-TC-{i:02d}", "estado": "pendiente_revision"}
        for i, caso in enumerate(validos, start=1)
    ]
    return {
        "historia": historia,
        "generado_por": generador.descripcion,
        "generado_en": ahora(),
        "casos": casos,
        "descartados_automaticamente": descartados,
    }


# --- revisión humana -----------------------------------------------------------

class RevisionNoValida(ValueError):
    pass


def revisar(propuesta: dict[str, Any], decisiones: Mapping[str, str], revisor: str,
            ahora: Callable[[], str] = _ahora) -> tuple[dict[str, Any], list[dict[str, Any]]]:
    """Aplica las decisiones humanas. Devuelve la propuesta actualizada y los casos aprobados."""
    revisor = (revisor or "").strip()
    if not revisor:
        raise RevisionNoValida("La revisión debe identificar a la persona que revisa.")
    ids = {c["id"] for c in propuesta["casos"]}
    desconocidos = set(decisiones) - ids
    if desconocidos:
        raise RevisionNoValida(f"Casos desconocidos: {sorted(desconocidos)}")
    if any(d not in ("aprobar", "rechazar") for d in decisiones.values()):
        raise RevisionNoValida("Las decisiones válidas son 'aprobar' y 'rechazar'.")

    momento = ahora()
    aprobados = []
    for caso in propuesta["casos"]:
        decision = decisiones.get(caso["id"])
        if decision is None or caso["estado"] != "pendiente_revision":
            continue
        caso["estado"] = "aprobado" if decision == "aprobar" else "rechazado"
        caso["revisado_por"] = revisor
        caso["revisado_en"] = momento
        if decision == "aprobar":
            aprobados.append({k: caso[k] for k in ("id", *CAMPOS_CASO, "revisado_por", "revisado_en")}
                             | {"generado_por": propuesta["generado_por"]})
    return propuesta, aprobados


def anadir_aprobados(aprobados: list[dict[str, Any]], archivo: Path = ARCHIVO_APROBADOS) -> int:
    existentes = json.loads(archivo.read_text(encoding="utf-8")) if archivo.exists() else []
    ids = {c["id"] for c in existentes}
    nuevos = [c for c in aprobados if c["id"] not in ids]
    archivo.parent.mkdir(parents=True, exist_ok=True)
    archivo.write_text(json.dumps(existentes + nuevos, ensure_ascii=False, indent=2), encoding="utf-8")
    return len(nuevos)


# --- línea de órdenes ----------------------------------------------------------

def _cmd_generar(args) -> int:
    ruta = Path(args.historia)
    historia = leer_historia(ruta.read_text(encoding="utf-8"))
    if not historia["criterios"]:
        print("La historia no tiene criterios de aceptación: no se generan casos.", file=sys.stderr)
        return 2
    propuesta = proponer(historia, obtener_generador())
    destino = Path(args.salida) if args.salida else CARPETA_PROPUESTOS / f"{ruta.stem}.json"
    destino.parent.mkdir(parents=True, exist_ok=True)
    destino.write_text(json.dumps(propuesta, ensure_ascii=False, indent=2), encoding="utf-8")
    print(f"{len(propuesta['casos'])} casos propuestos ({propuesta['generado_por']}), "
          f"{len(propuesta['descartados_automaticamente'])} descartados. Pendientes de revisión en: {destino}")
    return 0


def _cmd_revisar(args) -> int:
    ruta = Path(args.propuesta)
    propuesta = json.loads(ruta.read_text(encoding="utf-8"))
    decisiones = {}
    for caso in propuesta["casos"]:
        if caso["estado"] != "pendiente_revision":
            continue
        print(f"\n{caso['id']} [{caso['tipo']}] {caso['titulo']}")
        print(f"  Criterio: {caso['criterio']}")
        for paso in caso["pasos"]:
            print(f"  - {paso}")
        print(f"  Resultado esperado: {caso['resultado_esperado']}")
        respuesta = input("  [a]probar / [r]echazar / [o]mitir: ").strip().lower()
        if respuesta in ("a", "r"):
            decisiones[caso["id"]] = "aprobar" if respuesta == "a" else "rechazar"
    propuesta, aprobados = revisar(propuesta, decisiones, args.revisor)
    ruta.write_text(json.dumps(propuesta, ensure_ascii=False, indent=2), encoding="utf-8")
    print(f"\n{anadir_aprobados(aprobados)} casos añadidos a {ARCHIVO_APROBADOS.relative_to(RAIZ)}")
    return 0


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(prog="generar_casos")
    sub = parser.add_subparsers(dest="orden", required=True)
    g = sub.add_parser("generar", help="Proponer casos a partir de una historia de usuario")
    g.add_argument("historia")
    g.add_argument("--salida")
    r = sub.add_parser("revisar", help="Revisar casos propuestos (revisión humana)")
    r.add_argument("propuesta")
    r.add_argument("--revisor", required=True)
    args = parser.parse_args(argv)
    return _cmd_generar(args) if args.orden == "generar" else _cmd_revisar(args)


if __name__ == "__main__":
    sys.exit(main())
