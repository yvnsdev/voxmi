"""
Módulo de validación de predicciones ABM con datos CEAL-SM reales.
Cierra el ciclo predicción → validación para el feedback loop ML.
"""

import logging
import sqlite3
import uuid
from datetime import datetime
from typing import Dict, Optional

from app.core.db import get_connection

logger = logging.getLogger(__name__)


def comparar_prediccion_con_realidad(
    organizacion_id: str,
    aplicacion_id: str
) -> Dict[str, any]:
    """
    Compara las predicciones ABM almacenadas con los resultados reales CEAL-SM.
    
    Args:
        organizacion_id: ID de la organización
        aplicacion_id: ID de la aplicación CEAL-SM recién procesada
        
    Returns:
        Diccionario con resultados de validación
    """
    conn = get_connection()
    cursor = conn.cursor()
    
    try:
        # Obtener el estado real
        cursor.execute("""
            SELECT estado_riesgo_ct
            FROM ceal_sm_aplicacion
            WHERE id = ? AND organizacion_id = ?
        """, (aplicacion_id, organizacion_id))
        
        real_row = cursor.fetchone()
        if not real_row or not real_row[0]:
            return {'error': 'No hay estado real para comparar'}
        
        estado_real = real_row[0]
        
        # Mapeo CEAL-SM → VoxMi
        mapeo_real = {
            'alto': 'R4_NORMATIVO',
            'medio': 'R3_SEDIMENTANDO',
            'bajo': 'R1_NORMAL'
        }
        estado_real_voxmi = mapeo_real.get(estado_real, 'ESTADO_NO_CLASIFICADO')
        
        # Obtener predicciones pendientes
        cursor.execute("""
            SELECT id, mes, estado_predicho
            FROM prediction_abm
            WHERE organizacion_id = ? 
              AND fecha_validacion IS NULL
            ORDER BY mes DESC
            LIMIT 6
        """, (organizacion_id,))
        
        predicciones = cursor.fetchall()
        
        if not predicciones:
            return {'total_predicciones': 0, 'aciertos': 0, 'precision': 0}
        
        # Actualizar predicciones
        aciertos = 0
        for pred in predicciones:
            pred_id, mes, estado_predicho = pred
            
            es_acierto = 1 if estado_predicho == estado_real_voxmi else 0
            if es_acierto:
                aciertos += 1
            
            cursor.execute("""
                UPDATE prediction_abm
                SET fecha_validacion = ?,
                    estado_real = ?,
                    auc_validacion = ?
                WHERE id = ?
            """, (datetime.now().isoformat(), estado_real_voxmi, es_acierto, pred_id))
        
        conn.commit()
        
        total = len(predicciones)
        precision = (aciertos / total * 100) if total > 0 else 0
        
        logger.info(f"Validación: {aciertos}/{total} aciertos ({precision:.1f}%)")
        
        return {
            'total_predicciones': total,
            'aciertos': aciertos,
            'precision': precision,
            'estado_real': estado_real_voxmi
        }
        
    except Exception as e:
        logger.error(f"Error en validación: {e}")
        conn.rollback()
        return {'error': str(e)}
    finally:
        conn.close()