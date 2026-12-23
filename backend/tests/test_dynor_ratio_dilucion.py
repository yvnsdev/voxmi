"""
Experimento DYNOR - Ratio de Dilución con datos reales
VERSIÓN CORREGIDA - Usa voxmi_ml_abm_v2 y MLParameters
"""
import os
import sys
import numpy as np
import pandas as pd
import sqlite3
from scipy import stats

# ============================================================
# CONFIGURACIÓN DE BASE DE DATOS
# ============================================================

# Obtener la ruta correcta a la base de datos
BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DB_PATH = os.path.join(BASE_DIR, "voxmi.db")

# ============================================================

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from app.core.abm.voxmi_ml_abm_v2 import SimuladorOrganizacion
from app.core.abm.ml_inference import get_ml_parameters
from app.core.abm.preprocesamiento import obtener_ultima_calibracion, procesar_organizacion

# ============================================================
# CONFIGURACIÓN
# ============================================================

N_SEEDS = 20
N_MESES = 24
UMBRAL_IEP_VA = 2.371
FACTOR_DETERIORO = 3.0

EMPRESAS = {
    "A": "aadc8505-fa4a-4749-aa9a-4406817cb670",
    "B": "bfe7e03e-0092-4d31-abcd-bfe69ad8f947",
    "C": "31661ac5-48f2-4672-a38c-3229e4fc8a9d",
    "D": "0cc27751-4678-4a20-a708-26805978c6bb",
    "E": "f38c2952-b6cb-4de9-8202-525014414a76",
}

SECTORES = {
    "A": "servicios",
    "B": "salud",
    "C": "educacion",
    "D": "comercio",
    "E": "industria",
}


def obtener_centros_org(org_id: str) -> list:
    """Lee centros de costo reales desde BD."""
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    cursor = conn.cursor()
    
    cursor.execute("""
        SELECT id, nombre, carga_base, dotacion
        FROM centro_costo
        WHERE organizacion_id = ?
        ORDER BY carga_base DESC
    """, (org_id,))
    
    rows = cursor.fetchall()
    conn.close()
    
    centros = []
    for r in rows:
        centros.append({
            'id': r['id'],
            'nombre': r['nombre'],
            'carga_base': r['carga_base'] if r['carga_base'] is not None else 0.5,
            'dotacion': r['dotacion'] if r['dotacion'] is not None else 0,
            'n': r['dotacion'] if r['dotacion'] is not None else 0,
            'perfil': 'oficina'
        })
    
    return centros


def obtener_calibracion(org_id: str):
    """Obtiene calibración de la BD o la ejecuta."""
    cal = obtener_ultima_calibracion(org_id)
    if cal is None:
        # Ejecutar preprocesamiento
        cursor = sqlite3.connect(DB_PATH).cursor()
        cursor.execute("SELECT SUM(dotacion) FROM centro_costo WHERE organizacion_id = ?", (org_id,))
        dotacion = cursor.fetchone()[0] or 100
        cursor.execute("SELECT COUNT(*) FROM licencias_medicas_sinteticas WHERE organizacion_id = ? AND es_salud_mental = 1", (org_id,))
        licencias_sm = cursor.fetchone()[0] or 0
        
        resultado = procesar_organizacion(
            organizacion_id=org_id,
            dotacion=dotacion,
            meses_historia=12,
            licencias_sm=licencias_sm if licencias_sm > 0 else None,
            usar_siniestralidad=True,
            verbose=False
        )
        cal = {
            'p_base': resultado['p_base'],
            'alpha0': resultado['alpha0'],
            'calibracion_id': resultado['calibracion_id']
        }
    return cal


def simular_con_deterioro(org_id: str, cc_afectado_id: str, carga_base_nueva: float, seed: int) -> pd.DataFrame:
    """Simula usando SimuladorOrganizacion con carga_base modificada."""
    np.random.seed(seed)
    
    centros = obtener_centros_org(org_id)
    
    for centro in centros:
        if centro['id'] == cc_afectado_id:
            centro['carga_base'] = carga_base_nueva
    
    cal = obtener_calibracion(org_id)
    
    ml_params = get_ml_parameters(
        organizacion_id=org_id,
        p_base=cal['p_base'],
        alpha0=cal['alpha0']
    )
    
    sim = SimuladorOrganizacion(
        nombre=f"dynor_{org_id[:8]}",
        sector="servicios",
        seed=seed
    )
    
    sim.definir_estructura(centros)
    sim.inicializar(
        ml_params=ml_params,
        organizacion_id=org_id
    )
    
    df, _ = sim.simular(meses=N_MESES, verbose=False)
    
    df['es_afectado'] = df['centro_id'] == cc_afectado_id
    
    return df


