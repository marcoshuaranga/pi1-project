# Diagnóstico del Priorizador (C4): 5 de diciembre de 2026

> **Etiqueta de evidencia: proxy.** No hay prioridades de referencia: `prioridad_original` viene
> vacía en `tickets_eval.json` y la prioridad GLPI está colapsada (95.9 % «Media», `knowledge/16`).
> Este documento diagnostica y propone opciones. La sección 5 registra la primera corrección implementada.

## 1. El problema

El criterio de aceptación del Priorizador es la **diferenciación de priorización ≤ 70 %**
(`knowledge/04`; ADR-0007: ninguna clase debe superar el 70 %). Hoy **no se cumple**:

| Conjunto | n | Baja | Media | Alta | Crítica |
|---|---|---|---|---|---|
| `tickets_eval.json` | 14,482 | 0 % | **99.0 %** | 1.0 % | 0 % |
| Golden set | 200 | 0 % | **99.5 %** | 0.5 % | 0 % |

El Priorizador reproduce el mismo colapso en «Media» que el proyecto se propone resolver (PE3 en
`resources/chapter-1.md`).

## 2. Causa: los factores, no los cortes

Valores que toma cada factor sobre los 14,482 tickets de `tickets_eval`:

| Factor (peso) | Valor por defecto | Tickets con el valor por defecto | Fuente de la señal |
|---|---|---|---|
| Impacto al ciudadano (0.30) | 0.35 | 81.6 % (0.6 en el 18.3 %; 0.9 en 14 tickets) | Palabras clave («caído», «masivo», «portal»…) o categoría VPN/Correo |
| Recurrencia histórica (0.20) | 0.40 | 82.9 % (0.7 VPN; 0.85 impresoras) | Palabra clave o categoría; **no usa el histórico** |
| SLA asociado (0.25) | 0.40 | 96.9 % (0.55 en el 3.1 %; 0.85 en ninguno) | Palabras clave («urgente», «no imprime»…) |
| Criticidad del solicitante (0.15) | 0.30 | **100 %** | El Orquestador nunca pasa `context`, así que es constante |
| Tipo de incidencia (0.10) | 0.50 | 94.9 % | Regex sobre el título |

Consecuencias:

- **El 66.9 % de los tickets obtiene exactamente 0.38**, el puntaje con todos los factores por defecto. El puntaje solo toma 15 valores distintos.
- **Dos de las cuatro clases son inalcanzables por construcción.** Con criticidad fija en 0.3, el puntaje solo puede ir de **0.365** a **0.7625** (derivado de los pesos y los valores extremos de cada factor):
  - «Baja» (< 0.35) es **imposible**.
  - «Crítica» (≥ 0.75) exige que los cuatro factores restantes estén al máximo a la vez, lo que no ocurre en ningún ticket.
- Mover los cortes no arregla la causa: solo reparte un puntaje que casi no tiene información.

ADR-0007 ya lo anticipa («los cinco factores se estiman con heurísticas… simplificación a
enriquecer con señales reales»). Este diagnóstico cuantifica esa deuda.

## 3. Opciones de corrección (simuladas sobre `tickets_eval`, proxy)

| Opción | Cambio | Baja | Media | Alta | Crítica | ¿Cumple ≤ 70 %? | Comentario |
|---|---|---|---|---|---|---|---|
| Vigente | — | 0 % | 99.0 % | 1.0 % | 0 % | No | — |
| A. Recurrencia real | `recurrencia` = percentil de la frecuencia del título normalizado en `tickets_train` (0 si el título es nuevo) | 32.9 % | 67.0 % | 0.0 % | 0 % | Sí, apenas | La diferenciación va **hacia abajo**: los títulos nunca vistos (37 % de eval) quedan en «Baja», cuando un problema nuevo puede ser grave. No sube nada a «Alta». |
| B. Cortes por cuantiles 95/70/15 sobre los factores vigentes | Cortes 0.515 / 0.395 / 0.380 | 0.7 % | 66.9 % | 23.5 % | 8.9 % | Sí | La diferenciación es **artificial**: la impone el corte y no una señal. El 66.9 % de los tickets empatados en 0.38 cae en un solo bloque. |
| A + B | Cortes 0.502 / 0.428 / 0.300 | 0.4 % | 69.5 % | 24.1 % | 6.0 % | Sí, al límite | Combina una señal real con un reparto forzado. |

