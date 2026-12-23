"""
Rutas de organizaciones para la API VoxMi
"""

from fastapi import APIRouter, Depends, HTTPException, status
from typing import List, Optional
import sqlite3
import uuid
from datetime import datetime
from app.services.tendencia_service import obtener_tendencia_igr, obtener_estado_ceal

from app.api.dependencies import get_db, get_current_user, get_current_oal
from app.api.models.schemas import (
    OrganizacionCreate, OrganizacionUpdate, OrganizacionResponse
)
from app.api.dependencies import success_response, error_response
from pydantic import BaseModel

router = APIRouter(prefix="/organizaciones", tags=["Organizaciones"])


# Modelos de datos para endpoints adicionales
class DatosEconomicosRequest(BaseModel):
    masa_salarial_anual: float
    salario_promedio_mensual: float
    fuente: str


class SiniestralidadRequest(BaseModel):
    tasa_siniestralidad: float
    dias_perdidos: int
    n_accidentes: int
    n_ep: int
    periodo: str  # formato YYYY-MM


@router.get("/")
async def listar_organizaciones(
    skip: int = 0,
    limit: int = 100,
    rubro: Optional[str] = None,
    db: sqlite3.Connection = Depends(get_db),
    current_user: dict = Depends(get_current_oal)
):
    """
    Lista organizaciones (solo OAL).
    """
    cursor = db.cursor()
    
    query = """
        SELECT o.id, o.rut, o.razon_social, o.rubro, o.dotacion_referencia,
               o.created_at, o.updated_at,
               (SELECT s.estado_final FROM simulacion s
                WHERE s.organizacion_id = o.id
                ORDER BY s.fecha_ejecucion DESC LIMIT 1) AS estado_riesgo
        FROM organizacion o
        WHERE 1=1
    """
    params = []
    
    if rubro:
        query += " AND rubro = ?"
        params.append(rubro)
    
    query += " ORDER BY razon_social ASC LIMIT ? OFFSET ?"
    params.extend([limit, skip])
    
    cursor.execute(query, params)
    rows = cursor.fetchall()
    
    organizaciones = []
    for row in rows:
        org_id = row[0]
        
        # Obtener tendencia y estado CEAL
        tendencia = obtener_tendencia_igr(org_id)
        estado_ceal = obtener_estado_ceal(org_id)
        
        organizaciones.append({
            "id": row[0],
            "rut": row[1],
            "razon_social": row[2],
            "rubro": row[3],
            "dotacion_referencia": row[4],
            "created_at": row[5],
            "updated_at": row[6],
            "estado_riesgo": row[7],
            "tendencia": tendencia,
            "estado_ceal": estado_ceal
        })
    
    return success_response(organizaciones)


@router.post("/")
async def crear_organizacion(
    org: OrganizacionCreate,
    db: sqlite3.Connection = Depends(get_db),
    current_user: dict = Depends(get_current_oal)
):
    """
    Crea una nueva organización (solo OAL).
    """
    cursor = db.cursor()
    
    # Verificar si ya existe RUT
    cursor.execute("SELECT id FROM organizacion WHERE rut = ?", (org.rut,))
    if cursor.fetchone():
        return error_response("DUPLICATE", "Ya existe una organización con este RUT")
    
    org_id = str(uuid.uuid4())
    ahora = datetime.now().isoformat()
    
    cursor.execute("""
        INSERT INTO organizacion (
            id, rut, razon_social, rubro, dotacion_referencia,
            created_at, updated_at
        ) VALUES (?, ?, ?, ?, ?, ?, ?)
    """, (
        org_id, org.rut, org.razon_social, org.rubro,
        org.dotacion_referencia, ahora, ahora
    ))

    if current_user.get('oal_id'):
        cursor.execute("""
            INSERT INTO oal_afiliada (id, oal_id, organizacion_id, fecha_afiliacion, estado, created_at)
            VALUES (?, ?, ?, ?, 'activa', ?)
        """, (str(uuid.uuid4()), current_user['oal_id'], org_id, ahora, ahora))
    
    db.commit()
    
    return success_response({
        "id": org_id,
        "rut": org.rut,
        "razon_social": org.razon_social,
        "rubro": org.rubro,
        "dotacion_referencia": org.dotacion_referencia
    })


