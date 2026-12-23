"""
Rutas de Alertas para la API VoxMi
"""

from fastapi import APIRouter, Depends, HTTPException
from typing import Optional, List
import sqlite3
from datetime import datetime

from app.api.dependencies import get_db, get_current_user, get_current_oal, get_current_empresa, success_response, error_response

router = APIRouter(prefix="/alertas", tags=["Alertas"])


# =====================================================
# Tipos de alerta (catálogo)
# =====================================================

# Los tipos de alerta están definidos en la BD
# a1_r3, a2_r4, a3_prescripcion, a4_verificacion, a5_ceal_vencimiento


@router.get("/")
async def listar_alertas(
    organizacion_id: Optional[str] = None,
    estado: str = "activa",
    nivel: Optional[str] = None,
    limit: int = 50,
    db: sqlite3.Connection = Depends(get_db),
    current_user: dict = Depends(get_current_user)
):
    """
    Lista las alertas de una organización (o todas si es OAL).
    """
    cursor = db.cursor()
    
    # Construir query
    query = """
        SELECT a.id, a.organizacion_id, o.razon_social, a.tipo_alerta_id, 
               ta.nombre as tipo_nombre, ta.grupo, ta.nivel, a.fecha_generacion,
               a.estado, a.detalle_json
        FROM alerta a
        JOIN tipo_alerta ta ON a.tipo_alerta_id = ta.id
        JOIN organizacion o ON a.organizacion_id = o.id
        WHERE a.estado = ?
    """
    params = [estado]
    
    if current_user['rol'] != 'super_admin_oal':
        # Usuario normal solo ve sus alertas
        query += " AND a.organizacion_id = ?"
        params.append(current_user.get('organizacion_id'))
    elif organizacion_id:
        # OAL puede filtrar por organización
        query += " AND a.organizacion_id = ?"
        params.append(organizacion_id)
    
    if nivel:
        query += " AND ta.nivel = ?"
        params.append(nivel)
    
    query += " ORDER BY a.fecha_generacion DESC LIMIT ?"
    params.append(limit)
    
    cursor.execute(query, params)
    
    alertas = []
    for row in cursor.fetchall():
        alertas.append({
            "id": row[0],
            "organizacion_id": row[1],
            "organizacion_nombre": row[2],
            "tipo_alerta_id": row[3],
            "tipo": row[4],
            "grupo": row[5],
            "nivel": row[6],
            "fecha_generacion": row[7],
            "estado": row[8],
            "detalle": row[9]
        })
    
    return success_response(alertas)


@router.get("/tipos")
async def listar_tipos_alerta(
    db: sqlite3.Connection = Depends(get_db),
    current_user: dict = Depends(get_current_user)
):
    """
    Lista los tipos de alerta disponibles (catálogo).
    """
    cursor = db.cursor()
    
    cursor.execute("""
        SELECT id, nombre, grupo, nivel, descripcion, accion_requerida, responsable, plazo_respuesta_horas
        FROM tipo_alerta
        WHERE activo = 1
        ORDER BY grupo, nivel
    """)
    
    tipos = []
    for row in cursor.fetchall():
        tipos.append({
            "id": row[0],
            "nombre": row[1],
            "grupo": row[2],
            "nivel": row[3],
            "descripcion": row[4],
            "accion_requerida": row[5],
            "responsable": row[6],
            "plazo_respuesta_horas": row[7]
        })
    
    return success_response(tipos)


@router.get("/{alerta_id}")
async def obtener_alerta(
    alerta_id: str,
    db: sqlite3.Connection = Depends(get_db),
    current_user: dict = Depends(get_current_user)
):
    """
    Obtiene el detalle de una alerta.
    """
    cursor = db.cursor()
    
    cursor.execute("""
        SELECT a.id, a.organizacion_id, o.razon_social, a.tipo_alerta_id, 
               ta.nombre as tipo_nombre, ta.grupo, ta.nivel, ta.descripcion as tipo_descripcion,
               ta.accion_requerida, ta.responsable, ta.plazo_respuesta_horas,
               a.fecha_generacion, a.fecha_resolucion, a.estado, a.detalle_json
        FROM alerta a
        JOIN tipo_alerta ta ON a.tipo_alerta_id = ta.id
        JOIN organizacion o ON a.organizacion_id = o.id
        WHERE a.id = ?
    """, (alerta_id,))
    
    row = cursor.fetchone()
    
    if not row:
        return error_response("NOT_FOUND", "Alerta no encontrada")
    
    # Verificar permisos
    if current_user['rol'] != 'super_admin_oal':
        if current_user.get('organizacion_id') != row[1]:
            return error_response("FORBIDDEN", "No tiene permisos")
    
    return success_response({
        "id": row[0],
        "organizacion_id": row[1],
        "organizacion_nombre": row[2],
        "tipo_alerta_id": row[3],
        "tipo": row[4],
        "grupo": row[5],
        "nivel": row[6],
        "descripcion": row[7],
        "accion_requerida": row[8],
        "responsable": row[9],
        "plazo_respuesta_horas": row[10],
        "fecha_generacion": row[11],
        "fecha_resolucion": row[12],
        "estado": row[13],
        "detalle": row[14]
    })


