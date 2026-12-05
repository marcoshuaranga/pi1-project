# Metrics and Evaluation Contract

Source of truth: `apps/api/src/pi_api/routers/metrics.py`,
`MetricasEvaluacion` in `packages/core/src/pi_core/schemas/__init__.py`, and
`packages/core/src/pi_core/evaluation/`. Verified by
`apps/api/tests/test_metrics_evaluation_contract.py` and
`packages/core/tests/test_evaluation_evidence.py`.

## Evaluation response shape

`GET /metrics/evaluacion` and `GET /metrics/evaluacion-golden` return
`MetricasEvaluacion`:

| Field | Meaning |
| :--- | :--- |
| `f1_macro`, `recall_at_5`, `kappa` | Metric values; `kappa` is `null` unless the golden set computed it. |
| `muestra_tickets` | Sample size the values were computed on. |
| `fecha_calculo` | Calculation timestamp. |
| `tipo_evidencia` | `medido`, `objetivo`, or `proxy`. Defaults to `proxy`. |
| `fuente` | Source artifact, for example `golden_set_sample.json`. |
| `metodo` | How the value was obtained. |
| `dataset` | `tickets_eval` for the general run, `golden_set` for the golden run. |

## General evaluation

- `GET /metrics/evaluacion` returns cached results from `evaluation_results.json`.
- `POST /metrics/evaluacion` enqueues recomputation (`202`, job identity).

## Golden-set evaluation

- `GET /metrics/evaluacion-golden` returns cached results from
  `evaluation_results_golden.json`, including inter-annotator Kappa.
- `POST /metrics/evaluacion-golden` enqueues golden-set recomputation.

## Missing or legacy caches

- With no cache file, the response is an explicit empty result: zero values,
  `muestra_tickets = 0`, `tipo_evidencia = "proxy"`, `metodo` stating that no
  results are cached, and the endpoint's `dataset`. It is not a measurement.
- A cache written before the evidence fields existed is reported as `proxy`, never
  as `medido`.

## Dashboard

`GET /metrics/dashboard?categoria=&desde=&hasta=` returns operational coverage and
ticket/article summary. It reports current store contents, not evaluation evidence.
All filters are optional; dates are `YYYY-MM-DD` and inclusive, and `desde` later
than `hasta` is rejected with `422`. `categoria` is a case-insensitive substring
match. Verified by `apps/api/tests/test_dashboard_filtros.py`,
`test_dashboard_indicadores.py`, and `test_ie3_cobertura_recurrentes.py`.

| Field | Meaning |
| :--- | :--- |
| `cobertura_kedb` | Current articles (`borrador` + `validado`), per-state counts and top categories; filtered by category and generation date. |
| `tickets_procesados` | Processed tickets available to the instance; not filtered. |
| `ie3_cobertura_recurrentes` | KEDB coverage over recurrent tickets; global, not filtered. |
| `distribucion_prioridades` | Priority assigned to completed ticket sessions: `total`, `por_prioridad` (`Baja`, `Media`, `Alta`, `Crítica`), `porcentajes` (`null` when empty), `fuente`, `tipo_evidencia`, `sin_datos`. Filtered by category and the date the session was completed. |
| `tendencia_recurrencia` | Monthly series over `tickets_all.json`: `periodicidad` (`mensual`), `serie` of `periodo` (`YYYY-MM`), `tickets`, `recurrentes`, `recurrencia`; plus `archivo`, `tipo_evidencia`, `sin_datos`. Filtered by category and opening date. |
| `filtro_categoria`, `filtro_desde`, `filtro_hasta` | Echo of the applied filters. |
| `sin_datos` | `true` when no KEDB article matches the filters; the two indicators above carry their own flag. |

A ticket is recurrent when its normalized title already appeared earlier in the
whole history (same rule as IE3); filters select which tickets are counted and do
not redefine recurrence.

## Evidence rules

- Every `recall_at_5` produced by the current evaluators is a **proxy**: a hit is
  a suggestion that matches the query ticket's own source ticket. It measures
  retrieval self-consistency, not the share of operators who received a useful
  Top-5.
- `f1_macro` and `kappa` are calculated on the named dataset but are reported under
  the same response-level `tipo_evidencia`; no metric here is labelled `medido`
  until the evaluation-methodology feature defines ground truth.
- Targets from the PRD (F1, Recall@5, 30-second response time) are not evaluation
  results and must be labelled `objetivo` wherever they are shown.
- The web dashboard shows `tipo_evidencia`, `dataset`, and `metodo` next to the
  metric values.
