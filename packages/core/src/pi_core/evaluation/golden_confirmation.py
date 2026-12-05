"""C9 — Planilla única de confirmación de categorías del golden set.

Los expertos etiquetaron con un vocabulario más grueso que el top-9 («acceso a cuenta», «vpn»,
«aplicaciones»…) y la subcategoría final se infirió con `golden_suggest`. Algunas inferencias nunca
las confirmó un experto; esta planilla reúne solo esos tickets (deduplicados):

    a) `origen_categoria` distinto de "directa" en experto1.xlsx;
    b) etiqueta original «aplicaciones» o «signnet» (mapeadas a STD);
    c) la etiqueta del golden set difiere de la categoría GLPI (ex `revision_discrepancias_glpi.xlsx`).

Para no sesgar al experto, la planilla NO muestra el grupo de origen ni la confianza del script.
Cada fila limita la lista desplegable a las subcategorías compatibles con la etiqueta original.

`import_confirmations` aplica solo las filas llenas sobre `golden_set_sample.json`, dejando
trazabilidad por ticket. Con la planilla vacía no escribe nada.
"""

from __future__ import annotations

import json
from dataclasses import dataclass, field
from datetime import UTC, datetime
from pathlib import Path
from typing import Any

from openpyxl import Workbook, load_workbook
from openpyxl.styles import Alignment, Font, PatternFill
from openpyxl.worksheet.datavalidation import DataValidation

from pi_core.constants import FUERA_TOP9, TOP9_CATEGORIES
from pi_core.evaluation.golden_set import ANNOTATION_DIR, EXPERT1_FILE, GOLDEN_FILE
from pi_core.evaluation.golden_suggest import suggest_category

CONFIRMATION_FILE = "confirmacion_experto.xlsx"
ORIGEN_CONFIRMADA = "confirmada-experto"

_SHEET = "confirmacion"
_INSTR_SHEET = "instrucciones"
_LISTS_SHEET = "listas"
COLUMNS = [
    "ticket_id",
    "titulo_anon",
    "solucion_anon",
    "etiqueta_original_experto",
    "categoria_actual",
    "motivo_sugerencia",
    "categoria_glpi",
    "categoria_confirmada",
    "comentario",
]
_CONFIRMADA_COL = COLUMNS.index("categoria_confirmada") + 1
_COMENTARIO_COL = COLUMNS.index("comentario") + 1

_CUENTA = [TOP9_CATEGORIES[5], TOP9_CATEGORIES[6], TOP9_CATEGORIES[7]]  # Alta, Bloqueo, Vigencia
_VPN = [TOP9_CATEGORIES[3], TOP9_CATEGORIES[4]]
_STD = [TOP9_CATEGORIES[1]]
_COMPATIBLES: dict[str, list[str]] = {
    "acceso a cuenta": _CUENTA,
    "vpn": _VPN,
    "aplicaciones": _STD,
    "signnet": _STD,
}
_YELLOW = PatternFill("solid", start_color="FFF2CC", end_color="FFF2CC")
_HEADER_FILL = PatternFill("solid", start_color="D9E1F2", end_color="D9E1F2")

GRUPO_NO_DIRECTA = "no_directa"
GRUPO_APLICACIONES_SIGNNET = "aplicaciones_signnet"
GRUPO_DISCREPANCIA_GLPI = "discrepancia_glpi"


def compatible_categories(etiqueta_original: str) -> list[str]:
    """Subcategorías que un experto puede confirmar para esa etiqueta, más «Otros (fuera del top-9)»."""
    base = _COMPATIBLES.get(etiqueta_original.strip().lower(), TOP9_CATEGORIES)
    return [*base, FUERA_TOP9]


@dataclass
class ConfirmationSelection:
    """Tickets a confirmar (deduplicados) y cuántos aporta cada grupo (los grupos se solapan)."""

    rows: list[dict[str, Any]]
    group_counts: dict[str, int] = field(default_factory=dict)

    @property
    def total(self) -> int:
        return len(self.rows)


def _read_expert1(path: Path) -> dict[str, dict[str, str]]:
    """ticket_id -> {categoria, etiqueta_original, origen} desde experto1.xlsx (normalizado)."""
    ws = load_workbook(path, data_only=True)["anotacion"]
    out: dict[str, dict[str, str]] = {}
    for r in ws.iter_rows(min_row=2, values_only=True):
        if r[0] is None:
            continue
        out[str(r[0])] = {
            "categoria": str(r[2] or "").strip(),
            "etiqueta_original": str(r[3] or "").strip(),
            "origen": str(r[4] or "").strip(),
        }
    return out