@router.put("/{alerta_id}/resolver")
async def resolver_alerta(
    alerta_id: str,
    comentario: Optional[str] = None,
    db: sqlite3.Connection = Depends(get_db),
    current_user: dict = Depends(get_current_user)
):
    """
    Marca una alerta como resuelta.
    """
    cursor = db.cursor()
    
    # Verificar que la alerta existe
    cursor.execute("SELECT organizacion_id, estado FROM alerta WHERE id = ?", (alerta_id,))
    row = cursor.fetchone()
    
    if not row:
        return error_response("NOT_FOUND", "Alerta no encontrada")
    
    # Verificar permisos
    if current_user['rol'] != 'super_admin_oal':
        if current_user.get('organizacion_id') != row[0]:
            return error_response("FORBIDDEN", "No tiene permisos")
    
    if row[1] == 'resuelta':
        return success_response({"message": "Alerta ya estaba resuelta"})
    
    # Actualizar
    cursor.execute("""
        UPDATE alerta
        SET estado = 'resuelta', fecha_resolucion = ?, resuelta_por = ?, comentario_resolucion = ?
        WHERE id = ?
    """, (datetime.now().isoformat(), current_user.get('id'), comentario, alerta_id))
    
    db.commit()
    
    return success_response({"message": "Alerta resuelta"})


@router.post("/generar")
async def generar_alertas_manual(
    organizacion_id: str,
    db: sqlite3.Connection = Depends(get_db),
    current_user: dict = Depends(get_current_oal)
):
    """
    Genera alertas manualmente (ejecuta evaluación de reglas).
    Solo disponible para OAL.
    """
    from app.core.abm.alertas_service import generar_alertas_para_organizacion
    
    try:
        alertas = generar_alertas_para_organizacion(organizacion_id)
        
        return success_response({
            "alertas_generadas": len(alertas),
            "alertas": alertas
        })
        
    except Exception as e:
        return error_response("GENERATE_ERROR", str(e))


@router.get("/resumen/{organizacion_id}")
async def resumen_alertas(
    organizacion_id: str,
    db: sqlite3.Connection = Depends(get_db),
    current_user: dict = Depends(get_current_user)
):
    """
    Obtiene un resumen de alertas para el dashboard.
    """
    # Verificar permisos
    if current_user['rol'] != 'super_admin_oal':
        if current_user.get('organizacion_id') != organizacion_id:
            return error_response("FORBIDDEN", "No tiene permisos")
    
    cursor = db.cursor()
    
    # Contar alertas por nivel
    cursor.execute("""
        SELECT ta.nivel, COUNT(*)
        FROM alerta a
        JOIN tipo_alerta ta ON a.tipo_alerta_id = ta.id
        WHERE a.organizacion_id = ? AND a.estado = 'activa'
        GROUP BY ta.nivel
    """, (organizacion_id,))
    
    niveles = {}
    for row in cursor.fetchall():
        niveles[row[0]] = row[1]
    
    # Alertas críticas (últimas 5)
    cursor.execute("""
        SELECT a.id, ta.nombre, ta.nivel, a.fecha_generacion, a.detalle_json
        FROM alerta a
        JOIN tipo_alerta ta ON a.tipo_alerta_id = ta.id
        WHERE a.organizacion_id = ? AND a.estado = 'activa' AND ta.nivel IN ('critica', 'alta')
        ORDER BY a.fecha_generacion DESC
        LIMIT 5
    """, (organizacion_id,))
    
    criticas = []
    for row in cursor.fetchall():
        criticas.append({
            "id": row[0],
            "tipo": row[1],
            "nivel": row[2],
            "fecha_generacion": row[3],
            "detalle": row[4]
        })
    
    return success_response({
        "total_activas": sum(niveles.values()),
        "por_nivel": niveles,
        "criticas_recientes": criticas
    })