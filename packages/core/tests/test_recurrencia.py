"""Recurrencia histórica del Priorizador: percentil de la frecuencia del título del gemelo."""

import json

import pytest

from pi_core.config import Settings
from pi_core.services.recurrencia import RecurrenciaHistorica


@pytest.fixture
def recurrencia(tmp_path):
    titulos = ["VPN - No conecta"] * 6 + ["Impresora atascada"] * 3 + ["Alta de cuenta"]
    (tmp_path / "tickets_train.json").write_text(
        json.dumps([{"ticket_id": str(i), "titulo_anon": t} for i, t in enumerate(titulos)]),
        encoding="utf-8",
    )
    return RecurrenciaHistorica(Settings(data_processed_path=str(tmp_path)))


def test_el_titulo_mas_repetido_tiene_la_recurrencia_mas_alta(recurrencia):
    assert recurrencia.estimar("vpn - no conecta", 0.9) == 1.0
    assert recurrencia.estimar("Impresora atascada", 0.9) == 0.4
    assert recurrencia.estimar("Alta de cuenta", 0.9) == 0.1


def test_sin_gemelo_no_hay_estimacion(recurrencia):
    assert recurrencia.estimar("VPN - No conecta", 0.69) is None
    assert recurrencia.estimar(None, 0.9) is None
    assert recurrencia.estimar("Titulo que no esta en train", 0.95) is None


def test_el_umbral_de_gemelo_es_configurable(tmp_path):
    (tmp_path / "tickets_train.json").write_text(
        json.dumps([{"titulo_anon": "VPN"}]), encoding="utf-8"
    )
    r = RecurrenciaHistorica(
        Settings(data_processed_path=str(tmp_path), recurrencia_similitud_gemelo=0.95)
    )
    assert r.estimar("VPN", 0.9) is None
    assert r.estimar("VPN", 0.96) == 1.0


def test_sin_historico_no_hay_estimacion(tmp_path):
    r = RecurrenciaHistorica(Settings(data_processed_path=str(tmp_path)))
    assert r.estimar("VPN", 0.99) is None
