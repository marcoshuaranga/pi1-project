"""RAG retrieval seam tests."""

from pi_core.agents.rag.agent import RAGAgent
from pi_core.schemas import SolucionSugerida
from pi_core.services.rag_retriever import RAGRetriever
from pi_core.storage.vector_db.search import search_validated_kedb


def _results(*ids: str, estado: str = "validado") -> dict:
    return {
        "ids": [list(ids)],
        "distances": [[0.1] * len(ids)],
        "metadatas": [
            [
                {"titulo": f"Título {item}", "solucion": "Solución", "estado": estado}
                for item in ids
            ]
        ],
    }


class FakeEmbedder:
    def embed_text(self, text: str, cache_key: str) -> list[float]:
        return [1.0, 0.0]


class FakeCollection:
    def __init__(self, raises: Exception | None = None):
        self.calls = []
        self._raises = raises

    def query(self, **kwargs):
        self.calls.append(kwargs)
        if self._raises is not None:
            raise self._raises
        if "where" in kwargs:
            raise ValueError("where unsupported")
        return _results("article-1")

    def upsert(self, **kwargs):
        self.calls.append(kwargs)


def _agent(tickets: FakeCollection, kedb: FakeCollection, top_k: int = 5) -> RAGAgent:
    agent = object.__new__(RAGAgent)
    agent.embedder = FakeEmbedder()
    agent.tickets = tickets
    agent.kedb = kedb
    agent.top_k = top_k
    return agent


def test_search_kedb_uses_call_limit_without_mutating_agent_limit():
    kedb = FakeCollection()
    agent = _agent(FakeCollection(), kedb, top_k=5)

    results = agent.search_kedb("printer", top_k=10)

    assert isinstance(results[0], SolucionSugerida)
    assert agent.top_k == 5
    assert kedb.calls == [
        {"query_embeddings": [[1.0, 0.0]], "n_results": 10, "where": {"estado": "validado"}},
        {"query_embeddings": [[1.0, 0.0]], "n_results": 20},
    ]


def test_retrieve_uses_validated_kedb_search_limit():
    tickets = FakeCollection()
    kedb = FakeCollection()
    agent = _agent(tickets, kedb, top_k=5)

    agent.retrieve("printer")

    # Sobre-pide vecinos (top_k * 40) porque se deduplica por texto de solución.
    # Solo tickets de solución rica (ADR-0012); el filtro vive en la consulta, no en la colección.
    assert tickets.calls[0] == {
        "query_embeddings": [[1.0, 0.0]],
        "n_results": 200,
        "where": {"solucion_rica": True},
    }
    # search_validated_kedb always probes with the filter first, then retries
    # unfiltered once Chroma rejects it (FakeCollection.query raises on "where").
    assert len(kedb.calls) == 2
    assert kedb.calls[0]["where"] == {"estado": "validado"}
    assert "where" not in kedb.calls[1]


def test_retrieve_degrades_when_tickets_collection_fails():
    """The except-and-log path in RAGAgent.retrieve — previously unreachable
    because the old FakeSearch double could never raise."""
    tickets = FakeCollection(raises=RuntimeError("chroma down"))
    kedb = FakeCollection()
    agent = _agent(tickets, kedb, top_k=5)

    soluciones = agent.retrieve("printer")

    assert all(s.tipo == "kedb" for s in soluciones)


def test_retrieve_degrades_when_kedb_collection_fails():
    tickets = FakeCollection()
    kedb = FakeCollection(raises=RuntimeError("chroma down"))
    agent = _agent(tickets, kedb, top_k=5)

    soluciones = agent.retrieve("printer")

    assert all(s.tipo == "ticket" for s in soluciones)


def test_search_validated_kedb_falls_back_when_filter_is_unsupported():
    kedb = FakeCollection()

    result = search_validated_kedb(kedb, [1.0, 0.0], n_results=3)

    assert result == _results("article-1")
    assert len(kedb.calls) == 2
    assert kedb.calls[0]["where"] == {"estado": "validado"}
    assert "where" not in kedb.calls[1]


