"""
Rutas de simulación ABM para la API VoxMi
"""

from fastapi import APIRouter, Depends, HTTPException, Body, Request
from pydantic import BaseModel
from typing import Optional, List, Dict, Any
import sqlite3
from datetime import datetime

from app.api.dependencies import get_db, get_current_user, get_current_empresa, success_response, error_response
from app.core.abm.abm_service import ejecutar_simulacion
from app.core.abm.roi_service import calcular_roi_rapido
from app.core.abm.preprocesamiento import procesar_organizacion, obtener_ultima_calibracion
from app.core.abm.constantes import (
    IGR_REFERENCIA, IGR_ALERTA, IGR_CRITICO
)
from app.core.db import get_connection
import logging

logger = logging.getLogger(__name__)

router = APIRouter(prefix="/simulacion", tags=["Simulación ABM"])


# =====================================================
# B4.4 — Proyección de riesgo (VIZ-RRHH-I1)
# =====================================================

TENDENCIA_TEXTO = {
    "R1_NORMAL":          "El ambiente laboral se proyecta en condiciones saludables",
    "R2_INICIPIENTE":     "Se proyectan señales de alerta que requieren atención preventiva",
    "R3_SEDIMENTANDO":    "El riesgo podría continuar aumentando",
    "R4_NORMATIVO":       "El riesgo podría alcanzar un nivel crítico que activa intervención normativa",
    "R4_NORMATIVO_CRITICO": "El riesgo podría alcanzar un nivel de máxima criticidad",
    "R5_RECUPERACION":    "La situación tiende a mejorar gradualmente",
    "ESTADO_NO_CLASIFICADO": "La proyección no pudo determinar una tendencia clara"
}

MENSAJE_ACLARATORIO = (
    "Esta proyección es una estimación orientadora basada en el comportamiento "
    "observado y los datos de la organización. Los resultados reales dependen "
    "de la implementación efectiva de las acciones acordadas."
)

REFERENTE_SECTORIAL_DESC = (
    "Distribución nacional CEAL-SM 2023 (N=768.505 trabajadores). "
    "Esta es la misma referencia que utiliza SUSESO para sus umbrales normativos."
)

ADVERTENCIA_SECTORIAL = (
    "Para obtener una proyección personalizada de su organización, "
    "aplique el cuestionario CEAL-SM. La estimación actual usa datos "
    "del sector como referencia orientadora."
)


# =====================================================
# MODELOS
# =====================================================

class SimulacionRequest(BaseModel):
    organizacion_id: str
    meses: int = 12
    usar_ml: bool = True
    personalizar_pesos_ml: bool = True
    calcular_baseline: bool = True
    seed: int = 42

class SwarmAgentData(BaseModel):
    agente_id: str
    centro_costo_id: str
    pos_x: float
    pos_y: float
    estado_salud_mental: str

