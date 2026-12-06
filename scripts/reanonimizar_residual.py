"""Segunda pasada de anonimización sobre el texto ya anonimizado (remedia la auditoría de PII residual).

No lee el dato crudo: parte de `_titulo_anon` y `_solucion_anon` de `sample_anonymized.parquet` y aplica las
reglas nuevas del anonimizador (tratamientos, credenciales, usuarios de red) más los nombres propios (con
mayúscula inicial) que el NER sí marca al volver a pasar. Después propaga el cambio a:

- `tickets_{all,train,eval,holdout}.json` (campos `titulo_anon` y `solucion_anon`),
- la colección Chroma `tickets` (re-embebe y hace upsert solo de los tickets cuyo texto cambió).

Antes de escribir hace un respaldo en `data/processed/backup_pre_reanonimizacion_<fecha>/`. El informe
solo contiene conteos e identificadores de ticket, nunca texto.

    uv run python scripts/reanonimizar_residual.py [--dry-run] [SALIDA.json]
"""

import json
import shutil
import sys
import time
from datetime import date
from pathlib import Path

import pandas as pd

from pi_core.anonymize.anonymizer import MTC_ENTITIES, Anonymizer, get_anonymizer
from pi_core.config import get_settings
from pi_core.enrich.reindex import reindex_ticket_resolutions

PARQUET = "sample_anonymized.parquet"
JSONS = ["tickets_all.json", "tickets_train.json", "tickets_eval.json", "tickets_holdout.json"]
MAX_NER = 3000  # el auditor revisa los primeros 3000 caracteres; aquí se limpia todo el texto


def log(*a) -> None:
    print(time.strftime("%H:%M:%S"), *a, file=sys.stderr, flush=True)


class Limpiador:
    def __init__(self) -> None:
        self.reglas = Anonymizer(load_model=False)
        self.nlp = get_anonymizer().nlp
        assert self.nlp is not None, "spaCy es_core_news_lg no está disponible"
        self.cache: dict[str, str] = {}

    def limpiar(self, texto: str) -> str:
        if not texto or not isinstance(texto, str):
            return texto
        if texto in self.cache:
            return self.cache[texto]
        t = self.reglas.anonymize(texto).text
        doc = self.nlp(t[:MAX_NER])
        tramos = []
        for ent in doc.ents:
            v = ent.text.strip()
            if ent.label_ != "PER" or "[" in v or v.endswith(".") or len(v) < 3 or not v[0].isupper():
                continue
            if v.lower() in MTC_ENTITIES:
                continue
            tramos.append((ent.start_char, ent.end_char))
        for ini, fin in sorted(tramos, reverse=True):
            t = t[:ini] + "[NOMBRE]" + t[fin:]
        self.cache[texto] = t
        return t


def main() -> None:
    args = [a for a in sys.argv[1:] if not a.startswith("--")]
    dry = "--dry-run" in sys.argv
    salida = Path(args[0]) if args else None
    settings = get_settings()
    base = Path(settings.data_processed_path)

    df = pd.read_parquet(base / PARQUET)
    lim = Limpiador()
    cambios: dict[str, dict[str, str]] = {}  # ticket_id -> {campo: texto nuevo}
    nuevas = {"_titulo_anon": [], "_solucion_anon": []}
    for i, fila in enumerate(df[["_ticket_id", "_titulo_anon", "_solucion_anon"]].itertuples(index=False), 1):
        tid = str(fila[0])
        for col, valor in (("_titulo_anon", fila[1]), ("_solucion_anon", fila[2])):
            nuevo = lim.limpiar(valor) if isinstance(valor, str) else valor
            nuevas[col].append(nuevo)
            if nuevo != valor:
                cambios.setdefault(tid, {})[col] = nuevo
        if i % 10000 == 0:
            log(f"{i}/{len(df)} tickets revisados, {len(cambios)} con cambios")
    log(f"tickets con cambios: {len(cambios)}")

    informe = {
        "fecha": date.today().isoformat(),
        "dry_run": dry,
        "tickets_revisados": int(len(df)),
        "tickets_modificados": len(cambios),
        "campos_modificados": {
            "titulo": sum("_titulo_anon" in c for c in cambios.values()),
            "solucion": sum("_solucion_anon" in c for c in cambios.values()),
        },
        "ticket_ids": sorted(cambios)[:500],
    }
    if dry or not cambios:
        print(json.dumps(informe, indent=2, ensure_ascii=False))
        return

    respaldo = base / f"backup_pre_reanonimizacion_{date.today().isoformat()}"
    respaldo.mkdir(exist_ok=True)
    for nombre in [PARQUET, *JSONS]:
        if (base / nombre).exists() and not (respaldo / nombre).exists():
            shutil.copy2(base / nombre, respaldo / nombre)
    log("respaldo en", respaldo)

    for col in nuevas:
        df[col] = nuevas[col]
    df.to_parquet(base / PARQUET, index=False)

    reindexar: list[dict] = []
    for nombre in JSONS:
        ruta = base / nombre
        datos = json.loads(ruta.read_text(encoding="utf-8"))
        tocados = 0
        for t in datos:
            c = cambios.get(str(t.get("ticket_id")))
            if not c:
                continue
            if "_titulo_anon" in c:
                t["titulo_anon"] = c["_titulo_anon"]
            if "_solucion_anon" in c:
                t["solucion_anon"] = c["_solucion_anon"]
                t["longitud_solucion"] = len(c["_solucion_anon"])
            tocados += 1
            if nombre == "tickets_all.json" and t.get("tiene_solucion"):
                reindexar.append(t)
        ruta.write_text(json.dumps(datos, ensure_ascii=False, indent=2, default=str), encoding="utf-8")
        log(f"{nombre}: {tocados} tickets actualizados")

    informe["reindexados_en_chroma"] = reindex_ticket_resolutions(reindexar, settings=settings)
    log("Chroma: tickets reindexados", informe["reindexados_en_chroma"])
    texto = json.dumps(informe, indent=2, ensure_ascii=False)
    if salida:
        salida.write_text(texto + "\n", encoding="utf-8")
    print(texto)


if __name__ == "__main__":
    main()
