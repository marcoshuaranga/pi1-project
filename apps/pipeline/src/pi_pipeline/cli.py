"""Pipeline CLI for batch jobs (docker compose run pipeline ...)."""

import argparse
import sys
from pathlib import Path

from pi_core.config import get_settings
from pi_pipeline.ingest.pipeline import IngestionPipeline


def main():
    parser = argparse.ArgumentParser(description="PI1 Data Pipeline")
    sub = parser.add_subparsers(dest="command", required=True)

    sub.add_parser("extract", help="Extract sample from raw xlsx")
    sub.add_parser("anonymize", help="Anonymize extracted sample")
    sub.add_parser("ingest", help="Normalize and create splits")
    sub.add_parser("embed", help="Generate embeddings in ChromaDB")
    sub.add_parser("full", help="Run full pipeline")
    synth = sub.add_parser(
        "synthetic",
        help="Generate a SYNTHETIC GLPI export (no real data) so the pipeline can run without it",
    )
    synth.add_argument("--n", type=int, default=600, help="number of tickets (default 600)")
    synth.add_argument("--seed", type=int, default=42)
    synth.add_argument("--output", default=None, help="destination .xlsx (default: data/raw/)")
    synth.add_argument("--force", action="store_true", help="overwrite an existing file")

    args = parser.parse_args()

    if args.command == "synthetic":
        # Antes de construir el pipeline: no necesita Chroma ni embeddings.
        from pi_pipeline.synthetic import write_synthetic_glpi

        default = Path("/data/raw") if Path("/data/raw").exists() else Path("data/raw")
        target = Path(args.output) if args.output else default / "Tickets_Consolidados.xlsx"
        try:
            out = write_synthetic_glpi(target, n=args.n, seed=args.seed, force=args.force)
        except FileExistsError as exc:
            print(f"ERROR: {exc}", file=sys.stderr)
            sys.exit(1)
        print(f"Export sintético escrito en {out} ({args.n} tickets, semilla {args.seed})")
        return

    settings = get_settings()
    pipeline = IngestionPipeline(settings)
    raw_path = Path("/data/raw/Tickets_Consolidados.xlsx")

    if not raw_path.exists():
        raw_path = Path("data/raw/Tickets_Consolidados.xlsx")

    if args.command == "extract":
        if not raw_path.exists():
            print(f"ERROR: No se encontró {raw_path}", file=sys.stderr)
            sys.exit(1)
        df = pipeline.run_extract_sample(str(raw_path))
        print(f"Sample extraída: {len(df)} tickets")

    elif args.command == "anonymize":
        df = pipeline.run_anonymize()
        print(f"Anonimizados: {len(df)} tickets")

    elif args.command == "ingest":
        tickets = pipeline.run_ingest()
        print(f"Ingestados: {len(tickets)} tickets")

    elif args.command == "embed":
        count = pipeline.run_embeddings()
        print(f"Embeddings generados: {count}")

    elif args.command == "full":
        if not raw_path.exists():
            print(f"ERROR: No se encontró {raw_path}", file=sys.stderr)
            sys.exit(1)
        result = pipeline.run_full(str(raw_path))
        print(f"Pipeline completo: {result}")


if __name__ == "__main__":
    main()
