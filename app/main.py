"""
Product Comparison API - Main Application

API REST para comparación de productos implementada con:
- Python 3.11 + FastAPI
- Arquitectura Hexagonal + Micro-Kernel
- MySQL (Docker) para persistencia
- Lista para despliegue en AWS (Lambda + API Gateway)

Author: Jorge
Version: 1.0.0
"""
from __future__ import annotations

import logging
from contextlib import asynccontextmanager

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse

from app.infrastructure.adapter.input.rest.product_router import router as product_router
from app.infrastructure.config.database import (
    SessionLocal,
    check_database_connection,
    create_tables,
)
from app.infrastructure.config.seed_data import seed_database
from app.infrastructure.config.settings import get_settings
from app.infrastructure.middleware.error_handler import ErrorHandlerMiddleware

# Configurar logging
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s - %(name)s - %(levelname)s - %(message)s",
)
logger = logging.getLogger(__name__)

settings = get_settings()


@asynccontextmanager
async def lifespan(app: FastAPI):
    """
    Maneja el ciclo de vida de la aplicación.
    - Startup: crear tablas y cargar datos de ejemplo.
    - Shutdown: limpieza de recursos.
    """
    # === STARTUP ===
    logger.info("=" * 60)
    logger.info(f"  {settings.app_name} v{settings.app_version}")
    logger.info(f"  Entorno: {settings.app_env}")
    logger.info("=" * 60)

    # Verificar conexión a BD
    if check_database_connection():
        logger.info("Conexion a base de datos: OK")
        # Crear tablas
        create_tables()
        logger.info("Tablas creadas/verificadas correctamente")

        # Cargar datos de ejemplo
        db = SessionLocal()
        try:
            count = await seed_database(db)
            if count > 0:
                logger.info(f"Datos de ejemplo cargados: {count} productos")
        finally:
            db.close()
    else:
        logger.warning("No se pudo conectar a la base de datos")

    logger.info(f"API lista en http://{settings.host}:{settings.port}")
    logger.info(f"Swagger UI: http://{settings.host}:{settings.port}/docs")
    logger.info("=" * 60)

    yield

    # === SHUTDOWN ===
    logger.info("Cerrando aplicacion...")


def create_app() -> FastAPI:
    """Factory para crear la aplicación FastAPI."""
    app = FastAPI(
        title="Product Comparison API",
        description=(
            "API REST para comparación de productos.\n\n"
            "Implementada con **Arquitectura Hexagonal** + **Micro-Kernel Pattern**.\n\n"
            "## Características\n"
            "- CRUD completo de productos\n"
            "- Búsqueda con filtros múltiples\n"
            "- Comparación de 2 a 5 productos con selección de campos\n"
            "- Especificaciones técnicas extensibles por tipo (Micro-Kernel)\n"
            "- Manejo de errores centralizado\n"
            "- Lista para despliegue en AWS Lambda\n"
        ),
        version=settings.app_version,
        docs_url="/docs",
        redoc_url="/redoc",
        openapi_url="/openapi.json",
        lifespan=lifespan,
    )

    # Middleware
    app.add_middleware(ErrorHandlerMiddleware)
    app.add_middleware(
        CORSMiddleware,
        allow_origins=["*"],  # En producción, restringir a dominios específicos
        allow_credentials=True,
        allow_methods=["*"],
        allow_headers=["*"],
    )

    # Registrar routers
    app.include_router(product_router)

    # Root endpoint
    @app.get("/", tags=["Root"])
    async def root():
        return {
            "service": settings.app_name,
            "version": settings.app_version,
            "status": "running",
            "docs": "/docs",
            "health": "/api/v1/products/health",
        }

    return app


# Crear instancia de la aplicación
app = create_app()
