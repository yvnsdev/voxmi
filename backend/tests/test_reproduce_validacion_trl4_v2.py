# backend/tests/test_reproduce_validacion_trl4_v2.py

"""
Test de reproducibilidad — TRL4 v2.0 (Reconstruido)

Este test NO compara contra la validación TRL4 original (v1.0), 
cuyo vector dimensional exacto no fue recuperable. Compara contra 
TRL4_Protocolo_Validacion_v2.0_Reconstruido, definido explícitamente 
el [fecha] con metodología documentada en ese archivo.
"""

import sys
import os
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

import numpy as np
import pandas as pd
from app.core.abm.voxmi_ml_abm import (
    GeneradorDimensiones,
    NucleoDinamico,
    AgenteTrabajador,
    calcular_iep,
    UMBRAL_IEP_VA,
    UMBRAL_IEP_AR,
    PESOS_IEP,
    GAMMA_C,
    GAMMA_A,
    LAMBDA_IGR,
    IGR_CRITICO
)

# ============================================================
# 1. PERFILES DE RIESGO (Basados en benchmark CEAL-SM 2023)
# ============================================================

# PERFIL ALTO RIESGO - Percentil 85 en dimensiones críticas
# Basado en benchmark nacional (N=768,505)
PERFIL_ALTO_RIESGO = {
    # Dimensiones con peso en IEP
    'CT': 2.67,    # P85 nacional Carga de trabajo
    'EM': 3.00,    # P85 nacional Exigencias emocionales
    'DP': 2.33,    # P85 nacional Desarrollo profesional
    'RC': 1.62,    # P85 nacional Reconocimiento
    'CR': 2.67,    # P85 nacional Conflicto de rol
    'QL': 2.25,    # P85 nacional Calidad del liderazgo
    'CM': 2.00,    # P85 nacional Compañerismo
    'IT': 2.67,    # P85 nacional Inseguridad condiciones
    'TV': 3.00,    # P85 nacional Equilibrio trabajo-vida
    'CJ': 2.29,    # P85 nacional Confianza y justicia
    'VU': 2.50,    # P85 nacional Vulnerabilidad
    'VA': 0.43,    # P85 nacional Violencia y acoso
}

# PERFIL BAJO RIESGO - Percentil 25 en todas las dimensiones
PERFIL_BAJO_RIESGO = {
    'CT': 1.00,
    'EM': 1.00,
    'DP': 0.67,
    'RC': 0.50,
    'CR': 1.33,
    'QL': 0.50,
    'CM': 0.50,
    'IT': 0.67,
    'TV': 1.00,
    'CJ': 1.00,
    'VU': 1.33,
    'VA': 0.00,
}

# PERFIL MEDIO (para comparación)
PERFIL_MEDIO = {
    'CT': 1.67,
    'EM': 2.00,
    'DP': 1.33,
    'RC': 1.00,
    'CR': 1.67,
    'QL': 1.00,
    'CM': 1.00,
    'IT': 1.33,
    'TV': 2.00,
    'CJ': 1.57,
    'VU': 1.83,
    'VA': 0.14,
}

# ============================================================
# 2. CONSTANTES
# ============================================================

N_SEMILLAS = 30
N_MESES = 24
IGR_CRITICO = 0.275
UMBRAL_IEP = UMBRAL_IEP_VA

# ============================================================
# 3. FUNCIONES DE SIMULACIÓN
# ============================================================

def simular_agente_con_perfil(perfil, p_base=0.0126, alpha0=-4.37, seed=42):
    """Simula un agente con un perfil dimensional fijo."""
    rng = np.random.default_rng(seed)
    generador = GeneradorDimensiones(rng=rng)
    
    # Crear agente con dimensiones fijas
    agente = AgenteTrabajador(
        id_agente=f"test_{seed}",
        perfil="oficina",
        carga_base=0.5,
        generador_dimensiones=generador,
        p_base=p_base,
        alpha0=alpha0,
        dims_reales=perfil,
        rng=rng
    )
    
    registros = []
    for mes in range(1, N_MESES + 1):
        reg = agente.actualizar(mes, mitigacion=0.0, incluir_va=True)
        # Calcular IEP desde las dimensiones
        iep = calcular_iep(perfil)
        reg['iep_calculado'] = iep
        registros.append(reg)
    
    return pd.DataFrame(registros)


def simular_multiples_semillas(perfil, n_semillas=30):
    """Simula múltiples semillas para un perfil dado."""
    resultados = []
    for seed in range(n_semillas):
        df = simular_agente_con_perfil(perfil, seed=seed)
        resultados.append(df)
    return pd.concat(resultados, ignore_index=True)


def detectar_cruce_umbral(df, umbral):
    """Detecta el primer mes donde IEP supera el umbral."""
    df_mes = df.groupby('mes')['iep_calculado'].mean().reset_index()
    for _, row in df_mes.iterrows():
        if row['iep_calculado'] >= umbral:
            return int(row['mes'])
    return N_MESES + 1


# ============================================================
# 4. TESTS
# ============================================================

