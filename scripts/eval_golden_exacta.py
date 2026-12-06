"""Golden set con búsqueda exacta en memoria sobre la colección de tickets.

Solo sustituye `tickets.query` (mismos vectores, mismo filtro de metadatos, distancia coseno);
el cálculo de métricas es el de pi_core sin cambios. La KEDB (100 artículos) sigue en Chroma.
"""

import contextlib
import io
import json
import random
import sys
import time
from pathlib import Path

import numpy as np

sys.path.insert(0, "/app/scripts")

from pi_core.config import get_settings
from pi_core.constants import FUERA_TOP9
from pi_core.evaluation.metrics import EvaluationFramework

N_COMPARAR = int(sys.argv[1]) if len(sys.argv) > 1 else 4


def log(*a):
    print(time.strftime("%H:%M:%S"), *a, file=sys.__stderr__, flush=True)


class MemoryCollection:
    def __init__(self, col):
        total = col.count()
        ids, metas, m = [], [], None
        # La matriz vive en disco (memmap): juntarla en RAM agotó la memoria de Docker.
        for off in range(0, total, 500):
            r = col.get(limit=500, offset=off, include=["embeddings", "metadatas"])
            v = np.asarray(r["embeddings"], dtype=np.float32)
            v /= np.linalg.norm(v, axis=1, keepdims=True)
            if m is None:
                m = np.lib.format.open_memmap(
                    "/tmp/vectores.npy", mode="w+", dtype=np.float32, shape=(total, v.shape[1])
                )
            m[len(ids) : len(ids) + len(v)] = v
            ids.extend(r["ids"])
            metas.extend(r["metadatas"])
            del r, v
            if off % 10000 == 0:
                m.flush()
                log(f"cargados {len(ids)}/{total}")
        m.flush()
        assert len(ids) == total == len(set(ids)), "carga incompleta o repetida"
        self.ids, self.metas, self.m = ids, metas, m
        self._masks = {}

    def _mask(self, where):
        if not where:
            return None
        assert len(where) == 1, f"filtro no soportado: {where}"
        (k, v), = where.items()
        assert not k.startswith("$") and not isinstance(v, dict), f"filtro no soportado: {where}"
        if (k, v) not in self._masks:
            self._masks[(k, v)] = np.flatnonzero([md.get(k) == v for md in self.metas])
        return self._masks[(k, v)]

    def query(self, query_embeddings, n_results=10, where=None):
        q = np.asarray(query_embeddings[0], dtype=np.float32)
        q /= np.linalg.norm(q)
        sims = self.m @ q
        idx = self._mask(where)
        if idx is None:
            idx = np.arange(len(self.ids))
        s = sims[idx]
        n = min(n_results, len(idx))
        top = np.argpartition(-s, n - 1)[:n]
        top = top[np.argsort(-s[top], kind="stable")]
        sel = idx[top]
        return {
            "ids": [[self.ids[i] for i in sel]],
            "distances": [[float(1.0 - x) for x in s[top]]],
            "metadatas": [[dict(self.metas[i]) for i in sel]],
        }


fw = EvaluationFramework()
chroma = fw.rag.tickets
log("cargando la colección de tickets")
mem = MemoryCollection(chroma)
log("vectores en memoria")

processed = Path(get_settings().data_processed_path)
golden = json.loads((processed / "golden_set_sample.json").read_text(encoding="utf-8"))
tickets = {t["ticket_id"]: t for t in json.loads((processed / "tickets_eval.json").read_text(encoding="utf-8"))}
validos = [
    e for e in golden
    if e.get("categoria_gold") and e["categoria_gold"] != FUERA_TOP9 and e.get("ticket_id") in tickets
]


def salida(col, entry):
    fw.classifier.collection = col
    fw.rag.tickets = col
    t = tickets[entry["ticket_id"]]
    texto = t["titulo_anon"]
    clas = fw.classifier.classify(texto)
    con, sin = fw._retrieve_con_y_sin_propio(texto, entry["ticket_id"], t.get("solucion_anon"))
    return clas["categoria"], [s.articulo_o_ticket_id for s in con], [s.articulo_o_ticket_id for s in sin], sin


comparacion = []
for entry in random.Random(42).sample(validos, N_COMPARAR):
    a = salida(mem, entry)
    ini = time.time()
    b = salida(chroma, entry)
    seg = round(time.time() - ini, 1)
    gold = entry["categoria_gold"]
    fila = {
        "ticket_id": entry["ticket_id"],
        "categoria_igual": a[0] == b[0],
        "top5_comunes": len(set(a[1]) & set(b[1])),
        "top5": len(b[1]),
        "top5_sin_propio_comunes": len(set(a[2]) & set(b[2])),
        "acierto_categoria_igual": any(s.categoria == gold for s in a[3]) == any(s.categoria == gold for s in b[3]),
        "segundos_con_chroma": seg,
    }
    comparacion.append(fila)
    log("comparación", json.dumps(fila))

fw.classifier.collection = mem
fw.rag.tickets = mem

_init = EvaluationFramework.__init__


def _init_memoria(self):
    _init(self)
    self.classifier.collection = mem
    self.rag.tickets = mem
    original, hechos = self.classifier.classify, [0]

    def con_avance(texto):
        hechos[0] += 1
        if hechos[0] % 20 == 0:
            log(f"evaluados {hechos[0]}/{len(validos)}")
        return original(texto)

    self.classifier.classify = con_avance


EvaluationFramework.__init__ = _init_memoria
import export_evaluation_evidence as exportador  # noqa: E402

log("midiendo el golden set")
buf = io.StringIO()
with contextlib.redirect_stdout(buf):
    exportador.main()
texto = buf.getvalue()
evidencia = json.loads(texto[texto.index("{"):])
evidencia["busqueda_tickets"] = (
    "exacta en memoria (coseno, mismos vectores y filtros) en lugar del índice HNSW de Chroma"
)
evidencia["comparacion_con_chroma"] = comparacion
Path("/tmp/golden_exacta.json").write_text(json.dumps(evidencia, indent=2, ensure_ascii=False), encoding="utf-8")
log("LISTO")
print(json.dumps(evidencia, indent=2, ensure_ascii=False), flush=True)
