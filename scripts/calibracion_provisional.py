"""Calibración provisional de umbrales (PI-56) — proxy (golden set sin confirmación experta).

No modifica código ni configuración: replica fuera de línea la lógica vigente del Clasificador
(C3), del Agente RAG (ADR-0012), del Generador KEDB (ADR-0007) y del Priorizador (C4) y barre
sus umbrales sobre el golden set actual (`golden_set_sample.json`, mismo universo que C9).

Sin llamadas a servicios externos: el vector de consulta de cada ticket del golden set es el
embedding cacheado de su título normalizado (`kedb_title_embeddings.sqlite3`, Azure
text-embedding-3-small, el mismo espacio del índice). C9 embebe el título sin normalizar, así
que el script reproduce primero el punto de operación vigente y lo compara con la corrida de C9
(`evaluation_results_golden.json`) para declarar la desviación.

Uso (dentro del contenedor worker, que alcanza Chroma), en dos pasos por memoria:
    docker exec -i pi-app-worker-1 /app/.venv/bin/python - < scripts/calibracion_provisional.py
    docker exec -i -e SOLO_CLUSTERING=1 pi-app-worker-1 /app/.venv/bin/python - < scripts/calibracion_provisional.py
(REUSAR_RAW=1 reanaliza la extracción guardada sin volver a consultar Chroma.)
Escribe `calibracion_provisional_raw.json` y `calibracion_provisional_resultados.json` en
DATA_PROCESSED_PATH.
"""

from __future__ import annotations

import json
import re
import sqlite3
import struct
from collections import Counter, defaultdict
from datetime import UTC, datetime
from pathlib import Path

import numpy as np
from sklearn.metrics import f1_score

from pi_core.config import get_settings
from pi_core.constants import FUERA_TOP9, PRIORIDADES
from pi_core.normalization import normalize_ticket_title

ETIQUETA = "proxy (golden set sin confirmación experta)"
EMBEDDING_SPACE = "azure:text-embedding-3-small:1536"
N_CLASIF = 30  # vecinos pedidos al índice de entrenamiento (el Clasificador usa 15)
N_RAG = 200  # top_k * _OVERFETCH del retriever
UMBRALES_CHARS = (0, 20, 40, 60, 80, 100, 120, 150, 200, 300)
TOP_K = 5

settings = get_settings()
PROCESSED = Path(settings.data_processed_path)


# ---------------------------------------------------------------- utilidades (copias de la lógica)
def _norm(texto: str | None) -> str:
    return " ".join((texto or "").lower().split())


_COPIA_RE = re.compile(r"\s*\(copia[^)]*\)", re.IGNORECASE)


def _titulo_base(titulo: str | None) -> str:
    return _norm(_COPIA_RE.sub("", titulo or ""))


def _cargar_vectores(titulos: list[str]) -> dict[str, list[float]]:
    out: dict[str, list[float]] = {}
    with sqlite3.connect(PROCESSED / "kedb_title_embeddings.sqlite3") as con:
        for i in range(0, len(titulos), 500):
            lote = titulos[i : i + 500]
            marcas = ",".join("?" for _ in lote)
            for t, blob in con.execute(
                f"SELECT title, vector FROM title_embeddings "
                f"WHERE embedding_space = ? AND title IN ({marcas})",
                [EMBEDDING_SPACE, *lote],
            ):
                out[t] = list(struct.unpack(f"<{len(blob) // 4}f", blob))
    return out


def clasificar(vecinos: list[dict], k: int = 15) -> tuple[str, float]:
    """ClassifierAgent.classify sobre los k primeros vecinos (voto ponderado por similitud)."""
    votos: Counter = Counter()
    for v in vecinos[:k]:
        if v["categoria"]:
            votos[v["categoria"]] += v["sim"]
    if not votos:
        return "", 0.5
    top = votos.most_common(1)[0][0]
    total = sum(votos.values())
    return top, min(0.99, votos[top] / total if total else 0.5)


