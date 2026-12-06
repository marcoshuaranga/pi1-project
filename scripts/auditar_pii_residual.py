"""Auditoría de PII residual (PRD §7.1, SC-004) sobre el texto ya anonimizado.

Lee SOLO `_titulo_anon` y `_solucion_anon` de `sample_anonymized.parquet`; nunca las columnas crudas.
Dos comprobaciones independientes del anonimizador original:

1. Regex estructurados (`PII_PATTERNS`: correo, DNI, IP, teléfono) sobre el texto anonimizado.
2. NER de spaCy (`es_core_news_lg`) sobre el texto anonimizado: entidades `PER` que sobreviven y no son
   entidades públicas del MTC. Es una cota superior: incluye falsos positivos (p. ej. cargos o marcas).

3. Regla por tratamiento (Srta., Sra., Ing., Dr., Don...) seguido de una palabra que no es vocabulario común del
   corpus: detecta nombres que el NER no marcó. Independiente del modelo.
4. Credenciales en claro (clave:, contraseña:, password:) con su valor.

El JSON de salida guarda solo conteos y `ticket_id`; nunca el texto de las coincidencias. Los ejemplos
(para revisión manual) se imprimen por la salida de error.

    uv run python scripts/auditar_pii_residual.py [SALIDA.json] [N_MAX]
"""

import json
import os
import re
import sys
import time
from collections import Counter
from datetime import date
from pathlib import Path

import pandas as pd

from pi_core.anonymize.anonymizer import MTC_ENTITIES, PII_PATTERNS, get_anonymizer
from pi_core.config import get_settings

COLUMNAS = ["_ticket_id", "_titulo_anon", "_solucion_anon"]
MAX_CARACTERES = 3000
TOKENS = re.compile(r"\[(?:CORREO|DNI|IP|TELEFONO|NOMBRE)\]")
TRATAMIENTO = re.compile(r"\b(?:srta|sra|sr|ing|lic|dr|dra|arq|abog|don|doña)\.?\s+([^\W\d_]{3,})", re.I)
CREDENCIAL = re.compile(r"\b(?:clave|contraseña|password|passwd|pwd)\s*[:=]\s*(?!\[)\S{3,}", re.I)
PALABRA = re.compile(r"[A-Za-zÁÉÍÓÚÑáéíóúñ]+")
MIN_USO_COMUN = 20  # una palabra con ≥ 20 usos en minúscula es vocabulario común, no un nombre


def log(*a) -> None:
    print(time.strftime("%H:%M:%S"), *a, file=sys.stderr, flush=True)


