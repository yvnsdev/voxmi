"""
ABM Service - VoxMi
Servicio principal de simulación basada en agentes.
Integrado con MLParameters, preprocesamiento y calibración automática.
"""

import os
import uuid
import sqlite3
from app.core.db import connect
import pandas as pd
import numpy as np
from datetime import datetime
from typing import Dict, Any, List, Optional

from app.core.abm.voxmi_ml_abm_v2 import SimuladorOrganizacion
from app.core.abm.ml_inference import get_ml_parameters, get_pesos_iep
from app.core.abm.preprocesamiento import procesar_organizacion, obtener_ultima_calibracion
from app.core.abm.pesos_personalizacion import personalizar_pesos
from app.core.abm.constantes import IEP_P70, IEP_P85, IGR_BASAL_REF, IGR_CRITICO

# Importación diferida para evitar circular
from app.services.simulacion_persistence_service import create_simulacion_record, save_evolucion_data, update_simulacion_status, save_agente_estado_simulacion_data
# Importar solo los símbolos necesarios de constantes, evitando la redefinición de clasificar_estado
from app.core.abm.constantes import (IEP_P70, IEP_P85, IGR_BASAL_REF, IGR_CRITICO, DELTA_IEP_ALERTA, DELTA_IEP_CRITICO)


def _get_connection():
    """Obtiene conexión a la base de datos."""
    return connect(os.getenv("VOXMI_DB_PATH", "voxmi.db"))


def _obtener_df_ceal_organizacion(organizacion_id: str) -> Optional[pd.DataFrame]:
    """
    Obtiene las respuestas CEAL-SM de una organización como DataFrame.
    Retorna None si no hay datos.
    """
    conn = _get_connection()
    cursor = conn.cursor()
    
    cursor.execute("""
        SELECT ct_puntaje, em_puntaje, dp_puntaje, rc_puntaje, cr_puntaje,
               ql_puntaje, cm_puntaje, it_puntaje, tv_puntaje, cj_puntaje,
               vu_puntaje, va_puntaje
        FROM ceal_sm_respuesta
        WHERE aplicacion_id IN (
            SELECT id FROM ceal_sm_aplicacion 
            WHERE organizacion_id = ? 
            ORDER BY fecha_aplicacion DESC LIMIT 1
        )
    """, (organizacion_id,))
    
    respuestas = cursor.fetchall()
    conn.close()
    
    if not respuestas:
        return None
    
    df = pd.DataFrame(respuestas, columns=['CT','EM','DP','RC','CR','QL','CM','IT','TV','CJ','VU','VA'])
    return df


def _obtener_dimensiones_por_centro(organizacion_id: str, nombre_centro: str, centro_id: str) -> Optional[Dict[str, float]]:
    """
    Obtiene las dimensiones CEAL-SM promedio para un centro de costo específico.
    Usa la tabla trabajador como puente para vincular CEAL-SM con centro_costo.
    """
    conn = _get_connection()
    cursor = conn.cursor()
    
    cursor.execute("""
        SELECT 
            AVG(r.ct_puntaje) as CT, AVG(r.em_puntaje) as EM, AVG(r.dp_puntaje) as DP,
            AVG(r.rc_puntaje) as RC, AVG(r.cr_puntaje) as CR, AVG(r.ql_puntaje) as QL,
            AVG(r.cm_puntaje) as CM, AVG(r.it_puntaje) as IT, AVG(r.tv_puntaje) as TV,
            AVG(r.cj_puntaje) as CJ, AVG(r.vu_puntaje) as VU, AVG(r.va_puntaje) as VA
        FROM ceal_sm_respuesta r
        JOIN ceal_sm_aplicacion a ON r.aplicacion_id = a.id
        JOIN trabajador t ON r.trabajador_id = t.id
        WHERE a.organizacion_id = ? 
        AND t.centro_costo_id = ?
    """, (organizacion_id, centro_id))
    
    row = cursor.fetchone()
    conn.close()
    
    if row and row[0] is not None:
        dims = {}
        MAX_CEAL = {
            'CT': 12.0, 'EM': 12.0, 'DP': 12.0, 'RC': 32.0,
            'CR': 12.0, 'QL': 16.0, 'CM': 16.0, 'IT': 12.0,
            'TV': 12.0, 'CJ': 28.0, 'VU': 24.0, 'VA': 28.0
        }
        for i, dim in enumerate(['CT','EM','DP','RC','CR','QL','CM','IT','TV','CJ','VU','VA']):
            valor = row[i]
            if valor:
                dims[dim] = 1.0 + (valor / MAX_CEAL[dim]) * 3.0
                dims[dim] = max(1.0, min(4.0, dims[dim]))
            else:
                dims[dim] = 2.5
        return dims
    
    return None


