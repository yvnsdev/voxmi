# -*- coding: utf-8 -*-
"""
Endpoint de Feedback Loop - Recalibración Automática
"""

from fastapi import APIRouter, Depends
from app.api.dependencies import get_current_oal, success_response, error_response
from app.services.feedback_service import (
    recalibrar_organizacion,
    obtener_estado_recalibracion,
    verificar_desviacion
)

router = APIRouter(prefix="/feedback", tags=["Feedback Loop"])


@router.post("/recalibrar/{org_id}")
async def recalibrar(
    org_id: str,
    force: bool = False,
    current_user: dict = Depends(get_current_oal)
):
    """
    Ejecuta recalibración automática para una organización
    
    Args:
        org_id: UUID de la organización
        force: Si True, fuerza recalibración aunque no haya desviación
    """
    try:
        resultado = recalibrar_organizacion(org_id, force)
        return success_response(resultado)
    except Exception as e:
        return error_response("ERROR", str(e))


@router.get("/estado/{org_id}")
async def estado_recalibracion(
    org_id: str,
    current_user: dict = Depends(get_current_oal)
):
    """
    Obtiene el estado de recalibración de una organización
    """
    try:
        estado = obtener_estado_recalibracion(org_id)
        requiere, delta, tendencia = verificar_desviacion(org_id)
        
        estado["requiere_recalibracion"] = requiere
        estado["delta_actual"] = delta
        estado["tendencia"] = tendencia
        
        return success_response(estado)
    except Exception as e:
        return error_response("ERROR", str(e))


@router.post("/recalibrar-todas")
async def recalibrar_todas(
    current_user: dict = Depends(get_current_oal)
):
    """
    Ejecuta recalibración automática para todas las organizaciones
    """
    from app.services.feedback_service import _get_connection
    
    conn = _get_connection()
    cursor = conn.cursor()
    
    cursor.execute("SELECT id FROM organizacion")
    orgs = [row[0] for row in cursor.fetchall()]
    conn.close()
    
    resultados = []
    for org_id in orgs:
        try:
            resultado = recalibrar_organizacion(org_id)
            resultados.append({
                "org_id": org_id,
                "status": resultado["status"],
                "delta": resultado.get("delta_promedio", 0)
            })
        except Exception as e:
            resultados.append({
                "org_id": org_id,
                "status": "error",
                "error": str(e)
            })
    
    return success_response({
        "total": len(resultados),
        "resultados": resultados
    })