@router.get("/{org_id}")
async def obtener_organizacion(
    org_id: str,
    db: sqlite3.Connection = Depends(get_db),
    current_user: dict = Depends(get_current_user)
):
    """
    Obtiene una organización por ID.
    """
    cursor = db.cursor()
    
    cursor.execute("""
        SELECT id, rut, razon_social, rubro, dotacion_referencia,
               created_at, updated_at
        FROM organizacion
        WHERE id = ?
    """, (org_id,))
    
    row = cursor.fetchone()
    
    if not row:
        return error_response("NOT_FOUND", "Organización no encontrada")
    
    # Verificar permisos: OAL puede ver todas, empresa solo la suya
    if current_user['rol'] != 'super_admin_oal':
        if current_user.get('organizacion_id') != org_id:
            return error_response("FORBIDDEN", "No tiene permisos para ver esta organización")
    
    return success_response({
        "id": row[0],
        "rut": row[1],
        "razon_social": row[2],
        "rubro": row[3],
        "dotacion_referencia": row[4],
        "created_at": row[5],
        "updated_at": row[6]
    })


@router.put("/{org_id}")
async def actualizar_organizacion(
    org_id: str,
    org: OrganizacionUpdate,
    db: sqlite3.Connection = Depends(get_db),
    current_user: dict = Depends(get_current_oal)
):
    """
    Actualiza una organización (solo OAL).
    """
    cursor = db.cursor()
    
    # Verificar que existe
    cursor.execute("SELECT id FROM organizacion WHERE id = ?", (org_id,))
    if not cursor.fetchone():
        return error_response("NOT_FOUND", "Organización no encontrada")
    
    updates = []
    params = []
    
    if org.razon_social is not None:
        updates.append("razon_social = ?")
        params.append(org.razon_social)
    
    if org.rubro is not None:
        updates.append("rubro = ?")
        params.append(org.rubro)
    
    if org.dotacion_referencia is not None:
        updates.append("dotacion_referencia = ?")
        params.append(org.dotacion_referencia)
    
    if not updates:
        return success_response({"message": "No hay cambios"})
    
    updates.append("updated_at = ?")
    params.append(datetime.now().isoformat())
    params.append(org_id)
    
    query = f"UPDATE organizacion SET {', '.join(updates)} WHERE id = ?"
    cursor.execute(query, params)
    db.commit()
    
    return success_response({"message": "Organización actualizada"})


@router.delete("/{org_id}")
async def eliminar_organizacion(
    org_id: str,
    db: sqlite3.Connection = Depends(get_db),
    current_user: dict = Depends(get_current_oal)
):
    """
    Elimina una organización (solo OAL).
    """
    cursor = db.cursor()
    
    cursor.execute("SELECT id FROM organizacion WHERE id = ?", (org_id,))
    if not cursor.fetchone():
        return error_response("NOT_FOUND", "Organización no encontrada")
    
    cursor.execute("DELETE FROM organizacion WHERE id = ?", (org_id,))
    db.commit()
    
    return success_response({"message": "Organización eliminada"})


@router.post("/{organizacion_id}/datos-economicos")
async def registrar_datos_economicos(
    organizacion_id: str,
    data: DatosEconomicosRequest,
    db: sqlite3.Connection = Depends(get_db),
    current_user: dict = Depends(get_current_oal)
):
    """
    Registra datos económicos de una organización (solo OAL).
    """
    cursor = db.cursor()
    
    # Verificar que la organización existe
    cursor.execute("SELECT id FROM organizacion WHERE id = ?", (organizacion_id,))
    if not cursor.fetchone():
        raise HTTPException(status_code=404, detail="Organización no encontrada")
    
    # Insertar datos económicos
    cursor.execute("""
        INSERT INTO datos_economicos_organizacion (
            id, organizacion_id, masa_salarial_anual, salario_promedio_mensual, fuente, created_at
        ) VALUES (?, ?, ?, ?, ?, ?)
    """, (
        str(uuid.uuid4()), organizacion_id, data.masa_salarial_anual,
        data.salario_promedio_mensual, data.fuente, datetime.now().isoformat()
    ))
    db.commit()
    
    return success_response({"message": "Datos económicos registrados"})


