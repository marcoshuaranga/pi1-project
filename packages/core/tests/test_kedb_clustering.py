"""Unit tests for KEDB clustering without bulk Chroma embedding dumps."""

from __future__ import annotations

import numpy as np


class FakeCollection:
    def __init__(self, n: int = 120, dim: int = 8):
        self.ids = [f"T{i}" for i in range(n)]
        rng = np.random.default_rng(0)
        # Two tight blobs → HDBSCAN should find clusters
        a = rng.normal(0.0, 0.05, size=(n // 2, dim))
        b = rng.normal(3.0, 0.05, size=(n - n // 2, dim))
        self.embeds = np.vstack([a, b]).astype(np.float32)
        self.metas = []
        for i, tid in enumerate(self.ids):
            title = "Configuración Kyocera 7003" if i < n // 2 else "Sin acceso VPN GlobalProtect"
            self.metas.append(
                {
                    "titulo": title,
                    "solucion": f"pasos largos de resolución para {tid} " * 5,
                    "categoria": "Impresora" if i < n // 2 else "VPN",
                }
            )

    def get(self, ids=None, include=None, limit=None, offset=None):
        include = include or []
        if ids is None:
            start = offset or 0
            end = len(self.ids) if limit is None else start + limit
            sel = list(range(start, min(end, len(self.ids))))
        else:
            index = {tid: i for i, tid in enumerate(self.ids)}
            sel = [index[i] for i in ids if i in index]

        out = {"ids": [self.ids[i] for i in sel]}
        if "metadatas" in include:
            out["metadatas"] = [self.metas[i] for i in sel]
        if "embeddings" in include:
            out["embeddings"] = self.embeds[sel]
        return out


def test_cluster_tickets_uses_sample_and_finds_clusters(monkeypatch):
    from pi_core.agents.kedb_generator import agent as kedb_mod

    fake = FakeCollection(120)

    class FakeStore:
        def create(self, articulo):
            return articulo

    monkeypatch.setattr(kedb_mod, "get_tickets_collection", lambda settings=None: fake)
    monkeypatch.setattr(kedb_mod, "KedbStore", lambda settings=None: FakeStore())
    monkeypatch.setattr(kedb_mod, "get_chat_model", lambda settings=None: object())

    gen = kedb_mod.KedbGeneratorAgent()
    gen.max_samples = 80
    gen.fetch_batch = 16
    clusters = gen.cluster_tickets(min_cluster_size=5)
    assert len(clusters) >= 1
    assert all(c["size"] >= 5 for c in clusters)
    assert gen.hdbscan_diagnostics["tickets_muestreados"] == 80
    assert gen.hdbscan_diagnostics["status"] == "completed"
    assert 0 <= gen.hdbscan_diagnostics["proporcion_ruido"] <= 1


def test_normalized_title_families_keep_only_group_sources_and_use_majority_category(
    monkeypatch,
):
    from pi_core.agents.kedb_generator import agent as kedb_mod

    fake = FakeCollection(13)
    for i in range(13):
        if i < 8:
            fake.metas[i]["titulo"] = "  COrreó\tno llega " if i % 2 else "correo no llega"
            fake.metas[i]["categoria"] = "Correo" if i < 6 else "Otros"
        else:
            fake.metas[i]["titulo"] = "Impresora sin acceso"
            fake.metas[i]["categoria"] = "Hardware"

    class FakeStore:
        def create(self, articulo):
            return articulo

    class FakeResponse:
        content = (
            '{"titulo":"Falla de correo","sintoma":"No llega","causa":"Pendiente",'
            '"solucion":"Verificar","aplicable_a":"MTC"}'
        )
        usage_metadata = {"input_tokens": 11, "output_tokens": 7}
        response_metadata = {"model_name": "test-model"}

    class FakeLLM:
        def invoke(self, prompt):
            return FakeResponse()

    settings = kedb_mod.Settings(
        kedb_cluster_fetch_batch=16,
        kedb_cluster_min_size=5,
        kedb_generation_sample_size=0,
    )
    monkeypatch.setattr(kedb_mod, "get_tickets_collection", lambda settings=None: fake)
    monkeypatch.setattr(kedb_mod, "KedbStore", lambda settings=None: FakeStore())
    monkeypatch.setattr(kedb_mod, "get_chat_model", lambda settings=None: FakeLLM())

    gen = kedb_mod.KedbGeneratorAgent(settings)
    clusters = gen.cluster_title_families()

    assert [cluster["size"] for cluster in clusters] == [8, 5]
    email_cluster = clusters[0]
    assert email_cluster["titulo_normalizado"] == "correo no llega"
    assert email_cluster["categoria"] == "Correo"
    assert {ticket["ticket_id"] for ticket in email_cluster["tickets"]} == set(fake.ids[:8])

    article = gen.synthesize_article(email_cluster)

    assert article.categoria == "Correo"
    assert set(article.tickets_fuente) == set(fake.ids[:8])
    assert gen.usage_stats == {
        "llm_calls": 1,
        "input_tokens": 11,
        "output_tokens": 7,
        "token_usage_calls": 1,
        "token_usage_missing_calls": 0,
        "model": "test-model",
    }

    gen.cluster_title_families(min_cluster_size=2, sample_size=7)
    assert gen.generation_diagnostics["tickets_muestreados"] == 7
    assert gen.generation_diagnostics["min_cluster_size"] == 2
    assert gen.generation_diagnostics["sample_size_applied"] is True


def test_metadata_keyword_clusters_no_embeddings(monkeypatch):
    from pi_core.agents.kedb_generator import agent as kedb_mod

    fake = FakeCollection(40)

    class FakeStore:
        def create(self, articulo):
            return articulo

    monkeypatch.setattr(kedb_mod, "get_tickets_collection", lambda settings=None: fake)
    monkeypatch.setattr(kedb_mod, "KedbStore", lambda settings=None: FakeStore())
    monkeypatch.setattr(kedb_mod, "get_chat_model", lambda settings=None: object())

    gen = kedb_mod.KedbGeneratorAgent()
    clusters = gen._metadata_keyword_clusters(min_size=5)
    keys = {c.get("keyword") for c in clusters}
    assert "kyocera" in keys
    assert "vpn" in keys or "globalprotect" in keys