def top5_rag(cands: list[dict], min_chars: int, excluir: str | None, sol_origen: str | None,
             titulo_origen: str, k: int = TOP_K) -> list[dict]:
    """RAGRetriever.retrieve sin KEDB (0 artículos validados indexados): filtro de solución rica,
    descarte de copias GLPI del origen, orden por score y deduplicación por id y por texto."""
    clave_origen = _norm(sol_origen)
    vistos_id: set[str] = {excluir} if excluir else set()
    vistos_txt: set[str] = set()
    out = []
    pool = [c for c in cands if c["solucion_len"] >= min_chars]
    pool.sort(key=lambda c: c["score"], reverse=True)
    for c in pool:
        if (clave_origen and c["sol_key"] == clave_origen
                and _titulo_base(c["titulo"]) == _titulo_base(titulo_origen)):
            continue
        if c["id"] in vistos_id or (c["sol_key"] and c["sol_key"] in vistos_txt):
            continue
        vistos_id.add(c["id"])
        if c["sol_key"]:
            vistos_txt.add(c["sol_key"])
        out.append(c)
        if len(out) >= k:
            break
    return out


# ---------------------------------------------------------------------------------- extracción
def extraer() -> dict:
    from pi_core.storage.vector_db.client import get_kedb_collection, get_tickets_collection

    golden = json.loads((PROCESSED / "golden_set_sample.json").read_text(encoding="utf-8"))
    ids_golden = {e["ticket_id"] for e in golden}
    tickets = {
        t["ticket_id"]: t
        for t in json.loads((PROCESSED / "tickets_eval.json").read_text(encoding="utf-8"))
        if t["ticket_id"] in ids_golden
    }
    titulos = sorted({normalize_ticket_title(t["titulo_anon"]) for t in tickets.values()})
    vectores = _cargar_vectores(titulos)

    col = get_tickets_collection(settings)
    kedb = get_kedb_collection(settings)
    filas = []
    for e in golden:
        t = tickets.get(e["ticket_id"])
        gold = e.get("categoria_gold")
        if not t or not gold or not t.get("titulo_anon"):
            continue
        fila = {"ticket_id": e["ticket_id"], "gold": gold, "titulo": t["titulo_anon"],
                "solucion_anon": t.get("solucion_anon"),
                "prioridad_original": t.get("prioridad_original"),
                "categoria_glpi": t.get("categoria_top9")}
        if gold == FUERA_TOP9:
            filas.append({**fila, "fuera_top9": True})
            continue
        vec = vectores.get(normalize_ticket_title(t["titulo_anon"]))
        if vec is None:
            filas.append({**fila, "sin_vector": True})
            continue
        try:
            r = col.query(query_embeddings=[vec], n_results=N_CLASIF, where={"split": "train"},
                          include=["metadatas", "distances"])
            fila["vecinos_train"] = [
                {"categoria": m.get("categoria", ""), "sim": 1.0 - d}
                for m, d in zip(r["metadatas"][0], r["distances"][0], strict=False)
            ]
            fila["candidatos"] = {}
            for c in UMBRALES_CHARS:
                # misma consulta que el retriever (200 vecinos con filtro), con el umbral barrido
                filtro = {"solucion_len": {"$gte": c}} if c else None
                r = col.query(query_embeddings=[vec], n_results=N_RAG if c else 100, where=filtro,
                              include=["metadatas", "distances"])
                fila["candidatos"][c] = [
                    {"id": i, "score": round(1.0 - d, 3), "categoria": m.get("categoria"),
                     "titulo": m.get("titulo"), "sol_key": _norm(m.get("solucion")) or None,
                     "solucion_len": int(m.get("solucion_len") or 0),
                     "solucion_rica": m.get("solucion_rica") is True}
                    for i, m, d in zip(r["ids"][0], r["metadatas"][0], r["distances"][0],
                                       strict=False)
                ]
        except Exception as exc:  # como C9: se omite y se reporta
            filas.append({**fila, "error_recuperacion": str(exc)[:200]})
            continue
        filas.append(fila)
    raw = {"etiqueta": ETIQUETA, "fecha": datetime.now(UTC).isoformat(),
           "embedding_space": EMBEDDING_SPACE, "kedb_indexados": kedb.count(),
           "tickets_indexados": col.count(), "filas": filas}
    (PROCESSED / "calibracion_provisional_raw.json").write_text(
        json.dumps(raw, ensure_ascii=False), encoding="utf-8")
    return raw