def clasificar_estado_simulacion_final_agregado(
    iep_promedio: float,
    proporcion_riesgo: float,
    igr: float,
    tendencia_iep: str = "ESTABLE", # Default para compatibilidad
    historial_igr: Optional[pd.Series] = None,
    delta_iep: float = 0.0
) -> str:
    """Clasificación de estado según MT Capítulo 11 para el estado final agregado de la simulación."""
    if igr > IGR_CRITICO:
        return "R4_NORMATIVO"
    elif igr >= IGR_BASAL_REF:
        return "R3_SEDIMENTANDO"
    elif iep_promedio >= IEP_P70:
        return "R2_INICIPIENTE"
    else:
        return "R1_NORMAL"


def _construir_centros(organizacion_id: str) -> List[Dict[str, Any]]:
    """Construye estructura de centros desde la tabla centro_costo."""
    conn = _get_connection()
    cursor = conn.cursor()

    cursor.execute("""
        SELECT id, nombre, perfil_puesto, carga_base, dotacion
        FROM centro_costo
        WHERE organizacion_id = ?
    """, (organizacion_id,))

    centros = []
    for row in cursor.fetchall():
        centro = {
            "id": row[0],
            "nombre": row[1],
            "perfil": row[2] if row[2] else "oficina",
            "carga_base": row[3] if row[3] else 0.5,
            "dotacion": row[4] if row[4] else 0,
            "n": row[4] if row[4] else 0,
        }

        dims_cc = _obtener_dimensiones_por_centro(organizacion_id, row[1], row[0])
        if dims_cc:
            centro["dims_reales"] = dims_cc

        centros.append(centro)

    conn.close()
    return centros


def _obtener_dotacion_organizacion(organizacion_id: str) -> int:
    """Obtiene la dotación total de una organización."""
    conn = _get_connection()
    cursor = conn.cursor()
    cursor.execute("""
        SELECT SUM(dotacion) FROM centro_costo WHERE organizacion_id = ?
    """, (organizacion_id,))
    row = cursor.fetchone()
    conn.close()
    return row[0] if row[0] else 0


def _obtener_licencias_sm(organizacion_id: str) -> int:
    """Obtiene el número de licencias de salud mental de una organización."""
    conn = _get_connection()
    cursor = conn.cursor()
    cursor.execute("""
        SELECT COUNT(*)
        FROM licencias_medicas_sinteticas
        WHERE organizacion_id = ? AND es_salud_mental = 1
    """, (organizacion_id,))
    row = cursor.fetchone()
    conn.close()
    return row[0] if row[0] else 0


def _recalibrar_organizacion(organizacion_id: str, verbose: bool = False) -> Dict[str, Any]:
    """
    Ejecuta preprocesamiento automático para una organización.
    Retorna los parámetros calibrados.
    """
    dotacion = _obtener_dotacion_organizacion(organizacion_id)
    licencias_sm = _obtener_licencias_sm(organizacion_id)

    if verbose:
        print(f"[ABM_SERVICE] Recalibrando organización {organizacion_id[:8]}...")
        print(f"  Dotación: {dotacion}")
        print(f"  Licencias SM: {licencias_sm}")

    resultado = procesar_organizacion(
        organizacion_id=organizacion_id,
        dotacion=dotacion,
        meses_historia=12,
        licencias_sm=licencias_sm if licencias_sm > 0 else None,
        licencias_son_personas=True,
        usar_siniestralidad=True,
        usar_biseccion=False,  # Rápido
        verbose=verbose
    )

    if verbose:
        print(f"  ✅ Calibración completada: p_base={resultado['p_base']:.6f}, alpha0={resultado['alpha0']:.6f}")

    return resultado


