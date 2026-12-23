"""
Rutas de Reportes para la API VoxMi
"""

from fastapi import APIRouter, Depends, HTTPException, Response
from typing import Optional
import sqlite3
import json
from datetime import datetime
import io

from app.api.dependencies import get_db, get_current_user, get_current_oal, get_current_empresa, success_response, error_response

router = APIRouter(prefix="/reportes", tags=["Reportes"])


# =====================================================
# Reporte Normativo (CEAL-SM)
# =====================================================

@router.get("/normativo")
async def reporte_normativo(
    organizacion_id: str,
    formato: str = "json",
    db: sqlite3.Connection = Depends(get_db),
    current_user: dict = Depends(get_current_user)
):
    """
    Genera reporte normativo CEAL-SM para SUSESO/MINSAL.
    
    - **organizacion_id**: UUID de la organización
    - **formato**: 'json' o 'pdf' (pdf por implementar)
    """
    # Verificar permisos
    if current_user['rol'] != 'super_admin_oal':
        if current_user.get('organizacion_id') != organizacion_id:
            return error_response("FORBIDDEN", "No tiene permisos")
    
    cursor = db.cursor()
    
    # Obtener última aplicación CEAL-SM
    cursor.execute("""
        SELECT id, fecha_aplicacion, n_respuestas, estado_riesgo_ct, puntaje_total
        FROM ceal_sm_aplicacion
        WHERE organizacion_id = ?
        ORDER BY fecha_aplicacion DESC
        LIMIT 1
    """, (organizacion_id,))
    
    aplicacion = cursor.fetchone()
    
    if not aplicacion:
        return error_response("NOT_FOUND", "No hay aplicaciones CEAL-SM para esta organización")
    
    # Obtener resultados por dimensión
    cursor.execute("""
        SELECT dimension, pct_riesgo_bajo, pct_riesgo_medio, pct_riesgo_alto, puntaje_asignado
        FROM ceal_sm_dimension_normativo
        WHERE aplicacion_id = ?
        ORDER BY dimension
    """, (aplicacion[0],))
    
    dimensiones = []
    for row in cursor.fetchall():
        dimensiones.append({
            "dimension": row[0],
            "pct_riesgo_bajo": row[1],
            "pct_riesgo_medio": row[2],
            "pct_riesgo_alto": row[3],
            "puntaje_asignado": row[4]
        })
    
    # Obtener organización
    cursor.execute("SELECT razon_social, rubro FROM organizacion WHERE id = ?", (organizacion_id,))
    org = cursor.fetchone()
    
    reporte = {
        "tipo": "reporte_normativo",
        "fecha_generacion": datetime.now().isoformat(),
        "organizacion": {
            "id": organizacion_id,
            "razon_social": org[0] if org else "Desconocida",
            "rubro": org[1] if org else "Desconocido"
        },
        "aplicacion_ceal": {
            "id": aplicacion[0],
            "fecha_aplicacion": aplicacion[1],
            "n_respuestas": aplicacion[2],
            "estado_riesgo_ct": aplicacion[3],
            "puntaje_total": aplicacion[4]
        },
        "dimensiones": dimensiones
    }
    
    if formato == "pdf":
        # Por ahora, retornar JSON con mensaje
        return success_response({
            "mensaje": "Formato PDF disponible próximamente",
            "datos": reporte
        })
    
    return success_response(reporte)


# =====================================================
# Reporte de Gestión (Comité, Medidas, Cumplimiento)
# =====================================================

