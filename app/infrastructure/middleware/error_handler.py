"""
Middleware para manejo global de errores.

Traduce excepciones del dominio a respuestas HTTP apropiadas.
"""
from __future__ import annotations

import logging
from datetime import datetime

from fastapi import Request
from fastapi.responses import JSONResponse
from starlette.middleware.base import BaseHTTPMiddleware

from app.domain.exception.exceptions import (
    ComparisonException,
    DomainException,
    InvalidProductDataException,
    ProductAlreadyExistsException,
    ProductNotFoundException,
)

logger = logging.getLogger(__name__)


class ErrorHandlerMiddleware(BaseHTTPMiddleware):
    """Middleware que captura excepciones y las convierte en respuestas HTTP."""

    async def dispatch(self, request: Request, call_next):
        try:
            response = await call_next(request)
            return response

        except ProductNotFoundException as e:
            logger.warning(f"Producto no encontrado: {e.message}")
            return JSONResponse(
                status_code=404,
                content={
                    "code": e.code,
                    "message": e.message,
                    "timestamp": datetime.utcnow().isoformat(),
                },
            )

        except ProductAlreadyExistsException as e:
            logger.warning(f"Producto duplicado: {e.message}")
            return JSONResponse(
                status_code=409,
                content={
                    "code": e.code,
                    "message": e.message,
                    "timestamp": datetime.utcnow().isoformat(),
                },
            )

        except InvalidProductDataException as e:
            logger.warning(f"Datos inválidos: {e.message}")
            return JSONResponse(
                status_code=400,
                content={
                    "code": e.code,
                    "message": e.message,
                    "timestamp": datetime.utcnow().isoformat(),
                },
            )

        except ComparisonException as e:
            logger.warning(f"Error de comparación: {e.message}")
            return JSONResponse(
                status_code=400,
                content={
                    "code": e.code,
                    "message": e.message,
                    "timestamp": datetime.utcnow().isoformat(),
                },
            )

        except DomainException as e:
            logger.error(f"Error de dominio: {e.message}")
            return JSONResponse(
                status_code=400,
                content={
                    "code": e.code,
                    "message": e.message,
                    "timestamp": datetime.utcnow().isoformat(),
                },
            )

        except ValueError as e:
            logger.warning(f"Error de validación: {str(e)}")
            return JSONResponse(
                status_code=400,
                content={
                    "code": "VALIDATION_ERROR",
                    "message": str(e),
                    "timestamp": datetime.utcnow().isoformat(),
                },
            )

        except Exception as e:
            logger.exception(f"Error interno no esperado: {str(e)}")
            return JSONResponse(
                status_code=500,
                content={
                    "code": "INTERNAL_SERVER_ERROR",
                    "message": "Error interno del servidor",
                    "timestamp": datetime.utcnow().isoformat(),
                },
            )
