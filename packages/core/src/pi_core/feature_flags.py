"""Feature flags funcionales (ADR-0011).

Un flag = una capacidad de usuario ligada a una HU, de tipo *release*: separa el
despliegue de la liberación. Solo se flaguea trabajo incompleto, riesgoso o costoso
(HU12, HU15, HU16, HU17, generación KEDB); el núcleo (HU01/04/06/08/09/10) nunca.
Se retira el flag cuando el Product Owner acepta la HU y pasa a Done en Linear.

Todos arrancan en ON (comportamiento actual); se apagan por entorno, p. ej.
``FEATURE_E05_TABLERO_COORDINADOR=false``.
"""

import sqlite3
from contextlib import contextmanager
from datetime import UTC, datetime
from functools import lru_cache
from pathlib import Path

from pydantic_settings import BaseSettings, SettingsConfigDict

from pi_core.config import get_settings


class FeatureFlags(BaseSettings):
    model_config = SettingsConfigDict(
        env_file=".env", env_file_encoding="utf-8", env_prefix="FEATURE_", extra="ignore"
    )

    # E02 / HU16 — búsqueda directa en la KEDB.
    e02_busqueda_kedb: bool = True
    # E03 / HU08 — botón y endpoint de generación de borradores (dispara LLM en el worker).
    e03_generacion_kedb: bool = True
    # E03 / HU17 — gestión del ciclo de vida (no afecta a la validación de HU10).
    e03_ciclo_vida: bool = True
    # E04 / HU12 — registro de nueva solución como candidata KEDB.
    e04_nueva_solucion: bool = True
    # E05 / HU15 — tablero del coordinador.
    e05_tablero_coordinador: bool = True


@lru_cache
def get_flags() -> FeatureFlags:
    """Flags base, leídos del entorno (sin overrides en caliente)."""
    return FeatureFlags()


# Overrides en caliente (UI de administración): ganan sobre el entorno, se persisten en SQLite
# (misma base que la KEDB) y se leen en cada evaluación, así que valen para todos los procesos
# y sobreviven a reinicios.
_TABLE = """
    CREATE TABLE IF NOT EXISTS feature_flag_overrides (
        name TEXT PRIMARY KEY,
        enabled INTEGER NOT NULL,
        updated_at TEXT NOT NULL
    )
"""


@contextmanager
def _conn():
    path = Path(get_settings().kedb_db_path)
    path.parent.mkdir(parents=True, exist_ok=True)
    conn = sqlite3.connect(path)
    try:
        conn.execute(_TABLE)
        yield conn
        conn.commit()
    finally:
        conn.close()


def _overrides() -> dict[str, bool]:
    with _conn() as conn:
        rows = conn.execute("SELECT name, enabled FROM feature_flag_overrides").fetchall()
    # Ignora filas de flags ya retirados del código.
    return {name: bool(enabled) for name, enabled in rows if name in FeatureFlags.model_fields}


def effective_flags() -> dict[str, bool]:
    """Estado vigente de cada flag: override persistido si existe, si no el valor del entorno."""
    return {**get_flags().model_dump(), **_overrides()}


def set_flag(name: str, enabled: bool) -> dict[str, bool]:
    """Enciende/apaga un flag sin reiniciar y lo persiste; un nombre desconocido es un error de programación."""
    if name not in FeatureFlags.model_fields:
        raise KeyError(f"Feature flag desconocido: {name}")
    with _conn() as conn:
        conn.execute(
            "INSERT INTO feature_flag_overrides (name, enabled, updated_at) VALUES (?, ?, ?) "
            "ON CONFLICT(name) DO UPDATE SET enabled = excluded.enabled, updated_at = excluded.updated_at",
            (name, int(bool(enabled)), datetime.now(UTC).isoformat()),
        )
    return effective_flags()


def reset_overrides() -> None:
    """Descarta los overrides persistidos y vuelve a los valores del entorno."""
    with _conn() as conn:
        conn.execute("DELETE FROM feature_flag_overrides")


def flag_enabled(name: str) -> bool:
    """Evalúa un flag por nombre; un nombre desconocido es un error de programación."""
    if name not in FeatureFlags.model_fields:
        raise KeyError(f"Feature flag desconocido: {name}")
    return effective_flags()[name]
