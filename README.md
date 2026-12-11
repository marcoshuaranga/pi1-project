# Plataforma Multi-Agente RAG + KEDB — OITSI-MTC

Plataforma de asistencia inteligente para la Mesa de Ayuda con ciclo cerrado asistencia ↔ KEDB: clasifica y prioriza tickets, recupera soluciones similares y, a partir de tickets resueltos, genera artículos KEDB con trazabilidad hacia sus tickets de origen, validados por un experto antes de publicarse.

Es el producto construido en el Proyecto de Investigación (UPC) para la Mesa de Ayuda de la OITSI del MTC, y se comparte como caso de estudio y base para seguir desarrollándolo. El código se publica bajo licencia [MIT](LICENSE); **los datos del MTC no están incluidos ni se pueden compartir** (ver [Datos](#datos)).

## Qué hace

```mermaid
flowchart LR
    T[Ticket nuevo] --> A[Anonimizar] --> C[Clasificador] --> P[Priorizador] --> R[Agente RAG]
    R --> S[Top-5 de soluciones: tickets históricos y artículos KEDB validados]
    H[(Tickets resueltos)] --> G[GeneradorKEDB] --> B[Borrador KEDB]
    B --> E{Experto valida}
    E -- validado --> R
```

El ciclo se cierra cuando un artículo validado por el experto pasa a ser fuente de las siguientes recuperaciones. Detalle en [docs/architecture/overview.md](docs/architecture/overview.md).

## Arquitectura en una vista

```mermaid
flowchart LR
    UI[web<br/>React] -->|REST + WS| API[api<br/>FastAPI]
    API --> CORE[packages/core<br/>agentes y servicios]
    API -->|jobs| RQ[(Redis)] --> WK[worker<br/>arq] --> CORE
    PL[pipeline<br/>ingesta] --> CORE
    CORE --> CH[(ChromaDB)]
    CORE --> ST[(SQLite + KEDB .md)]
    CORE --> LL[LiteLLM]
```

El ticket se procesa de forma síncrona en la API; la generación KEDB y la evaluación corren en el worker (ADR-0009). Diagrama completo en [docs/architecture/overview.md](docs/architecture/overview.md).

## Estructura del repo

| Carpeta | Contenido |
|---|---|
| `packages/core/` | `pi_core`: agentes, servicios, storage, evaluación y esquemas |
| `apps/api/` · `apps/worker/` · `apps/pipeline/` | API REST + WebSocket · jobs asíncronos · ingesta por lotes |
| `web/` | Interfaz React (Operador, Experto, Coordinador) |
| `docs/` · `specs/` · `demo/` | ADR y arquitectura · contratos y baseline · guion de demo |
| `scripts/` · `data/` | Evaluación, golden sets y despliegue · datos (el export real no se versiona) |

Mapa por módulo, con responsabilidades y dónde tocar según la tarea: [docs/architecture/repo-map.md](docs/architecture/repo-map.md).

## Cómo leer este repo

1. [CONTEXT.md](CONTEXT.md): glosario de dominio y lenguaje canónico (el código mezcla términos en español e inglés).
2. [docs/architecture/overview.md](docs/architecture/overview.md): arquitectura, estado real, límites conocidos y puntos de extensión.
3. [docs/adr/](docs/adr/README.md): decisiones técnicas y por qué se eligió cada una.
4. [PRD.md](PRD.md) y [specs/](specs/): alcance, historias de usuario y contratos.
5. [CONTRIBUTING.md](CONTRIBUTING.md): cómo cambiarlo y extenderlo con seguridad. [AGENTS.md](AGENTS.md) trae las reglas operativas completas.

Además: [docs/README.md](docs/README.md) (índice de toda la documentación), [docs/operations/setup.md](docs/operations/setup.md) (setup y operación), [demo/](demo/README.md) (narración, runbook y preguntas de defensa).

## Inicio rápido

Requisitos: Docker + Docker Compose. Para desarrollo local también `uv` (Python) y Node/npm (`web/`).

```bash
cp .env.example .env
# completar las claves según el proveedor elegido (ver "Configuración mínima")
docker compose up --build
```

Interfaces: Web http://localhost:3000 · API http://localhost:8000/docs · ChromaDB http://localhost:8001.

### Ruta A: con un export de tickets GLPI

Es la ruta completa: clasificación, prioridad, RAG y generación KEDB necesitan el histórico indexado.

```bash
# colocar Tickets_Consolidados.xlsx en data/raw/  (no se versiona)
docker compose --profile pipeline run --rm pipeline full
curl -X POST http://localhost:8000/kedb/seed-demo
```

### Ruta B: sin datos reales, con un export sintético

El subcomando `synthetic` genera un export GLPI **inventado** (sin datos personales) con la misma forma que el real, y el resto del pipeline corre igual:

```bash
docker compose --profile pipeline run --rm pipeline synthetic        # escribe data/raw/Tickets_Consolidados.xlsx
docker compose --profile pipeline run --rm pipeline full
curl -X POST http://localhost:8000/kedb/seed-demo
```

- Se niega a sobrescribir un `Tickets_Consolidados.xlsx` existente (podría ser el export real); `--force` lo permite. Opciones: `--n` (tickets, 600 por defecto), `--seed`, `--output`.
- Conserva las nueve categorías top-9, títulos recurrentes con variantes, soluciones largas y fechas en los tres splits temporales. Su código está en [apps/pipeline/src/pi_pipeline/synthetic.py](apps/pipeline/src/pi_pipeline/synthetic.py).
- **No reproduce las distribuciones del histórico real**, así que las métricas que obtengas con estos datos sirven para probar el flujo, no como evidencia de rendimiento.
- Verificado con pruebas automáticas (extracción, splits, solución mínima, familias de títulos y compuerta de privacidad). La etapa `embed` y la carga en ChromaDB no se han ejecutado con estos datos.

Sin ningún histórico indexado, en cambio, solo puedes explorar la interfaz, el ciclo de vida del artículo KEDB con el artículo demo (fixture en `data/fixtures/`), los contratos de la API en `/docs` y las pruebas (`uv sync && uv run pytest`; las `integration` se omiten si ChromaDB no responde).

## Configuración mínima

| Quiero… | Necesito |
|---|---|
| Probar sin pagar proveedores de embeddings | `EMBEDDING_PROVIDER=local` (valor por defecto en `.env.example`; modelo multilingüe en CPU) |
| Usar OpenAI | `OPENAI_API_KEY` y `LLM_PROVIDER=openai` |
| Enrutar por el proxy LiteLLM (valor por defecto) | `LLM_PROVIDER=litellm`, `LITELLM_MASTER_KEY` opcional, y la clave del proveedor que respalde el alias en `litellm/config.yaml` |
| Usar Azure OpenAI | `AZURE_OPENAI_*` (ver comentarios de `.env.example`) |

La síntesis de artículos KEDB es el único paso que depende de un LLM generativo (ADR-0002).

## Datos

- `data/raw/` contiene el export de GLPI con datos personales: **nunca se versiona**. Tampoco `.env`.
- Se versionan solo los artefactos de evidencia que `.gitignore` re-incluye: los artículos KEDB (`data/kedb/articles/*.md`) y los golden sets (`golden_pool.json`, `golden_set_sample.json`, `relevance_pool.json`).
- La licencia MIT cubre el código y la documentación de este repo, no los datos del MTC.

## Estado y límites conocidos

- El grafo del Orquestador es **secuencial** (`anonymize → classify → prioritize → rag`). El enrutamiento condicional del ADR-0006 es diseño objetivo, no está implementado.
- En el Priorizador, impacto, SLA y criticidad del solicitante siguen siendo heurísticas; solo la recurrencia histórica es una señal real (ADR-0007, actualización del 5-dic-2026).
- Las métricas de evaluación llevan la etiqueta `objetivo`, `proxy` o `medido` en [specs/001-mvp-closed-assistance-kedb-loop/contracts/metrics.md](specs/001-mvp-closed-assistance-kedb-loop/contracts/metrics.md). Una métrica `objetivo` o `proxy` no es una medición.
- El borrado de nombres propios requiere el modelo spaCy `es_core_news_lg` (lo instalan los Dockerfiles; un entorno `uv` local no).

## Reset de demo

```bash
docker compose exec api python scripts/reset_demo.py
```

Vuelve a un estado limpio del clúster Kyocera antes de una demo o ensayo.

## Licencia

[MIT](LICENSE).