@router.get("/gestion")
async def reporte_gestion(
    organizacion_id: str,
    db: sqlite3.Connection = Depends(get_db),
    current_user: dict = Depends(get_current_user)
):
    """
    Genera reporte de gestión (comité, medidas, cumplimiento).
    """
    # Verificar permisos
    if current_user['rol'] != 'super_admin_oal':
        if current_user.get('organizacion_id') != organizacion_id:
            return error_response("FORBIDDEN", "No tiene permisos")
    
    cursor = db.cursor()
    
    # Obtener comité
    cursor.execute("""
        SELECT id, estado, fecha_constitucion, n_miembros_empleador, n_miembros_trabajadores
        FROM comite_aplicacion
        WHERE organizacion_id = ? AND (fecha_termino IS NULL OR fecha_termino > date('now'))
        ORDER BY created_at DESC LIMIT 1
    """, (organizacion_id,))
    
    comite = cursor.fetchone()
    comite_info = {
        "existe": comite is not None,
        "estado": comite[1] if comite else None,
        "fecha_constitucion": comite[2] if comite else None,
        "miembros_empleador": comite[3] if comite else 0,
        "miembros_trabajadores": comite[4] if comite else 0
    } if comite else {"existe": False}
    
    # Obtener medidas por estado
    cursor.execute("""
        SELECT estado, COUNT(*)
        FROM medida_intervencion
        WHERE organizacion_id = ?
        GROUP BY estado
    """, (organizacion_id,))
    
    medidas = {row[0]: row[1] for row in cursor.fetchall()}
    
    # Obtener hitos normativos
    cursor.execute("""
        SELECT tipo, estado, COUNT(*)
        FROM hito_normativo
        WHERE organizacion_id = ?
        GROUP BY tipo, estado
    """, (organizacion_id,))
    
    hitos = {}
    for row in cursor.fetchall():
        key = f"{row[0]}_{row[1]}"
        hitos[key] = row[2]
    
    # Obtener ciclo de vigilancia
    cursor.execute("""
        SELECT numero_ciclo, estado, estado_riesgo_inicial, egreso_programa
        FROM ciclo_vigilancia
        WHERE organizacion_id = ? AND egreso_programa = 0
        ORDER BY numero_ciclo DESC LIMIT 1
    """, (organizacion_id,))
    
    ciclo = cursor.fetchone()
    ciclo_info = {
        "existe": ciclo is not None,
        "numero_ciclo": ciclo[0] if ciclo else None,
        "estado": ciclo[1] if ciclo else None,
        "riesgo_inicial": ciclo[2] if ciclo else None,
        "egreso_programa": ciclo[3] if ciclo else False
    } if ciclo else {"existe": False}
    
    reporte = {
        "tipo": "reporte_gestion",
        "fecha_generacion": datetime.now().isoformat(),
        "organizacion_id": organizacion_id,
        "comite": comite_info,
        "medidas": medidas,
        "hitos": hitos,
        "ciclo_vigilancia": ciclo_info
    }
    
    return success_response(reporte)


# =====================================================
# Reporte ROI
# =====================================================

@router.get("/roi")
async def reporte_roi(
    organizacion_id: str,
    costo_voxmi_mensual: float = 600000,
    db: sqlite3.Connection = Depends(get_db),
    current_user: dict = Depends(get_current_user)
):
    """
    Genera reporte de Retorno sobre Inversión (ROI).
    """
    from app.core.abm.roi_service import calcular_roi_rapido
    
    # Verificar permisos
    if current_user['rol'] != 'super_admin_oal':
        if current_user.get('organizacion_id') != organizacion_id:
            return error_response("FORBIDDEN", "No tiene permisos")
    
    try:
        resultado = calcular_roi_rapido(organizacion_id, costo_voxmi_mensual)
        
        if 'error' in resultado:
            return error_response("ROI_ERROR", resultado['error'])
        
        # Enriquecer con metadata
        resultado['tipo'] = 'reporte_roi'
        resultado['fecha_generacion'] = datetime.now().isoformat()
        
        return success_response(resultado)
        
    except Exception as e:
        return error_response("ROI_ERROR", str(e))

# =====================================================
# Reporte Consolidado OAL (para Mutual)
# =====================================================

