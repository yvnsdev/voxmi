#!/usr/bin/env python3
"""
Prueba de integración de la Capa Analítica de VoxMi

Verifica:
1. Base de datos inicializada
2. Preprocesamiento con siniestralidad (OAL)
3. CEAL-SM normativo
4. ML Inference y personalización
5. Simulación ABM
6. ROI (opcional)
"""

import os
import sys
import json
import sqlite3
import pandas as pd
import numpy as np
from datetime import datetime

# Configurar ruta de base de datos de prueba
os.environ["VOXMI_DB_PATH"] = "test_analitica.db"

# Importar init_db
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from backend import init_db

# Inicializar base de datos de prueba
init_db.DB_PATH = "test_analitica.db"
init_db.inicializar_bd(force=True)

# Importar módulos de la capa analítica
from backend.app.core.abm.preprocesamiento import (
    crear_organizacion,
    procesar_organizacion,
    set_db_path
)
from backend.app.core.abm.ml_inference import get_parametros_ml, ml_disponible
from backend.app.core.abm.abm_service import ejecutar_simulacion
from backend.app.core.abm.roi_service import calcular_roi_rapido

set_db_path("test_analitica.db")
DB_PATH = "test_analitica.db"


# =====================================================
# 1. PREPARAR DATOS DE PRUEBA
# =====================================================

def crear_datos_siniestralidad(organizacion_id: str):
    """Crea datos de siniestralidad de prueba (simulando OAL)."""
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()
    
    # Insertar datos de siniestralidad
    cursor.execute("""
        INSERT INTO datos_siniestralidad_empresa (
            id, organizacion_id, periodo, tasa_siniestralidad,
            dias_perdidos, n_accidentes, n_ep, n_denuncias,
            masa_salarial_mensual, created_at
        ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
    """, (
        str(uuid.uuid4()), organizacion_id, '2024',
        0.035,  # tasa_siniestralidad 3.5%
        150,    # dias_perdidos
        5,      # n_accidentes
        1,      # n_ep
        2,      # n_denuncias
        80_000_000,  # masa_salarial_mensual (80M)
        datetime.now().isoformat()
    ))
    
    conn.commit()
    conn.close()
    print(f"   ✅ Datos de siniestralidad creados")


# =====================================================
# 2. PRUEBA DE PREPROCESAMIENTO
# =====================================================

def test_preprocesamiento():
    """Prueba el preprocesamiento con siniestralidad."""
    print("\n" + "=" * 70)
    print("PRUEBA 1: PREPROCESAMIENTO CON SINIESTRALIDAD (OAL)")
    print("=" * 70)
    
    # Crear organización
    org_id = crear_organizacion(
        rut="99.999.999-9",
        razon_social="Empresa Test Analítica",
        rubro="servicios",
        dotacion_referencia=200
    )
    print(f"✅ Organización creada: {org_id}")
    
    # Crear datos de siniestralidad
    crear_datos_siniestralidad(org_id)
    
    # Ejecutar preprocesamiento
    resultado = procesar_organizacion(
        organizacion_id=org_id,
        dotacion=200,
        meses_historia=12,
        usar_siniestralidad=True,  # Usa datos OAL
        verbose=True
    )
    
    print(f"\n📊 RESULTADOS PREPROCESAMIENTO:")
    print(f"   p_base: {resultado['p_base']:.6f}")
    print(f"   alpha0: {resultado['alpha0']:.6f}")
    print(f"   método: {resultado['metodo_calibracion']}")
    print(f"   calibracion_id: {resultado['calibracion_id'][:8]}...")
    
    return org_id, resultado


# =====================================================
# 3. PRUEBA DE ML INFERENCE
# =====================================================

def test_ml_inference():
    """Prueba la disponibilidad y carga de parámetros ML."""
    print("\n" + "=" * 70)
    print("PRUEBA 2: ML INFERENCE")
    print("=" * 70)
    
    disponible = ml_disponible()
    print(f"✅ ML disponible: {disponible}")
    
    if disponible:
        params = get_parametros_ml()
        print(f"   Versión: {params.get('version', 'desconocida')}")
        print(f"   Confianza: {params.get('confianza', 0)}")
        
        pesos_iep = params.get('pesos_iep', {})
        print(f"\n📋 Pesos IEP (ML):")
        for dim, peso in list(pesos_iep.items())[:5]:
            print(f"   • {dim}: {peso:.3f}")
        
        clasificacion = params.get('clasificacion_temporal', {})
        print(f"\n📋 Clasificación temporal (primeras 5):")
        for dim, tipo in list(clasificacion.items())[:5]:
            print(f"   • {dim}: {tipo}")
    
    return disponible


