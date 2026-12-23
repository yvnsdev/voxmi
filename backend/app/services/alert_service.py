import json
import sqlite3
import uuid
from datetime import datetime
from typing import Optional, Dict, Any

from app.core.db import get_connection
from app.core.abm.constantes import IEP_P70, IEP_P85, IGR_BASAL_REF, IGR_CRITICO, DELTA_IEP_ALERTA, DELTA_IEP_CRITICO


def _insert_alerta(conn: sqlite3.Connection, organizacion_id: str, centro_costo_id: Optional[str], 
                   tipo_alerta_id: str, nivel: str, titulo: str, detalle: Dict[str, Any]) -> None:
    """
    Inserta una alerta en la base de datos.
    """
    cursor = conn.cursor()
    cursor.execute("""
        INSERT INTO alerta (
            id, organizacion_id, centro_costo_id, tipo_alerta_id, 
            nivel, titulo, detalle_json, fecha_generacion, estado, created_at
        ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
    """, (
        str(uuid.uuid4()),
        organizacion_id,
        centro_costo_id,
        tipo_alerta_id,
        nivel,
        titulo,
        json.dumps(detalle),
        datetime.now().isoformat(),
        'activa',
        datetime.now().isoformat()
    ))

def _get_tipo_alerta_id(conn: sqlite3.Connection, nombre: str, nivel_default: str) -> str:
    """
    Obtiene el ID de un tipo de alerta, creándolo si no existe.
    """
    cursor = conn.cursor()
    cursor.execute("SELECT id FROM tipo_alerta WHERE nombre = ?", (nombre,))
    row = cursor.fetchone()
    if row:
        return row[0]
    
    # Crear el tipo de alerta si no existe
    tipo_alerta_id = str(uuid.uuid4())
    conn.execute("""
        INSERT INTO tipo_alerta (id, nombre, descripcion, nivel_default, created_at)
        VALUES (?, ?, ?, ?, ?)
    """, (
        tipo_alerta_id, 
        nombre, 
        f"Alerta por {nombre.replace('_', ' ').lower()}", 
        nivel_default, 
        datetime.now().isoformat()
    ))
    return tipo_alerta_id

def check_and_generate_alerts(
    organizacion_id: str,
    centro_costo_id: str,
    mes: int,
    iep_promedio: float,
    igr_promedio: float,
    proporcion_riesgo: float,
    delta_iep: float,
    conn: sqlite3.Connection
) -> Dict[str, Any]:
    """
    Verifica las condiciones de alerta y genera entradas en la tabla `alerta`.
    """
    alerts_generated = {
        'alerta_amarilla': 0,
        'alerta_roja': 0,
        'alerta_delta_iep': 'NINGUNA'
    }

    # Obtener o crear tipos de alerta
    tipo_alerta_iep_amarilla_id = _get_tipo_alerta_id(conn, "IEP_AMARILLA", "amarilla")
    tipo_alerta_iep_roja_id = _get_tipo_alerta_id(conn, "IEP_ROJA", "roja")
    tipo_alerta_delta_iep_id = _get_tipo_alerta_id(conn, "DELTA_IEP", "media")

    # 1. Alerta Amarilla (IEP por encima del P70)
    if iep_promedio >= IEP_P70 and iep_promedio < IEP_P85:
        _insert_alerta(
            conn, organizacion_id, centro_costo_id, tipo_alerta_iep_amarilla_id,
            "amarilla", "Exposición psicosocial en nivel de atención",
            {"mes": mes, "iep_promedio": iep_promedio, "umbral_p70": IEP_P70}
        )
        alerts_generated['alerta_amarilla'] = 1

    # 2. Alerta Roja (IEP por encima del P85 o IGR crítico)
    if iep_promedio >= IEP_P85 or igr_promedio >= IGR_CRITICO:
        _insert_alerta(
            conn, organizacion_id, centro_costo_id, tipo_alerta_iep_roja_id,
            "roja", "Exposición psicosocial en nivel crítico",
            {"mes": mes, "iep_promedio": iep_promedio, "igr_promedio": igr_promedio, "umbral_p85": IEP_P85}
        )
        alerts_generated['alerta_roja'] = 1

    # 3. Alerta Delta IEP (cambio significativo en IEP)
    if delta_iep > DELTA_IEP_CRITICO:
        _insert_alerta(
            conn, organizacion_id, centro_costo_id, tipo_alerta_delta_iep_id,
            "roja", "Aumento crítico en la exposición psicosocial",
            {"mes": mes, "delta_iep": delta_iep, "umbral_critico": DELTA_IEP_CRITICO}
        )
        alerts_generated['alerta_delta_iep'] = 'CRITICO'
    elif delta_iep > DELTA_IEP_ALERTA:
        _insert_alerta(
            conn, organizacion_id, centro_costo_id, tipo_alerta_delta_iep_id,
            "amarilla", "Aumento significativo en la exposición psicosocial",
            {"mes": mes, "delta_iep": delta_iep, "umbral_alerta": DELTA_IEP_ALERTA}
        )
        alerts_generated['alerta_delta_iep'] = 'ALERTA'

    return alerts_generated