def _calcular_prioridad(estado_ceal: str, hitos_vencidos: int,
                        estado_proyeccion_codigo: str, dias_vence_ceal: int) -> dict:
    """
    Calcula la prioridad de atención de una empresa en el portfolio OAL.
    El nivel 1 es el más urgente.
    """
    estado_proy = estado_proyeccion_codigo or ""

    if "R4" in estado_proy:
        return {"nivel": 1, "etiqueta": "Atención urgente", "urgente": True}

    if "R3" in estado_proy and estado_ceal == "alto":
        return {"nivel": 2, "etiqueta": "Intervención requerida", "urgente": True}

    if hitos_vencidos and hitos_vencidos > 0:
        return {"nivel": 3, "etiqueta": "Plazo vencido", "urgente": True}

    if "R3" in estado_proy:
        return {"nivel": 4, "etiqueta": "Seguimiento activo", "urgente": False}

    if dias_vence_ceal is not None and 0 < dias_vence_ceal <= 90:
        return {"nivel": 5, "etiqueta": "Programar diagnóstico", "urgente": False}

    if not estado_ceal:
        return {"nivel": 6, "etiqueta": "Sin diagnóstico", "urgente": False}

    return {"nivel": 7, "etiqueta": "Al día", "urgente": False}


@router.get("/oal/consolidado")
async def reporte_oal_consolidado(
    sector: Optional[str] = None,
    estado_riesgo: Optional[str] = None,
    db: sqlite3.Connection = Depends(get_db),
    current_user: dict = Depends(get_current_oal)
):
    """
    Reporte consolidado para OAL (todas las empresas afiliadas).
    Incluye estado del comité, hitos vencidos, prioridad de atención.
    Solo disponible para usuarios OAL.
    """
    cursor = db.cursor()
    
    # Obtener oal_id del usuario actual
    cursor.execute("""
        SELECT oal_id FROM usuario WHERE id = ?
    """, (current_user.get('id'),))
    user_row = cursor.fetchone()
    if not user_row:
        return error_response("NOT_FOUND", "Usuario no tiene OAL asociada")
    
    oal_id = user_row[0]
    
    # Consulta extendida con JOINs adicionales
    query = """
        SELECT o.id, o.razon_social, o.rubro, o.dotacion_referencia,
               c.estado_riesgo_ct as ultimo_riesgo,
               c.fecha_aplicacion as ultima_fecha_ceal,
               comite.estado as estado_comite,
               comite.ultima_actividad_comite,
               hitos.hitos_vencidos,
               proy.estado as estado_proyeccion_codigo,
               proy.iep_promedio as nivel_exposicion,
               proy.fecha_proyeccion,
               julianday('now') - julianday(c.fecha_aplicacion) as dias_ultimo_ceal,
               (julianday(c.fecha_aplicacion) + 730 - julianday('now')) as dias_vence_ceal
        FROM organizacion o
        INNER JOIN oal_afiliada oa ON o.id = oa.organizacion_id
        
        LEFT JOIN (
            SELECT organizacion_id, estado_riesgo_ct, fecha_aplicacion,
                   ROW_NUMBER() OVER (PARTITION BY organizacion_id ORDER BY fecha_aplicacion DESC) as rn
            FROM ceal_sm_aplicacion
            WHERE n_respuestas >= 26
        ) c ON o.id = c.organizacion_id AND c.rn = 1
        
        -- JOIN 1: Estado del comité
        LEFT JOIN (
            SELECT organizacion_id,
                   CASE 
                       WHEN fecha_termino IS NOT NULL THEN 'terminado'
                       WHEN estado = 'constituido' THEN 'activo'
                       ELSE 'no_constituido'
                   END as estado,
                   MAX(created_at) as ultima_actividad_comite
            FROM comite_aplicacion
            GROUP BY organizacion_id
        ) comite ON o.id = comite.organizacion_id
        
        -- JOIN 2: Hitos vencidos
        LEFT JOIN (
            SELECT organizacion_id,
                   COUNT(*) as hitos_vencidos
            FROM hito_normativo
            WHERE estado = 'pendiente'
              AND fecha_requerida < date('now')
            GROUP BY organizacion_id
        ) hitos ON o.id = hitos.organizacion_id
        
        -- JOIN 3: Última proyección ABM
        LEFT JOIN (
            SELECT s.organizacion_id,
                   em.estado,
                   em.iep_promedio,
                   s.fecha_ejecucion as fecha_proyeccion
            FROM simulacion s
            JOIN evolucion_mensual em ON s.id = em.simulacion_id
                AND em.mes = s.meses_simulados
            WHERE s.tag = 'proyeccion_sin_intervencion'
              AND s.fecha_ejecucion = (
                  SELECT MAX(s2.fecha_ejecucion)
                  FROM simulacion s2
                  WHERE s2.organizacion_id = s.organizacion_id
                    AND s2.tag = 'proyeccion_sin_intervencion'
              )
        ) proy ON o.id = proy.organizacion_id
        
        WHERE oa.oal_id = ?
    """
    params = [oal_id]
    
    if sector:
        query += " AND o.rubro = ?"
        params.append(sector)
    
    if estado_riesgo:
        query += " AND c.estado_riesgo_ct = ?"
        params.append(estado_riesgo)
    
    query += " ORDER BY o.razon_social"
    
    cursor.execute(query, params)
    rows = cursor.fetchall()
    
    empresas = []
    resumen_counts = {
        "atencion_urgente": 0,
        "seguimiento_activo": 0,
        "al_dia": 0,
        "sin_diagnostico": 0
    }
    
    for row in rows:
        # Calcular prioridad
        prioridad = _calcular_prioridad(
            estado_ceal=row["ultimo_riesgo"],
            hitos_vencidos=row["hitos_vencidos"] or 0,
            estado_proyeccion_codigo=row["estado_proyeccion_codigo"] or "",
            dias_vence_ceal=row["dias_vence_ceal"] if row["dias_vence_ceal"] else None
        )
        
        # Señal de alerta temprana
        senal_alerta = (
            row["ultimo_riesgo"] is not None and
            row["estado_proyeccion_codigo"] and
            "R3" in row["estado_proyeccion_codigo"] and
            row["ultimo_riesgo"] in ["bajo", "medio"]
        )
        
        empresa = {
            "id": row["id"],
            "razon_social": row["razon_social"],
            "rubro": row["rubro"],
            "dotacion": row["dotacion_referencia"],
            "ultimo_estado_riesgo": row["ultimo_riesgo"],
            "ultima_fecha_ceal": row["ultima_fecha_ceal"],
            "estado_comite": row["estado_comite"] or "no_constituido",
            "hitos_vencidos": row["hitos_vencidos"] or 0,
            "estado_proyeccion_codigo": row["estado_proyeccion_codigo"],
            "senal_alerta_temprana": senal_alerta,
            "prioridad_atencion": prioridad
        }
        empresas.append(empresa)
        
        # Actualizar conteos de resumen
        if prioridad["nivel"] <= 3:
            resumen_counts["atencion_urgente"] += 1
        elif prioridad["nivel"] in [4, 5]:
            resumen_counts["seguimiento_activo"] += 1
        elif prioridad["nivel"] == 7:
            resumen_counts["al_dia"] += 1
        elif prioridad["nivel"] == 6:
            resumen_counts["sin_diagnostico"] += 1
    
    # Estadísticas agregadas
    cursor.execute("""
        SELECT 
            COUNT(*) as total_empresas,
            SUM(CASE WHEN c.estado_riesgo_ct = 'alto' THEN 1 ELSE 0 END) as riesgo_alto,
            SUM(CASE WHEN c.estado_riesgo_ct = 'medio' THEN 1 ELSE 0 END) as riesgo_medio,
            SUM(CASE WHEN c.estado_riesgo_ct = 'bajo' THEN 1 ELSE 0 END) as riesgo_bajo,
            SUM(CASE WHEN c.estado_riesgo_ct IS NULL THEN 1 ELSE 0 END) as sin_medicion
        FROM organizacion o
        INNER JOIN oal_afiliada oa ON o.id = oa.organizacion_id
        LEFT JOIN (
            SELECT organizacion_id, estado_riesgo_ct,
                   ROW_NUMBER() OVER (PARTITION BY organizacion_id ORDER BY fecha_aplicacion DESC) as rn
            FROM ceal_sm_aplicacion
        ) c ON o.id = c.organizacion_id AND c.rn = 1
        WHERE oa.oal_id = ?
    """, (oal_id,))
    
    stats = cursor.fetchone()
    
    return success_response({
        "fecha_generacion": datetime.now().isoformat(),
        "resumen": {
            "total_empresas": stats[0],
            "riesgo_alto": stats[1] or 0,
            "riesgo_medio": stats[2] or 0,
            "riesgo_bajo": stats[3] or 0,
            "sin_medicion": stats[4] or 0,
            "atencion_urgente": resumen_counts["atencion_urgente"],
            "seguimiento_activo": resumen_counts["seguimiento_activo"],
            "al_dia": resumen_counts["al_dia"],
            "sin_diagnostico": resumen_counts["sin_diagnostico"]
        },
        "empresas": empresas
    })

