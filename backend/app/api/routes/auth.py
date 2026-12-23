"""
Rutas de autenticación para la API VoxMi
"""

import uuid
import sqlite3
from datetime import datetime, timedelta
from fastapi import APIRouter, Body, Depends, Header, HTTPException, status
from jose import jwt
from passlib.context import CryptContext

from app.config import settings
from app.api.dependencies import get_db, get_authenticated_user, success_response, error_response
from app.exceptions import UnauthorizedException

router = APIRouter(prefix="/auth", tags=["Autenticación"])

pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")

def hash_password(password: str) -> str:
    """Hashea una contraseña usando bcrypt."""
    return pwd_context.hash(password)


def verify_password(password: str, hashed: str) -> bool:
    """Verifica una contraseña contra su hash bcrypt."""
    return pwd_context.verify(password, hashed)


def create_access_token(user_id: str, rol: str, organizacion_id: str = None) -> str:
    """Crea un token de acceso JWT."""
    expire = datetime.utcnow() + timedelta(hours=settings.JWT_ACCESS_TOKEN_EXPIRE_HOURS)
    payload = {
        "sub": user_id,
        "rol": rol,
        "org_id": organizacion_id,
        "exp": expire,
        "type": "access"
    }
    return jwt.encode(payload, settings.JWT_SECRET_KEY, algorithm=settings.JWT_ALGORITHM)


def create_refresh_token(user_id: str) -> str:
    """Crea un token de refresh JWT."""
    expire = datetime.utcnow() + timedelta(days=settings.JWT_REFRESH_TOKEN_EXPIRE_DAYS)
    payload = {
        "sub": user_id,
        "exp": expire,
        "type": "refresh"
    }
    return jwt.encode(payload, settings.JWT_SECRET_KEY, algorithm=settings.JWT_ALGORITHM)


from pydantic import BaseModel

class LoginRequest(BaseModel):
    email: str
    password: str


@router.post("/login")
async def login(
    request: LoginRequest,
    db=Depends(get_db)
):
    """
    Inicia sesión y devuelve tokens de acceso y refresh.
    """
    if settings.SUPABASE_URL:
        from app.core.supabase_auth import auth_request
        session = auth_request("token?grant_type=password", {"email": request.email, "password": request.password})
        user = db.execute("""
            SELECT u.id, u.email, u.nombre, u.organizacion_id, r.nombre AS rol
            FROM usuario u JOIN rol r ON u.rol_id = r.id
            WHERE u.id = ? AND u.activo = 1
        """, (session["user"]["id"],)).fetchone()
        if not user:
            return error_response("AUTH_ERROR", "Usuario sin acceso a VoxMi")
        return success_response({
            "access_token": session["access_token"], "refresh_token": session["refresh_token"],
            "token_type": "bearer", "expires_in": session["expires_in"], "user": dict(user)
        })
    cursor = db.cursor()
    
    cursor.execute("""
        SELECT u.id, u.email, u.nombre, u.password_hash, u.organizacion_id, 
               u.oal_id, r.nombre as rol
        FROM usuario u
        JOIN rol r ON u.rol_id = r.id
        WHERE u.email = ? AND u.activo = 1
    """, (request.email,))
    
    user = cursor.fetchone()
    
    if not user:
        return error_response("AUTH_ERROR", "Credenciales inválidas")
    
    # Verificar contraseña con bcrypt
    if not verify_password(request.password, user['password_hash']):
        return error_response("AUTH_ERROR", "Credenciales inválidas")
    
    # Crear tokens
    access_token = create_access_token(
        user_id=user['id'],
        rol=user['rol'],
        organizacion_id=user['organizacion_id']
    )
    refresh_token = create_refresh_token(user_id=user['id'])
    
    # Guardar refresh token en BD
    cursor.execute("""
        UPDATE usuario SET refresh_token = ?, updated_at = ?
        WHERE id = ?
    """, (refresh_token, datetime.now().isoformat(), user['id']))
    db.commit()
    
    return success_response({
        "access_token": access_token,
        "refresh_token": refresh_token,
        "token_type": "bearer",
        "expires_in": settings.JWT_ACCESS_TOKEN_EXPIRE_HOURS * 3600,
        "user": {
            "id": user['id'],
            "email": user['email'],
            "nombre": user['nombre'],
            "rol": user['rol'],
            "organizacion_id": user['organizacion_id']
        }
    })


