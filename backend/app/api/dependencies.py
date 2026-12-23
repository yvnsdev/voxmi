"""
Dependencias comunes para la API VoxMi (autenticación, base de datos, roles)
"""

import sqlite3
from app.core.db import connect
from typing import Optional, Any
from fastapi import Depends, Header
from jose import JWTError, jwt

from app.config import settings
from app.exceptions import UnauthorizedException, ForbiddenException


# =====================================================
# Base de datos
# =====================================================

def get_db():
    """Obtiene conexión a la base de datos."""
    conn = connect(settings.DB_PATH, check_same_thread=False)
    conn.row_factory = sqlite3.Row
    try:
        yield conn
    finally:
        conn.close()


# =====================================================
# Autenticación
# =====================================================

def decode_token(token: str) -> dict:
    """Decodifica y valida un token JWT."""
    if settings.SUPABASE_URL:
        from app.core.supabase_auth import auth_request
        user = auth_request("user", token=token)
        return {"sub": user["id"]}
    try:
        payload = jwt.decode(
            token, 
            settings.JWT_SECRET_KEY, 
            algorithms=[settings.JWT_ALGORITHM]
        )
        return payload
    except JWTError:
        raise UnauthorizedException("Token inválido o expirado")


async def get_authenticated_user(
    authorization: str = Header(..., alias="Authorization"),
    db: sqlite3.Connection = Depends(get_db)
) -> dict:
    """Obtiene el usuario actual a partir del token JWT."""
    if not authorization.startswith("Bearer "):
        raise UnauthorizedException("Formato de autorización inválido")
    
    token = authorization[7:]
    payload = decode_token(token)
    
    user_id = payload.get("sub")
    if not user_id:
        raise UnauthorizedException("Token inválido")
    
    cursor = db.cursor()
    cursor.execute("""
        SELECT u.id, u.email, u.nombre, u.organizacion_id, u.oal_id, r.nombre as rol
        FROM usuario u
        JOIN rol r ON u.rol_id = r.id
        WHERE u.id = ? AND u.activo = 1
    """, (user_id,))
    
    user = cursor.fetchone()
    if not user:
        raise UnauthorizedException("Usuario no encontrado")
    
    return dict(user)


async def get_current_user(user: dict = Depends(get_authenticated_user)) -> dict:
    if user['rol'] == 'trabajador':
        raise ForbiddenException("Acceso restringido a micropulsos personales")
    return user


async def get_current_worker(user: dict = Depends(get_authenticated_user)) -> dict:
    if user['rol'] != 'trabajador':
        raise ForbiddenException("Se requiere perfil de trabajador")
    return user


async def get_current_oal(user: dict = Depends(get_current_user)) -> dict:
    """Verifica que el usuario sea OAL."""
    if user['rol'] != 'super_admin_oal':
        raise ForbiddenException("Se requieren permisos de OAL")
    return user


async def get_current_empresa(user: dict = Depends(get_current_user)) -> dict:
    """Verifica que el usuario sea de empresa."""
    if user['rol'] not in ['admin_empresa', 'comite_aplicacion']:
        raise ForbiddenException("Se requieren permisos de empresa")
    return user


# =====================================================
# Helper para respuestas
# =====================================================

def success_response(data: Any = None, meta: dict = None) -> dict:
    """Genera una respuesta de éxito."""
    from datetime import datetime
    return {
        "success": True,
        "data": data,
        "meta": meta or {
            "timestamp": datetime.now().isoformat(),
            "version": settings.API_VERSION
        }
    }


def error_response(code: str, message: str, details: Any = None) -> dict:
    """Genera una respuesta de error."""
    from datetime import datetime
    return {
        "success": False,
        "error": {
            "code": code,
            "message": message,
            "details": details
        },
        "meta": {
            "timestamp": datetime.now().isoformat()
        }
    }
