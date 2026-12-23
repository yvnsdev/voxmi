"""
E2 - VALIDACIÓN PREDICTIVA CON EMPRESAS REALES
Protocolo TRL4 - Mayo 2026
VERSIÓN CORREGIDA - Usa calcular_iep() en lugar de agente.iep

Valida que el modelo predictivo detecte deterioro en empresas reales:
- Empresa C: Baseline (riesgo bajo)
- Empresa A: Caso deteriorado (riesgo alto)
- Empresas B, D, E: Evaluación individual
"""

import sys
import os
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

import numpy as np
import pandas as pd
from app.core.abm.swarm.engine import SimulationEngine
from app.core.abm.swarm.trabajador_adapter import TrabajadorAdapter
from app.core.abm.voxmi_ml_abm import AgenteTrabajador, calcular_iep

# ============================================================
# CONSTANTES
# ============================================================

N_SEEDS = 10                    # seeds por empresa
N_MESES = 24
UMBRAL_IEP_VA = 2.371

EMPRESAS = {
    "A": "aadc8505-fa4a-4749-aa9a-4406817cb670",
    "B": "bfe7e03e-0092-4d31-abcd-bfe69ad8f947",
    "C": "31661ac5-48f2-4672-a38c-3229e4fc8a9d",
    "D": "0cc27751-4678-4a20-a708-26805978c6bb",
    "E": "f38c2952-b6cb-4de9-8202-525014414a76"
}


# ============================================================
# FUNCIONES PRINCIPALES
# ============================================================

def ejecutar_simulacion_empresa(org_id, seed):
    """Ejecuta simulación para una empresa real"""
    np.random.seed(seed)
    
    adapter = TrabajadorAdapter()
    engine = SimulationEngine(adapter)
    engine.inicializar(org_id=org_id, seed=seed)
    
    registros = []
    for mes in range(1, N_MESES + 1):
        engine.tick()
        
        # IEP por centro - CALCULADO con calcular_iep()
        agentes_por_centro = {}
        for agente in engine.agentes:
            centro_id = agente.centro_id
            
            # [CORRECCIÓN] Calcular IEP usando la función
            if agente.dims_reales:
                try:
                    iep = calcular_iep(agente.dims_reales)
                except Exception as e:
                    print(f"   ⚠️ Error calculando IEP para agente {agente.id}: {e}")
                    iep = 0.0
            else:
                iep = 0.0
            
            if centro_id not in agentes_por_centro:
                agentes_por_centro[centro_id] = []
            agentes_por_centro[centro_id].append(iep)
        
        for centro_id, ieps in agentes_por_centro.items():
            registros.append({
                'mes': mes,
                'centro_id': centro_id,
                'iep_cc': np.mean(ieps),
                'seed': seed,
                'org_id': org_id
            })
    
    return pd.DataFrame(registros)


def mes_primera_alerta(serie_iep):
    """
    Primer mes donde IEP supera el umbral.
    Si supera en el mes 1, se ignora (busca el siguiente mes).
    """
    superados = serie_iep[serie_iep >= UMBRAL_IEP_VA].index.tolist()
    superados_filtrados = [m for m in superados if m > 1]
    
    if superados_filtrados:
        return int(superados_filtrados[0])
    elif superados and 1 in superados:
        return N_MESES + 1
    else:
        return N_MESES + 1


def analizar_empresa(org_id, nombre):
    """Analiza una empresa y retorna métricas"""
    print(f"\n  Analizando {nombre}...", end='', flush=True)
    
    resultados_por_seed = []
    
    for seed in range(N_SEEDS):
        df = ejecutar_simulacion_empresa(org_id, seed)
        
        if df.empty:
            print(f"\n   ⚠️ Seed {seed}: sin datos para {nombre}")
            continue
        
        # Calcular IEP org por mes
        df_org = df.groupby('mes')['iep_cc'].mean().reset_index()
        serie_org = df_org.set_index('mes')['iep_cc']
        mes_alerta_org = mes_primera_alerta(serie_org)
        
        # Calcular por centro
        alertas_cc = []
        for centro_id in df['centro_id'].unique():
            serie_cc = df[df['centro_id'] == centro_id].set_index('mes')['iep_cc']
            mes_alerta_cc = mes_primera_alerta(serie_cc)
            if mes_alerta_cc <= N_MESES:
                alertas_cc.append({
                    'centro_id': centro_id,
                    'mes_alerta': mes_alerta_cc,
                    'iep_max': serie_cc.max()
                })
        
        if alertas_cc:
            mejor_cc = min(alertas_cc, key=lambda x: x['mes_alerta'])
            ventana = mes_alerta_org - mejor_cc['mes_alerta'] if mes_alerta_org <= N_MESES else 0
        else:
            mejor_cc = {'centro_id': None, 'mes_alerta': N_MESES + 1, 'iep_max': 0}
            ventana = 0
        
        resultados_por_seed.append({
            'seed': seed,
            'mes_alerta_org': mes_alerta_org,
            'cc_critico': mejor_cc['centro_id'],
            'mes_alerta_cc': mejor_cc['mes_alerta'],
            'ventana': ventana,
            'iep_max_cc': mejor_cc['iep_max'],
            'hubo_alerta': mes_alerta_org <= N_MESES
        })
    
    print(" ✓")
    
    if not resultados_por_seed:
        return {
            'empresa': nombre,
            'org_id': org_id,
            'n_seeds': 0,
            'tasa_deteccion_org': 0.0,
            'ventana_media': 0.0,
            'cc_critico_mas_frecuente': None,
            'iep_max_promedio': 0.0,
            'mes_alerta_org_promedio': 0.0,
            'error': 'Sin datos'
        }, pd.DataFrame()
    
    df_res = pd.DataFrame(resultados_por_seed)
    seeds_con_alerta = df_res[df_res['hubo_alerta']]
    
    return {
        'empresa': nombre,
        'org_id': org_id,
        'n_seeds': len(resultados_por_seed),
        'tasa_deteccion_org': len(seeds_con_alerta) / len(resultados_por_seed) if len(resultados_por_seed) > 0 else 0,
        'ventana_media': seeds_con_alerta['ventana'].mean() if len(seeds_con_alerta) > 0 else 0,
        'cc_critico_mas_frecuente': df_res['cc_critico'].mode().iloc[0] if len(df_res['cc_critico'].mode()) > 0 else None,
        'iep_max_promedio': df_res['iep_max_cc'].mean(),
        'mes_alerta_org_promedio': df_res['mes_alerta_org'].mean()
    }, df_res


