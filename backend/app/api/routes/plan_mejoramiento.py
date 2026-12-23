"""
Endpoints API para el Plan Plurianual de Mejoramiento (SUSESO)
"""
from fastapi import APIRouter, Depends, Body, Query
from typing import Optional
import sqlite3

from app.api.dependencies import get_db, get_current_user, success_response, error_response
from app.services.plan_mejoramiento_service import get_plan_mejoramiento_service, PlanMejoramientoService
from app.models.plan_mejoramiento import (
    PlanMejoramientoCreate,
    PlanMejoramientoUpdate,
    DimensionRiesgoCreate,
    MedidaCreate,
    MedidaUpdate,
    GrupoDiscusionCreate,
    DifusionCreate
)

router = APIRouter(prefix="/plan-mejoramiento", tags=["Plan de Mejoramiento SUSESO"])


# ============================================================
# PLAN PRINCIPAL - CRUD
# ============================================================

@router.get("/")
async def listar_planes(
    estado: Optional[str] = Query(None, description="Filtrar por estado"),
    limit: int = Query(100, ge=1, le=500),
    offset: int = Query(0, ge=0),
    service: PlanMejoramientoService = Depends(get_plan_mejoramiento_service),
    db: sqlite3.Connection = Depends(get_db),
    current_user: dict = Depends(get_current_user)
):
    """
    Lista todos los planes de mejoramiento de la organización del usuario.
    """
    try:
        organizacion_id = current_user.get('organizacion_id')
        if not organizacion_id:
            return error_response("NO_ORG", "Usuario no tiene organización asociada")
        
        planes = service.listar_planes(
            organizacion_id=organizacion_id,
            estado=estado,
            limit=limit,
            offset=offset
        )
        return success_response(data=[p.dict() for p in planes])
    except Exception as e:
        return error_response("ERROR_LISTAR_PLANES", str(e))


@router.post("/")
async def crear_plan(
    data: PlanMejoramientoCreate = Body(...),
    service: PlanMejoramientoService = Depends(get_plan_mejoramiento_service),
    db: sqlite3.Connection = Depends(get_db),
    current_user: dict = Depends(get_current_user)
):
    """
    Crea un nuevo plan de mejoramiento para la organización del usuario.
    """
    try:
        organizacion_id = current_user.get('organizacion_id')
        if not organizacion_id:
            return error_response("NO_ORG", "Usuario no tiene organización asociada")
        
        data.organizacion_id = organizacion_id
        data.created_by = current_user.get('id')
        
        plan = service.crear_plan(data)
        return success_response(data=plan.dict())
    except Exception as e:
        return error_response("ERROR_CREAR_PLAN", str(e))


@router.get("/{plan_id}")
async def obtener_plan(
    plan_id: str,
    completo: bool = Query(False, description="Incluir todas las relaciones"),
    service: PlanMejoramientoService = Depends(get_plan_mejoramiento_service),
    db: sqlite3.Connection = Depends(get_db),
    current_user: dict = Depends(get_current_user)
):
    """
    Obtiene un plan de mejoramiento por ID.
    """
    try:
        organizacion_id = current_user.get('organizacion_id')
        if not organizacion_id:
            return error_response("NO_ORG", "Usuario no tiene organización asociada")
        
        if completo:
            plan = service.obtener_plan_completo(plan_id)
        else:
            plan = service.obtener_plan(plan_id)
        
        if not plan:
            return error_response("PLAN_NO_ENCONTRADO", f"Plan {plan_id} no existe")
        
        if plan.organizacion_id != organizacion_id:
            return error_response("FORBIDDEN", "No tiene permisos para este plan")
        
        return success_response(data=plan.dict() if not completo else plan.dict())
    except Exception as e:
        return error_response("ERROR_OBTENER_PLAN", str(e))