# ---------------------------------------------------------------------------------- barridos
def barrido_confianza(filas: list[dict]) -> dict:
    y_true, y_pred, conf = [], [], []
    for f in filas:
        cat, c = clasificar(f["vecinos_train"])
        y_true.append(f["gold"]); y_pred.append(cat); conf.append(c)
    y_true, y_pred, conf = np.array(y_true), np.array(y_pred), np.array(conf)
    ok = y_true == y_pred
    n, errores = len(ok), int((~ok).sum())
    tabla = []
    for tau in np.round(np.arange(0.30, 0.96, 0.05), 2):
        cubre = conf >= tau  # no se resalta (confianza estrictamente bajo el umbral = baja)
        marc = ~cubre
        prec_cub = float(ok[cubre].mean()) if cubre.any() else None
        f1_cub = (float(f1_score(y_true[cubre], y_pred[cubre], average="macro", zero_division=0))
                  if cubre.any() else None)
        tp = int((marc & ~ok).sum())  # errores que quedan resaltados
        p_alerta = tp / marc.sum() if marc.sum() else 0.0
        r_alerta = tp / errores if errores else 0.0
        f1_alerta = 2 * p_alerta * r_alerta / (p_alerta + r_alerta) if p_alerta + r_alerta else 0.0
        tabla.append({"umbral": float(tau), "cobertura": round(float(cubre.mean()), 4),
                      "exactitud_no_resaltados": None if prec_cub is None else round(prec_cub, 4),
                      "f1_macro_no_resaltados": None if f1_cub is None else round(f1_cub, 4),
                      "resaltados": int(marc.sum()),
                      "precision_alerta": round(p_alerta, 4), "recall_alerta": round(r_alerta, 4),
                      "f1_alerta": round(f1_alerta, 4)})
    # k del kNN (fijo en el código: n_results=15), solo informativo
    knn = []
    for k in (5, 10, 15, 20, 30):
        pred = [clasificar(f["vecinos_train"], k)[0] for f in filas]
        knn.append({"k": k, "f1_macro": round(float(f1_score(y_true, pred, average="macro",
                                                                 zero_division=0)), 4),
                    "exactitud": round(float(np.mean(np.array(pred) == y_true)), 4)})
    return {"muestra": n, "errores": errores,
            "f1_macro_global": round(float(f1_score(y_true, y_pred, average="macro",
                                                    zero_division=0)), 4),
            "exactitud_global": round(float(ok.mean()), 4),
            "cuantiles_confianza": {q: round(float(np.quantile(conf, q)), 3)
                                    for q in (0.1, 0.25, 0.5, 0.75, 0.9)},
            "confianza_media_aciertos": round(float(conf[ok].mean()), 4),
            "confianza_media_errores": round(float(conf[~ok].mean()), 4) if errores else None,
            "tabla": tabla, "knn_k": knn}


