"""Planilla única de confirmación: filtro de los 122, listas compatibles e importación."""

import json

import pytest
from openpyxl import Workbook, load_workbook

from pi_core.constants import FUERA_TOP9, TOP9_CATEGORIES
from pi_core.evaluation.golden_confirmation import (
    CONFIRMATION_FILE,
    GRUPO_APLICACIONES_SIGNNET,
    GRUPO_DISCREPANCIA_GLPI,
    GRUPO_NO_DIRECTA,
    ORIGEN_CONFIRMADA,
    compatible_categories,
    export_confirmation,
    import_confirmations,
    select_confirmation_rows,
)
from pi_core.evaluation.golden_set import ANNOTATION_DIR, EXPERT1_FILE, GOLDEN_FILE

IMPRESORA, STD, CPU, VPN_NO, VPN_HAB, ALTA, BLOQUEO, VIGENCIA, BUZON = TOP9_CATEGORIES

# (ticket, etiqueta original, origen, categoria xlsx/gold, categoria GLPI, título)
TICKETS = [
    ("T1", "acceso a cuenta", "sugerida-alta", ALTA, ALTA, "Habilitar cuenta"),  # a
    ("T2", "std", "directa", STD, STD, "STD error"),  # fuera
    ("T3", "aplicaciones", "directa", STD, STD, "Aplicación X"),  # b
    ("T4", "signnet", "directa", STD, STD, "Firma"),  # b
    ("T5", "correo", "directa", BUZON, BUZON, "Correo lleno"),  # fuera
    ("T6", "cpu", "directa", CPU, IMPRESORA, "PC lenta"),  # c (difiere de GLPI)
    ("T7", "vpn", "sugerida-media", VPN_NO, VPN_NO, "VPN sin acceso"),  # a
    ("T8", "otros", "sugerida-media", FUERA_TOP9, "x", "Traslado"),  # a (Otros no cuenta como discrepancia)
    ("T9", "acceso a cuenta", "sugerida-alta", BLOQUEO, ALTA, "Desbloquear"),  # a + c (solapa)
]


def _setup(tmp_path):
    ann = tmp_path / ANNOTATION_DIR
    ann.mkdir()
    wb = Workbook()
    ws = wb.active
    ws.title = "anotacion"
    ws.append(["ticket_id", "titulo_anon", "categoria", "etiqueta_original_experto", "origen_categoria"])
    for tid, etiqueta, origen, cat, _glpi, titulo in TICKETS:
        ws.append([tid, titulo, cat, etiqueta, origen])
    wb.save(ann / EXPERT1_FILE)
    golden = [
        {"ticket_id": t[0], "categoria_gold": t[3], "doble_anotacion": False, "necesita_arbitraje": False}
        for t in TICKETS
    ]
    (tmp_path / GOLDEN_FILE).write_text(json.dumps(golden), encoding="utf-8")
    evals = [
        {"ticket_id": t[0], "titulo_anon": t[5], "solucion_anon": f"sol {t[0]}", "categoria_top9": t[4]}
        for t in TICKETS
    ]
    (tmp_path / "tickets_eval.json").write_text(json.dumps(evals), encoding="utf-8")
    return tmp_path


def _fill(path, answers: dict[str, str]):
    wb = load_workbook(path)
    ws = wb["confirmacion"]
    for r in range(2, ws.max_row + 1):
        if ws.cell(row=r, column=1).value in answers:
            ws.cell(row=r, column=8, value=answers[ws.cell(row=r, column=1).value])
    wb.save(path)


# --- filtro -----------------------------------------------------------------------------------


def test_union_is_deduplicated_and_group_counts_reported(tmp_path):
    sel = select_confirmation_rows(_setup(tmp_path))

    assert {r["ticket_id"] for r in sel.rows} == {"T1", "T3", "T4", "T6", "T7", "T8", "T9"}
    assert sel.total == 7  # T9 está en dos grupos pero se cuenta una vez
    assert sel.group_counts == {GRUPO_NO_DIRECTA: 4, GRUPO_APLICACIONES_SIGNNET: 2, GRUPO_DISCREPANCIA_GLPI: 2}


def test_rows_sorted_by_original_label_then_title(tmp_path):
    rows = select_confirmation_rows(_setup(tmp_path)).rows
    keys = [(r["etiqueta_original_experto"], r["titulo_anon"]) for r in rows]
    assert keys == sorted(keys, key=lambda k: (k[0].lower(), k[1].lower()))


def test_export_aborts_before_writing_when_total_differs(tmp_path):
    processed = _setup(tmp_path)
    with pytest.raises(ValueError, match="se esperaban 122"):
        export_confirmation(processed, expected_total=122)
    assert not (processed / ANNOTATION_DIR / CONFIRMATION_FILE).exists()


def test_workbook_has_no_origin_or_confidence_and_yellow_input_cells(tmp_path):
    processed = _setup(tmp_path)
    out, _ = export_confirmation(processed, expected_total=7)
    wb = load_workbook(out)
    header = [c.value for c in wb["confirmacion"][1]]

    assert header == [
        "ticket_id", "titulo_anon", "solucion_anon", "etiqueta_original_experto", "categoria_actual",
        "motivo_sugerencia", "categoria_glpi", "categoria_confirmada", "comentario",
    ]
    assert not any("origen" in h or "confianza" in h for h in header)
    assert wb.sheetnames[0] == "instrucciones"
    ws = wb["confirmacion"]
    assert ws.freeze_panes == "A2"
    assert ws.cell(row=2, column=8).fill.start_color.rgb.endswith("FFF2CC")
    assert ws.cell(row=2, column=9).fill.start_color.rgb.endswith("FFF2CC")


