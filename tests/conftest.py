"""
Configuración de tests.

Fixtures compartidos para todos los tests.
"""
from __future__ import annotations

import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker

from app.infrastructure.config.database import Base, get_db
from app.main import app

# Base de datos SQLite en memoria para tests
SQLALCHEMY_TEST_URL = "sqlite:///./test.db"

engine = create_engine(
    SQLALCHEMY_TEST_URL,
    connect_args={"check_same_thread": False},
)
TestSessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)


def override_get_db():
    """Override de la dependencia de BD para tests."""
    db = TestSessionLocal()
    try:
        yield db
    finally:
        db.close()


@pytest.fixture(scope="function")
def db_session():
    """Crea una sesión de BD limpia para cada test."""
    Base.metadata.create_all(bind=engine)
    session = TestSessionLocal()
    yield session
    session.close()
    Base.metadata.drop_all(bind=engine)


@pytest.fixture(scope="function")
def client(db_session):
    """Cliente HTTP para tests de integración."""
    app.dependency_overrides[get_db] = override_get_db
    Base.metadata.create_all(bind=engine)

    with TestClient(app) as c:
        yield c

    Base.metadata.drop_all(bind=engine)
    app.dependency_overrides.clear()


@pytest.fixture
def sample_smartphone_data() -> dict:
    """Datos de ejemplo para crear un smartphone."""
    return {
        "name": "Test Phone X",
        "description": "Smartphone de prueba con especificaciones avanzadas.",
        "price": 999.99,
        "product_type": "SMARTPHONE",
        "brand": "TestBrand",
        "image_url": "https://example.com/testphone.jpg",
        "rating": 4.5,
        "size": "150 x 70 x 8 mm",
        "weight": 180.0,
        "color": "Black",
        "category": "Premium",
        "specifications": {
            "battery_capacity": "4500",
            "camera_specs": "48MP + 12MP",
            "ram_memory": "8",
            "storage_capacity": "256",
            "model_version": "TX-001",
            "operating_system": "Android 14",
        },
    }


@pytest.fixture
def sample_laptop_data() -> dict:
    """Datos de ejemplo para crear un laptop."""
    return {
        "name": "Test Laptop Pro",
        "description": "Laptop de prueba para desarrollo.",
        "price": 1499.99,
        "product_type": "LAPTOP",
        "brand": "TestBrand",
        "rating": 4.3,
        "weight": 1800.0,
        "color": "Silver",
        "category": "Professional",
        "specifications": {
            "processor": "Intel Core i7-13700H",
            "ram_memory": "16",
            "storage_capacity": "512",
            "storage_type": "NVMe SSD",
            "screen_size": "15.6",
            "graphics_card": "NVIDIA RTX 4060",
            "operating_system": "Windows 11",
        },
    }
