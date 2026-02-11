"""
Adaptador de entrada REST: Product Router.

Este es el adaptador de ENTRADA (driving adapter) de la arquitectura hexagonal.
Recibe peticiones HTTP y las delega a los casos de uso.
"""
from __future__ import annotations

from datetime import datetime

from fastapi import APIRouter, Depends, Query, status
from sqlalchemy.orm import Session

from app.application.dto.product_dto import (
    CompareProductsRequest,
    CompareProductsResponse,
    CreateProductRequest,
    ErrorResponse,
    HealthResponse,
    ProductResponse,
    SearchProductRequest,
    UpdateProductRequest,
)
from app.application.use_case.product_use_cases import (
    CompareProductsUseCase,
    CreateProductUseCase,
    DeleteProductUseCase,
    GetAllProductsUseCase,
    GetProductByIdUseCase,
    SearchProductsUseCase,
    UpdateProductUseCase,
)
from app.domain.exception.exceptions import (
    ComparisonException,
    InvalidProductDataException,
    ProductNotFoundException,
)
from app.infrastructure.adapter.output.persistence.repository.mysql_product_repository import (
    MySQLProductRepository,
)
from app.infrastructure.config.database import check_database_connection, get_db

# Router principal para productos
router = APIRouter(prefix="/api/v1/products", tags=["Products"])


# ===== Dependency Injection =====

def get_repository(db: Session = Depends(get_db)) -> MySQLProductRepository:
    """Inyecta el repositorio de productos."""
    return MySQLProductRepository(db)


# ===== Endpoints =====


@router.get(
    "/health",
    response_model=HealthResponse,
    summary="Health Check",
    description="Verifica el estado de la API y la conexión a la base de datos.",
)
async def health_check() -> HealthResponse:
    """Endpoint de verificación de salud del servicio."""
    db_status = "connected" if check_database_connection() else "disconnected"
    return HealthResponse(
        status="UP" if db_status == "connected" else "DEGRADED",
        database=db_status,
        timestamp=datetime.utcnow(),
    )


@router.get(
    "",
    response_model=list[ProductResponse],
    summary="Obtener todos los productos",
    description="Retorna la lista completa de productos. Se puede filtrar por estado activo.",
)
async def get_all_products(
    active_only: bool = Query(True, description="Solo productos activos"),
    repo: MySQLProductRepository = Depends(get_repository),
) -> list[ProductResponse]:
    """Obtiene todos los productos registrados."""
    use_case = GetAllProductsUseCase(repo)
    return await use_case.execute(active_only=active_only)


@router.get(
    "/{product_id}",
    response_model=ProductResponse,
    summary="Obtener producto por ID",
    description="Retorna los detalles completos de un producto específico.",
    responses={
        404: {"model": ErrorResponse, "description": "Producto no encontrado"},
    },
)
async def get_product_by_id(
    product_id: str,
    repo: MySQLProductRepository = Depends(get_repository),
) -> ProductResponse:
    """Obtiene un producto por su ID único."""
    use_case = GetProductByIdUseCase(repo)
    return await use_case.execute(product_id)


@router.post(
    "",
    response_model=ProductResponse,
    status_code=status.HTTP_201_CREATED,
    summary="Crear un nuevo producto",
    description=(
        "Crea un nuevo producto con sus especificaciones técnicas. "
        "Las especificaciones se validan según el tipo de producto (Micro-Kernel)."
    ),
    responses={
        400: {"model": ErrorResponse, "description": "Datos inválidos"},
    },
)
async def create_product(
    request: CreateProductRequest,
    repo: MySQLProductRepository = Depends(get_repository),
) -> ProductResponse:
    """Crea un nuevo producto en el sistema."""
    use_case = CreateProductUseCase(repo)
    return await use_case.execute(request)


@router.put(
    "/{product_id}",
    response_model=ProductResponse,
    summary="Actualizar un producto",
    description="Actualiza los campos proporcionados de un producto existente.",
    responses={
        404: {"model": ErrorResponse, "description": "Producto no encontrado"},
        400: {"model": ErrorResponse, "description": "Datos inválidos"},
    },
)
async def update_product(
    product_id: str,
    request: UpdateProductRequest,
    repo: MySQLProductRepository = Depends(get_repository),
) -> ProductResponse:
    """Actualiza un producto existente."""
    use_case = UpdateProductUseCase(repo)
    return await use_case.execute(product_id, request)


@router.delete(
    "/{product_id}",
    status_code=status.HTTP_204_NO_CONTENT,
    summary="Eliminar un producto",
    description="Elimina permanentemente un producto del sistema.",
    responses={
        404: {"model": ErrorResponse, "description": "Producto no encontrado"},
    },
)
async def delete_product(
    product_id: str,
    repo: MySQLProductRepository = Depends(get_repository),
) -> None:
    """Elimina un producto por su ID."""
    use_case = DeleteProductUseCase(repo)
    await use_case.execute(product_id)


@router.post(
    "/search",
    response_model=list[ProductResponse],
    summary="Buscar productos con filtros",
    description=(
        "Busca productos aplicando filtros por tipo, rango de precio, "
        "calificación mínima, marca y categoría."
    ),
)
async def search_products(
    request: SearchProductRequest,
    repo: MySQLProductRepository = Depends(get_repository),
) -> list[ProductResponse]:
    """Busca productos con múltiples filtros."""
    use_case = SearchProductsUseCase(repo)
    return await use_case.execute(request)


@router.post(
    "/compare",
    response_model=CompareProductsResponse,
    summary="Comparar múltiples productos",
    description=(
        "Compara entre 2 y 5 productos, opcionalmente seleccionando "
        "campos específicos para la comparación. Incluye un resumen "
        "estadístico con análisis de precio y rating."
    ),
    responses={
        400: {"model": ErrorResponse, "description": "Error de comparación"},
        404: {"model": ErrorResponse, "description": "Producto(s) no encontrado(s)"},
    },
)
async def compare_products(
    request: CompareProductsRequest,
    repo: MySQLProductRepository = Depends(get_repository),
) -> CompareProductsResponse:
    """
    Compara múltiples productos side-by-side.

    Permite al usuario seleccionar qué campos comparar, enfocándose
    en los detalles más relevantes para su análisis.
    """
    use_case = CompareProductsUseCase(repo)
    return await use_case.execute(request)
