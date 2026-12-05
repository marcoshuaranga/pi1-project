"""HTTP contract coverage for validated KEDB search."""

from pi_core.agents.rag.agent import RAGAgent
from pi_core.schemas import SolucionSugerida


class FakeRag:
    def search_kedb(self, query: str):
        assert query == "vpn"
        return [
            SolucionSugerida(
                articulo_o_ticket_id="KEDB-SEARCH-001",
                score=0.94,
                tipo="kedb",
                titulo="Acceso VPN",
                solucion="Validar la configuración del cliente",
            )
        ]


def test_kedb_search_returns_relevance_and_source_context(api_client, monkeypatch):
    monkeypatch.setattr("pi_api.routers.kedb.get_rag", lambda: FakeRag())

    response = api_client.get("/kedb/buscar", params={"q": "vpn"})

    assert response.status_code == 200
    assert response.json() == {
        "query": "vpn",
        "results": [
            {
                "articulo_o_ticket_id": "KEDB-SEARCH-001",
                "score": 0.94,
                "tipo": "kedb",
                "titulo": "Acceso VPN",
                "solucion": "Validar la configuración del cliente",
            }
        ],
    }


def test_kedb_search_requires_meaningful_query(api_client):
    response = api_client.get("/kedb/buscar", params={"q": "x"})

    assert response.status_code == 422


class _FakeEmbedder:
    def embed_text(self, text: str, cache_key: str) -> list[float]:
        return [1.0, 0.0]


class _KedbCollection:
    """Colección KEDB de Chroma simulada: devuelve las distancias en el orden dado."""

    def __init__(self, distancias: dict[str, float]):
        self.distancias = distancias

    def query(self, **kwargs):
        ids = list(self.distancias)
        return {
            "ids": [ids],
            "distances": [[self.distancias[i] for i in ids]],
            "metadatas": [
                [
                    {"titulo": f"Artículo {i}", "solucion": f"Solución {i}", "estado": "validado"}
                    for i in ids
                ]
            ],
        }


def _rag_real(distancias: dict[str, float]) -> RAGAgent:
    """RAGAgent real (con su RAGRetriever) sobre una colección simulada."""
    agent = object.__new__(RAGAgent)
    agent.embedder = _FakeEmbedder()
    agent.tickets = _KedbCollection({})
    agent.kedb = _KedbCollection(distancias)
    agent.top_k = 5
    return agent


def test_hu16_ca1_resultados_ordenados_por_similitud_descendente(api_client, monkeypatch):
    rag = _rag_real({"KEDB-MEDIA": 0.3, "KEDB-ALTA": 0.1, "KEDB-BAJA": 0.7})
    monkeypatch.setattr("pi_api.routers.kedb.get_rag", lambda: rag)

    response = api_client.get("/kedb/buscar", params={"q": "vpn"})

    assert response.status_code == 200
    results = response.json()["results"]
    assert [r["articulo_o_ticket_id"] for r in results] == ["KEDB-ALTA", "KEDB-MEDIA", "KEDB-BAJA"]
    scores = [r["score"] for r in results]
    assert scores == sorted(scores, reverse=True)


def test_hu16_ca2_sin_resultados_devuelve_lista_vacia(api_client, monkeypatch):
    """Sin artículos validados la API responde 200 con `results: []`; la UI muestra
    «No se encontraron resultados» cuando la lista llega vacía."""
    monkeypatch.setattr("pi_api.routers.kedb.get_rag", lambda: _rag_real({}))

    response = api_client.get("/kedb/buscar", params={"q": "impresora"})

    assert response.status_code == 200
    assert response.json() == {"query": "impresora", "results": []}


def test_hu07_ca2_similitud_cercana_a_cero_sin_valores_fuera_de_rango(api_client, monkeypatch):
    rag = _rag_real({"KEDB-CASI-CERO": 0.996, "KEDB-OPUESTO": 1.4})
    monkeypatch.setattr("pi_api.routers.kedb.get_rag", lambda: rag)

    response = api_client.get("/kedb/buscar", params={"q": "vpn"})

    scores = {r["articulo_o_ticket_id"]: r["score"] for r in response.json()["results"]}
    assert scores == {"KEDB-CASI-CERO": 0.004, "KEDB-OPUESTO": 0.0}


def test_hu16_fallo_del_almacen_no_se_disfraza_de_sin_resultados(api_client, monkeypatch):
    rag = _rag_real({})

    def caido(**kwargs):
        raise RuntimeError("chroma caído")

    rag.kedb.query = caido
    monkeypatch.setattr("pi_api.routers.kedb.get_rag", lambda: rag)

    response = api_client.get("/kedb/buscar", params={"q": "vpn"})

    assert response.status_code == 503
