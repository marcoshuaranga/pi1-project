"""Planilla de validación del experto: orden por cobertura, muestra e importación por ciclo de vida."""

import json
from datetime import UTC, datetime

import pytest
from openpyxl import load_workbook

from pi_core.config import Settings
from pi_core.schemas import KedbArticulo, KedbEstado
from pi_core.services.kedb_lifecycle import KedbLifecycle
from pi_core.services.kedb_validacion import (
    COLUMNS,
    HOJA,
    exportar_planilla,
    importar_decisiones,
    ruta_planilla,
)
from pi_core.storage.kedb_store.store import KedbStore


class _Publicador:
    def __init__(self):
        self.publicados: list[str] = []
        self.retirados: list[str] = []

    def publish(self, articulo):
        self.publicados.append(articulo.articulo_id)

    def unpublish(self, articulo_id):
        self.retirados.append(articulo_id)


def _tickets():
    # Familia A: 1 original + 3 recurrentes · B: 1 + 2 · C: 1 + 1 · D: 1 + 1 (D comparte título con C vía otro id)
    out = []
    for titulo, n in (("falla a", 4), ("falla b", 3), ("falla c", 2), ("falla d", 2)):
        for i in range(n):
            out.append({"ticket_id": f"{titulo[-1].upper()}{i}", "titulo_anon": titulo,
                        "fecha_apertura": f"2026-01-0{i + 1}T08:00:00"})
    return out


def _articulo(aid, categoria, fuente):
    return KedbArticulo(
        articulo_id=aid, titulo=f"Título {aid}", categoria=categoria, sintoma="s", causa="c",
        solucion="Paso 1.\n  Paso 2. " + "x" * 600, tickets_fuente=fuente,
        fecha_generacion=datetime(2026, 12, 1, tzinfo=UTC),
    )


@pytest.fixture
def entorno(tmp_path):
    settings = Settings(kedb_db_path=str(tmp_path / "kedb.db"), kedb_docs_path=str(tmp_path / "docs"))
    store = KedbStore(settings)
    store.create(_articulo("K-C", "Cat2", ["C0"]))  # 1 recurrente
    store.create(_articulo("K-A", "Cat1", ["A0", "A1"]))  # 3
    store.create(_articulo("K-B", "Cat1", ["B1"]))  # 2
    store.create(_articulo("K-A2", "Cat3", ["A2"]))  # 3: mismo título que K-A, empata y se desempata por id
    processed = tmp_path / "processed"
    processed.mkdir()
    return store, _tickets(), processed


def _filas(path):
    ws = load_workbook(path)[HOJA]
    return [dict(zip(COLUMNS, r, strict=True)) for r in ws.iter_rows(min_row=2, values_only=True)]


def _decidir(path, decisiones=None, notas=None, observaciones=None):
    wb = load_workbook(path)
    ws = wb[HOJA]
    for row in ws.iter_rows(min_row=2):
        aid = row[1].value
        if decisiones and aid in decisiones:
            row[8].value = decisiones[aid]
        if observaciones and aid in observaciones:
            row[9].value = observaciones[aid]
        if notas and aid in notas:
            row[10].value = notas[aid]
    wb.save(path)


def test_export_ordena_por_cobertura_y_acumula_sin_doble_conteo(entorno):
    store, tickets, processed = entorno
    out, _, total = exportar_planilla(store, tickets, processed)

    assert out == ruta_planilla(processed)
    assert total == 3 + 2 + 1 + 1  # recurrentes de A, B, C, D
    filas = _filas(out)
    assert [f["articulo_id"] for f in filas] == ["K-A", "K-A2", "K-B", "K-C"]
    assert [f["recurrentes_cubiertos"] for f in filas] == [3, 3, 2, 1]
    # K-A2 cubre el mismo título que K-A: la acumulada no sube.
    assert [f["cobertura_acumulada_pct"] for f in filas] == [
        pytest.approx(100 * 3 / 7, abs=0.01), pytest.approx(100 * 3 / 7, abs=0.01),
        pytest.approx(100 * 5 / 7, abs=0.01), pytest.approx(100 * 6 / 7, abs=0.01),
    ]


def test_export_deja_la_planilla_vacia_y_marca_la_muestra(entorno):
    store, tickets, processed = entorno
    out, _, _ = exportar_planilla(store, tickets, processed)
    filas = _filas(out)

    assert {f["decision"] for f in filas} == {"Sin revisar"}
    assert all(f["observaciones"] is None and f["calificacion"] is None for f in filas)
    muestra = [f for f in filas if f["muestra_calidad"] == "Sí"]
    assert len(muestra) == 4  # hay menos de 10 borradores: entran todos
    assert all(len(f["resumen_solucion"]) <= 400 for f in filas)
    # nada cambió en la KEDB
    assert {a.estado for a in store.list_all()} == {KedbEstado.BORRADOR}


def test_export_activa_mensajes_de_error_en_las_listas(entorno):
    store, tickets, processed = entorno
    out, _, _ = exportar_planilla(store, tickets, processed)
    validaciones = load_workbook(out)["Validación"].data_validations.dataValidation

    assert validaciones  # decision y calificación
    assert all(dv.showErrorMessage for dv in validaciones)


def test_muestra_reparte_categorias_antes_de_repetir(tmp_path):
    from pi_core.services.kedb_validacion import FilaPlanilla, marcar_muestra

    filas = [
        FilaPlanilla(i, f"K{i}", "t", "Cat1" if i <= 8 else f"Cat{i}", "r", 100 - i, 1.0)
        for i in range(1, 13)
    ]
    marcar_muestra(filas, n=5)
    marcadas = [f for f in filas if f.muestra_calidad]
    assert len(marcadas) == 5
    assert len({f.categoria for f in marcadas}) == 5  # 5 categorías distintas disponibles


