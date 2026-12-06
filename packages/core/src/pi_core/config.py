"""Application configuration."""

from functools import lru_cache
from typing import Literal

from pydantic import Field
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env", env_file_encoding="utf-8", extra="ignore")

    openai_api_key: str = ""
    anthropic_api_key: str = ""
    litellm_base_url: str = "http://litellm:4000"
    litellm_master_key: str = ""
    chroma_host: str = "chromadb"
    chroma_port: int = 8000
    api_host: str = "0.0.0.0"
    api_port: int = 8000
    cors_origins: str = "http://localhost:3000,http://localhost:5173,http://web"
    data_processed_path: str = "/data/processed"
    kedb_db_path: str = "/data/kedb/kedb.db"
    kedb_docs_path: str = "/data/kedb/articles"
    chroma_collection_tickets: str = "tickets"
    chroma_collection_kedb: str = "kedb_articles"
    embedding_model: str = "text-embedding-3-small"
    embedding_provider: str = "azure"  # openai | azure | local
    local_embedding_model: str = "sentence-transformers/paraphrase-multilingual-MiniLM-L12-v2"
    azure_openai_api_key: str = ""
    azure_openai_endpoint: str = ""
    azure_openai_api_version: str = "2024-10-21"
    # Azure requires a deployment name, which may differ from the underlying model name;
    # falls back to embedding_model if left blank.
    azure_openai_embedding_deployment: str = ""
    llm_provider: str = (
        "litellm"  # openai | anthropic | litellm | ... (any provider init_chat_model supports)
    )
    llm_model: str = "gpt-4o-mini"
    batch_size: int = 100
    # Legacy HDBSCAN diagnostic sampling; 0 means use all ticket embeddings.
    kedb_cluster_max_samples: int = 800
    kedb_cluster_fetch_batch: int = 64
    kedb_cluster_min_size: int = 5
    # Normalized-title generation uses all tickets by default; 0 disables sampling.
    kedb_generation_sample_size: int = 0
    kedb_clustering_method: Literal["semantic", "exact"] = "semantic"
    kedb_semantic_linkage: Literal["average", "complete"] = "average"
    kedb_semantic_distance_threshold: float = Field(default=0.3, gt=0, le=2)
    kedb_keyword_fallback_enabled: bool = False
    kedb_demo_fallback_enabled: bool = False
    random_seed: int = 42
    # HU02: confianza del Clasificador estrictamente por debajo de este umbral se resalta en la UI.
    umbral_confianza_baja: float = 0.6
    # HU12 CA3: similitud (1 - distancia coseno) contra un artículo KEDB validado a partir de la cual
    # una nueva solución se advierte como posible duplicado.
    umbral_duplicado_kedb: float = 0.85
    # Política de recuperación del Agente RAG (ADR-0012). Un ticket histórico solo se sugiere si su
    # solución mide al menos esto (umbral_solucion_rica_chars: 80 de knowledge/16). Env: RAG_MIN_SOLUCION_CHARS.
    rag_min_solucion_chars: int = Field(default=80, ge=0)
    # Similitud mínima para que un artículo KEDB validado vaya primero en el Top-5. Sin valor propio
    # se usa el umbral vigente (umbral_duplicado_kedb). Env: RAG_UMBRAL_KEDB.
    rag_umbral_kedb: float | None = Field(default=None, ge=0, le=1)
    # Priorizador (ADR-0007): el vecino más cercano del Clasificador cuenta como gemelo histórico
    # a partir de esta similitud (0.7, criterio de títulos gemelos de ADR-0007). Env:
    # RECURRENCIA_SIMILITUD_GEMELO.
    recurrencia_similitud_gemelo: float = Field(default=0.7, ge=0, le=1)

    @property
    def umbral_kedb_sugerencia(self) -> float:
        return self.rag_umbral_kedb if self.rag_umbral_kedb is not None else self.umbral_duplicado_kedb
    redis_host: str = "redis"
    redis_port: int = 6379
    redis_db: int = 0

    @property
    def chroma_url(self) -> str:
        return f"http://{self.chroma_host}:{self.chroma_port}"

    @property
    def cors_origin_list(self) -> list[str]:
        return [o.strip() for o in self.cors_origins.split(",") if o.strip()]


@lru_cache
def get_settings() -> Settings:
    return Settings()