def test_search_kedb_applies_validation_filter():
    kedb = FakeCollection()
    agent = _agent(FakeCollection(), kedb)

    agent.search_kedb("printer", top_k=3)

    assert len(kedb.calls) == 2
    assert kedb.calls[0]["where"] == {"estado": "validado"}
    assert "where" not in kedb.calls[1]


def test_search_validated_kedb_filters_drafts_on_fallback():
    class MixedFallbackCollection(FakeCollection):
        def query(self, **kwargs):
            self.calls.append(kwargs)
            if "where" in kwargs:
                raise ValueError("where unsupported")
            return {
                "ids": [["draft", "validated"]],
                "distances": [[0.1, 0.2]],
                "metadatas": [[
                    {"estado": "borrador"},
                    {"estado": "validado"},
                ]],
            }

    kedb = MixedFallbackCollection()
    result = search_validated_kedb(kedb, [1.0, 0.0], n_results=3)

    assert result["ids"] == [["validated"]]
    assert result["metadatas"] == [[{"estado": "validado"}]]


def _empty_results() -> dict:
    return {"ids": [[]], "distances": [[]], "metadatas": [[]]}


class EmptyCollection(FakeCollection):
    def query(self, **kwargs):
        self.calls.append(kwargs)
        return _empty_results()


def test_retrieve_returns_empty_list_when_nothing_matches():
    agent = _agent(EmptyCollection(), EmptyCollection(), top_k=5)

    assert agent.retrieve("consulta sin antecedentes") == []


def test_retrieve_hides_total_vector_store_failure_as_empty_result():
    """Known limitation (spec: Known Limitations): when both collections fail, the
    agent logs and returns [], which callers cannot tell apart from a no-hit.
    Update this test when failures are surfaced to the caller."""
    agent = _agent(
        FakeCollection(raises=RuntimeError("chroma down")),
        FakeCollection(raises=RuntimeError("chroma down")),
        top_k=5,
    )

    assert agent.retrieve("printer") == []


def _tickets_con(*items: tuple[str, float, str], titulos: dict[str, str] | None = None) -> "FakeCollection":
    """items: (id, distancia, solucion). Como Chroma, aplica el filtro `where` sobre el metadata."""
    titulos = titulos or {}

    class _Tickets(FakeCollection):
        def query(self, **kwargs):
            self.calls.append(kwargs)
            filas = [
                (i, d, {"titulo": titulos.get(i, f"T {i}"), "solucion": s, "categoria": "C",
                        "solucion_len": len(s), "solucion_rica": len(s) >= 80 or s.startswith("RICA")})
                for i, d, s in items
            ]
            if kwargs.get("where") == {"solucion_rica": True}:
                filas = [f for f in filas if f[2]["solucion_rica"]]
            return {
                "ids": [[f[0] for f in filas]],
                "distances": [[f[1] for f in filas]],
                "metadatas": [[f[2] for f in filas]],
            }

    return _Tickets()


def test_retrieve_deduplica_por_texto_de_solucion_y_conserva_el_mejor_score():
    tickets = _tickets_con(
        ("t1", 0.10, "RICA Reiniciar el servicio"),
        ("t2", 0.12, "  rica reiniciar   EL servicio "),  # mismo texto normalizado -> duplicado de t1
        ("t3", 0.20, "RICA Reinstalar el driver"),
    )
    agent = _agent(tickets, FakeCollection(raises=ValueError("sin kedb")), top_k=5)

    ids = [s.articulo_o_ticket_id for s in agent.retrieve("impresora")]

    assert ids == ["t1", "t3"]


def test_retrieve_solo_sugiere_tickets_de_solucion_rica():
    tickets = _tickets_con(
        ("pobre", 0.01, "Se atendió el caso"),  # < 80 caracteres: no se sugiere
        ("vacia", 0.02, ""),
        ("rica", 0.30, "RICA Reinstalar el driver y validar con hoja de prueba"),
    )
    agent = _agent(tickets, FakeCollection(raises=ValueError("sin kedb")), top_k=5)

    assert [s.articulo_o_ticket_id for s in agent.retrieve("x")] == ["rica"]
    assert tickets.calls[0]["where"] == {"solucion_rica": True}


