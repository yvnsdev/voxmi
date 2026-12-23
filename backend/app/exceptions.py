"""
Excepciones personalizadas de la aplicación VoxMi
"""

from fastapi import HTTPException, status


class VoxMiException(HTTPException):
    """Excepción base de VoxMi."""
    pass


class NotFoundException(VoxMiException):
    """Recurso no encontrado."""
    def __init__(self, resource: str, identifier: str):
        super().__init__(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"{resource} no encontrado: {identifier}"
        )


class UnauthorizedException(VoxMiException):
    """No autorizado."""
    def __init__(self, detail: str = "Credenciales inválidas"):
        super().__init__(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail=detail
        )


class ForbiddenException(VoxMiException):
    """Acceso prohibido."""
    def __init__(self, detail: str = "No tiene permisos para esta acción"):
        super().__init__(
            status_code=status.HTTP_403_FORBIDDEN,
            detail=detail
        )


class ConflictException(VoxMiException):
    """Conflicto de datos."""
    def __init__(self, detail: str):
        super().__init__(
            status_code=status.HTTP_409_CONFLICT,
            detail=detail
        )


class ValidationException(VoxMiException):
    """Error de validación."""
    def __init__(self, detail: str):
        super().__init__(
            status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
            detail=detail
        )