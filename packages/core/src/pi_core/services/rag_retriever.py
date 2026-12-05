"""Retrieval policy for historical tickets and validated KEDB articles (ADR-0012).

Top-K: primero los artículos KEDB validados cuya similitud supera el umbral vigente y después se
completa con tickets históricos de solución rica (`solucion_rica = true`). La colección de tickets
no se filtra para los demás consumidores: el filtro vive solo en esta consulta.
"""

import logging
import re
from typing import Protocol

from pi_core.config import get_settings
from pi_core.schemas import SolucionSugerida
from pi_core.storage.vector_db.search import search_validated_kedb

_OVERFETCH = 40
_SOLO_RICAS = {"solucion_rica": True}
logger = logging.getLogger(__name__)


class _Embedder(Protocol):
    def embed_text(self, text: str, cache_key: str) -> list[float]: ...


class _Collection(Protocol):
    def query(self, **kwargs: object) -> dict: ...


_COPIA_RE = re.compile(r"\s*\(copia[^)]*\)", re.IGNORECASE)


def _normalizar(texto: str | None) -> str:
    return " ".join((texto or "").lower().split())


def _clave_solucion(solution: SolucionSugerida) -> str | None:
    """Normalize solution text for result deduplication."""
    return _normalizar(solution.solucion) or None


def _titulo_base(titulo: str | None) -> str:
    """Título sin los sufijos «(copia N)» que GLPI agrega al duplicar un ticket."""
    return _normalizar(_COPIA_RE.sub("", titulo or ""))


def _es_copia_del_origen(
    solution: SolucionSugerida, titulo_origen: str, solucion_origen: str | None
) -> bool:
    """Ticket duplicado del consultado con otro ID: mismo título base y misma solución."""
    clave_origen = _normalizar(solucion_origen)
    return bool(
        solution.tipo == "ticket"
        and clave_origen
        and _clave_solucion(solution) == clave_origen
        and _titulo_base(solution.titulo) == _titulo_base(titulo_origen)
    )


def _keep_ricas(results: dict) -> dict:
    metadatas = results.get("metadatas", [[]])[0]
    keep = [
        i
        for i, metadata in enumerate(metadatas)
        if isinstance(metadata, dict) and metadata.get("solucion_rica") is True
    ]
    filtered = dict(results)
    for key, values in results.items():
        if isinstance(values, list) and values and isinstance(values[0], list):
            filtered[key] = [[values[0][i] for i in keep]]
    return filtered


class RAGRetriever:
    """Return ranked, deduplicated solutions from the RAG read sources."""

    def __init__(
        self,
        embedder: _Embedder,
        tickets: _Collection,
        kedb: _Collection,
        top_k: int,
        umbral_kedb: float | None = None,
    ):
        self.embedder = embedder
        self.tickets = tickets
        self.kedb = kedb
        self.top_k = top_k
        self.umbral_kedb = umbral_kedb

    def retrieve(
        self,
        texto: str,
        categoria: str | None = None,
        excluir_ids: set[str] | None = None,
        solucion_origen: str | None = None,
    ) -> list[SolucionSugerida]:
        """Return top-K distinct solutions, tolerating one source being unavailable.

        `solucion_origen` (solo si se conoce, p. ej. al evaluar un ticket ya resuelto) permite
        descartar las copias del ticket consultado que GLPI registró con otro ID.
        """
        vector = self.embedder.embed_text(texto, cache_key=f"rag:{texto[:100]}")
        articulos: list[SolucionSugerida] = []
        tickets: list[SolucionSugerida] = []

        try:
            ticket_results = self._query_tickets_ricos(vector)
            tickets = self._parse_results(ticket_results, "ticket")
        except Exception:
            logger.exception("Chroma query falló en colección de tickets")

        try:
            kedb_results = search_validated_kedb(self.kedb, vector, self.top_k)
            umbral = self._umbral_kedb()
            articulos = [
                s for s in self._parse_results(kedb_results, "kedb") if s.score >= umbral
            ]
        except Exception:
            logger.exception("Chroma query falló en colección KEDB")

        if solucion_origen:
            tickets = [s for s in tickets if not _es_copia_del_origen(s, texto, solucion_origen)]

        articulos.sort(key=lambda solution: solution.score, reverse=True)
        tickets.sort(key=lambda solution: solution.score, reverse=True)
        return self._deduplicate([*articulos, *tickets], excluir_ids)

    def _umbral_kedb(self) -> float:
        if self.umbral_kedb is not None:
            return self.umbral_kedb
        return get_settings().umbral_kedb_sugerencia

    def _query_tickets_ricos(self, vector: list[float]) -> dict:
        """Vecinos de la colección de tickets cuya solución es rica (el resto no se sugiere)."""
        n_results = self.top_k * _OVERFETCH
        try:
            return self.tickets.query(
                query_embeddings=[vector], n_results=n_results, where=_SOLO_RICAS
            )
        except Exception:
            # Respaldo si el almacén no soporta el filtro: consulta sin filtro y filtra aquí.
            return _keep_ricas(self.tickets.query(query_embeddings=[vector], n_results=n_results))

    def search_kedb(self, query: str, top_k: int = 10) -> list[SolucionSugerida]:
        vector = self.embedder.embed_text(query, cache_key=f"search:{query[:100]}")
        try:
            results = search_validated_kedb(self.kedb, vector, top_k)
            articulos = self._parse_results(results, "kedb")
        except Exception:
            # Un fallo del almacén no es "sin resultados": quien llama decide cómo mostrarlo.
            logger.exception("Búsqueda KEDB falló")
            raise
        # HU16: el orden por similitud descendente es parte del contrato, no del almacén.
        return sorted(articulos, key=lambda solution: solution.score, reverse=True)

    @staticmethod
    def _similitud(distance: float) -> float:
        """Distancia coseno (0..2) a similitud acotada a [0, 1] (HU07: nunca negativa)."""
        return round(min(1.0, max(0.0, 1.0 - distance)), 3)

    @staticmethod
    def _parse_results(results: dict, tipo: str) -> list[SolucionSugerida]:
        ids = results.get("ids", [[]])[0]
        distances = results.get("distances", [[]])[0]
        metadatas = results.get("metadatas", [[]])[0]
        return [
            SolucionSugerida(
                articulo_o_ticket_id=doc_id,
                score=RAGRetriever._similitud(distance),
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