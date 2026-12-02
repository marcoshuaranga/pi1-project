"""C6 — KEDB generator (normalized-title families + LLM synthesis)."""

from __future__ import annotations

import logging
import random
from collections import Counter, defaultdict
from datetime import UTC, datetime
from typing import Any

import hdbscan
import numpy as np

from pi_core.config import Settings, get_settings
from pi_core.normalization import normalize_ticket_title
from pi_core.schemas import KedbArticulo, KedbEstado
from pi_core.services.kedb_generation import KedbGenerationOutcome, KedbGenerationPolicy
from pi_core.services.llm import extract_json, get_chat_model
from pi_core.storage.kedb_store.store import KedbStore, new_articulo_id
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

    def cluster_title_families(
        self,
        min_cluster_size: int | None = None,
        sample_size: int | None = None,
    ) -> list[dict]:
        """Group tickets by normalized title; 0 sample size means the full collection."""
        min_cluster_size = max(2, min_cluster_size or self.min_cluster_size)
        sample_size = self.generation_sample_size if sample_size is None else max(0, sample_size)
        all_ids = self._get_all_ids()
        if sample_size and len(all_ids) > sample_size:
            sample_ids = random.Random(self.settings.random_seed).sample(all_ids, sample_size)
        else:
            sample_ids = all_ids

        ids, metas, _ = self._get_rows(sample_ids, include_embeddings=False)
        groups: dict[str, list[dict]] = defaultdict(list)
        for ticket_id, metadata in zip(ids, metas, strict=False):
            title = normalize_ticket_title(metadata.get("titulo_anon") or metadata.get("titulo"))
            if title:
                groups[title].append({"ticket_id": ticket_id, **metadata})

        clusters = [
            {
                "cluster_id": index,
                "titulo_normalizado": title,
                "tickets": tickets,
                "size": len(tickets),
                "categoria": self._majority_category(tickets),
            }
            for index, (title, tickets) in enumerate(
                sorted(groups.items(), key=lambda item: (-len(item[1]), item[0]))
            )
            if len(tickets) >= min_cluster_size
        ]
        self.generation_diagnostics = {
            "strategy": "normalized_title_families",
            "tickets_disponibles": len(all_ids),
            "tickets_muestreados": len(ids),
            "familias_de_titulo": len(groups),
            "grupos_elegibles": len(clusters),
            "min_cluster_size": min_cluster_size,
            "sample_size_configured": sample_size,
            "sample_size_applied": sample_size > 0 and len(all_ids) > sample_size,
        }
        return clusters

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

    def synthesize_article(self, cluster: dict) -> KedbArticulo:
        """HU08b — LLM synthesis for a cluster."""
        tickets = cluster["tickets"]
        ticket_ids = [t["ticket_id"] for t in tickets]
        categoria = self._majority_category(tickets)
        samples = "\n\n".join(
            f"Ticket {t['ticket_id']}:\nTítulo: {t.get('titulo', '')}\nSolución: {t.get('solucion', '')}"
            for t in tickets[:20]
        )

        prompt = f"""Eres un experto técnico de Mesa de Ayuda del MTC.
A partir de estos tickets resueltos similares, genera un artículo KEDB en JSON con campos:
titulo, sintoma, causa, solucion, aplicable_a.

Tickets:
{samples}

Responde SOLO con JSON válido."""

        self.usage_stats["llm_calls"] += 1
        response = self.llm.invoke(prompt)
        self._record_llm_usage(response)
        content = extract_json(str(response.content))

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
        """Synthesize the largest eligible normalized-title families first."""
        articles: list[KedbArticulo] = []
        self.generation_diagnostics = {}
        clusters = self.cluster_title_families()
        failures = 0
        for cluster in clusters[: max(0, max_articles)]:
            try:
                articles.append(self.synthesize_article(cluster))
            except Exception:
                failures += 1
                logger.exception(
                    "Síntesis KEDB falló para familia=%s size=%s",
                    cluster.get("titulo_normalizado"),
                    cluster.get("size"),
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
            }
        )
        return articles

    def generate_demo_fixture(self) -> KedbArticulo:
        """Pre-built Kyocera article for demo (idempotent: one clean borrador)."""
        from pi_core.fixtures.kyocera_demo import ensure_clean_demo_articulo

        articulo, _removed = ensure_clean_demo_articulo(self.store)
        return articulo
