"""
Servicio de dominio: ProductComparisonService

Contiene la lógica de negocio para comparar productos.
No depende de infraestructura.
"""
from __future__ import annotations

from typing import Any

from app.domain.exception.exceptions import ComparisonException
from app.domain.model.product import Product


class ProductComparisonService:
    """
    Servicio de dominio que encapsula la lógica de comparación de productos.
    Este servicio es puro dominio: no depende de frameworks ni de infraestructura.
    """

    MIN_PRODUCTS_TO_COMPARE = 2
    MAX_PRODUCTS_TO_COMPARE = 5

    def compare_products(
        self,
        products: list[Product],
        fields: list[str] | None = None,
    ) -> dict[str, Any]:
        """
        Compara una lista de productos, opcionalmente filtrando campos.
        El usuario puede elegir qué campos quiere comparar.

        Args:
            products: Lista de productos a comparar (2-5 productos).
            fields: Lista de campos a incluir en la comparación.
                    Si es None, se incluyen todos los campos.

        Returns:
            Diccionario con el resultado de la comparación.

        Raises:
            ComparisonException: Si la comparación no es válida.
        """
        self._validate_comparison(products)

        comparison_items = []
        for product in products:
            item = product.to_dict(fields=fields)
            comparison_items.append(item)

        # Generar resumen de comparación
        summary = self._generate_summary(products, fields)

        return {
            "total_products": len(products),
            "fields_compared": fields if fields else "all",
            "products": comparison_items,
            "summary": summary,
        }

    def _validate_comparison(self, products: list[Product]) -> None:
        """Valida que la comparación sea posible."""
        if len(products) < self.MIN_PRODUCTS_TO_COMPARE:
            raise ComparisonException(
                f"Se necesitan al menos {self.MIN_PRODUCTS_TO_COMPARE} "
                f"productos para comparar. Se proporcionaron {len(products)}."
            )

        if len(products) > self.MAX_PRODUCTS_TO_COMPARE:
            raise ComparisonException(
                f"Se pueden comparar máximo {self.MAX_PRODUCTS_TO_COMPARE} "
                f"productos. Se proporcionaron {len(products)}."
            )

    def _generate_summary(
        self, products: list[Product], fields: list[str] | None
    ) -> dict[str, Any]:
        """Genera un resumen estadístico de la comparación."""
        summary: dict[str, Any] = {}

        # Análisis de precio
        if not fields or "price" in fields:
            prices = [p.price for p in products]
            cheapest = min(products, key=lambda p: p.price)
            most_expensive = max(products, key=lambda p: p.price)
            summary["price_analysis"] = {
                "cheapest": {"id": cheapest.id, "name": cheapest.name, "price": cheapest.price},
                "most_expensive": {
                    "id": most_expensive.id,
                    "name": most_expensive.name,
                    "price": most_expensive.price,
                },
                "average_price": round(sum(prices) / len(prices), 2),
                "price_range": round(max(prices) - min(prices), 2),
            }

        # Análisis de rating
        if not fields or "rating" in fields:
            ratings = [p.rating for p in products if p.rating > 0]
            if ratings:
                best_rated = max(products, key=lambda p: p.rating)
                summary["rating_analysis"] = {
                    "best_rated": {
                        "id": best_rated.id,
                        "name": best_rated.name,
                        "rating": best_rated.rating,
                    },
                    "average_rating": round(sum(ratings) / len(ratings), 2),
                }

        # Tipos de producto
        types = set(p.product_type.value for p in products)
        summary["product_types"] = list(types)
        summary["same_type"] = len(types) == 1

        return summary
