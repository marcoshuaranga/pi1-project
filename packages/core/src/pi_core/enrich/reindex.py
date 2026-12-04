"""Indexación de tickets históricos en la colección Chroma `tickets` (ADR-0012).

El texto del embedding es el título más la solución ORIGINAL anonimizada: no se reescribe ni se
rellena. La calidad de la solución viaja en el metadata (`solucion_len`, `solucion_rica`) y es el
Agente RAG quien decide qué mostrar; el Clasificador y el GeneradorKEDB ven todos los tickets.
"""

from __future__ import annotations

import logging
from collections.abc import Iterable

from pi_core.config import Settings, get_settings
from pi_core.services.embeddings import get_embedding_service
from pi_core.storage.vector_db.client import get_tickets_collection

logger = logging.getLogger(__name__)

# Presupuesto de metadata de Chroma para el texto de la solución.
SOLUCION_META_MAX = 4500


def construir_registro_ticket(
    *,
    ticket_id: str,
    titulo: str,
    solucion: str | None,
    categoria: str | None,
    split: str | None,
    min_solucion_chars: int,
) -> tuple[str, dict]:
    """Devuelve (texto del embedding, metadata) de un ticket, sin plantillas."""
    original = (solucion or "").strip()
    titulo = titulo or ""
    documento = f"{titulo}\n{original[:SOLUCION_META_MAX]}".strip()
    metadata = {
        "categoria": (categoria or "")[:500],
        "split": split or "train",
        "titulo": titulo[:500],
        "solucion": original[:SOLUCION_META_MAX],
        "tipo": "ticket",
        "solucion_len": len(original),
        "solucion_rica": len(original) >= min_solucion_chars,
    }
    return documento, metadata


def reindex_ticket_resolutions(
    tickets: Iterable[dict],
    *,
    settings: Settings | None = None,
) -> int:
    """Embebe y hace upsert de tickets con su solución original anonimizada.

    Cada item: ticket_id, titulo, solucion (opcional), categoria (opcional), split (opcional).
    """
    settings = settings or get_settings()
    col = get_tickets_collection(settings)
    embedder = get_embedding_service()

    ids: list[str] = []
    documents: list[str] = []
    metadatas: list[dict] = []

    for t in tickets:
        tid = str(t.get("ticket_id") or "").strip()
        if not tid:
            continue
        doc, meta = construir_registro_ticket(
            ticket_id=tid,
            titulo=str(t.get("titulo") or t.get("titulo_anon") or ""),
            solucion=t.get("solucion") or t.get("solucion_anon") or "",
            categoria=str(t.get("categoria") or t.get("categoria_top9") or ""),
            split=str(t.get("split") or "train"),
            min_solucion_chars=settings.rag_min_solucion_chars,
        )
        ids.append(tid)
        documents.append(doc)
        metadatas.append(meta)

    total = 0
    batch_size = settings.batch_size
    for i in range(0, len(ids), batch_size):
        batch_ids = ids[i : i + batch_size]
        batch_docs = documents[i : i + batch_size]
        vectors = embedder.embed_batch(batch_docs, cache_keys=batch_ids)
        col.upsert(
            ids=batch_ids,
            embeddings=vectors,
            documents=batch_docs,
            metadatas=metadatas[i : i + batch_size],
        )
        total += len(batch_ids)

    logger.info("Reindexados %s tickets (solución original) en Chroma tickets", total)
    return total
