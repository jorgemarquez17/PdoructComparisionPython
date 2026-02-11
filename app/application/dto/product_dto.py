"""
DTOs (Data Transfer Objects) de la capa de aplicación.

Los DTOs se usan para la comunicación entre capas.
Se implementan con Pydantic para validación automática.
"""
from __future__ import annotations

from datetime import datetime
from typing import Any

from pydantic import BaseModel, ConfigDict, Field, field_validator


# ===== Request DTOs =====

class CreateProductRequest(BaseModel):
    """DTO para crear un producto."""
    name: str = Field(..., min_length=1, max_length=255, description="Nombre del producto")
    description: str = Field(..., min_length=1, max_length=2000, description="Descripción")
    price: float = Field(..., ge=0, description="Precio del producto")
    product_type: str = Field(..., description="Tipo: SMARTPHONE, LAPTOP, TABLET, GENERIC")
    brand: str | None = Field(None, max_length=100, description="Marca")
    image_url: str | None = Field(None, max_length=500, description="URL de la imagen")
    rating: float = Field(0.0, ge=0, le=5, description="Calificación del 0 al 5")
    size: str | None = Field(None, max_length=50, description="Talla/tamaño")
    weight: float | None = Field(None, ge=0, description="Peso en gramos")
    color: str | None = Field(None, max_length=50, description="Color")
    category: str | None = Field(None, max_length=100, description="Categoría")
    specifications: dict[str, str] = Field(
        default_factory=dict,
        description="Especificaciones técnicas clave-valor",
    )

    @field_validator("product_type")
    @classmethod
    def validate_product_type(cls, v: str) -> str:
        valid = {"SMARTPHONE", "LAPTOP", "TABLET", "GENERIC"}
        if v.upper() not in valid:
            raise ValueError(f"product_type debe ser uno de: {valid}")
        return v.upper()


class UpdateProductRequest(BaseModel):
    """DTO para actualizar un producto (campos opcionales)."""
    name: str | None = Field(None, min_length=1, max_length=255)
    description: str | None = Field(None, min_length=1, max_length=2000)
    price: float | None = Field(None, ge=0)
    brand: str | None = Field(None, max_length=100)
    image_url: str | None = Field(None, max_length=500)
    rating: float | None = Field(None, ge=0, le=5)
    size: str | None = Field(None, max_length=50)
    weight: float | None = Field(None, ge=0)
    color: str | None = Field(None, max_length=50)
    category: str | None = Field(None, max_length=100)
    is_active: bool | None = None
    specifications: dict[str, str] | None = None


class SearchProductRequest(BaseModel):
    """DTO para buscar productos con filtros."""
    product_type: str | None = Field(None, description="Filtro por tipo de producto")
    min_price: float | None = Field(None, ge=0, description="Precio mínimo")
    max_price: float | None = Field(None, ge=0, description="Precio máximo")
    min_rating: float | None = Field(None, ge=0, le=5, description="Rating mínimo")
    brand: str | None = Field(None, description="Filtro por marca")
    category: str | None = Field(None, description="Filtro por categoría")
    active_only: bool = Field(True, description="Solo productos activos")


class CompareProductsRequest(BaseModel):
    """DTO para comparar productos."""
    product_ids: list[str] = Field(
        ...,
        min_length=2,
        max_length=5,
        description="IDs de productos a comparar (2-5)",
    )
    fields: list[str] | None = Field(
        None,
        description="Campos específicos a comparar. Si es null, se comparan todos.",
    )


# ===== Response DTOs =====

class ProductSpecificationResponse(BaseModel):
    """DTO de especificación en respuesta."""
    key: str
    value: str
    category: str
    display_name: str | None = None


class ProductResponse(BaseModel):
    """DTO de respuesta de un producto."""
    model_config = ConfigDict(from_attributes=True)

    id: str
    name: str
    description: str
    price: float
    product_type: str
    brand: str | None = None
    image_url: str | None = None
    rating: float = 0.0
    size: str | None = None
    weight: float | None = None
    color: str | None = None
    category: str | None = None
    is_active: bool = True
    created_at: datetime | None = None
    updated_at: datetime | None = None
    specifications: list[ProductSpecificationResponse] = []


class ComparisonSummary(BaseModel):
    """DTO del resumen de comparación."""
    price_analysis: dict[str, Any] | None = None
    rating_analysis: dict[str, Any] | None = None
    product_types: list[str] = []
    same_type: bool = False


class CompareProductsResponse(BaseModel):
    """DTO de respuesta de comparación."""
    total_products: int
    fields_compared: list[str] | str
    products: list[dict[str, Any]]
    summary: ComparisonSummary


class ErrorResponse(BaseModel):
    """DTO de respuesta de error."""
    code: str
    message: str
    details: dict[str, Any] | None = None
    timestamp: datetime = Field(default_factory=datetime.utcnow)


class HealthResponse(BaseModel):
    """DTO de respuesta del health check."""
    status: str = "UP"
    service: str = "product-comparison-api"
    version: str = "1.0.0"
    database: str = "connected"
    timestamp: datetime = Field(default_factory=datetime.utcnow)


class PaginatedResponse(BaseModel):
    """DTO de respuesta paginada."""
    items: list[ProductResponse]
    total: int
    page: int = 1
    size: int = 20
    pages: int = 1
