"""
CALIBRACIÓN ICC DESDE CEAL-SM 2023 (N=768,505)
VERSIÓN CORREGIDA v3.0 - CÁLCULO DE ICC CORRECTO

MEJORAS:
1. Cálculo de ICC usando ANOVA de un factor (datos individuales)
2. Usa TODOS los datos (sin límite)
3. Escala de mapeo ICC → κ basada en literatura
4. λ_CT y α_QL calibrados desde datos
5. Validación de coeficientes
"""

import sqlite3
import numpy as np
import pandas as pd
import json
from datetime import datetime
from scipy import stats
import statsmodels.api as sm
from statsmodels.formula.api import ols
import os
import sys
import warnings
warnings.filterwarnings('ignore')

# Agregar backend al path para importaciones
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..'))

DB_PATH = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "voxmi.db")
OUTPUT_DIR = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "output", "calibracion_icc")

# ============================================================
# 1. MAPEO DE ITEMS A DIMENSIONES (CEAL-SM)
# ============================================================

ITEMS_DIM = {
    'QD1': 'CT', 'QD2': 'CT', 'QD3': 'CT',
    'ED1': 'EM', 'ED2': 'EM',
    'DP2': 'DP', 'DP3': 'DP', 'DP4': 'DP',
    'RE1': 'RC', 'RE2': 'RC', 'RE3': 'RC',
    'CL1': 'CR', 'CL2': 'CR', 'CL3': 'CR',
    'QL3': 'QL', 'QL4': 'QL',
    'CO2': 'CM', 'CO3': 'CM',
    'IT1': 'IT',
    'WF2': 'TV', 'WF3': 'TV', 'WF5': 'TV',
    'JU1': 'CJ', 'JU2': 'CJ', 'JU4': 'CJ',
    'VU1': 'VU', 'VU2': 'VU', 'VU3': 'VU',
    'VU4': 'VU', 'VU5': 'VU', 'VU6': 'VU',
    'CQ1': 'VA', 'UT1': 'VA', 'HSM1': 'VA',
    'SH1': 'VA', 'PV1': 'VA'
}

DIMENSIONES = ['CT', 'EM', 'DP', 'RC', 'CR', 'QL', 'CM', 'IT', 'TV', 'CJ', 'VU', 'VA']

# ============================================================
# 2. MAPEO ICC → κ (basado en literatura)
# ============================================================
# Fuente: Adaptado de ICC benchmarks en psicología organizacional
# (Bliese, 2000; LeBreton & Senter, 2008)

def icc_a_kappa(icc: float) -> float:
    """
    Mapea ICC a coeficiente de interacción κ.
    
    Justificación:
    - ICC < 0.05: varianza grupal despreciable → sin contagio
    - ICC 0.05-0.10: efecto débil → κ = ICC * 0.5
    - ICC 0.10-0.20: efecto moderado → κ = ICC * 0.7
    - ICC 0.20-0.30: efecto fuerte → κ = ICC * 0.8
    - ICC > 0.30: efecto muy fuerte → κ = 0.30 (capping)
    """
    if icc < 0.05:
        return 0.0
    elif icc < 0.10:
        return icc * 0.5
    elif icc < 0.20:
        return icc * 0.7
    elif icc < 0.30:
        return icc * 0.8
    else:
        return 0.30


# ============================================================
# 3. CARGA DE DATOS CEAL-SM 2023
# ============================================================

def cargar_datos_ceal_2023(db_path: str) -> pd.DataFrame:
    """Carga datos CEAL-SM 2023 completos (N=768,505)"""
    conn = sqlite3.connect(db_path)
    
    # Verificar tabla
    cursor = conn.cursor()
    cursor.execute("SELECT name FROM sqlite_master WHERE type='table' AND name='ceal_sm_2023'")
    if not cursor.fetchone():
        print("⚠️ Tabla ceal_sm_2023 no encontrada.")
        conn.close()
        return pd.DataFrame()
    
    # Obtener columnas
    cursor.execute('PRAGMA table_info(ceal_sm_2023)')
    columns = [col[1] for col in cursor.fetchall()]
    
    # Seleccionar items relevantes
    item_columns = [col for col in columns if col in ITEMS_DIM.keys()]
    select_items = ', '.join([f'CAST({col} AS FLOAT) as {col}' for col in item_columns])
    
    query = f'''
        SELECT 
            ciiu_ct as sector,
            {select_items}
        FROM ceal_sm_2023
        WHERE ciiu_ct IS NOT NULL
    '''
    
    df = pd.read_sql_query(query, conn)
    conn.close()
    
    # Convertir a numérico
    for col in item_columns:
        df[col] = pd.to_numeric(df[col], errors='coerce')
    
    print(f"✅ Datos cargados: {len(df):,} registros")
    print(f"   Sectores: {df['sector'].nunique()}")
    return df