def barrido_solucion_rica(filas: list[dict]) -> dict:
    tabla = []
    for c in UMBRALES_CHARS:
        exact = cat = prec = llenos = 0
        largo = []
        for f in filas:
            con_propio = top5_rag(f["candidatos"][c], c, None, None, f["titulo"])
            sin_propio = top5_rag(f["candidatos"][c], c, f["ticket_id"], f["solucion_anon"],
                                  f["titulo"])
            exact += any(s["id"] == f["ticket_id"] for s in con_propio)
            mismas = [s for s in sin_propio if s["categoria"] == f["gold"]]
            cat += bool(mismas)
            prec += len(mismas) / len(sin_propio) if sin_propio else 0.0
            llenos += len(sin_propio) == TOP_K
            largo += [s["solucion_len"] for s in sin_propio]
        n = len(filas)
        tabla.append({"min_chars": c, "recall5_ticket_exacto": round(exact / n, 4),
                      "recall5_categoria": round(cat / n, 4),
                      "precision5_categoria": round(prec / n, 4),
                      "cobertura_top5_completo": round(llenos / n, 4),
                      "mediana_largo_solucion": int(np.median(largo)) if largo else 0})
    # Recall@k con el umbral vigente (80), informativo
    rk = []
    for k in (1, 3, 5, 10):
        e = sum(any(s["id"] == f["ticket_id"] for s in top5_rag(
            f["candidatos"][80], 80, None, None, f["titulo"], k)) for f in filas)
        ca = sum(any(s["categoria"] == f["gold"] for s in top5_rag(
            f["candidatos"][80], 80, f["ticket_id"], f["solucion_anon"], f["titulo"], k))
            for f in filas)
        rk.append({"k": k, "recall_ticket_exacto": round(e / len(filas), 4),
                   "recall_categoria": round(ca / len(filas), 4)})
    # posición del propio ticket sin filtro (100 vecinos): ¿está en el índice y a qué distancia?
    rango = [next((i for i, c in enumerate(f["candidatos"][0]) if c["id"] == f["ticket_id"]),
                  None) for f in filas]
    presentes = [p for p in rango if p is not None]
    sol_len = [len((f.get("solucion_anon") or "")) for f in filas]
    return {"tabla": tabla, "recall_at_k_umbral_80": rk,
            "propio_en_top100_sin_filtro": len(presentes),
            "propio_en_top1": sum(p == 0 for p in presentes),
            "propio_rank_mediana": int(np.median(presentes)) if presentes else None,
            "golden_con_solucion_>=80": sum(x >= 80 for x in sol_len)}


def distribucion_similitud(filas: list[dict]) -> dict:
    """Escala de similitud consulta-título vs documento-título+solución (contexto de los umbrales
    KEDB, que no se pueden barrer: 0 artículos validados indexados)."""
    top1 = []
    top1_otro = []
    for f in filas:
        ricos = f["candidatos"][80]
        if ricos:
            top1.append(ricos[0]["score"])
        otros = [c for c in ricos if c["id"] != f["ticket_id"]
                 and not (c["sol_key"] and c["sol_key"] == _norm(f["solucion_anon"]))]
        if otros:
            top1_otro.append(otros[0]["score"])
    def resumen(v):
        a = np.array(v)
        return {"n": len(a), **{f"p{int(q*100)}": round(float(np.quantile(a, q)), 3)
                                for q in (0.1, 0.25, 0.5, 0.75, 0.9)},
                **{f"pct_>=_{u}": round(float((a >= u).mean()), 4)
                   for u in (0.6, 0.7, 0.75, 0.8, 0.85, 0.9)}}
    return {"top1_rico": resumen(top1), "top1_rico_sin_propio": resumen(top1_otro)}