def test_retrieve_filtra_solucion_rica_localmente_si_el_almacen_no_soporta_where():
    class _SinWhere(FakeCollection):
        def query(self, **kwargs):
            self.calls.append(kwargs)
            if "where" in kwargs:
                raise ValueError("where unsupported")
            return {
                "ids": [["pobre", "rica"]],
                "distances": [[0.1, 0.2]],
                "metadatas": [[
                    {"titulo": "a", "solucion": "ok", "solucion_rica": False},
                    {"titulo": "b", "solucion": "x" * 90, "solucion_rica": True},
                ]],
            }

    agent = _agent(_SinWhere(), FakeCollection(raises=ValueError("sin kedb")), top_k=5)

    assert [s.articulo_o_ticket_id for s in agent.retrieve("x")] == ["rica"]


def _kedb_con(*items: tuple[str, float]) -> "FakeCollection":
    """items: (id, distancia) de artículos validados."""

    class _Kedb(FakeCollection):
        def query(self, **kwargs):
            self.calls.append(kwargs)
            return {
                "ids": [[i for i, _ in items]],
                "distances": [[d for _, d in items]],
                "metadatas": [[
                    {"titulo": f"KEDB {i}", "solucion": f"Procedimiento validado {i}", "estado": "validado"}
                    for i, _ in items
                ]],
            }

    return _Kedb()


def test_retrieve_pone_primero_los_articulos_kedb_que_superan_el_umbral():
    # El ticket tiene mejor score que el artículo, pero el KEDB validado va primero.
    tickets = _tickets_con(("t1", 0.01, "RICA solución histórica 1"), ("t2", 0.05, "RICA solución histórica 2"))
    kedb = _kedb_con(("a1", 0.10), ("a2", 0.12))  # score 0.90 y 0.88 >= 0.85
    agent = _agent(tickets, kedb, top_k=5)

    resultado = agent.retrieve("x")

    assert [(s.tipo, s.articulo_o_ticket_id) for s in resultado] == [
        ("kedb", "a1"), ("kedb", "a2"), ("ticket", "t1"), ("ticket", "t2"),
    ]


def test_retrieve_descarta_articulos_kedb_bajo_el_umbral_y_completa_con_tickets():
    tickets = _tickets_con(("t1", 0.30, "RICA solución histórica 1"))
    kedb = _kedb_con(("a1", 0.10), ("debil", 0.40))  # 0.90 pasa; 0.60 no
    agent = _agent(tickets, kedb, top_k=5)

    assert [s.articulo_o_ticket_id for s in agent.retrieve("x")] == ["a1", "t1"]


def test_retrieve_el_umbral_kedb_es_configurable_y_el_top_k_se_respeta():
    tickets = _tickets_con(*[(f"t{i}", 0.2 + 0.01 * i, f"RICA solución {i}") for i in range(5)])
    kedb = _kedb_con(("a1", 0.30), ("a2", 0.35))
    retriever = RAGRetriever(FakeEmbedder(), tickets, kedb, top_k=3, umbral_kedb=0.6)

    assert [s.articulo_o_ticket_id for s in retriever.retrieve("x")] == ["a1", "a2", "t0"]


def test_retrieve_excluye_la_copia_del_ticket_consultado():
    """GLPI duplica tickets con otro ID y el sufijo «(copia N)»: no es una sugerencia útil."""
    solucion = "RICA Se atendió el caso de acuerdo a lo solicitado, con validación del usuario"
    tickets = _tickets_con(
        ("68893", 0.10, solucion),  # misma solución y título base -> copia del consultado
        ("otro", 0.20, "RICA Otra solución distinta para el mismo título del problema"),
        titulos={"68893": "Nómina de Conductores - No puede ingresar (copia 8)", "otro": "Nómina de Conductores - No puede ingresar"},
    )
    agent = _agent(tickets, FakeCollection(raises=ValueError("sin kedb")), top_k=5)

    ids = [
        s.articulo_o_ticket_id
        for s in agent.retrieve(
            "Nómina de Conductores - No puede ingresar", excluir_ids={"68885"}, solucion_origen=solucion
        )
    ]

    assert ids == ["otro"]