@router.post("/ejecutar")
async def ejecutar_simulacion_endpoint(
    request: SimulacionRequest,
    db: sqlite3.Connection = Depends(get_db),
    current_user: dict = Depends(get_current_user)
):
    """
    Ejecuta una simulación ABM para una organización.
    Incluye calibración automática si no existe calibración previa.
    """
    organizacion_id = request.organizacion_id
    meses = request.meses
    usar_ml = request.usar_ml
    personalizar_pesos_ml = request.personalizar_pesos_ml
    calcular_baseline = request.calcular_baseline
    seed = request.seed
    
    # Verificar permisos
    if current_user['rol'] != 'super_admin_oal':
        if current_user.get('organizacion_id') != organizacion_id:
            return error_response("FORBIDDEN", "No tiene permisos para esta organización")
    
    try:
        # ==========================================
        # CALIBRACIÓN AUTOMÁTICA (usando preprocesamiento)
        # ==========================================
        logger.info(f"Iniciando calibración para organización {organizacion_id}")
        
        try:
            # Obtener dotación
            cursor = db.cursor()


            cursor.execute("SELECT SUM(dotacion) FROM centro_costo WHERE organizacion_id = ?", (organizacion_id,))
            row = cursor.fetchone()
            dotacion = row[0] if row and row[0] else 100
            
            # Obtener licencias SM

            cursor.execute("SELECT COUNT(*) FROM licencias_medicas_sinteticas WHERE organizacion_id = ? AND es_salud_mental = 1", (organizacion_id,))
            licencias_sm_row = cursor.fetchone()
            licencias_sm = licencias_sm_row[0] if licencias_sm_row else 0
            
            # Ejecutar preprocesamiento (rápido, sin bisección)
            
            calibracion = procesar_organizacion(
                organizacion_id=organizacion_id,
                dotacion=dotacion,
                meses_historia=12,
                licencias_sm=licencias_sm if licencias_sm > 0 else None,
                licencias_son_personas=True,
                usar_siniestralidad=True,
                usar_biseccion=False,  # Rápido
                verbose=False
            )
            
            logger.info(f"✅ Calibración OK: p_base={calibracion['p_base']:.4f}, alpha0={calibracion['alpha0']:.4f}")
            
        except Exception as e_cal:
            logger.error(f"❌ Error en calibración: {str(e_cal)}")
            return error_response(
                "CALIBRATION_ERROR",
                f"No se pudo calibrar la organización: {str(e_cal)}"
            )
        # ==========================================
        
        resultado = ejecutar_simulacion(
            organizacion_id=organizacion_id,
            meses=meses,
            usar_ml=usar_ml,
            personalizar_pesos_ml=personalizar_pesos_ml,
            calcular_baseline=calcular_baseline,
            seed=seed,
            tag='proyeccion_sin_intervencion',
            verbose=False
        )
        
        return success_response({
            "simulacion_id": resultado['simulacion_id'],
            "estado_final": resultado['resumen']['estado_final'],
            "eventos_totales": resultado['resumen']['eventos_totales'],
            "baseline_iep_max": resultado['baseline_iep_max'],
            "evolucion": resultado['evolucion'],
            "calibracion": {
                "nivel_confiabilidad": calibracion['nivel_confiabilidad'],
                "p_base": calibracion['p_base'],
                "alpha0": calibracion['alpha0'],
                "fuente": calibracion['fuente_proxy']
            }
        })
        
    except Exception as e:
        return error_response("SIMULATION_ERROR", f"Error en simulación: {str(e)}")


@router.get("/{simulacion_id}")
async def obtener_simulacion(
    simulacion_id: str,
    db: sqlite3.Connection = Depends(get_db),
    current_user: dict = Depends(get_current_user)
):
    """
    Obtiene los resultados de una simulación.
    """
    cursor = db.cursor()
    
    cursor.execute("""
        SELECT s.id, s.organizacion_id, s.meses_simulados, s.eventos_totales,
               s.baseline_iep_max, s.estado_final, s.created_at,
               o.razon_social
        FROM simulacion s
        JOIN organizacion o ON s.organizacion_id = o.id
        WHERE s.id = ?
    """, (simulacion_id,))
    
    sim = cursor.fetchone()
    
    if not sim:
        return error_response("NOT_FOUND", "Simulación no encontrada")
    
    # Verificar permisos
    if current_user['rol'] != 'super_admin_oal':
        if current_user.get('organizacion_id') != sim['organizacion_id']:
            return error_response("FORBIDDEN", "No tiene permisos para ver esta simulación")
    
    # Obtener evolución mensual
    cursor.execute("""
        SELECT mes, iep_promedio, iep_max, igr_promedio, irc_promedio,
               ira_promedio, delta_iep, tipo_presion, estado, eventos_mes
        FROM evolucion_mensual
        WHERE simulacion_id = ?
        ORDER BY mes ASC
    """, (simulacion_id,))
    
    evolucion = []
    for row in cursor.fetchall():
        evolucion.append({
            "mes": row[0],
            "iep_promedio": row[1],
            "iep_max": row[2],
            "igr_promedio": row[3],
            "irc_promedio": row[4],
            "ira_promedio": row[5],
            "delta_iep": row[6],
            "tipo_presion": row[7],
            "estado": row[8],
            "eventos_mes": row[9]
        })
    
    return success_response({
        "simulacion_id": sim[0],
        "organizacion_id": sim[1],
        "organizacion_nombre": sim[7],
        "meses_simulados": sim[2],
        "eventos_totales": sim[3],
        "baseline_iep_max": sim[4],
        "estado_final": sim[5],
        "fecha_ejecucion": sim[6],
        "evolucion": evolucion
    })


