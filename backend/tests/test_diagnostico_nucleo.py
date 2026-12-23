# backend/tests/test_diagnostico_nucleo.py
"""
Script de diagnóstico para NucleoDinamico.
Ejecuta 4 pasos consecutivos con un vector de dimensiones fijo
e imprime IRC, IRA, IEP en cada paso.

Para ejecutar:
    cd backend
    python tests/test_diagnostico_nucleo.py

Objetivo: Diagnosticar la Anomalía B (IEP constante en el tiempo)
"""

import sys
import os
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

import numpy as np
from app.core.abm.voxmi_ml_abm import NucleoDinamico, MLParameters


def diagnosticar_nucleo():
    print("=== DIAGNÓSTICO DE NUCLEODINAMICO ===")
    print("")
    print("Objetivo: Determinar por qué el IEP no varía en el tiempo")
    print("")
    
    # 1. Crear parámetros ML estándar (basados en D01 - Salud)
    params = MLParameters(
        version="1.0",
        gamma_c=0.12,
        gamma_a=0.20,
        lambda_igr=0.65,
        pesos_iep={
            'TV': 1.375, 'VU': 0.571, 'RC': 0.409,
            'EM': 0.315, 'CJ': 0.083, 'CT': 0.050, 'QL': 0.012
        },
        p_base=0.0145,
        alpha0=-4.219
    )
    
    # 2. Crear NucleoDinamico con semilla fija (para reproducibilidad)
    rng = np.random.default_rng(101)
    nucleo = NucleoDinamico(params, rng)
    
    # 3. Vector de dimensiones fijo (usar valores de ejemplo de EM, CT, etc.)
    dims = {
        'CT': 0.50, 'EM': 0.70, 'DP': 0.30, 'RC': 0.80,
        'CR': 0.40, 'QL': 0.60, 'CM': 0.50, 'IT': 0.40,
        'TV': 0.60, 'CJ': 0.70, 'VU': 0.50, 'VA': 0.20
    }
    
    print("Vector de dimensiones fijo (escala 0-1):")
    for k, v in dims.items():
        print(f"  {k}: {v:.2f}")
    print("")
    
    print("EVOLUCIÓN PASO A PASO (4 meses consecutivos):")
    print("-" * 60)
    print(f"{'Mes':<6} {'IRC':<12} {'IRA':<12} {'IEP':<12} {'ΔIEP':<12}")
    print("-" * 60)
    
    iep_anterior = None
    irc_anterior = None
    ira_anterior = None
    
    for mes in range(1, 5):
        # Ejecutar un paso con las mismas dimensiones
        resultado = nucleo.step(dims)
        
        irc = resultado.get('irc', 0.0)
        ira = resultado.get('ira', 0.0)
        iep = resultado.get('iep', 0.0)
        
        var_iep = 0.0
        var_irc = 0.0
        var_ira = 0.0
        
        if iep_anterior is not None:
            var_iep = iep - iep_anterior
            var_irc = irc - irc_anterior
            var_ira = ira - ira_anterior
        
        print(f"{mes:<6} {irc:<12.6f} {ira:<12.6f} {iep:<12.6f} {var_iep:<12.6f}")
        
        iep_anterior = iep
        irc_anterior = irc
        ira_anterior = ira
    
    print("-" * 60)
    
    # ==========================================================================
    # INTERPRETACIÓN AUTOMÁTICA
    # ==========================================================================
    print("")
    print("=== INTERPRETACIÓN AUTOMÁTICA ===")
    print("")
    
    # Calcular variación total
    variacion_total_iep = abs(iep - dims.get('iep_initial', 0.0)) if 'iep_initial' in dims else abs(iep - 1.0)
    variacion_max_iep = max([abs(resultado.get('iep', 0.0) - 0.0)])
    
    # Diagnóstico
    diagnostico = []
    
    # H1: Inicialización en estado estacionario
    if irc == 0.0 and ira == 0.0:
        diagnostico.append("🔴 H1 CONFIRMADA: IRC e IRA inicializados en 0.0")
        diagnostico.append("   → El sistema parte de cero y no evoluciona.")
        diagnostico.append("   → Buscar en __init__ de NucleoDinamico o en inicializar_agente()")
    elif irc == irc_anterior and ira == ira_anterior and iep == iep_anterior:
        diagnostico.append("🔴 H1 CONFIRMADA: Valores constantes desde el primer paso")
        diagnostico.append("   → El sistema se inicializa directamente en el estado estacionario.")
        diagnostico.append("   → Buscar asignación directa de irc/ira en __init__")
    else:
        diagnostico.append("✅ H1 DESCARTADA: Hay evolución en los valores")
    
    # H2: Ausencia de ruido estocástico
    variacion_irc = abs(irc - irc_anterior) if irc_anterior is not None else 0
    if variacion_irc < 1e-9 and irc > 0:
        diagnostico.append("🔴 H2 CONFIRMADA: Sin variación estocástica (IRC sin ruido)")
        diagnostico.append("   → Buscar si step() usa rng.normal() o np.random")
        diagnostico.append("   → Verificar coeficiente sigma_ira y sigma_irc")
    else:
        diagnostico.append("✅ H2 DESCARTADA: Hay variación en los valores")
    
    # H3: Ausencia de forzamiento externo
    if iep == iep_anterior and iep > 0:
        diagnostico.append("🔴 H3 CONFIRMADA: Sin forzamiento externo (IEP constante)")
        diagnostico.append("   → Buscar si el vector de dimensiones cambia entre meses")
        diagnostico.append("   → Verificar si dims es fijo o varía en el bucle de simulación")
    else:
        diagnostico.append("✅ H3 DESCARTADA: IEP varía entre meses")
    
    print("")
    for d in diagnostico:
        print(f"  {d}")
    
    print("")
    print("=== RECOMENDACIONES ===")
    print("")
    
    if "H1 CONFIRMADA" in str(diagnostico):
        print("1. Revisar inicialización de NucleoDinamico:")
        print("   - Buscar asignación directa de IRC/IRA en __init__")
        print("   - Debería partir de 0 y evolucionar con cada paso")
    
    if "H2 CONFIRMADA" in str(diagnostico):
        print("2. Revisar componente estocástico en step():")
        print("   - Buscar uso de rng.normal() o np.random")
        print("   - Verificar que sigma_ira y sigma_irc > 0")
    
    if "H3 CONFIRMADA" in str(diagnostico):
        print("3. Revisar bucle de simulación:")
        print("   - Las dimensiones deben variar entre meses")
        print("   - Agregar forzamiento externo (eventos, shocks)")

if __name__ == "__main__":
    diagnosticar_nucleo()