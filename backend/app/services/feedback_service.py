# -*- coding: utf-8 -*-
"""
Servicio de Feedback Loop - Recalibración Automática
Sprint 18 - MVP

Funcionalidades:
- Detectar desviaciones sostenidas (ΔIEP > 0.15 por 2 meses)
- Calcular nuevos parámetros p_base y α₀
- Guardar nueva calibración
- Ejecutar recalculación de simulación
"""

import sqlite3
from app.core.db import connect
from typing import Dict, Any, Optional, List
import uuid
from datetime import datetime
from typing import Dict, Optional, Tuple

# Constantes MT
P_BASE_MIN = 0.005
P_BASE_MAX = 0.050
ALPHA0_MIN = -20.0
ALPHA0_MAX = 5.0
UMBRAL_RECALIBRACION = 0.15
MESES_CONSECUTIVOS = 2
FACTOR_AJUSTE = 0.5


def _get_connection():
    return connect('voxmi.db')


def verificar_desviacion(org_id: str) -> Tuple[bool, float, str]:
    """
    Verifica si la organización requiere recalibración
    
    Args:
        org_id: UUID de la organización
    
    Returns:
        (requiere_recalibracion, delta_promedio, tendencia)
    """
    conn = _get_connection()
    cursor = conn.cursor()
    
    # Obtener últimos 3 meses de validación
    cursor.execute("""
        SELECT mes, delta_iep
        FROM validacion_abm_micropulso
        WHERE organizacion_id = ?
        ORDER BY mes DESC
        LIMIT 3
    """, (org_id,))
    
    rows = cursor.fetchall()
    conn.close()
    
    if len(rows) < MESES_CONSECUTIVOS:
        return False, 0.0, "sin_datos"
    
    # Verificar si los últimos 2 meses superan el umbral
    ultimos_deltas = [row[1] for row in rows[:MESES_CONSECUTIVOS]]
    delta_promedio = sum(ultimos_deltas) / len(ultimos_deltas)
    
    # Determinar tendencia (sobreestima o subestima)
    # Por simplicidad, usamos el signo del delta
    # En producción se necesitaría comparar IEP_simulado vs IEP_real
    tendencia = "sobreestima"  # default
    
    requiere = delta_promedio > UMBRAL_RECALIBRACION
    
    return requiere, round(delta_promedio, 4), tendencia


def calcular_nuevos_parametros(
    org_id: str, 
    delta_promedio: float, 
    tendencia: str
) -> Dict[str, float]:
    """
    Calcula nuevos parámetros de calibración basados en la desviación
    
    Args:
        org_id: UUID de la organización
        delta_promedio: Desviación promedio del último período
        tendencia: 'sobreestima' o 'subestima'
    
    Returns:
        Dict con nuevos parámetros
    """
    conn = _get_connection()
    cursor = conn.cursor()
    
    # Obtener calibración actual
    cursor.execute("""
        SELECT p_base, alpha0
        FROM calibracion
        WHERE organizacion_id = ?
        ORDER BY created_at DESC
        LIMIT 1
    """, (org_id,))
    
    row = cursor.fetchone()
    conn.close()
    
    if not row:
        # Valores por defecto
        p_base_actual = 0.021
        alpha0_actual = 0.087
    else:
        p_base_actual = row[0]
        alpha0_actual = row[1]
    
    # Factor de ajuste proporcional a la desviación
    factor = 1 + (delta_promedio * FACTOR_AJUSTE)
    
    if tendencia == "sobreestima":
        # ABM predice más riesgo del real → reducir p_base
        p_base_nuevo = p_base_actual / factor
        alpha0_nuevo = alpha0_actual - (delta_promedio * 0.3)
    else:
        # ABM predice menos riesgo del real → aumentar p_base
        p_base_nuevo = p_base_actual * factor
        alpha0_nuevo = alpha0_actual + (delta_promedio * 0.3)
    
    # Aplicar límites según MT
    p_base_nuevo = max(P_BASE_MIN, min(P_BASE_MAX, p_base_nuevo))
    alpha0_nuevo = max(ALPHA0_MIN, min(ALPHA0_MAX, alpha0_nuevo))
    
    return {
        'p_base': round(p_base_nuevo, 6),
        'alpha0': round(alpha0_nuevo, 4),
        'p_base_anterior': round(p_base_actual, 6),
        'alpha0_anterior': round(alpha0_actual, 4),
        'factor_ajuste': round(factor, 4)
    }