# =====================================================
# B1.4 — Alertas del portfolio OAL
# =====================================================

@router.get("/oal/alertas")
async def alertas_portfolio_oal(
    db: sqlite3.Connection = Depends(get_db),
    current_user: dict = Depends(get_current_oal)
):
    """
    Consolida los eventos urgentes de todas las empresas afiliadas.
    Ordenado por urgencia. Máximo 20 alertas.
    """
    cursor = db.cursor()

    # Obtener oal_id del usuario
    cursor.execute("SELECT oal_id FROM usuario WHERE id = ?", (current_user["id"],))
    row = cursor.fetchone()
    if not row:
        return error_response("NOT_FOUND", "OAL no encontrada")
    oal_id = row["oal_id"]

    alertas = []

    # 1. Hitos normativos vencidos
    cursor.execute("""
        SELECT hn.organizacion_id, o.razon_social,
               hn.tipo, hn.descripcion, hn.fecha_requerida,
               julianday('now') - julianday(hn.fecha_requerida) as dias_vencida
        FROM hito_normativo hn
        JOIN organizacion o ON hn.organizacion_id = o.id
        JOIN oal_afiliada oa ON o.id = oa.organizacion_id
        WHERE oa.oal_id = ? AND hn.estado = 'pendiente'
        AND hn.fecha_requerida < date('now')
        ORDER BY hn.fecha_requerida ASC
        LIMIT 10
    """, (oal_id,))

    for row in cursor.fetchall():
        dias = int(row["dias_vencida"])
        alertas.append({
            "organizacion_id": row["organizacion_id"],
            "organizacion_nombre": row["razon_social"],
            "tipo": "plazo_vencido",
            "mensaje": f"El plazo para '{row['descripcion']}' venció hace {dias} días",
            "urgente": True,
            "accion_sugerida": "Revisar y regularizar el cumplimiento",
            "fecha_referencia": row["fecha_requerida"]
        })

    # 2. CEAL próximo a vencer (< 90 días)
    cursor.execute("""
        SELECT o.id, o.razon_social, MAX(ca.fecha_aplicacion) as ultima_aplicacion
        FROM organizacion o
        JOIN oal_afiliada oa ON o.id = oa.organizacion_id
        LEFT JOIN ceal_sm_aplicacion ca ON o.id = ca.organizacion_id
        WHERE oa.oal_id = ?
        GROUP BY o.id
        HAVING MAX(ca.fecha_aplicacion) IS NOT NULL
        AND julianday(MAX(ca.fecha_aplicacion)) + 730 - julianday('now') BETWEEN 0 AND 90
    """, (oal_id,))

    for row in cursor.fetchall():
        from datetime import datetime, timedelta
        fecha_vence = (datetime.fromisoformat(row["ultima_aplicacion"])
                       + timedelta(days=730)).date().isoformat()
        alertas.append({
            "organizacion_id": row["id"],
            "organizacion_nombre": row["razon_social"],
            "tipo": "ceal_por_vencer",
            "mensaje": f"El cuestionario CEAL-SM vence el {fecha_vence}",
            "urgente": False,
            "accion_sugerida": "Programar nueva aplicación del cuestionario",
            "fecha_referencia": fecha_vence
        })

    # 3. Empresas sin CEAL
    cursor.execute("""
        SELECT o.id, o.razon_social
        FROM organizacion o
        JOIN oal_afiliada oa ON o.id = oa.organizacion_id
        WHERE oa.oal_id = ?
        AND NOT EXISTS (
            SELECT 1 FROM ceal_sm_aplicacion ca
            WHERE ca.organizacion_id = o.id
            AND ca.fecha_aplicacion >= date('now', '-730 days')
            AND ca.n_respuestas >= 26
        )
        LIMIT 5
    """, (oal_id,))

    for row in cursor.fetchall():
        alertas.append({
            "organizacion_id": row["id"],
            "organizacion_nombre": row["razon_social"],
            "tipo": "sin_diagnostico",
            "mensaje": "La organización no tiene diagnóstico CEAL-SM vigente",
            "urgente": False,
            "accion_sugerida": "Coordinar aplicación del cuestionario CEAL-SM",
            "fecha_referencia": None
        })

    # Ordenar: urgentes primero, luego por fecha
    alertas.sort(key=lambda x: (not x["urgente"], x["fecha_referencia"] or "9999"))

    return success_response({
        "alertas": alertas[:20],
        "total": len(alertas),
        "urgentes": sum(1 for a in alertas if a["urgente"])
    })

