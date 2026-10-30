"""Retrieval policy for historical tickets and validated KEDB articles."""

import logging
from typing import Protocol

from pi_core.schemas import SolucionSugerida
from pi_core.storage.vector_db.search import search_validated_kedb

_OVERFETCH = 40
logger = logging.getLogger(__name__)


class _Embedder(Protocol):
    def embed_text(self, text: str, cache_key: str) -> list[float]: ...


class _Collection(Protocol):
    def query(self, **kwargs: object) -> dict: ...


def _clave_solucion(solution: SolucionSugerida) -> str | None:
    """Normalize solution text for result deduplication."""
    return " ".join((solution.solucion or "").lower().split()) or None


class RAGRetriever:
    """Return ranked, deduplicated solutions from the RAG read sources."""

    def __init__(
        self,
        embedder: _Embedder,
        tickets: _Collection,
        kedb: _Collection,
        top_k: int,
    ):
        self.embedder = embedder
        self.tickets = tickets
        self.kedb = kedb
        self.top_k = top_k

    def retrieve(
        self, texto: str, categoria: str | None = None, excluir_ids: set[str] | None = None
    ) -> list[SolucionSugerida]:
        """Return top-K distinct solutions, tolerating one source being unavailable."""
        vector = self.embedder.embed_text(texto, cache_key=f"rag:{texto[:100]}")
        soluciones: list[SolucionSugerida] = []

        try:
            ticket_results = self.tickets.query(
                query_embeddings=[vector], n_results=self.top_k * _OVERFETCH
            )
            soluciones.extend(self._parse_results(ticket_results, "ticket"))
        except Exception:
            logger.exception("Chroma query falló en colección de tickets")

        try:
            kedb_results = search_validated_kedb(self.kedb, vector, self.top_k)
            soluciones.extend(self._parse_results(kedb_results, "kedb"))
        except Exception:
            logger.exception("Chroma query falló en colección KEDB")

        soluciones.sort(key=lambda solution: solution.score, reverse=True)
        return self._deduplicate(soluciones, excluir_ids)

    def search_kedb(self, query: str, top_k: int = 10) -> list[SolucionSugerida]:
        vector = self.embedder.embed_text(query, cache_key=f"search:{query[:100]}")
        try:
            results = search_validated_kedb(self.kedb, vector, top_k)
            return self._parse_results(results, "kedb")
        except Exception:
            logger.exception("Búsqueda KEDB falló")
            return []

    @staticmethod
    def _parse_results(results: dict, tipo: str) -> list[SolucionSugerida]:
        ids = results.get("ids", [[]])[0]
        distances = results.get("distances", [[]])[0]
        metadatas = results.get("metadatas", [[]])[0]
        return [
            SolucionSugerida(
                articulo_o_ticket_id=doc_id,
                score=round(1.0 - distance, 3),
                tipo=tipo,
                titulo=metadata.get("titulo"),
                solucion=metadata.get("solucion"),
                categoria=metadata.get("categoria"),
            )
            for doc_id, distance, metadata in zip(ids, distances, metadatas, strict=False)
        ]

    def _deduplicate(
        self, solutions: list[SolucionSugerida], excluir_ids: set[str] | None
    ) -> list[SolucionSugerida]:
        seen_ids: set[str] = set(excluir_ids or ())
        seen_texts: set[str] = set()
        unique: list[SolucionSugerida] = []
        for solution in solutions:
            solution_key = _clave_solucion(solution)
            if solution.articulo_o_ticket_id in seen_ids or (
                solution_key is not None and solution_key in seen_texts
            ):
                continue
            seen_ids.add(solution.articulo_o_ticket_id)
            if solution_key is not None:
                seen_texts.add(solution_key)
            unique.append(solution)
            if len(unique) >= self.top_k:
                break
        return unique