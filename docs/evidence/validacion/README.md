# Validación del Framework de Evaluación (C9) — golden set y relevancia

Aquí van los resultados **nuevos** de la evaluación. `docs/evidence/sprint3/evaluation_results_golden.json` es
evidencia congelada del Sprint 3 y no se vuelve a sobrescribir.

## Flujo vigente de etiquetado

1. **Confirmación de categorías** — una sola planilla, `data/processed/golden_annotation/confirmacion_experto.xlsx`:
   ```bash
   DATA_PROCESSED_PATH=data/processed uv run python scripts/export_golden_confirmation.py export   # verifica que la unión dé 122
   # el experto llena la columna amarilla «categoria_confirmada» (lista limitada a las subcategorías compatibles)
   DATA_PROCESSED_PATH=data/processed uv run python scripts/export_golden_confirmation.py import [--dry-run]
   ```
   Contiene los tickets cuya categoría final nunca confirmó un experto: `origen_categoria != directa` en
   `experto1.xlsx`, etiqueta original «aplicaciones»/«signnet», y los que difieren de la categoría GLPI.
   `import` solo aplica filas llenas (planilla vacía = sin cambios), reporta cuántas faltan y deja por ticket
   `etiqueta_original_experto`, `sugerencia_previa`, `categoria_confirmada` y `origen_categoria_gold: "confirmada-experto"`
   en `golden_set_sample.json`. Una categoría incompatible con la etiqueta original aborta sin escribir.
   Después de importar, vuelve a correr `export_evaluation_evidence.py` y guarda el resultado en esta carpeta.
2. **Juicio de relevancia** (Recall@5 «solución útil») — un experto basta para esta etapa:
   ```bash
   # dentro de un contenedor con Chroma alcanzable (p. ej. api, que monta el código vivo)
   uv run --no-sync python scripts/build_relevance_set.py sample --n 30 --expertos 1
   uv run python scripts/build_relevance_set.py score   # con un solo experto: sin Kappa ni criterio «ambos»
   ```
   `--expertos 2` vuelve a generar también la planilla del experto 2 (Kappa de relevancia).

## Planillas que ya no se usan

| Archivo | Estado |
|---|---|
| `golden_annotation/sugerencias_categoria.xlsx` | **Reemplazada** por `confirmacion_experto.xlsx`. No se borra; no la use. |
| `golden_annotation/revision_discrepancias_glpi.xlsx` | **Reemplazada** por `confirmacion_experto.xlsx` (sus 25 tickets están incluidos). No se borra; no la use. |
| `golden_annotation/obsoleto_2026-10-11/` | Respaldo de `relevance_pool.json` y `relevancia_experto{1,2}.xlsx` del 11-oct, anteriores a la política de recuperación (6e4625e) y a la reconstrucción del índice Chroma del 11-nov. |

`originales/`, `experto1.xlsx` y `experto2.xlsx` no se modifican.

## Nota sobre el texto de las soluciones sugeridas

El texto **no** se trunca en la planilla (tope de 1500 caracteres, nunca alcanzado). Las soluciones cortas del pool
de octubre (mediana 29 caracteres) eran el texto original de GLPI; tras reconstruir el índice, Chroma devuelve la
solución **enriquecida** (`pi_core.enrich.resolutions`: procedimiento genérico de Mesa de Ayuda + «Nota del ticket
original»), con mediana de ~670 caracteres. El experto juzga lo que el sistema realmente muestra, pero el
procedimiento genérico puede inflar la utilidad percibida; tenerlo en cuenta al interpretar el Recall@5 experto.
