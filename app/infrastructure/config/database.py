"""
Configuración de la base de datos con SQLAlchemy.

Gestiona la conexión, pool de conexiones y sesiones.
"""
from __future__ import annotations

from contextlib import asynccontextmanager
from typing import AsyncGenerator

from sqlalchemy import create_engine, event, text
from sqlalchemy.orm import Session, sessionmaker, DeclarativeBase

from app.infrastructure.config.settings import get_settings


class Base(DeclarativeBase):
    """Base declarativa para todos los modelos de SQLAlchemy."""
    pass


# Configurar engine y session
settings = get_settings()

engine = create_engine(
    settings.database_url,
    pool_size=settings.db_pool_size,
    max_overflow=settings.db_max_overflow,
    pool_pre_ping=True,  # Verificar conexiones antes de usarlas
    pool_recycle=3600,  # Reciclar conexiones cada hora
    echo=settings.debug,  # Mostrar SQL en modo debug
)

SessionLocal = sessionmaker(
    autocommit=False,
    autoflush=False,
    bind=engine,
)


def get_db() -> Session:
    """
    Dependency injection para obtener una sesión de BD.
    Se usa como dependencia en FastAPI.
    """
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()


def create_tables() -> None:
    """Crea todas las tablas definidas en los modelos."""
    Base.metadata.create_all(bind=engine)


def drop_tables() -> None:
    """Elimina todas las tablas (SOLO para testing)."""
    Base.metadata.drop_all(bind=engine)


def check_database_connection() -> bool:
    """Verifica la conexión a la base de datos."""
    try:
        with engine.connect() as conn:
            conn.execute(text("SELECT 1"))
        return True
    except Exception:
        return False
