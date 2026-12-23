"""
Servicio de persistencia para simulación
"""
import uuid
import sqlite3
import pandas as pd
from typing import List, Dict, Any, Optional, Union
from datetime import datetime

from app.core.db import get_connection
from app.core.abm.constantes import clasificar_estado, IEP_P85, IGR_CRITICO
from app.services.alert_service import check_and_generate_alerts


def save_agente_estado_simulacion_data(
    simulacion_id: str,
    agentes_estado_por_mes: List[Dict[str, Any]]
) -> None:
    """
    Guarda los estados granulares de los agentes en la tabla agente_estado_simulacion.
    
    Args:
        simulacion_id: ID de la simulación padre.
        agentes_estado_por_mes: Lista de diccionarios con el estado de cada agente por mes.
    """
    conn = get_connection()
    cursor = conn.cursor()

    conn.execute("BEGIN TRANSACTION;")
    try:
        for agente_estado in agentes_estado_por_mes:
            agente_estado["simulacion_id"] = simulacion_id
            
            cursor.execute("""
                INSERT INTO agente_estado_simulacion (
                    id, simulacion_id, mes, agente_id, centro_costo_id,
                    pos_x, pos_y, estado_salud_mental, created_at
                ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
            """, (
                str(uuid.uuid4()),
                agente_estado["simulacion_id"],
                agente_estado["mes"],
                agente_estado["agente_id"],
                agente_estado["centro_costo_id"],
                agente_estado["pos_x"],
                agente_estado["pos_y"],
                agente_estado["estado_salud_mental"],
                datetime.now().isoformat()
            ))
        conn.commit()
    except Exception as e:
        conn.rollback()
        raise RuntimeError(f"Error al guardar datos de estado de agentes: {e}")
    finally:
        conn.close()


def save_evolucion_data(
    simulacion_id: str, 
    organizacion_id: str,
    df_results: pd.DataFrame
) -> None:
    """
    Guarda los resultados de la simulación ABM en la tabla evolucion_mensual.
    
    Args:
        simulacion_id: ID de la simulación padre.
        organizacion_id: ID de la organización.
        df_results: DataFrame con los resultados de la simulación por mes y agente.
    """
    conn = get_connection()
    cursor = conn.cursor()
    
    required_cols = ['mes', 'centro_id', 'iep', 'igr', 'irc', 'ira', 'licencia']
    if not all(col in df_results.columns for col in required_cols):
        raise ValueError(f"DataFrame de resultados incompleto. Faltan columnas: {[col for col in required_cols if col not in df_results.columns]}")

    grouped_results = df_results.groupby(['mes', 'centro_id']).agg(
        iep_promedio=('iep', 'mean'),
        igr_promedio=('igr', 'mean'),
        irc_promedio=('irc', 'mean'),
        ira_promedio=('ira', 'mean'),
        eventos_mes=('licencia', 'sum')
    ).reset_index()

    conn.execute("BEGIN TRANSACTION;")
    try:
        for _, row in grouped_results.iterrows():
            df_mes_centro = df_results[(df_results['mes'] == row['mes']) & (df_results['centro_id'] == row['centro_id'])]
            proporcion_riesgo = (df_mes_centro['iep'] > IEP_P85).mean() if not df_mes_centro.empty else 0.0

            estado = clasificar_estado(
                iep=row['iep_promedio'],
                igr=row['igr_promedio']
            )

            iep_max = df_mes_centro['iep'].max() if not df_mes_centro.empty else row['iep_promedio']
            iep_min = df_mes_centro['iep'].min() if not df_mes_centro.empty else row['iep_promedio']
            iep_desviacion = df_mes_centro['iep'].std() if not df_mes_centro.empty and len(df_mes_centro) > 1 else 0.0

            alerts_status = check_and_generate_alerts(
                organizacion_id=organizacion_id,
                centro_costo_id=row['centro_id'],
                mes=int(row['mes']),
                iep_promedio=float(row['iep_promedio']),
                igr_promedio=float(row['igr_promedio']),
                proporcion_riesgo=float(proporcion_riesgo),
                delta_iep=0.0,
                conn=conn
            )

            cursor.execute("""
                INSERT INTO evolucion_mensual (
                    id, simulacion_id, centro_costo_id, mes,
                    iep_promedio, iep_max, iep_min, iep_desviacion,
                    igr_promedio, irc_promedio, ira_promedio,
                    proporcion_riesgo, proporcion_riesgo_critico,
                    eventos_mes,
                    delta_iep, tipo_presion, estado,
                    alerta_amarilla, alerta_roja, alerta_delta_iep,
                    created_at
                ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            """, (
                str(uuid.uuid4()),
                simulacion_id,
                row['centro_id'],
                int(row['mes']),
                float(row['iep_promedio']),
                float(iep_max),
                float(iep_min),
                float(iep_desviacion),
                float(row['igr_promedio']),
                float(row['irc_promedio']),
                float(row['ira_promedio']),
                float(proporcion_riesgo),
                0.0,
                int(row['eventos_mes']),
                0.0,
                'ESTABLE',
                estado,
                alerts_status['alerta_amarilla'],
                alerts_status['alerta_roja'],
                alerts_status['alerta_delta_iep'],
                datetime.now().isoformat()
            ))
        conn.commit()
    except Exception as e:
        conn.rollback()
        raise RuntimeError(f"Error al guardar datos de evolución de simulación: {e}")
    finally:
        conn.close()


def create_simulacion_record(
    organizacion_id: str,
    calibracion_id: str,
    meses: int,
    seed: int,
    baseline_iep_max: float,
    tag: str = None,
    resultados_agregados: Optional[Dict[str, Any]] = None
) -> str:
    """
    Crea un registro de la simulación en la tabla simulacion_abm.
    """
    simulacion_id = str(uuid.uuid4())
    ahora = datetime.now().isoformat()
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("""
        INSERT INTO simulacion_abm (
            id, organizacion_id, fecha_ejecucion, meses, parametro_version,
            estado, created_at,
            eventos_totales, iep_promedio_final, igr_promedio_final, estado_final
        ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
    """, (
        simulacion_id,
        organizacion_id,
        ahora,
        meses,
        calibracion_id,
        'en_progreso',
        ahora,
        resultados_agregados.get('eventos_totales', 0) if resultados_agregados else 0,
        resultados_agregados.get('iep_promedio_final') if resultados_agregados else None,
        resultados_agregados.get('igr_promedio_final') if resultados_agregados else None,
        resultados_agregados.get('estado_final') if resultados_agregados else None
    ))
    conn.commit()
    conn.close()
        
    return simulacion_id


def update_simulacion_status(simulacion_id: str, status: str, conn: sqlite3.Connection = None) -> None:
    """
    Actualiza el estado de una simulación.
    """
    if conn is None:
        conn = get_connection()
        close_conn = True
    else:
        close_conn = False

    try:
        conn.execute("UPDATE simulacion_abm SET estado = ? WHERE id = ?", (status, simulacion_id))
        conn.commit()
    finally:
        if close_conn:
            conn.close()