def select_confirmation_rows(processed: Path) -> ConfirmationSelection:
    """Une los tres grupos, deduplica y ordena por etiqueta original y luego por título."""
    ann = processed / ANNOTATION_DIR
    expert1 = _read_expert1(ann / EXPERT1_FILE)
    golden = {e["ticket_id"]: e for e in json.loads((processed / GOLDEN_FILE).read_text(encoding="utf-8"))}
    evals = {t["ticket_id"]: t for t in json.loads((processed / "tickets_eval.json").read_text(encoding="utf-8"))}

    groups: dict[str, set[str]] = {GRUPO_NO_DIRECTA: set(), GRUPO_APLICACIONES_SIGNNET: set(), GRUPO_DISCREPANCIA_GLPI: set()}
    for tid, e1 in expert1.items():
        if e1["origen"] != "directa":
            groups[GRUPO_NO_DIRECTA].add(tid)
        if e1["etiqueta_original"].lower() in ("aplicaciones", "signnet"):
            groups[GRUPO_APLICACIONES_SIGNNET].add(tid)
    for tid, g in golden.items():
        gold = g.get("categoria_gold")
        glpi = evals.get(tid, {}).get("categoria_top9")
        if gold and gold != FUERA_TOP9 and gold != glpi:
            groups[GRUPO_DISCREPANCIA_GLPI].add(tid)

    union = set().union(*groups.values())
    rows = []
    for tid in union:
        e1, t = expert1[tid], evals.get(tid, {})
        solucion = t.get("solucion_anon") or ""
        titulo = t.get("titulo_anon") or ""
        _, _, motivo = suggest_category(e1["etiqueta_original"], titulo, solucion)
        rows.append(
            {
                "ticket_id": tid,
                "titulo_anon": titulo,
                "solucion_anon": solucion,
                "etiqueta_original_experto": e1["etiqueta_original"],
                "categoria_actual": golden.get(tid, {}).get("categoria_gold") or e1["categoria"],
                "motivo_sugerencia": motivo,
                "categoria_glpi": t.get("categoria_top9") or "",
            }
        )
    rows.sort(key=lambda r: (r["etiqueta_original_experto"].lower(), r["titulo_anon"].lower(), r["ticket_id"]))
    return ConfirmationSelection(rows=rows, group_counts={k: len(v) for k, v in groups.items()})


_INSTRUCCIONES = [
    "Confirmación de categorías del golden set — instrucciones",
    "",
    "1. Cada fila es un ticket cuya categoría final fue inferida a partir de su etiqueta original; ningún experto la confirmó.",
    "2. Lee el título, la solución (solo como referencia) y la etiqueta original que usted puso.",
    "3. En la columna amarilla «categoria_confirmada» elija de la lista desplegable la subcategoría correcta.",
    "   La lista ya está limitada a las opciones compatibles con su etiqueta original, más «Otros (fuera del top-9)».",
    "4. «categoria_actual» es solo la propuesta vigente: puede aceptarla o cambiarla. Deje la celda vacía si no puede decidir.",
    "5. Use «comentario» (amarillo) para dudas o casos ambiguos. No es obligatorio.",
    "6. No modifique las demás columnas ni reordene filas. Guarde el archivo en formato .xlsx.",
]


def build_confirmation_workbook(rows: list[dict[str, Any]]) -> Workbook:
    wb = Workbook()
    instr = wb.active
    instr.title = _INSTR_SHEET
    for line in _INSTRUCCIONES:
        instr.append([line])
    instr["A1"].font = Font(bold=True, size=13)
    instr.column_dimensions["A"].width = 120

    ws = wb.create_sheet(_SHEET)
    ws.append(COLUMNS)
    for c in ws[1]:
        c.font = Font(bold=True)
        c.fill = _HEADER_FILL
    for r in rows:
        ws.append([*(r[c] for c in COLUMNS[:7]), None, None])

    lists = wb.create_sheet(_LISTS_SHEET)
    list_ref: dict[tuple[str, ...], str] = {}
    for i, r in enumerate(rows, start=2):
        opts = tuple(compatible_categories(r["etiqueta_original_experto"]))
        if opts not in list_ref:
            col = len(list_ref) + 1
            for j, o in enumerate(opts, start=1):
                lists.cell(row=j, column=col, value=o)
            letter = lists.cell(row=1, column=col).column_letter
            list_ref[opts] = f"={_LISTS_SHEET}!${letter}$1:${letter}${len(opts)}"
        ws.cell(row=i, column=_CONFIRMADA_COL).fill = _YELLOW
        ws.cell(row=i, column=_COMENTARIO_COL).fill = _YELLOW
    lists.sheet_state = "hidden"

    by_ref: dict[str, list[int]] = {}
    for i, r in enumerate(rows, start=2):
        by_ref.setdefault(list_ref[tuple(compatible_categories(r["etiqueta_original_experto"]))], []).append(i)
    col_letter = ws.cell(row=1, column=_CONFIRMADA_COL).column_letter
    for ref, row_nums in by_ref.items():
        dv = DataValidation(type="list", formula1=ref, allow_blank=True, showErrorMessage=True)
        dv.error = "Elija una opción de la lista desplegable"
        dv.errorTitle = "Categoría no permitida"
        for n in row_nums:
            dv.add(f"{col_letter}{n}")
        ws.add_data_validation(dv)

    for col, w in zip("ABCDEFGHI", (14, 55, 55, 22, 48, 45, 48, 52, 40), strict=True):
        ws.column_dimensions[col].width = w
    for row in ws.iter_rows(min_row=2, max_col=len(COLUMNS)):
        for c in row:
            c.alignment = Alignment(wrap_text=True, vertical="top")
    ws.freeze_panes = "A2"
    wb.active = wb.sheetnames.index(_INSTR_SHEET)
    return wb


