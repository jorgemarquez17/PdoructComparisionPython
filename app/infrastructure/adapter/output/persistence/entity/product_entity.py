"""
Entidades de persistencia (SQLAlchemy Models).

Estas entidades representan las tablas de la base de datos.
Son diferentes del modelo de dominio - pertenecen a la capa de infraestructura.
"""
from __future__ import annotations

from datetime import datetime

from sqlalchemy import (
    Boolean,
    Column,
    DateTime,
    Float,
    ForeignKey,
    Index,
    String,
    Text,
    func,
)
from sqlalchemy.orm import relationship

from app.infrastructure.config.database import Base


class ProductEntity(Base):
    """Entidad de producto en la base de datos."""

    __tablename__ = "products"

    id = Column(String(36), primary_key=True)
    name = Column(String(255), nullable=False, index=True)
    description = Column(Text, nullable=False)
    price = Column(Float, nullable=False)
    product_type = Column(String(50), nullable=False, index=True)
    brand = Column(String(100), nullable=True, index=True)
    image_url = Column(String(500), nullable=True)
    rating = Column(Float, default=0.0)
    size = Column(String(50), nullable=True)
    weight = Column(Float, nullable=True)
    color = Column(String(50), nullable=True)
    category = Column(String(100), nullable=True, index=True)
    is_active = Column(Boolean, default=True, index=True)
    created_at = Column(DateTime, default=func.now(), nullable=False)
    updated_at = Column(DateTime, default=func.now(), onupdate=func.now(), nullable=False)

    # Relación con especificaciones
    specifications = relationship(
        "ProductSpecificationEntity",
        back_populates="product",
        cascade="all, delete-orphan",
        lazy="joined",  # Eager loading para evitar N+1
    )

    # Índices compuestos para búsquedas optimizadas
    __table_args__ = (
        Index("idx_product_type_active", "product_type", "is_active"),
        Index("idx_brand_active", "brand", "is_active"),
        Index("idx_price_range", "price", "is_active"),
    )

    def __repr__(self) -> str:
        return f"<ProductEntity(id={self.id}, name={self.name})>"


class ProductSpecificationEntity(Base):
    """Entidad de especificación técnica en la base de datos."""

    __tablename__ = "product_specifications"

    id = Column(String(36), primary_key=True)
    product_id = Column(
        String(36),
        ForeignKey("products.id", ondelete="CASCADE"),
        nullable=False,
        index=True,
    )
    spec_key = Column(String(100), nullable=False)
    spec_value = Column(String(500), nullable=False)
    category = Column(String(50), default="general")
    display_name = Column(String(100), nullable=True)

    # Relación inversa
    product = relationship("ProductEntity", back_populates="specifications")

    # Índice para búsqueda por key
    __table_args__ = (
        Index("idx_spec_product_key", "product_id", "spec_key", unique=True),
    )

    def __repr__(self) -> str:
        return f"<SpecEntity(key={self.spec_key}, value={self.spec_value})>"
