"""
Modelo de dominio: Smartphone

Extensión del producto base usando el patrón Micro-Kernel.
Encapsula la lógica de negocio específica de smartphones.
"""
from __future__ import annotations

from dataclasses import dataclass, field

from app.domain.model.product import Product, ProductType


@dataclass
class SmartphoneSpecs:
    """Especificaciones técnicas de un smartphone."""
    battery_capacity: int  # mAh
    camera_specs: str
    ram_memory: int  # GB
    storage_capacity: int  # GB
    model_version: str
    operating_system: str
    screen_size: float | None = None  # pulgadas
    is_5g: bool = False
    is_waterproof: bool = False

    @property
    def is_high_end(self) -> bool:
        """Determina si es un smartphone de gama alta."""
        return self.ram_memory >= 8 and self.storage_capacity >= 128

    @property
    def battery_score(self) -> int:
        """Puntuación de batería del 1 al 5."""
        if self.battery_capacity >= 5000:
            return 5
        elif self.battery_capacity >= 4500:
            return 4
        elif self.battery_capacity >= 4000:
            return 3
        elif self.battery_capacity >= 3500:
            return 2
        return 1


def create_smartphone(
    name: str,
    description: str,
    price: float,
    brand: str,
    specs: SmartphoneSpecs,
    **kwargs: object,
) -> Product:
    """
    Factory function para crear un producto tipo Smartphone.
    Aplica las especificaciones como parte del Micro-Kernel.
    """
    product = Product(
        name=name,
        description=description,
        price=price,
        product_type=ProductType.SMARTPHONE,
        brand=brand,
        **kwargs,
    )

    # Registrar especificaciones técnicas en el kernel
    product.add_specification("battery_capacity", str(specs.battery_capacity), "hardware")
    product.add_specification("camera_specs", specs.camera_specs, "hardware")
    product.add_specification("ram_memory", str(specs.ram_memory), "hardware")
    product.add_specification("storage_capacity", str(specs.storage_capacity), "hardware")
    product.add_specification("model_version", specs.model_version, "info")
    product.add_specification("operating_system", specs.operating_system, "software")
    product.add_specification("is_high_end", str(specs.is_high_end), "classification")
    product.add_specification("battery_score", str(specs.battery_score), "classification")

    if specs.screen_size:
        product.add_specification("screen_size", str(specs.screen_size), "hardware")
    if specs.is_5g:
        product.add_specification("is_5g", "true", "connectivity")
    if specs.is_waterproof:
        product.add_specification("is_waterproof", "true", "features")

    return product