def main() -> None:
    salida = Path(sys.argv[1]) if len(sys.argv) > 1 and sys.argv[1] else None
    n_max = int(sys.argv[2]) if len(sys.argv) > 2 else None

    ruta = Path(get_settings().data_processed_path) / "sample_anonymized.parquet"
    df = pd.read_parquet(ruta, columns=COLUMNAS)
    if n_max:
        df = df.head(n_max)
    nlp = get_anonymizer().nlp
    assert nlp is not None, "spaCy es_core_news_lg no está disponible"

    textos: list[tuple[str, str, str]] = []  # (ticket_id, campo, texto)
    for fila in df.itertuples(index=False):
        for campo, valor in (("titulo", fila._1), ("solucion", fila._2)):
            if isinstance(valor, str) and valor.strip():
                textos.append((str(fila._0), campo, valor[:MAX_CARACTERES]))
    log(f"{len(df)} tickets, {len(textos)} textos a auditar")

    regex_por_patron: Counter[str] = Counter()
    tickets_regex: set[str] = set()
    for tid, _campo, texto in textos:
        for patron, token in PII_PATTERNS:
            n = len(re.findall(patron, texto))
            if n:
                regex_por_patron[token] += n
                tickets_regex.add(tid)

    marcadores = Counter()
    for _tid, _campo, texto in textos:
        marcadores.update(TOKENS.findall(texto))

    ner_por_campo: Counter[str] = Counter()
    tickets_ner: set[str] = set()
    frecuentes: Counter[str] = Counter()
    ini = time.time()
    flujo = nlp.pipe((t for _, _, t in textos), batch_size=64, disable=["lemmatizer"])
    for i, ((tid, campo, _), doc) in enumerate(zip(textos, flujo, strict=True), 1):
        for ent in doc.ents:
            if ent.label_ != "PER":
                continue
            valor = ent.text.strip()
            if valor.lower() in MTC_ENTITIES or TOKENS.fullmatch(valor) or "[" in valor:
                continue
            ner_por_campo[campo] += 1
            tickets_ner.add(tid)
            frecuentes[valor.lower()] += 1
        if i % 5000 == 0:
            log(f"NER {i}/{len(textos)} ({time.time() - ini:.0f}s)")

    comunes: Counter[str] = Counter()
    for _tid, _campo, texto in textos:
        comunes.update(w.lower() for w in PALABRA.findall(texto) if w.islower())
    trat_por_campo: Counter[str] = Counter()
    tickets_trat: set[str] = set()
    cred_por_campo: Counter[str] = Counter()
    tickets_cred: set[str] = set()
    for tid, campo, texto in textos:
        for m in TRATAMIENTO.finditer(texto):
            palabra = m.group(1)
            if palabra.lower() in MTC_ENTITIES or comunes[palabra.lower()] >= MIN_USO_COMUN:
                continue
            trat_por_campo[campo] += 1
            tickets_trat.add(tid)
        if CREDENCIAL.search(texto):
            cred_por_campo[campo] += 1
            tickets_cred.add(tid)
    log("tratamiento + palabra poco común:", sum(trat_por_campo.values()), "tickets", len(tickets_trat))
    log("credenciales (clave/contraseña/password con valor):", sum(cred_por_campo.values()), "tickets", len(tickets_cred))
    log("candidatos NER más frecuentes (revisión manual):", frecuentes.most_common(40))
    resultado = {
        "fecha": date.today().isoformat(),
        "commit": os.environ.get("GIT_COMMIT", ""),
        "arbol_limpio": os.environ.get("GIT_DIRTY", "") == "0",
        "alcance": "población completa de sample_anonymized.parquet; solo columnas _titulo_anon y _solucion_anon",
        "tickets_auditados": int(len(df)),
        "textos_auditados": len(textos),
        "marcadores_de_anonimizacion": dict(marcadores),
        "regex_residual": {
            "coincidencias": int(sum(regex_por_patron.values())),
            "por_patron": dict(regex_por_patron),
            "tickets_afectados": len(tickets_regex),
            "ticket_ids": sorted(tickets_regex)[:300],
        },
        "ner_residual": {
            "criterio": "entidad PER de es_core_news_lg en texto ya anonimizado, excluidas las entidades públicas del MTC; cota superior con falsos positivos",
            "entidades": int(sum(ner_por_campo.values())),
            "por_campo": dict(ner_por_campo),
            "tickets_afectados": len(tickets_ner),
            "ticket_ids": sorted(tickets_ner)[:300],
        },
    }
    resultado["tratamiento_seguido_de_nombre"] = {
        "criterio": "srta., sra., sr., ing., lic., dr., dra., arq., abog., don o doña seguido de una palabra que no es vocabulario "
        f"común (< {MIN_USO_COMUN} usos en minúscula en el corpus) ni entidad pública del MTC; los marcadores [NOMBRE] no cuentan",
        "ocurrencias": int(sum(trat_por_campo.values())),
        "por_campo": dict(trat_por_campo),
        "tickets_afectados": len(tickets_trat),
        "ticket_ids": sorted(tickets_trat)[:300],
    }
    resultado["credenciales"] = {
        "criterio": "clave, contraseña, password o pwd seguido de ':' o '=' y un valor (no un marcador)",
        "ocurrencias": int(sum(cred_por_campo.values())),
        "por_campo": dict(cred_por_campo),
        "tickets_afectados": len(tickets_cred),
        "ticket_ids": sorted(tickets_cred)[:300],
    }
    texto = json.dumps(resultado, indent=2, ensure_ascii=False)
    if salida:
        salida.write_text(texto + "\n", encoding="utf-8")
    print(texto)


if __name__ == "__main__":
    main()