# ============================================================
# REPORTE
# ============================================================

def imprimir_reporte(resultados):
    print("\n" + "=" * 80)
    print("E2 - VALIDACIÓN PREDICTIVA CON EMPRESAS REALES")
    print(f"N_SEEDS={N_SEEDS} | N_MESES={N_MESES} | Umbral IEP={UMBRAL_IEP_VA}")
    print("=" * 80)
    
    print(f"\n{'Empresa':<12} {'Detección':>10} {'Ventana':>10} {'CC crítico':<20} {'IEP max':>10} {'Alerta (mes)':>12}")
    print("-" * 80)
    
    for r in resultados:
        if 'error' in r:
            print(f"{r['empresa']:<12} {'ERROR':>10} {'-':>10} {'-':<20} {'-':>10} {'-':>12}")
            continue
            
        deteccion = f"{r['tasa_deteccion_org']:.0%}"
        ventana = f"{r['ventana_media']:.1f} m" if r['ventana_media'] > 0 else "sin alerta"
        cc = r['cc_critico_mas_frecuente'] or "N/A"
        if cc and len(cc) > 18:
            cc = cc[:15] + "..."
        iep_max = f"{r['iep_max_promedio']:.2f}"
        alerta_mes = f"{r['mes_alerta_org_promedio']:.1f}"
        
        print(f"{r['empresa']:<12} {deteccion:>10} {ventana:>10} {cc:<20} {iep_max:>10} {alerta_mes:>12}")
    
    print("-" * 80)
    
    # Análisis de hipótesis
    emp_c = next((r for r in resultados if r.get('empresa') == 'C' and 'error' not in r), None)
    emp_a = next((r for r in resultados if r.get('empresa') == 'A' and 'error' not in r), None)
    
    if emp_a and emp_c:
        print(f"\n📊 VALIDACIÓN DE HIPÓTESIS:")
        print(f"   Empresa C (baseline): Riesgo bajo esperado → Detección: {emp_c['tasa_deteccion_org']:.0%}")
        print(f"   Empresa A (deterioro): Riesgo alto esperado → Detección: {emp_a['tasa_deteccion_org']:.0%}")
        
        if emp_a['ventana_media'] > 0:
            print(f"\n   📈 Ventana de detección en Empresa A: {emp_a['ventana_media']:.1f} meses")
            print(f"      (El CC crítico detecta deterioro antes que el promedio organizacional)")
        else:
            print(f"\n   ⚠️ No se detectó ventana de anticipación en Empresa A")
    
    print("\n📁 Archivos generados: e2_resultados_empresas_corregido.csv")


# ============================================================
# MAIN
# ============================================================

def main():
    print("=" * 80)
    print("EXPERIMENTO E2 - VALIDACIÓN CON EMPRESAS REALES")
    print("=" * 80)
    
    resultados = []
    todos_dfs = []
    
    for nombre, org_id in EMPRESAS.items():
        metricas, df_res = analizar_empresa(org_id, nombre)
        resultados.append(metricas)
        if not df_res.empty:
            todos_dfs.append(df_res)
    
    # Guardar resultados
    if todos_dfs:
        df_final = pd.concat(todos_dfs, ignore_index=True)
        df_final.to_csv('e2_resultados_empresas_corregido.csv', index=False)
        print("\n✅ Resultados guardados en: e2_resultados_empresas_corregido.csv")
    else:
        print("\n⚠️ No se generaron datos para guardar")
    
    imprimir_reporte(resultados)
    
    return pd.DataFrame(resultados)


if __name__ == '__main__':
    df = main()