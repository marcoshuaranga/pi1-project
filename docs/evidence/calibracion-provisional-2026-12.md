# Calibración provisional de umbrales (PI-56): 5 de diciembre de 2026

> **Etiqueta de evidencia: proxy (golden set sin confirmación experta).** Ningún valor de este
> documento es una calibración definitiva. La definitiva espera a que el experto del MTC confirme
> el golden set (PI-40; faltan 122 tickets) y a que el equipo decida cómo se define el acierto del
> Recall@5 (PI-57). Este reporte **no cambia** código ni configuración: solo recomienda.

## 1. Alcance y método

| Aspecto | Valor |
|---|---|
| Conjunto | `golden_set_sample.json`: 200 tickets. Se excluyen 15 `FUERA_TOP9` y 1 por error HNSW de Chroma, lo que deja **n = 184** |
| Etiqueta de verdad | `categoria_gold` (doble anotación, Kappa 0.9242), aún sin confirmación experta |
| Índice | Colección `tickets` de Chroma: 57,749 tickets (título + solución anonimizada, ADR-0012) |
| KEDB | 100 artículos en `kedb.db`, **todos en `borrador`**; **0 indexados como validados** en `kedb_articles` |
| Vector de consulta | Embedding **cacheado** del título normalizado (`kedb_title_embeddings.sqlite3`, Azure `text-embedding-3-small`, el mismo espacio del índice). **No se llamó a ninguna API externa ni se usaron claves.** |
| Lógica evaluada | Copia fiel, fuera de línea, de `ClassifierAgent.classify`, `RAGRetriever.retrieve` (filtro de solución rica, descarte de copias GLPI, deduplicación), `cluster_title_families` y `PrioritizerAgent` |
| Script | [`scripts/calibracion_provisional.py`](../../scripts/calibracion_provisional.py) (se ejecuta en el contenedor `worker`; ver la cabecera) |
| Resultados | `data/processed/calibracion_provisional_resultados.json` y `calibracion_provisional_raw.json` (locales, no versionados) |

### 1.1 Fidelidad con la corrida C9 del 5-dic

C9 embebe el título **sin normalizar**. Por eso hay una pequeña desviación respecto de esa corrida:

| Métrica (punto de operación vigente) | C9 5-dic (n = 185) | Esta réplica (n = 184) |
|---|---|---|
| F1 macro del Clasificador | 0.8148 | 0.8046 |
| Recall@5 por categoría | 0.9405 | 0.9620 |
| Precision@5 por categoría | 0.8886 | 0.8804 |
| Recall@5 por ticket exacto | 0.0919 | 0.0870 |

La diferencia es de 1 a 2 puntos y en ambas direcciones. Las **tendencias** de los barridos son
comparables con C9; los **niveles absolutos** deben citarse desde C9.

## 2. Inventario de umbrales

| # | Umbral | Dónde | Valor actual | ¿Se puede barrer con el golden set? |
|---|---|---|---|---|
| U1 | `umbral_confianza_baja` (HU02) | `config.py`, env `UMBRAL_CONFIANZA_BAJA` | 0.60 | Sí |
| U2 | `rag_min_solucion_chars` (ADR-0012) | `config.py`, env `RAG_MIN_SOLUCION_CHARS` | 80 | Sí |
| U3 | `rag_umbral_kedb` (KEDB primero en el Top-5) | `config.py`, env `RAG_UMBRAL_KEDB` | sin valor propio, hereda 0.85 | **No**: 0 artículos validados indexados |
| U4 | `umbral_duplicado_kedb` (HU12 CA3) | `config.py` | 0.85 | **No**: mismo motivo, y además no hay pares rotulados como duplicados |
| U5 | `kedb_semantic_distance_threshold` (ADR-0007) | `config.py` | 0.30 | Parcial: pares del golden set + pureza de categoría GLPI |
| U6 | `kedb_cluster_min_size` | `config.py` | 5 | Parcial (junto con U5) |
| U7 | Cortes del Priorizador | `prioritizer/agent.py`, fijos en el código | 0.75 / 0.55 / 0.35 | **No hay verdad de terreno**: solo se describe la distribución |
| — | Parámetros fijos relacionados (no son umbrales configurables) | k del kNN = 15, Top-K = 5, `SOLUCION_MIN_CHARS` = 20 (HU12), coherencia ADR-0007 (mayoría < 60 %, > 30 títulos) | — | Solo k del kNN y Top-K, como información |

