"""
Endpoints API para Módulo Mutual
Tres niveles de usuario: Gerente, Jefe de Área, Prevencionista
"""
from fastapi import APIRouter, Depends, Query
from typing import Optional, List
import sqlite3

from app.api.dependencies import get_db, get_current_user, success_response, error_response
from app.core.abm.mutual import (
    GerenteGeneralService,
    JefeAreaService,
    PrevencionistaService
)

router = APIRouter(prefix="/mutual", tags=["Módulo Mutual"])


# ============================================================
# NIVEL 1 - GERENTE GENERAL (Estratégico)
# ============================================================

@router.get("/cartera/score")
async def get_score_cartera(
    db: sqlite3.Connection = Depends(get_db),
    current_user: dict = Depends(get_current_user)
):
    """Score de cartera - Nivel Gerente General"""
    try:
        service = GerenteGeneralService()
        score = service.score_cartera()
        return success_response(data=score)
    except Exception as e:
        return error_response("ERROR_SCORE_CARTERA", str(e))


@router.get("/ranking/empresas")
async def get_ranking_empresas(
    top_n: int = Query(10, ge=1, le=50),
    db: sqlite3.Connection = Depends(get_db),
    current_user: dict = Depends(get_current_user)
):
    """Ranking de empresas por riesgo - Nivel Gerente General"""
    try:
        service = GerenteGeneralService()
        ranking = service.ranking_empresas(top_n=top_n)
        return success_response(data=ranking)
    except Exception as e:
        return error_response("ERROR_RANKING_EMPRESAS", str(e))


@router.get("/proyeccion/siniestralidad")
async def get_proyeccion_siniestralidad(
    db: sqlite3.Connection = Depends(get_db),
    current_user: dict = Depends(get_current_user)
):
    """Proyección de siniestralidad de cartera - Nivel Gerente General"""
    try:
        service = GerenteGeneralService()
        proyeccion = service.proyeccion_siniestralidad()
        return success_response(data=proyeccion)
    except Exception as e:
        return error_response("ERROR_PROYECCION", str(e))


@router.get("/mapa/estrategico")
async def get_mapa_estrategico(
    db: sqlite3.Connection = Depends(get_db),
    current_user: dict = Depends(get_current_user)
):
    """Mapa estratégico de cartera - Nivel Gerente General"""
    try:
        service = GerenteGeneralService()
        mapa = service.mapa_estrategico()
        return success_response(data=mapa)
    except Exception as e:
        return error_response("ERROR_MAPA_ESTRATEGICO", str(e))


@router.get("/roi/preventivo")
async def get_roi_preventivo(
    db: sqlite3.Connection = Depends(get_db),
    current_user: dict = Depends(get_current_user)
):
    """ROI preventivo de cartera - Nivel Gerente General"""
    try:
        service = GerenteGeneralService()
        roi = service.roi_preventivo()
        return success_response(data=roi)
    except Exception as e:
        return error_response("ERROR_ROI", str(e))


# ============================================================
# NIVEL 2 - JEFE DE ÁREA (Táctico)
# ============================================================

@router.get("/alertas")
async def get_alertas_regulatorias(
    db: sqlite3.Connection = Depends(get_db),
    current_user: dict = Depends(get_current_user)
):
    """Alertas regulatorias - Nivel Jefe de Área"""
    try:
        service = JefeAreaService()
        alertas = service.alertas_regulatorias()
        return success_response(data=alertas)
    except Exception as e:
        return error_response("ERROR_ALERTAS", str(e))


@router.get("/asignacion/recursos")
async def get_asignacion_recursos(
    db: sqlite3.Connection = Depends(get_db),
    current_user: dict = Depends(get_current_user)
):
    """Asignación de recursos - Nivel Jefe de Área"""
    try:
        service = JefeAreaService()
        asignacion = service.asignacion_recursos()
        return success_response(data=asignacion)
    except Exception as e:
        return error_response("ERROR_ASIGNACION", str(e))