@router.put("/{plan_id}")
async def actualizar_plan(
    plan_id: str,
    data: PlanMejoramientoUpdate = Body(...),
    service: PlanMejoramientoService = Depends(get_plan_mejoramiento_service),
    db: sqlite3.Connection = Depends(get_db),
    current_user: dict = Depends(get_current_user)
):
    """
    Actualiza un plan de mejoramiento existente.
    """
    try:
        organizacion_id = current_user.get('organizacion_id')
        if not organizacion_id:
            return error_response("NO_ORG", "Usuario no tiene organización asociada")
        
        plan = service.obtener_plan(plan_id)
        if not plan:
            return error_response("PLAN_NO_ENCONTRADO", f"Plan {plan_id} no existe")
        
        if plan.organizacion_id != organizacion_id:
            return error_response("FORBIDDEN", "No tiene permisos para este plan")
        
        plan = service.actualizar_plan(plan_id, data)
        return success_response(data=plan.dict())
    except Exception as e:
        return error_response("ERROR_ACTUALIZAR_PLAN", str(e))


@router.delete("/{plan_id}")
async def eliminar_plan(
    plan_id: str,
    service: PlanMejoramientoService = Depends(get_plan_mejoramiento_service),
    db: sqlite3.Connection = Depends(get_db),
    current_user: dict = Depends(get_current_user)
):
    """
    Elimina un plan de mejoramiento (solo si está en borrador o cancelado).
    """
    try:
        organizacion_id = current_user.get('organizacion_id')
        if not organizacion_id:
            return error_response("NO_ORG", "Usuario no tiene organización asociada")
        
        plan = service.obtener_plan(plan_id)
        if not plan:
            return error_response("PLAN_NO_ENCONTRADO", f"Plan {plan_id} no existe")
        
        if plan.organizacion_id != organizacion_id:
            return error_response("FORBIDDEN", "No tiene permisos para este plan")
        
        result = service.eliminar_plan(plan_id)
        return success_response(data={"eliminado": True})
    except ValueError as e:
        return error_response("ERROR_ELIMINAR_PLAN", str(e))
    except Exception as e:
        return error_response("ERROR_ELIMINAR_PLAN", str(e))


@router.post("/{plan_id}/estado")
async def cambiar_estado_plan(
    plan_id: str,
    nuevo_estado: str = Body(..., embed=True),
    service: PlanMejoramientoService = Depends(get_plan_mejoramiento_service),
    db: sqlite3.Connection = Depends(get_db),
    current_user: dict = Depends(get_current_user)
):
    """
    Cambia el estado de un plan (flujo SUSESO).
    """
    try:
        organizacion_id = current_user.get('organizacion_id')
        if not organizacion_id:
            return error_response("NO_ORG", "Usuario no tiene organización asociada")
        
        plan = service.obtener_plan(plan_id)
        if not plan:
            return error_response("PLAN_NO_ENCONTRADO", f"Plan {plan_id} no existe")
        
        if plan.organizacion_id != organizacion_id:
            return error_response("FORBIDDEN", "No tiene permisos para este plan")
        
        plan = service.cambiar_estado(plan_id, nuevo_estado)
        return success_response(data=plan.dict())
    except ValueError as e:
        return error_response("TRANSICION_NO_PERMITIDA", str(e))
    except Exception as e:
        return error_response("ERROR_CAMBIAR_ESTADO", str(e))


# ============================================================
# DIMENSIONES EN RIESGO
# ============================================================

@router.post("/{plan_id}/dimensiones")
async def agregar_dimension_riesgo(
    plan_id: str,
    data: DimensionRiesgoCreate = Body(...),
    service: PlanMejoramientoService = Depends(get_plan_mejoramiento_service),
    db: sqlite3.Connection = Depends(get_db),
    current_user: dict = Depends(get_current_user)
):
    """
    Agrega una dimensión en riesgo al plan.
    """
    try:
        organizacion_id = current_user.get('organizacion_id')
        if not organizacion_id:
            return error_response("NO_ORG", "Usuario no tiene organización asociada")
        
        plan = service.obtener_plan(plan_id)
        if not plan:
            return error_response("PLAN_NO_ENCONTRADO", f"Plan {plan_id} no existe")
        
        if plan.organizacion_id != organizacion_id:
            return error_response("FORBIDDEN", "No tiene permisos para este plan")
        
        data.plan_id = plan_id
        dimension = service.agregar_dimension_riesgo(data)
        return success_response(data=dimension.dict())
    except Exception as e:
        return error_response("ERROR_AGREGAR_DIMENSION", str(e))


