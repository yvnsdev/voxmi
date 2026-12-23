# backend/app/services/tendencia_service.py

import sqlite3
from app.core.db import connect
from datetime import datetime
from typing import Dict, List, Optional

def _get_connection():
    """Obtiene conexión a la base de datos."""
    return connect('voxmi.db')


def obtener_tendencia_igr(organizacion_id: str) -> Dict:
    """
    Calcula la tendencia del IGR para una organización.
    
    Args:
        organizacion_id: UUID de la organización
    
    Returns:
        Dict con tendencia, dirección, delta y últimos valores
    """
    conn = _get_connection()
    cursor = conn.cursor()
    
    # Obtener últimos 3 IGR de evolucion_mensual
    cursor.execute("""
        SELECT em.igr_promedio, em.mes
        FROM evolucion_mensual em
        JOIN simulacion s ON em.simulacion_id = s.id
        WHERE s.organizacion_id = ?
        ORDER BY em.mes DESC
        LIMIT 3
    """, (organizacion_id,))
    
    rows = cursor.fetchall()
    conn.close()
    
    if len(rows) < 2:
        return {
            "tendencia": "sin_datos",
            "direccion": "?",
            "delta": 0.0,
            "ultimos_valores": []
        }
    
    # Extraer valores
    valores = [row[0] for row in rows]
    actual = valores[0]
    anterior = valores[1]
    delta = actual - anterior
    
    # Determinar dirección
    if delta > 0.01:
        tendencia = "subiendo"
        direccion = "↑"
    elif delta < -0.01:
        tendencia = "bajando"
        direccion = "↓"
    else:
        tendencia = "estable"
        direccion = "→"
    
    return {
        "tendencia": tendencia,
        "direccion": direccion,
        "delta": round(delta, 4),
        "ultimos_valores": valores
    }


def obtener_estado_ceal(organizacion_id: str) -> Dict:
    """
    Verifica el estado del CEAL-SM para una organización.
    
    Args:
        organizacion_id: UUID de la organización
    
    Returns:
        Dict con estado, color, mensaje y días desde aplicación
    """
    conn = _get_connection()
    cursor = conn.cursor()
    
    cursor.execute("""
        SELECT fecha_aplicacion, n_respuestas
        FROM ceal_sm_aplicacion
        WHERE organizacion_id = ?
        ORDER BY fecha_aplicacion DESC
        LIMIT 1
    """, (organizacion_id,))
    
    row = cursor.fetchone()
    conn.close()
    
    if not row or row[1] == 0:
        return {
            "estado": "SIN_DATOS",
            "color": "red",
            "mensaje": "No tiene CEAL-SM aplicado",
            "dias_desde_aplicacion": None
        }
    
    fecha_aplicacion = datetime.fromisoformat(row[0])
    hoy = datetime.now()
    dias = (hoy - fecha_aplicacion).days
    
    if dias > 730:  # 2 años
        return {
            "estado": "VENCIDO",
            "color": "red",
            "mensaje": f"CEAL vencido hace {dias} días",
            "dias_desde_aplicacion": dias
        }
    elif dias > 600:
        return {
            "estado": "PROXIMO_VENCIMIENTO",
            "color": "orange",
            "mensaje": f"CEAL próximo a vencer ({dias} días)",
            "dias_desde_aplicacion": dias
        }
    else:
        return {
            "estado": "OK",
            "color": "green",
            "mensaje": f"CEAL vigente (hace {dias} días)",
            "dias_desde_aplicacion": dias
        }