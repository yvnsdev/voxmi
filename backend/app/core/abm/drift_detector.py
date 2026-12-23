"""
Detector de drift conservador para el feedback loop ML.
Solo detecta y alerta — NO reentrena automáticamente.
"""

import logging
import sqlite3
import uuid
from typing import Dict, List, Optional
from datetime import datetime

from app.core.db import get_connection

logger = logging.getLogger(__name__)

# Umbrales de drift (versión conservadora)
UMBRAL_AUC_DRIFT = 0.75
CICLOS_CONSECUTIVOS_REQUERIDOS = 2


def detectar_drift(
    organizacion_id: str,
    auc_actual: Optional[float] = None
) -> Dict[str, any]:
    """
    Detecta si hay drift en las predicciones de una organización.
    
    Condición de drift: AUC < 0.75 en ≥2 ciclos consecutivos.
    
    Args:
        organizacion_id: ID de la organización
        auc_actual: AUC de la validación actual (opcional)
        
    Returns:
        Diccionario con resultado de detección:
        - drift_detectado: bool
        - ciclos_consecutivos: int
        - auc_historico: list
        - mensaje: str
    """
    conn = get_connection()
    cursor = conn.cursor()
    
    try:
        # Obtener histórico de AUC por validación (últimas 6)
        cursor.execute("""
            SELECT fecha_validacion, auc_validacion
            FROM prediction_abm
            WHERE organizacion_id = ? 
              AND auc_validacion IS NOT NULL
            ORDER BY fecha_validacion DESC
            LIMIT 6
        """, (organizacion_id,))
        
        rows = cursor.fetchall()
        auc_historico = [row[1] for row in rows]
        
        # Si no hay datos suficientes
        if len(auc_historico) < CICLOS_CONSECUTIVOS_REQUERIDOS:
            return {
                'drift_detectado': False,
                'ciclos_consecutivos': 0,
                'auc_historico': auc_historico,
                'mensaje': f'Datos insuficientes para detectar drift (N={len(auc_historico)})'
            }
        
        # Contar ciclos consecutivos con AUC < umbral
        ciclos_consecutivos = 0
        for auc in auc_historico:
            if auc < UMBRAL_AUC_DRIFT:
                ciclos_consecutivos += 1
            else:
                break
        
        drift_detectado = ciclos_consecutivos >= CICLOS_CONSECUTIVOS_REQUERIDOS
        
        # Registrar alerta si hay drift
        if drift_detectado:
            logger.warning(
                f"⚠️ DRIFT DETECTADO en organización {organizacion_id}: "
                f"{ciclos_consecutivos} ciclos consecutivos con AUC < {UMBRAL_AUC_DRIFT}"
            )
            
            # Registrar en tabla de alertas (si existe)
            try:
                cursor.execute("""
                    INSERT INTO alerta (
                        id, organizacion_id, tipo_alerta_id, fecha_generacion, estado, detalle_json
                    ) VALUES (?, ?, ?, ?, ?, ?)
                """, (
                    str(uuid.uuid4()), organizacion_id, 'drift_ml',
                    datetime.now().isoformat(), 'activa',
                    f'{{"auc_historico": {auc_historico}, "ciclos_consecutivos": {ciclos_consecutivos}}}'
                ))
                conn.commit()
            except Exception as e:
                logger.debug(f"No se pudo registrar alerta de drift: {e}")
        
        return {
            'drift_detectado': drift_detectado,
            'ciclos_consecutivos': ciclos_consecutivos,
            'auc_historico': auc_historico,
            'umbral': UMBRAL_AUC_DRIFT,
            'mensaje': (
                f'Drift detectado: {ciclos_consecutivos} ciclos con AUC < {UMBRAL_AUC_DRIFT}'
                if drift_detectado else
                f'Sin drift: último AUC={auc_historico[0] if auc_historico else "N/A"}'
            )
        }
        
    except Exception as e:
        logger.error(f"Error detectando drift para {organizacion_id}: {e}")
        return {
            'drift_detectado': False,
            'ciclos_consecutivos': 0,
            'auc_historico': [],
            'error': str(e)
        }
    finally:
        conn.close()


def verificar_y_alertar_drift(
    organizacion_id: str,
    auc_actual: float
) -> Dict[str, any]:
    """
    Verifica drift y actualiza el histórico con el AUC actual.
    
    Args:
        organizacion_id: ID de la organización
        auc_actual: AUC de la validación actual
        
    Returns:
        Resultado de detectar_drift()
    """
    # Primero, obtener resultado de drift
    resultado = detectar_drift(organizacion_id, auc_actual)
    
    # Si hay drift, alertar (sin reentrenar)
    if resultado.get('drift_detectado'):
        logger.info(
            f"ALERTA: Organización {organizacion_id} requiere revisión - drift detectado. "
            f"No se reentrena automáticamente (versión conservadora)."
        )
    
    return resultado