@router.get("/{plan_id}/dimensiones")
async def listar_dimensiones_riesgo(
    plan_id: str,
    service: PlanMejoramientoService = Depends(get_plan_mejoramiento_service),
    db: sqlite3.Connection = Depends(get_db),
    current_user: dict = Depends(get_current_user)
):
    """
    Lista las dimensiones en riesgo de un plan.
    """
    try:
        organizacion_id = current_user.get('organizacion_id')
        if not organizacion_id:
            return error_response("NO_ORG", "Usuario no tiene organización asociada")
        
        plan = service.obtener_plan(plan_id)
        if not plan:
            return error_response("PLAN_NO_ENCONTRADO", f"Plan {plan_id} no existe")
        
        if plan.organizacion_id != organizacion_id:
            return error_response("FORBIDDEN", "No tiene permisos para este plan")
        
        dimensiones = service.listar_dimensiones_riesgo(plan_id)
        return success_response(data=[d.dict() for d in dimensiones])
    except Exception as e:
        return error_response("ERROR_LISTAR_DIMENSIONES", str(e))


# ============================================================
# MEDIDAS
# ============================================================

@router.post("/{plan_id}/medidas")
async def agregar_medida(
    plan_id: str,
    data: MedidaCreate = Body(...),
    service: PlanMejoramientoService = Depends(get_plan_mejoramiento_service),
    db: sqlite3.Connection = Depends(get_db),
    current_user: dict = Depends(get_current_user)
):
    """
    Agrega una medida al plan.
    """
    try:
        organizacion_id = current_user.get('organizacion_id')
        if not organizacion_id:
            return error_response("NO_ORG", "Usuario no tiene organización asociada")
        
        plan = service.obtener_plan(plan_id)
        if not plan:
            return error_response("PLAN_NO_ENCONTRADO", f"Plan {plan_id} no existe")
        
        if plan.organizacion_id != organizacion_id:
            return error_response("FORBIDDEN", "No tiene permisos para este plan")
        
        data.plan_id = plan_id
        data.created_by = current_user.get('id')
        medida = service.agregar_medida(data)
        return success_response(data=medida.dict())
    except Exception as e:
        return error_response("ERROR_AGREGAR_MEDIDA", str(e))


@router.get("/{plan_id}/medidas")
async def listar_medidas(
    plan_id: str,
    service: PlanMejoramientoService = Depends(get_plan_mejoramiento_service),
    db: sqlite3.Connection = Depends(get_db),
    current_user: dict = Depends(get_current_user)
):
    """
    Lista las medidas de un plan.
    """
    try:
        organizacion_id = current_user.get('organizacion_id')
        if not organizacion_id:
            return error_response("NO_ORG", "Usuario no tiene organización asociada")
        
        plan = service.obtener_plan(plan_id)
        if not plan:
            return error_response("PLAN_NO_ENCONTRADO", f"Plan {plan_id} no existe")
        
        if plan.organizacion_id != organizacion_id:
            return error_response("FORBIDDEN", "No tiene permisos para este plan")
        
        medidas = service.listar_medidas(plan_id)
        return success_response(data=[m.dict() for m in medidas])
    except Exception as e:
        return error_response("ERROR_LISTAR_MEDIDAS", str(e))


@router.put("/medidas/{medida_id}")
async def actualizar_medida(
    medida_id: str,
    data: MedidaUpdate = Body(...),
    service: PlanMejoramientoService = Depends(get_plan_mejoramiento_service),
    db: sqlite3.Connection = Depends(get_db),
    current_user: dict = Depends(get_current_user)
):
    """
    Actualiza una medida existente.
    """
    try:
        organizacion_id = current_user.get('organizacion_id')
        if not organizacion_id:
            return error_response("NO_ORG", "Usuario no tiene organización asociada")
        
        medida = service._obtener_medida(medida_id)
        if not medida:
            return error_response("MEDIDA_NO_ENCONTRADA", f"Medida {medida_id} no existe")
        
        plan = service.obtener_plan(medida.plan_id)
        if plan.organizacion_id != organizacion_id:
            return error_response("FORBIDDEN", "No tiene permisos para este plan")
        
        medida = service.actualizar_medida(medida_id, data)
        return success_response(data=medida.dict())
    except Exception as e:
        return error_response("ERROR_ACTUALIZAR_MEDIDA", str(e))


