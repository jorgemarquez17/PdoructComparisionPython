"""
Excepciones del dominio.

Las excepciones del dominio son independientes del framework.
La capa de infraestructura se encarga de traducirlas a respuestas HTTP.
"""


class DomainException(Exception):
    """Excepción base del dominio."""

    def __init__(self, message: str, code: str = "DOMAIN_ERROR"):
        self.message = message
        self.code = code
        super().__init__(self.message)


class ProductNotFoundException(DomainException):
    """Se lanza cuando un producto no existe."""

    def __init__(self, product_id: str):
        super().__init__(
            message=f"Producto con ID '{product_id}' no encontrado",
            code="PRODUCT_NOT_FOUND",
        )
        self.product_id = product_id


class ProductAlreadyExistsException(DomainException):
    """Se lanza cuando se intenta crear un producto duplicado."""

    def __init__(self, name: str):
        super().__init__(
            message=f"Ya existe un producto con el nombre '{name}'",
            code="PRODUCT_ALREADY_EXISTS",
        )


class InvalidProductDataException(DomainException):
    """Se lanza cuando los datos del producto son inválidos."""

    def __init__(self, message: str):
        super().__init__(message=message, code="INVALID_PRODUCT_DATA")


class ComparisonException(DomainException):
    """Se lanza cuando la comparación no puede realizarse."""

    def __init__(self, message: str):
        super().__init__(message=message, code="COMPARISON_ERROR")
