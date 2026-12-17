# Automatización de pruebas web con gobierno de la automatización

> *Automatización de pruebas web con Python y Playwright (objetos de página, datos de prueba separados, informes en HTML y lista para integración continua), dentro de un modelo explícito de gobierno de la automatización.*
> *Incluye un generador de casos de prueba asistido por IA: ningún caso que propone se añade sin revisión humana.*

---

## Resumen

Batería de pruebas automáticas de interfaz construida con Python, Playwright y pytest contra un sitio público pensado para practicar automatización. El código es pequeño a propósito.

Lo importante del repositorio es el **modelo de gobierno** que lo rodea:
- qué se automatiza y qué no;
- cómo se mide;
- cómo encaja con las pruebas de aceptación de usuario (UAT) y con la no regresión;
- cómo se usa la IA para proponer casos sin perder el control humano.

## Problema

En muchas organizaciones, la automatización de pruebas crece sin criterio. Los síntomas habituales son:
- baterías lentas e inestables;
- casos que nadie mantiene;
- poca relación con los requisitos;
- dudas sobre qué aporta respecto a las pruebas manuales.

La IA generativa añade un riesgo nuevo: incorporar casos generados automáticamente que nadie ha revisado.

## Solución

- **Arquitectura mantenible:**
  - objetos de página que concentran los selectores;
  - datos de prueba y valores esperados en `datos/`, separados del código;
  - esperas a estados observables, nunca pausas fijas;
  - informe HTML con evidencias de los fallos (captura y traza).
- **Gobierno explícito:** criterios de automatización, métricas y encaje con UAT y no regresión (ver más abajo).
- **IA con revisión humana obligatoria:** un generador propone casos a partir de una historia de usuario, pero solo los casos aprobados por una persona identificada pasan al repertorio.
- **Preparado para integración continua:** flujo de GitHub Actions con un trabajo de pruebas unitarias y otro de pruebas de interfaz que publica el informe como artefacto.

## Arquitectura

```mermaid
flowchart LR
    subgraph Pruebas
        T[tests/ui] --> PO[paginas/<br/>objetos de página]
        T --> D[datos/casos_ui.json]
        U[tests/unitarias]
    end
    PO --> W[(Sitio de práctica)]
    T --> R[informes/<br/>HTML + evidencias]

    subgraph Generación asistida
        H[Historia de usuario] --> G[Generador<br/>simulado o modelo]
        G --> V[Validación automática<br/>esquema y criterio literal]
        V --> P[casos/propuestos<br/>pendiente_revision]
        P --> HR{Revisión humana<br/>revisor identificado}
        HR -- aprobar --> A[casos/aprobados.json]
        HR -- rechazar --> X[Descartado con registro]
    end
    A -. se automatizan .-> T
    U -. cubre .-> G
```

| Carpeta | Contenido |
|---|---|
| `paginas/` | Objetos de página: casillas, desplegable, carga dinámica, elementos, tablas, alertas y acceso. |
| `datos/` | Valores esperados e historias de usuario de ejemplo. |
| `tests/ui/` | Pruebas de interfaz (marca `ui`). Un subconjunto lleva además la marca `regresion`. |
| `tests/unitarias/` | Pruebas del generador de casos, sin navegador ni red (marca `unitaria`). |
| `herramientas/generar_casos.py` | Generación y revisión de casos. |
| `.github/workflows/pruebas.yml` | Integración continua (se activa al publicar el repositorio). |
| `docs/condiciones-del-sitio.md` | Comprobación de las condiciones de uso del sitio. |

## Gobierno de la automatización

### Estrategia

- **Pirámide de pruebas:** la mayor parte de la lógica se valida por debajo de la interfaz. La interfaz se reserva para recorridos críticos y para comportamientos que solo existen en el navegador (diálogos, carga asíncrona, ordenación en cliente).
- **Baterías por objetivo:**
  - `regresion` es el conjunto mínimo que debe pasar antes de cada entrega;
  - `ui` es la batería funcional completa;
  - `unitaria` cubre el código propio.
- **Trazabilidad:** cada caso aprobado conserva el criterio de aceptación literal del que nace, así que se puede vincular a su requisito en la herramienta de gestión de pruebas (por ejemplo, HP ALM o Jira).

### Criterios para automatizar un caso

