# Architecture overview

## 1. Purpose

This project implements a help-desk workflow with three major outcomes:

- classify and prioritize incoming tickets
- retrieve similar historical solutions or validated KEDB articles
- generate and validate KEDB articles from resolved-ticket clusters

## 2. High-level layers

### Layer 1 — data and ingestion

- anonymization of raw GLPI exports
- normalization and split preparation
- indexing into ChromaDB

### Layer 2 — intelligence agents

- Orquestador coordinates the pipeline
- Clasificador assigns category and confidence
- Priorizador computes business priority
- Agente RAG retrieves the Top-5 solutions
- GeneradorKEDB clusters resolved tickets and drafts KEDB articles

### Layer 3 — interfaces and evaluation

- API and WebSocket for ticket processing
- React UI for operator and expert flows
- metrics/dashboard and evaluation outputs

## 3. Runtime flow

```text
Raw GLPI export
  -> anonymize
  -> normalize / ingest
  -> embeddings in Chroma
  -> ticket processing pipeline
  -> RAG retrieval
  -> expert validation of KEDB drafts
  -> validated articles feed the next retrieval cycle
```

### Component view

```mermaid
flowchart LR
    Web[web: React + Vite] -->|REST + WebSocket| API[apps/api: FastAPI]
    API --> Core[packages/core: pi_core]
    API -->|encola jobs| Redis[(Redis)]
    Redis --> Worker[apps/worker: arq]
    Worker --> Core
    Pipeline[apps/pipeline: ingesta por lotes] --> Core
    Core --> Chroma[(ChromaDB)]
    Core --> Store[(SQLite + artículos KEDB en markdown)]
    Core --> LLM[LiteLLM / proveedor LLM]
```

The ticket pipeline runs synchronously inside the API; KEDB generation and evaluation run as asynchronous jobs in the worker ([ADR-0009](../adr/0009-sync-ticket-pipeline-async-kedb-jobs.md)).

### Architecture diagram

Servicios de `compose.yml` (puertos del host entre paréntesis) y los agentes de `pi_core` que ejecutan.

```mermaid
flowchart TB
    subgraph Users[Usuarios]
        Op[Operador]
        Exp[Experto KEDB]
        Co[Coordinador]
    end

    subgraph Front[web :3000]
        UI[React + Vite]
    end

    subgraph Back[Backend Python]
        API[api :8000<br/>FastAPI + WebSocket]
        WK[worker<br/>arq]
        PL[pipeline<br/>perfil pipeline]
    end

    subgraph Core[pi_core]
        direction LR
        ORQ[Orquestador LangGraph] --> ANO[Anonimizar] --> CLA[Clasificador] --> PRI[Priorizador] --> RAG[Agente RAG]
        GEN[GeneradorKEDB]
        LC[Ciclo de vida KEDB]
    end

    subgraph Data[Datos y servicios]
        CH[(ChromaDB :8001)]
        RD[(Redis :6379)]
        SQ[(SQLite: sesiones)]
        MD[(Artículos KEDB .md)]
        LL[LiteLLM :4000]
    end

    Op & Exp & Co --> UI
    UI -->|REST + WS| API
    API -->|síncrono| ORQ
    API -->|encola jobs| RD
    RD --> WK
    WK --> GEN
    API --> LC
    GEN --> MD
    LC --> MD
    PL -->|extract, anonymize, ingest, embed| CH
    CLA & RAG & GEN --> CH
    GEN -->|solo la síntesis| LL
    API --> SQ
```

### Ticket sequence

```mermaid
sequenceDiagram
    actor Op as Operador
    participant W as web
    participant A as api
    participant O as Orquestador
    participant C as ChromaDB
    Op->>W: registra ticket
    W->>A: POST /tickets
    W->>A: WebSocket /ws/pipeline/{id}
    A->>O: procesa (síncrono)
    O-->>W: eventos por agente
    O->>C: kNN y Top-5
    C-->>O: vecinos y artículos validados
    O-->>A: categoría, prioridad, Top-5
    A-->>W: resultado
```

El ciclo se cierra por el otro lado: el job `generate_kedb` del worker produce un borrador, el Experto lo valida desde la UI y, ya validado, el artículo entra al índice que consulta el Agente RAG.

## 4. Key architectural decisions

The project’s technical choices are captured in the ADRs under [docs/adr](../adr/README.md):

- LangGraph orchestration
- OpenAI GPT-4o-mini for synthesized KEDB content
- ChromaDB for vector retrieval
- text-embedding-3-small for shared embedding space
- KEDB generation by title families: exact normalized titles (ADR-0013) superseded by semantic families (ADR-0014, current default). HDBSCAN (ADR-0005) remains only as a sampled diagnostic path
- fixed business-formula prioritization
- regex + spaCy anonymization
- functional feature flags ([ADR-0011](../adr/0011-feature-flags-funcionales.md))

### Current state versus design intent

- The orchestrator graph is **strictly sequential** (`anonymize → classify → prioritize → rag`). The conditional routing described in [ADR-0006](../adr/0006-conditional-routing-in-orchestrator-graph.md) is a design target, not implemented.
- In the Priorizador, impact, SLA and requester criticality are heuristics; historical recurrence is a real signal derived from the nearest `train` neighbour ([ADR-0007](../adr/0007-fixed-business-formula-for-priority-scoring.md)).
- Evaluation metrics are labelled `objetivo`, `proxy` or `medido` in [specs/001-mvp-closed-assistance-kedb-loop/contracts/metrics.md](../../specs/001-mvp-closed-assistance-kedb-loop/contracts/metrics.md); only `medido` is a measurement.

## Extension points

See the table in [CONTRIBUTING.md](../../CONTRIBUTING.md#cómo-extender) for where to add an agent, switch LLM or embedding provider, change the KEDB generation strategy, or add a feature-flagged capability.

## 5. Repository boundaries

- backend domain logic under `packages/core`
- app services under `apps/*`
- frontend under `web/`
- project documentation under root and `docs/`
- demo material isolated under `demo/`

## 6. Typical entry points

- [../../AGENTS.md](../../AGENTS.md)
- [../../CONTEXT.md](../../CONTEXT.md)
- [../../PRD.md](../../PRD.md)
- [../../demo/README.md](../../demo/README.md)
