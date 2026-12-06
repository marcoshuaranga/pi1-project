"""Recurrencia histórica para el Priorizador (C4), desde el histórico y no desde palabras clave.

Un ticket nuevo es texto libre, así que no se busca su título exacto: se toma el vecino más
cercano del split `train` que ya consulta el Clasificador. Si es un gemelo semántico (similitud
≥ `recurrencia_similitud_gemelo`, 0.7 como en ADR-0007), la recurrencia es el percentil de la
frecuencia de su título normalizado, ponderado por tickets: la fracción de tickets de train
cuyo título se repite como mucho lo mismo. Sin gemelo o sin histórico no hay estimación, y el
Priorizador conserva su heurística (valor por defecto neutro), para no castigar lo desconocido.
"""

import bisect
import json
import logging
from collections import Counter
from functools import lru_cache
from pathlib import Path

from pi_core.config import Settings, get_settings
from pi_core.normalization import normalize_ticket_title

logger = logging.getLogger(__name__)


class RecurrenciaHistorica:
    def __init__(self, settings: Settings | None = None):
        self.settings = settings or get_settings()
        self._frecuencias: Counter | None = None
        self._ordenadas: list[int] = []

    def _cargar(self) -> Counter:
        if self._frecuencias is not None:
            return self._frecuencias
        path = Path(self.settings.data_processed_path) / "tickets_train.json"
        frecuencias: Counter = Counter()
        if path.exists():
            tickets = json.loads(path.read_text(encoding="utf-8"))
            frecuencias = Counter(
                titulo
                for t in tickets
                if (titulo := normalize_ticket_title(t.get("titulo_anon") or t.get("titulo")))
            )
        else:
            logger.warning("Sin %s: la recurrencia queda en la heurística del Priorizador", path)
        self._frecuencias = frecuencias
        self._ordenadas = sorted(f for f in frecuencias.values() for _ in range(f))
        return frecuencias

    def estimar(self, titulo_vecino: str | None, similitud_vecino: float | None) -> float | None:
        if not titulo_vecino or similitud_vecino is None:
            return None
        if similitud_vecino < self.settings.recurrencia_similitud_gemelo:
            return None
        frecuencia = self._cargar().get(normalize_ticket_title(titulo_vecino), 0)
        if not frecuencia or not self._ordenadas:
            return None
        return round(bisect.bisect_right(self._ordenadas, frecuencia) / len(self._ordenadas), 3)


@lru_cache
def get_recurrencia_historica() -> RecurrenciaHistorica:
    return RecurrenciaHistorica()