# ============================================================
# GRUPOS DE DISCUSIÓN
# ============================================================

@router.post("/{plan_id}/grupos-discusion")
async def agregar_grupo_discusion(
    plan_id: str,
    data: GrupoDiscusionCreate = Body(...),
    service: PlanMejoramientoService = Depends(get_plan_mejoramiento_service),
    db: sqlite3.Connection = Depends(get_db),
    current_user: dict = Depends(get_current_user)
):
    """
    Agrega un grupo de discusión al plan.
    """
    try:
        organizacion_id = current_user.get('organizacion_id')
        if not organizacion_id:
            return error_response("NO_ORG", "Usuario no tiene organización asociada")
        
        plan = service.obtener_plan(plan_id)
        if not plan:
            return error_response("PLAN_NO_ENCONTRADO", f"Plan {plan_id} no existe")
        
        if plan.organizacion_id != organizacion_id:
            return error_response("FORBIDDEN", "No tiene permisos para este plan")
        
        data.plan_id = plan_id
        grupo = service.agregar_grupo_discusion(data)
        return success_response(data=grupo.dict())
    except Exception as e:
        return error_response("ERROR_AGREGAR_GRUPO", str(e))


@router.get("/{plan_id}/grupos-discusion")
async def listar_grupos_discusion(
    plan_id: str,
    service: PlanMejoramientoService = Depends(get_plan_mejoramiento_service),
    db: sqlite3.Connection = Depends(get_db),
    current_user: dict = Depends(get_current_user)
):
    """
    Lista los grupos de discusión de un plan.
    """
    try:
        organizacion_id = current_user.get('organizacion_id')
        if not organizacion_id:
            return error_response("NO_ORG", "Usuario no tiene organización asociada")
        
        plan = service.obtener_plan(plan_id)
        if not plan:
            return error_response("PLAN_NO_ENCONTRADO", f"Plan {plan_id} no existe")
        
        if plan.organizacion_id != organizacion_id:
            return error_response("FORBIDDEN", "No tiene permisos para este plan")
        
        grupos = service.listar_grupos_discusion(plan_id)
        return success_response(data=[g.dict() for g in grupos])
    except Exception as e:
        return error_response("ERROR_LISTAR_GRUPOS", str(e))


# ============================================================
# DIFUSIÓN
# ============================================================

@router.post("/{plan_id}/difusiones")
async def agregar_difusion(
    plan_id: str,
    data: DifusionCreate = Body(...),
    service: PlanMejoramientoService = Depends(get_plan_mejoramiento_service),
    db: sqlite3.Connection = Depends(get_db),
    current_user: dict = Depends(get_current_user)
):
    """
    Agrega un registro de difusión al plan.
    """
    try:
        organizacion_id = current_user.get('organizacion_id')
        if not organizacion_id:
            return error_response("NO_ORG", "Usuario no tiene organización asociada")
        
        plan = service.obtener_plan(plan_id)
        if not plan:
            return error_response("PLAN_NO_ENCONTRADO", f"Plan {plan_id} no existe")
        
        if plan.organizacion_id != organizacion_id:
            return error_response("FORBIDDEN", "No tiene permisos para este plan")
        
        data.plan_id = plan_id
        difusion = service.agregar_difusion(data)
        return success_response(data=difusion.dict())
    except Exception as e:
        return error_response("ERROR_AGREGAR_DIFUSION", str(e))


@router.get("/{plan_id}/difusiones")
async def listar_difusiones(
    plan_id: str,
    service: PlanMejoramientoService = Depends(get_plan_mejoramiento_service),
    db: sqlite3.Connection = Depends(get_db),
    current_user: dict = Depends(get_current_user)
):
    """
    Lista los registros de difusión de un plan.
    """
    try:
        organizacion_id = current_user.get('organizacion_id')
        if not organizacion_id:
            return error_response("NO_ORG", "Usuario no tiene organización asociada")
        
        plan = service.obtener_plan(plan_id)
        if not plan:
            return error_response("PLAN_NO_ENCONTRADO", f"Plan {plan_id} no existe")
        
        if plan.organizacion_id != organizacion_id:
            return error_response("FORBIDDEN", "No tiene permisos para este plan")
        
        difusiones = service.listar_difusiones(plan_id)
        return success_response(data=[d.dict() for d in difusiones])
    except Exception as e:
        return error_response("ERROR_LISTAR_DIFUSIONES", str(e))


