"""
Seeder de datos de ejemplo.

Carga datos iniciales para demostración y testing.
"""
from __future__ import annotations

import logging

from sqlalchemy.orm import Session

from app.application.dto.product_dto import CreateProductRequest
from app.application.use_case.product_use_cases import CreateProductUseCase
from app.infrastructure.adapter.output.persistence.repository.mysql_product_repository import (
    MySQLProductRepository,
)

logger = logging.getLogger(__name__)


def get_sample_products() -> list[CreateProductRequest]:
    """Retorna la lista de productos de ejemplo."""
    return [
        # === SMARTPHONES ===
        CreateProductRequest(
            name="iPhone 15 Pro Max",
            description="Smartphone premium de Apple con chip A17 Pro y camara profesional.",
            price=1299.99,
            product_type="SMARTPHONE",
            brand="Apple",
            image_url="https://example.com/iphone15promax.jpg",
            rating=4.8,
            size="159.9 x 76.7 x 8.25 mm",
            weight=221.0,
            color="Natural Titanium",
            category="Premium",
            specifications={
                "battery_capacity": "4422",
                "camera_specs": "48MP Main + 12MP UW + 12MP Telephoto 5x",
                "ram_memory": "8",
                "storage_capacity": "256",
                "model_version": "A2849",
                "operating_system": "iOS 17",
                "screen_size": "6.7",
                "is_5g": "true",
                "is_waterproof": "true",
            },
        ),
        CreateProductRequest(
            name="Samsung Galaxy S24 Ultra",
            description="Galaxy AI con S Pen, camara 200MP y pantalla Dynamic AMOLED 2X.",
            price=1199.99,
            product_type="SMARTPHONE",
            brand="Samsung",
            image_url="https://example.com/galaxys24ultra.jpg",
            rating=4.7,
            size="162.3 x 79.0 x 8.6 mm",
            weight=232.0,
            color="Titanium Gray",
            category="Premium",
            specifications={
                "battery_capacity": "5000",
                "camera_specs": "200MP Main + 12MP UW + 50MP Tele + 10MP Tele",
                "ram_memory": "12",
                "storage_capacity": "512",
                "model_version": "SM-S928B",
                "operating_system": "Android 14 One UI 6.1",
                "screen_size": "6.8",
                "is_5g": "true",
                "is_waterproof": "true",
            },
        ),
        CreateProductRequest(
            name="Google Pixel 8 Pro",
            description="Pixel con procesador Tensor G3 y las mejores capacidades de IA de Google.",
            price=999.99,
            product_type="SMARTPHONE",
            brand="Google",
            image_url="https://example.com/pixel8pro.jpg",
            rating=4.6,
            size="162.6 x 76.5 x 8.8 mm",
            weight=213.0,
            color="Obsidian",
            category="Premium",
            specifications={
                "battery_capacity": "5050",
                "camera_specs": "50MP Main + 48MP UW + 48MP Telephoto 5x",
                "ram_memory": "12",
                "storage_capacity": "128",
                "model_version": "GE2AE",
                "operating_system": "Android 14",
                "screen_size": "6.7",
                "is_5g": "true",
                "is_waterproof": "true",
            },
        ),
        CreateProductRequest(
            name="OnePlus 12",
            description="Flagship killer con Snapdragon 8 Gen 3, carga rapida 100W.",
            price=799.99,
            product_type="SMARTPHONE",
            brand="OnePlus",
            image_url="https://example.com/oneplus12.jpg",
            rating=4.5,
            size="164.3 x 75.8 x 9.15 mm",
            weight=220.0,
            color="Flowy Emerald",
            category="Flagship",
            specifications={
                "battery_capacity": "5400",
                "camera_specs": "50MP Main + 48MP UW + 64MP Telephoto 3x",
                "ram_memory": "16",
                "storage_capacity": "256",
                "model_version": "CPH2583",
                "operating_system": "Android 14 OxygenOS 14",
                "screen_size": "6.82",
                "is_5g": "true",
                "is_waterproof": "true",
            },
        ),
        # === LAPTOPS ===
        CreateProductRequest(
            name="MacBook Pro 16 M3 Max",
            description="Laptop profesional de Apple con chip M3 Max para workflows intensivos.",
            price=3499.99,
            product_type="LAPTOP",
            brand="Apple",
            image_url="https://example.com/macbookpro16.jpg",
            rating=4.9,
            size="355.7 x 248.1 x 16.8 mm",
            weight=2140.0,
            color="Space Black",
            category="Professional",
            specifications={
                "processor": "Apple M3 Max 16-core",
                "ram_memory": "36",
                "storage_capacity": "1000",
                "storage_type": "NVMe SSD",
                "screen_size": "16.2",
                "graphics_card": "Apple M3 Max 40-core GPU",
                "operating_system": "macOS Sonoma",
                "battery_life": "22",
                "has_backlit_keyboard": "true",
            },
        ),
        CreateProductRequest(
            name="Dell XPS 15",
            description="Ultrabook premium con pantalla OLED 3.5K y procesador Intel Core i9.",
            price=2199.99,
            product_type="LAPTOP",
            brand="Dell",
            image_url="https://example.com/dellxps15.jpg",
            rating=4.6,
            size="344.4 x 230.1 x 17.6 mm",
            weight=1860.0,
            color="Platinum Silver",
            category="Ultrabook",
            specifications={
                "processor": "Intel Core i9-13900H",
                "ram_memory": "32",
                "storage_capacity": "1000",
                "storage_type": "NVMe SSD",
                "screen_size": "15.6",
                "graphics_card": "NVIDIA RTX 4060 8GB",
                "operating_system": "Windows 11 Pro",
                "battery_life": "13",
                "is_touchscreen": "true",
                "has_backlit_keyboard": "true",
            },
        ),
        CreateProductRequest(
            name="Lenovo ThinkPad X1 Carbon Gen 11",
            description="Laptop empresarial ultraligera con seguridad avanzada y durabilidad militar.",
            price=1899.99,
            product_type="LAPTOP",
            brand="Lenovo",
            image_url="https://example.com/thinkpadx1.jpg",
            rating=4.5,
            size="315.6 x 222.5 x 15.36 mm",
            weight=1120.0,
            color="Deep Black",
            category="Business",
            specifications={
                "processor": "Intel Core i7-1365U",
                "ram_memory": "16",
                "storage_capacity": "512",
                "storage_type": "NVMe SSD",
                "screen_size": "14.0",
                "graphics_card": "Intel Iris Xe",
                "operating_system": "Windows 11 Pro",
                "battery_life": "15",
                "has_backlit_keyboard": "true",
            },
        ),
        CreateProductRequest(
            name="ASUS ROG Strix G16",
            description="Laptop gaming de alto rendimiento con pantalla 240Hz y GPU RTX 4070.",
            price=1699.99,
            product_type="LAPTOP",
            brand="ASUS",
            image_url="https://example.com/rogstrix.jpg",
            rating=4.4,
            size="354 x 259 x 22.7 mm",
            weight=2500.0,
            color="Eclipse Gray",
            category="Gaming",
            specifications={
                "processor": "Intel Core i9-13980HX",
                "ram_memory": "32",
                "storage_capacity": "1000",
                "storage_type": "NVMe SSD",
                "screen_size": "16.0",
                "graphics_card": "NVIDIA RTX 4070 8GB",
                "operating_system": "Windows 11 Home",
                "battery_life": "8",
                "has_backlit_keyboard": "true",
            },
        ),
    ]


async def seed_database(db: Session) -> int:
    """
    Carga datos de ejemplo en la base de datos.
    Retorna el número de productos creados.
    """
    repo = MySQLProductRepository(db)
    use_case = CreateProductUseCase(repo)

    # Verificar si ya hay datos
    existing = await repo.count(active_only=False)
    if existing > 0:
        logger.info(f"Base de datos ya tiene {existing} productos. Saltando seed.")
        return 0

    products = get_sample_products()
    created = 0

    for product_request in products:
        try:
            await use_case.execute(product_request)
            created += 1
            logger.info(f"  Producto creado: {product_request.name}")
        except Exception as e:
            logger.error(f"  Error creando {product_request.name}: {e}")

    logger.info(f"Seed completado: {created}/{len(products)} productos creados.")
    return created
