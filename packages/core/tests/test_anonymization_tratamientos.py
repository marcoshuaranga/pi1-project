"""Nombres tras un tratamiento, credenciales y usuarios de red (auditoría de PII residual, 2026-12-05).

El NER de spaCy no marcaba nombres como "la Srta. Ana Lucía Torres Rivas" ni los nombres sueltos; estas reglas
deterministas cubren esos casos y alimentan también la compuerta `validate_anonymized_texts`.
Todos los nombres, cuentas y claves de este archivo son inventados.
"""

import pytest

from pi_core.anonymize.anonymizer import Anonymizer, find_residual_pii, validate_anonymized_texts


@pytest.fixture(scope="module")
def anonimizador() -> Anonymizer:
    return Anonymizer(load_model=False)


@pytest.mark.parametrize(
    ("texto", "esperado"),
    [
        ("Se instaló el monitor para la Srta. Ana Lucía Del Pozo Rivas.", "Se instaló el monitor para la Srta. [NOMBRE]."),
        ("La Srta. zoila Marisol Prado Vega brindó su conformidad", "La Srta. [NOMBRE] brindó su conformidad"),
        ("Equipo de la Dra. Berta Quiroga dejando todo", "Equipo de la Dra. [NOMBRE] dejando todo"),
        ("Coordinado con el Sr. Aldana para la visita", "Coordinado con el Sr. [NOMBRE] para la visita"),
        ("de la Srta. Ana Del [NOMBRE] perteneciente a la Dirección", "de la Srta. [NOMBRE] perteneciente a la Dirección"),
        ("computadora de la Srta. zoila [NOMBRE].", "computadora de la Srta. [NOMBRE]."),
        ("Atendió el Ing. Hugo Ramos Pinto en sede", "Atendió el Ing. [NOMBRE] en sede"),
    ],
)
def test_nombres_tras_tratamiento_se_anonimizan(anonimizador, texto, esperado):
    assert anonimizador.anonymize(texto).text == esperado


@pytest.mark.parametrize(
    "texto",
    [
        "El Sr. usuario indica que no puede ingresar",
        "Solicitud del Sr. de la oficina de logística",
        "Se coordinó con la Srta. [NOMBRE] para la visita",
        "Ing. de Sistemas revisó el equipo",
        "Atendido por el Dr. que realizó la guardia",
        "Instalación en la sede del MTC. Se procedió a configurar",
    ],
)
def test_no_sobre_anonimiza_texto_sin_nombre(anonimizador, texto):
    assert anonimizador.anonymize(texto).text == texto


def test_credenciales_en_claro_conservan_la_etiqueta_y_ocultan_el_valor(anonimizador):
    res = anonimizador.anonymize("Sistema X Clave: Qw7!ficticia1 Perfil Operador. Su contraseña: Prueba0000 temporal")
    assert "Qw7!ficticia1" not in res.text and "Prueba0000" not in res.text
    assert "Clave: [CREDENCIAL]" in res.text and "contraseña: [CREDENCIAL]" in res.text


def test_usuarios_de_red_se_anonimizan(anonimizador):
    res = anonimizador.anonymize("usuario jperez-prov y cuenta MTC\\jperez configurada")
    assert "jperez" not in res.text
    assert res.text.count("[USUARIO]") == 2


def test_la_anonimizacion_es_idempotente(anonimizador):
    una = anonimizador.anonymize("La Srta. Rosa Peña Luna, Clave: Zx9!falsa77, MTC\\rpena").text
    assert anonimizador.anonymize(una).text == una


def test_la_compuerta_detecta_nombres_credenciales_y_usuarios():
    residual = find_residual_pii(
        ["La Srta. Rosa Peña Luna Soto", "Clave: Zx9!falsa77", "cuenta MTC\\rpena", "texto limpio [NOMBRE]"]
    )
    assert sorted({r["index"] for r in residual}) == [0, 1, 2]
    with pytest.raises(ValueError, match="PII residual"):
        validate_anonymized_texts(["La Srta. Rosa Peña Luna Soto"])
    validate_anonymized_texts(["La Srta. [NOMBRE] y Clave: [CREDENCIAL] en [USUARIO]"])
