"""
Casos de uso de la aplicación.

Los Use Cases orquestan la lógica entre el dominio y los puertos.
Son el punto de entrada desde los adaptadores de entrada (REST).
"""
from __future__ import annotations

from typing import Any

from app.application.dto.product_dto import (
    CompareProductsRequest,
    CompareProductsResponse,
    ComparisonSummary,
    CreateProductRequest,
    ProductResponse,
    SearchProductRequest,
    UpdateProductRequest,
)
from app.application.mapper.product_mapper import ProductMapper
from app.domain.exception.exceptions import (
    ComparisonException,
    InvalidProductDataException,
    ProductNotFoundException,
)
from app.domain.model.product import ProductType
from app.domain.port.product_repository_port import ProductRepositoryPort
from app.domain.service.product_comparison_service import ProductComparisonService
from app.kernel.plugin_registry import get_plugin_registry


class GetAllProductsUseCase:
    """Caso de uso: obtener todos los productos."""

    def __init__(self, repository: ProductRepositoryPort):
        self._repository = repository

    async def execute(self, active_only: bool = True) -> list[ProductResponse]:
        products = await self._repository.find_all(active_only=active_only)
        return ProductMapper.to_response_list(products)


class GetProductByIdUseCase:
    """Caso de uso: obtener un producto por ID."""

    def __init__(self, repository: ProductRepositoryPort):
        self._repository = repository

    async def execute(self, product_id: str) -> ProductResponse:
        product = await self._repository.find_by_id(product_id)
        if not product:
            raise ProductNotFoundException(product_id)
        return ProductMapper.to_response(product)


class CreateProductUseCase:
    """Caso de uso: crear un nuevo producto."""

    def __init__(self, repository: ProductRepositoryPort):
        self._repository = repository

    async def execute(self, request: CreateProductRequest) -> ProductResponse:
        # Validar especificaciones con el Micro-Kernel
        product_type = ProductType(request.product_type)
        registry = get_plugin_registry()
        plugin = registry.get_plugin(product_type)

        if request.specifications:
            errors = plugin.validate_specs(request.specifications)
            if errors:
                raise InvalidProductDataException(
                    f"Especificaciones inválidas: {'; '.join(errors)}"
                )

        # Mapear a dominio y guardar
        product = ProductMapper.to_domain(request)
        saved_product = await self._repository.save(product)
        return ProductMapper.to_response(saved_product)


class UpdateProductUseCase:
    """Caso de uso: actualizar un producto existente."""

    def __init__(self, repository: ProductRepositoryPort):
        self._repository = repository

    async def execute(
        self, product_id: str, request: UpdateProductRequest
    ) -> ProductResponse:
        # Buscar producto existente
        product = await self._repository.find_by_id(product_id)
        if not product:
            raise ProductNotFoundException(product_id)

        # Actualizar solo campos proporcionados
        update_data = request.model_dump(exclude_unset=True)

        if "name" in update_data and update_data["name"]:
            product.name = update_data["name"]
        if "description" in update_data and update_data["description"]:
            product.description = update_data["description"]
        if "price" in update_data and update_data["price"] is not None:
            product.update_price(update_data["price"])
        if "brand" in update_data:
            product.brand = update_data["brand"]
        if "image_url" in update_data:
            product.image_url = update_data["image_url"]
        if "rating" in update_data and update_data["rating"] is not None:
            product.rating = update_data["rating"]
        if "size" in update_data:
            product.size = update_data["size"]
        if "weight" in update_data:
            product.weight = update_data["weight"]
        if "color" in update_data:
            product.color = update_data["color"]
        if "category" in update_data:
            product.category = update_data["category"]
        if "is_active" in update_data and update_data["is_active"] is not None:
            if update_data["is_active"]:
                product.activate()
            else:
                product.deactivate()

        # Actualizar especificaciones
        if "specifications" in update_data and update_data["specifications"]:
            registry = get_plugin_registry()
            plugin = registry.get_plugin(product.product_type)
            product = plugin.enrich_product(product, update_data["specifications"])

        saved = await self._repository.save(product)
        return ProductMapper.to_response(saved)


class DeleteProductUseCase:
    """Caso de uso: eliminar un producto."""

    def __init__(self, repository: ProductRepositoryPort):
        self._repository = repository

    async def execute(self, product_id: str) -> bool:
        product = await self._repository.find_by_id(product_id)
        if not product:
            raise ProductNotFoundException(product_id)
        return await self._repository.delete(product_id)


class SearchProductsUseCase:
    """Caso de uso: buscar productos con filtros."""

    def __init__(self, repository: ProductRepositoryPort):
        self._repository = repository

    async def execute(self, request: SearchProductRequest) -> list[ProductResponse]:
        product_type = None
        if request.product_type:
            product_type = ProductType(request.product_type.upper())

        products = await self._repository.search(
            product_type=product_type,
            min_price=request.min_price,
            max_price=request.max_price,
            min_rating=request.min_rating,
            brand=request.brand,
            category=request.category,
            active_only=request.active_only,
        )
        return ProductMapper.to_response_list(products)


class CompareProductsUseCase:
    """Caso de uso: comparar múltiples productos."""

    def __init__(self, repository: ProductRepositoryPort):
        self._repository = repository
        self._comparison_service = ProductComparisonService()

    async def execute(self, request: CompareProductsRequest) -> CompareProductsResponse:
        # Buscar todos los productos
        products = await self._repository.find_by_ids(request.product_ids)

        # Verificar que se encontraron todos
        found_ids = {p.id for p in products}
        missing_ids = set(request.product_ids) - found_ids
        if missing_ids:
            raise ProductNotFoundException(
                f"Productos no encontrados: {', '.join(missing_ids)}"
            )

        # Ejecutar comparación en el servicio de dominio
        result = self._comparison_service.compare_products(
            products=products,
            fields=request.fields,
        )

        return CompareProductsResponse(
            total_products=result["total_products"],
            fields_compared=result["fields_compared"],
            products=result["products"],
            summary=ComparisonSummary(**result["summary"]),
        )