def calcular_ratio_seed(df_seed: pd.DataFrame) -> dict:
    """Calcula el ratio de dilución para un seed."""
    df_afectado = df_seed[df_seed['es_afectado'] == True]
    df_org = df_seed.groupby('mes')['iep'].mean().reset_index()
    df_org.columns = ['mes', 'iep_org']
    
    if df_afectado.empty:
        return {'ratio_dilusion': 1.0, 'pct_absorcion': 0.0, 'ventana_meses': 0}
    
    meses_baseline = [1, 2, 3]
    
    df_cc_mes = df_afectado.groupby('mes')['iep'].mean().reset_index()
    df_cc_mes.columns = ['mes', 'iep_cc']
    
    df_merged = df_cc_mes.merge(df_org, on='mes', how='inner')
    
    if len(df_merged) < 3:
        return {'ratio_dilusion': 1.0, 'pct_absorcion': 0.0, 'ventana_meses': 0}
    
    iep_cc_base = df_merged[df_merged['mes'].isin(meses_baseline)]['iep_cc'].mean()
    iep_org_base = df_merged[df_merged['mes'].isin(meses_baseline)]['iep_org'].mean()
    
    iep_cc_max = df_merged['iep_cc'].max()
    iep_org_max = df_merged['iep_org'].max()
    
    señal_cc = max(iep_cc_max - iep_cc_base, 0.001)
    señal_org = max(iep_org_max - iep_org_base, 0.001)
    
    ratio = señal_cc / señal_org if señal_org > 0 else 1.0
    pct_absorcion = (1.0 - (señal_org / señal_cc)) * 100 if señal_cc > 0 else 0
    
    def primer_mes_alerta(df_mes, col_iep):
        superados = df_mes[df_mes[col_iep] >= UMBRAL_IEP_VA]
        return int(superados['mes'].min()) if not superados.empty else N_MESES + 1
    
    mes_alerta_cc = primer_mes_alerta(df_cc_mes, 'iep_cc')
    mes_alerta_org = primer_mes_alerta(df_org, 'iep_org')
    
    return {
        'ratio_dilusion': round(ratio, 4),
        'pct_absorcion': round(pct_absorcion, 2),
        'señal_cc': round(señal_cc, 4),
        'señal_org': round(señal_org, 4),
        'mes_alerta_cc': mes_alerta_cc,
        'mes_alerta_org': mes_alerta_org,
        'ventana_meses': mes_alerta_org - mes_alerta_cc
    }


def ejecutar_empresa(emp_key: str) -> dict:
    """Ejecuta N_SEEDS simulaciones para una empresa con datos reales."""
    org_id = EMPRESAS[emp_key]
    sector = SECTORES[emp_key]
    
    print(f"\n  Empresa {emp_key} [{sector}]...", end='', flush=True)
    
    centros = obtener_centros_org(org_id)
    if not centros:
        print(" Sin centros")
        return None
    
    cc_afectado = max(centros, key=lambda x: x.get('carga_base', 0.5))
    cc_afectado_id = cc_afectado['id']
    carga_base_original = cc_afectado.get('carga_base', 0.5)
    carga_base_nueva = carga_base_original * FACTOR_DETERIORO
    
    print(f" CC: {cc_afectado['nombre'][:10]} ({carga_base_original:.2f}→{carga_base_nueva:.2f})", end='', flush=True)
    
    ratios_seeds = []
    
    for seed in range(N_SEEDS):
        df_seed = simular_con_deterioro(org_id, cc_afectado_id, carga_base_nueva, seed)
        metricas = calcular_ratio_seed(df_seed)
        metricas['seed'] = seed
        ratios_seeds.append(metricas)
        
        if (seed + 1) % 5 == 0:
            print(f" {seed+1}", end='', flush=True)
    
    print(" ✓")
    
    df_r = pd.DataFrame(ratios_seeds)
    
    t_stat, p_valor = stats.ttest_1samp(df_r['ratio_dilusion'], popmean=1.0)
    
    n_cc_detecta = (df_r['mes_alerta_cc'] <= N_MESES).sum()
    n_org_detecta = (df_r['mes_alerta_org'] <= N_MESES).sum()
    
    return {
        'empresa': emp_key,
        'sector': sector,
        'cc_afectado': cc_afectado['nombre'],
        'carga_base_original': carga_base_original,
        'carga_base_nueva': carga_base_nueva,
        'ratio_media': round(df_r['ratio_dilusion'].mean(), 4),
        'ratio_std': round(df_r['ratio_dilusion'].std(), 4),
        'ratio_p25': round(df_r['ratio_dilusion'].quantile(0.25), 4),
        'ratio_p75': round(df_r['ratio_dilusion'].quantile(0.75), 4),
        'pct_absorcion_media': round(df_r['pct_absorcion'].mean(), 2),
        'ventana_media': round(df_r['ventana_meses'].mean(), 2),
        'detecta_cc': n_cc_detecta,
        'detecta_org': n_org_detecta
    }


def main():
    print("=" * 72)
    print("RATIO DE DILUCIÓN DYNOR — VERSIÓN CORREGIDA")
    print(f"Usando base de datos: {DB_PATH}")
    print(f"N_SEEDS={N_SEEDS} | N_MESES={N_MESES}")
    print("=" * 72)
    
    resultados = []
    for emp_key in EMPRESAS:
        res = ejecutar_empresa(emp_key)
        if res:
            resultados.append(res)
    
    if not resultados:
        print("\nNo se obtuvieron resultados")
        return
    
    df_res = pd.DataFrame(resultados)
    df_res.to_csv('dynor_ratio_dilusion_corregido_v2.csv', index=False)
    
    print("\n" + "=" * 72)
    print("RESULTADOS")
    print("=" * 72)
    print(df_res[['empresa', 'sector', 'cc_afectado', 'carga_base_original', 'carga_base_nueva', 
                  'ratio_media', 'pct_absorcion_media', 'detecta_cc', 'detecta_org']].to_string(index=False))
    
    ratio_global = df_res['ratio_media'].mean()
    print(f"\nRatio medio global: {ratio_global:.3f}×")
    
    print("\n" + "=" * 72)
    print("ARCHIVO GENERADO: dynor_ratio_dilusion_corregido_v2.csv")
    print("=" * 72)


if __name__ == '__main__':
    main()