# backend/app/api/routes/centros_costo.py

from fastapi import APIRouter, Depends, HTTPException, Query
from typing import Optional
from app.api.models.schemas import (
    CentroCostoCreate, CentroCostoUpdate, CentroCostoResponse,
    CentroCostoListResponse
)
from app.api.dependencies import get_current_user
from app.services.centro_costo_service import CentroCostoService

router = APIRouter(prefix="/centros-costo", tags=["Centros de Costo ABM"])


@router.get("/", response_model=CentroCostoListResponse)
async def listar_centros(
    organizacion_id: str = Query(..., description="ID de la organización"),
    page: int = Query(1, ge=1),
    size: int = Query(50, ge=1, le=100),
    current_user: dict = Depends(get_current_user)
):
    """Lista centros de costo de una organización."""
    if current_user['rol'] not in ['super_admin_oal', 'admin_empresa']:
        raise HTTPException(status_code=403, detail="Permiso denegado")
    
    if current_user['rol'] == 'admin_empresa' and current_user.get('organizacion_id') != organizacion_id:
        raise HTTPException(status_code=403, detail="No tiene acceso a esta organización")
    
    result = CentroCostoService.listar(organizacion_id, page, size)
    return result


@router.get("/{centro_id}", response_model=CentroCostoResponse)
async def obtener_centro(
    centro_id: str,
    current_user: dict = Depends(get_current_user)
):
    """Obtiene un centro de costo por ID."""
    centro = CentroCostoService.obtener(centro_id)
    if not centro:
        raise HTTPException(status_code=404, detail="Centro de costo no encontrado")
    
    if current_user['rol'] == 'admin_empresa' and current_user.get('organizacion_id') != centro['organizacion_id']:
        raise HTTPException(status_code=403, detail="No tiene acceso a este centro")
    
    return centro


@router.post("/", response_model=CentroCostoResponse, status_code=201)
async def crear_centro(
    data: CentroCostoCreate,
    current_user: dict = Depends(get_current_user)
):
    """Crea un nuevo centro de costo."""
    if current_user['rol'] not in ['super_admin_oal', 'admin_empresa']:
        raise HTTPException(status_code=403, detail="Permiso denegado")
    
    if current_user['rol'] == 'admin_empresa' and current_user.get('organizacion_id') != data.organizacion_id:
        raise HTTPException(status_code=403, detail="No tiene acceso a esta organización")
    
    centro = CentroCostoService.crear(
        organizacion_id=data.organizacion_id,
        nombre=data.nombre,
        perfil_puesto=data.perfil_puesto,
        carga_base=data.carga_base,
        dotacion=data.dotacion
    )
    
    return centro


@router.put("/{centro_id}", response_model=CentroCostoResponse)
async def actualizar_centro(
    centro_id: str,
    data: CentroCostoUpdate,
    current_user: dict = Depends(get_current_user)
):
    """Actualiza un centro de costo."""
    centro = CentroCostoService.obtener(centro_id)
    if not centro:
        raise HTTPException(status_code=404, detail="Centro de costo no encontrado")
    
    if current_user['rol'] == 'admin_empresa' and current_user.get('organizacion_id') != centro['organizacion_id']:
        raise HTTPException(status_code=403, detail="No tiene acceso a este centro")
    
    updated = CentroCostoService.actualizar(centro_id, data.dict(exclude_unset=True))
    return updated


@router.delete("/{centro_id}")
async def eliminar_centro(
    centro_id: str,
    current_user: dict = Depends(get_current_user)
):
    """Elimina un centro de costo."""
    centro = CentroCostoService.obtener(centro_id)
    if not centro:
        raise HTTPException(status_code=404, detail="Centro de costo no encontrado")
    
    if current_user['rol'] == 'admin_empresa' and current_user.get('organizacion_id') != centro['organizacion_id']:
        raise HTTPException(status_code=403, detail="No tiene acceso a este centro")
    
    deleted = CentroCostoService.eliminar(centro_id)
    if not deleted:
        raise HTTPException(status_code=400, detail="No se puede eliminar: centro tiene trabajadores asociados")
    
    return {"success": True, "message": "Centro de costo eliminado"}