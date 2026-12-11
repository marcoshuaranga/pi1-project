# Repository map

Mapa de módulos: qué hay en cada carpeta, qué responsabilidad tiene y dónde tocar según la tarea. La arquitectura en ejecución está en [overview.md](overview.md); los términos de dominio, en [CONTEXT.md](../../CONTEXT.md).

## Top-level structure

```text
pi-app/
├── AGENTS.md  CONTEXT.md  PRD.md  CONTRIBUTING.md  README.md
├── apps/
│   ├── api/          FastAPI: REST + WebSocket
│   ├── worker/       arq: jobs asíncronos (generación KEDB, evaluación)
│   └── pipeline/     CLI de ingesta por lotes
├── packages/
│   └── core/         pi_core: dominio compartido (agentes, servicios, storage)
├── web/              React + Vite + TypeScript
├── scripts/          evaluación, golden sets, demo, despliegue
├── data/             raw/ (no versionado), processed/, kedb/articles/, fixtures/
├── litellm/          config del proxy de modelos
├── docs/             adr/, architecture/, operations/, product/, evidence/
├── specs/            001 (baseline vigente), 002 (draft)
├── demo/             narración, runbook y preguntas de defensa
├── compose.yml  compose.dev.yml  Dockerfile.dev  dvc.yaml
└── pyproject.toml  uv.lock       workspace uv (ADR-0010)
```

## Dependencias entre módulos

`apps/*` dependen de `packages/core`; `packages/core` no depende de ninguna app. El frontend solo habla con la API.

```mermaid
flowchart LR
    web[web] --> api[apps/api]
    api --> core[packages/core]
    worker[apps/worker] --> core
    pipeline[apps/pipeline] --> core
```

## packages/core (`pi_core`)

Toda la lógica de dominio. Las apps solo la exponen o la programan.

| Módulo | Responsabilidad | Archivos clave |
| --- | --- | --- |
| `agents/orchestrator/` | Grafo LangGraph secuencial `anonymize → classify → prioritize → rag` | `graph.py` |
| `agents/classifier/` | Categoría y confianza por kNN de embeddings contra el split `train` | `agent.py` |
| `agents/prioritizer/` | Prioridad por fórmula de negocio fija (ADR-0007) | `agent.py` |
| `agents/rag/` | Top-5 de soluciones sobre tickets históricos y artículos KEDB validados | `agent.py` |
| `agents/kedb_generator/` | Borradores KEDB desde familias de títulos de tickets resueltos | `agent.py` |
| `anonymize/` | Anonimización regex + spaCy NER (ADR-0008) | `anonymizer.py` |
| `enrich/` | Resoluciones y reindexado de tickets | `resolutions.py`, `reindex.py` |
| `services/` | Casos de uso compartidos (ver tabla siguiente) | — |
| `storage/vector_db/` | Cliente y búsqueda sobre ChromaDB (ADR-0003) | `client.py`, `search.py` |
| `storage/kedb_store/` | Persistencia de artículos KEDB (SQLite y proyección en markdown) | `store.py`, `markdown.py` |
| `storage/title_embedding_cache.py` | Caché de embeddings de títulos | — |
| `evaluation/` | Golden set, relevancia y métricas | `golden_set.py`, `relevance.py`, `metrics.py` |
| `schemas/` | Modelos Pydantic: tickets, artículos KEDB, métricas | `__init__.py` |
| `fixtures/` | Artículo y tickets demo del clúster Kyocera | `kyocera_demo.py` |
| raíz | `config.py` (settings), `feature_flags.py` (ADR-0011), `queue.py`, `normalization.py`, `constants.py` | — |

### services/

| Servicio | Qué resuelve |
| --- | --- |
| `rag_retriever.py` | Recuperación Top-5 que consume el Agente RAG |
| `kedb_generation.py` | Generación de artículos por familias de títulos (ADR-0013/0014) |
| `kedb_lifecycle.py` | Transiciones de estado del artículo y sincronía de la proyección validada |
| `kedb_validacion.py` | Planilla de validación del experto (ordenada por cobertura) e importación de sus decisiones |
| `kedb_integrity.py` | Integridad de la trazabilidad entre artículos (SQLite) y tickets fuente (Chroma) |
| `kedb_publisher.py` | Publicación y retiro de Live Docs |
| `solucion_candidata.py` | Registro de nueva solución como candidata KEDB (HU12) |
| `recurrencia.py` | Recurrencia histórica del Priorizador, desde el vecino `train` más cercano |
| `tablero.py` | Indicadores del tablero que no dependen de la KEDB: prioridades y tendencia de recurrencia (HU15) |
| `ie3.py` | IE3: cobertura de la KEDB sobre incidencias recurrentes (solo artículos validados) |
| `llm.py`, `embeddings.py` | Clientes de LLM y de embeddings por proveedor |

