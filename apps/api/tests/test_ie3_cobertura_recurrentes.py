"""IE3 dashboard contract over the processed-ticket universe."""

import json
from datetime import datetime

import pytest

from pi_core.config import Settings
from pi_core.schemas import KedbArticulo, KedbEstado


@pytest.fixture
def universo_ie3(api_client, monkeypatch, store_aislado, tmp_path):
    tickets = [
        {
            "ticket_id": "T1",
            "fecha_apertura": "2026-01-01T08:00:00",
            "titulo_anon": "  CÓRREO   SINCRONIZADO ",
        },
        {
            "ticket_id": "T2",
            "fecha_apertura": "2026-01-02T08:00:00",
            "titulo_anon": "correo sincronizado",
        },
        {
            "ticket_id": "T3",
            "fecha_apertura": "2026-01-01T09:00:00",
            "titulo_anon": "Impresora atascada",
        },
        {
            "ticket_id": "T4",
            "fecha_apertura": "2026-01-02T09:00:00",
            "titulo_anon": "IMPRESORA   ATASCADA",
        },
        {
            "ticket_id": "T5",
            "fecha_apertura": "2026-01-01T10:00:00",
            "titulo_anon": "VPN",
        },
        {
            "ticket_id": "T6",
            "fecha_apertura": "2026-01-03T10:00:00",
            "titulo_anon": " vpn ",
        },
    ]
    (tmp_path / "tickets_all.json").write_text(json.dumps(tickets), encoding="utf-8")
    monkeypatch.setattr("pi_api.routers.metrics.get_settings", lambda: Settings(data_processed_path=str(tmp_path)))
    monkeypatch.setattr("pi_api.routers.metrics.get_store", lambda: store_aislado)

    def crear_articulo(articulo_id: str, estado: KedbEstado, fuente: list[str]) -> None:
        store_aislado.create(
            KedbArticulo(
                articulo_id=articulo_id,
                titulo=f"Artículo {articulo_id}",
                categoria="General",
                sintoma="s",
                causa="c",
                solucion="x",
                tickets_fuente=fuente,
                fecha_generacion=datetime.fromisoformat("2026-01-04T10:00:00"),
                estado=estado,
            )
        )

    return api_client, crear_articulo


def test_ie3_counts_recurrent_titles_and_reports_draft_informative_value(universo_ie3):
    client, crear_articulo = universo_ie3
    crear_articulo("K1", KedbEstado.VALIDADO, ["T1", "T3"])
    crear_articulo("K2", KedbEstado.BORRADOR, ["T5"])

    response = client.get("/metrics/dashboard")

    assert response.status_code == 200
    ie3 = response.json()["ie3_cobertura_recurrentes"]
    assert ie3["numerador"] == 2
    assert ie3["denominador"] == 3
    assert ie3["valor"] == pytest.approx(2 / 3)
    assert ie3["tipo_evidencia"] == "medido"
    assert ie3["estado"] == "calculado"
    assert ie3["con_borradores"]["numerador"] == 3
    assert ie3["con_borradores"]["denominador"] == 3
    assert ie3["con_borradores"]["valor"] == 1
    assert ie3["universo"]["tickets_procesados"] == 6
    assert ie3["universo"]["recurrencia"] == pytest.approx(3 / 6)
    assert "NFD" in ie3["normalizacion_titulo"]

    filtered = client.get(
        "/metrics/dashboard",
        params={"categoria": "General", "desde": "2026-01-04", "hasta": "2026-01-04"},
    ).json()
    assert filtered["cobertura_kedb"]["total_articulos"] == 2
    assert filtered["ie3_cobertura_recurrentes"]["valor"] == pytest.approx(2 / 3)


def test_ie3_empty_kedb_is_no_data_not_zero_percent(universo_ie3):
    client, _crear_articulo = universo_ie3

    ie3 = client.get("/metrics/dashboard").json()["ie3_cobertura_recurrentes"]

    assert ie3["numerador"] == 0
    assert ie3["denominador"] == 3
    assert ie3["valor"] is None
    assert ie3["estado"] == "sin_datos"
    assert ie3["con_borradores"]["valor"] is None


def test_ie3_with_only_drafts_keeps_validated_measure_unavailable(universo_ie3):
    client, crear_articulo = universo_ie3
    crear_articulo("K1", KedbEstado.BORRADOR, ["T1", "T3", "T5"])

    ie3 = client.get("/metrics/dashboard").json()["ie3_cobertura_recurrentes"]

    assert ie3["valor"] is None
    assert ie3["estado"] == "sin_datos"
    assert ie3["con_borradores"]["numerador"] == 3
    assert ie3["con_borradores"]["denominador"] == 3
    assert ie3["con_borradores"]["valor"] == 1


def test_dashboard_cuenta_solo_vigentes_en_total_y_reparto_por_categoria(universo_ie3):
    client, crear_articulo = universo_ie3
    crear_articulo("K1", KedbEstado.BORRADOR, ["T1"])
    crear_articulo("K2", KedbEstado.OBSOLETO, ["T3"])
    crear_articulo("K3", KedbEstado.VALIDADO, ["T5"])
    crear_articulo("K4", KedbEstado.ARCHIVADO, ["T2"])

    cobertura = client.get("/metrics/dashboard").json()["cobertura_kedb"]

    assert cobertura["por_categoria"] == {"General": 2}
    assert cobertura["total_articulos"] == 2
    assert cobertura["validados"] + cobertura["borradores"] == cobertura["total_articulos"]
