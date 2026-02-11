"""
Puertos del dominio (Port interfaces).

En arquitectura hexagonal, los puertos definen las interfaces
que el dominio necesita. Los adaptadores las implementan.

Port Driven (Salida): ProductRepositoryPort
  - Define cómo el dominio espera interactuar con la persistencia.
  - El adaptador de MySQL implementa esta interfaz.
"""
from __future__ import annotations

from abc import ABC, abstractmethod

from app.domain.model.product import Product, ProductType


class ProductRepositoryPort(ABC):
    """
    Puerto de salida para persistencia de productos.
    La implementación real (MySQL, PostgreSQL, etc.) la provee
    el adaptador de infraestructura.
    """

    @abstractmethod
    async def save(self, product: Product) -> Product:
        """Guarda un producto (crear o actualizar)."""
        ...

    @abstractmethod
    async def find_by_id(self, product_id: str) -> Product | None:
        """Busca un producto por su ID."""
        ...

    @abstractmethod
    async def find_all(self, active_only: bool = True) -> list[Product]:
        """Obtiene todos los productos."""
        ...

    @abstractmethod
    async def find_by_type(
        self, product_type: ProductType, active_only: bool = True
    ) -> list[Product]:
        """Busca productos por tipo."""
        ...

    @abstractmethod
    async def search(
        self,
        product_type: ProductType | None = None,
        min_price: float | None = None,
        max_price: float | None = None,
        min_rating: float | None = None,
        brand: str | None = None,
        category: str | None = None,
        active_only: bool = True,
    ) -> list[Product]:
        """Busca productos con filtros múltiples."""
        ...

    @abstractmethod
    async def find_by_ids(self, product_ids: list[str]) -> list[Product]:
        """Busca múltiples productos por sus IDs."""
        ...

    @abstractmethod
    async def delete(self, product_id: str) -> bool:
        """Elimina un producto (hard delete)."""
        ...

    @abstractmethod
    async def count(self, active_only: bool = True) -> int:
        """Cuenta el total de productos."""
        ...