# ============================================================
# AUTOMATIZACIÓN - IMPORTAR CEAL
# ============================================================

@router.post("/{plan_id}/importar-ceal")
async def importar_dimensiones_ceal(
    plan_id: str,
    service: PlanMejoramientoService = Depends(get_plan_mejoramiento_service),
    db: sqlite3.Connection = Depends(get_db),
    current_user: dict = Depends(get_current_user)
):
    """
    Importa dimensiones CEAL-SM al plan de mejoramiento.
    """
    try:
        organizacion_id = current_user.get('organizacion_id')
        if not organizacion_id:
            return error_response("NO_ORG", "Usuario no tiene organización asociada")
        
        plan = service.obtener_plan(plan_id)
        if not plan:
            return error_response("PLAN_NO_ENCONTRADO", f"Plan {plan_id} no existe")
        
        if plan.organizacion_id != organizacion_id:
            return error_response("FORBIDDEN", "No tiene permisos para este plan")
        
        resultado = service.importar_dimensiones_ceal(plan_id)
        return success_response(data=resultado)
    except ValueError as e:
        return error_response("ERROR_IMPORTAR_CEAL", str(e))
    except Exception as e:
        return error_response("ERROR_IMPORTAR_CEAL", str(e))


# ============================================================
# AUTOMATIZACIÓN - VINCULAR MEDIDAS
# ============================================================

@router.post("/{plan_id}/vincular-medidas")
async def vincular_medidas(
    plan_id: str,
    service: PlanMejoramientoService = Depends(get_plan_mejoramiento_service),
    db: sqlite3.Connection = Depends(get_db),
    current_user: dict = Depends(get_current_user)
):
    """
    Vincula medidas de intervención existentes al plan.
    """
    try:
        organizacion_id = current_user.get('organizacion_id')
        if not organizacion_id:
            return error_response("NO_ORG", "Usuario no tiene organización asociada")
        
        plan = service.obtener_plan(plan_id)
        if not plan:
            return error_response("PLAN_NO_ENCONTRADO", f"Plan {plan_id} no existe")
        
        if plan.organizacion_id != organizacion_id:
            return error_response("FORBIDDEN", "No tiene permisos para este plan")
        
        resultado = service.vincular_medidas_existentes(plan_id)
        return success_response(data=resultado)
    except ValueError as e:
        return error_response("ERROR_VINCULAR_MEDIDAS", str(e))
    except Exception as e:
        return error_response("ERROR_VINCULAR_MEDIDAS", str(e))


# ============================================================
# RESÚMENES Y ESTADÍSTICAS
# ============================================================

@router.get("/resumen/estados")
async def resumen_estados(
    service: PlanMejoramientoService = Depends(get_plan_mejoramiento_service),
    db: sqlite3.Connection = Depends(get_db),
    current_user: dict = Depends(get_current_user)
):
    """
    Obtiene un resumen de planes por estado para la organización del usuario.
    """
    try:
        organizacion_id = current_user.get('organizacion_id')
        if not organizacion_id:
            return error_response("NO_ORG", "Usuario no tiene organización asociada")
        
        planes = service.listar_planes(organizacion_id=organizacion_id, limit=1000)
        
        resumen = {}
        for plan in planes:
            estado = plan.estado
            resumen[estado] = resumen.get(estado, 0) + 1
        
        for estado in ['borrador', 'en_revision_cda', 'pendiente_otf', 'otf_aprobado', 
                       'pendiente_resolucion', 'aprobado', 'en_curso', 'completado', 'cancelado']:
            if estado not in resumen:
                resumen[estado] = 0
        
        return success_response(data=resumen)
    except Exception as e:
        return error_response("ERROR_RESUMEN_ESTADOS", str(e))