def _obtener_pesos_personalizados(organizacion_id: str, verbose: bool = False) -> Dict[str, float]:
    """
    Obtiene pesos IEP personalizados para una organización.
    
    Estrategia:
    1. Intentar cargar desde la base de datos (tabla pesos_iep_personalizados)
    2. Si no existen, calcular con personalizar_pesos()
    3. Guardar en la base de datos para futuros usos
    """
    import sqlite3
    import json
    from datetime import datetime
    
    # 1. INTENTAR CARGAR DESDE BD
    try:
        conn = connect("voxmi.db")
        cursor = conn.cursor()
        cursor.execute("""
            SELECT pesos_json, nivel_confianza, fecha_actualizacion
            FROM pesos_iep_personalizados
            WHERE organizacion_id = ?
        """, (organizacion_id,))
        row = cursor.fetchone()
        conn.close()
        
        if row:
            pesos = json.loads(row[0])
            if verbose:
                print(f"[ABM_SERVICE] Pesos cargados desde BD para {organizacion_id[:8]}... (confianza: {row[1]})")
            return pesos
    except Exception as e:
        if verbose:
            print(f"[ABM_SERVICE] Error cargando desde BD: {e}")
    
    # 2. CALCULAR PESOS PERSONALIZADOS
    df_ceal = _obtener_df_ceal_organizacion(organizacion_id)
    dotacion = _obtener_dotacion_organizacion(organizacion_id)
    pesos_ml = get_pesos_iep()
    
    if df_ceal is not None and not df_ceal.empty and dotacion > 0:
        resultado = personalizar_pesos(
            df_ceal=df_ceal,
            pesos_base=pesos_ml,
            n_respuestas=len(df_ceal),
            dotacion=dotacion
        )
        pesos_finales = resultado.pesos_finales
        
        if verbose:
            print(f"[ABM_SERVICE] Pesos personalizados calculados: β={resultado.beta:.3f}, {resultado.nivel_confianza}")
        
        # 3. GUARDAR EN BD
        try:
            conn = connect("voxmi.db")
            cursor = conn.cursor()
            pesos_json = json.dumps(pesos_finales)
            fecha = datetime.now().isoformat()
            
            cursor.execute("""
                INSERT INTO pesos_iep_personalizados 
                (organizacion_id, pesos_json, fecha_creacion, fecha_actualizacion, nivel_confianza)
                VALUES (?, ?, ?, ?, ?)
                ON CONFLICT (organizacion_id) DO UPDATE SET pesos_json = excluded.pesos_json, fecha_actualizacion = excluded.fecha_actualizacion, nivel_confianza = excluded.nivel_confianza
            """, (organizacion_id, pesos_json, fecha, fecha, resultado.nivel_confianza))
            conn.commit()
            conn.close()
            
            if verbose:
                print(f"[ABM_SERVICE] Pesos guardados en BD para {organizacion_id[:8]}...")
        except Exception as e:
            if verbose:
                print(f"[ABM_SERVICE] Error guardando pesos: {e}")
        
        return pesos_finales
    
    if verbose:
        print(f"[ABM_SERVICE] Usando pesos ML nacionales (sin datos CEAL)")
    return pesos_ml


