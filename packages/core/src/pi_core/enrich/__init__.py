"""Indexación de tickets históricos (texto original, sin plantillas).

`pi_core.enrich.resolutions` está OBSOLETO (ADR-0012) y ya no forma parte del flujo.
"""

from pi_core.enrich.reindex import (
    SOLUCION_META_MAX,
    construir_registro_ticket,
    reindex_ticket_resolutions,
)

__all__ = [
    "SOLUCION_META_MAX",
    "construir_registro_ticket",
    "reindex_ticket_resolutions",
]
