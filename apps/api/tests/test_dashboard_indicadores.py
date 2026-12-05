"""HU15 — distribución de prioridades y tendencia de recurrencia del tablero del coordinador."""

import json
import sqlite3

import pytest

from pi_core.config import Settings
from pi_core.schemas import TicketResponse

TICKETS = [
    # Enero: tres tickets, ninguno recurrente (primera aparición de cada título).
    {"ticket_id": "T1", "fecha_apertura": "2026-01-05T08:00:00", "titulo_anon": "Correo no sincroniza", "categoria_top9": "Correo"},
    {"ticket_id": "T2", "fecha_apertura": "2026-01-10T08:00:00", "titulo_anon": "Impresora atascada", "categoria_top9": "Impresoras"},
    {"ticket_id": "T3", "fecha_apertura": "2026-01-20T08:00:00", "titulo_anon": "VPN caída", "categoria_top9": "Redes"},
    # Febrero: dos recurrentes (títulos ya vistos) y uno nuevo.
    {"ticket_id": "T4", "fecha_apertura": "2026-02-02T08:00:00", "titulo_anon": "  CORREO no   sincroniza", "categoria_top9": "Correo"},
    {"ticket_id": "T5", "fecha_apertura": "2026-02-15T08:00:00", "titulo_anon": "Impresora atascada", "categoria_top9": "Impresoras"},
    {"ticket_id": "T6", "fecha_apertura": "2026-02-20T08:00:00", "titulo_anon": "Monitor sin señal", "categoria_top9": "Hardware"},
    # Marzo: un recurrente.
    {"ticket_id": "T7", "fecha_apertura": "2026-03-03T08:00:00", "titulo_anon": "Impresora atascada", "categoria_top9": "Impresoras"},
]

SESIONES = [
    ("S1", "Impresoras", "Alta", "2026-02-01T10:00:00+00:00"),
    ("S2", "Impresoras", "Media", "2026-02-10T10:00:00+00:00"),
    ("S3", "Correo", "Media", "2026-03-01T10:00:00+00:00"),
    ("S4", "Redes", "Crítica", "2026-03-15T10:00:00+00:00"),
]


@pytest.fixture
def tablero(api_client, monkeypatch, store_aislado, tmp_path):
    processed = tmp_path / "processed"
    processed.mkdir()
    monkeypatch.setattr(
        "pi_api.routers.metrics.get_settings", lambda: Settings(data_processed_path=str(processed))
    )
    monkeypatch.setattr("pi_api.routers.metrics.get_store", lambda: store_aislado)

    def con_tickets():
        (processed / "tickets_all.json").write_text(json.dumps(TICKETS), encoding="utf-8")

    def con_sesiones():
        for ticket_id, categoria, prioridad, fecha in SESIONES:
            store_aislado.save_ticket_session(
                TicketResponse(ticket_id=ticket_id, categoria=categoria, confianza=0.9, prioridad=prioridad)
            )
            # La fecha de atención es la de `updated_at`; se fija para que el filtro sea determinista.
            with sqlite3.connect(store_aislado.db_path) as conn:
                conn.execute("UPDATE ticket_sessions SET updated_at = ? WHERE ticket_id = ?", (fecha, ticket_id))
        # Un ticket aún en proceso no entra en la distribución.
        store_aislado.create_pending_ticket_session("S-PENDIENTE")

    def dashboard(**params):
        res = api_client.get("/metrics/dashboard", params=params)
        assert res.status_code == 200
        return res.json()

    return con_tickets, con_sesiones, dashboard


# --- Distribución de prioridades -------------------------------------------------------------


def test_prioridades_sin_filtros_cuenta_completados_en_escala_fija(tablero):  # CA1
    _, con_sesiones, dashboard = tablero
    con_sesiones()
    dist = dashboard()["distribucion_prioridades"]
    assert dist["total"] == 4
    assert list(dist["por_prioridad"]) == ["Baja", "Media", "Alta", "Crítica"]
    assert dist["por_prioridad"] == {"Baja": 0, "Media": 2, "Alta": 1, "Crítica": 1}
    assert dist["porcentajes"]["Media"] == pytest.approx(0.5)
    assert dist["tipo_evidencia"] == "medido"
    assert dist["sin_datos"] is False