@router.get("/{simulacion_id}/roi")
async def obtener_roi_simulacion(
    simulacion_id: str,
    costo_voxmi_mensual: float = 600000,
    db: sqlite3.Connection = Depends(get_db),
    current_user: dict = Depends(get_current_user)
):
    """
    Calcula el ROI para una simulación.
    
    - **simulacion_id**: ID de la simulación
    - **costo_voxmi_mensual**: Costo mensual de VoxMi en CLP (default: 600,000)
    """
    cursor = db.cursor()
    
    cursor.execute("""
        SELECT organizacion_id FROM simulacion WHERE id = ?
    """, (simulacion_id,))
    
    sim = cursor.fetchone()
    
    if not sim:
        return error_response("NOT_FOUND", "Simulación no encontrada")
    
    # Verificar permisos
    if current_user['rol'] != 'super_admin_oal':
        if current_user.get('organizacion_id') != sim['organizacion_id']:
            return error_response("FORBIDDEN", "No tiene permisos")
    
    try:
        resultado = calcular_roi_rapido(sim['organizacion_id'], costo_voxmi_mensual)
        
        if 'error' in resultado:
            return error_response("ROI_ERROR", resultado['error'])
        
        return success_response(resultado)
        
    except Exception as e:
        return error_response("ROI_ERROR", f"Error calculando ROI: {str(e)}")


@router.get("/dashboard/{organizacion_id}")
async def get_dashboard(
    organizacion_id: str,
    db: sqlite3.Connection = Depends(get_db),
    current_user: dict = Depends(get_current_user)
):
    """
    Obtiene los datos del dashboard para una organización.
    """
    # Verificar permisos
    if current_user['rol'] != 'super_admin_oal':
        if current_user.get('organizacion_id') != organizacion_id:
            return error_response("FORBIDDEN", "No tiene permisos para esta organización")
    
    cursor = db.cursor()
    
    # 1. Obtener última simulación
    cursor.execute("""
        SELECT id, eventos_totales, estado_final, baseline_iep_max, created_at
        FROM simulacion
        WHERE organizacion_id = ?
        ORDER BY created_at DESC
        LIMIT 1
    """, (organizacion_id,))
    
    sim = cursor.fetchone()
    
    if not sim:
        return success_response({
            "ultima_simulacion": None,
            "evolucion_reciente": [],
            "alertas_activas": []
        })
    
    # 2. Obtener evolución de los últimos 6 meses
    cursor.execute("""
        SELECT mes, iep_promedio, igr_promedio, delta_iep, estado
        FROM evolucion_mensual
        WHERE simulacion_id = ?
        ORDER BY mes ASC
        LIMIT 6
    """, (sim[0],))
    
    evolucion = []
    for row in cursor.fetchall():
        evolucion.append({
            "mes": row[0],
            "iep_promedio": row[1],
            "igr_promedio": row[2],
            "delta_iep": row[3],
            "estado": row[4]
        })
    
    # 3. Obtener alertas activas (si la tabla existe)
    alertas = []
    try:
        cursor.execute("""
            SELECT a.id, ta.nombre as tipo, ta.nivel, 
                   ta.descripcion as titulo, a.detalle_json, a.fecha_generacion
            FROM alerta a
            JOIN tipo_alerta ta ON a.tipo_alerta_id = ta.id
            WHERE a.organizacion_id = ? AND a.estado = 'activa'
            ORDER BY a.fecha_generacion DESC
            LIMIT 10
        """, (organizacion_id,))
        
        for row in cursor.fetchall():
            alertas.append({
                "id": row[0],
                "tipo": row[1],
                "nivel": row[2],
                "titulo": row[3],
                "detalle": row[4],
                "fecha_generacion": row[5]
            })
    except sqlite3.OperationalError:
        # Tabla alerta no existe o no tiene datos
        pass
    
    return success_response({
        "ultima_simulacion": {
            "id": sim[0],
            "eventos_totales": sim[1],
            "estado_final": sim[2],
            "baseline_iep_max": sim[3],
            "fecha_ejecucion": sim[4]
        },
        "evolucion_reciente": evolucion,
        "alertas_activas": alertas
    })


