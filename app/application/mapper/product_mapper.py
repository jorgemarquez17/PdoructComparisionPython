"""
Mappers de la capa de aplicación.

Transforman entre modelos de dominio y DTOs.
"""
from __future__ import annotations

from app.application.dto.product_dto import (
    CreateProductRequest,
    ProductResponse,
    ProductSpecificationResponse,
)
from app.domain.model.product import Product, ProductSpecification, ProductType
from app.kernel.plugin_registry import get_plugin_registry


class ProductMapper:
    """Mapper entre Product (dominio) y DTOs."""

    @staticmethod
    def to_response(product: Product) -> ProductResponse:
        """Convierte un modelo de dominio a DTO de respuesta."""
        specs = [
            ProductSpecificationResponse(
                key=s.key,
                value=s.value,
                category=s.category,
                display_name=s.display_name,
            )
            for s in product.specifications
        ]

        return ProductResponse(
            id=product.id,
            name=product.name,
            description=product.description,
            price=product.price,
            product_type=product.product_type.value,
            brand=product.brand,
            image_url=product.image_url,
            rating=product.rating,
            size=product.size,
            weight=product.weight,
            color=product.color,
            category=product.category,
            is_active=product.is_active,
            created_at=product.created_at,
            updated_at=product.updated_at,
            specifications=specs,
        )

    @staticmethod
    def to_response_list(products: list[Product]) -> list[ProductResponse]:
        """Convierte una lista de modelos de dominio a DTOs de respuesta."""
        return [ProductMapper.to_response(p) for p in products]

    @staticmethod
    def to_domain(request: CreateProductRequest) -> Product:
        """
        Convierte un DTO de request a modelo de dominio.
        Usa el Micro-Kernel para enriquecer con especificaciones.
        """
        product_type = ProductType(request.product_type)

        product = Product(
            name=request.name,
            description=request.description,
            price=request.price,
            product_type=product_type,
            brand=request.brand,
            image_url=request.image_url,
            rating=request.rating,
            size=request.size,
            weight=request.weight,
            color=request.color,
            category=request.category,
        )

        # Usar Micro-Kernel para enriquecer con specs del tipo
        if request.specifications:
            registry = get_plugin_registry()
            plugin = registry.get_plugin(product_type)
            product = plugin.enrich_product(product, request.specifications)

        return product
