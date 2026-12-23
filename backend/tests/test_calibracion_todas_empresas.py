"""
TEST DE CALIBRACIÓN - TODAS LAS EMPRESAS
Genera pesos personalizados para cada organización y guarda trazabilidad.

Objetivo:
    1. Calcular pesos IEP personalizados para empresas A, B, C, D, E
    2. Generar reporte comparativo
    3. Guardar trazabilidad en CSV

Metodología:
    - Usa datos CEAL-SM reales de cada organización
    - Calcula pesos locales (varianza, sin GHQ-12)
    - Combina con ML nacional según tasa de respuesta
    - Normaliza a suma = 2.815
"""

import sys
import os
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

import sqlite3
import pandas as pd
import numpy as np
from datetime import datetime
import json

from app.core.abm.ml_inference import get_pesos_iep
from app.core.abm.pesos_personalizacion import personalizar_pesos

DB_PATH = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 'voxmi.db')

# ============================================================
# DEFINICIÓN DE EMPRESAS
# ============================================================

EMPRESAS = {
    "A": "aadc8505-fa4a-4749-aa9a-4406817cb670",
    "B": "bfe7e03e-0092-4d31-abcd-bfe69ad8f947",
    "C": "31661ac5-48f2-4672-a38c-3229e4fc8a9d",
    "D": "0cc27751-4678-4a20-a708-26805978c6bb",
    "E": "f38c2952-b6cb-4de9-8202-525014414a76"
}

DIMENSIONES_IEP = ['TV', 'VU', 'RC', 'EM', 'CJ', 'CT', 'QL']

print("=" * 80)
print("TEST DE CALIBRACIÓN - TODAS LAS EMPRESAS")
print("=" * 80)
print(f"Fecha: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
print("=" * 80)

# ============================================================
# 1. CARGAR PESOS ML NACIONALES
# ============================================================

print("\n1. CARGANDO PESOS ML NACIONALES...")
pesos_ml = get_pesos_iep()
print("  Pesos ML (config_ml.json):")
for dim, peso in pesos_ml.items():
    print(f"    {dim}: {peso:.4f}")

# ============================================================
# 2. CALIBRAR CADA EMPRESA
# ============================================================

print("\n2. CALIBRANDO CADA EMPRESA...")
print("-" * 60)

resultados = []
conn = sqlite3.connect(DB_PATH)

for nombre, org_id in EMPRESAS.items():
    print(f"\n  Empresa {nombre} ({org_id[:8]}...)")
    
    # 2.1 Obtener dotación
    cursor = conn.cursor()
    cursor.execute('''
        SELECT SUM(cc.dotacion) as total_dotacion
        FROM centro_costo cc
        WHERE cc.organizacion_id = ?
    ''', (org_id,))
    row = cursor.fetchone()
    dotacion = row[0] if row[0] is not None else 0
    
    # 2.2 Obtener respuestas CEAL
    query = '''
        SELECT 
            r.ct_puntaje as CT,
            r.em_puntaje as EM,
            r.dp_puntaje as DP,
            r.rc_puntaje as RC,
            r.cr_puntaje as CR,
            r.ql_puntaje as QL,
            r.cm_puntaje as CM,
            r.it_puntaje as IT,
            r.tv_puntaje as TV,
            r.cj_puntaje as CJ,
            r.vu_puntaje as VU,
            r.va_puntaje as VA
        FROM ceal_sm_respuesta r
        JOIN ceal_sm_aplicacion a ON a.id = r.aplicacion_id
        WHERE a.organizacion_id = ?
    '''
    df = pd.read_sql_query(query, conn, params=(org_id,))
    n_respuestas = len(df)
    
    # 2.3 Calcular tasa de respuesta
    tasa = n_respuestas / dotacion if dotacion > 0 else 0
    
    print(f"    Dotación: {dotacion}")
    print(f"    Respuestas: {n_respuestas}")
    print(f"    Tasa: {tasa:.1%}")
    
    # 2.4 Personalizar pesos
    if n_respuestas > 0:
        try:
            resultado = personalizar_pesos(
                df_ceal=df,
                pesos_base=pesos_ml,
                n_respuestas=n_respuestas,
                dotacion=dotacion
            )
            
            # Guardar resultados
            resultados.append({
                'empresa': nombre,
                'org_id': org_id,
                'n_respuestas': n_respuestas,
                'dotacion': dotacion,
                'tasa_respuesta': tasa,
                'beta': resultado.beta,
                'nivel_confianza': resultado.nivel_confianza,
                'metodo_local': resultado.metodo_local,
                'pesos_finales': resultado.pesos_finales,
                'pesos_locales': resultado.pesos_locales
            })
            
            print(f"    Beta: {resultado.beta:.3f}")
            print(f"    Confianza: {resultado.nivel_confianza}")
            print(f"    Método: {resultado.metodo_local}")
            print(f"    Pesos finales:")
            for dim in DIMENSIONES_IEP:
                peso = resultado.pesos_finales.get(dim, 0)
                print(f"      {dim}: {peso:.4f}")
                
        except Exception as e:
            print(f"    ❌ Error: {e}")
            resultados.append({
                'empresa': nombre,
                'org_id': org_id,
                'n_respuestas': n_respuestas,
                'dotacion': dotacion,
                'tasa_respuesta': tasa,
                'error': str(e)
            })
    else:
        print(f"    ⚠️ Sin respuestas CEAL - usando ML nacional")
        resultados.append({
            'empresa': nombre,
            'org_id': org_id,
            'n_respuestas': 0,
            'dotacion': dotacion,
            'tasa_respuesta': 0,
            'beta': 1.0,
            'nivel_confianza': 'SIN_DATOS',
            'metodo_local': 'N/A',
            'pesos_finales': pesos_ml.copy(),
            'sin_datos': True
        })

conn.close()

# ============================================================
# 3. GENERAR REPORTE COMPARATIVO
# ============================================================

print("\n" + "=" * 80)
print("3. REPORTE COMPARATIVO")
print("=" * 80)

# Crear DataFrame con resumen
summary_data = []
for r in resultados:
    if 'error' in r:
        summary_data.append({
            'Empresa': r['empresa'],
            'Org_ID': r['org_id'][:8],
            'Respuestas': r['n_respuestas'],
            'Dotacion': r['dotacion'],
            'Tasa': f"{r['tasa_respuesta']:.1%}",
            'Beta': 'ERROR',
            'Confianza': 'ERROR',
            'Metodo': 'ERROR'
        })
    else:
        summary_data.append({
            'Empresa': r['empresa'],
            'Org_ID': r['org_id'][:8],
            'Respuestas': r['n_respuestas'],
            'Dotacion': r['dotacion'],
            'Tasa': f"{r['tasa_respuesta']:.1%}",
            'Beta': f"{r.get('beta', 0):.3f}",
            'Confianza': r.get('nivel_confianza', 'N/A'),
            'Metodo': r.get('metodo_local', 'N/A')
        })

df_summary = pd.DataFrame(summary_data)
print("\nRESUMEN:")
print(df_summary.to_string(index=False))

# ============================================================
# 4. MATRIZ DE PESOS PERSONALIZADOS
# ============================================================

print("\n" + "=" * 80)
print("4. MATRIZ DE PESOS PERSONALIZADOS")
print("=" * 80)

# Crear DataFrame con pesos por dimensión
pesos_data = []
for r in resultados:
    if 'error' not in r and 'pesos_finales' in r:
        row = {'Empresa': r['empresa']}
        for dim in DIMENSIONES_IEP:
            row[dim] = r['pesos_finales'].get(dim, 0)
        pesos_data.append(row)

if pesos_data:
    df_pesos = pd.DataFrame(pesos_data)
    print("\nPESOS POR EMPRESA:")
    print(df_pesos.to_string(index=False))
    
    # Calcular diferencias vs ML
    print("\nDIFERENCIA VS ML NACIONAL:")
    diff_data = []
    for r in resultados:
        if 'error' not in r and 'pesos_finales' in r:
            row = {'Empresa': r['empresa']}
            for dim in DIMENSIONES_IEP:
                peso_final = r['pesos_finales'].get(dim, 0)
                peso_ml = pesos_ml.get(dim, 0)
                row[dim] = peso_final - peso_ml
            diff_data.append(row)
    
    if diff_data:
        df_diff = pd.DataFrame(diff_data)
        print(df_diff.to_string(index=False))

# ============================================================
# 5. GUARDAR TRAZABILIDAD
# ============================================================

print("\n" + "=" * 80)
print("5. GUARDANDO TRAZABILIDAD")
print("=" * 80)

# Crear directorio si no existe
output_dir = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 'output')
os.makedirs(output_dir, exist_ok=True)

timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')

# Guardar resumen
summary_file = os.path.join(output_dir, f'calibracion_resumen_{timestamp}.csv')
df_summary.to_csv(summary_file, index=False)
print(f"  Resumen guardado: {summary_file}")

# Guardar matriz de pesos
if pesos_data:
    pesos_file = os.path.join(output_dir, f'calibracion_pesos_{timestamp}.csv')
    df_pesos.to_csv(pesos_file, index=False)
    print(f"  Matriz de pesos guardada: {pesos_file}")

# Guardar diferencias
if diff_data:
    diff_file = os.path.join(output_dir, f'calibracion_diferencias_{timestamp}.csv')
    df_diff.to_csv(diff_file, index=False)
    print(f"  Diferencias guardadas: {diff_file}")

# Guardar JSON con todos los resultados
json_file = os.path.join(output_dir, f'calibracion_completa_{timestamp}.json')
json_data = {
    'fecha': datetime.now().isoformat(),
    'pesos_ml': pesos_ml,
    'empresas': []
}
for r in resultados:
    if 'error' not in r:
        json_data['empresas'].append({
            'empresa': r['empresa'],
            'org_id': r['org_id'],
            'n_respuestas': r['n_respuestas'],
            'dotacion': r['dotacion'],
            'tasa_respuesta': r['tasa_respuesta'],
            'beta': r.get('beta', 0),
            'nivel_confianza': r.get('nivel_confianza', 'N/A'),
            'pesos_finales': r.get('pesos_finales', {}),
            'pesos_locales': r.get('pesos_locales', {})
        })

with open(json_file, 'w', encoding='utf-8') as f:
    json.dump(json_data, f, indent=2, ensure_ascii=False)
print(f"  JSON completo guardado: {json_file}")

# ============================================================
# 6. RESUMEN FINAL
# ============================================================

print("\n" + "=" * 80)
print("6. RESUMEN FINAL")
print("=" * 80)

print("\n✅ Empresas procesadas:")
for r in resultados:
    if 'error' in r:
        print(f"  ❌ {r['empresa']}: {r['error']}")
    elif r.get('sin_datos', False):
        print(f"  ⚠️ {r['empresa']}: Sin datos CEAL (usando ML nacional)")
    else:
        beta = r.get('beta', 0)
        print(f"  ✅ {r['empresa']}: {r['n_respuestas']} respuestas, β={beta:.3f}, {r.get('nivel_confianza', 'N/A')}")

print("\n📁 Archivos generados:")
print(f"  - {summary_file}")
if pesos_data:
    print(f"  - {pesos_file}")
if diff_data:
    print(f"  - {diff_file}")
print(f"  - {json_file}")

print("\n" + "=" * 80)
print("TEST COMPLETADO")
print("=" * 80)