# =====================================================
# CALIBRACIÓN MANUAL
# =====================================================

@router.post("/calibrar/{organizacion_id}")
async def calibrar_organizacion_endpoint(
    organizacion_id: str,
    forzar: bool = False,
    db: sqlite3.Connection = Depends(get_db),
    current_user: dict = Depends(get_current_user)
):
    """
    Ejecuta calibración automática manualmente.
    
    - **organizacion_id**: UUID de la organización
    - **forzar**: Si True, fuerza recalibración aunque exista una previa
    """
    # Verificar permisos (solo OAL puede forzar)
    if current_user['rol'] != 'super_admin_oal':
        if forzar:
            return error_response("FORBIDDEN", "Solo OAL puede forzar recalibración")
        if current_user.get('organizacion_id') != organizacion_id:
            return error_response("FORBIDDEN", "No tiene permisos")
    
    try:
        # ==========================================
        # CALIBRACIÓN AUTOMÁTICA (usando preprocesamiento)
        # ==========================================
        logger.info(f"Iniciando calibración para organización {organizacion_id}")
        try:
            # Obtener dotación
            cursor = db.cursor()
            cursor.execute("SELECT SUM(dotacion) FROM centro_costo WHERE organizacion_id = ?", (organizacion_id,))
            row = cursor.fetchone()
            dotacion = row[0] if row and row[0] else 100

            # Obtener licencias SM
            cursor.execute("SELECT COUNT(*) FROM licencias_medicas_sinteticas WHERE organizacion_id = ? AND es_salud_mental = 1", (organizacion_id,))
            licencias_sm_row = cursor.fetchone()
            licencias_sm = licencias_sm_row[0] if licencias_sm_row else 0

            # Ejecutar preprocesamiento (rápido, sin bisección)
            from app.core.abm.preprocesamiento import procesar_organizacion

            calibracion = procesar_organizacion(
            organizacion_id=organizacion_id,
                dotacion=dotacion,
                meses_historia=12,
                licencias_sm=licencias_sm if licencias_sm > 0 else None,
                licencias_son_personas=True,
                usar_siniestralidad=True,
                usar_biseccion=False,  # Rápido
                verbose=False
        )

            logger.info(f"✅ Calibración OK: p_base={calibracion['p_base']:.4f}, alpha0={calibracion['alpha0']:.4f}")
        except Exception as e_cal:
            logger.error(f"❌ Error en calibración: {str(e_cal)}")
            return error_response(
                "CALIBRATION_ERROR",
                f"No se pudo calibrar la organización: {str(e_cal)}"
            )

        return success_response({
            "organizacion_id": organizacion_id,
            "calibracion": calibracion,
            "mensaje": "Calibración exitosa" if not forzar else "Recalibración forzada exitosa"
        })

    except ValueError as e:
        return error_response("NOT_FOUND", str(e))
    except Exception as e:
        logger.error(f"Error en calibración manual: {str(e)}")
        return error_response("CALIBRATION_ERROR", f"Error: {str(e)}")


# =====================================================
# B4.4 — Proyección de riesgo (VIZ-RRHH-I1)
# =====================================================