def has_filled_confirmations(path: Path) -> bool:
    if not path.exists():
        return False
    return any(v for _, v in _read_sheet(path))


def export_confirmation(
    processed: Path, *, force: bool = False, expected_total: int | None = None
) -> tuple[Path, ConfirmationSelection]:
    out = processed / ANNOTATION_DIR / CONFIRMATION_FILE
    if has_filled_confirmations(out) and not force:
        raise FileExistsError(f"{out} ya tiene confirmaciones del experto; no se sobrescribe (use force=True)")
    selection = select_confirmation_rows(processed)
    if expected_total is not None and selection.total != expected_total:
        raise ValueError(
            f"La unión dio {selection.total} tickets y se esperaban {expected_total}; no se escribió nada. "
            f"Grupos: {selection.group_counts}"
        )
    build_confirmation_workbook(selection.rows).save(out)
    return out, selection


def _read_sheet(path: Path) -> list[tuple[dict[str, Any], str | None]]:
    """[(fila, categoria_confirmada | None)] de la hoja de confirmación."""
    wb = load_workbook(path, data_only=True)
    ws = wb[_SHEET] if _SHEET in wb.sheetnames else wb.active
    it = ws.iter_rows(values_only=True)
    header = list(next(it))
    if header[: len(COLUMNS)] != COLUMNS:
        raise ValueError(f"{path}: encabezados inesperados {header}")
    out = []
    for raw in it:
        if raw[0] is None:
            continue
        row = dict(zip(COLUMNS, raw, strict=False))
        row["ticket_id"] = str(row["ticket_id"])
        val = str(row["categoria_confirmada"]).strip() if row["categoria_confirmada"] else None
        out.append((row, val or None))
    return out


def import_confirmations(processed: Path, *, dry_run: bool = False) -> dict[str, Any]:
    """Aplica las filas llenas a golden_set_sample.json; las vacías no cambian nada.

    Cada ticket confirmado queda con: `etiqueta_original_experto`, `sugerencia_previa` (la
    categoria_gold anterior a la confirmación, que no se pisa en reimportaciones),
    `categoria_confirmada` y `origen_categoria_gold: "confirmada-experto"`.
    Una categoría fuera de la lista compatible de su fila aborta sin escribir nada.
    """
    path = processed / ANNOTATION_DIR / CONFIRMATION_FILE
    if not path.exists():
        raise FileNotFoundError(f"No se encontró {path}; corre `export` primero")
    sheet = _read_sheet(path)

    golden_path = processed / GOLDEN_FILE
    golden = json.loads(golden_path.read_text(encoding="utf-8"))
    by_id = {e["ticket_id"]: e for e in golden}

    errores = []
    for row, val in sheet:
        if row["ticket_id"] not in by_id:
            errores.append(f"{row['ticket_id']}: no está en {GOLDEN_FILE}")
        elif val is not None and val not in compatible_categories(str(row["etiqueta_original_experto"])):
            errores.append(f"{row['ticket_id']}: '{val}' no es compatible con la etiqueta '{row['etiqueta_original_experto']}'")
    if errores:
        raise ValueError("Confirmaciones inválidas, no se aplicó nada:\n  " + "\n  ".join(errores))

    llenas = [(r, v) for r, v in sheet if v is not None]
    cambios = 0
    now = datetime.now(UTC).isoformat()
    for row, val in llenas:
        e = by_id[row["ticket_id"]]
        previa = e["categoria_gold"] if "sugerencia_previa" not in e else e["sugerencia_previa"]
        if e.get("categoria_gold") != val:
            cambios += 1
        if e.get("necesita_arbitraje"):
            e["necesita_arbitraje"] = False  # la confirmación del experto resuelve el desacuerdo
        e.update(
            {
                "categoria_gold": val,
                "etiqueta_original_experto": str(row["etiqueta_original_experto"]),
                "sugerencia_previa": previa,
                "categoria_confirmada": val,
                "origen_categoria_gold": ORIGEN_CONFIRMADA,
                "fecha_confirmacion": e.get("fecha_confirmacion", now),
            }
        )

    resumen = {
        "total": len(sheet),
        "aplicadas": len(llenas),
        "faltan": len(sheet) - len(llenas),
        "cambian_categoria_gold": cambios,
        "escrito": False,
    }
    if llenas and not dry_run:
        golden_path.write_text(json.dumps(golden, indent=2, ensure_ascii=False), encoding="utf-8")
        resumen["escrito"] = True
    return resumen
