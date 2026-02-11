"""
Tests unitarios para el modelo de dominio Product.
"""
import pytest

from app.domain.model.product import Product, ProductSpecification, ProductType
from app.domain.exception.exceptions import ProductNotFoundException, ComparisonException
from app.domain.service.product_comparison_service import ProductComparisonService


class TestProduct:
    """Tests para la entidad Product."""

    def test_create_product_valid(self):
        """Debe crear un producto con datos válidos."""
        product = Product(
            name="Test Product",
            description="A test product",
            price=99.99,
            product_type=ProductType.GENERIC,
        )
        assert product.name == "Test Product"
        assert product.price == 99.99
        assert product.is_active is True
        assert product.id is not None

    def test_create_product_invalid_name(self):
        """Debe fallar si el nombre está vacío."""
        with pytest.raises(ValueError, match="nombre"):
            Product(
                name="",
                description="Test",
                price=10.0,
                product_type=ProductType.GENERIC,
            )

    def test_create_product_negative_price(self):
        """Debe fallar si el precio es negativo."""
        with pytest.raises(ValueError, match="precio"):
            Product(
                name="Test",
                description="Test",
                price=-10.0,
                product_type=ProductType.GENERIC,
            )

    def test_create_product_invalid_rating(self):
        """Debe fallar si el rating está fuera de rango."""
        with pytest.raises(ValueError, match="calificación"):
            Product(
                name="Test",
                description="Test",
                price=10.0,
                product_type=ProductType.GENERIC,
                rating=6.0,
            )

    def test_add_specification(self):
        """Debe agregar especificaciones al producto."""
        product = Product(
            name="Phone",
            description="Test",
            price=500,
            product_type=ProductType.SMARTPHONE,
        )
        product.add_specification("battery", "4000mAh", "hardware")
        assert len(product.specifications) == 1
        assert product.get_specification("battery") == "4000mAh"

    def test_add_duplicate_specification_updates(self):
        """Debe actualizar si la especificación ya existe."""
        product = Product(
            name="Phone",
            description="Test",
            price=500,
            product_type=ProductType.SMARTPHONE,
        )
        product.add_specification("battery", "4000mAh", "hardware")
        product.add_specification("battery", "5000mAh", "hardware")
        assert len(product.specifications) == 1
        assert product.get_specification("battery") == "5000mAh"

    def test_remove_specification(self):
        """Debe eliminar una especificación."""
        product = Product(
            name="Phone",
            description="Test",
            price=500,
            product_type=ProductType.SMARTPHONE,
        )
        product.add_specification("battery", "4000mAh")
        product.remove_specification("battery")
        assert len(product.specifications) == 0

    def test_to_dict_all_fields(self):
        """Debe convertir a diccionario con todos los campos."""
        product = Product(
            name="Test",
            description="Desc",
            price=100,
            product_type=ProductType.GENERIC,
        )
        d = product.to_dict()
        assert "id" in d
        assert d["name"] == "Test"
        assert d["price"] == 100

    def test_to_dict_selected_fields(self):
        """Debe filtrar campos en to_dict."""
        product = Product(
            name="Test",
            description="Desc",
            price=100,
            product_type=ProductType.GENERIC,
            brand="TestBrand",
        )
        d = product.to_dict(fields=["price", "brand"])
        assert "id" in d  # Siempre incluido
        assert "name" in d  # Siempre incluido
        assert "price" in d
        assert "brand" in d
        assert "description" not in d

    def test_deactivate_and_activate(self):
        """Debe cambiar el estado activo/inactivo."""
        product = Product(
            name="Test",
            description="Test",
            price=10,
            product_type=ProductType.GENERIC,
        )
        assert product.is_active is True
        product.deactivate()
        assert product.is_active is False
        product.activate()
        assert product.is_active is True

    def test_update_price(self):
        """Debe actualizar el precio correctamente."""
        product = Product(
            name="Test",
            description="Test",
            price=100,
            product_type=ProductType.GENERIC,
        )
        product.update_price(200)
        assert product.price == 200

    def test_update_price_negative_fails(self):
        """Debe fallar al actualizar con precio negativo."""
        product = Product(
            name="Test",
            description="Test",
            price=100,
            product_type=ProductType.GENERIC,
        )
        with pytest.raises(ValueError):
            product.update_price(-50)


class TestProductComparisonService:
    """Tests para el servicio de comparación."""

    def setup_method(self):
        self.service = ProductComparisonService()
        self.products = [
            Product(
                name="Product A",
                description="Desc A",
                price=100,
                product_type=ProductType.SMARTPHONE,
                rating=4.5,
            ),
            Product(
                name="Product B",
                description="Desc B",
                price=200,
                product_type=ProductType.SMARTPHONE,
                rating=4.8,
            ),
        ]

    def test_compare_valid(self):
        """Debe comparar productos correctamente."""
        result = self.service.compare_products(self.products)
        assert result["total_products"] == 2
        assert len(result["products"]) == 2
        assert "summary" in result

    def test_compare_with_fields(self):
        """Debe comparar solo campos seleccionados."""
        result = self.service.compare_products(self.products, fields=["price", "rating"])
        for product in result["products"]:
            assert "price" in product
            assert "rating" in product
            assert "description" not in product

    def test_compare_too_few_products(self):
        """Debe fallar con menos de 2 productos."""
        with pytest.raises(ComparisonException):
            self.service.compare_products([self.products[0]])

    def test_compare_too_many_products(self):
        """Debe fallar con más de 5 productos."""
        many = [
            Product(name=f"P{i}", description="D", price=i * 100, product_type=ProductType.GENERIC)
            for i in range(6)
        ]
        with pytest.raises(ComparisonException):
            self.service.compare_products(many)

    def test_summary_price_analysis(self):
        """Debe generar análisis de precios correcto."""
        result = self.service.compare_products(self.products)
        summary = result["summary"]
        assert summary["price_analysis"]["cheapest"]["name"] == "Product A"
        assert summary["price_analysis"]["most_expensive"]["name"] == "Product B"
        assert summary["price_analysis"]["average_price"] == 150.0

    def test_summary_rating_analysis(self):
        """Debe generar análisis de rating correcto."""
        result = self.service.compare_products(self.products)
        summary = result["summary"]
        assert summary["rating_analysis"]["best_rated"]["name"] == "Product B"
