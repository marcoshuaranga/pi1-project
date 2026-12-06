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

## Mediciones del golden set (185 tickets, 15 fuera de top-9)

| Archivo | Fecha | Índice | F1 macro | Recall@5 exacto | Recall@5 por categoría |
|---|---|---|---|---|---|
| `../sprint3/evaluation_results_golden.json` | 2026-10-12 | openai, con plantillas | 0.8061 | 0.2216 | 0.9459 |
| `evaluation_results_golden_2026-11-11.json` | 2026-11-11 | azure, con plantillas | 0.7850 | 0.1568 | 0.8541 |
| `evaluation_results_golden_2026-12-04.json` | 2026-12-04 | azure, solución original (ADR-0012) | 0.8148 | 0.0919 | 0.9405 |
| `evaluation_results_golden_2026-12-05.json` | 2026-12-05 | azure, 100 artículos KEDB validados; golden set confirmado (167 evaluados, 33 fuera de top-9); búsqueda de tickets exacta en memoria | 0.8427 | 0.0838 | 0.9701 |

La medición de noviembre (la que el README de `sprint3/` ya no contiene) está aquí. La del 4-dic se corrió con el
árbol sucio (`arbol_limpio: false`: respaldo de KEDB sin versionar y restauración de `sprint3/` aún sin commit).
El Recall@5 exacto cae porque el RAG ya solo sugiere tickets con `solucion_rica` (≥ 80 caracteres): el 63 % de los
tickets del índice (36.450 de 57.749) no pueden aparecer en el Top-5, incluido el propio ticket consultado.

## Tiempo de respuesta por ticket (2026-12-05)

`tiempo_respuesta_2026-12-05.json`, generado con `scripts/medir_tiempo_respuesta.py` (30 títulos anonimizados de
`tickets_eval.json`, semilla 7, árbol limpio). Mide el pipeline completo del Orquestador (anonimizar, clasificar,
priorizar, RAG), un ticket a la vez, sin concurrencia, en un contenedor de 2 CPU; no persiste nada.

| Medida | Resultado | Requisito (≤ 30 s) |
|---|---|---|
| Mediana (29 tickets con el sistema ya cargado) | 1.42 s | Cumple |
| P95 (esos 29) | 1.82 s | Cumple |
| Mínimo / máximo (esos 29) | 0.69 s / 2.28 s | Cumple |
| Primer ticket tras arrancar (carga de modelos e índices) | 31.88 s | **No cumple** |
| Inicialización del Orquestador (una vez) | 9.14 s | — |

El primer ticket supera el límite porque absorbe la carga en frío; en una corrida previa del mismo día (sin evidencia
versionada, árbol con el script aún sin commit) tardó 20.49 s con mediana 1.42 s y P95 1.71 s. Mediana y P95 se
calculan sin ese primer ticket. La medición es de un solo usuario: no cubre carga concurrente.

## Nota sobre el texto de las soluciones sugeridas

Hasta el 1-dic el índice guardaba la solución **enriquecida** con plantillas (`pi_core.enrich.resolutions`, obsoleto por
ADR-0012): contenido inventado que inflaba la utilidad percibida. Desde el 4-dic el texto es la solución original
anonimizada y la planilla de relevancia muestra: columna «tipo» (Artículo KEDB / Ticket histórico), el texto recuperado
tal cual (en artículos KEDB, su texto validado) y `util` con tres opciones: Sí / No / No se puede juzgar («No se puede
juzgar» se reporta aparte y no cuenta como acierto). El respaldo de la planilla del 1-dic está en
`golden_annotation/obsoleto_2026-12-01/`.

## Validación de borradores por el experto (opción C, 2026-12-05)

Planilla `data/processed/kedb_validacion/validacion_experto.xlsx` (no versionada, como el resto de `data/processed/`):
los 100 borradores ordenados de mayor a menor número de recurrentes cubiertos (D2), con la cobertura acumulada sobre
44,080 sin contar dos veces un ticket. El experto llena las columnas amarillas «decision» (Validar / Rechazar / Sin
revisar), «observaciones» y, solo en los 10 artículos de la muestra de calidad, «calificacion» (1–5).

```bash
uv run python scripts/validacion_experto.py export [--force]    # no pisa una planilla con decisiones
uv run python scripts/validacion_experto.py import --dry-run    # reporta IE3 y calificaciones sin escribir
uv run python scripts/validacion_experto.py import              # Validar → validado, Rechazar → obsoleto
```

`import` ignora «Sin revisar», valida toda la planilla antes de escribir, usa `KedbLifecycle` (publica o retira la
proyección) y reporta el IE3 resultante (validados y, como informativo, con borradores). Al aplicarse con
calificaciones escribe aquí `calificaciones_muestra_<fecha>.json` con cada nota y el promedio. IE3 sigue sin contar
borradores (D3): con la planilla vacía es «sin datos» (0 / 44,080) y con borradores 81.53 %.