def ejecutar_simulacion(
    organizacion_id: str,
    meses: int = 24,
    verbose: bool = True,
    tag: str = None,
    seed: int = 42
) -> Dict[str, Any]:
    """Ejecuta simulación ABM completa con integración ML."""

    if verbose:
        print(f"\n{'='*70}")
        print(f"EJECUTANDO SIMULACIÓN ABM")
        print(f"Organización: {organizacion_id}")
        print(f"Meses: {meses}")
        print(f"{'='*70}\n")
    # ============================================================
    # 1. OBTENER O RECALIBRAR ORGANIZACIÓN
    # ============================================================

    # Verificar si existe calibración
    calibracion_existente = obtener_ultima_calibracion(organizacion_id)
    if calibracion_existente is None:
        if verbose:
            print("⚠️ No hay calibración para esta organización. Ejecutando preprocesamiento...")
        calibracion_data = _recalibrar_organizacion(organizacion_id, verbose=verbose)
        p_base = calibracion_data['p_base']
        alpha0 = calibracion_data['alpha0']
        calibracion_id = calibracion_data['calibracion_id']
    else:
        p_base = calibracion_existente['p_base']
        alpha0 = calibracion_existente['alpha0']
        calibracion_id = calibracion_existente['calibracion_id']
        if verbose:
            print(f"✓ Calibración existente: p_base={p_base:.6f}, alpha0={alpha0:.6f}")

    # ============================================================
    # 2. OBTENER PESOS PERSONALIZADOS
    # ============================================================

    pesos_iep = _obtener_pesos_personalizados(organizacion_id, verbose=verbose)

    # ============================================================
    # 3. CONSTRUIR CENTROS
    # ============================================================

    centros = _construir_centros(organizacion_id)
    if not centros:
        raise ValueError(f"No hay centros de costo para {organizacion_id}")

    dotacion_total = sum(centro.get('dotacion', 0) for centro in centros)
    if verbose:
        print(f"✓ Centros de costo: {len(centros)}")
        print(f"✓ Dotación total: {dotacion_total}")
    # ============================================================
    # 4. CREAR MLPARAMETERS
    # ============================================================

    ml_params = get_ml_parameters(
        organizacion_id=organizacion_id,
        pesos_iep=pesos_iep,
        p_base=p_base,
        alpha0=alpha0
    )

    if verbose:
        print(f"✓ MLParameters creado: version={ml_params.version}")
        print(f"  gamma_c={ml_params.gamma_c}, gamma_a={ml_params.gamma_a}, lambda_igr={ml_params.lambda_igr}")

    # ============================================================
    # 5. EJECUTAR SIMULACIÓN
    # ============================================================

    sim = SimuladorOrganizacion(
        nombre=f"Simulacion_{organizacion_id}",
        sector="servicios",
        seed=seed
    )

    sim.definir_estructura(centros)
    sim.inicializar(
        ml_params=ml_params,
        organizacion_id=organizacion_id
    )

    if verbose:
        print(f"✓ Simulador inicializado con MLParameters")

    df_simulacion, agentes_estado_por_mes = sim.simular(meses=meses, verbose=verbose) # <--- CAMBIO: Ahora recibe una tupla
    # ============================================================
    # 6. PROCESAR RESULTADOS
    # ============================================================

    ultimo_mes = df_simulacion[df_simulacion['mes'] == meses]
    iep_final = ultimo_mes['iep'].mean() if not ultimo_mes.empty else 0
    igr_final = ultimo_mes['igr'].mean() if not ultimo_mes.empty else 0
    proporcion = (ultimo_mes['iep'] > IEP_P85).mean() if not ultimo_mes.empty else 0

    estado_final = clasificar_estado_simulacion_final_agregado(
        iep_promedio=iep_final, # Cambio de nombre de parámetro
        proporcion_riesgo=proporcion,
        igr=igr_final,  # Cambio de nombre de parámetro
        tendencia_iep="estable" # Asumir estable para el final, no se calcula aquí
    )

    resultados_agregados = {
        'eventos_totales': int(df_simulacion['licencia'].sum()),
        'iep_promedio_final': iep_final,
        'igr_promedio_final': igr_final,
        'estado_final': estado_final
    }

    # ============================================================
    # 7. GUARDAR RESULTADOS
    # ============================================================

    sim_id = create_simulacion_record(
        organizacion_id=organizacion_id,
        calibracion_id=calibracion_id,
        meses=meses,
        seed=seed,
        baseline_iep_max=0.5,
        tag=tag,
        resultados_agregados=resultados_agregados
    )

    save_evolucion_data(sim_id, organizacion_id, df_simulacion)
    save_agente_estado_simulacion_data(sim_id, agentes_estado_por_mes) # <--- NUEVO: Guardar datos granulares
    update_simulacion_status(sim_id, 'completada')

    if verbose:
        print(f"\n{'='*70}")
        print(f"✅ SIMULACIÓN COMPLETADA Y GUARDADA")
        print(f"   Simulación ID: {sim_id[:8]}...")
        print(f"   Estado final: {estado_final}")
        print(f"   Eventos totales: {resultados_agregados['eventos_totales']}")
        print(f"   IEP final: {iep_final:.3f}")
        print(f"   IGR final: {igr_final:.3f}")
        print(f"{'='*70}\n")
    return {
        'simulacion_id': sim_id,
        'organizacion_id': organizacion_id,
        'calibracion_id': calibracion_id,
        'baseline_iep_max': 0.5,
        'resumen': resultados_agregados,
        'evolucion': df_simulacion.to_dict(orient='records'),
        'parametros': {
            'p_base': p_base,
            'alpha0': alpha0,
            'gamma_c': ml_params.gamma_c,
            'gamma_a': ml_params.gamma_a,
            'lambda_igr': ml_params.lambda_igr
        }
    }


