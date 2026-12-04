"""C2 — Ingestion: normalize, split, embed, load ChromaDB."""

import json
from datetime import UTC, datetime
from pathlib import Path

import pandas as pd

from pi_core.anonymize.anonymizer import Anonymizer, validate_anonymized_texts
from pi_core.config import Settings, get_settings
from pi_core.enrich.reindex import construir_registro_ticket
from pi_core.schemas import Ticket
from pi_core.services.embeddings import EmbeddingService
from pi_core.storage.vector_db.client import get_tickets_collection
from pi_pipeline.ingest.normalize import (
    assign_split,
    extract_sample,
    load_glpi_excel,
    parse_date,
)


def _find_column(df: pd.DataFrame, candidates: list[str]) -> str | None:
    cols_lower = {c.lower(): c for c in df.columns}
    for cand in candidates:
        for col_lower, col_orig in cols_lower.items():
            if cand in col_lower:
                return col_orig
    return None


class IngestionPipeline:
    def __init__(self, settings: Settings | None = None):
        self.settings = settings or get_settings()
        self.anonymizer = Anonymizer()
        # Pipeline may use disk cache for resume; still skip if file is multi-GB.
        self.embedder = EmbeddingService(self.settings, load_disk_cache=True)
        self.output_dir = Path(self.settings.data_processed_path)
        self.output_dir.mkdir(parents=True, exist_ok=True)

    def run_extract_sample(self, raw_path: str) -> pd.DataFrame:
        df = load_glpi_excel(raw_path)
        sample = extract_sample(df)
        out = self.output_dir / "sample_raw.parquet"
        sample.to_parquet(out, index=False)
        return sample

    def run_anonymize(self, sample_path: str | None = None) -> pd.DataFrame:
        path = Path(sample_path or self.output_dir / "sample_raw.parquet")
        df = pd.read_parquet(path)
        anon_titles = []
        anon_solutions = []
        for _, row in df.iterrows():
            anon_titles.append(self.anonymizer.anonymize(str(row.get("_titulo", ""))).text)
            anon_solutions.append(self.anonymizer.anonymize(str(row.get("_solucion", ""))).text)
        validate_anonymized_texts(anon_titles + anon_solutions)
        df["_titulo_anon"] = anon_titles
        df["_solucion_anon"] = anon_solutions
        out = self.output_dir / "sample_anonymized.parquet"
        df.to_parquet(out, index=False)
        return df

    def run_ingest(self, anon_path: str | None = None) -> list[Ticket]:
        path = Path(anon_path or self.output_dir / "sample_anonymized.parquet")
        df = pd.read_parquet(path)
        # The parquet may predate the run_anonymize gate; re-check before splits/embeddings.
        validate_anonymized_texts(
            [str(v) for v in df.get("_titulo_anon", [])]
            + [str(v) for v in df.get("_solucion_anon", [])]
        )

        fecha_col = _find_column(df, ["fecha", "apertura", "cierre", "date"])
        tickets: list[Ticket] = []
        records = []

        for _, row in df.iterrows():
            fecha = parse_date(row[fecha_col]) if fecha_col and fecha_col in df.columns else None
            split = assign_split(fecha)
            sol = str(row.get("_solucion_anon", ""))
            ticket = Ticket(
                ticket_id=str(row["_ticket_id"]),
                fecha_apertura=fecha,
                categoria=row.get("_categoria_top9"),
                categoria_top9=row.get("_categoria_top9"),
                titulo_anon=str(row.get("_titulo_anon", "")),
                solucion_anon=sol,
                tiene_solucion=len(sol) > 10,
                longitud_solucion=len(sol),
                estado="cerrado",
                split=split,
            )
            tickets.append(ticket)
            records.append(ticket.model_dump(mode="json"))

        # Save canonical JSON splits
        for split_name in ("train", "eval", "holdout"):
            split_data = [t for t in records if t.get("split") == split_name]
            (self.output_dir / f"tickets_{split_name}.json").write_text(
                json.dumps(split_data, ensure_ascii=False, indent=2, default=str),
                encoding="utf-8",
            )

        (self.output_dir / "tickets_all.json").write_text(
            json.dumps(records, ensure_ascii=False, indent=2, default=str),
            encoding="utf-8",
        )
        return tickets

    def run_embeddings(self, tickets: list[Ticket] | None = None) -> int:
        if tickets is None:
            data = json.loads((self.output_dir / "tickets_all.json").read_text(encoding="utf-8"))
            tickets = [Ticket(**t) for t in data]

        collection = get_tickets_collection(self.settings)
        texts = []
        ids = []
        metadatas = []
        cache_keys = []
        for t in tickets:
            if not t.tiene_solucion:
                continue
            # ADR-0012: se indexa la solución original anonimizada, sin plantillas.
            text, meta = construir_registro_ticket(
                ticket_id=t.ticket_id,
                titulo=t.titulo_anon or "",
                solucion=t.solucion_anon,
                categoria=t.categoria_top9,
                split=t.split,
                min_solucion_chars=self.settings.rag_min_solucion_chars,
            )
            texts.append(text)
            ids.append(t.ticket_id)
            cache_keys.append(t.ticket_id)
            metadatas.append(meta)

        batch_size = self.settings.batch_size
        total = 0
        total_batches = (len(texts) + batch_size - 1) // batch_size
        rica = sum(1 for m in metadatas if m["solucion_rica"])
        print(f"Tickets a indexar: {len(texts)} (solucion_rica true: {rica}, false: {len(texts) - rica})")
        for i in range(0, len(texts), batch_size):
            batch_num = i // batch_size + 1
            batch_texts = texts[i : i + batch_size]
            batch_ids = ids[i : i + batch_size]
            batch_meta = metadatas[i : i + batch_size]
            batch_keys = cache_keys[i : i + batch_size]
            print(f"Embeddings lote {batch_num}/{total_batches} ({len(batch_ids)} tickets)...")
            vectors = self.embedder.embed_batch(batch_texts, cache_keys=batch_keys)
            collection.upsert(
                ids=batch_ids,
                embeddings=vectors,
                documents=batch_texts,
                metadatas=batch_meta,
            )
            total += len(batch_ids)
            print(f"  → {total}/{len(texts)} indexados en ChromaDB")

        manifest = {
            "total_embedded": total,
            "generated_at": datetime.now(UTC).isoformat(),
            "provider": self.settings.embedding_provider,
            "model": self.settings.embedding_model,
        }
        (self.output_dir / "embeddings_manifest.json").write_text(
            json.dumps(manifest, indent=2), encoding="utf-8"
        )
        return total

    def run_full(self, raw_path: str) -> dict:
        self.run_extract_sample(raw_path)
        self.run_anonymize()
        tickets = self.run_ingest()
        count = self.run_embeddings(tickets)
        return {"tickets": len(tickets), "embedded": count}
