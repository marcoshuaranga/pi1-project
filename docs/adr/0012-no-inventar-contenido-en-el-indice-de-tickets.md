# No inventar contenido: el índice de tickets guarda la solución original y el RAG filtra por calidad

_Escrito el 2026-12-04. Sustituye el comportamiento de `pi_core.enrich.resolutions` (obsoleto)._

## Contexto

`pi_core.enrich.resolutions.enrich_resolution` reemplazaba las soluciones «delgadas» del histórico GLPI (menos de 280 caracteres, la mayoría) por plantillas de procedimiento elegidas por hash del ID del ticket, con el encabezado «Procedimiento aplicado por Mesa de Ayuda». Nadie aplicó esos pasos: era contenido inventado presentado como real. Además entraba en el texto de los embeddings de la colección `tickets`, que comparten el Clasificador, el GeneradorKEDB y el Agente RAG, y de ahí en los artículos KEDB sintetizados y en lo que el experto juzgaba en la planilla de relevancia.

## Decisión

- **No inventar contenido.** El conocimiento enriquecido solo sale de la KEDB (artículos con tickets fuente y validación experta). El RAG muestra soluciones históricas reales, filtradas por calidad.
- **Indexación sin plantillas** (`pi_core.enrich.reindex.construir_registro_ticket`, usada por `ingest/pipeline.py` y por `reindex_ticket_resolutions`): el texto del embedding es el título más la solución original anonimizada. El metadata agrega `solucion_len` (largo de la solución original) y `solucion_rica` (`true` si mide ≥ `RAG_MIN_SOLUCION_CHARS`, por defecto 80, el `umbral_solucion_rica_chars` de `knowledge/16`). Se retiran `enriched` y `enrich_domain`.
- **Política de recuperación** (`pi_core.services.rag_retriever`): los tickets históricos solo entran a las sugerencias con `solucion_rica = true` (filtro `where` en la consulta, con respaldo local). La colección no se filtra para los demás consumidores. El Top-5 pone primero los artículos KEDB validados cuya similitud supera el umbral vigente (`umbral_duplicado_kedb`, 0.85, salvo `RAG_UMBRAL_KEDB`) y completa con tickets de solución rica. Se mantienen la exclusión del propio ticket y la deduplicación por texto. Se excluyen también las copias del ticket consultado (mismo título base sin «(copia N)» e igual solución), que GLPI genera con otro ID.
- **`enrich_resolution` queda obsoleto**: el módulo no se borra (referencia histórica), emite `DeprecationWarning` y ningún flujo lo importa. Se retiran `reindex_kyocera_cluster`, el comando `pipeline enrich-kyocera` y el reindexado Kyocera de `/kedb/seed-demo`, `scripts/seed_demo.py` y `scripts/reset_demo.py`.

## Consecuencias

- La mayoría de los tickets (solución < 80 caracteres) sigue en el índice para clasificar y agrupar, pero no se sugiere. Si un clúster necesita contenido operativo, debe salir de un artículo KEDB validado.
- Los artículos KEDB sintetizados con texto de plantillas quedan invalidados y se regeneran.
- El Top-5 puede devolver menos de 5 sugerencias cuando no hay suficientes tickets de solución rica.
- Las mediciones previas al cambio (11-nov, Sprint 3) no son comparables sin reservas: el índice anterior contenía texto inventado.
- La Escena 1 de la demo ya no muestra procedimientos largos para Kyocera salvo que exista un artículo KEDB validado del clúster.