def ejecutar_simulacion_contrafactica(
    organizacion_id: str,
    centro_id: str = None,
    factores: dict = None,
    meses: int = 24,
    seed: int = 42
) -> dict:
    """
    Ejecuta simulación con factores contrafácticos aplicados directamente a las dimensiones CEAL-SM.
    """
    # ============================================================
    # 1. OBTENER CALIBRACIÓN
    # ============================================================

    calibracion = obtener_ultima_calibracion(organizacion_id)
    if calibracion is None:
        calibracion_data = _recalibrar_organizacion(organizacion_id, verbose=False)
        p_base = calibracion_data['p_base']
        alpha0 = calibracion_data['alpha0']
    else:
        p_base = calibracion['p_base']
        alpha0 = calibracion['alpha0']

    # ============================================================
    # 2. OBTENER PESOS PERSONALIZADOS
    # ============================================================

    pesos_iep = _obtener_pesos_personalizados(organizacion_id, verbose=False)

    # ============================================================
    # 3. CONSTRUIR CENTROS Y APLICAR FACTORES
    # ============================================================

    centros = _construir_centros(organizacion_id)
    if not centros:
        raise ValueError(f"No hay centros para {organizacion_id}")

    if centro_id and factores:
        for centro in centros:
            if centro['id'] == centro_id and centro.get('dims_reales'):
                dims = centro['dims_reales']

                if 'directos' in factores:
                    for dim, factor in factores['directos'].items():
                        if dim in ['CT', 'EM', 'TV', 'VU']:
                            dims[dim] = min(dims[dim] * factor, 4.0)

                if 'inversos' in factores:
                    for dim, factor in factores['inversos'].items():
                        if dim in ['RC', 'QL', 'CJ']:
                            dims[dim] = max(1.0, min(dims[dim] * factor, 4.0))

    # ============================================================
    # 4. CREAR MLPARAMETERS
    # ============================================================

    ml_params = get_ml_parameters(
        organizacion_id=organizacion_id,
        pesos_iep=pesos_iep,
        p_base=p_base,
        alpha0=alpha0
    )

    # ============================================================
    # 5. EJECUTAR SIMULACIÓN
    # ============================================================

    sim = SimuladorOrganizacion(
        nombre=f"contrafactual_{organizacion_id}",
        sector="servicios",
        seed=seed
    )

    sim.definir_estructura(centros)
    sim.inicializar(
        ml_params=ml_params,
        organizacion_id=organizacion_id
    )

    df, _ = sim.simular(meses=meses, verbose=False) # Ignorar agentes_estado_por_mes para contrafácticas

    # ============================================================
    # 6. PROCESAR RESULTADOS
    # ============================================================

    evolucion = []
    for mes in range(1, meses + 1):
        df_mes = df[df['mes'] == mes]
        evolucion.append({
            'mes': mes,
            'exposicion': round(df_mes['iep'].mean(), 3),
            'presion': round(df_mes['igr'].mean(), 3)
        })

    impacto_dimensiones = {}
    if centro_id and factores and centros:
        for centro in centros:
            if centro['id'] == centro_id and centro.get('dims_reales'):
                dims = centro['dims_reales']
                for dim in ['CT', 'EM', 'RC', 'QL', 'CJ', 'TV', 'VU']:
                    impacto_dimensiones[dim] = round(dims.get(dim, 2.5), 2)

    return {
        'proyeccion': evolucion,
        'impacto': {
            'iep_inicial': evolucion[0]['exposicion'],
            'iep_final': evolucion[-1]['exposicion'],
            'variacion_porcentaje': round((evolucion[-1]['exposicion'] - evolucion[0]['exposicion']) / evolucion[0]['exposicion'] * 100, 2),
            'tendencia': 'mejora' if evolucion[-1]['exposicion'] < evolucion[0]['exposicion'] else 'deterioro'
        },
        'dimensiones_afectadas': impacto_dimensiones,
        'parametros_usados': {
            'p_base': round(p_base, 4),
            'alpha0': round(alpha0, 4),
            'gamma_c': ml_params.gamma_c,
            'gamma_a': ml_params.gamma_a,
            'lambda_igr': ml_params.lambda_igr
        }
    }


