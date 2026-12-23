"""
Servicio de generación de alertas para VoxMi ABM
Implementa las 5 reglas del catálogo de alertas
"""

import sqlite3
import logging
import uuid
from datetime import datetime, timedelta
from typing import List, Dict, Any, Optional
from app.core.db import get_connection

logger = logging.getLogger(__name__)


def _get_connection():
    """Retorna conexión a BD con WAL mode y row_factory."""
    return get_connection()


def generar_alertas_para_organizacion(organizacion_id: str) -> List[Dict[str, Any]]:
    """
    Genera alertas para una organización según las 5 reglas del catálogo.
    
    Args:
        organizacion_id: ID de la organización
        
    Returns:
        Lista de diccionarios con las alertas generadas
    """
    alertas_generadas = []
    conn = _get_connection()
    
    try:
        # Regla a1_r3: estado R3 activo ≥2 meses consecutivos
        alertas = _check_r3_consecutive(conn, organizacion_id)
        alertas_generadas.extend(alertas)
        
        # Regla a2_r4: estado R4 activo en última evolución
        alertas = _check_r4_active(conn, organizacion_id)
        alertas_generadas.extend(alertas)
        
        # Regla a3_prescripcion: riesgo alto + sin prescripción >15 días
        alertas = _check_prescripcion_overdue(conn, organizacion_id)
        alertas_generadas.extend(alertas)
        
        # Regla a4_verificacion: medidas sin verificación >360 días
        alertas = _check_verificacion_overdue(conn, organizacion_id)
        alertas_generadas.extend(alertas)
        
        # Regla a5_ceal: próxima aplicación CEAL-SM <90 días
        alertas = _check_ceal_soon(conn, organizacion_id)
        alertas_generadas.extend(alertas)
        
        # Insertar alertas en BD si no existen activas del mismo tipo
        for alerta in alertas_generadas:
            _insert_alerta_if_not_exists(conn, alerta, organizacion_id)
        
        conn.commit()
        
    except Exception as e:
        logger.error(f"Error generando alertas para {organizacion_id}: {e}")
        conn.rollback()
        raise
    finally:
        conn.close()
    
    return alertas_generadas


def _check_r3_consecutive(conn: sqlite3.Connection, organizacion_id: str) -> List[Dict]:
    """Regla a1_r3: estado R3 activo ≥2 meses consecutivos."""
    cursor = conn.execute("""
        SELECT mes, estado
        FROM evolucion_mensual
        WHERE organizacion_id = ?
        ORDER BY mes DESC
        LIMIT 3
    """, (organizacion_id,))
    
    rows = cursor.fetchall()
    if len(rows) >= 2:
        estados_recientes = [row["estado"] for row in rows[:2]]
        if all(e == "R3" for e in estados_recientes):
            return [{
                "tipo_alerta": "a1_r3",
                "descripcion": "Estado R3 activo por 2 meses consecutivos",
                "fecha_deteccion": datetime.now().isoformat(),
                "activa": 1
            }]
    return []


def _check_r4_active(conn: sqlite3.Connection, organizacion_id: str) -> List[Dict]:
    """Regla a2_r4: estado R4 activo en última evolución."""
    cursor = conn.execute("""
        SELECT estado
        FROM evolucion_mensual
        WHERE organizacion_id = ?
        ORDER BY mes DESC
        LIMIT 1
    """, (organizacion_id,))
    
    row = cursor.fetchone()
    if row and row["estado"] == "R4":
        return [{
            "tipo_alerta": "a2_r4",
            "descripcion": "Estado R4 activo en la última evolución",
            "fecha_deteccion": datetime.now().isoformat(),
            "activa": 1
        }]
    return []


