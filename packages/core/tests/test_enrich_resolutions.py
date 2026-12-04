"""Indexación sin plantillas (ADR-0012) y obsolescencia de enrich_resolution."""

import pytest

from pi_core.enrich.reindex import SOLUCION_META_MAX, construir_registro_ticket
from pi_core.fixtures.kyocera_demo import DEMO_ARTICLE_TEMPLATE, build_demo_articulo


def _registro(solucion, min_chars=80):
    return construir_registro_ticket(
        ticket_id="96044",
        titulo="Configuración de impresora Kyocera 7003",
        solucion=solucion,
        categoria="Impresora Multifuncional",
        split="train",
        min_solucion_chars=min_chars,
    )


def test_indexacion_usa_titulo_mas_solucion_original_sin_plantillas():
    original = "Se configuró impresora predeterminada."
    doc, meta = _registro(original)

    assert doc == f"Configuración de impresora Kyocera 7003\n{original}"
    assert meta["solucion"] == original
    assert "Procedimiento aplicado" not in doc
    assert "enriched" not in meta and "enrich_domain" not in meta


def test_metadata_solucion_len_y_solucion_rica_con_umbral_80():
    _, corta = _registro("x" * 79)
    _, justa = _registro("x" * 80)

    assert corta["solucion_len"] == 79 and corta["solucion_rica"] is False
    assert justa["solucion_len"] == 80 and justa["solucion_rica"] is True


def test_umbral_de_solucion_rica_es_configurable():
    _, meta = _registro("x" * 79, min_chars=50)
    assert meta["solucion_rica"] is True


def test_solucion_len_mide_la_original_aunque_el_metadata_se_trunque():
    larga = "y" * (SOLUCION_META_MAX + 500)
    _, meta = _registro(larga)
    assert meta["solucion_len"] == len(larga)
    assert len(meta["solucion"]) == SOLUCION_META_MAX


def test_solucion_vacia_no_es_rica():
    doc, meta = _registro(None)
    assert meta["solucion_len"] == 0 and meta["solucion_rica"] is False
    assert doc == "Configuración de impresora Kyocera 7003"


def test_pipeline_indexa_original_y_marca_calidad(monkeypatch, tmp_path):
    from pi_core.config import Settings
    from pi_core.schemas import Ticket
    from pi_pipeline.ingest import pipeline as mod

    class _Col:
        def __init__(self):
            self.calls = []

        def upsert(self, **kw):
            self.calls.append(kw)

    class _Emb:
        def embed_batch(self, texts, cache_keys=None):
            return [[0.0, 1.0] for _ in texts]

    col = _Col()
    monkeypatch.setattr(mod, "get_tickets_collection", lambda s: col)
    pipe = object.__new__(mod.IngestionPipeline)
    pipe.settings = Settings(data_processed_path=str(tmp_path))
    pipe.embedder = _Emb()
    pipe.output_dir = tmp_path

    def _t(i, titulo, sol):
        return Ticket(
            ticket_id=i, titulo_anon=titulo, solucion_anon=sol, tiene_solucion=len(sol) > 10,
            longitud_solucion=len(sol), estado="cerrado", split="train",
        )

    largo = "Se reinstaló el driver y se validó la impresión con una hoja de prueba real en la sede."
    pipe.run_embeddings([_t("1", "Kyocera 7003 no imprime", "Se atendió el caso"), _t("2", "VPN", largo), _t("3", "Sin sol", "")])

    kw = col.calls[0]
    assert kw["ids"] == ["1", "2"]  # sin solución no se indexa; Kyocera ya no es excepción
    assert kw["documents"][0] == "Kyocera 7003 no imprime\nSe atendió el caso"
    assert kw["documents"][1] == f"VPN\n{largo}"
    assert [m["solucion_rica"] for m in kw["metadatas"]] == [False, True]


def test_enrich_resolution_obsoleto_emite_deprecation_warning():
    from pi_core.enrich.resolutions import enrich_resolution

    with pytest.warns(DeprecationWarning):
        enrich_resolution(titulo="Kyocera 7003", solucion="ok", ticket_id="1")


def test_demo_article_template_is_operational():
    sol = DEMO_ARTICLE_TEMPLATE["solucion"]
    assert len(sol) > 400
    art = build_demo_articulo(ticket_ids=["1", "2"], articulo_id="KEDB-ENRICH")
    assert len(art.solucion) > 400