def recalibrar_organizacion(organizacion_id: str, verbose: bool = True) -> Dict[str, Any]:
    """
    Recalibra una organización manualmente.
    """
    return _recalibrar_organizacion(organizacion_id, verbose=verbose)


def ejecutar_simulacion_v2(
    organizacion_id: str,
    meses: int = 12,
    seed: int = 42,
    verbose: bool = False
) -> dict:
    """
    Ejecuta simulación batch usando SimulationEngine.
    Engine efímero — sin registry durante el batch.
    Al terminar persiste en simulacion_agente_estado_final
    para que el dashboard arranque desde el mes final.

    Flujo C: batch → dashboard → micropulsos
    [EVIDENCIA DIRECTA] 2026-07-09
    Protocolo ODD 2020.
    """
    import uuid, sqlite3, os, json
    from datetime import datetime
    from collections import Counter
    from app.core.abm.swarm.engine import SimulationEngine

    db_path = os.getenv("VOXMI_DB_PATH", "voxmi.db")
    sim_id  = str(uuid.uuid4())

    # ── Engine efímero — sin registry ────────────────
    engine = SimulationEngine()
    engine.inicializar(org_id=organizacion_id, seed=seed)

    if verbose:
        print(f"[V2] Engine inicializado: "
              f"{len(engine.agentes)} agentes")

    # ── Cerrar simulaciones EN_CURSO anteriores ───────
    try:
        with connect(db_path) as conn:
            conn.execute("""
                UPDATE simulacion
                SET estado_final = 'COMPLETADO'
                WHERE organizacion_id = ?
                  AND estado_final = 'EN_CURSO'
            """, (organizacion_id,))

            # Obtener calibracion_id
            cur = conn.cursor()
            cur.execute("""
                SELECT id FROM calibracion
                WHERE organizacion_id = ?
                ORDER BY created_at DESC LIMIT 1
            """, (organizacion_id,))
            row = cur.fetchone()
            calibracion_id = row[0] if row else None

            # Registrar nueva simulacion
            conn.execute("""
                INSERT INTO simulacion
                (id, calibracion_id, organizacion_id,
                 seed, meses_simulados, fecha_ejecucion,
                 baseline_iep_max, baseline_meses,
                 estado_final, created_at)
                VALUES (?,?,?,?,0,?,?,0,'EN_CURSO',?)
            """, (
                sim_id, calibracion_id, organizacion_id,
                seed,
                datetime.now().isoformat(),
                float(engine.iep_max_baseline or 0.0),
                datetime.now().isoformat()
            ))
    except Exception as e:
        calibracion_id = None
        import logging
        logging.getLogger(__name__).warning(
            f"[V2] Error DB init: {e}")

    # ── Simular N meses ───────────────────────────────
    evolucion = []
    for mes in range(1, meses + 1):
        engine.tick()

        igr_mes = float(sum(
            0.65*a.irc + 0.35*a.ira
            for a in engine.agentes
        ) / max(1, len(engine.agentes)))

        iep_mes = float(sum(
            a.iep for a in engine.agentes
        ) / max(1, len(engine.agentes)))

        evolucion.append({
            'mes':              mes,
            'igr_promedio':     round(igr_mes, 4),
            'iep_promedio':     round(iep_mes, 4),
            'n_agentes_r3_r4':  engine.n_agentes_r3_r4,
            'n_agentes_alerta': engine.n_agentes_alerta,
            'eventos_acum':     engine.eventos_totales,
        })

        if verbose:
            print(f"  Mes {mes}: IGR={igr_mes:.4f} "
                  f"R3/R4={engine.n_agentes_r3_r4} "
                  f"Alerta={engine.n_agentes_alerta}")

    # ── Persistir estado final por agente ────────────
    # Puente batch → dashboard
    try:
        rows = []
        for agente in engine.agentes:
            igr_final = float(
                0.65*agente.irc + 0.35*agente.ira)
            rows.append((
                str(uuid.uuid4()),
                sim_id,
                agente.id,
                agente.id,       # trabajador_id = agente.id
                agente.centro_id,
                engine.mes_actual,
                float(agente.irc),
                float(agente.ira),
                igr_final,
                float(agente.iep),
                getattr(agente, 'estado_r5',  'R1_NORMAL'),
                getattr(agente, 'tendencia',   'ESTABLE'),
                json.dumps(getattr(agente, 'hist_igr', [])),
                json.dumps(getattr(agente, 'hist_iep', [])),
                json.dumps(getattr(agente,
                    'dims_micropulso', {})),
                datetime.now().isoformat()
            ))

        with connect(db_path) as conn:
            conn.executemany("""
                INSERT INTO simulacion_agente_estado_final
                (id, simulacion_id, agente_id,
                 trabajador_id, centro_id, mes_final,
                 irc, ira, igr, iep, estado_r5,
                 tendencia, hist_igr_json, hist_iep_json,
                 dims_mp_json, created_at)
                VALUES (?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?)
            """, rows)

            # Marcar simulacion como COMPLETADA
            igr_prom = evolucion[-1]['igr_promedio'] \
                if evolucion else 0.0
            iep_prom = evolucion[-1]['iep_promedio'] \
                if evolucion else 0.0

            conn.execute("""
                UPDATE simulacion
                SET estado_final      = 'COMPLETADO',
                    meses_simulados   = ?,
                    igr_promedio_final = ?,
                    iep_promedio_final = ?,
                    eventos_totales   = ?
                WHERE id = ?
            """, (
                engine.mes_actual,
                igr_prom, iep_prom,
                engine.eventos_totales,
                sim_id
            ))

    except Exception as e:
        import logging
        logging.getLogger(__name__).error(
            f"[V2] Error persistiendo estado final: {e}")

    # ── Construir respuesta ───────────────────────────
    estado_actual = engine.get_estado_actual()
    dist_r5 = dict(Counter(
        getattr(a, 'estado_r5', 'R1_NORMAL')
        for a in engine.agentes
    ))

    resumen = {
        'igr_promedio_final':   round(igr_prom, 4),
        'iep_promedio_final':   round(iep_prom, 4),
        'eventos_totales':      engine.eventos_totales,
        'meses_simulados':      engine.mes_actual,
        'estado_final':         'COMPLETADO',
        'n_agentes_r3_r4':      engine.n_agentes_r3_r4,
        'n_agentes_alerta':     engine.n_agentes_alerta,
        'distribucion_r5':      dist_r5,
        'baseline_iep_max':     float(
            engine.iep_max_baseline or 0.0),
    }

    return {
        'simulacion_id':    sim_id,
        'organizacion_id':  organizacion_id,
        'calibracion_id':   calibracion_id,
        'baseline_iep_max': float(
            engine.iep_max_baseline or 0.0),
        'resumen':          resumen,
        'evolucion':        evolucion,
        'agentes':          estado_actual.get('agentes', []),
        'parametros': {
            'seed':     seed,
            'meses':    meses,
            'p50_igr0': engine.p50_igr0,
            'p75_igr0': engine.p75_igr0,
            'p90_igr0': engine.p90_igr0,
        }
    }


