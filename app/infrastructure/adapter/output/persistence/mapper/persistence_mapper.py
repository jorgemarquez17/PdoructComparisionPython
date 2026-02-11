"""
Mapper de persistencia.

Transforma entre entidades de SQLAlchemy y modelos de dominio.
"""
from __future__ import annotations

from uuid import uuid4

from app.domain.model.product import Product, ProductSpecification, ProductType
from app.infrastructure.adapter.output.persistence.entity.product_entity import (
    ProductEntity,
    ProductSpecificationEntity,
)


class PersistenceMapper:
    """Mapper entre entidades de BD y modelos de dominio."""

    @staticmethod
    def to_domain(entity: ProductEntity) -> Product:
        """Convierte una entidad de BD a modelo de dominio."""
        specifications = [
            ProductSpecification(
                key=spec.spec_key,
                value=spec.spec_value,
                category=spec.category or "general",
                display_name=spec.display_name,
            )
            for spec in entity.specifications
        ]

        return Product(
            id=entity.id,
            name=entity.name,
            description=entity.description,
            price=entity.price,
            product_type=ProductType(entity.product_type),
            brand=entity.brand,
            image_url=entity.image_url,
            rating=entity.rating or 0.0,
            size=entity.size,
            weight=entity.weight,
            color=entity.color,
            category=entity.category,
            is_active=entity.is_active if entity.is_active is not None else True,
            created_at=entity.created_at,
            updated_at=entity.updated_at,
            specifications=specifications,
        )

    @staticmethod
    def to_entity(product: Product) -> ProductEntity:
        """Convierte un modelo de dominio a entidad de BD."""
        entity = ProductEntity(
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
        )

        # Mapear especificaciones
        entity.specifications = [
            ProductSpecificationEntity(
                id=str(uuid4()),
                product_id=product.id,
                spec_key=spec.key,
                spec_value=spec.value,
                category=spec.category,
                display_name=spec.display_name,
            )
            for spec in product.specifications
        ]

        return entity

    @staticmethod
    def to_domain_list(entities: list[ProductEntity]) -> list[Product]:
        """Convierte una lista de entidades a modelos de dominio."""
        return [PersistenceMapper.to_domain(e) for e in entities]