# =====================================================
# 4. PRUEBA DE SIMULACIÓN ABM
# =====================================================

def test_simulacion(organizacion_id: str):
    """Prueba la ejecución de simulación ABM."""
    print("\n" + "=" * 70)
    print("PRUEBA 3: SIMULACIÓN ABM")
    print("=" * 70)
    
    try:
        resultado = ejecutar_simulacion(
            organizacion_id=organizacion_id,
            meses=12,
            usar_ml=True,
            verbose=True
        )
        
        print(f"\n📊 RESULTADOS SIMULACIÓN:")
        print(f"   simulacion_id: {resultado['simulacion_id'][:8]}...")
        print(f"   baseline_iep_max: {resultado['baseline_iep_max']:.4f}")
        print(f"   eventos_totales: {resultado['resumen']['eventos_totales']}")
        print(f"   estado_final: {resultado['resumen']['estado_final']}")
        
        # Mostrar evolución (últimos 3 meses)
        evolucion = resultado['evolucion']
        print(f"\n📈 EVOLUCIÓN (últimos 3 meses):")
        for registro in evolucion[-3:]:
            print(f"   Mes {registro['mes']}: IEP={registro['iep_promedio']:.3f}, "
                  f"ΔIEP={registro['delta_iep']:.3f}, "
                  f"Estado={registro['estado']}")
        
        return resultado
        
    except Exception as e:
        print(f"❌ Error en simulación: {e}")
        return None


# =====================================================
# 5. PRUEBA DE ROI
# =====================================================

def test_roi(organizacion_id: str):
    """Prueba el cálculo de ROI."""
    print("\n" + "=" * 70)
    print("PRUEBA 4: CÁLCULO DE ROI")
    print("=" * 70)
    
    # Precios de prueba
    precios = [300_000, 500_000, 800_000, 1_000_000]
    
    print("\n📊 ROI para diferentes precios mensuales:")
    print("-" * 60)
    print(f"{'Precio/mes':<15} {'Ahorro anual':<15} {'ROI':<10} {'Punto eq.':<15}")
    print("-" * 60)
    
    for precio in precios:
        try:
            resultado = calcular_roi_rapido(organizacion_id, precio)
            
            if 'error' in resultado:
                print(f"${precio:,.0f} {'Error':<15} {'N/A':<10} {'N/A':<15}")
            else:
                resumen = resultado.get('resumen', {})
                ahorro = resumen.get('ahorro_total_anual', 0)
                roi = resumen.get('roi_porcentaje', 0)
                punto_eq = resumen.get('punto_equilibrio_mensual', 0)
                print(f"${precio:,.0f}     ${ahorro:,.0f}      {roi:+.1f}%     ${punto_eq:,.0f}")
        except Exception as e:
            print(f"${precio:,.0f}     Error: {str(e)[:30]}")
    
    # Obtener reporte completo para un precio
    print("\n📋 REPORTE DETALLADO (precio $500.000/mes):")
    resultado = calcular_roi_rapido(organizacion_id, 500_000)
    
    if 'error' not in resultado:
        resumen = resultado.get('resumen', {})
        desglose = resultado.get('desglose', {})
        
        print(f"\n   Resumen:")
        print(f"   • Ahorro total anual: ${resumen.get('ahorro_total_anual', 0):,.0f}")
        print(f"   • ROI: {resumen.get('roi_porcentaje', 0):+.1f}%")
        print(f"   • Punto equilibrio: ${resumen.get('punto_equilibrio_mensual', 0):,.0f}/mes")
        
        print(f"\n   Desglose por componente:")
        for comp, data in desglose.items():
            valor = data.get('valor', 0)
            desc = data.get('descripcion', '')
            print(f"   • {desc}: ${valor:,.0f}")
        
        limitaciones = resultado.get('limitaciones', [])
        if limitaciones:
            print(f"\n   ⚠️ Limitaciones del modelo:")
            for lim in limitaciones[:3]:
                print(f"      • {lim}")