@router.get("/proyeccion/{organizacion_id}")
async def proyeccion_riesgo(
    organizacion_id: str,
    db: sqlite3.Connection = Depends(get_db),
    current_user: dict = Depends(get_current_user)
):
    """
    Proyección de riesgo a 6 meses para VIZ-RRHH-I1.
    Retorna texto en lenguaje simple, sin métricas técnicas.
    """
    if current_user["rol"] not in ["super_admin_oal", "admin_empresa"]:
        if current_user.get("organizacion_id") != organizacion_id:
            return error_response("FORBIDDEN", "No tiene permisos")

    cursor = db.cursor()

    # Verificar si hay CEAL propio
    cursor.execute("""
        SELECT 1 FROM ceal_sm_aplicacion
        WHERE organizacion_id = ? AND n_respuestas >= 26
        LIMIT 1
    """, (organizacion_id,))
    tiene_ceal = cursor.fetchone() is not None

    referente = "ceal_propio" if tiene_ceal else "benchmark_sectorial"
    advertencia = None if tiene_ceal else ADVERTENCIA_SECTORIAL
    referente_desc = "Datos del cuestionario CEAL-SM de la organización" if tiene_ceal \
                     else REFERENTE_SECTORIAL_DESC

    def _obtener_estado_proyeccion(tag: str):
        cursor.execute("""
            SELECT em.estado, s.created_at as fecha_ejecucion
            FROM simulacion s
            JOIN evolucion_mensual em ON s.id = em.simulacion_id
                AND em.mes = s.meses_simulados
            WHERE s.organizacion_id = ? AND s.tag = ?
            ORDER BY s.created_at DESC LIMIT 1
        """, (organizacion_id, tag))
        row = cursor.fetchone()

        if not row:
            cursor.execute("""
                SELECT em.estado, s.created_at as fecha_ejecucion
                FROM simulacion s
                JOIN evolucion_mensual em ON s.id = em.simulacion_id
                    AND em.mes = s.meses_simulados
                WHERE s.organizacion_id = ?
                ORDER BY s.created_at DESC LIMIT 1
            """, (organizacion_id,))
            row = cursor.fetchone()

        return row

    sin_medidas = _obtener_estado_proyeccion("proyeccion_sin_intervencion")
    con_medidas = _obtener_estado_proyeccion("proyeccion_con_intervencion")

    if not sin_medidas and not con_medidas:
        return success_response({
            "disponible": False,
            "mensaje": "El sistema está calculando la proyección. Esto puede tomar algunos minutos.",
            "accion_sugerida": "Actualizar la página en unos minutos"
        })

    def _construir_escenario(row, prefijo: str) -> dict:
        estado_codigo = row["estado"] if row else "ESTADO_NO_CLASIFICADO"
        return {
            "descripcion": (
                "Si no se implementan las medidas de intervención:"
                if prefijo == "sin" else
                "Si se implementan las medidas de intervención acordadas:"
            ),
            "tendencia": TENDENCIA_TEXTO.get(estado_codigo, "Proyección no disponible"),
            "estado_codigo": estado_codigo,
            "horizonte_meses": 6,
            "fecha_calculo": row["fecha_ejecucion"] if row else None
        }

    return success_response({
        "disponible": True,
        "referente": referente,
        "referente_descripcion": referente_desc,
        "advertencia_referente": advertencia,
        "escenario_sin_medidas": _construir_escenario(sin_medidas, "sin"),
        "escenario_con_medidas": _construir_escenario(con_medidas, "con"),
        "mensaje_aclaratorio": MENSAJE_ACLARATORIO,
        "recomendacion": (
            "Implemente las medidas prescritas para mejorar el estado proyectado."
            if sin_medidas and "R3" in (sin_medidas["estado"] or "")
            else "Continue monitoreando el estado de la organización."
        )
    })


# =====================================================
# EVOLUCIÓN 24 MESES — Gráfico de proyección
# =====================================================

