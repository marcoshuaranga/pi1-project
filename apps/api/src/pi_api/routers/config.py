"""Configuración expuesta al frontend (feature flags, ADR-0011)."""

from fastapi import APIRouter, HTTPException
from pydantic import BaseModel

from pi_core.feature_flags import effective_flags, reset_overrides, set_flag

router = APIRouter(prefix="/config", tags=["config"])


class FlagUpdate(BaseModel):
    enabled: bool


@router.get("/features", response_model=dict[str, bool])
async def features() -> dict[str, bool]:
    """Estado de los feature flags funcionales; la UI los usa para mostrar u ocultar capacidades."""
    return effective_flags()


@router.put("/features/{name}", response_model=dict[str, bool])
async def update_feature(name: str, body: FlagUpdate) -> dict[str, bool]:
    """Habilita o deshabilita un flag en caliente (sin reiniciar); 404 si no existe."""
    try:
        return set_flag(name, body.enabled)
    except KeyError:
        raise HTTPException(status_code=404, detail="feature_desconocida") from None


@router.delete("/features", response_model=dict[str, bool])
async def reset_features() -> dict[str, bool]:
    """Descarta los cambios en caliente y vuelve a los valores del entorno."""
    reset_overrides()
    return effective_flags()
