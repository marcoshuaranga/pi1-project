"""KEDB article lifecycle coordination and publication policy."""

from collections.abc import Callable
from typing import Protocol

from pi_core.schemas import KedbArticulo, KedbArticuloUpdate, KedbEstado
from pi_core.storage.kedb_store.store import KedbStore


class _Publisher(Protocol):
    def publish(self, articulo: KedbArticulo) -> None: ...

    def unpublish(self, articulo_id: str) -> None: ...


class KedbLifecycle:
    """Apply article changes and keep validated read projections in sync."""

    def __init__(self, store: KedbStore, publisher_factory: Callable[[], _Publisher]):
        self.store = store
        self.publisher_factory = publisher_factory

    def update(self, articulo_id: str, data: KedbArticuloUpdate) -> KedbArticulo | None:
        previo = self.store.get(articulo_id)
        articulo = self.store.update(articulo_id, data)
        if not articulo:
            return None

        if articulo.estado == KedbEstado.VALIDADO:
            self.publisher_factory().publish(articulo)
        elif previo is not None and previo.estado == KedbEstado.VALIDADO:
            self.publisher_factory().unpublish(articulo_id)
        return articulo