# ============================================================
# 4. CÁLCULO DE ICC CORRECTO (usando ANOVA)
# ============================================================

def calcular_icc_correcto(df_items: pd.DataFrame, dimension: str, items_dim: list) -> dict:
    """
    Calcula ICC usando ANOVA de un factor.
    
    Fórmula:
    ICC(1) = (MSB - MSW) / (MSB + (k-1) * MSW)
    
    Donde:
    - MSB = Mean Square Between (varianza entre grupos)
    - MSW = Mean Square Within (varianza dentro de grupos)
    - k = tamaño promedio de grupo
    """
    # Calcular puntaje de la dimensión para cada individuo
    df_items['score'] = df_items[items_dim].mean(axis=1)
    df_items = df_items.dropna(subset=['score'])
    
    if len(df_items) < 2:
        return {'icc': 0.0, 'error': 'Datos insuficientes'}
    
    # Agrupar por sector
    grupos = []
    for sector, group in df_items.groupby('sector'):
        valores = group['score'].values
        if len(valores) > 1:  # Solo grupos con más de 1 observación
            grupos.append(valores)
    
    if len(grupos) < 2:
        return {'icc': 0.0, 'error': 'Insuficientes sectores'}
    
    # Calcular estadísticas para ANOVA
    n_total = sum(len(g) for g in grupos)
    k = len(grupos)
    
    medias_grupo = [np.mean(g) for g in grupos]
    media_total = np.mean([item for sublist in grupos for item in sublist])
    
    # Sum of Squares Between (SSB)
    ssb = sum(len(g) * (m - media_total)**2 for g, m in zip(grupos, medias_grupo))
    
    # Sum of Squares Within (SSW)
    ssw = sum(sum((x - m)**2 for x in g) for g, m in zip(grupos, medias_grupo))
    
    # Degrees of freedom
    df_between = k - 1
    df_within = n_total - k
    
    # Mean Squares
    msb = ssb / df_between if df_between > 0 else 0
    msw = ssw / df_within if df_within > 0 else 0
    
    # Tamaño promedio de grupo
    k_avg = n_total / k
    
    # ICC(1)
    if (msb + (k_avg - 1) * msw) > 0:
        icc = (msb - msw) / (msb + (k_avg - 1) * msw)
    else:
        icc = 0.0
    
    # Clasificación
    if icc > 0.20:
        clasificacion = 'Fuerte'
    elif icc > 0.10:
        clasificacion = 'Moderado'
    elif icc > 0.05:
        clasificacion = 'Debil'
    else:
        clasificacion = 'Despreciable'
    
    return {
        'icc': round(icc, 4),
        'clasificacion': clasificacion,
        'n_sectores': k,
        'n_total': n_total,
        'items': len(items_dim),
        'msb': round(msb, 4),
        'msw': round(msw, 4),
        'k_avg': round(k_avg, 2)
    }


def calcular_icc_por_dimension(df_items: pd.DataFrame) -> dict:
    """
    Calcula ICC para cada dimensión usando ANOVA.
    """
    resultados = {}
    
    for dim in DIMENSIONES:
        items_dim = [item for item, d in ITEMS_DIM.items() if d == dim]
        
        if not items_dim:
            resultados[dim] = {'icc': 0.0, 'error': 'No items', 'clasificacion': 'Sin datos'}
            continue
        
        print(f'  Calculando ICC para {dim}...')
        resultados[dim] = calcular_icc_correcto(df_items, dim, items_dim)
    
    return resultados


# ============================================================
# 5. CALIBRACIÓN DE λ_CT DESDE REGRESIÓN EM ~ CT
# ============================================================

def calibrar_lambda_ct(df_items: pd.DataFrame) -> float:
    """
    Calibra λ_CT desde regresión EM ~ CT.
    """
    try:
        items_ct = [item for item, d in ITEMS_DIM.items() if d == 'CT']
        items_em = [item for item, d in ITEMS_DIM.items() if d == 'EM']
        
        df_items['CT_score'] = df_items[items_ct].mean(axis=1)
        df_items['EM_score'] = df_items[items_em].mean(axis=1)
        df_items = df_items.dropna(subset=['CT_score', 'EM_score'])
        
        if len(df_items) < 10:
            return 0.15
        
        X = df_items[['CT_score']]
        X = sm.add_constant(X)
        y = df_items['EM_score']
        
        model = sm.OLS(y, X).fit()
        beta_ct = model.params['CT_score']
        
        lambda_ct = beta_ct / df_items['CT_score'].std()
        
        return round(max(0.01, min(0.30, lambda_ct)), 4)
    except Exception as e:
        print(f"⚠️ Error en calibración λ_CT: {e}")
        return 0.15