# =====================================================
# Exportar todo (descargar todos los datos de una organización)
# =====================================================

@router.get("/exportar-todo/{organizacion_id}")
async def exportar_todo(
    organizacion_id: str,
    db: sqlite3.Connection = Depends(get_db),
    current_user: dict = Depends(get_current_user)
):
    """
    Exporta todos los datos de una organización en formato JSON.
    """
    # Verificar permisos
    if current_user['rol'] != 'super_admin_oal':
        if current_user.get('organizacion_id') != organizacion_id:
            return error_response("FORBIDDEN", "No tiene permisos")
    
    cursor = db.cursor()
    
    export_data = {
        "organizacion_id": organizacion_id,
        "fecha_exportacion": datetime.now().isoformat(),
        "version": "1.0"
    }
    
    # 1. Organización
    cursor.execute("SELECT * FROM organizacion WHERE id = ?", (organizacion_id,))
    org = cursor.fetchone()
    if org:
        export_data["organizacion"] = dict(org)
    
    # 2. Calibraciones
    cursor.execute("SELECT * FROM calibracion WHERE organizacion_id = ?", (organizacion_id,))
    export_data["calibraciones"] = [dict(row) for row in cursor.fetchall()]
    
    # 3. Simulaciones
    cursor.execute("SELECT * FROM simulacion WHERE organizacion_id = ?", (organizacion_id,))
    export_data["simulaciones"] = [dict(row) for row in cursor.fetchall()]
    
    # 4. Aplicaciones CEAL-SM
    cursor.execute("SELECT * FROM ceal_sm_aplicacion WHERE organizacion_id = ?", (organizacion_id,))
    export_data["aplicaciones_ceal"] = [dict(row) for row in cursor.fetchall()]
    
    # 5. Medidas de intervención
    cursor.execute("SELECT * FROM medida_intervencion WHERE organizacion_id = ?", (organizacion_id,))
    export_data["medidas"] = [dict(row) for row in cursor.fetchall()]
    
    # 6. Ciclos de vigilancia
    cursor.execute("SELECT * FROM ciclo_vigilancia WHERE organizacion_id = ?", (organizacion_id,))
    export_data["ciclos"] = [dict(row) for row in cursor.fetchall()]
    
    return success_response(export_data)

