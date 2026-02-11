"""
Micro-Kernel: ProductTypePlugin Registry

El patrón Micro-Kernel permite extender el sistema con nuevos tipos de
producto sin modificar el core. Cada plugin registra las especificaciones
y validaciones propias de un tipo de producto.

Para agregar un nuevo tipo de producto:
1. Crear un nuevo plugin implementando ProductTypePlugin
2. Registrarlo en el registry usando @register_plugin
"""
from __future__ import annotations

from abc import ABC, abstractmethod
from typing import Any

from app.domain.model.product import Product, ProductType


class ProductTypePlugin(ABC):
    """
    Interfaz base para plugins de tipos de producto.
    Cada tipo de producto implementa este plugin para definir
    sus especificaciones y validaciones propias.
    """

    @abstractmethod
    def get_product_type(self) -> ProductType:
        """Retorna el tipo de producto que maneja este plugin."""
        ...

    @abstractmethod
    def get_required_specs(self) -> list[str]:
        """Retorna las especificaciones obligatorias para este tipo."""
        ...

    @abstractmethod
    def get_optional_specs(self) -> list[str]:
        """Retorna las especificaciones opcionales."""
        ...

    @abstractmethod
    def validate_specs(self, specs: dict[str, str]) -> list[str]:
        """
        Valida las especificaciones del producto.
        Retorna lista de errores (vacía si todo es válido).
        """
        ...

    @abstractmethod
    def enrich_product(self, product: Product, specs: dict[str, str]) -> Product:
        """Enriquece el producto con especificaciones del tipo."""
        ...

    def get_all_spec_keys(self) -> list[str]:
        """Retorna todas las keys de especificaciones."""
        return self.get_required_specs() + self.get_optional_specs()


class SmartphonePlugin(ProductTypePlugin):
    """Plugin para productos tipo Smartphone."""

    def get_product_type(self) -> ProductType:
        return ProductType.SMARTPHONE

    def get_required_specs(self) -> list[str]:
        return [
            "battery_capacity",
            "camera_specs",
            "ram_memory",
            "storage_capacity",
            "model_version",
            "operating_system",
        ]

    def get_optional_specs(self) -> list[str]:
        return ["screen_size", "is_5g", "is_waterproof"]

    def validate_specs(self, specs: dict[str, str]) -> list[str]:
        errors = []
        for key in self.get_required_specs():
            if key not in specs:
                errors.append(f"Especificación requerida '{key}' faltante para Smartphone")

        if "battery_capacity" in specs:
            try:
                val = int(specs["battery_capacity"])
                if val <= 0:
                    errors.append("battery_capacity debe ser positivo")
            except ValueError:
                errors.append("battery_capacity debe ser un número entero")

        if "ram_memory" in specs:
            try:
                val = int(specs["ram_memory"])
                if val <= 0:
                    errors.append("ram_memory debe ser positivo")
            except ValueError:
                errors.append("ram_memory debe ser un número entero")

        return errors

    def enrich_product(self, product: Product, specs: dict[str, str]) -> Product:
        for key, value in specs.items():
            category = "hardware"
            if key in ("operating_system",):
                category = "software"
            elif key in ("model_version",):
                category = "info"
            elif key in ("is_5g", "is_waterproof"):
                category = "features"
            product.add_specification(key, value, category)

        # Calcular campos derivados
        ram = int(specs.get("ram_memory", "0"))
        storage = int(specs.get("storage_capacity", "0"))
        product.add_specification("is_high_end", str(ram >= 8 and storage >= 128), "classification")

        battery = int(specs.get("battery_capacity", "0"))
        if battery >= 5000:
            score = 5
        elif battery >= 4500:
            score = 4
        elif battery >= 4000:
            score = 3
        elif battery >= 3500:
            score = 2
        else:
            score = 1
        product.add_specification("battery_score", str(score), "classification")

        return product


