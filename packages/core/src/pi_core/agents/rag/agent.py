"""C5 — RAG agent: Top-K similar solutions from tickets + KEDB."""

from chromadb.api.models.Collection import Collection

from pi_core.config import Settings, get_settings
from pi_core.schemas import SolucionSugerida
from pi_core.services.embeddings import get_embedding_service
from pi_core.services.rag_retriever import RAGRetriever
from pi_core.storage.vector_db.client import get_kedb_collection, get_tickets_collection


class RAGAgent:
    def __init__(
        self,
        settings: Settings | None = None,
        top_k: int = 5,
        tickets: Collection | None = None,
        kedb: Collection | None = None,
    ):
        self.settings = settings or get_settings()
        self.embedder = get_embedding_service()
        self.tickets = tickets if tickets is not None else get_tickets_collection(self.settings)
        self.kedb = kedb if kedb is not None else get_kedb_collection(self.settings)
        self.top_k = top_k

    def retrieve(
        self,
        texto: str,
        categoria: str | None = None,
        excluir_ids: set[str] | None = None,
        solucion_origen: str | None = None,
    ) -> list[SolucionSugerida]:
        return self._retriever().retrieve(texto, categoria, excluir_ids, solucion_origen)

    def search_kedb(self, query: str, top_k: int = 10) -> list[SolucionSugerida]:
        return self._retriever().search_kedb(query, top_k)

    def _retriever(self) -> RAGRetriever:
        return RAGRetriever(self.embedder, self.tickets, self.kedb, self.top_k)

    def remove_articulo(self, articulo_id: str) -> None:
        self.kedb.delete(ids=[articulo_id])

    def index_articulo(self, articulo_id: str, texto: str, metadata: dict) -> None:
        vector = self.embedder.embed_text(texto, cache_key=articulo_id)
        self.kedb.upsert(
            ids=[articulo_id],
            embeddings=[vector],
            documents=[texto],
            metadatas=[metadata],
        )
