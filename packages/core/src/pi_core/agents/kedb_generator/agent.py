"""C6 — KEDB generator (normalized-title families + LLM synthesis)."""

from __future__ import annotations

import json
import logging
import random
from collections import Counter, defaultdict
from datetime import UTC, datetime
from pathlib import Path
from typing import Any

import hdbscan
import numpy as np
from sklearn.cluster import AgglomerativeClustering

from pi_core.config import Settings, get_settings
from pi_core.normalization import normalize_ticket_title
from pi_core.schemas import KedbArticulo, KedbEstado
from pi_core.services.embeddings import get_embedding_backend
from pi_core.services.kedb_generation import KedbGenerationOutcome, KedbGenerationPolicy
from pi_core.services.llm import extract_json, get_chat_model
from pi_core.storage.kedb_store.store import KedbStore, new_articulo_id
from pi_core.storage.title_embedding_cache import TitleEmbeddingCache
from pi_core.storage.vector_db.client import get_tickets_collection

logger = logging.getLogger(__name__)

# Keyword seeds for metadata-only clustering (avoids loading all embeddings).
_DEFAULT_KEYWORDS = (
    "kyocera",
    "vpn",
    "globalprotect",
    "buzón",
    "buzon",
    "correo",
    "std",
    "impresora",
)


def _agglomerative_title_labels(
    embeddings: np.ndarray,
    *,
    linkage: str,
    distance_threshold: float,
) -> np.ndarray:
    """Cluster title embeddings without single-link chaining."""
    if len(embeddings) < 2:
        return np.zeros(len(embeddings), dtype=np.int64)
    return AgglomerativeClustering(
        n_clusters=None,
        metric="cosine",
        linkage=linkage,
        distance_threshold=distance_threshold,
        compute_full_tree=True,
    ).fit_predict(embeddings)


_SYNTHESIS_TEXT_FIELDS = ("titulo", "sintoma", "causa", "solucion", "aplicable_a")
SYNTHESIS_MAX_RETRIES = 2
PROGRESS_FILENAME = "kedb_generation_progress.json"


class SynthesisFailed(RuntimeError):
    """Synthesis exhausted its retries for one family."""


def coerce_text_field(value: Any) -> Any:
    """Turn list-valued LLM fields into text (bullets joined by newlines)."""
    if isinstance(value, (list, tuple)):
        items = [coerce_text_field(item) for item in value]
        return "\n".join(f"- {str(item).strip()}" for item in items if str(item).strip())
    if isinstance(value, dict):
        return "\n".join(
            f"- {key}: {coerce_text_field(item)}" for key, item in value.items() if item
        )
    return value