# =====================================================
# 6. VERIFICACIÓN DE BASE DE DATOS
# =====================================================

def test_verificar_bd(organizacion_id: str):
    """Verifica que los datos se guardaron correctamente."""
    print("\n" + "=" * 70)
    print("PRUEBA 5: VERIFICACIÓN DE BASE DE DATOS")
    print("=" * 70)
    
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()
    
    # Verificar organización
    cursor.execute("SELECT id, razon_social, rubro, dotacion_referencia FROM organizacion WHERE id = ?", (organizacion_id,))
    org = cursor.fetchone()
    print(f"✅ Organización: {org[1]} ({org[2]}) - {org[3]} trabajadores")
    
    # Verificar calibración
    cursor.execute("""
        SELECT id, p_base, alpha0, nivel_confiabilidad, fuente_p_obs
        FROM calibracion WHERE organizacion_id = ?
        ORDER BY fecha_calibracion DESC LIMIT 1
    """, (organizacion_id,))
    cal = cursor.fetchone()
    if cal:
        print(f"✅ Calibración: p_base={cal[1]:.6f}, alpha0={cal[2]:.6f}, nivel={cal[3]}, fuente={cal[4]}")
    
    # Verificar datos de siniestralidad
    cursor.execute("""
        SELECT periodo, tasa_siniestralidad, masa_salarial_mensual
        FROM datos_siniestralidad_empresa WHERE organizacion_id = ?
    """, (organizacion_id,))
    sin = cursor.fetchone()
    if sin:
        print(f"✅ Siniestralidad: período={sin[0]}, tasa={sin[1]:.3f}, masa={sin[2]:,.0f}")
    
    # Verificar simulación
    cursor.execute("""
        SELECT id, meses_simulados, eventos_totales, estado_final
        FROM simulacion WHERE organizacion_id = ?
        ORDER BY fecha_ejecucion DESC LIMIT 1
    """, (organizacion_id,))
    sim = cursor.fetchone()
    if sim:
        print(f"✅ Simulación: meses={sim[1]}, eventos={sim[2]}, estado={sim[3]}")
    
    # Verificar evolución
    if sim:
        cursor.execute("""
            SELECT COUNT(*), MIN(mes), MAX(mes), AVG(iep_promedio)
            FROM evolucion_mensual WHERE simulacion_id = ?
        """, (sim[0],))
        evo = cursor.fetchone()
        if evo:
            print(f"✅ Evolución: {evo[0]} registros, meses {evo[1]} a {evo[2]}, IEP promedio={evo[3]:.3f}")
    
    conn.close()


# =====================================================
# 7. LIMPIEZA
# =====================================================

def limpiar():
    """Elimina la base de datos de prueba."""
    print("\n" + "=" * 70)
    print("LIMPIEZA")
    print("=" * 70)
    
    if os.path.exists(DB_PATH):
        os.remove(DB_PATH)
        print(f"✅ Eliminada base de datos: {DB_PATH}")


# =====================================================
# MAIN
# =====================================================

import uuid

def main():
    print("=" * 70)
    print("PRUEBA DE INTEGRACIÓN - CAPA ANALÍTICA VOXMi")
    print("Memoria Técnica TRL3 v6.0")
    print("=" * 70)
    
    try:
        # Prueba 1: Preprocesamiento
        org_id, cal_resultado = test_preprocesamiento()
        
        # Prueba 2: ML Inference
        test_ml_inference()
        
        # Prueba 3: Simulación ABM
        sim_resultado = test_simulacion(org_id)
        
        # Prueba 4: ROI
        test_roi(org_id)
        
        # Prueba 5: Verificar BD
        test_verificar_bd(org_id)
        
        print("\n" + "=" * 70)
        print("✅ PRUEBA DE INTEGRACIÓN COMPLETADA CON ÉXITO")
        print("=" * 70)
        
    except Exception as e:
        print(f"\n❌ PRUEBA FALLIDA: {e}")
        import traceback
        traceback.print_exc()
    finally:
        limpiar()


if __name__ == "__main__":
    main()