def _check_prescripcion_overdue(conn: sqlite3.Connection, organizacion_id: str) -> List[Dict]:
    """Regla a3_prescripcion: riesgo alto CEAL-SM + sin prescripción >15 días."""
    cursor = conn.execute("""
        SELECT ce.id, ce.fecha_aplicacion, ce.estado_riesgo_ct
        FROM ceal_sm_aplicacion ce
        WHERE ce.organizacion_id = ?
        ORDER BY ce.fecha_aplicacion DESC
        LIMIT 1
    """, (organizacion_id,))
    
    row = cursor.fetchone()
    if not row or row["estado_riesgo_ct"] != "alto":
        return []
    
    # Buscar prescripciones después de esa fecha
    cursor = conn.execute("""
        SELECT COUNT(*) as count
        FROM prescripcion
        WHERE organizacion_id = ? AND fecha_creacion > ?
    """, (organizacion_id, row["fecha_aplicacion"]))
    
    if cursor.fetchone()["count"] == 0:
        # Verificar días transcurridos
        fecha_aplicacion = datetime.fromisoformat(row["fecha_aplicacion"])
        dias_transcurridos = (datetime.now() - fecha_aplicacion).days
        
        if dias_transcurridos > 15:
            return [{
                "tipo_alerta": "a3_prescripcion",
                "descripcion": f"Riesgo alto CEAL-SM sin prescripción en {dias_transcurridos} días",
                "fecha_deteccion": datetime.now().isoformat(),
                "activa": 1
            }]
    return []


def _check_verificacion_overdue(conn: sqlite3.Connection, organizacion_id: str) -> List[Dict]:
    """Regla a4_verificacion: medidas sin verificación >360 días."""
    cursor = conn.execute("""
        SELECT fecha_medida, fecha_verificacion
        FROM hito_normativo
        WHERE organizacion_id = ? AND fecha_verificacion IS NULL
        ORDER BY fecha_medida ASC
        LIMIT 1
    """, (organizacion_id,))
    
    row = cursor.fetchone()
    if row:
        fecha_medida = datetime.fromisoformat(row["fecha_medida"])
        dias_transcurridos = (datetime.now() - fecha_medida).days
        
        if dias_transcurridos > 360:
            return [{
                "tipo_alerta": "a4_verificacion",
                "descripcion": f"Medida sin verificación por {dias_transcurridos} días",
                "fecha_deteccion": datetime.now().isoformat(),
                "activa": 1
            }]
    return []


def _check_ceal_soon(conn: sqlite3.Connection, organizacion_id: str) -> List[Dict]:
    """Regla a5_ceal: próxima aplicación CEAL-SM en <90 días."""
    cursor = conn.execute("""
        SELECT fecha_aplicacion
        FROM ceal_sm_aplicacion
        WHERE organizacion_id = ?
        ORDER BY fecha_aplicacion DESC
        LIMIT 1
    """, (organizacion_id,))
    
    row = cursor.fetchone()
    if row:
        fecha_ultima = datetime.fromisoformat(row["fecha_aplicacion"])
        dias_desde_ultima = (datetime.now() - fecha_ultima).days
        proxima_aplicacion = fecha_ultima + timedelta(days=365)
        dias_para_proxima = (proxima_aplicacion - datetime.now()).days
        
        if dias_para_proxima < 90 and dias_para_proxima > 0:
            return [{
                "tipo_alerta": "a5_ceal",
                "descripcion": f"Próxima aplicación CEAL-SM en {dias_para_proxima} días",
                "fecha_deteccion": datetime.now().isoformat(),
                "activa": 1
            }]
    return []


def _insert_alerta_if_not_exists(conn: sqlite3.Connection, alerta: Dict, organizacion_id: str):
    """Inserta alerta solo si no existe una activa del mismo tipo."""
    cursor = conn.execute("""
        SELECT id FROM alerta
        WHERE organizacion_id = ? AND tipo_alerta = ? AND activa = 1
    """, (organizacion_id, alerta["tipo_alerta"]))
    
    if not cursor.fetchone():
        conn.execute("""
            INSERT INTO alerta (id, organizacion_id, tipo_alerta, descripcion, fecha_deteccion, activa)
            VALUES (?, ?, ?, ?, ?, ?)
        """, (
            str(uuid.uuid4()),
            organizacion_id,
            alerta["tipo_alerta"],
            alerta["descripcion"],
            alerta["fecha_deteccion"],
            alerta["activa"]
        ))
        logger.info(f"Alerta {alerta['tipo_alerta']} insertada para org {organizacion_id}")