class KedbGeneratorAgent:
    def __init__(self, settings: Settings | None = None):
        self.settings = settings or get_settings()
        self.collection = get_tickets_collection(self.settings)
        self.store = KedbStore(self.settings)
        self.llm = get_chat_model(self.settings)
        self.fetch_batch = max(16, int(self.settings.kedb_cluster_fetch_batch))
        self.max_samples = max(0, int(self.settings.kedb_cluster_max_samples))
        self.min_cluster_size = max(2, int(self.settings.kedb_cluster_min_size))
        self.generation_sample_size = max(0, int(self.settings.kedb_generation_sample_size))
        self.hdbscan_diagnostics: dict[str, Any] = {}
        self.generation_diagnostics: dict[str, Any] = {}
        self.usage_stats: dict[str, Any] = {
            "llm_calls": 0,
            "input_tokens": 0,
            "output_tokens": 0,
            "token_usage_calls": 0,
            "token_usage_missing_calls": 0,
            "model": None,
        }
        self.synthesis_stats: dict[str, Any] = {
            "families_attempted": 0,
            "retries_used": 0,
            "skipped_families": [],
        }
        self.embedding_usage_stats: dict[str, Any] = {
            "calls": 0,
            "input_texts": 0,
            "tokens": 0,
            "cache_hits": 0,
            "cache_misses": 0,
            "model": None,
        }

    def _get_all_ids(self) -> list[str]:
        """Fetch ids in pages — never request embeddings in bulk."""
        ids: list[str] = []
        offset = 0
        while True:
            try:
                chunk = self.collection.get(
                    include=[],
                    limit=self.fetch_batch * 5,
                    offset=offset,
                )
            except TypeError:
                # Older chroma stubs may not support limit/offset.
                chunk = self.collection.get(include=[])
                return list(chunk.get("ids") or [])
            batch_ids = list(chunk.get("ids") or [])
            if not batch_ids:
                break
            ids.extend(str(i) for i in batch_ids)
            offset += len(batch_ids)
            if len(batch_ids) < self.fetch_batch * 5:
                break
        return ids

    def _get_rows(
        self,
        ids: list[str],
        *,
        include_embeddings: bool = False,
    ) -> tuple[list[str], list[dict], list[list[float]] | None]:
        """Fetch metadatas (and optional embeddings) in small id batches."""
        include = ["metadatas"]
        if include_embeddings:
            include.append("embeddings")

        out_ids: list[str] = []
        out_metas: list[dict] = []
        out_embeds: list[list[float]] = []

        for i in range(0, len(ids), self.fetch_batch):
            batch_ids = ids[i : i + self.fetch_batch]
            try:
                chunk = self.collection.get(ids=batch_ids, include=include)
            except Exception:
                logger.exception("Chroma get falló en lote offset=%s size=%s", i, len(batch_ids))
                raise
            got_ids = list(chunk.get("ids") or [])
            metas = list(chunk.get("metadatas") or [])
            if include_embeddings:
                raw_embeddings = chunk.get("embeddings")
                embeds = [] if raw_embeddings is None else list(raw_embeddings)
                if len(embeds) != len(got_ids):
                    logger.warning(
                        "Lote embeddings incompleto (%s vs %s); se omite lote",
                        len(embeds),
                        len(got_ids),
                    )
                    continue
                out_embeds.extend(embeds)
            for tid, meta in zip(got_ids, metas, strict=False):
                out_ids.append(str(tid))
                out_metas.append(meta or {})

        if include_embeddings:
            return out_ids, out_metas, out_embeds
        return out_ids, out_metas, None

    def cluster_tickets(
        self,
        min_cluster_size: int | None = None,
        sample_size: int | None = None,
    ) -> list[dict]:
        """Run legacy HDBSCAN with deterministic sampling and report its diagnostics."""
        min_cluster_size = max(2, min_cluster_size or self.min_cluster_size)
        sample_size = self.max_samples if sample_size is None else max(0, sample_size)
        all_ids = self._get_all_ids()
        if not all_ids:
            self.hdbscan_diagnostics = {
                "status": "no_tickets",
                "tickets_disponibles": 0,
                "tickets_muestreados": 0,
                "grupos_formados": 0,
                "tickets_ruido": 0,
                "proporcion_ruido": None,
                "min_cluster_size": min_cluster_size,
                "max_samples": sample_size,
            }
            return []

        rng = random.Random(self.settings.random_seed)
        if sample_size and len(all_ids) > sample_size:
            sample_ids = rng.sample(all_ids, sample_size)
        else:
            sample_ids = all_ids

        ids, metas, embeds = self._get_rows(sample_ids, include_embeddings=True)
        if len(ids) == 0 or embeds is None or len(embeds) == 0:
            self.hdbscan_diagnostics = {
                "status": "no_embeddings",
                "tickets_disponibles": len(all_ids),
                "tickets_muestreados": len(ids),
                "grupos_formados": 0,
                "tickets_ruido": None,
                "proporcion_ruido": None,
                "min_cluster_size": min_cluster_size,
                "max_samples": sample_size,
            }
            return []

        embeddings = np.asarray(embeds, dtype=np.float32)
        if embeddings.ndim != 2 or embeddings.shape[0] < min_cluster_size:
            self.hdbscan_diagnostics = {
                "status": "insufficient_embeddings",
                "tickets_disponibles": len(all_ids),
                "tickets_muestreados": len(ids),
                "grupos_formados": 0,
                "tickets_ruido": None,
                "proporcion_ruido": None,
                "min_cluster_size": min_cluster_size,
                "max_samples": sample_size,
            }
            return []

        clusterer = hdbscan.HDBSCAN(
            min_cluster_size=min_cluster_size,
            metric="euclidean",
            cluster_selection_method="eom",
        )
        try:
            labels = clusterer.fit_predict(embeddings)
        except Exception as exc:
            self.hdbscan_diagnostics = {
                "status": "failed",
                "tickets_disponibles": len(all_ids),
                "tickets_muestreados": len(ids),
                "grupos_formados": None,
                "tickets_ruido": None,
                "proporcion_ruido": None,
                "min_cluster_size": min_cluster_size,
                "max_samples": sample_size,
                "error": type(exc).__name__,
            }
            raise

        clusters: dict[int, list[dict]] = {}
        noise_count = 0
        for tid, label, meta in zip(ids, labels, metas, strict=False):
            if label < 0:
                noise_count += 1
                continue
            clusters.setdefault(int(label), []).append({"ticket_id": tid, **meta})

        result = [
            {"cluster_id": cid, "tickets": tickets, "size": len(tickets)}
            for cid, tickets in clusters.items()
            if len(tickets) >= min_cluster_size
        ]
        self.hdbscan_diagnostics = {
            "status": "completed",
            "tickets_disponibles": len(all_ids),
            "tickets_muestreados": len(ids),
            "grupos_formados": len(result),
            "tickets_ruido": noise_count,
            "proporcion_ruido": noise_count / len(ids) if ids else None,
            "min_cluster_size": min_cluster_size,
            "max_samples": sample_size,
            "cluster_sizes": sorted((cluster["size"] for cluster in result), reverse=True),
        }
        logger.info(
            "HDBSCAN diagnostics: sampled=%s/%s groups=%s noise=%s (%.2f%%)",
            len(ids),
            len(all_ids),
            len(result),
            noise_count,
            100 * noise_count / len(ids),
        )
        return result

    @staticmethod
    def _majority_category(tickets: list[dict]) -> str:
        categories = [
            str(ticket.get("categoria") or "").strip()
            for ticket in tickets
            if str(ticket.get("categoria") or "").strip()
        ]
        if not categories:
            return "General"
        counts = Counter(categories)
        return min(counts, key=lambda category: (-counts[category], category.casefold()))

    def _recurrent_ticket_ids(self) -> set[str]:
        path = Path(self.settings.data_processed_path) / "tickets_all.json"
        if not path.is_file():
            raise FileNotFoundError(f"Processed ticket universe not found: {path}")
        tickets = json.loads(path.read_text(encoding="utf-8"))
        first_open: dict[str, datetime] = {}
        records: list[tuple[str, str, datetime]] = []
        for ticket in tickets:
            ticket_id = str(ticket.get("ticket_id") or "")
            title = normalize_ticket_title(ticket.get("titulo_anon") or ticket.get("titulo"))
            date_raw = ticket.get("fecha_apertura")
            if not ticket_id or not title or not date_raw:
                continue
            opened = datetime.fromisoformat(str(date_raw).replace("Z", "+00:00"))
            opened = opened.replace(tzinfo=UTC) if opened.tzinfo is None else opened.astimezone(UTC)
            records.append((ticket_id, title, opened))
            if title not in first_open or opened < first_open[title]:
                first_open[title] = opened
        return {ticket_id for ticket_id, title, opened in records if opened > first_open[title]}

    def _semantic_title_labels(self, titles: list[str]) -> np.ndarray:
        backend = get_embedding_backend(self.settings)
        model = getattr(backend, "model_name", self.settings.embedding_model)
        if callable(model):
            model = model()
        usage_before = dict(getattr(backend, "usage_stats", {}))
        embedding_space = f"{self.settings.embedding_provider}:{model}:{backend.dimension}"
        cache = TitleEmbeddingCache(
            Path(self.settings.data_processed_path) / "kedb_title_embeddings.sqlite3"
        )
        cached = cache.get_many(embedding_space, titles)
        missing = [title for title in titles if title not in cached]
        self.embedding_usage_stats.update(
            {
                "calls": 0,
                "input_texts": 0,
                "tokens": 0,
                "cache_hits": len(cached),
                "cache_misses": len(missing),
                "model": model,
            }
        )
        if missing:
            vectors = backend.embed_batch(missing)
            if len(vectors) != len(missing):
                raise RuntimeError(
                    f"Embedding backend returned {len(vectors)} vectors for {len(missing)} titles"
                )
            vectors_by_title = dict(zip(missing, vectors, strict=True))
            cache.put_many(embedding_space, vectors_by_title)
            cached.update(vectors_by_title)

        backend_usage = getattr(backend, "usage_stats", {})
        for key in ("calls", "input_texts", "tokens"):
            before = usage_before.get(key, 0)
            after = backend_usage.get(key, before)
            self.embedding_usage_stats[key] = max(0, after - before)
        self.embedding_usage_stats["model"] = model
        vectors = np.asarray([cached[title] for title in titles], dtype=np.float32)
        if vectors.ndim != 2 or vectors.shape[0] != len(titles):
            raise RuntimeError("Cached title embeddings have inconsistent dimensions")
        return _agglomerative_title_labels(
            vectors,
            linkage=self.settings.kedb_semantic_linkage,
            distance_threshold=self.settings.kedb_semantic_distance_threshold,
        )

    def cluster_title_families(
        self,
        min_cluster_size: int | None = None,
        sample_size: int | None = None,
    ) -> list[dict]:
        """Group tickets into exact or semantic normalized-title families."""
        min_cluster_size = max(2, min_cluster_size or self.min_cluster_size)
        sample_size = self.generation_sample_size if sample_size is None else max(0, sample_size)
        all_ids = self._get_all_ids()
        if sample_size and len(all_ids) > sample_size:
            sample_ids = random.Random(self.settings.random_seed).sample(all_ids, sample_size)
        else:
            sample_ids = all_ids

        ids, metas, _ = self._get_rows(sample_ids, include_embeddings=False)
        title_groups: dict[str, list[dict]] = defaultdict(list)
        for ticket_id, metadata in zip(ids, metas, strict=False):
            title = normalize_ticket_title(metadata.get("titulo_anon") or metadata.get("titulo"))
            if title:
                title_groups[title].append({"ticket_id": ticket_id, **metadata})

        titles = sorted(title_groups)
        method = self.settings.kedb_clustering_method
        if method == "semantic":
            labels = self._semantic_title_labels(titles)
        else:
            labels = np.arange(len(titles), dtype=np.int64)
            self.embedding_usage_stats.update(
                {
                    "calls": 0,
                    "input_texts": 0,
                    "tokens": 0,
                    "cache_hits": 0,
                    "cache_misses": 0,
                    "model": None,
                }
            )

        families: dict[int, list[str]] = defaultdict(list)
        for title, label in zip(titles, labels, strict=True):
            families[int(label)].append(title)

        recurrent_ids = self._recurrent_ticket_ids()
        clusters = []
        for cluster_id, family_titles in families.items():
            tickets = [ticket for title in family_titles for ticket in title_groups[title]]
            if len(tickets) < min_cluster_size:
                continue
            category_counts = Counter(
                str(ticket.get("categoria") or "").strip()
                for ticket in tickets
                if str(ticket.get("categoria") or "").strip()
            )
            category, majority_count = (
                min(category_counts.items(), key=lambda item: (-item[1], item[0].casefold()))
                if category_counts
                else ("General", 0)
            )
            majority_share = majority_count / len(tickets)
            coherence_reasons = []
            if majority_share < 0.6:
                coherence_reasons.append("categoria_mayoritaria_menor_60_pct")
            if len(family_titles) > 30:
                coherence_reasons.append("mas_de_30_titulos_distintos")
            clusters.append(
                {
                    "cluster_id": cluster_id,
                    "titulo_normalizado": family_titles[0],
                    "titulos_normalizados": family_titles,
                    "tickets": tickets,
                    "size": len(tickets),
                    "categoria": category,
                    "categoria_mayoritaria_pct": majority_share * 100,
                    "titulos_distintos": len(family_titles),
                    "coherencia_marcada": bool(coherence_reasons),
                    "motivos_coherencia": coherence_reasons,
                    "recurrentes_cubiertos": sum(
                        ticket["ticket_id"] in recurrent_ids for ticket in tickets
                    ),
                }
            )
        clusters.sort(
            key=lambda cluster: (
                -cluster["recurrentes_cubiertos"],
                -cluster["size"],
                cluster["titulo_normalizado"],
            )
        )
        self.generation_diagnostics = {
            "strategy": method,
            "tickets_disponibles": len(all_ids),
            "tickets_muestreados": len(ids),
            "titulos_normalizados_unicos": len(titles),
            "familias_totales": len(families),
            "grupos_elegibles": len(clusters),
            "min_cluster_size": min_cluster_size,
            "sample_size_configured": sample_size,
            "sample_size_applied": sample_size > 0 and len(all_ids) > sample_size,
            "semantic_linkage": self.settings.kedb_semantic_linkage,
            "semantic_distance_threshold": self.settings.kedb_semantic_distance_threshold,
            "coherence_marked_count": sum(cluster["coherencia_marcada"] for cluster in clusters),
            "coherence_marked_families": [
                {
                    "title": cluster["titulo_normalizado"],
                    "size": cluster["size"],
                    "distinct_titles": cluster["titulos_distintos"],
                    "majority_category_share_pct": cluster["categoria_mayoritaria_pct"],
                    "reasons": cluster["motivos_coherencia"],
                }
                for cluster in clusters
                if cluster["coherencia_marcada"]
            ],
        }
        return clusters

    @staticmethod
    def _representative_tickets(cluster: dict, max_variants: int = 10) -> list[dict]:
        by_title: dict[str, list[dict]] = defaultdict(list)
        for ticket in cluster["tickets"]:
            title = normalize_ticket_title(ticket.get("titulo_anon") or ticket.get("titulo"))
            by_title[title].append(ticket)
        variants = sorted(by_title, key=lambda title: (-len(by_title[title]), title))[:max_variants]
        representatives = [
            max(
                by_title[title],
                key=lambda ticket: len(
                    str(ticket.get("solucion_anon") or ticket.get("solucion") or "")
                ),
            )
            for title in variants
        ]
        if len(representatives) < 20:
            included_ids = {ticket["ticket_id"] for ticket in representatives}
            additional = sorted(
                (
                    ticket
                    for ticket in cluster["tickets"]
                    if ticket["ticket_id"] not in included_ids
                ),
                key=lambda ticket: len(
                    str(ticket.get("solucion_anon") or ticket.get("solucion") or "")
                ),
                reverse=True,
            )
            representatives.extend(additional[: 20 - len(representatives)])
        return representatives

    def _record_llm_usage(self, response: Any) -> None:
        response_metadata = getattr(response, "response_metadata", {}) or {}
        usage = getattr(response, "usage_metadata", None)
        if not isinstance(usage, dict):
            usage = response_metadata.get("token_usage") or response_metadata.get("usage")
        if isinstance(usage, dict):
            input_tokens = usage.get("input_tokens", usage.get("prompt_tokens"))
            output_tokens = usage.get("output_tokens", usage.get("completion_tokens"))
            if isinstance(input_tokens, int) and isinstance(output_tokens, int):
                self.usage_stats["input_tokens"] += input_tokens
                self.usage_stats["output_tokens"] += output_tokens
                self.usage_stats["token_usage_calls"] += 1
            else:
                self.usage_stats["token_usage_missing_calls"] += 1
        else:
            self.usage_stats["token_usage_missing_calls"] += 1
        self.usage_stats["model"] = (
            response_metadata.get("model_name")
            or response_metadata.get("model")
            or self.usage_stats["model"]
        )

    def _write_progress(self, *, finished: bool = False) -> None:
        """Persist usage counters so a cut-off run keeps them."""
        try:
            path = Path(self.settings.data_processed_path) / PROGRESS_FILENAME
            payload = {
                "updated_at": datetime.now(UTC).isoformat(),
                "finished": finished,
                "usage": dict(self.usage_stats),
                "embedding_usage": dict(self.embedding_usage_stats),
                "synthesis": dict(self.synthesis_stats),
            }
            tmp = path.with_suffix(".tmp")
            tmp.write_text(json.dumps(payload, ensure_ascii=False, indent=2), encoding="utf-8")
            tmp.replace(path)
        except OSError:
            logger.warning("No se pudo guardar el avance de generación KEDB", exc_info=True)

    def synthesize_article(self, cluster: dict) -> KedbArticulo:
        """HU08b — LLM synthesis for a cluster."""
        tickets = cluster["tickets"]
        ticket_ids = [t["ticket_id"] for t in tickets]
        categoria = self._majority_category(tickets)
        representative_tickets = self._representative_tickets(cluster)
        samples = "\n\n".join(
            (
                f"Ticket {ticket['ticket_id']}:\n"
                f"Título: {ticket.get('titulo_anon') or ticket.get('titulo', '')}\n"
                f"Título normalizado: "
                f"{normalize_ticket_title(ticket.get('titulo_anon') or ticket.get('titulo'))}\n"
                f"Solución: "
                f"{ticket.get('solucion_anon') or ticket.get('solucion', '')}"
            )
            for ticket in representative_tickets
        )

        prompt = f"""Eres un experto técnico de Mesa de Ayuda del MTC.
A partir de estos tickets resueltos de una familia semántica, usando sus variantes
representativas, genera un artículo KEDB en JSON con campos:
titulo, sintoma, causa, solucion, aplicable_a.

Tickets:
{samples}

Responde SOLO con JSON válido."""

        articulo = None
        last_error: Exception | None = None
        for attempt in range(SYNTHESIS_MAX_RETRIES + 1):
            if attempt:
                self.synthesis_stats["retries_used"] += 1
            try:
                self.usage_stats["llm_calls"] += 1
                response = self.llm.invoke(prompt)
                self._record_llm_usage(response)
                content = extract_json(str(response.content))
                if not isinstance(content, dict):
                    raise ValueError("La respuesta del modelo no es un objeto JSON")
                for field in _SYNTHESIS_TEXT_FIELDS:
                    if field in content:
                        content[field] = coerce_text_field(content[field])
                articulo = KedbArticulo(
                    articulo_id=new_articulo_id(),
                    titulo=content.get("titulo", f"Artículo clúster {cluster.get('cluster_id')}"),
                    categoria=categoria,
                    sintoma=content.get("sintoma", ""),
                    causa=content.get("causa", ""),
                    solucion=content.get("solucion", ""),
                    tickets_fuente=ticket_ids,
                    fecha_generacion=datetime.now(UTC),
                    estado=KedbEstado.BORRADOR,
                    aplicable_a=content.get("aplicable_a", "Sedes MTC"),
                )
                break
            except Exception as exc:
                last_error = exc
                logger.warning(
                    "Síntesis KEDB intento %s/%s falló: %s",
                    attempt + 1,
                    SYNTHESIS_MAX_RETRIES + 1,
                    exc,
                )
            finally:
                self._write_progress()
        if articulo is None:
            raise SynthesisFailed(
                f"{type(last_error).__name__}: {last_error}"[:500]
            ) from last_error
        self.store.create(articulo)
        return articulo

    def _metadata_keyword_clusters(
        self,
        keywords: tuple[str, ...] = _DEFAULT_KEYWORDS,
        min_size: int = 5,
    ) -> list[dict]:
        """Build clusters from titles in metadata only (no embedding payload)."""
        all_ids = self._get_all_ids()
        if not all_ids:
            return []
        ids, metas, _ = self._get_rows(all_ids, include_embeddings=False)
        buckets: dict[str, list[dict]] = {kw: [] for kw in keywords}
        for tid, meta in zip(ids, metas, strict=False):
            titulo = (meta.get("titulo") or "").lower()
            for kw in keywords:
                if kw.lower() in titulo:
                    buckets[kw].append({"ticket_id": tid, **meta})
                    break

        return [
            {"cluster_id": idx, "tickets": tickets, "size": len(tickets), "keyword": kw}
            for idx, (kw, tickets) in enumerate(buckets.items())
            if len(tickets) >= min_size
        ]

    def generate_from_cluster_keyword(self, keyword: str, min_size: int = 5) -> KedbArticulo | None:
        """Generate article for a specific keyword cluster (demo Kyocera)."""
        all_ids = self._get_all_ids()
        if not all_ids:
            return None
        ids, metas, _ = self._get_rows(all_ids, include_embeddings=False)
        matching = []
        kw = keyword.lower()
        for tid, meta in zip(ids, metas, strict=False):
            titulo = (meta.get("titulo") or "").lower()
            if kw in titulo:
                matching.append({"ticket_id": tid, **meta})
        if len(matching) < min_size:
            return None
        cluster = {"cluster_id": 0, "tickets": matching, "size": len(matching)}
        return self.synthesize_article(cluster)

    def generate(self, max_articles: int = 50, keyword: str | None = None) -> KedbGenerationOutcome:
        """Run generation; keyword and demo fallbacks require explicit configuration."""
        if keyword:

            def primary():
                return self.generate_from_cluster_keyword(keyword)
        else:

            def primary():
                return self.generate_all(max_articles=max_articles)

        settings = getattr(self, "settings", None)
        fallback = (
            self.generate_demo_fixture
            if settings is not None and settings.kedb_demo_fallback_enabled
            else None
        )
        return KedbGenerationPolicy(primary, fallback).run()

    def generate_all(self, max_articles: int = 50) -> list[KedbArticulo]:
        """Synthesize families ordered by number of recurrent tickets covered."""
        articles: list[KedbArticulo] = []
        generated_families = []
        self.generation_diagnostics = {}
        clusters = self.cluster_title_families()
        failures = 0
        for cluster in clusters:
            if len(articles) >= max(0, max_articles):
                break
            self.synthesis_stats["families_attempted"] += 1
            try:
                article = self.synthesize_article(cluster)
                articles.append(article)
                generated_families.append(
                    {
                        "article_id": article.articulo_id,
                        "article_title": article.titulo,
                        "family_title": cluster["titulo_normalizado"],
                        "category": cluster["categoria"],
                        "category_majority_pct": cluster["categoria_mayoritaria_pct"],
                        "ticket_count": cluster["size"],
                        "distinct_titles": cluster["titulos_distintos"],
                        "recurrent_tickets_covered": cluster["recurrentes_cubiertos"],
                        "coherence_marked": cluster["coherencia_marcada"],
                        "coherence_reasons": cluster["motivos_coherencia"],
                    }
                )
            except Exception as exc:
                failures += 1
                self.synthesis_stats["skipped_families"].append(
                    {
                        "family_title": cluster.get("titulo_normalizado"),
                        "ticket_count": cluster.get("size"),
                        "recurrent_tickets_covered": cluster.get("recurrentes_cubiertos"),
                        "reason": str(exc),
                    }
                )
                logger.error(
                    "Síntesis KEDB falló (reintentos agotados) familia=%s size=%s: %s",
                    cluster.get("titulo_normalizado"),
                    cluster.get("size"),
                    exc,
                )

        if self.settings.kedb_keyword_fallback_enabled and len(articles) < max_articles:
            keyword_clusters = sorted(
                self._metadata_keyword_clusters(),
                key=lambda cluster: (-cluster["size"], cluster.get("keyword", "")),
            )
            for cluster in keyword_clusters[: max(0, max_articles - len(articles))]:
                try:
                    articles.append(self.synthesize_article(cluster))
                except Exception:
                    failures += 1
                    logger.exception(
                        "Síntesis KEDB (keyword=%s) falló size=%s",
                        cluster.get("keyword"),
                        cluster.get("size"),
                    )

        self.generation_diagnostics.update(
            {
                "articulos_generados": len(articles),
                "fallos_sintesis": failures,
                "keyword_fallback_enabled": self.settings.kedb_keyword_fallback_enabled,
                "embedding_usage": dict(self.embedding_usage_stats),
                "generated_families": generated_families,
                "synthesis": dict(self.synthesis_stats),
                "familias_saltadas": list(self.synthesis_stats["skipped_families"]),
            }
        )
        self._write_progress(finished=True)
        return articles

    def generate_demo_fixture(self) -> KedbArticulo:
        """Pre-built Kyocera article for demo (idempotent: one clean borrador)."""
        from pi_core.fixtures.kyocera_demo import ensure_clean_demo_articulo

        articulo, _removed = ensure_clean_demo_articulo(self.store)
        return articulo
