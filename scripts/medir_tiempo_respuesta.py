"""Mide el tiempo de respuesta del pipeline completo por ticket (anonimizar, clasificar, priorizar, RAG).

Usa el mismo `Orchestrator` que la API (el WebSocket solo agrega la serialización). No persiste nada:
no pasa por `save_ticket` ni encola jobs de KEDB. Los textos son `titulo_anon` de `tickets_eval.json`.
El primer ticket absorbe la carga inicial de modelos e índices: se reporta aparte y no entra en la
mediana ni en el P95.

    uv run python scripts/medir_tiempo_respuesta.py [N] [SALIDA.json]

Requiere los servicios de Chroma y el proveedor de embeddings levantados (en Docker, ejecutar dentro
del contenedor de la API con `.venv/bin/python`).
"""

import json
import os
import random
import statistics
import subprocess
import sys
import time
from datetime import date
from pathlib import Path

from pi_core.agents.orchestrator.graph import Orchestrator
from pi_core.config import get_settings

SEMILLA = 7
REQUISITO_S = 30


def percentil(valores: list[float], q: float) -> float:
    s = sorted(valores)
    k = (len(s) - 1) * q
    f = int(k)
    c = min(f + 1, len(s) - 1)
    return s[f] + (s[c] - s[f]) * (k - f)


def main() -> None:
    n = int(sys.argv[1]) if len(sys.argv) > 1 else 30
    salida = Path(sys.argv[2]) if len(sys.argv) > 2 else None

    processed = Path(get_settings().data_processed_path)
    tickets = json.loads((processed / "tickets_eval.json").read_text(encoding="utf-8"))
    muestra = random.Random(SEMILLA).sample(tickets, n)

    ini = time.perf_counter()
    orquestador = Orchestrator()
    init_s = time.perf_counter() - ini

    tiempos: list[float] = []
    for i, t in enumerate(muestra, 1):
        ini = time.perf_counter()
        r = orquestador.process_ticket(t["titulo_anon"])
        tiempos.append(time.perf_counter() - ini)
        print(f"{i}/{n} {tiempos[-1]:.2f}s soluciones={len(r.soluciones)}", file=sys.stderr, flush=True)

    calientes = tiempos[1:]
    resultado = {
        "fecha": date.today().isoformat(),
        "commit": os.environ.get("GIT_COMMIT", ""),
        "arbol_limpio": os.environ.get("GIT_DIRTY", "") == "0",
        "alcance": "pipeline completo del Orquestador, un ticket a la vez, sin concurrencia, sin persistir",
        "muestra": {"n": n, "semilla": SEMILLA, "fuente": "tickets_eval.json (titulo_anon)"},
        "requisito_s": REQUISITO_S,
        "inicializacion_orquestador_s": round(init_s, 2),
        "primer_ticket_s": round(tiempos[0], 2),
        "calientes": {
            "n": len(calientes),
            "mediana_s": round(statistics.median(calientes), 2),
            "p95_s": round(percentil(calientes, 0.95), 2),
            "media_s": round(statistics.mean(calientes), 2),
            "min_s": round(min(calientes), 2),
            "max_s": round(max(calientes), 2),
        },
        "cumple_requisito": max(tiempos) <= REQUISITO_S,
        "tiempos_s": [round(x, 2) for x in tiempos],
    }
    texto = json.dumps(resultado, indent=2, ensure_ascii=False)
    if salida:
        salida.write_text(texto + "\n", encoding="utf-8")
    print(texto)


if __name__ == "__main__":
    main()
