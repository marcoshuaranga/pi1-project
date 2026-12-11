# Architecture decision records

This folder contains the project’s design decisions and technical trade-offs.

## ADR index

- [0001-langgraph-for-agent-orchestration.md](0001-langgraph-for-agent-orchestration.md)
- [0002-gpt-4o-mini-scoped-to-kedb-synthesis.md](0002-gpt-4o-mini-scoped-to-kedb-synthesis.md)
- [0003-chromadb-as-vector-store.md](0003-chromadb-as-vector-store.md)
- [0004-text-embedding-3-small-shared-embedding-space.md](0004-text-embedding-3-small-shared-embedding-space.md)
- [0005-hdbscan-for-kedb-clustering.md](0005-hdbscan-for-kedb-clustering.md)
- [0006-conditional-routing-in-orchestrator-graph.md](0006-conditional-routing-in-orchestrator-graph.md)
- [0007-fixed-business-formula-for-priority-scoring.md](0007-fixed-business-formula-for-priority-scoring.md)
- [0008-regex-plus-spacy-ner-anonymization.md](0008-regex-plus-spacy-ner-anonymization.md)
- [0009-sync-ticket-pipeline-async-kedb-jobs.md](0009-sync-ticket-pipeline-async-kedb-jobs.md)
- [0010-uv-workspace-monorepo-split.md](0010-uv-workspace-monorepo-split.md)
- [0011-feature-flags-funcionales.md](0011-feature-flags-funcionales.md)
- [0012-no-inventar-contenido-en-el-indice-de-tickets.md](0012-no-inventar-contenido-en-el-indice-de-tickets.md)
- [0013-normalized-title-families-for-kedb.md](0013-normalized-title-families-for-kedb.md)
- [0014-semantic-ticket-title-families.md](0014-semantic-ticket-title-families.md)

## Supersession chain (KEDB generation strategy)

ADR-0005 (HDBSCAN) → ADR-0013 (exact normalized-title families) → ADR-0014 (semantic title families, current default). Older ADRs are kept for history. ADR-0013 and ADR-0014 were originally filed as 0006 and 0007 and were renumbered to avoid clashing with ADR-0006 (conditional routing) and ADR-0007 (priority formula), which are cited elsewhere by those numbers.

## When to read these

Use the ADRs when you need to understand why a decision was made, what alternatives were considered, and what constraints shaped the implementation.
