"""
Adaptador de persistencia MySQL.

Implementa el puerto ProductRepositoryPort del dominio.
Este es el adaptador de SALIDA (driven adapter) de la arquitectura hexagonal.
"""
from __future__ import annotations

from sqlalchemy import and_, func
from sqlalchemy.orm import Session

from app.domain.model.product import Product, ProductType
from app.domain.port.product_repository_port import ProductRepositoryPort
from app.infrastructure.adapter.output.persistence.entity.product_entity import (
    ProductEntity,
    ProductSpecificationEntity,
)
from app.infrastructure.adapter.output.persistence.mapper.persistence_mapper import (
    PersistenceMapper,
)


class MySQLProductRepository(ProductRepositoryPort):
    """
    Implementación del repositorio de productos usando MySQL/SQLAlchemy.
    Este adaptador traduce las operaciones del dominio a queries SQL.
    """

    def __init__(self, db: Session):
        self._db = db

    async def save(self, product: Product) -> Product:
        """Guarda un producto (crea o actualiza)."""
        # Verificar si ya existe
        existing = self._db.query(ProductEntity).filter_by(id=product.id).first()

        if existing:
            # Actualizar campos
            existing.name = product.name
            existing.description = product.description
            existing.price = product.price
            existing.product_type = product.product_type.value
            existing.brand = product.brand
            existing.image_url = product.image_url
            existing.rating = product.rating
            existing.size = product.size
            existing.weight = product.weight
            existing.color = product.color
            existing.category = product.category
            existing.is_active = product.is_active
            existing.updated_at = product.updated_at

            # Actualizar especificaciones: eliminar las antiguas y crear nuevas
            self._db.query(ProductSpecificationEntity).filter_by(
                product_id=product.id
            ).delete()

            from uuid import uuid4

            for spec in product.specifications:
                spec_entity = ProductSpecificationEntity(
                    id=str(uuid4()),
                    product_id=product.id,
                    spec_key=spec.key,
                    spec_value=spec.value,
                    category=spec.category,
                    display_name=spec.display_name,
                )
                self._db.add(spec_entity)

            self._db.commit()
            self._db.refresh(existing)
            return PersistenceMapper.to_domain(existing)
        else:
            # Crear nuevo
            entity = PersistenceMapper.to_entity(product)
            self._db.add(entity)
            self._db.commit()
            self._db.refresh(entity)
            return PersistenceMapper.to_domain(entity)

    async def find_by_id(self, product_id: str) -> Product | None:
        """Busca un producto por su ID."""
        entity = self._db.query(ProductEntity).filter_by(id=product_id).first()
        if entity:
            return PersistenceMapper.to_domain(entity)
        return None

    async def find_all(self, active_only: bool = True) -> list[Product]:
        """Obtiene todos los productos."""
        query = self._db.query(ProductEntity)
        if active_only:
            query = query.filter(ProductEntity.is_active == True)
        entities = query.order_by(ProductEntity.created_at.desc()).all()
        return PersistenceMapper.to_domain_list(entities)

    async def find_by_type(
        self, product_type: ProductType, active_only: bool = True
    ) -> list[Product]:
        """Busca productos por tipo."""
        query = self._db.query(ProductEntity).filter(
            ProductEntity.product_type == product_type.value
        )
        if active_only:
            query = query.filter(ProductEntity.is_active == True)
        entities = query.order_by(ProductEntity.created_at.desc()).all()
        return PersistenceMapper.to_domain_list(entities)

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
        query = self._db.query(ProductEntity)

        # Construir filtros dinámicamente
        filters = []
        if active_only:
            filters.append(ProductEntity.is_active == True)
        if product_type:
            filters.append(ProductEntity.product_type == product_type.value)
        if min_price is not None:
            filters.append(ProductEntity.price >= min_price)
        if max_price is not None:
            filters.append(ProductEntity.price <= max_price)
        if min_rating is not None:
            filters.append(ProductEntity.rating >= min_rating)
        if brand:
            filters.append(ProductEntity.brand.ilike(f"%{brand}%"))
        if category:
            filters.append(ProductEntity.category.ilike(f"%{category}%"))

        if filters:
            query = query.filter(and_(*filters))

        entities = query.order_by(ProductEntity.created_at.desc()).all()
        return PersistenceMapper.to_domain_list(entities)

    async def find_by_ids(self, product_ids: list[str]) -> list[Product]:
        """Busca múltiples productos por sus IDs."""
        entities = (
            self._db.query(ProductEntity)
            .filter(ProductEntity.id.in_(product_ids))
            .all()
        )
        return PersistenceMapper.to_domain_list(entities)

    async def delete(self, product_id: str) -> bool:
        """Elimina un producto."""
        entity = self._db.query(ProductEntity).filter_by(id=product_id).first()
        if entity:
            self._db.delete(entity)
            self._db.commit()
            return True
        return False

    async def count(self, active_only: bool = True) -> int:
        """Cuenta el total de productos."""
        query = self._db.query(func.count(ProductEntity.id))
        if active_only:
            query = query.filter(ProductEntity.is_active == True)
        return query.scalar() or 0