@router.post("/{organizacion_id}/siniestralidad")
async def registrar_siniestralidad(
    organizacion_id: str,
    data: SiniestralidadRequest,
    db: sqlite3.Connection = Depends(get_db),
    current_user: dict = Depends(get_current_oal)
):
    """
    Registra datos de siniestralidad de una organización (solo OAL).
    """
    cursor = db.cursor()
    
    # Verificar que la organización existe
    cursor.execute("SELECT id FROM organizacion WHERE id = ?", (organizacion_id,))
    if not cursor.fetchone():
        raise HTTPException(status_code=404, detail="Organización no encontrada")
    
    # Insertar datos de siniestralidad
    cursor.execute("""
        INSERT INTO datos_siniestralidad_empresa (
            id, organizacion_id, tasa_siniestralidad, dias_perdidos, n_accidentes, n_ep, periodo, created_at
        ) VALUES (?, ?, ?, ?, ?, ?, ?, ?)
    """, (
        str(uuid.uuid4()), organizacion_id, data.tasa_siniestralidad,
        data.dias_perdidos, data.n_accidentes, data.n_ep, data.periodo, datetime.now().isoformat()
    ))
    db.commit()
    
    return success_response({"message": "Datos de siniestralidad registrados"})


@router.get("/{org_id}/cumplimiento")
async def obtener_cumplimiento(
    org_id: str,
    db: sqlite3.Connection = Depends(get_db),
    current_user: dict = Depends(get_current_user)
):
    """
    Obtiene el estado de cumplimiento normativo de una organización.
    Calcula porcentaje de hitos completados.
    """
    # Verificar permisos
    if current_user['rol'] != 'super_admin_oal':
        if current_user.get('organizacion_id') != org_id:
            return error_response("FORBIDDEN", "No tiene permisos")
    
    cursor = db.cursor()
    
    # Obtener hitos de la organización
    cursor.execute("""
        SELECT 
            COUNT(*) as total,
            SUM(CASE WHEN estado = 'completado' THEN 1 ELSE 0 END) as completados,
            SUM(CASE WHEN estado = 'pendiente' AND fecha_requerida < date('now') THEN 1 ELSE 0 END) as vencidos
        FROM hito_normativo
        WHERE organizacion_id = ?
    """, (org_id,))
    
    row = cursor.fetchone()
    total = row[0] or 0
    completados = row[1] or 0
    vencidos = row[2] or 0
    
    porcentaje = round(completados * 100 / total, 1) if total > 0 else 0
    
    # Obtener hitos pendientes
    cursor.execute("""
        SELECT id, tipo, descripcion, fecha_requerida, estado
        FROM hito_normativo
        WHERE organizacion_id = ? AND estado = 'pendiente'
        ORDER BY fecha_requerida ASC
    """, (org_id,))
    
    pendientes = []
    for row in cursor.fetchall():
        pendientes.append({
            "id": row[0],
            "tipo": row[1],
            "descripcion": row[2],
            "fecha_requerida": row[3],
            "estado": row[4]
        })
    
    # Obtener hitos completados recientes
    cursor.execute("""
        SELECT id, tipo, descripcion, fecha_cumplimiento
        FROM hito_normativo
        WHERE organizacion_id = ? AND estado = 'completado'
        ORDER BY fecha_cumplimiento DESC
        LIMIT 5
    """, (org_id,))
    
    completados_lista = []
    for row in cursor.fetchall():
        completados_lista.append({
            "id": row[0],
            "tipo": row[1],
            "descripcion": row[2],
            "fecha_cumplimiento": row[3]
        })
    
    return success_response({
        "organizacion_id": org_id,
        "total_hitos": total,
        "completados": completados,
        "vencidos": vencidos,
        "porcentaje_cumplimiento": porcentaje,
        "pendientes": pendientes,
        "ultimos_completados": completados_lista
    })