@router.get("/comparativa/sectorial")
async def get_comparativa_sectorial(
    sector: Optional[str] = Query(None),
    db: sqlite3.Connection = Depends(get_db),
    current_user: dict = Depends(get_current_user)
):
    """Comparativa sectorial - Nivel Jefe de Área"""
    try:
        service = JefeAreaService()
        comparativa = service.comparativa_sectorial(sector)
        return success_response(data=comparativa)
    except Exception as e:
        return error_response("ERROR_COMPARATIVA", str(e))


# ============================================================
# NIVEL 3 - PREVENCIONISTA (Operativo)
# ============================================================

@router.get("/empresa/{org_id}/cc-ranking")
async def get_ranking_cc(
    org_id: str,
    top_n: int = Query(5, ge=1, le=20),
    db: sqlite3.Connection = Depends(get_db),
    current_user: dict = Depends(get_current_user)
):
    """Ranking de CC por riesgo - Nivel Prevencionista"""
    try:
        service = PrevencionistaService()
        ranking = service.ranking_cc(org_id, top_n=top_n)
        return success_response(data=ranking)
    except Exception as e:
        return error_response("ERROR_RANKING_CC", str(e))


@router.get("/empresa/{org_id}/cc/{cc_id}/briefing")
async def get_briefing_pre_visita(
    org_id: str,
    cc_id: str,
    db: sqlite3.Connection = Depends(get_db),
    current_user: dict = Depends(get_current_user)
):
    """Briefing pre-visita - Nivel Prevencionista"""
    try:
        service = PrevencionistaService()
        briefing = service.briefing_pre_visita(cc_id, org_id)
        if 'error' in briefing:
            return error_response("ERROR_BRIEFING", briefing['error'])
        return success_response(data=briefing)
    except Exception as e:
        return error_response("ERROR_BRIEFING", str(e))


@router.get("/empresa/{org_id}/estado")
async def get_estado_empresa(
    org_id: str,
    db: sqlite3.Connection = Depends(get_db),
    current_user: dict = Depends(get_current_user)
):
    """Estado completo de una empresa - Nivel Prevencionista"""
    try:
        service = PrevencionistaService()
        # Usar el método de la clase base
        estado = service.get_estado_empresa(org_id)
        return success_response(data=estado)
    except Exception as e:
        return error_response("ERROR_ESTADO_EMPRESA", str(e))


@router.get("/estado-completo/{org_id}")
async def get_estado_completo(
    org_id: str,
    db: sqlite3.Connection = Depends(get_db),
    current_user: dict = Depends(get_current_user)
):
    """
    Endpoint ÚNICO que devuelve TODOS los datos del dashboard mutual.
    """
    try:
        service = GerenteGeneralService()
        jefe_service = JefeAreaService()
        
        estado = service.get_estado_empresa(org_id)
        ranking_empresas = service.ranking_empresas(top_n=10)
        score = service.score_cartera()
        alertas = jefe_service.alertas_regulatorias()
        asignacion = jefe_service.asignacion_recursos()
        proyeccion = service.proyeccion_siniestralidad()
        roi = service.roi_preventivo()
        
        return success_response(data={
            'estado_empresa': estado,
            'ranking_empresas': ranking_empresas,
            'score_cartera': score,
            'alertas': alertas,
            'asignacion_recursos': asignacion,
            'proyeccion': proyeccion,
            'roi': roi,
            'organizacion_id': org_id
        })
        
    except Exception as e:
        return error_response("ERROR_ESTADO_COMPLETO", str(e))


@router.post("/iei")
async def calcular_iei(
    antes: dict,
    despues: dict,
    proyectado: dict,
    db: sqlite3.Connection = Depends(get_db),
    current_user: dict = Depends(get_current_user)
):
    """Índice Efectividad Intervención (IEI)"""
    try:
        service = PrevencionistaService()
        iei = service.calcular_iei(antes, despues, proyectado)
        return success_response(data=iei)
    except Exception as e:
        return error_response("ERROR_IEI", str(e))