@router.post("/refresh")
async def refresh_token(
    refresh_token: str = Body(..., embed=True),
    db=Depends(get_db)
):
    """
    Refresca el token de acceso usando el refresh token.
    """
    if settings.SUPABASE_URL:
        from app.core.supabase_auth import auth_request
        session = auth_request("token?grant_type=refresh_token", {"refresh_token": refresh_token})
        user = db.execute("SELECT id FROM usuario WHERE id = ? AND activo = 1", (session["user"]["id"],)).fetchone()
        if not user:
            return error_response("AUTH_ERROR", "Usuario sin acceso a VoxMi")
        return success_response({key: session[key] for key in ("access_token", "refresh_token", "expires_in")})
    from jose import JWTError
    
    try:
        payload = jwt.decode(
            refresh_token,
            settings.JWT_SECRET_KEY,
            algorithms=[settings.JWT_ALGORITHM]
        )
        
        if payload.get("type") != "refresh":
            return error_response("AUTH_ERROR", "Token de refresh inválido")
        
        user_id = payload.get("sub")
        
        cursor = db.cursor()
        cursor.execute("""
            SELECT u.id, u.organizacion_id, r.nombre as rol
            FROM usuario u
            JOIN rol r ON u.rol_id = r.id
            WHERE u.id = ? AND u.activo = 1 AND u.refresh_token = ?
        """, (user_id, refresh_token))
        
        user = cursor.fetchone()
        
        if not user:
            return error_response("AUTH_ERROR", "Token de refresh inválido")
        
        # Crear nuevo access token
        access_token = create_access_token(
            user_id=user['id'],
            rol=user['rol'],
            organizacion_id=user['organizacion_id']
        )
        
        return success_response({
            "access_token": access_token,
            "token_type": "bearer",
            "expires_in": settings.JWT_ACCESS_TOKEN_EXPIRE_HOURS * 3600
        })
        
    except JWTError:
        return error_response("AUTH_ERROR", "Token de refresh inválido")


@router.post("/logout")
async def logout(
    current_user: dict = Depends(get_authenticated_user),
    db=Depends(get_db),
    authorization: str = Header(...),
):
    """
    Cierra la sesión del usuario actual.
    """
    if settings.SUPABASE_URL:
        from app.core.supabase_auth import auth_request
        auth_request("logout", {}, token=authorization[7:])
        return success_response({"message": "Sesion cerrada"})
    db.execute(
        "UPDATE usuario SET refresh_token = NULL WHERE id = ?",
        (current_user["id"],)
    )
    db.commit()
    return success_response({"message": "Sesión cerrada correctamente"})


# =====================================================
# B1.2 — Configuración completa del usuario autenticado
# =====================================================

@router.get("/me/config")
async def get_my_config(
    current_user: dict = Depends(get_authenticated_user),
    db: sqlite3.Connection = Depends(get_db)
):
    """
    Configuración completa del usuario autenticado.
    El frontend construye TODA su navegación desde este endpoint.
    Se llama una vez al hacer login. No requiere llamadas adicionales de permisos.
    """
    from app.core.organizacion.perfil_detector import detectar_perfil_empresa

    config = {
        "usuario": {
            "id": current_user["id"],
            "nombre": current_user["nombre"],
            "email": current_user["email"],
            "rol": current_user["rol"]
        },
        "contexto": {
            "tipo": {"super_admin_oal": "oal", "trabajador": "trabajador"}.get(current_user["rol"], "empresa"),
            "organizacion_id": current_user.get("organizacion_id"),
            "oal_id": current_user.get("oal_id")
        },
        "permisos": {
            "puede_prescribir_medidas":    current_user["rol"] == "super_admin_oal",
            "puede_ver_proyeccion":        current_user["rol"] in ["super_admin_oal", "admin_empresa"],
            "puede_ver_roi":               current_user["rol"] in ["super_admin_oal", "admin_empresa"],
            "puede_exportar_expediente":   current_user["rol"] != "trabajador",
            "puede_cargar_ceal":           current_user["rol"] in ["super_admin_oal", "admin_empresa"],
            "puede_ver_portfolio_oal":     current_user["rol"] == "super_admin_oal",
            "puede_registrar_observaciones": current_user["rol"] == "comite_aplicacion",
            "puede_ver_encuestas":         current_user["rol"] in ["super_admin_oal", "admin_empresa"],
            "puede_ver_medidas_detalle":   current_user["rol"] in ["super_admin_oal", "admin_empresa"]
        }
    }

    # Perfil normativo — solo para usuarios empresa
    org_id = current_user.get("organizacion_id")
    if org_id and current_user["rol"] != "trabajador":
        config["perfil_empresa"] = detectar_perfil_empresa(org_id, db)

    # Resumen portfolio — solo para OAL
    if current_user["rol"] == "super_admin_oal":
        config["resumen_portfolio"] = _calcular_resumen_portfolio(
            current_user.get("oal_id"), db
        )

    return success_response(config)


def _calcular_resumen_portfolio(oal_id: str, db: sqlite3.Connection) -> dict:
    """Conteos rápidos para los KPIs del dashboard OAL."""
    cursor = db.cursor()

    cursor.execute("""
        SELECT COUNT(*) FROM organizacion o
        JOIN oal_afiliada oa ON o.id = oa.organizacion_id
        WHERE oa.oal_id = ? AND oa.estado = 'activa'
    """, (oal_id,))
    total = cursor.fetchone()[0] or 0

    cursor.execute("""
        SELECT COUNT(*) FROM hito_normativo hn
        JOIN oal_afiliada oa ON hn.organizacion_id = oa.organizacion_id
        WHERE oa.oal_id = ? AND hn.estado = 'pendiente'
        AND hn.fecha_requerida < date('now')
    """, (oal_id,))
    hitos_vencidos = cursor.fetchone()[0] or 0

    return {
        "total_empresas": total,
        "hitos_vencidos_total": hitos_vencidos
    }
