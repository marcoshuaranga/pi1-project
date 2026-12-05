"""Validación de la KEDB por el experto del MTC (opción C del 2026-12-05).

Uso:
    uv run python scripts/validacion_experto.py export [--force]
    # ... el experto llena «decision» (Validar / Rechazar / Sin revisar), «observaciones»
    #     y, en los 10 artículos de la muestra, «calificacion» (1–5) ...
    uv run python scripts/validacion_experto.py import [--dry-run]

`export` escribe data/processed/kedb_validacion/validacion_experto.xlsx con los borradores ordenados
de mayor a menor cobertura de recurrentes (D2). Todas las decisiones salen en «Sin revisar»; no se
sobrescribe una planilla que ya tiene decisiones sin --force.
`import` aplica Validar → validado y Rechazar → obsoleto por el ciclo de vida (publica o retira la
proyección), ignora «Sin revisar», reporta el IE3 resultante (validados y con borradores) y guarda las
calificaciones y su promedio en docs/evidence/validacion/. Con --dry-run no escribe nada.
Requiere KEDB_DB_PATH y DATA_PROCESSED_PATH; `import` real necesita Chroma alcanzable (publicación).
"""

import argparse
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from pi_core.config import get_settings
from pi_core.services.kedb_lifecycle import KedbLifecycle
from pi_core.services.kedb_validacion import exportar_planilla, importar_decisiones
from pi_core.storage.kedb_store.store import KedbStore

EVIDENCIA_DIR = ROOT / "docs" / "evidence" / "validacion"


def _tickets(processed: Path) -> list:
    return json.loads((processed / "tickets_all.json").read_text(encoding="utf-8"))


def _pct(medida: dict) -> str:
    valor = medida["valor"]
    cifra = f"{valor * 100:.2f} %" if valor is not None else "sin datos"
    return f"{cifra} ({medida['numerador']:,} / {medida['denominador']:,})"


def cmd_export(args: argparse.Namespace) -> None:
    processed = Path(get_settings().data_processed_path)
    out, filas, total = exportar_planilla(KedbStore(), _tickets(processed), processed, force=args.force)
    print(f"Borradores: {len(filas)} · recurrentes del universo: {total:,}")
    print(f"Cobertura acumulada al final: {filas[-1].cobertura_acumulada_pct:.2f} %")
    print("Muestra de calidad:")
    for f in (f for f in filas if f.muestra_calidad):
        print(f"  #{f.orden:>3} {f.articulo_id}  {f.categoria}  ·  {f.titulo}")
    print(f"Planilla: {out}")


def cmd_import(args: argparse.Namespace) -> None:
    processed = Path(get_settings().data_processed_path)
    store = KedbStore()
    lifecycle = None
    if not args.dry_run:
        from pi_core.agents.rag.agent import RAGAgent  # noqa: PLC0415
        from pi_core.services.kedb_publisher import KedbPublisher  # noqa: PLC0415

        lifecycle = KedbLifecycle(store, lambda: KedbPublisher(store, RAGAgent()))
    r = importar_decisiones(
        store, _tickets(processed), processed, lifecycle=lifecycle,
        evidencia_dir=EVIDENCIA_DIR, dry_run=args.dry_run,
    )
    modo = "SIMULACIÓN (--dry-run, no se escribió nada)" if args.dry_run else "APLICADO"
    print(f"{modo}")
    print(f"Filas: {r.total} · validar: {len(r.validados)} · rechazar: {len(r.rechazados)} · "
          f"sin revisar: {r.sin_revisar} · ya procesados (se omiten): {len(r.ya_procesados)}")
    etiqueta = "IE3 resultante" if not args.dry_run else "IE3 si se aplicara"
    print(f"{etiqueta} (validados):          {_pct(r.ie3)}")
    print(f"{etiqueta} (con borradores):     {_pct(r.ie3['con_borradores'])}  [informativo]")
    if r.calificaciones:
        print(f"Calificaciones: {len(r.calificaciones)} · promedio {r.promedio:.2f} / 5")
    else:
        print("Calificaciones: ninguna todavía")
    if r.evidencia:
        print(f"Evidencia: {r.evidencia}")


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = parser.add_subparsers(dest="command", required=True)
    p = sub.add_parser("export", help="Generar la planilla de validación")
    p.add_argument("--force", action="store_true", help="Sobrescribir aunque ya tenga decisiones")
    p.set_defaults(func=cmd_export)
    p = sub.add_parser("import", help="Aplicar las decisiones del experto")
    p.add_argument("--dry-run", action="store_true", help="Reportar sin escribir")
    p.set_defaults(func=cmd_import)
    args = parser.parse_args()
    args.func(args)


if __name__ == "__main__":
    main()
