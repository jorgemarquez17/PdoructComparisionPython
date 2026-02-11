"""
Modelo de dominio: Product

Entidad raíz del agregado de productos.
En arquitectura hexagonal, el dominio NO depende de ningún framework
ni de infraestructura. Es puro Python.
"""
from __future__ import annotations

from dataclasses import dataclass, field
from datetime import datetime
from enum import Enum
from typing import Any
from uuid import uuid4


class ProductType(str, Enum):
    """Tipos de producto soportados por el sistema."""
    SMARTPHONE = "SMARTPHONE"
    LAPTOP = "LAPTOP"
    TABLET = "TABLET"
    GENERIC = "GENERIC"


@dataclass
class ProductSpecification:
    """
    Especificaciones técnicas de un producto.
    Implementa el patrón Micro-Kernel: cada tipo de producto
    puede tener especificaciones dinámicas sin modificar la entidad base.
    """
    key: str
    value: str
    category: str = "general"
    display_name: str | None = None

    def __post_init__(self) -> None:
        if not self.display_name:
            self.display_name = self.key.replace("_", " ").title()


@dataclass
class Product:
    """
    Entidad raíz del dominio.
    Contiene atributos base comunes a todos los productos,
    y especificaciones dinámicas via Micro-Kernel pattern.
    """
    # Atributos esenciales
    name: str
    description: str
    price: float
    product_type: ProductType

    # Atributos comunes opcionales
    brand: str | None = None
    image_url: str | None = None
    rating: float = 0.0
    size: str | None = None
    weight: float | None = None
    color: str | None = None
    category: str | None = None
    is_active: bool = True

    # Identificador (generado automáticamente si no se provee)
    id: str = field(default_factory=lambda: str(uuid4()))

    # Timestamps
    created_at: datetime = field(default_factory=datetime.utcnow)
    updated_at: datetime = field(default_factory=datetime.utcnow)

    # Especificaciones técnicas dinámicas (Micro-Kernel)
    specifications: list[ProductSpecification] = field(default_factory=list)

    def __post_init__(self) -> None:
        """Validaciones de negocio al crear el producto."""
        self._validate()

    def _validate(self) -> None:
        """Reglas de validación del dominio."""
        if not self.name or len(self.name.strip()) == 0:
            raise ValueError("El nombre del producto no puede estar vacío")
        if self.price < 0:
            raise ValueError("El precio no puede ser negativo")
        if self.rating < 0 or self.rating > 5:
            raise ValueError("La calificación debe estar entre 0 y 5")
        if self.weight is not None and self.weight < 0:
            raise ValueError("El peso no puede ser negativo")

    def add_specification(self, key: str, value: str, category: str = "general") -> None:
        """Agrega una especificación técnica al producto."""
        # Evitar duplicados: si la key ya existe, actualizar
        for spec in self.specifications:
            if spec.key == key and spec.category == category:
                spec.value = value
                self.updated_at = datetime.utcnow()
                return
        self.specifications.append(ProductSpecification(key=key, value=value, category=category))
        self.updated_at = datetime.utcnow()

    def remove_specification(self, key: str) -> None:
        """Elimina una especificación técnica del producto."""
        self.specifications = [s for s in self.specifications if s.key != key]
        self.updated_at = datetime.utcnow()

    def get_specification(self, key: str) -> str | None:
        """Obtiene el valor de una especificación por su key."""
        for spec in self.specifications:
            if spec.key == key:
                return spec.value
        return None

    def get_specifications_by_category(self, category: str) -> list[ProductSpecification]:
        """Obtiene todas las especificaciones de una categoría."""
        return [s for s in self.specifications if s.category == category]

    def update_price(self, new_price: float) -> None:
        """Actualiza el precio con validación de negocio."""
        if new_price < 0:
            raise ValueError("El precio no puede ser negativo")
        self.price = new_price
        self.updated_at = datetime.utcnow()

    def deactivate(self) -> None:
        """Desactiva el producto (soft delete)."""
        self.is_active = False
        self.updated_at = datetime.utcnow()

    def activate(self) -> None:
        """Activa el producto."""
        self.is_active = True
        self.updated_at = datetime.utcnow()

    def to_dict(self, fields: list[str] | None = None) -> dict[str, Any]:
        """
        Convierte a diccionario, opcionalmente filtrando campos.
        Esto permite al usuario comparar solo los campos relevantes.
        """
        full_dict = {
            "id": self.id,
            "name": self.name,
            "description": self.description,
            "price": self.price,
            "product_type": self.product_type.value,
            "brand": self.brand,
            "image_url": self.image_url,
            "rating": self.rating,
            "size": self.size,
            "weight": self.weight,
            "color": self.color,
            "category": self.category,
            "is_active": self.is_active,
            "created_at": self.created_at.isoformat() if self.created_at else None,
            "updated_at": self.updated_at.isoformat() if self.updated_at else None,
            "specifications": {s.key: s.value for s in self.specifications},
        }

        if fields:
            # Siempre incluir ID y nombre
            required = {"id", "name"}
            selected = required.union(set(fields))
            return {k: v for k, v in full_dict.items() if k in selected}

        return full_dict