@router.get("/evolucion/{organizacion_id}")
async def evolucion_24_meses(
    organizacion_id: str,
    db: sqlite3.Connection = Depends(get_db),
    current_user: dict = Depends(get_current_user)
):
    """
    Retorna datos de evolución a 24 meses para el gráfico de proyección.

    Incluye:
    - Exposición (IEP) mensual proyectada
    - Presión (IGR) mensual proyectada
    - Escenario sin medidas y con medidas
    - Umbrales de referencia
    """
    if current_user['rol'] != 'super_admin_oal':
        if current_user.get('organizacion_id') != organizacion_id:
            return error_response("FORBIDDEN", "No tiene permisos para esta organización")

    cursor = db.cursor()

    # Buscar la última simulación con tag de proyección sin intervención
    cursor.execute("""
        SELECT id, meses_simulados, baseline_iep_max, created_at
        FROM simulacion
        WHERE organizacion_id = ? AND tag = 'proyeccion_sin_intervencion'
        ORDER BY created_at DESC
        LIMIT 1
    """, (organizacion_id,))

    sin_medidas_row = cursor.fetchone()

    # Buscar simulación con medidas
    cursor.execute("""
        SELECT id, meses_simulados, baseline_iep_max, created_at
        FROM simulacion
        WHERE organizacion_id = ? AND tag = 'proyeccion_con_intervencion'
        ORDER BY created_at DESC
        LIMIT 1
    """, (organizacion_id,))

    con_medidas_row = cursor.fetchone()

    # Si no hay simulaciones con tag, usar la última sin tag
    if not sin_medidas_row:
        cursor.execute("""
            SELECT id, meses_simulados, baseline_iep_max, created_at
            FROM simulacion
            WHERE organizacion_id = ?
            ORDER BY created_at DESC
            LIMIT 1
        """, (organizacion_id,))
        sin_medidas_row = cursor.fetchone()

    if not sin_medidas_row:
        return success_response({
            "disponible": False,
            "mensaje": "No hay simulaciones disponibles."
        })

    def _obtener_evolucion(simulacion_id, meses):
        """Obtiene la evolución mensual de una simulación."""
        cursor.execute("""
            SELECT mes, iep_promedio, iep_max, igr_promedio,
                   proporcion_riesgo, estado, delta_iep
            FROM evolucion_mensual
            WHERE simulacion_id = ?
            ORDER BY mes ASC
        """, (simulacion_id,))

        evolucion = []
        for row in cursor.fetchall():
            evolucion.append({
                "mes": row[0],
                "exposicion": round(row[1], 2),
                "exposicion_max": round(row[2], 2),
                "presion": round(row[3], 4),
                "proporcion_riesgo": round(row[4], 4),
                "estado": row[5],
                "delta": round(row[6], 4)
            })
        return evolucion

    resultado = {
        "disponible": True,
        "organizacion_id": organizacion_id,
        "sin_medidas": {
            "simulacion_id": sin_medidas_row[0],
            "meses": sin_medidas_row[1],
            "baseline": sin_medidas_row[2],
            "fecha": sin_medidas_row[3],
            "evolucion": _obtener_evolucion(sin_medidas_row[0], sin_medidas_row[1])
        },
        "umbrales": {
            "exposicion_atencion": 2.371,
            "exposicion_critico": 2.615,
            "presion_alerta": IGR_ALERTA,
            "presion_critico": IGR_CRITICO
        }
    }

    if con_medidas_row:
        resultado["con_medidas"] = {
            "simulacion_id": con_medidas_row[0],
            "meses": con_medidas_row[1],
            "baseline": con_medidas_row[2],
            "fecha": con_medidas_row[3],
            "evolucion": _obtener_evolucion(con_medidas_row[0], con_medidas_row[1])
        }

    return success_response(resultado)

# =====================================================
# NUEVO ENDPOINT - PROYECCIÓN CONTRAFACTUAL
# =====================================================