def guardar_nueva_calibracion(org_id: str, parametros: Dict[str, float]) -> str:
    """
    Guarda una nueva calibración en la base de datos
    
    Args:
        org_id: UUID de la organización
        parametros: Dict con p_base y alpha0
    
    Returns:
        ID de la nueva calibración
    """
    calib_id = str(uuid.uuid4())
    ahora = datetime.now().isoformat()
    
    conn = _get_connection()
    cursor = conn.cursor()
    
    cursor.execute("""
        INSERT INTO calibracion (
            id, organizacion_id, fecha_calibracion,
            p_base, alpha0, nivel_confiabilidad, peso_w, persona_meses,
            licencias_ajustadas, p_obs, proxy_utilizado, fuente_proxy,
            created_at
        ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
    """, (
        calib_id, org_id, ahora,
        parametros['p_base'], parametros['alpha0'], "RECALIBRADA", 0.40, 2000,
        0, 0.03, 0.0, "feedback_loop", ahora
    ))
    
    conn.commit()
    conn.close()
    
    return calib_id


def registrar_recalibracion(
    org_id: str, 
    nueva_calibracion_id: str,
    delta_promedio: float,
    parametros: Dict[str, float]
) -> None:
    """
    Registra el evento de recalibración en la tabla de validación
    """
    conn = _get_connection()
    cursor = conn.cursor()
    
    # Actualizar registros de validación
    cursor.execute("""
        UPDATE validacion_abm_micropulso
        SET recalibracion_aplicada = 1, 
            nueva_calibracion_id = ?,
            p_base_anterior = ?,
            alpha0_anterior = ?,
            p_base_nuevo = ?,
            alpha0_nuevo = ?
        WHERE organizacion_id = ? AND recalibracion_aplicada = 0
    """, (
        nueva_calibracion_id,
        parametros['p_base_anterior'],
        parametros['alpha0_anterior'],
        parametros['p_base'],
        parametros['alpha0'],
        org_id
    ))
    
    conn.commit()
    conn.close()


def recalibrar_organizacion(org_id: str, force: bool = False) -> Dict:
    """
    Función principal de recalibración automática
    
    Args:
        org_id: UUID de la organización
        force: Si True, fuerza recalibración aunque no haya desviación
    
    Returns:
        Dict con resultado de la operación
    """
    # 1. Verificar si requiere recalibración
    requiere, delta_promedio, tendencia = verificar_desviacion(org_id)
    
    if not requiere and not force:
        return {
            "status": "no_action",
            "message": f"No se requiere recalibración (delta={delta_promedio} < {UMBRAL_RECALIBRACION})",
            "delta_promedio": delta_promedio
        }
    
    # 2. Calcular nuevos parámetros
    nuevos_params = calcular_nuevos_parametros(org_id, delta_promedio, tendencia)
    
    # 3. Guardar nueva calibración
    nueva_calibracion_id = guardar_nueva_calibracion(org_id, nuevos_params)
    
    # 4. Registrar evento
    registrar_recalibracion(org_id, nueva_calibracion_id, delta_promedio, nuevos_params)
    
    return {
        "status": "recalibrado",
        "message": f"Recalibración aplicada (delta={delta_promedio})",
        "delta_promedio": delta_promedio,
        "nueva_calibracion_id": nueva_calibracion_id,
        "parametros_anteriores": {
            "p_base": nuevos_params['p_base_anterior'],
            "alpha0": nuevos_params['alpha0_anterior']
        },
        "parametros_nuevos": {
            "p_base": nuevos_params['p_base'],
            "alpha0": nuevos_params['alpha0']
        },
        "factor_ajuste": nuevos_params['factor_ajuste']
    }


def obtener_estado_recalibracion(org_id: str) -> Dict:
    """
    Obtiene el estado actual de recalibración de una organización
    
    Args:
        org_id: UUID de la organización
    
    Returns:
        Dict con histórico de recalibraciones
    """
    conn = _get_connection()
    cursor = conn.cursor()
    
    # Contar recalibraciones aplicadas
    cursor.execute("""
        SELECT COUNT(*), AVG(delta_iep), MAX(recalibracion_aplicada)
        FROM validacion_abm_micropulso
        WHERE organizacion_id = ?
    """, (org_id,))
    
    total, delta_avg, recal_aplicada = cursor.fetchone()
    
    # Obtener última recalibración
    cursor.execute("""
        SELECT nueva_calibracion_id, created_at
        FROM validacion_abm_micropulso
        WHERE organizacion_id = ? AND recalibracion_aplicada = 1
        ORDER BY created_at DESC
        LIMIT 1
    """, (org_id,))
    
    ultima_recal = cursor.fetchone()
    
    conn.close()
    
    return {
        "total_registros": total or 0,
        "delta_iep_promedio": round(delta_avg or 0, 4),
        "recalibracion_aplicada": bool(recal_aplicada),
        "ultima_recalibracion": {
            "id": ultima_recal[0] if ultima_recal else None,
            "fecha": ultima_recal[1] if ultima_recal else None
        } if ultima_recal else None
    }