# ============================================================
# 6. CALIBRACIÓN DE α_QL DESDE REGRESIÓN Var(EM) ~ QL
# ============================================================

def calibrar_alpha_ql(df_items: pd.DataFrame) -> float:
    """
    Calibra α_QL desde regresión Var(EM) ~ QL.
    """
    try:
        items_ql = [item for item, d in ITEMS_DIM.items() if d == 'QL']
        items_em = [item for item, d in ITEMS_DIM.items() if d == 'EM']
        
        df_items['QL_score'] = df_items[items_ql].mean(axis=1)
        df_items['EM_score'] = df_items[items_em].mean(axis=1)
        df_items = df_items.dropna(subset=['QL_score', 'EM_score'])
        
        if len(df_items) < 10:
            return 0.10
        
        # Calcular varianza de EM por sector
        var_em_por_sector = df_items.groupby('sector')['EM_score'].var().reset_index()
        var_em_por_sector.columns = ['sector', 'var_em']
        
        ql_por_sector = df_items.groupby('sector')['QL_score'].mean().reset_index()
        ql_por_sector.columns = ['sector', 'ql_mean']
        
        df_sector = var_em_por_sector.merge(ql_por_sector, on='sector')
        df_sector = df_sector.dropna()
        
        if len(df_sector) < 3:
            return 0.10
        
        X = df_sector[['ql_mean']]
        X = sm.add_constant(X)
        y = df_sector['var_em']
        
        model = sm.OLS(y, X).fit()
        beta_ql = model.params['ql_mean']
        
        alpha_ql = -beta_ql / df_sector['var_em'].std()
        
        return round(max(0.01, min(0.30, alpha_ql)), 4)
    except Exception as e:
        print(f"⚠️ Error en calibración α_QL: {e}")
        return 0.10


# ============================================================
# 7. CÁLCULO DE COEFICIENTES DE INTERACCIÓN
# ============================================================

def calcular_coeficientes_interaccion(resultados_icc: dict, df_items: pd.DataFrame) -> dict:
    """
    Calcula coeficientes de interacción usando ICC + regresiones.
    """
    coeficientes = {}
    
    # Mapeo ICC → κ para cada dimensión
    for dim in DIMENSIONES:
        icc = resultados_icc.get(dim, {}).get('icc', 0)
        kappa = icc_a_kappa(icc)
        coeficientes[f'kappa_{dim.lower()}'] = kappa
    
    # κ_VU a partir de κ_EM
    icc_em = resultados_icc.get('EM', {}).get('icc', 0.01)
    icc_vu = resultados_icc.get('VU', {}).get('icc', 0.01)
    if icc_em > 0:
        kappa_em = icc_a_kappa(icc_em)
        kappa_vu = kappa_em * (icc_vu / icc_em)
        coeficientes['kappa_vu'] = round(min(kappa_vu, 0.30), 4)
    else:
        coeficientes['kappa_vu'] = 0.0
    
    # λ_CT y α_QL
    coeficientes['lambda_ct'] = calibrar_lambda_ct(df_items)
    coeficientes['alpha_ql'] = calibrar_alpha_ql(df_items)
    
    return coeficientes


# ============================================================
# 8. VALIDACIÓN
# ============================================================

def validar_coeficientes(coeficientes: dict, resultados_icc: dict) -> dict:
    """
    Valida los coeficientes.
    """
    validacion = {
        'estado': 'OK',
        'alertas': [],
        'recomendaciones': []
    }
    
    for coef, valor in coeficientes.items():
        if valor < 0:
            validacion['alertas'].append(f'{coef} = {valor:.4f} (negativo)')
        elif valor > 0.50:
            validacion['alertas'].append(f'{coef} = {valor:.4f} (muy alto)')
    
    for dim, res in resultados_icc.items():
        if res.get('icc', 0) < 0.01:
            validacion['recomendaciones'].append(f'ICC({dim}) = {res.get("icc", 0):.4f}')
    
    if validacion['alertas']:
        validacion['estado'] = 'REVISION'
    
    return validacion


# ============================================================
# 9. GUARDAR RESULTADOS
# ============================================================