def test_prioridades_filtra_por_categoria(tablero):  # CA1
    _, con_sesiones, dashboard = tablero
    con_sesiones()
    dist = dashboard(categoria="impresoras")["distribucion_prioridades"]
    assert dist["total"] == 2
    assert dist["por_prioridad"]["Alta"] == 1
    assert dist["por_prioridad"]["Crítica"] == 0


def test_prioridades_filtra_por_rango_de_fechas_inclusivo(tablero):  # CA1
    _, con_sesiones, dashboard = tablero
    con_sesiones()
    dist = dashboard(desde="2026-02-10", hasta="2026-03-01")["distribucion_prioridades"]
    assert dist["total"] == 2
    assert dist["por_prioridad"]["Media"] == 2


def test_prioridades_sin_datos_es_estado_vacio(tablero):  # CA2
    _, con_sesiones, dashboard = tablero
    con_sesiones()
    dist = dashboard(desde="2027-01-01")["distribucion_prioridades"]
    assert dist["total"] == 0
    assert dist["porcentajes"] is None
    assert dist["sin_datos"] is True


def test_prioridades_sin_tickets_atendidos(tablero):  # CA2
    _, _, dashboard = tablero
    dist = dashboard()["distribucion_prioridades"]
    assert dist["sin_datos"] is True
    assert dist["por_prioridad"] == {"Baja": 0, "Media": 0, "Alta": 0, "Crítica": 0}


# --- Tendencia de recurrencia ---------------------------------------------------------------


def test_tendencia_serie_mensual_con_definicion_d1(tablero):  # CA1
    con_tickets, _, dashboard = tablero
    con_tickets()
    tendencia = dashboard()["tendencia_recurrencia"]
    assert tendencia["periodicidad"] == "mensual"
    assert tendencia["archivo"] == "tickets_all.json"
    assert tendencia["sin_datos"] is False
    serie = {p["periodo"]: p for p in tendencia["serie"]}
    assert list(serie) == ["2026-01", "2026-02", "2026-03"]
    assert (serie["2026-01"]["tickets"], serie["2026-01"]["recurrentes"]) == (3, 0)
    assert (serie["2026-02"]["tickets"], serie["2026-02"]["recurrentes"]) == (3, 2)
    assert serie["2026-02"]["recurrencia"] == pytest.approx(2 / 3)
    assert serie["2026-03"]["recurrencia"] == 1


def test_tendencia_filtra_por_categoria(tablero):  # CA1
    con_tickets, _, dashboard = tablero
    con_tickets()
    serie = dashboard(categoria="Impresoras")["tendencia_recurrencia"]["serie"]
    assert [(p["periodo"], p["tickets"], p["recurrentes"]) for p in serie] == [
        ("2026-01", 1, 0),
        ("2026-02", 1, 1),
        ("2026-03", 1, 1),
    ]


def test_tendencia_filtro_de_fechas_no_redefine_recurrencia(tablero):  # CA1
    con_tickets, _, dashboard = tablero
    con_tickets()
    # Desde febrero: T4 y T5 siguen siendo recurrentes aunque su primera aparición quede fuera del rango.
    serie = dashboard(desde="2026-02-01", hasta="2026-02-28")["tendencia_recurrencia"]["serie"]
    assert serie == [{"periodo": "2026-02", "tickets": 3, "recurrentes": 2, "recurrencia": pytest.approx(2 / 3)}]


def test_tendencia_filtro_sin_datos_es_estado_vacio(tablero):  # CA2
    con_tickets, _, dashboard = tablero
    con_tickets()
    tendencia = dashboard(categoria="Telefonía")["tendencia_recurrencia"]
    assert tendencia["serie"] == []
    assert tendencia["sin_datos"] is True


def test_tendencia_sin_tickets_procesados(tablero):  # CA2
    _, _, dashboard = tablero
    tendencia = dashboard()["tendencia_recurrencia"]
    assert tendencia["sin_datos"] is True
    assert tendencia["archivo"] is None