# --- listas compatibles ---------------------------------------------------------------------


@pytest.mark.parametrize(
    ("etiqueta", "esperado"),
    [
        ("acceso a cuenta", [ALTA, BLOQUEO, VIGENCIA, FUERA_TOP9]),
        ("vpn", [VPN_NO, VPN_HAB, FUERA_TOP9]),
        ("aplicaciones", [STD, FUERA_TOP9]),
        ("Signnet", [STD, FUERA_TOP9]),
        ("monitor", [*TOP9_CATEGORIES, FUERA_TOP9]),
        ("std", [*TOP9_CATEGORIES, FUERA_TOP9]),
    ],
)
def test_compatible_categories(etiqueta, esperado):
    assert compatible_categories(etiqueta) == esperado


def test_each_row_dropdown_matches_its_original_label(tmp_path):
    out, _ = export_confirmation(_setup(tmp_path))
    wb = load_workbook(out)
    ws, lists = wb["confirmacion"], wb["listas"]
    por_celda = {}
    for dv in ws.data_validations.dataValidation:
        col = dv.formula1.split("!")[1].split("$")[1]
        opciones = [c.value for c in lists[col] if c.value]
        for rng in str(dv.sqref).split():
            por_celda[rng] = opciones
    for r in range(2, ws.max_row + 1):
        etiqueta = ws.cell(row=r, column=4).value
        assert por_celda[f"H{r}"] == compatible_categories(etiqueta)


def test_dropdown_formula_has_no_leading_equals(tmp_path):
    # En el XML de OOXML la fórmula de una lista no lleva «=»; con «=» Excel no muestra la lista.
    out, _ = export_confirmation(_setup(tmp_path))
    ws = load_workbook(out)["confirmacion"]
    assert ws.data_validations.dataValidation
    assert all(not dv.formula1.startswith("=") for dv in ws.data_validations.dataValidation)


# --- importación ----------------------------------------------------------------------------


def test_import_with_empty_sheet_changes_nothing(tmp_path):
    processed = _setup(tmp_path)
    export_confirmation(processed)
    before = (processed / GOLDEN_FILE).read_bytes()

    r = import_confirmations(processed)

    assert (r["aplicadas"], r["faltan"], r["escrito"]) == (0, 7, False)
    assert (processed / GOLDEN_FILE).read_bytes() == before


def test_partial_import_applies_only_filled_rows_with_traceability(tmp_path):
    processed = _setup(tmp_path)
    out, _ = export_confirmation(processed)
    _fill(out, {"T1": VIGENCIA, "T3": STD})

    r = import_confirmations(processed)

    assert (r["aplicadas"], r["faltan"], r["cambian_categoria_gold"], r["escrito"]) == (2, 5, 1, True)
    golden = {e["ticket_id"]: e for e in json.loads((processed / GOLDEN_FILE).read_text(encoding="utf-8"))}
    t1 = golden["T1"]
    assert t1["categoria_gold"] == VIGENCIA
    assert t1["etiqueta_original_experto"] == "acceso a cuenta"
    assert t1["sugerencia_previa"] == ALTA
    assert t1["categoria_confirmada"] == VIGENCIA
    assert t1["origen_categoria_gold"] == ORIGEN_CONFIRMADA
    assert golden["T3"]["categoria_gold"] == STD  # confirmó lo mismo: queda marcada igualmente
    assert golden["T3"]["origen_categoria_gold"] == ORIGEN_CONFIRMADA
    assert "origen_categoria_gold" not in golden["T7"]  # sin llenar: intacto
    assert golden["T7"]["categoria_gold"] == VPN_NO


def test_reimport_keeps_original_previous_suggestion(tmp_path):
    processed = _setup(tmp_path)
    out, _ = export_confirmation(processed)
    _fill(out, {"T1": VIGENCIA})
    import_confirmations(processed)
    _fill(out, {"T1": BLOQUEO})
    import_confirmations(processed)

    t1 = next(e for e in json.loads((processed / GOLDEN_FILE).read_text(encoding="utf-8")) if e["ticket_id"] == "T1")
    assert (t1["categoria_gold"], t1["sugerencia_previa"]) == (BLOQUEO, ALTA)


def test_import_rejects_incompatible_category_without_writing(tmp_path):
    processed = _setup(tmp_path)
    out, _ = export_confirmation(processed)
    _fill(out, {"T1": VIGENCIA, "T7": ALTA})  # ALTA no es compatible con «vpn»
    before = (processed / GOLDEN_FILE).read_bytes()

    with pytest.raises(ValueError, match="T7"):
        import_confirmations(processed)
    assert (processed / GOLDEN_FILE).read_bytes() == before


def test_export_refuses_to_overwrite_filled_sheet(tmp_path):
    processed = _setup(tmp_path)
    out, _ = export_confirmation(processed)
    _fill(out, {"T1": VIGENCIA})
    with pytest.raises(FileExistsError):
        export_confirmation(processed)
    export_confirmation(processed, force=True)


def test_confirmation_resolves_pending_arbitration(tmp_path):
    processed = _setup(tmp_path)
    golden = json.loads((processed / GOLDEN_FILE).read_text(encoding="utf-8"))
    golden[0].update({"categoria_gold": None, "necesita_arbitraje": True})
    (processed / GOLDEN_FILE).write_text(json.dumps(golden), encoding="utf-8")
    out, _ = export_confirmation(processed)
    _fill(out, {"T1": ALTA})

    import_confirmations(processed)
    t1 = json.loads((processed / GOLDEN_FILE).read_text(encoding="utf-8"))[0]
    assert (t1["categoria_gold"], t1["necesita_arbitraje"], t1["sugerencia_previa"]) == (ALTA, False, None)