# =====================================================
# B2.6 — Expediente cronológico con hash de integridad
# =====================================================

@router.get("/expediente/{organizacion_id}")
async def expediente_cumplimiento(
    organizacion_id: str,
    fecha_inicio: Optional[str] = None,
    fecha_fin: Optional[str] = None,
    incluir_seguimiento: bool = False,
    db: sqlite3.Connection = Depends(get_db),
    current_user: dict = Depends(get_current_user)
):
    """
    Expediente completo de cumplimiento normativo.
    Incluye línea de tiempo, resumen y hash de integridad.
    """
    from app.core.expediente.consolidador import (
        consolidar_linea_tiempo, calcular_resumen_cumplimiento, calcular_hash_integridad
    )

    if current_user["rol"] != "super_admin_oal":
        if current_user.get("organizacion_id") != organizacion_id:
            return error_response("FORBIDDEN", "No tiene permisos")

    cursor = db.cursor()
    cursor.execute("SELECT rut, razon_social, rubro FROM organizacion WHERE id = ?",
                   (organizacion_id,))
    org = cursor.fetchone()
    if not org:
        return error_response("NOT_FOUND", "Organización no encontrada")

    # Consolidar línea de tiempo
    linea_tiempo = consolidar_linea_tiempo(
        organizacion_id, db, fecha_inicio, fecha_fin
    )
    
    # Calcular resumen (pasando la línea de tiempo, no org_id)
    resumen = calcular_resumen_cumplimiento(linea_tiempo)
    
    # Calcular hash de integridad
    hash_id = calcular_hash_integridad(linea_tiempo)

    # Seguimiento como anexo opcional
    anexo = None
    if incluir_seguimiento:
        cursor.execute("""
            SELECT mes, año, dimension, promedio, n_respuestas, created_at
            FROM micropulso_agregado
            WHERE organizacion_id = ?
            ORDER BY año, mes
        """, (organizacion_id,))
        anexo = []
        for r in cursor.fetchall():
            anexo.append({
                "mes": r[0],
                "año": r[1],
                "dimension": r[2],
                "promedio": r[3],
                "n_respuestas": r[4],
                "created_at": r[5]
            })

    payload = {
        "organizacion": {
            "rut": org[0],
            "razon_social": org[1],
            "rubro": org[2]
        },
        "periodo": {
            "inicio": fecha_inicio or (linea_tiempo[0]["fecha"] if linea_tiempo else None),
            "fin": fecha_fin or datetime.now().isoformat()
        },
        "resumen_cumplimiento": resumen,
        "linea_tiempo": linea_tiempo,
        "fecha_generacion": datetime.now().isoformat(),
        "usuario_generador": current_user["email"],
        "anexo_seguimiento": anexo,
        "hash_integridad": hash_id
    }

    return success_response(payload)




