"""
Modelo de dominio: Laptop

Extensión del producto base usando el patrón Micro-Kernel.
"""
from __future__ import annotations

from dataclasses import dataclass

from app.domain.model.product import Product, ProductType


@dataclass
class LaptopSpecs:
    """Especificaciones técnicas de un laptop."""
    processor: str
    ram_memory: int  # GB
    storage_capacity: int  # GB
    storage_type: str  # SSD, HDD, NVMe
    screen_size: float  # pulgadas
    graphics_card: str
    operating_system: str
    battery_life: float | None = None  # horas
    is_touchscreen: bool = False
    has_backlit_keyboard: bool = True

    @property
    def is_gaming(self) -> bool:
        """Determina si es un laptop gaming."""
        gaming_gpus = ["rtx", "gtx", "radeon rx"]
        return any(gpu in self.graphics_card.lower() for gpu in gaming_gpus)

    @property
    def performance_tier(self) -> str:
        """Clasifica el rendimiento del laptop."""
        if self.ram_memory >= 32 and self.storage_capacity >= 1000:
            return "professional"
        elif self.ram_memory >= 16:
            return "high"
        elif self.ram_memory >= 8:
            return "mid"
        return "entry"


def create_laptop(
    name: str,
    description: str,
    price: float,
    brand: str,
    specs: LaptopSpecs,
    **kwargs: object,
) -> Product:
    """Factory function para crear un producto tipo Laptop."""
    product = Product(
        name=name,
        description=description,
        price=price,
        product_type=ProductType.LAPTOP,
        brand=brand,
        **kwargs,
    )

    product.add_specification("processor", specs.processor, "hardware")
    product.add_specification("ram_memory", str(specs.ram_memory), "hardware")
    product.add_specification("storage_capacity", str(specs.storage_capacity), "hardware")
    product.add_specification("storage_type", specs.storage_type, "hardware")
    product.add_specification("screen_size", str(specs.screen_size), "hardware")
    product.add_specification("graphics_card", specs.graphics_card, "hardware")
    product.add_specification("operating_system", specs.operating_system, "software")
    product.add_specification("is_gaming", str(specs.is_gaming), "classification")
    product.add_specification("performance_tier", specs.performance_tier, "classification")

    if specs.battery_life:
        product.add_specification("battery_life", str(specs.battery_life), "hardware")
    if specs.is_touchscreen:
        product.add_specification("is_touchscreen", "true", "features")
    if specs.has_backlit_keyboard:
        product.add_specification("has_backlit_keyboard", "true", "features")

    return product
