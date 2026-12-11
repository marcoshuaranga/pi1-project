# Guía de contribución

Gracias por interesarte en el proyecto. Esta guía resume lo mínimo para entender el repo, cambiarlo con seguridad y extenderlo. El detalle técnico vive en [AGENTS.md](AGENTS.md) (reglas operativas), [CONTEXT.md](CONTEXT.md) (glosario de dominio) y [docs/adr/](docs/adr/) (decisiones).

## Antes de empezar

1. Lee [CONTEXT.md](CONTEXT.md). El código es bilingüe: los términos de dominio son en español (`Ticket`, `Clasificador`, `borrador`/`validado`) aunque las clases estén en inglés (`ClassifierAgent`). Mantén esa convención en identificadores y comentarios nuevos.
2. Lee [docs/architecture/overview.md](docs/architecture/overview.md) y el ADR que cubra lo que vas a tocar. Varios ADR explican por qué se descartó una alternativa.
3. Levanta el entorno con [docs/operations/setup.md](docs/operations/setup.md).

## Reglas que no se negocian

- **Nunca subas datos reales.** `data/raw/` (export GLPI con datos personales) y `.env` están ignorados; no los agregues ni los copies a fixtures, pruebas, capturas o notebooks. Un residuo de PII estructurada hace fallar la etapa de anonimización a propósito.
- **Fronteras entre módulos.** `pi_core` no importa de `pi_api`, `pi_worker` ni `pi_pipeline`; las apps dependen del núcleo y nunca entre ellas. Cada dependencia se declara en el miembro que la importa.
- **Las pruebas viven en el miembro que cubren** (`packages/core/tests`, `apps/api/tests`, `apps/worker/tests`, `apps/pipeline/tests`).
- **Ninguna métrica se presenta como medida si no lo es.** Etiquétala `objetivo`, `proxy` o `medido`, como en [specs/001-mvp-closed-assistance-kedb-loop/contracts/metrics.md](specs/001-mvp-closed-assistance-kedb-loop/contracts/metrics.md).

## Validación antes de integrar

```bash
uv sync
uv run pytest            # o solo el miembro que cambiaste
uv run ruff check .
cd web && npm run build  # si tocaste web/
```

Las pruebas marcadas `integration` se omiten si ChromaDB no responde; levanta `docker compose up` para ejecutarlas. El modelo spaCy `es_core_news_lg` no lo instala `uv sync`; sin él, el borrado de nombres propios queda desactivado (ver [AGENTS.md](AGENTS.md)).

Si cambias un Dockerfile o una dependencia, comprueba que la imagen construye en local (comandos en [AGENTS.md](AGENTS.md)).

## Cómo extender

| Quiero… | Dónde mirar |
|---|---|
| Agregar o modificar un agente | `packages/core/src/pi_core/agents/` y el grafo en `agents/orchestrator/graph.py` (hoy secuencial; ver ADR-0006 para el diseño objetivo) |
| Cambiar de proveedor LLM o de embeddings | Variables `LLM_PROVIDER`, `LLM_MODEL`, `EMBEDDING_PROVIDER` en `.env` y `litellm/config.yaml` (ADR-0002, ADR-0004) |
| Cambiar la estrategia de generación KEDB | `pi_core/services/kedb_generation.py`; ver ADR-0005, ADR-0013 y ADR-0014 (cadena de sustitución) |
| Ajustar la fórmula de prioridad | `pi_core/agents/prioritizer/` y ADR-0007 |
| Agregar una capacidad opcional o inestable | Nacerá detrás de un feature flag: `pi_core/feature_flags.py` y `web/src/featureFlags.tsx` (ADR-0011) |
| Probar el pipeline sin datos reales | `apps/pipeline/src/pi_pipeline/synthetic.py` (subcomando `synthetic`); si agregas categorías o columnas al export, actualízalo y su prueba |
| Tomar una decisión difícil de revertir | Agrega un ADR nuevo (`docs/adr/00NN-slug.md`) y enlázalo en el índice. No reutilices números existentes |

## Flujo de trabajo

El equipo original trabaja en *trunk-based development* sobre `main` (ver [AGENTS.md](AGENTS.md)). Si colaboras desde un fork, abre un pull request pequeño y enfocado a `main`, con la validación anterior ejecutada y, si cambia una decisión, el ADR correspondiente.

## Licencia

Al contribuir aceptas que tu aporte se publique bajo la licencia [MIT](LICENSE) del proyecto.