@router.get("/trazabilidad/{organizacion_id}")
async def trazabilidad_cumplimiento(
    organizacion_id: str,
    db: sqlite3.Connection = Depends(get_db),
    current_user: dict = Depends(get_current_user)
):
    """
    Retorna trazabilidad completa: diagnóstico → medida → verificación → impacto.
    
    Para cada dimensión crítica del CEAL-SM, muestra:
    - Resultado inicial
    - Medida prescrita
    - Estado de verificación
    - Evidencia adjunta
    - Impacto medido (si existe)
    """
    if current_user['rol'] != 'super_admin_oal':
        if current_user.get('organizacion_id') != organizacion_id:
            return error_response("FORBIDDEN", "No tiene permisos")
    
    cursor = db.cursor()
    
    nombres_dimension = {
        "CT": "Carga de trabajo", "EM": "Exigencias emocionales",
        "DP": "Desarrollo profesional", "RC": "Reconocimiento",
        "CR": "Conflicto de rol", "QL": "Calidad del liderazgo",
        "CM": "Compañerismo", "IT": "Seguridad laboral",
        "TV": "Equilibrio trabajo-vida", "CJ": "Confianza y justicia",
        "VU": "Vulnerabilidad", "VA": "Violencia y acoso"
    }
    
    # Obtener última aplicación CEAL-SM
    cursor.execute("""
        SELECT id, fecha_aplicacion, n_respuestas
        FROM ceal_sm_aplicacion
        WHERE organizacion_id = ?
        ORDER BY fecha_aplicacion DESC
        LIMIT 1
    """, (organizacion_id,))
    
    ceal = cursor.fetchone()
    
    if not ceal:
        return success_response({
            "disponible": False,
            "mensaje": "No hay diagnóstico CEAL-SM disponible."
        })
    
    trazabilidad = []
    
    # Para cada dimensión, buscar medida asociada
    for codigo, nombre in nombres_dimension.items():
        # Valor CEAL inicial
        cursor.execute(f"""
            SELECT AVG({codigo}_puntaje)
            FROM ceal_sm_respuesta
            WHERE aplicacion_id = ?
        """, (ceal[0],))
        
        valor_ceal_row = cursor.fetchone()
        valor_ceal = round(float(valor_ceal_row[0]), 2) if valor_ceal_row and valor_ceal_row[0] else None
        
        # Medida asociada
        cursor.execute("""
            SELECT id, descripcion, estado,
                   fecha_prescripcion, fecha_verificacion_corto,
                   evidencia_corto
            FROM medida_intervencion
            WHERE organizacion_id = ? AND dimension = ?
            ORDER BY fecha_prescripcion DESC
            LIMIT 1
        """, (organizacion_id, codigo))
        
        medida = cursor.fetchone()
        
        # Impacto de encuesta de seguimiento
        cursor.execute("""
            SELECT promedio
            FROM micropulso_agregado
            WHERE organizacion_id = ? AND dimension = ?
            ORDER BY año DESC, mes DESC
            LIMIT 1
        """, (organizacion_id, codigo))
        
        impacto_row = cursor.fetchone()
        valor_impacto = round(impacto_row[0], 2) if impacto_row else None
        
        item = {
            "dimension_codigo": codigo,
            "dimension_nombre": nombre,
            "diagnostico": {
                "valor": valor_ceal,
                "fecha": ceal[1],
                "n_respuestas": ceal[2]
            }
        }
        
        if medida:
            item["medida"] = {
                "id": medida[0],
                "descripcion": medida[1],
                "estado": medida[2],
                "fecha_prescripcion": medida[3],
                "fecha_verificacion": medida[4],
                "tiene_evidencia": bool(medida[5])
            }
        else:
            item["medida"] = None
        
        if valor_impacto is not None and valor_ceal is not None:
            impacto = round(valor_ceal - valor_impacto, 2)
            item["impacto"] = {
                "valor_actual": valor_impacto,
                "diferencia": impacto,
                "mejora": impacto > 0
            }
        else:
            item["impacto"] = None
        
        trazabilidad.append(item)
    
    # Ordenar: sin medida primero, luego por estado
    def orden(item):
        if not item["medida"]:
            return 0
        estados = {"vencida": 1, "prescrita": 2, "ejecucion": 3, "verificada": 4, "cerrada": 5}
        return estados.get(item["medida"]["estado"], 99)
    
    trazabilidad.sort(key=orden)
    
    # Resumen
    total = len(trazabilidad)
    con_medida = sum(1 for t in trazabilidad if t["medida"])
    con_evidencia = sum(1 for t in trazabilidad if t["medida"] and t["medida"]["tiene_evidencia"])
    con_impacto = sum(1 for t in trazabilidad if t["impacto"] and t["impacto"]["mejora"])
    
    return success_response({
        "disponible": True,
        "organizacion_id": organizacion_id,
        "ceal": {
            "fecha": ceal[1],
            "n_respuestas": ceal[2]
        },
        "resumen": {
            "total_dimensiones": total,
            "con_medida": con_medida,
            "con_evidencia": con_evidencia,
            "con_impacto_positivo": con_impacto
        },
        "trazabilidad": trazabilidad
    })