def test_export_no_pisa_una_planilla_con_decisiones(entorno):
    store, tickets, processed = entorno
    out, _, _ = exportar_planilla(store, tickets, processed)
    _decidir(out, {"K-A": "Validar"})
    with pytest.raises(FileExistsError):
        exportar_planilla(store, tickets, processed)
    exportar_planilla(store, tickets, processed, force=True)
    assert {f["decision"] for f in _filas(out)} == {"Sin revisar"}


def test_import_con_planilla_vacia_no_cambia_nada(entorno):
    store, tickets, processed = entorno
    exportar_planilla(store, tickets, processed)
    pub = _Publicador()
    r = importar_decisiones(store, tickets, processed, lifecycle=KedbLifecycle(store, lambda: pub))

    assert r.sin_revisar == 4 and not r.validados and not r.rechazados
    assert {a.estado for a in store.list_all()} == {KedbEstado.BORRADOR}
    assert pub.publicados == [] and pub.retirados == []
    assert r.ie3["valor"] is None  # sin validados: IE3 sin datos
    assert r.ie3["con_borradores"]["numerador"] == 6


def test_import_aplica_validar_y_rechazar_e_ignora_sin_revisar(entorno, tmp_path):
    store, tickets, processed = entorno
    out, _, _ = exportar_planilla(store, tickets, processed)
    _decidir(out, {"K-A": "Validar", "K-B": "Rechazar"}, notas={"K-A": 4, "K-C": 5})
    pub = _Publicador()
    evidencia = tmp_path / "evidencia"

    r = importar_decisiones(
        store, tickets, processed, lifecycle=KedbLifecycle(store, lambda: pub), evidencia_dir=evidencia
    )

    estados = {a.articulo_id: a.estado for a in store.list_all()}
    assert estados == {
        "K-A": KedbEstado.VALIDADO, "K-B": KedbEstado.OBSOLETO,
        "K-C": KedbEstado.BORRADOR, "K-A2": KedbEstado.BORRADOR,
    }
    assert pub.publicados == ["K-A"] and pub.retirados == []
    assert r.ie3["numerador"] == 3 and r.ie3["valor"] == pytest.approx(3 / 7)
    # con borradores: A (validado) + C + A2 (mismo título que A); B quedó obsoleto
    assert r.ie3["con_borradores"]["numerador"] == 4
    assert r.promedio == 4.5
    datos = json.loads(r.evidencia.read_text(encoding="utf-8"))
    assert datos["n"] == 2 and datos["promedio"] == 4.5
    assert datos["calificaciones"]["K-A"]["calificacion"] == 4


def test_import_dry_run_reporta_sin_escribir(entorno, tmp_path):
    store, tickets, processed = entorno
    out, _, _ = exportar_planilla(store, tickets, processed)
    _decidir(out, {"K-A": "Validar"}, notas={"K-A": 3})
    evidencia = tmp_path / "evidencia"

    r = importar_decisiones(store, tickets, processed, dry_run=True, evidencia_dir=evidencia)

    assert r.validados == ["K-A"] and not r.escrito
    assert r.ie3["numerador"] == 3  # proyección
    assert {a.estado for a in store.list_all()} == {KedbEstado.BORRADOR}
    assert not evidencia.exists()


def test_import_es_idempotente(entorno):
    store, tickets, processed = entorno
    out, _, _ = exportar_planilla(store, tickets, processed)
    _decidir(out, {"K-A": "Validar"})
    ciclo = KedbLifecycle(store, lambda: _Publicador())
    importar_decisiones(store, tickets, processed, lifecycle=ciclo)
    r = importar_decisiones(store, tickets, processed, lifecycle=ciclo)
    assert r.ya_procesados == ["K-A"] and not r.validados


@pytest.mark.parametrize(
    ("decisiones", "notas"),
    [
        ({"K-A": "Aprobar"}, None),  # decisión fuera de la lista
        ({"NO-EXISTE": "Validar"}, None),  # id inexistente (se inyecta abajo)
        (None, {"K-A": 6}),  # fuera de 1–5
        (None, {"K-A": 3}),  # K-A no es de la muestra (se desmarca abajo)
    ],
)
def test_import_aborta_sin_escribir_si_la_planilla_es_invalida(entorno, decisiones, notas):
    store, tickets, processed = entorno
    out, _, _ = exportar_planilla(store, tickets, processed)
    wb = load_workbook(out)
    ws = wb[HOJA]
    for row in ws.iter_rows(min_row=2):
        if row[1].value == "K-B":
            row[8].value = "Validar"  # fila válida que NO debe aplicarse si otra falla
        if row[1].value == "K-A" and notas == {"K-A": 3}:
            row[7].value = None  # fuera de la muestra
    if decisiones and "NO-EXISTE" in decisiones:
        ws.append([99, "NO-EXISTE", "t", "c", "r", 0, 0, None, "Validar", None, None])
    wb.save(out)
    _decidir(out, decisiones, notas)

    with pytest.raises(ValueError, match="no se aplicó nada"):
        importar_decisiones(store, tickets, processed, lifecycle=KedbLifecycle(store, lambda: _Publicador()))
    assert {a.estado for a in store.list_all()} == {KedbEstado.BORRADOR}