**Lectura.** Cualquier opción que «cumpla» el 70 % con los factores actuales lo hace por
construcción. Defender esa cifra ante el asesor sería débil: la pregunta obvia es «¿por qué esta
incidencia es Alta?», y el desglose mostraría factores por defecto.

## 4. Recomendación

1. **Señales reales antes que cortes nuevos.** En orden de costo:
   - **Recurrencia** desde el histórico (opción A, ya disponible en los datos procesados). Conviene combinarla con un valor neutro para los títulos nuevos (por ejemplo 0.4, el valor por defecto actual), no con 0, para no castigar lo desconocido.
   - **Criticidad del solicitante**: pasar `context` desde el Orquestador. Hace falta saber qué dato de área o cargo existe en el ticket. `[PENDIENTE: confirmar con el patrocinador qué campo GLPI identifica al área solicitante y qué áreas son críticas]`
   - **Impacto y SLA por categoría**: una tabla de negocio categoría → impacto/SLA (las 9 categorías top), en lugar de palabras clave. `[PENDIENTE: tabla de SLA por servicio de la OITSI, a confirmar con el patrocinador]`
2. **Después, recalibrar los cortes** con un rotulado experto de prioridad sobre una muestra (por ejemplo, los mismos 200 del golden set, con la columna de prioridad que hoy no existe). Eso permite medir el acuerdo y no solo la distribución.
3. **En el documento de tesis**, mientras tanto, el criterio «diferenciación ≤ 70 %» debe reportarse como **no alcanzado** (99.0 % «Media» en eval), con este diagnóstico como causa y plan. Si algún capítulo lo reporta como cumplido, hay una discrepancia que corregir.

## 5. Implementado: recurrencia real con gemelo semántico (5-dic-2026)

Se aplicó la primera recomendación (ADR-0007, actualización del 5-dic-2026). Un ticket nuevo es
texto libre, así que no se busca su título exacto. El Orquestador toma el vecino `train` más
cercano que ya consulta el Clasificador. Si ese vecino es un gemelo (similitud ≥
`recurrencia_similitud_gemelo`, 0.7), la recurrencia es el percentil de la frecuencia de su
título. Sin gemelo se mantiene la heurística: valor neutro 0.4, que no castiga lo desconocido.
Los demás factores no cambian.

Simulación (proxy) sobre una muestra aleatoria de 800 tickets de `tickets_eval` (semilla 42).
Solo 169 tenían vector de título en la caché local; se usaron esos para no llamar a la API de
embeddings. Es una muestra sesgada hacia títulos ya vistos, y n es pequeño.

| | Baja | Media | Alta | Crítica | ¿Cumple ≤ 70 %? |
|---|---|---|---|---|---|
| Vigente (misma muestra) | 0 % | 100 % | 0 % | 0 % | No |
| Con recurrencia real | 19.5 % | **80.5 %** | 0 % | 0 % | **No** |

- El 88.8 % de la muestra tiene gemelo (similitud mediana 0.827). La recurrencia estimada va de 0.155 (p10) a 0.762 (p90).
- El puntaje pasa de 15 a 64 valores distintos, y «Baja» deja de ser imposible: los gemelos de títulos poco repetidos bajan legítimamente.
- **Por sí sola, la recurrencia no alcanza el criterio.** Con un peso de 0.20 no sube ningún ticket a «Alta». Hacen falta las señales de impacto, SLA y criticidad (sección 4, pendientes del patrocinador).

## 6. Reproducción

Se ejecuta en el contenedor `worker` con `PrioritizerAgent` sin modificar y `tickets_train.json` /
`tickets_eval.json` de `data/processed/` (locales). Los números de la sección 3 provienen de una
simulación ad hoc (sin script versionado). La recurrencia de la opción A es el percentil,
ponderado por tickets de train, de la frecuencia del título normalizado.
