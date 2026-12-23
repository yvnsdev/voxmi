# backend/app/api/routes/trabajadores.py

from fastapi import APIRouter, Depends, HTTPException, Query
from typing import Optional
from app.api.models.schemas import (
    TrabajadorCreate, TrabajadorUpdate, TrabajadorResponse,
    TrabajadorListResponse, ResponseBase
)
from app.api.dependencies import get_current_user
from app.services.trabajador_service import TrabajadorService

router = APIRouter(prefix="/trabajadores", tags=["Trabajadores ABM"])


@router.get("/", response_model=TrabajadorListResponse)
async def listar_trabajadores(
    organizacion_id: str = Query(..., description="ID de la organización"),
    page: int = Query(1, ge=1),
    size: int = Query(50, ge=1, le=100),
    current_user: dict = Depends(get_current_user)
):
    """Lista trabajadores de una organización."""
    # Verificar permisos
    if current_user['rol'] not in ['super_admin_oal', 'admin_empresa']:
        raise HTTPException(status_code=403, detail="Permiso denegado")
    
    if current_user['rol'] == 'admin_empresa' and current_user.get('organizacion_id') != organizacion_id:
        raise HTTPException(status_code=403, detail="No tiene acceso a esta organización")
    
    result = TrabajadorService.listar(organizacion_id, page, size)
    return result


@router.get("/{trabajador_id}", response_model=TrabajadorResponse)
async def obtener_trabajador(
    trabajador_id: str,
    current_user: dict = Depends(get_current_user)
):
    """Obtiene un trabajador por ID."""
    trabajador = TrabajadorService.obtener(trabajador_id)
    if not trabajador:
        raise HTTPException(status_code=404, detail="Trabajador no encontrado")
    
    # Verificar permisos
    if current_user['rol'] == 'admin_empresa' and current_user.get('organizacion_id') != trabajador['organizacion_id']:
        raise HTTPException(status_code=403, detail="No tiene acceso a este trabajador")
    
    return trabajador


@router.post("/", response_model=TrabajadorResponse, status_code=201)
async def crear_trabajador(
    data: TrabajadorCreate,
    current_user: dict = Depends(get_current_user)
):
    """Crea un nuevo trabajador."""
    # Verificar permisos
    if current_user['rol'] not in ['super_admin_oal', 'admin_empresa']:
        raise HTTPException(status_code=403, detail="Permiso denegado")
    
    if current_user['rol'] == 'admin_empresa' and current_user.get('organizacion_id') != data.organizacion_id:
        raise HTTPException(status_code=403, detail="No tiene acceso a esta organización")
    
    trabajador = TrabajadorService.crear(
        organizacion_id=data.organizacion_id,
        centro_costo_id=data.centro_costo_id,
        email=data.email,
        activo=data.activo
    )
    
    return trabajador


@router.put("/{trabajador_id}", response_model=TrabajadorResponse)
async def actualizar_trabajador(
    trabajador_id: str,
    data: TrabajadorUpdate,
    current_user: dict = Depends(get_current_user)
):
    """Actualiza un trabajador."""
    trabajador = TrabajadorService.obtener(trabajador_id)
    if not trabajador:
        raise HTTPException(status_code=404, detail="Trabajador no encontrado")
    
    # Verificar permisos
    if current_user['rol'] == 'admin_empresa' and current_user.get('organizacion_id') != trabajador['organizacion_id']:
        raise HTTPException(status_code=403, detail="No tiene acceso a este trabajador")
    
    updated = TrabajadorService.actualizar(trabajador_id, data.dict(exclude_unset=True))
    return updated


@router.delete("/{trabajador_id}")
async def eliminar_trabajador(
    trabajador_id: str,
    current_user: dict = Depends(get_current_user)
):
    """Elimina un trabajador."""
    trabajador = TrabajadorService.obtener(trabajador_id)
    if not trabajador:
        raise HTTPException(status_code=404, detail="Trabajador no encontrado")
    
    # Verificar permisos
    if current_user['rol'] == 'admin_empresa' and current_user.get('organizacion_id') != trabajador['organizacion_id']:
        raise HTTPException(status_code=403, detail="No tiene acceso a este trabajador")
    
    deleted = TrabajadorService.eliminar(trabajador_id)
    if not deleted:
        raise HTTPException(status_code=404, detail="No se pudo eliminar")
    
    return {"success": True, "message": "Trabajador eliminado"}