def test_retrieve_conserva_ticket_con_mismo_titulo_y_otra_solucion():
    # Recurrencia legítima: mismo título pero solución distinta -> sí es una sugerencia.
    tickets = _tickets_con(
        ("t1", 0.10, "RICA Solución distinta de otro ticket recurrente con el mismo título"),
        titulos={"t1": "VPN no conecta (copia 3)"},
    )
    agent = _agent(tickets, FakeCollection(raises=ValueError("sin kedb")), top_k=5)

    ids = [s.articulo_o_ticket_id for s in agent.retrieve("VPN no conecta", solucion_origen="RICA Otra")]

    assert ids == ["t1"]


def test_retrieve_sin_solucion_origen_no_excluye_copias():
    tickets = _tickets_con(
        ("t1", 0.10, "RICA misma solución"), titulos={"t1": "VPN (copia 3)"},
    )
    agent = _agent(tickets, FakeCollection(raises=ValueError("sin kedb")), top_k=5)

    assert [s.articulo_o_ticket_id for s in agent.retrieve("VPN")] == ["t1"]


def test_retrieve_excluir_ids_actua_antes_de_deduplicar():
    # t1 (el propio ticket) tiene la misma solución que t2: al excluir a t1, t2 debe sobrevivir.
    tickets = _tickets_con(("t1", 0.0, "RICA Misma solución"), ("t2", 0.1, "RICA Misma solución"), ("t3", 0.3, "RICA Otra"))
    agent = _agent(tickets, FakeCollection(raises=ValueError("sin kedb")), top_k=5)

    ids = [s.articulo_o_ticket_id for s in agent.retrieve("x", excluir_ids={"t1"})]

    assert ids == ["t2", "t3"]
    assert agent.top_k == 5


def test_retrieve_respeta_top_k_con_soluciones_distintas():
    tickets = _tickets_con(*[(f"t{i}", 0.01 * i, f"RICA solución {i}") for i in range(10)])
    agent = _agent(tickets, FakeCollection(raises=ValueError("sin kedb")), top_k=3)

    assert [s.articulo_o_ticket_id for s in agent.retrieve("x")] == ["t0", "t1", "t2"]


class _KedbConDistancias:
    """Colección KEDB que devuelve las distancias dadas, en el orden dado (sin ordenar)."""

    def __init__(self, distancias: dict[str, float]):
        self.distancias = distancias

    def query(self, **kwargs):
        ids = list(self.distancias)
        return {
            "ids": [ids],
            "distances": [[self.distancias[i] for i in ids]],
            "metadatas": [[{"titulo": f"Título {i}", "solucion": f"Sol {i}"} for i in ids]],
        }


def test_hu16_search_kedb_ordena_por_similitud_descendente():
    kedb = _KedbConDistancias({"media": 0.4, "alta": 0.05, "baja": 0.9})
    agent = _agent(FakeCollection(), kedb)

    results = agent.search_kedb("vpn")

    assert [r.articulo_o_ticket_id for r in results] == ["alta", "media", "baja"]
    assert [r.score for r in results] == [0.95, 0.6, 0.1]


def test_hu07_similitud_cercana_a_cero_se_acota_a_rango_presentable():
    # Distancia coseno en [0, 2]: más allá de 1 la similitud sería negativa («-30 %»).
    kedb = _KedbConDistancias({"casi-cero": 0.999, "cero": 1.0, "opuesto": 1.3})
    agent = _agent(FakeCollection(), kedb)

    scores = {r.articulo_o_ticket_id: r.score for r in agent.search_kedb("vpn")}

    assert scores == {"casi-cero": 0.001, "cero": 0.0, "opuesto": 0.0}