def barrido_clustering() -> dict:
    from scipy.cluster.hierarchy import fcluster, linkage
    from scipy.spatial.distance import pdist

    todos = json.loads((PROCESSED / "tickets_all.json").read_text(encoding="utf-8"))
    golden = json.loads((PROCESSED / "golden_set_sample.json").read_text(encoding="utf-8"))
    gold = {e["ticket_id"]: e["categoria_gold"] for e in golden
            if e.get("categoria_gold") and e["categoria_gold"] != FUERA_TOP9}
    grupos: dict[str, list[dict]] = defaultdict(list)
    primera: dict[str, str] = {}
    regs = []
    for t in todos:
        tit = normalize_ticket_title(t.get("titulo_anon"))
        if not tit:
            continue
        grupos[tit].append({"ticket_id": t["ticket_id"], "categoria": t.get("categoria")})
        f = str(t.get("fecha_apertura") or "")
        regs.append((t["ticket_id"], tit, f))
        if f and (tit not in primera or f < primera[tit]):
            primera[tit] = f
    recurrentes = {i for i, tit, f in regs if f and f > primera[tit]}
    del todos
    # vectores directo a numpy (listas de floats Python no caben junto al pdist en 4 GB)
    vec: dict[str, np.ndarray] = {}
    with sqlite3.connect(PROCESSED / "kedb_title_embeddings.sqlite3") as con:
        for t, blob in con.execute("SELECT title, vector FROM title_embeddings "
                                   "WHERE embedding_space = ?", [EMBEDDING_SPACE]):
            if t in grupos:
                vec[t] = np.frombuffer(blob, dtype="<f4")
    titulos = sorted(grupos)
    faltan = [t for t in titulos if t not in vec]
    titulos = [t for t in titulos if t in vec]
    X = np.vstack([vec[t] for t in titulos]).astype(np.float64)
    del vec
    D = pdist(X, metric="cosine")
    del X
    Z = linkage(D, method="average")
    del D
    total_tickets = sum(len(grupos[t]) for t in titulos)
    total_rec = sum(1 for t in titulos for x in grupos[t] if x["ticket_id"] in recurrentes)
    tabla = []
    for d in (0.15, 0.2, 0.25, 0.3, 0.35, 0.4, 0.5):
        labels = fcluster(Z, t=d, criterion="distance")
        fam: dict[int, list[str]] = defaultdict(list)
        for t, l in zip(titulos, labels, strict=True):
            fam[int(l)].append(t)
        # pareja de tickets del golden set: ¿misma familia? vs ¿misma categoría gold?
        fam_de = {}
        for l, ts in fam.items():
            for t in ts:
                for x in grupos[t]:
                    if x["ticket_id"] in gold:
                        fam_de[x["ticket_id"]] = l
        ids = sorted(fam_de)
        tp = fp = fn = 0
        for i in range(len(ids)):
            for j in range(i + 1, len(ids)):
                misma_fam = fam_de[ids[i]] == fam_de[ids[j]]
                misma_cat = gold[ids[i]] == gold[ids[j]]
                tp += misma_fam and misma_cat
                fp += misma_fam and not misma_cat
                fn += misma_cat and not misma_fam
        p = tp / (tp + fp) if tp + fp else None
        for m in (3, 5, 10):
            eleg, cub, rec, pureza_num, marcadas = 0, 0, 0, 0, 0
            for ts in fam.values():
                tk = [x for t in ts for x in grupos[t]]
                if len(tk) < m:
                    continue
                eleg += 1
                cub += len(tk)
                rec += sum(x["ticket_id"] in recurrentes for x in tk)
                cats = Counter(x.get("categoria") for x in tk if x.get("categoria"))
                mayor = cats.most_common(1)[0][1] if cats else 0
                pureza_num += mayor
                marcadas += (mayor / len(tk) < 0.6) or len(ts) > 30
            tabla.append({"distancia": d, "min_tickets": m, "familias_elegibles": eleg,
                          "cobertura_tickets": round(cub / total_tickets, 4),
                          "cobertura_recurrentes": round(rec / total_rec, 4) if total_rec else None,
                          "pureza_categoria_glpi": round(pureza_num / cub, 4) if cub else None,
                          "familias_marcadas_coherencia": marcadas,
                          "pares_golden_precision": None if p is None else round(p, 4),
                          "pares_golden_tp": tp})
    return {"titulos": len(titulos), "titulos_sin_vector": len(faltan),
            "tickets": total_tickets, "recurrentes": total_rec, "tabla": tabla}


