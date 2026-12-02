"""C9 — Planilla única de confirmación de categorías del golden set (reemplaza a
sugerencias_categoria.xlsx y revision_discrepancias_glpi.xlsx).

Uso:
    uv run python scripts/export_golden_confirmation.py export [--force]
    # ... el experto llena la columna amarilla `categoria_confirmada` ...
    uv run python scripts/export_golden_confirmation.py import [--dry-run]

`export` escribe data/processed/golden_annotation/confirmacion_experto.xlsx y reporta el conteo de
cada grupo y el total deduplicado (se espera 122). No sobrescribe una planilla ya llena sin --force.
`import` actualiza categoria_gold en golden_set_sample.json solo para las filas llenas, con
trazabilidad por ticket; con la planilla vacía no cambia nada. No toca originales/, experto1.xlsx
ni experto2.xlsx.
"""

import argparse
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from pi_core.config import get_settings
from pi_core.evaluation.golden_confirmation import (
    GRUPO_APLICACIONES_SIGNNET,
    GRUPO_DISCREPANCIA_GLPI,
    GRUPO_NO_DIRECTA,
    export_confirmation,
    import_confirmations,
)

_LABELS = {
    GRUPO_NO_DIRECTA: "origen_categoria != directa (experto1.xlsx)",
    GRUPO_APLICACIONES_SIGNNET: "etiqueta original «aplicaciones»/«signnet»",
    GRUPO_DISCREPANCIA_GLPI: "golden difiere de la categoría GLPI",
}


def cmd_export(args: argparse.Namespace) -> None:
    out, sel = export_confirmation(
        Path(get_settings().data_processed_path), force=args.force, expected_total=args.esperado
    )
    for k, label in _LABELS.items():
        print(f"  {label}: {sel.group_counts[k]}")
    print(f"Unión deduplicada: {sel.total}")
    print(f"Planilla: {out}")


def cmd_import(args: argparse.Namespace) -> None:
    r = import_confirmations(Path(get_settings().data_processed_path), dry_run=args.dry_run)
    print(f"Filas: {r['total']} · aplicadas: {r['aplicadas']} · faltan por llenar: {r['faltan']}")
    print(f"Cambian categoria_gold: {r['cambian_categoria_gold']} · golden_set_sample.json "
          f"{'actualizado' if r['escrito'] else 'SIN cambios'}")


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = parser.add_subparsers(dest="command", required=True)
    p = sub.add_parser("export", help="Generar la planilla de confirmación")
    p.add_argument("--force", action="store_true", help="Sobrescribir aunque ya tenga confirmaciones")
    p.add_argument("--esperado", type=int, default=122, help="Total esperado de la unión (verificación)")
    p.set_defaults(func=cmd_export)
    p = sub.add_parser("import", help="Aplicar las filas llenas a golden_set_sample.json")
    p.add_argument("--dry-run", action="store_true")
    p.set_defaults(func=cmd_import)
    args = parser.parse_args()
    args.func(args)


if __name__ == "__main__":
    main()