## apps/api (`pi_api`)

| Pieza | Contenido |
| --- | --- |
| `main.py` | Fábrica de la app, `/health`, registro de routers |
| `routers/tickets.py` | `POST /tickets`, estado, categorías, corrección de categoría, feedback |
| `routers/kedb.py` | Artículos (CRUD parcial y estado), pendientes, `buscar`, `docs`, `export-docs`, `integridad`, `seed-demo` |
| `routers/metrics.py` | `/metrics/dashboard`, `/metrics/evaluacion` y `/metrics/evaluacion-golden` (GET y POST 202) |
| `routers/jobs.py` | Estado y resultado de jobs encolados |
| `routers/config.py` | Lectura y escritura de feature flags |
| `ws/pipeline.py` | WebSocket `/ws/pipeline/{ticket_id}` con eventos por agente |
| `deps.py`, `state.py` | Inyección de dependencias y estado compartido (sesiones SQLite) |

## apps/worker (`pi_worker`)

`worker.py` configura arq sobre Redis; `tasks.py` define `generate_kedb`, `run_evaluation` y `run_golden_evaluation`. Cada job ejecuta lógica de `pi_core` (ADR-0009).

## apps/pipeline (`pi_pipeline`)

CLI `docker compose --profile pipeline run --rm pipeline <comando>`: `extract`, `anonymize`, `ingest`, `embed`, `full` y `synthetic` (export GLPI inventado). La lógica está en `ingest/pipeline.py` y `ingest/normalize.py`; `dvc.yaml` declara las mismas cuatro etapas.

## web

| Pieza | Contenido |
| --- | --- |
| `src/pages/OperatorPage.tsx` | Flujo del Operador: ticket, agentes en vivo, Top-5 |
| `src/pages/ExpertPage.tsx`, `CicloVidaPanel.tsx` | Validación y ciclo de vida de artículos KEDB |
| `src/pages/DashboardPage.tsx` | Tablero del coordinador |
| `src/pages/WhatsAppPage.tsx` | Demo tipo «WhatsApp Web» del canal de entrada, sobre el pipeline real |
| `src/pages/FeatureFlagsPage.tsx`, `DocsPage.tsx` | Flags funcionales · Live Docs de la KEDB |
| `src/pages/usePipelineSession.ts` | Hook de sesión sobre el WebSocket |
| `src/lib/` | Lógica de presentación de operador y tablero |

## Dónde tocar según la tarea

| Quiero… | Empiezo en |
| --- | --- |
| Agregar o cambiar un agente | `packages/core/src/pi_core/agents/` y el grafo de `orchestrator/graph.py` |
| Cambiar la estrategia de generación KEDB | `services/kedb_generation.py`, `agents/kedb_generator/` |
| Exponer un endpoint | `apps/api/src/pi_api/routers/` y el esquema en `pi_core/schemas/` |
| Agregar un job en segundo plano | `apps/worker/src/pi_worker/tasks.py` |
| Cambiar proveedor de LLM o embeddings | `services/llm.py`, `services/embeddings.py`, `litellm/config.yaml` |
| Activar o retirar una capacidad por flag | `feature_flags.py`, [ADR-0011](../adr/0011-feature-flags-funcionales.md) |
| Medir calidad | `pi_core/evaluation/`, `scripts/`, [metrics.md](../../specs/001-mvp-closed-assistance-kedb-loop/contracts/metrics.md) |

Cada miembro del workspace tiene sus pruebas en su propio `tests/`; el fixture compartido está en el `conftest.py` de la raíz.

## Por qué esta organización

El repo separa el lenguaje de producto, las decisiones de arquitectura, la implementación en ejecución y el material de demo, para no mezclar requisitos, ingeniería y presentación en un mismo documento.