def barrido_prioridad(filas_todas: list[dict]) -> dict:
    from pi_core.agents.prioritizer.agent import PrioritizerAgent

    agente = PrioritizerAgent()
    scores = []
    orig = []
    for f in filas_todas:
        cat = f["gold"] if f["gold"] != FUERA_TOP9 else (f.get("categoria_glpi") or "")
        scores.append(agente.prioritize(f["titulo"], cat)["score"])
        orig.append(f.get("prioridad_original"))
    s = np.array(scores)

    def dist(cortes):
        alto, medio, bajo = cortes
        etiquetas = np.where(s >= alto, PRIORIDADES[3], np.where(
            s >= medio, PRIORIDADES[2], np.where(s >= bajo, PRIORIDADES[1], PRIORIDADES[0])))
        c = Counter(etiquetas.tolist())
        return {k: round(v / len(s), 4) for k, v in sorted(c.items())}

    escenarios = {"vigente (0.75/0.55/0.35)": (0.75, 0.55, 0.35)}
    q = np.quantile(s, [0.95, 0.70, 0.15])
    escenarios[f"cuantiles 95/70/15 ({q[0]:.3f}/{q[1]:.3f}/{q[2]:.3f})"] = tuple(q)
    return {"n": len(s), "score_valores_distintos": len(set(scores)),
            "cuantiles_score": {p: round(float(np.quantile(s, p)), 3)
                                for p in (0.05, 0.25, 0.5, 0.75, 0.95)},
            "prioridad_original": dict(Counter(orig)),
            "escenarios": {k: dist(v) for k, v in escenarios.items()}}


def _cargar_raw() -> dict:
    """Reutiliza la extracción previa (claves de umbral vuelven a int)."""
    raw = json.loads((PROCESSED / "calibracion_provisional_raw.json").read_text(encoding="utf-8"))
    for f in raw["filas"]:
        if "candidatos" in f:
            f["candidatos"] = {int(k): v for k, v in f["candidatos"].items()}
    return raw


def main() -> None:
    import os

    if os.environ.get("SOLO_CLUSTERING") == "1":  # paso aparte: el raw + pdist no caben juntos
        ruta = PROCESSED / "calibracion_provisional_resultados.json"
        res = json.loads(ruta.read_text(encoding="utf-8"))
        res["clustering_kedb"] = barrido_clustering()
        ruta.write_text(json.dumps(res, ensure_ascii=False, indent=2), encoding="utf-8")
        print(json.dumps(res["clustering_kedb"], ensure_ascii=False, indent=2))
        return
    raw = _cargar_raw() if os.environ.get("REUSAR_RAW") == "1" else extraer()
    filas_todas = raw["filas"]
    filas = [f for f in filas_todas if "candidatos" in f and not f.get("error_recuperacion")]
    c9 = json.loads((PROCESSED / "evaluation_results_golden.json").read_text(encoding="utf-8"))
    res = {
        "etiqueta": ETIQUETA,
        "fecha": datetime.now(UTC).isoformat(),
        "metodo_vector_consulta": "embedding cacheado del título normalizado (sin API externa)",
        "kedb_validados_indexados": raw["kedb_indexados"],
        "tickets_indexados": raw["tickets_indexados"],
        "muestra": len(filas),
        "fuera_top9": sum(1 for f in filas_todas if f.get("fuera_top9")),
        "sin_vector": sum(1 for f in filas_todas if f.get("sin_vector")),
        "errores_recuperacion": sum(1 for f in filas_todas if f.get("error_recuperacion")),
        "c9_referencia": {k: c9.get(k) for k in ("f1_macro", "recall_at_5",
                                                 "recall_at_5_categoria",
                                                 "precision_at_5_categoria", "muestra",
                                                 "fecha_calculo")},
        "confianza_clasificador": barrido_confianza(filas),
        "rag_min_solucion_chars": barrido_solucion_rica(filas),
        "escala_similitud": distribucion_similitud(filas),
        "priorizador": barrido_prioridad(filas_todas),
    }
    (PROCESSED / "calibracion_provisional_resultados.json").write_text(
        json.dumps(res, ensure_ascii=False, indent=2), encoding="utf-8")
    print(json.dumps(res, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