| Se automatiza si… | No se automatiza si… |
|---|---|
| Se repite en cada ciclo de no regresión. | Se ejecuta una sola vez o muy pocas veces. |
| El resultado esperado es objetivo y comprobable. | Requiere juicio humano (usabilidad, estética, redacción). |
| Los datos son controlables y reproducibles. | Depende de datos que no se pueden preparar ni aislar. |
| La funcionalidad es estable. | La interfaz está en rediseño activo. |
| Un fallo tendría impacto alto en negocio. | El coste de mantenimiento supera el ahorro esperado. |

### Métricas

| Métrica | Para qué sirve |
|---|---|
| Cobertura de no regresión automatizada (casos automatizados / casos de regresión priorizados) | Saber cuánto del riesgo conocido está protegido. |
| Tasa de éxito por ejecución | Detectar regresiones. |
| Tasa de inestabilidad (pruebas que fallan y pasan sin cambios) | Mantener la confianza en la batería. El objetivo es cero. |
| Duración de la batería de regresión | Que quepa en el ciclo de entrega. |
| Defectos detectados por la automatización frente a los de UAT y producción | Medir la eficacia real. |
| Esfuerzo de mantenimiento por ciclo | Decidir si un caso sigue mereciendo estar automatizado. |
| Casos generados con IA: tasa de aprobación y motivos de rechazo | Evaluar si el generador aporta valor. |

### Encaje con UAT y no regresión

- **No regresión:** la batería automática protege lo que ya funcionaba, de forma que UAT no tenga que repetir comprobaciones mecánicas.
- **UAT:** se centra en validar con negocio que la solución resuelve la necesidad: flujos reales, criterios de aceptación y excepciones. Lo que UAT descubre y se repite pasa a ser candidato a automatizar.
- **Ciclo:** historia → criterios de aceptación → casos (manuales o propuestos por IA y revisados) → automatización de los que cumplen los criterios → batería de regresión.

### Uso de IA en la generación de casos

- **Modo simulado por defecto,** sin claves ni red. El modelo real es opcional y se activa con `GENERADOR_LLM=claude`.
- **Validación automática previa:**
  - todo caso propuesto debe cumplir un esquema;
  - debe apoyarse en un criterio de aceptación **literal** de la historia;
  - los que no cumplen se descartan y quedan registrados.
- **Revisión humana obligatoria:** sin revisor identificado no se aprueba nada, y solo los casos aprobados pasan a `casos/aprobados.json`, con revisor, fecha y origen.

## Calidad y pruebas

```powershell
python -m pip install -r requirements.txt
python -m playwright install chromium
python -m pytest                 # todo
python -m pytest -m regresion    # subconjunto de no regresión
python -m pytest -m unitaria     # sin navegador ni red
```

Resultado en local: **24 pruebas en verde y 1 omitida.**

| Tipo | Ejecutadas | Omitidas | Detalle |
|---|---|---|---|
| Interfaz (`ui`) | 14 | 1 | Se omite el acceso correcto porque requiere credenciales por variable de entorno. |
| Unitarias (`unitaria`) | 10 | 0 | Generador de casos. |

El informe HTML se genera en `informes/informe.html`, y las evidencias de los fallos (captura y traza de Playwright) en `informes/evidencias/`.

## Generación de casos con revisión humana

```powershell
python -m herramientas.generar_casos generar datos/historias/HU-001-carrito.md
python -m herramientas.generar_casos revisar casos/propuestos/HU-001-carrito.json --revisor QA-01
```

## Tecnología

- Python 3.10 o superior, Playwright para Python, pytest, pytest-html.
- GitHub Actions.
- SDK oficial de Anthropic, opcional para el generador.

## Estado

**Versión 1.0.0:**
- batería estable en dos ejecuciones consecutivas en local;
- flujo de integración continua preparado, pendiente de activarse al publicar;
- generador probado en modo simulado; el modo con modelo real está implementado y no se ha ejecutado en este repositorio.

Sitio objetivo y condiciones de uso: [docs/condiciones-del-sitio.md](docs/condiciones-del-sitio.md).

## Contacto

Iván Miura Márquez · Barcelona
[LinkedIn](https://www.linkedin.com/in/iv%C3%A1n-miura-m%C3%A1rquez-92314843b) · ivanmiuramarquez@gmail.com

Licencia: [MIT](LICENSE).