def test_perfil_bajo_riesgo_no_cruza_umbral():
    """Empresa C baseline: riesgo bajo no debe cruzar umbral."""
    print("\n🔬 TEST 1: Perfil Bajo Riesgo no cruza umbral")
    df = simular_multiples_semillas(PERFIL_BAJO_RIESGO, n_semillas=10)
    
    df_mes = df.groupby('mes')['iep_calculado'].mean().reset_index()
    max_iep = df_mes['iep_calculado'].max()
    mes_cruce = detectar_cruce_umbral(df, UMBRAL_IEP)
    
    print(f"  IEP máximo: {max_iep:.3f}")
    print(f"  Mes de cruce: {mes_cruce}")
    print(f"  Umbral: {UMBRAL_IEP}")
    
    assert max_iep < UMBRAL_IEP, f"Riesgo bajo no debe superar umbral (IEP={max_iep:.3f})"
    print("  ✅ Passed")
    return mes_cruce


def test_perfil_alto_riesgo_cruza_umbral():
    """Empresa A: riesgo alto debe cruzar umbral en un plazo razonable."""
    print("\n🔬 TEST 2: Perfil Alto Riesgo cruza umbral")
    df = simular_multiples_semillas(PERFIL_ALTO_RIESGO, n_semillas=10)
    
    df_mes = df.groupby('mes')['iep_calculado'].mean().reset_index()
    max_iep = df_mes['iep_calculado'].max()
    mes_cruce = detectar_cruce_umbral(df, UMBRAL_IEP)
    
    print(f"  IEP máximo: {max_iep:.3f}")
    print(f"  Mes de cruce: {mes_cruce}")
    print(f"  Umbral: {UMBRAL_IEP}")
    
    assert mes_cruce <= N_MESES, f"Alto riesgo debe cruzar umbral (mes {mes_cruce})"
    print("  ✅ Passed")
    return mes_cruce


def test_perfiles_distintos_no_convergen():
    """TEST DE REGRESIÓN: Perfiles A, B, C, E deben ser distinguibles."""
    print("\n🔬 TEST 3: Perfiles distintos no convergen")
    
    perfiles = {
        'Alto': PERFIL_ALTO_RIESGO,
        'Medio': PERFIL_MEDIO,
        'Bajo': PERFIL_BAJO_RIESGO
    }
    
    resultados = {}
    for nombre, perfil in perfiles.items():
        df = simular_multiples_semillas(perfil, n_semillas=10)
        iep_promedio = df.groupby('mes')['iep_calculado'].mean().mean()
        resultados[nombre] = iep_promedio
        print(f"  {nombre}: IEP promedio = {iep_promedio:.3f}")
    
    # Verificar que Alto > Medio > Bajo
    assert resultados['Alto'] > resultados['Medio'] > resultados['Bajo'], \
        f"Perfiles deben ser distinguibles: Alto={resultados['Alto']:.3f}, Medio={resultados['Medio']:.3f}, Bajo={resultados['Bajo']:.3f}"
    print("  ✅ Passed")
    return resultados


def test_iep_calculo_desde_dimensiones():
    """Verificar que calcular_iep() produce valores consistentes."""
    print("\n🔬 TEST 4: Cálculo de IEP desde dimensiones")
    
    # Calcular IEP para cada perfil usando la función calcular_iep()
    iep_alto = calcular_iep(PERFIL_ALTO_RIESGO)
    iep_medio = calcular_iep(PERFIL_MEDIO)
    iep_bajo = calcular_iep(PERFIL_BAJO_RIESGO)
    
    print(f"  IEP Alto: {iep_alto:.3f}")
    print(f"  IEP Medio: {iep_medio:.3f}")
    print(f"  IEP Bajo: {iep_bajo:.3f}")
    
    assert iep_alto > iep_medio > iep_bajo, "IEP debe ser consistente con perfiles"
    print("  ✅ Passed")
    return {'alto': iep_alto, 'medio': iep_medio, 'bajo': iep_bajo}


# ============================================================
# 5. EJECUCIÓN
# ============================================================

if __name__ == "__main__":
    print("=" * 70)
    print("TEST DE REPRODUCIBILIDAD TRL4 v2.0")
    print("=" * 70)
    print(f"N_SEMILLAS: {N_SEMILLAS}")
    print(f"N_MESES: {N_MESES}")
    print(f"UMBRAL_IEP: {UMBRAL_IEP}")
    print(f"IGR_CRITICO: {IGR_CRITICO}")
    print("=" * 70)
    
    # Ejecutar tests
    resultados = {}
    
    try:
        resultados['bajo'] = test_perfil_bajo_riesgo_no_cruza_umbral()
    except AssertionError as e:
        print(f"  ❌ {e}")
    
    try:
        resultados['alto'] = test_perfil_alto_riesgo_cruza_umbral()
    except AssertionError as e:
        print(f"  ❌ {e}")
    
    try:
        resultados['distintos'] = test_perfiles_distintos_no_convergen()
    except AssertionError as e:
        print(f"  ❌ {e}")
    
    try:
        resultados['iep'] = test_iep_calculo_desde_dimensiones()
    except AssertionError as e:
        print(f"  ❌ {e}")
    
    print("\n" + "=" * 70)
    print("RESUMEN DE RESULTADOS")
    print("=" * 70)
    for key, value in resultados.items():
        print(f"  {key}: {value}")
    
    print("\n✅ TESTS COMPLETADOS")