## 3. Resultados por umbral

### U1. Confianza mínima del Clasificador (`umbral_confianza_baja`)

Regla vigente: una confianza **estrictamente menor** que el umbral se resalta en la UI ("revise la
categoría"). Este umbral no bloquea ni escala nada; solo resalta. El barrido trata el resaltado
como un detector de errores de clasificación (28 errores en 184 tickets):

- **Cobertura**: fracción no resaltada.
- **Exactitud / F1 de no resaltados**: calidad de lo que el operador acepta sin aviso.
- **Precisión / Recall / F1 de la alerta**: cuántos resaltados son errores reales, qué fracción de los errores se resalta y la media armónica de ambos.

| Umbral | Cobertura | Exactitud no resaltados | F1 macro no resaltados | Resaltados | Precisión alerta | Recall alerta | F1 alerta |
|---|---|---|---|---|---|---|---|
| ≤ 0.40 | 1.000 | 0.848 | 0.805 | 0 | n/a | 0.000 | 0.000 |
| 0.50 | 0.978 | 0.861 | 0.818 | 4 | 0.750 | 0.107 | 0.188 |
| **0.60 (vigente)** | 0.957 | 0.864 | 0.808 | 8 | 0.500 | 0.143 | 0.222 |
| 0.65 | 0.951 | 0.869 | 0.814 | 9 | 0.556 | 0.179 | 0.270 |
| 0.70 | 0.924 | 0.877 | 0.828 | 14 | 0.500 | 0.250 | 0.333 |
| **0.75** | 0.837 | 0.903 | 0.855 | 30 | 0.433 | 0.464 | 0.448 |
| 0.80 | 0.815 | 0.900 | 0.855 | 34 | 0.382 | 0.464 | 0.419 |
| 0.85 | 0.788 | 0.903 | 0.838 | 39 | 0.359 | 0.500 | 0.418 |
| 0.90 | 0.745 | 0.920 | 0.912 | 47 | 0.362 | 0.607 | 0.453 |
| 0.95 | 0.538 | 0.990 | 0.992 | 85 | 0.318 | 0.964 | 0.478 |

La confianza está muy concentrada arriba: la mediana es 0.99 y el percentil 10 es 0.727. Los
aciertos promedian 0.931 y los errores 0.782. **Con 0.60 solo se resaltan 8 tickets (4.3 %) y se
detecta el 14 % de los errores.**

**Recomendación provisional: 0.75.** Es el codo de la curva. Resalta 1 de cada 6 tickets (16 %),
detecta casi la mitad de los errores (46 %) y sube la exactitud de lo no resaltado de 0.864 a
0.903. Más arriba, la F1 de la alerta apenas mejora (0.45 → 0.48), pero se resalta entre el 25 % y
el 46 % de los tickets, y el aviso pierde valor. Esta recomendación no depende de la definición
del Recall@5.

*Información, no umbral:* el k del kNN (fijo en 15) da F1 macro de 0.782 (k = 5), 0.805 (k = 10),
0.805 (k = 15), 0.811 (k = 20) y 0.801 (k = 30). La curva es plana y no justifica cambiarlo.

### U2. Largo mínimo de solución sugerible (`rag_min_solucion_chars`)

Este umbral **depende de la definición del acierto del Recall@5 (PI-57)**, así que se reportan
las dos sin elegir. "Top-5 completo" es la fracción de consultas con 5 sugerencias.

| Mín. caracteres | Recall@5 por categoría | Precision@5 por categoría | Recall@5 por ticket exacto | Top-5 completo | Mediana del largo sugerido |
|---|---|---|---|---|---|
| 0 ¹ | 0.870 | 0.796 | 0.152 | 0.799 | 37 |
| 20 | 0.918 | 0.809 | **0.185** | 0.859 | 38 |
| 40 | 0.908 | 0.805 | 0.120 | 0.957 | 55 |
| 60 | 0.940 | 0.855 | 0.087 | 0.967 | 73 |
| **80 (vigente)** | **0.962** | **0.880** | 0.087 | 0.989 | 98 |
| 100 | 0.962 | 0.866 | 0.060 | 0.978 | 119 |
| 120 | 0.967 | 0.837 | 0.054 | 0.989 | 146 |
| 150 | 0.924 | 0.711 | 0.049 | 0.984 | 189 |
| 200 | 0.826 | 0.705 | 0.022 | 0.967 | 237 |
| 300 | 0.788 | 0.626 | 0.005 | 1.000 | 348 |

¹ Con 0 se consultan 100 vecinos sin filtro y no 200 con filtro (límite `search_ef` = 100 de HNSW).
Las muchas soluciones cortas idénticas se deduplican, lo que deja Top-5 incompletos. Esta fila es
indicativa.

Recall@k con el umbral vigente (80):

| k | Por ticket exacto | Por categoría |
|---|---|---|
| 1 | 0.043 | 0.913 |
| 3 | 0.065 | 0.962 |
| 5 | 0.087 | 0.962 |
| 10 | 0.103 | 0.978 |

**Lectura por definición (la elección es del equipo):**

- **Por categoría:** la meseta óptima está entre 80 y 120. **80 maximiza la Precision@5 (0.880)**
  con Recall@5 de 0.962 y Top-5 completo en el 98.9 % de las consultas. Bajarlo mete soluciones de
  menos de 40 caracteres; subirlo por encima de 120 hace caer la precisión.
- **Por ticket exacto:** la métrica crece al **bajar** el umbral (pico de 0.185 en 20), porque solo
  se puede acertar si el propio ticket supera el filtro. Solo **60 de los 184** tickets del golden
  set tienen solución de 80 caracteres o más, así que el techo con 80 es 60/184 = 0.326 (derivado).
  Además, el propio ticket solo aparece entre los 100 vecinos sin filtro en 77/184 consultas, y es
  el primero en 17. El título solo no basta para recuperar su propio registro (título + solución).

> **Decisión del equipo (5-dic-2026, PI-57): el acierto del Recall@5 se define por categoría.**
> Las soluciones de unos 37 caracteres que favorecería la definición por ticket exacto son
> desechables y no aportan al operador.

**Recomendación provisional: mantener 80.** Bajo la definición por categoría es el óptimo medido.
Bajo la definición por ticket exacto convendría 20, pero eso devuelve soluciones de unos 38
caracteres de mediana. Eso contradice la política de ADR-0012 (no sugerir lo que no sirve como
procedimiento) y el `umbral_solucion_rica_chars` = 80 de `knowledge/16`. Si el equipo adopta la
definición por ticket exacto, conviene revisar la métrica antes que el umbral: hoy mide si el
título recupera su propio registro, no si la solución sugerida sirve.

### U3 y U4. Umbrales KEDB (`rag_umbral_kedb` y `umbral_duplicado_kedb`, ambos 0.85)

**No se pueden barrer hoy.** La colección `kedb_articles` tiene 0 artículos validados (los 100 de
`kedb.db` están en `borrador`, a la espera de la validación experta). Sin vectores de artículos no
hay puntuaciones que barrer. Generarlos exigiría embeber texto nuevo, es decir, llamar a la API
externa, y esta corrida no lo hace. Para U4 tampoco existen pares rotulados como duplicado o no
duplicado.

**Contexto de escala (proxy):** similitud del mejor ticket de solución rica para cada consulta
(título contra título + solución).

| | p10 | p25 | p50 | p75 | p90 | ≥ 0.75 | ≥ 0.80 | ≥ 0.85 | ≥ 0.90 |
|---|---|---|---|---|---|---|---|---|---|
| Top-1 (cualquiera) | 0.679 | 0.734 | 0.775 | 0.813 | 0.828 | 65.8 % | 35.9 % | **2.7 %** | 0 % |
| Top-1 (sin el propio ni sus copias) | 0.671 | 0.731 | 0.775 | 0.810 | 0.826 | 64.7 % | 34.2 % | **2.2 %** | 0 % |

Con consultas de solo título, apenas el 2 o 3 % de los tickets alcanza 0.85 contra su vecino más
parecido. Si los artículos KEDB se ubican en la misma escala (es una hipótesis: su texto es
síntoma, causa y solución, no título + solución), **un U3 de 0.85 dejaría la regla "KEDB primero"
casi siempre inactiva.**

**Recomendación provisional:**
- **U3:** mantener 0.85 hasta tener artículos validados. Apenas se validen, darle valor propio con
  `RAG_UMBRAL_KEDB`, barrerlo con este mismo script (la sección de candidatos KEDB está pendiente) y
  tomar como hipótesis de partida el rango 0.75 a 0.80, donde cae entre el 35 % y el 65 % de las
  consultas.
- **U4:** mantener 0.85. Compara solución contra artículo, una escala distinta. Es conservador: si
  falla, deja pasar un duplicado que igual pasa por la validación del Experto. Hay que calibrarlo
  con los avisos reales de HU12 (hoy solo hay 3 registros en `ticket_feedback`).

### U5 y U6. Clustering de familias KEDB (`kedb_semantic_distance_threshold`, `kedb_cluster_min_size`)

Universo: 57,749 tickets procesados y 11,780 títulos normalizados (todos con vector en caché).
"Recurrentes" sigue la definición del generador: no es la primera apertura de su título, 44,080
tickets. Es un conteo sobre el universo procesado, no la cifra canónica de `knowledge/16`.

Métricas:

- **Pureza GLPI**: participación media de la categoría mayoritaria (la regla de coherencia usa < 60 %).
- **Marcadas**: familias que la regla de coherencia de ADR-0007 marcaría.
- **Precisión de pares golden**: de los pares de tickets del golden set que caen en la misma familia, qué fracción comparte `categoria_gold`. Es un proxy grueso: misma categoría no implica mismo problema.

| Distancia | Familias (mín. 3) | Familias (mín. 5) | Familias (mín. 10) | Cobertura tickets (mín. 5) | Cobertura recurrentes (mín. 5) | Pureza GLPI | Marcadas (mín. 5) | Precisión pares golden (pares) |
|---|---|---|---|---|---|---|---|---|
| 0.15 | 1,418 | 1,023 | 676 | 0.919 | 0.983 | 0.944 | 71 | 0.984 (186) |
| 0.20 | 1,227 | 897 | 629 | 0.937 | 0.988 | 0.934 | 64 | 0.982 (212) |
| 0.25 | 1,008 | 754 | 540 | 0.953 | 0.992 | 0.929 | 69 | 0.964 (240) |
| **0.30 (vigente)** | 810 | **623** | 439 | 0.966 | 0.996 | 0.913 | 82 | 0.926 (274) |
| 0.35 | 624 | 480 | 342 | 0.976 | 0.997 | 0.898 | 85 | 0.935 (415) |
| 0.40 | 456 | 357 | 263 | 0.985 | 0.998 | 0.884 | 95 | 0.903 (474) |
| 0.50 | 226 | 184 | 131 | 0.995 | 1.000 | 0.813 | 68 | 0.765 (750) |

El tamaño mínimo cambia el número de familias y la cobertura, pero no la pureza.

**Recomendación provisional: mantener 0.30 y 5.** Con 0.30, el 99.6 % de los tickets recurrentes
cae en una familia elegible y la pureza todavía es superior a 0.91. Bajar a 0.25 sube la precisión
de pares (0.93 → 0.96), pero agrega unas 130 familias que sintetizar y validar. Subir a 0.40 o más
degrada la pureza y la precisión sin ganar cobertura relevante, porque la cobertura de recurrentes
ya está saturada. La señal definitiva no es esta: es la tasa de aprobación del experto sobre los
100 artículos generados (`kedb_validacion/validacion_experto.xlsx`). Si el experto rechaza
artículos por mezclar problemas, el primer ajuste es bajar a 0.25.

### U7. Cortes del Priorizador (0.75 / 0.55 / 0.35)

**No hay verdad de terreno.** `prioridad_original` viene vacía en los 200 tickets del golden set,
y la prioridad GLPI está colapsada (95.9 % "Media", `knowledge/16`), así que no sirve como
referencia. Solo se describe la distribución sobre el golden set (n = 200):

| Escenario | Baja | Media | Alta | Crítica |
|---|---|---|---|---|
| Vigente (0.75 / 0.55 / 0.35) | 0 % | **99.5 %** | 0.5 % | 0 % |
| Ilustrativo por cuantiles (0.515 / 0.395 / 0.380) | 0 % | 68.0 % | 22.5 % | 9.5 % |

El puntaje solo toma 9 valores distintos (p5 = p50 = 0.38; p95 = 0.515), así que los cortes
vigentes **reproducen el mismo colapso en "Media"** que motiva el proyecto. Eso incumple la meta de
`demo/qa.md`: ninguna clase debe superar el 70 %. El problema está en los factores heurísticos
(casi constantes), no solo en los cortes.

**Recomendación provisional: no recalibrar los cortes con estos datos.** Hacen falta prioridades
rotuladas por el experto. El escenario por cuantiles solo muestra que el problema se puede
corregir; no es una propuesta. Es un pendiente propio, aparte de PI-56.

## 4. Resumen de recomendaciones provisionales

| Umbral | Actual | Recomendado (proxy) | ¿Depende de PI-57? | Condición para la versión definitiva |
|---|---|---|---|---|
| U1 `umbral_confianza_baja` | 0.60 | **0.75** | No | Golden set confirmado (PI-40) |
| U2 `rag_min_solucion_chars` | 80 | **80** (PI-57 decidido: por categoría) | Sí, ya resuelto | Golden set confirmado (PI-40) |
| U3 `rag_umbral_kedb` | 0.85 (heredado) | **Mantener**; barrer entre 0.75 y 0.80 al haber artículos validados | Sí (el ID de un artículo nunca coincide con el ticket exacto) | Artículos KEDB validados e indexados |
| U4 `umbral_duplicado_kedb` | 0.85 | **Mantener** | No | Avisos HU12 reales rotulados |
| U5 `kedb_semantic_distance_threshold` | 0.30 | **Mantener** (0.25 si el experto rechaza por mezcla) | No | Validación experta de los 100 artículos |
| U6 `kedb_cluster_min_size` | 5 | **Mantener** | No | Idem |
| U7 Cortes del Priorizador | 0.75 / 0.55 / 0.35 | **Sin recomendación** (falta verdad de terreno) | No | Prioridades rotuladas por el experto |

Aplicar cualquiera de estos cambios (U1 se cambia por entorno, `UMBRAL_CONFIANZA_BAJA=0.75`) es
decisión del equipo y debe hacerse en su propio flujo, con los tests de HU02 que fijan 0.6 como
valor por defecto (`test_confianza_baja.py`, `test_ticket_assistance_contract.py`).

## 5. Limitaciones

- El golden set no tiene confirmación experta: 122 tickets pendientes (PI-40).
- n = 184 da intervalos amplios. Un ticket equivale a unos 0.5 puntos de Recall y la F1 macro es sensible a las categorías chicas.
- El vector de consulta usa el título normalizado, no el título crudo de C9 (sección 1.1).
- 1 consulta falló por HNSW (`ef or M is too small`), igual que C9 omite y reporta.
- La fila de 0 caracteres de U2 usa un pool de 100 vecinos sin filtro.
- U3, U4 y U7 no se pudieron calibrar por falta de datos (artículos validados y verdad de terreno de prioridad), no por falta de método.
