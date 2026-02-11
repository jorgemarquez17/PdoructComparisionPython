"""
Tests unitarios para el Micro-Kernel Plugin Registry.
"""
import pytest

from app.domain.model.product import Product, ProductType
from app.kernel.plugin_registry import (
    GenericPlugin,
    LaptopPlugin,
    PluginRegistry,
    SmartphonePlugin,
    get_plugin_registry,
)


class TestPluginRegistry:
    """Tests para el registro de plugins."""

    def test_default_registry_has_plugins(self):
        """El registry por defecto debe tener plugins registrados."""
        registry = get_plugin_registry()
        assert registry.is_registered(ProductType.SMARTPHONE)
        assert registry.is_registered(ProductType.LAPTOP)
        assert registry.is_registered(ProductType.GENERIC)

    def test_get_smartphone_plugin(self):
        """Debe retornar el plugin de smartphone."""
        registry = get_plugin_registry()
        plugin = registry.get_plugin(ProductType.SMARTPHONE)
        assert isinstance(plugin, SmartphonePlugin)

    def test_get_unknown_type_returns_generic(self):
        """Debe retornar plugin genérico para tipos no registrados."""
        registry = PluginRegistry()
        registry.register(GenericPlugin())
        plugin = registry.get_plugin(ProductType.TABLET)
        assert isinstance(plugin, GenericPlugin)


class TestSmartphonePlugin:
    """Tests para el plugin de Smartphone."""

    def setup_method(self):
        self.plugin = SmartphonePlugin()

    def test_required_specs(self):
        """Debe requerir especificaciones de smartphone."""
        required = self.plugin.get_required_specs()
        assert "battery_capacity" in required
        assert "ram_memory" in required
        assert "operating_system" in required

    def test_validate_valid_specs(self):
        """Debe validar especificaciones correctas."""
        specs = {
            "battery_capacity": "4500",
            "camera_specs": "48MP",
            "ram_memory": "8",
            "storage_capacity": "256",
            "model_version": "v1",
            "operating_system": "Android 14",
        }
        errors = self.plugin.validate_specs(specs)
        assert len(errors) == 0

    def test_validate_missing_required(self):
        """Debe detectar especificaciones faltantes."""
        specs = {"battery_capacity": "4500"}
        errors = self.plugin.validate_specs(specs)
        assert len(errors) > 0

    def test_validate_invalid_battery(self):
        """Debe rechazar battery_capacity no numérico."""
        specs = {
            "battery_capacity": "abc",
            "camera_specs": "48MP",
            "ram_memory": "8",
            "storage_capacity": "256",
            "model_version": "v1",
            "operating_system": "Android 14",
        }
        errors = self.plugin.validate_specs(specs)
        assert any("battery_capacity" in e for e in errors)

    def test_enrich_product(self):
        """Debe enriquecer producto con especificaciones."""
        product = Product(
            name="Test Phone",
            description="Test",
            price=500,
            product_type=ProductType.SMARTPHONE,
        )
        specs = {
            "battery_capacity": "5000",
            "camera_specs": "48MP",
            "ram_memory": "12",
            "storage_capacity": "256",
            "model_version": "v1",
            "operating_system": "Android 14",
        }
        enriched = self.plugin.enrich_product(product, specs)
        assert enriched.get_specification("battery_capacity") == "5000"
        assert enriched.get_specification("is_high_end") == "True"
        assert enriched.get_specification("battery_score") == "5"


class TestLaptopPlugin:
    """Tests para el plugin de Laptop."""

    def setup_method(self):
        self.plugin = LaptopPlugin()

    def test_enrich_gaming_laptop(self):
        """Debe detectar laptop gaming por GPU."""
        product = Product(
            name="Gaming Laptop",
            description="Test",
            price=1500,
            product_type=ProductType.LAPTOP,
        )
        specs = {
            "processor": "Intel i9",
            "ram_memory": "32",
            "storage_capacity": "1000",
            "storage_type": "NVMe",
            "screen_size": "16",
            "graphics_card": "NVIDIA RTX 4070",
            "operating_system": "Windows 11",
        }
        enriched = self.plugin.enrich_product(product, specs)
        assert enriched.get_specification("is_gaming") == "True"
        assert enriched.get_specification("performance_tier") == "professional"

    def test_enrich_basic_laptop(self):
        """Debe clasificar laptop básico correctamente."""
        product = Product(
            name="Basic Laptop",
            description="Test",
            price=500,
            product_type=ProductType.LAPTOP,
        )
        specs = {
            "processor": "Intel i3",
            "ram_memory": "4",
            "storage_capacity": "256",
            "storage_type": "SSD",
            "screen_size": "14",
            "graphics_card": "Intel UHD",
            "operating_system": "Windows 11",
        }
        enriched = self.plugin.enrich_product(product, specs)
        assert enriched.get_specification("is_gaming") == "False"
        assert enriched.get_specification("performance_tier") == "entry"
