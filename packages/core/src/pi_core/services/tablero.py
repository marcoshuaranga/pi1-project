"""HU15 — indicadores del tablero del coordinador que no dependen de la KEDB.

- Distribución de prioridades: prioridad que el Priorizador asignó a los tickets atendidos
  (sesiones completadas), filtrable por categoría y fecha de atención.
- Tendencia de recurrencia: serie mensual sobre el histórico procesado (`tickets_all.json`) con la
  misma definición D1 de IE3: un ticket es recurrente si su título normalizado ya apareció antes en
  todo el histórico. Los filtros recortan qué tickets se cuentan, no redefinen qué es recurrente.
"""

from collections import Counter, defaultdict
from datetime import UTC, date, datetime
from typing import Any

from pi_core.constants import PRIORIDADES
from pi_core.services.ie3 import universo_recurrentes


def _coincide_categoria(valor: str | None, categoria: str | None) -> bool:
    """Mismo criterio que el filtro de artículos del tablero: subcadena sin distinguir mayúsculas."""
    return not categoria or categoria.lower() in (valor or "").lower()


def _en_rango(dia: date, desde: date | None, hasta: date | None) -> bool:
    return (desde is None or dia >= desde) and (hasta is None or dia <= hasta)


def _a_utc(fecha_raw: Any) -> datetime | None:
    if not fecha_raw:
        return None
    try:
        fecha = datetime.fromisoformat(str(fecha_raw).replace("Z", "+00:00"))
    except ValueError:
        return None
    return fecha.replace(tzinfo=UTC) if fecha.tzinfo is None else fecha.astimezone(UTC)


def distribucion_prioridades(
    sesiones: list[tuple[str, str, datetime]],
    *,
    categoria: str | None = None,
    desde: date | None = None,
    hasta: date | None = None,
) -> dict[str, Any]:
    """`sesiones`: (categoría, prioridad, fecha de atención) de cada ticket completado."""
    conteo: Counter[str] = Counter(
        prioridad
        for cat, prioridad, fecha in sesiones
        if _coincide_categoria(cat, categoria) and _en_rango(fecha.date(), desde, hasta)
    )
    total = sum(conteo.values())
    # Orden fijo de la escala; una prioridad fuera de ella se reporta al final, no se descarta.
    orden = PRIORIDADES + sorted(p for p in conteo if p not in PRIORIDADES)
    por_prioridad = {p: conteo.get(p, 0) for p in orden}
    return {
        "total": total,
        "por_prioridad": por_prioridad,
        "porcentajes": {p: n / total for p, n in por_prioridad.items()} if total else None,
        "fuente": "tickets atendidos por el Priorizador",
        "tipo_evidencia": "medido",
        "sin_datos": total == 0,
    }


def tendencia_recurrencia(
    tickets: list[dict[str, Any]] | None,
    *,
    categoria: str | None = None,
    desde: date | None = None,
    hasta: date | None = None,
    fuente: str | None = None,
) -> dict[str, Any]:
    """Serie mensual (AAAA-MM) de tickets, recurrentes (D1) y tasa de recurrencia."""
    universo = tickets or []
    _, recurrentes = universo_recurrentes(universo)
    ids_recurrentes = {ticket_id for ticket_id, _ in recurrentes}

    totales: Counter[str] = Counter()
    recurrentes_mes: defaultdict[str, int] = defaultdict(int)
    for ticket in universo:
        fecha = _a_utc(ticket.get("fecha_apertura"))
        if fecha is None or not _en_rango(fecha.date(), desde, hasta):
            continue
        if not _coincide_categoria(ticket.get("categoria_top9") or ticket.get("categoria"), categoria):
            continue
        periodo = fecha.strftime("%Y-%m")
        totales[periodo] += 1
        if str(ticket.get("ticket_id") or "") in ids_recurrentes:
            recurrentes_mes[periodo] += 1

    serie = [
        {
            "periodo": periodo,
            "tickets": totales[periodo],
            "recurrentes": recurrentes_mes[periodo],
            "recurrencia": recurrentes_mes[periodo] / totales[periodo],
        }
        for periodo in sorted(totales)
    ]
    return {
        "periodicidad": "mensual",
        "serie": serie,
        "archivo": fuente,
        "tipo_evidencia": "medido",
        "sin_datos": not serie,
    }