class LaptopPlugin(ProductTypePlugin):
    """Plugin para productos tipo Laptop."""

    def get_product_type(self) -> ProductType:
        return ProductType.LAPTOP

    def get_required_specs(self) -> list[str]:
        return [
            "processor",
            "ram_memory",
            "storage_capacity",
            "storage_type",
            "screen_size",
            "graphics_card",
            "operating_system",
        ]

    def get_optional_specs(self) -> list[str]:
        return ["battery_life", "is_touchscreen", "has_backlit_keyboard"]

    def validate_specs(self, specs: dict[str, str]) -> list[str]:
        errors = []
        for key in self.get_required_specs():
            if key not in specs:
                errors.append(f"Especificación requerida '{key}' faltante para Laptop")

        if "ram_memory" in specs:
            try:
                val = int(specs["ram_memory"])
                if val <= 0:
                    errors.append("ram_memory debe ser positivo")
            except ValueError:
                errors.append("ram_memory debe ser un número entero")

        return errors

    def enrich_product(self, product: Product, specs: dict[str, str]) -> Product:
        for key, value in specs.items():
            category = "hardware"
            if key == "operating_system":
                category = "software"
            elif key in ("is_touchscreen", "has_backlit_keyboard"):
                category = "features"
            product.add_specification(key, value, category)

        # Campos derivados
        gpu = specs.get("graphics_card", "").lower()
        gaming_gpus = ["rtx", "gtx", "radeon rx"]
        is_gaming = any(g in gpu for g in gaming_gpus)
        product.add_specification("is_gaming", str(is_gaming), "classification")

        ram = int(specs.get("ram_memory", "0"))
        storage = int(specs.get("storage_capacity", "0"))
        if ram >= 32 and storage >= 1000:
            tier = "professional"
        elif ram >= 16:
            tier = "high"
        elif ram >= 8:
            tier = "mid"
        else:
            tier = "entry"
        product.add_specification("performance_tier", tier, "classification")

        return product


class GenericPlugin(ProductTypePlugin):
    """Plugin para productos genéricos (sin especificaciones especiales)."""

    def get_product_type(self) -> ProductType:
        return ProductType.GENERIC

    def get_required_specs(self) -> list[str]:
        return []

    def get_optional_specs(self) -> list[str]:
        return []

    def validate_specs(self, specs: dict[str, str]) -> list[str]:
        return []

    def enrich_product(self, product: Product, specs: dict[str, str]) -> Product:
        for key, value in specs.items():
            product.add_specification(key, value, "general")
        return product


# ===== Plugin Registry =====

class PluginRegistry:
    """
    Registro central de plugins (Micro-Kernel core).
    Permite registrar y obtener plugins por tipo de producto.
    """

    def __init__(self) -> None:
        self._plugins: dict[ProductType, ProductTypePlugin] = {}

    def register(self, plugin: ProductTypePlugin) -> None:
        """Registra un plugin para un tipo de producto."""
        self._plugins[plugin.get_product_type()] = plugin

    def get_plugin(self, product_type: ProductType) -> ProductTypePlugin:
        """Obtiene el plugin para un tipo de producto."""
        plugin = self._plugins.get(product_type)
        if not plugin:
            # Fallback a plugin genérico
            return self._plugins.get(ProductType.GENERIC, GenericPlugin())
        return plugin

    def get_all_plugins(self) -> dict[ProductType, ProductTypePlugin]:
        """Retorna todos los plugins registrados."""
        return dict(self._plugins)

    def is_registered(self, product_type: ProductType) -> bool:
        """Verifica si un tipo de producto tiene plugin registrado."""
        return product_type in self._plugins


# Singleton del registry con plugins por defecto
_default_registry = PluginRegistry()
_default_registry.register(SmartphonePlugin())
_default_registry.register(LaptopPlugin())
_default_registry.register(GenericPlugin())


def get_plugin_registry() -> PluginRegistry:
    """Obtiene el registry de plugins global."""
    return _default_registry