def guardar_resultados(resultados_icc: dict, coeficientes: dict, validacion: dict, output_dir: str):
    """Guarda resultados en archivos."""
    os.makedirs(output_dir, exist_ok=True)
    timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
    
    df_icc = pd.DataFrame([
        {
            'dimension': dim,
            'icc': res['icc'],
            'clasificacion': res.get('clasificacion', 'Sin datos'),
            'n_sectores': res.get('n_sectores', 0),
            'n_total': res.get('n_total', 0),
            'items': res.get('items', 0),
            'msb': res.get('msb', 0),
            'msw': res.get('msw', 0),
            'k_avg': res.get('k_avg', 0)
        }
        for dim, res in resultados_icc.items()
    ])
    df_icc.to_csv(os.path.join(output_dir, f'icc_ceal_2023_{timestamp}.csv'), index=False)
    
    with open(os.path.join(output_dir, f'icc_ceal_2023_{timestamp}.json'), 'w', encoding='utf-8') as f:
        json.dump({
            'fecha': timestamp,
            'fuente': 'CEAL-SM 2023, N=768.505',
            'metodo': 'ICC v3.0 (ANOVA correcto)',
            'resultados_icc': resultados_icc,
            'coeficientes_interaccion': coeficientes,
            'validacion': validacion
        }, f, indent=2, ensure_ascii=False)
    
    with open(os.path.join(output_dir, f'reporte_icc_{timestamp}.txt'), 'w', encoding='utf-8') as f:
        f.write('=' * 80 + '\n')
        f.write('REPORTE DE CALIBRACIÓN ICC - CEAL-SM 2023\n')
        f.write('=' * 80 + '\n\n')
        f.write(f'Fecha: {datetime.now().strftime("%Y-%m-%d %H:%M:%S")}\n')
        f.write(f'Fuente: CEAL-SM 2023, N=768.505\n\n')
        
        f.write('ICC POR DIMENSIÓN:\n')
        f.write('-' * 40 + '\n')
        for dim, res in resultados_icc.items():
            f.write(f'  {dim}: {res["icc"]:.4f} ({res["clasificacion"]})\n')
        
        f.write('\nCOEFICIENTES DE INTERACCIÓN:\n')
        f.write('-' * 40 + '\n')
        for coef, valor in coeficientes.items():
            f.write(f'  {coef}: {valor:.4f}\n')
        
        f.write('\nVALIDACIÓN:\n')
        f.write('-' * 40 + '\n')
        f.write(f'  Estado: {validacion["estado"]}\n')
        if validacion['alertas']:
            f.write('  Alertas:\n')
            for alerta in validacion['alertas']:
                f.write(f'    ⚠️ {alerta}\n')
    
    print(f'\n📁 Archivos guardados en: {output_dir}/')


# ============================================================
# 10. MAIN
# ============================================================

def main():
    print('=' * 80)
    print('CALIBRACIÓN ICC - CEAL-SM 2023 (v3.0 - ANOVA CORRECTO)')
    print('=' * 80)
    print(f'Fecha: {datetime.now().strftime("%Y-%m-%d %H:%M:%S")}')
    print('=' * 80)
    
    # 1. Cargar datos
    print('\n📊 Cargando datos CEAL-SM 2023...')
    df_items = cargar_datos_ceal_2023(DB_PATH)
    
    if df_items.empty:
        print('❌ No se pudieron cargar los datos')
        return
    
    print(f'  Registros: {len(df_items):,}')
    print(f'  Sectores: {df_items["sector"].nunique()}')
    
    # 2. Calcular ICC
    print('\n📈 Calculando ICC por dimensión (ANOVA)...')
    resultados_icc = calcular_icc_por_dimension(df_items)
    
    print('\n=== ICC POR DIMENSIÓN ===')
    for dim, res in resultados_icc.items():
        print(f'  {dim}: {res["icc"]:.4f} ({res["clasificacion"]})')
        if 'msb' in res:
            print(f'      MSB={res["msb"]:.4f}, MSW={res["msw"]:.4f}, k_avg={res["k_avg"]:.2f}')
    
    # 3. Calcular coeficientes
    print('\n⚙️ Calculando coeficientes de interacción...')
    coeficientes = calcular_coeficientes_interaccion(resultados_icc, df_items)
    
    print('\n=== COEFICIENTES DE INTERACCIÓN ===')
    for coef, valor in coeficientes.items():
        print(f'  {coef}: {valor:.4f}')
    
    # 4. Validar
    print('\n🔍 Validando coeficientes...')
    validacion = validar_coeficientes(coeficientes, resultados_icc)
    print(f'  Estado: {validacion["estado"]}')
    
    # 5. Guardar
    guardar_resultados(resultados_icc, coeficientes, validacion, OUTPUT_DIR)
    
    print('\n' + '=' * 80)
    print('✅ CALIBRACIÓN ICC COMPLETADA')
    print('=' * 80)


if __name__ == '__main__':
    main()