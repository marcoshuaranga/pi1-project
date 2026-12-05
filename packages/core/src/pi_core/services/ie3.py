"""IE3 — cobertura de la KEDB sobre incidencias recurrentes (definiciones D1–D3 del checkpoint R16).

D1: un ticket es recurrente si su título normalizado ya apareció antes en el histórico.
D2: un recurrente está cubierto si algún ticket con su mismo título normalizado figura en
    `tickets_fuente` de un artículo.
D3: IE3 cuenta solo artículos validados; con borradores se reporta aparte como dato informativo.
"""

from datetime import UTC, datetime
from typing import Any

from pi_core.normalization import normalize_ticket_title

NORMALIZACION_IE3 = (
    "Usar titulo_anon (o titulo si falta); aplicar str.lower(), Unicode NFD y "
    "eliminar caracteres de categoria Mn; luego ' '.join(texto.split()) recorta "
    "extremos y colapsa cada secuencia de espacios en blanco a un espacio ASCII."
)


def universo_recurrentes(
    tickets: list[dict[str, Any]],
) -> tuple[dict[str, str], list[tuple[str, str]]]:
    """(ticket_id → título normalizado, [(ticket_id, título)] de los recurrentes según D1)."""
    id_a_titulo: dict[str, str] = {}
    registros: list[tuple[str, str, datetime]] = []
    primera_apertura: dict[str, datetime] = {}

    for ticket in tickets:
        ticket_id = str(ticket.get("ticket_id") or "")
        titulo = normalize_ticket_title(ticket.get("titulo_anon") or ticket.get("titulo"))
        fecha_raw = ticket.get("fecha_apertura")
        if ticket_id and titulo:
            id_a_titulo[ticket_id] = titulo
        if not ticket_id or not titulo or not fecha_raw:
            continue
        fecha = datetime.fromisoformat(str(fecha_raw).replace("Z", "+00:00"))
        fecha = fecha.replace(tzinfo=UTC) if fecha.tzinfo is None else fecha.astimezone(UTC)
        registros.append((ticket_id, titulo, fecha))
        if titulo not in primera_apertura or fecha < primera_apertura[titulo]:
            primera_apertura[titulo] = fecha

    recurrentes = [
        (ticket_id, titulo)
        for ticket_id, titulo, fecha in registros
        if fecha > primera_apertura[titulo]
    ]
    return id_a_titulo, recurrentes


def titulos_cubiertos(articulo: Any, id_a_titulo: dict[str, str]) -> set[str]:
    """Títulos normalizados cubiertos por un artículo (D2)."""
    return {id_a_titulo[t] for t in articulo.tickets_fuente if t in id_a_titulo}


def calcular_ie3(
    tickets: list[dict[str, Any]] | None,
    articulos: list[Any],
    *,
    fuente: str | None,
) -> dict[str, Any]:
    """Calcula IE3 global sobre tickets procesados; los filtros del tablero no lo alteran."""
    datos_disponibles = tickets is not None
    universo = tickets or []
    id_a_titulo, recurrentes = universo_recurrentes(universo)

    ids_validado: set[str] = set()
    ids_borrador: set[str] = set()
    for articulo in articulos:
        if articulo.estado.value == "validado":
            ids_validado.update(articulo.tickets_fuente)
        elif articulo.estado.value == "borrador":
            ids_borrador.update(articulo.tickets_fuente)

    titulos_validados = {
        id_a_titulo[ticket_id] for ticket_id in ids_validado if ticket_id in id_a_titulo
    }
    titulos_con_borradores = titulos_validados | {
        id_a_titulo[ticket_id] for ticket_id in ids_borrador if ticket_id in id_a_titulo
    }
    denominador = len(recurrentes)

    def medida(titulos_cubiertos: set[str], hay_articulos: bool) -> dict[str, Any]:
        numerador = sum(titulo in titulos_cubiertos for _, titulo in recurrentes)
        disponible = datos_disponibles and denominador > 0 and hay_articulos
        return {
            "numerador": numerador,
            "denominador": denominador,
            "valor": numerador / denominador if disponible else None,
            "estado": "calculado" if disponible else "sin_datos",
            "tipo_evidencia": "medido",
        }

    validados = medida(titulos_validados, bool(ids_validado))
    con_borradores = medida(titulos_con_borradores, bool(ids_validado or ids_borrador))
    total_procesados = len(universo)
    return {
        **validados,
        "con_borradores": con_borradores,
        "universo": {
            "tickets_procesados": total_procesados,
            "recurrentes": denominador,
            "recurrencia": denominador / total_procesados if total_procesados else None,
            "archivo": fuente,
        },
        "normalizacion_titulo": NORMALIZACION_IE3,
    }
