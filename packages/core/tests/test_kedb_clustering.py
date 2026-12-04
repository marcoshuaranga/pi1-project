"""Unit tests for KEDB clustering without bulk Chroma embedding dumps."""

from __future__ import annotations

import json
import math
from datetime import UTC, datetime, timedelta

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
    monkeypatch, tmp_path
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

    processed = tmp_path / "processed"
    processed.mkdir()
    tickets = [
        {
            "ticket_id": ticket_id,
            "titulo_anon": meta["titulo"],
            "fecha_apertura": (
                datetime(2024, 1, 1, tzinfo=UTC) + timedelta(days=index)
            ).isoformat(),
        }
        for index, (ticket_id, meta) in enumerate(zip(fake.ids, fake.metas, strict=True))
    ]
    (processed / "tickets_all.json").write_text(json.dumps(tickets), encoding="utf-8")
    settings = kedb_mod.Settings(
        kedb_cluster_fetch_batch=16,
        kedb_cluster_min_size=5,
        kedb_generation_sample_size=0,
        kedb_clustering_method="exact",
        data_processed_path=str(processed),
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


def test_semantic_grouping_uses_simulated_embeddings_and_cache(monkeypatch, tmp_path):
    from pi_core.agents.kedb_generator import agent as kedb_mod

    fake = FakeCollection(9)
    title_vectors = {
        "familia alfa": [1.0, 0.0],
        "familia beta": [math.cos(0.1), math.sin(0.1)],
        "otro problema": [0.0, 1.0],
    }
    for index, meta in enumerate(fake.metas):
        title = ("familia alfa", "familia beta", "otro problema")[index // 3]
        meta["titulo"] = title
        category_sets = (
            ["Accesos", "Accesos", "Correo"],
            ["Correo", "Correo", "Otros"],
            ["Sistemas", "Sistemas", "Sistemas"],
        )
        meta["categoria"] = category_sets[index // 3][index % 3]

    processed = tmp_path / "processed"
    processed.mkdir()
    tickets = [
        {
            "ticket_id": ticket_id,
            "titulo_anon": meta["titulo"],
            "fecha_apertura": (
                datetime(2024, 1, 1, tzinfo=UTC) + timedelta(days=index)
            ).isoformat(),
        }
        for index, (ticket_id, meta) in enumerate(zip(fake.ids, fake.metas, strict=True))
    ]
    (processed / "tickets_all.json").write_text(json.dumps(tickets), encoding="utf-8")

    class FakeStore:
        def create(self, articulo):
            return articulo

    class FakeBackend:
        model_name = "simulated-embedding-model"
        dimension = 2

        def __init__(self):
            self.usage_stats = {"calls": 0, "input_texts": 0, "tokens": 0}
            self.embedded_titles = []

        def embed_batch(self, texts):
            self.embedded_titles.extend(texts)
            self.usage_stats["calls"] += 1
            self.usage_stats["input_texts"] += len(texts)
            return [title_vectors[title] for title in texts]

    backend = FakeBackend()
    monkeypatch.setattr(kedb_mod, "get_tickets_collection", lambda settings=None: fake)
    monkeypatch.setattr(kedb_mod, "KedbStore", lambda settings=None: FakeStore())
    monkeypatch.setattr(kedb_mod, "get_chat_model", lambda settings=None: object())
    monkeypatch.setattr(kedb_mod, "get_embedding_backend", lambda settings=None: backend)

    settings = kedb_mod.Settings(
        kedb_cluster_fetch_batch=16,
        kedb_cluster_min_size=2,
        kedb_clustering_method="semantic",
        kedb_semantic_distance_threshold=0.3,
        data_processed_path=str(processed),
    )
    gen = kedb_mod.KedbGeneratorAgent(settings)
    clusters = gen.cluster_title_families()

    assert len(clusters) == 2
    family = next(cluster for cluster in clusters if cluster["size"] == 6)
    assert family["titulos_normalizados"] == ["familia alfa", "familia beta"]
    assert family["categoria"] == "Correo"
    assert family["categoria_mayoritaria_pct"] == 50
    assert family["recurrentes_cubiertos"] == 4
    assert family["coherencia_marcada"] is True
    assert family["motivos_coherencia"] == ["categoria_mayoritaria_menor_60_pct"]
    assert gen.embedding_usage_stats["cache_misses"] == 3
    representatives = gen._representative_tickets(family)
    assert {
        kedb_mod.normalize_ticket_title(ticket["titulo"]) for ticket in representatives[:2]
    } == {"familia alfa", "familia beta"}

    gen.cluster_title_families()
    assert backend.embedded_titles == ["familia alfa", "familia beta", "otro problema"]
    assert gen.embedding_usage_stats["cache_hits"] == 3
    assert gen.embedding_usage_stats["cache_misses"] == 0
    assert gen.embedding_usage_stats["calls"] == 0


def test_average_linkage_threshold_and_non_chaining():
    from pi_core.agents.kedb_generator.agent import _agglomerative_title_labels

    vectors_at_075 = np.asarray([[1.0, 0.0], [0.75, math.sqrt(1 - 0.75**2)]], dtype=np.float32)
    labels_at_075 = _agglomerative_title_labels(
        vectors_at_075,
        linkage="average",
        distance_threshold=0.3,
    )
    assert labels_at_075[0] == labels_at_075[1]

    vectors_at_069 = np.asarray([[1.0, 0.0], [0.69, math.sqrt(1 - 0.69**2)]], dtype=np.float32)
    labels_at_069 = _agglomerative_title_labels(
        vectors_at_069,
        linkage="average",
        distance_threshold=0.3,
    )
    assert labels_at_069[0] != labels_at_069[1]

    angles = np.radians([0.0, 15.0, 40.0])
    chain_vectors = np.column_stack((np.cos(angles), np.sin(angles))).astype(np.float32)
    chain_labels = _agglomerative_title_labels(
        chain_vectors,
        linkage="average",
        distance_threshold=0.1,
    )
    assert chain_labels[0] == chain_labels[1]
    assert chain_labels[2] != chain_labels[0]


def test_semantic_diagnostics_mark_large_and_category_mixed_families(monkeypatch, tmp_path):
    from pi_core.agents.kedb_generator import agent as kedb_mod

    fake = FakeCollection(31)
    processed = tmp_path / "processed"
    processed.mkdir()
    tickets = []
    for index, (ticket_id, meta) in enumerate(zip(fake.ids, fake.metas, strict=True)):
        meta["titulo"] = f"Incidencia equivalente {index:02}"
        meta["categoria"] = ("A", "B", "C")[index % 3]
        tickets.append(
            {
                "ticket_id": ticket_id,
                "titulo_anon": meta["titulo"],
                "fecha_apertura": (
                    datetime(2024, 1, 1, tzinfo=UTC) + timedelta(days=index)
                ).isoformat(),
            }
        )
    (processed / "tickets_all.json").write_text(json.dumps(tickets), encoding="utf-8")

    class FakeStore:
        def create(self, articulo):
            return articulo

    class FakeBackend:
        model_name = "simulated"
        dimension = 2
        usage_stats = {"calls": 0, "input_texts": 0, "tokens": 0}

        def embed_batch(self, texts):
            self.usage_stats["calls"] += 1
            self.usage_stats["input_texts"] += len(texts)
            return [[1.0, 0.0] for _ in texts]

    settings = kedb_mod.Settings(
        kedb_cluster_fetch_batch=16,
        kedb_cluster_min_size=5,
        data_processed_path=str(processed),
    )
    monkeypatch.setattr(kedb_mod, "get_tickets_collection", lambda settings=None: fake)
    monkeypatch.setattr(kedb_mod, "KedbStore", lambda settings=None: FakeStore())
    monkeypatch.setattr(kedb_mod, "get_chat_model", lambda settings=None: object())
    monkeypatch.setattr(kedb_mod, "get_embedding_backend", lambda settings=None: FakeBackend())

    generator = kedb_mod.KedbGeneratorAgent(settings)
    clusters = generator.cluster_title_families()

    assert len(clusters) == 1
    assert clusters[0]["titulos_distintos"] == 31
    assert clusters[0]["coherencia_marcada"] is True
    assert set(clusters[0]["motivos_coherencia"]) == {
        "categoria_mayoritaria_menor_60_pct",
        "mas_de_30_titulos_distintos",
    }
    assert generator.generation_diagnostics["coherence_marked_count"] == 1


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


def _synthesis_agent(monkeypatch, tmp_path, responses):
    from pi_core.agents.kedb_generator import agent as kedb_mod

    created = []

    class FakeStore:
        def create(self, articulo):
            created.append(articulo)
            return articulo

    class FakeResponse:
        def __init__(self, content):
            self.content = content
            self.usage_metadata = {"input_tokens": 10, "output_tokens": 5}
            self.response_metadata = {"model_name": "test-model"}

    class FakeLLM:
        def __init__(self):
            self.calls = 0

        def invoke(self, prompt):
            reply = responses[min(self.calls, len(responses) - 1)]
            self.calls += 1
            return FakeResponse(reply)

    llm = FakeLLM()
    monkeypatch.setattr(kedb_mod, "get_tickets_collection", lambda settings=None: FakeCollection(6))
    monkeypatch.setattr(kedb_mod, "KedbStore", lambda settings=None: FakeStore())
    monkeypatch.setattr(kedb_mod, "get_chat_model", lambda settings=None: llm)
    settings = kedb_mod.Settings(data_processed_path=str(tmp_path))
    agent = kedb_mod.KedbGeneratorAgent(settings)
    cluster = {
        "cluster_id": 0,
        "tickets": [
            {"ticket_id": f"T{i}", "titulo": "correo no llega", "categoria": "Correo"}
            for i in range(5)
        ],
        "titulo_normalizado": "correo no llega",
        "size": 5,
        "recurrentes_cubiertos": 5,
    }
    return agent, cluster, llm, created


def test_synthesis_converts_list_fields_to_bullet_text(monkeypatch, tmp_path):
    reply = (
        '{"titulo":"Falla","sintoma":["No llega","Rebota"],"causa":"X",'
        '"solucion":["Paso 1","Paso 2"],"aplicable_a":["Lima","Callao"]}'
    )
    agent, cluster, llm, created = _synthesis_agent(monkeypatch, tmp_path, [reply])

    article = agent.synthesize_article(cluster)

    assert article.sintoma == "- No llega\n- Rebota"
    assert article.solucion == "- Paso 1\n- Paso 2"
    assert article.aplicable_a == "- Lima\n- Callao"
    assert llm.calls == 1
    assert agent.synthesis_stats["retries_used"] == 0
    assert article.estado.value == "borrador"
    assert len(created) == 1


def test_synthesis_retries_invalid_json_then_succeeds(monkeypatch, tmp_path):
    good = '{"titulo":"Falla","sintoma":"a","causa":"b","solucion":"c","aplicable_a":"d"}'
    agent, cluster, llm, created = _synthesis_agent(monkeypatch, tmp_path, ["no es json", good])

    article = agent.synthesize_article(cluster)

    assert article.titulo == "Falla"
    assert llm.calls == 2
    assert agent.synthesis_stats["retries_used"] == 1
    assert agent.usage_stats["llm_calls"] == 2
    assert len(created) == 1


def test_family_skipped_after_retries_is_recorded_with_reason(monkeypatch, tmp_path):
    agent, cluster, llm, created = _synthesis_agent(monkeypatch, tmp_path, ["no es json"])
    agent.cluster_title_families = lambda: [cluster]

    articles = agent.generate_all(max_articles=5)

    assert articles == []
    assert created == []
    assert llm.calls == 3  # 1 intento + 2 reintentos
    assert agent.synthesis_stats["retries_used"] == 2
    skipped = agent.generation_diagnostics["familias_saltadas"]
    assert len(skipped) == 1
    assert skipped[0]["family_title"] == "correo no llega"
    assert skipped[0]["reason"]
    progress = json.loads((tmp_path / "kedb_generation_progress.json").read_text("utf-8"))
    assert progress["finished"] is True
    assert progress["usage"]["llm_calls"] == 3
    assert progress["usage"]["input_tokens"] == 30
