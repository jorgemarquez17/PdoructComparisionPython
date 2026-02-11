"""
Tests de integración para los endpoints REST.

Usa SQLite en memoria como base de datos de test.
"""
import pytest
from fastapi import status


class TestHealthEndpoint:
    """Tests para el endpoint de health check."""

    def test_root_returns_service_info(self, client):
        """El endpoint root debe retornar info del servicio."""
        response = client.get("/")
        assert response.status_code == status.HTTP_200_OK
        data = response.json()
        assert "service" in data
        assert "version" in data


class TestProductCRUD:
    """Tests para CRUD de productos."""

    def test_create_smartphone(self, client, sample_smartphone_data):
        """Debe crear un smartphone correctamente."""
        response = client.post("/api/v1/products", json=sample_smartphone_data)
        assert response.status_code == status.HTTP_201_CREATED
        data = response.json()
        assert data["name"] == "Test Phone X"
        assert data["product_type"] == "SMARTPHONE"
        assert len(data["specifications"]) > 0

    def test_create_laptop(self, client, sample_laptop_data):
        """Debe crear un laptop correctamente."""
        response = client.post("/api/v1/products", json=sample_laptop_data)
        assert response.status_code == status.HTTP_201_CREATED
        data = response.json()
        assert data["name"] == "Test Laptop Pro"
        assert data["product_type"] == "LAPTOP"

    def test_get_all_products(self, client, sample_smartphone_data):
        """Debe listar todos los productos."""
        client.post("/api/v1/products", json=sample_smartphone_data)
        response = client.get("/api/v1/products")
        assert response.status_code == status.HTTP_200_OK
        data = response.json()
        assert len(data) >= 1

    def test_get_product_by_id(self, client, sample_smartphone_data):
        """Debe obtener un producto por ID."""
        create_resp = client.post("/api/v1/products", json=sample_smartphone_data)
        product_id = create_resp.json()["id"]

        response = client.get(f"/api/v1/products/{product_id}")
        assert response.status_code == status.HTTP_200_OK
        assert response.json()["id"] == product_id

    def test_get_product_not_found(self, client):
        """Debe retornar 404 si el producto no existe."""
        response = client.get("/api/v1/products/nonexistent-id")
        assert response.status_code == status.HTTP_404_NOT_FOUND

    def test_update_product(self, client, sample_smartphone_data):
        """Debe actualizar un producto existente."""
        create_resp = client.post("/api/v1/products", json=sample_smartphone_data)
        product_id = create_resp.json()["id"]

        update_data = {"name": "Updated Phone", "price": 1099.99}
        response = client.put(f"/api/v1/products/{product_id}", json=update_data)
        assert response.status_code == status.HTTP_200_OK
        assert response.json()["name"] == "Updated Phone"
        assert response.json()["price"] == 1099.99

    def test_delete_product(self, client, sample_smartphone_data):
        """Debe eliminar un producto."""
        create_resp = client.post("/api/v1/products", json=sample_smartphone_data)
        product_id = create_resp.json()["id"]

        response = client.delete(f"/api/v1/products/{product_id}")
        assert response.status_code == status.HTTP_204_NO_CONTENT

        # Verificar que ya no existe
        get_resp = client.get(f"/api/v1/products/{product_id}")
        assert get_resp.status_code == status.HTTP_404_NOT_FOUND


class TestSearchEndpoint:
    """Tests para la búsqueda de productos."""

    def test_search_by_type(self, client, sample_smartphone_data, sample_laptop_data):
        """Debe filtrar por tipo de producto."""
        client.post("/api/v1/products", json=sample_smartphone_data)
        client.post("/api/v1/products", json=sample_laptop_data)

        response = client.post(
            "/api/v1/products/search",
            json={"product_type": "SMARTPHONE"},
        )
        assert response.status_code == status.HTTP_200_OK
        data = response.json()
        assert all(p["product_type"] == "SMARTPHONE" for p in data)

    def test_search_by_price_range(self, client, sample_smartphone_data, sample_laptop_data):
        """Debe filtrar por rango de precio."""
        client.post("/api/v1/products", json=sample_smartphone_data)
        client.post("/api/v1/products", json=sample_laptop_data)

        response = client.post(
            "/api/v1/products/search",
            json={"min_price": 1000, "max_price": 1200},
        )
        assert response.status_code == status.HTTP_200_OK
        data = response.json()
        assert all(1000 <= p["price"] <= 1200 for p in data)

    def test_search_by_brand(self, client, sample_smartphone_data):
        """Debe filtrar por marca."""
        client.post("/api/v1/products", json=sample_smartphone_data)

        response = client.post(
            "/api/v1/products/search",
            json={"brand": "TestBrand"},
        )
        assert response.status_code == status.HTTP_200_OK


class TestCompareEndpoint:
    """Tests para la comparación de productos."""

    def test_compare_two_products(self, client, sample_smartphone_data, sample_laptop_data):
        """Debe comparar dos productos correctamente."""
        resp1 = client.post("/api/v1/products", json=sample_smartphone_data)
        resp2 = client.post("/api/v1/products", json=sample_laptop_data)

        id1 = resp1.json()["id"]
        id2 = resp2.json()["id"]

        response = client.post(
            "/api/v1/products/compare",
            json={"product_ids": [id1, id2]},
        )
        assert response.status_code == status.HTTP_200_OK
        data = response.json()
        assert data["total_products"] == 2
        assert len(data["products"]) == 2
        assert "summary" in data

    def test_compare_with_selected_fields(self, client, sample_smartphone_data, sample_laptop_data):
        """Debe comparar solo campos seleccionados."""
        resp1 = client.post("/api/v1/products", json=sample_smartphone_data)
        resp2 = client.post("/api/v1/products", json=sample_laptop_data)

        response = client.post(
            "/api/v1/products/compare",
            json={
                "product_ids": [resp1.json()["id"], resp2.json()["id"]],
                "fields": ["price", "rating", "brand"],
            },
        )
        assert response.status_code == status.HTTP_200_OK
        products = response.json()["products"]
        for p in products:
            assert "price" in p
            assert "rating" in p
            assert "description" not in p

    def test_compare_nonexistent_product(self, client, sample_smartphone_data):
        """Debe fallar si algún producto no existe."""
        resp1 = client.post("/api/v1/products", json=sample_smartphone_data)

        response = client.post(
            "/api/v1/products/compare",
            json={"product_ids": [resp1.json()["id"], "nonexistent-id"]},
        )
        assert response.status_code == status.HTTP_404_NOT_FOUND