@router.post("/proyeccion/{organizacion_id}")
async def proyeccion_contrafactica(
    organizacion_id: str,
    request: Request,
    current_user: dict = Depends(get_current_user)
):
    """
    Calcula proyección con factores contrafácticos para simulación "qué pasaría si".

    Args:
        organizacion_id: UUID de la organización
        request: Body con {centro_id, factores, meses}

    Returns:
        Proyección de IEP/IGR a 24 meses con los factores aplicados
    """
    from app.core.abm.abm_service import ejecutar_simulacion_contrafactica

    # Verificar permisos
    if current_user['rol'] not in ['super_admin_oal', 'admin_empresa']:
        raise HTTPException(status_code=403, detail="Permiso denegado")

    if current_user['rol'] == 'admin_empresa' and current_user.get('organizacion_id') != organizacion_id:
        raise HTTPException(status_code=403, detail="No tiene acceso a esta organización")

    # Obtener datos del body
    body = await request.json()
    centro_id = body.get("centro_id")
    factores = body.get("factores", {})
    meses = body.get("meses", 24)

    # Ejecutar simulación contrafáctica
    try:
        resultado = ejecutar_simulacion_contrafactica(
            organizacion_id=organizacion_id,
            centro_id=centro_id,
            factores=factores,
            meses=meses
        )
        return success_response(data=resultado)
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error en simulación contrafáctica: {str(e)}")


# =====================================================
# NUEVO ENDPOINT - DATOS DEL SWARM PARA VISUALIZACIÓN (Consulta Real a DB)
# =====================================================

@router.get("/swarm_snapshot/{simulacion_id}/{mes}", response_model=List[SwarmAgentData])
async def get_swarm_snapshot(
    simulacion_id: str,
    mes: int,
    db: sqlite3.Connection = Depends(get_db), # Usar la dependencia de DB
    current_user: dict = Depends(get_current_user)
):
    """
    Obtiene una instantánea del estado de los agentes del swarm para un mes específico
    de una simulación, incluyendo su posición y centro de costo, desde la base de datos.

    Args:
        simulacion_id: ID de la simulación
        mes: El mes para el cual se desea la instantánea del swarm.

    Returns:
        Una lista de objetos SwarmAgentData con la información de cada agente.
    """
    # 1. Verificar permisos
    cursor = db.cursor()
    cursor.execute("SELECT organizacion_id FROM simulacion WHERE id = ?", (simulacion_id,))
    sim_data = cursor.fetchone()

    if not sim_data:
        raise HTTPException(status_code=404, detail="Simulación no encontrada.")

    organizacion_id = sim_data[0]

    if current_user['rol'] != 'super_admin_oal':
        if current_user.get('organizacion_id') != organizacion_id:
            raise HTTPException(status_code=403, detail="No tiene permisos para ver esta simulación.")

    # 2. Consultar la base de datos para los datos de los agentes
    try:
        cursor.execute("""
            SELECT agente_id, centro_costo_id, pos_x, pos_y, estado_salud_mental
            FROM agente_estado_simulacion
            WHERE simulacion_id = ? AND mes = ?
            ORDER BY agente_id
        """, (simulacion_id, mes))

        agentes_data = []
        for row in cursor.fetchall():
            agentes_data.append(SwarmAgentData(
                agente_id=row[0],
                centro_costo_id=row[1],
                pos_x=row[2],
                pos_y=row[3],
                estado_salud_mental=row[4]
            ))

        if not agentes_data:
            # Opcional: Podrías devolver un mensaje más específico si no hay datos para el mes
            raise HTTPException(status_code=404, detail=f"No se encontraron datos del swarm para la simulación {simulacion_id} en el mes {mes}.")

        return agentes_data

    except Exception as e:
        logger.error(f"Error al obtener datos del swarm para simulación {simulacion_id}, mes {mes}: {str(e)}")
        raise HTTPException(status_code=500, detail=f"Error interno al recuperar datos del swarm: {str(e)}")

