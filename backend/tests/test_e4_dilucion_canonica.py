# backend/tests/test_e4_dilucion_canonica.py
"""
Experimento E4 - Dilución con mecanismo canónico de voxmi_ml_abm.py
Usa SimuladorOrganizacion directamente (MT puro)
"""

import numpy as np
import pandas as pd
import sqlite3
from scipy import stats
from app.core.abm.voxmi_ml_abm import SimuladorOrganizacion
from app.core.abm.calibracion_auto import CalibradorAutomatico
from app.core.db import get_connection

# ============================================================
# CONFIGURACION
# ============================================================

N_SEEDS = 50
N_MESES = 24
UMBRAL_IEP_VA = 2.371

# Empresa C (IEP bajo) como base
org_c = '31661ac5-48f2-4672-a38c-3229e4fc8a9d'

# Obtener parametros calibrados
conn = get_connection()
calibrador = CalibradorAutomatico(conn)
cal = calibrador.calibrar_organizacion(org_c)
p_base = cal['p_base']
alpha0 = cal['alpha0']
conn.close()

print(f'Parametros Empresa C: p_base={p_base:.4f}, alpha0={alpha0:.4f}')

# Obtener centros de costo
conn = sqlite3.connect('voxmi.db')
cursor = conn.cursor()
cursor.execute('''
    SELECT id, nombre, perfil_puesto, carga_base, dotacion 
    FROM centro_costo 
    WHERE organizacion_id = ?
''', (org_c,))
centros_raw = cursor.fetchall()
conn.close()

centros = []
for r in centros_raw:
    centros.append({
        'id': r[0],
        'nombre': r[1],
        'perfil': r[2] if r[2] else 'oficina',
        'carga_base': r[3] if r[3] else 0.5,
        'dotacion': r[4] if r[4] else 30
    })

print('Centros de Empresa C:')
for c in centros:
    print(f'  {c["nombre"]}: carga_base={c["carga_base"]}, dotacion={c["dotacion"]}')


def simular_con_deterioro(centros_list, cc_afectado_idx, p_base_val, alpha0_val, seed_val):
    """Simula usando SimuladorOrganizacion (mecanismo canonico)"""
    np.random.seed(seed_val)
    
    # Copiar centros y modificar carga_base del afectado
    centros_mod = []
    for i, c in enumerate(centros_list):
        c_copy = dict(c)
        if i == cc_afectado_idx:
            # Deterioro: aumentar carga_base (modula IRC/IRA iniciales)
            nueva_carga = c['carga_base'] * 2.0
            c_copy['carga_base'] = min(nueva_carga, 0.95)
        centros_mod.append(c_copy)
    
    sim = SimuladorOrganizacion(nombre=f'exp_{seed_val}', sector='educacion', seed=seed_val)
    sim.definir_estructura(centros_mod)
    sim.inicializar(p_base=p_base_val, alpha0=alpha0_val)
    
    df = sim.simular(meses=N_MESES, verbose=False)
    
    # Agregar IEP por centro y por mes
    df_cc = df.groupby(['mes', 'centro_id'])['iep'].mean().reset_index()
    df_org = df.groupby('mes')['iep'].mean().reset_index().rename(columns={'iep': 'iep_org'})
    
    df_result = df_cc.merge(df_org, on='mes')
    df_result['es_afectado'] = df_result['centro_id'] == centros_mod[cc_afectado_idx]['id']
    
    return df_result


# ============================================================
# EJECUCION
# ============================================================

cc_afectado_idx = 0  # Docentes (carga_base mas alta)
cc_nombre = centros[cc_afectado_idx]['nombre']
cc_carga_orig = centros[cc_afectado_idx]['carga_base']
cc_carga_nueva = min(cc_carga_orig * 2.0, 0.95)

print(f'\nCC afectado: {cc_nombre} (carga_base {cc_carga_orig} -> {cc_carga_nueva:.2f})')

ratios = []
for seed in range(N_SEEDS):
    df = simular_con_deterioro(centros, cc_afectado_idx, p_base, alpha0, seed)
    
    # Baseline primeros 3 meses
    meses_baseline = [1, 2, 3]
    df_afectado = df[df['es_afectado']]
    iep_cc_base = df_afectado[df_afectado['mes'].isin(meses_baseline)]['iep'].mean()
    iep_org_base = df[df['mes'].isin(meses_baseline)]['iep_org'].mean()
    
    # Senal maxima
    iep_cc_max = df_afectado['iep'].max()
    iep_org_max = df['iep_org'].max()
    
    senal_cc = max(iep_cc_max - iep_cc_base, 0.01)
    senal_org = max(iep_org_max - iep_org_base, 0.01)
    
    ratio = senal_cc / senal_org
    ratios.append(ratio)
    
    if (seed + 1) % 10 == 0:
        print(f'  Progreso: {seed+1}/{N_SEEDS}')

print(f'\nRESULTADOS (N={N_SEEDS}):')
print(f'  RDE medio: {np.mean(ratios):.3f} +/- {np.std(ratios):.3f}')
print(f'  IC95%: [{np.mean(ratios)-1.96*np.std(ratios)/np.sqrt(N_SEEDS):.3f}, {np.mean(ratios)+1.96*np.std(ratios)/np.sqrt(N_SEEDS):.3f}]')

if np.mean(ratios) > 1.5:
    print('\n  ✅ RDE > 1.5 - El modelo muestra dilucion detectable')
elif np.mean(ratios) > 1.2:
    print('\n  ⚠️ RDE moderado - Dilucion presente pero limitada')
else:
    print('\n  ❌ RDE bajo - Poca o ninguna dilucion detectable')