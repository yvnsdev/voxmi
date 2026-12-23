#!/usr/bin/env python3
"""
Prueba de validación del Procesador CEAL-SM

Verifica:
1. Cálculo de puntajes por dimensión
2. Clasificación de riesgo individual
3. Exposición del centro de trabajo
4. Factores protectores
5. Estado de riesgo del CT
6. Persistencia en base de datos
"""

import os
import sys
import sqlite3
import json
import uuid
import pandas as pd
import numpy as np
from datetime import datetime
from typing import Dict, List, Optional, Tuple, Any

# Configurar ruta de base de datos de prueba
os.environ["VOXMI_DB_PATH"] = "test_ceal.db"

# Importar init_db para inicializar la base de datos
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from backend import init_db

# Inicializar base de datos de prueba
init_db.DB_PATH = "test_ceal.db"
init_db.inicializar_bd(force=True)

# Ahora importar los módulos que dependen de la BD
from backend.app.core.abm.ceal_sm_processor import (
    DIMENSION_PREGUNTAS,
    UMBRALES_DIMENSION,
    MAX_PUNTAJE_DIMENSION,
    calcular_puntaje_dimension,
    clasificar_riesgo_individual,
    calcular_exposicion_dimension,
    asignar_puntaje_dimension,
    calcular_estado_riesgo_ct,
    identificar_factores_protectores,
    procesar_respuestas_individuales,
    procesar_nivel_ct,
    validar_archivo_ceal,
    detectar_granularidad,
    guardar_aplicacion_ceal,
    procesar_ceal_sm
)

from backend.app.core.abm.preprocesamiento import (
    crear_organizacion,
    set_db_path
)

set_db_path("test_ceal.db")
DB_PATH = "test_ceal.db"


# =====================================================
# 1. CREAR DATOS DE PRUEBA
# =====================================================

def crear_archivo_prueba():
    """Crea un DataFrame simulado de respuestas CEAL-SM."""
    
    # Crear 30 respuestas simuladas
    np.random.seed(42)
    n = 30
    
    datos = {}
    
    # Respuestas para cada dimensión
    # Escala 0-4 (0=mejor, 4=peor) excepto VU que es 1-4
    for dimension, preguntas in DIMENSION_PREGUNTAS.items():
        for pregunta in preguntas:
            if dimension == 'VU':
                # VU escala 1-4
                datos[pregunta] = np.random.randint(1, 5, n)
            else:
                # Otras dimensiones escala 0-4
                datos[pregunta] = np.random.randint(0, 5, n)
    
    # Agregar columnas de segmentación (para Nivel 2)
    ocupaciones = ['profesional', 'tecnico', 'administrativo', 'operario']
    datos['TEA2'] = np.random.choice(ocupaciones, n)
    
    # Agregar ID de trabajador
    datos['id_trabajador'] = [f"worker_{i:03d}" for i in range(n)]
    
    df = pd.DataFrame(datos)
    return df


# =====================================================
# 2. PRUEBAS UNITARIAS
# =====================================================

def test_calculo_puntaje_dimension():
    """Prueba el cálculo de puntaje por dimensión."""
    print("\n📊 Test 1: Cálculo de puntaje por dimensión")
    
    # Crear una fila de prueba para CT (3 preguntas)
    row = pd.Series({
        'QD1': 2, 'QD2': 3, 'QD3': 1
    })
    
    puntaje = calcular_puntaje_dimension(row, 'CT', DIMENSION_PREGUNTAS['CT'])
    
    assert puntaje == 6, f"Esperado 6, obtenido {puntaje}"
    print(f"   ✅ CT: 2+3+1 = {puntaje}")
    
    # Probar VU (escala 1-4)
    row_vu = pd.Series({
        'VU1': 2, 'VU2': 3, 'VU3': 1, 'VU4': 4, 'VU5': 2, 'VU6': 3
    })
    
    puntaje_vu = calcular_puntaje_dimension(row_vu, 'VU', DIMENSION_PREGUNTAS['VU'])
    
    assert puntaje_vu == 15, f"Esperado 15, obtenido {puntaje_vu}"
    print(f"   ✅ VU: 2+3+1+4+2+3 = {puntaje_vu}")
    
    print("   ✅ Prueba pasada")


def test_clasificacion_riesgo_individual():
    """Prueba la clasificación de riesgo individual."""
    print("\n📊 Test 2: Clasificación de riesgo individual")
    
    # CT: bajo (0-1), medio (2-4), alto (5-12)
    assert clasificar_riesgo_individual(0, 'CT') == 'bajo'
    assert clasificar_riesgo_individual(1, 'CT') == 'bajo'
    assert clasificar_riesgo_individual(2, 'CT') == 'medio'
    assert clasificar_riesgo_individual(4, 'CT') == 'medio'
    assert clasificar_riesgo_individual(5, 'CT') == 'alto'
    assert clasificar_riesgo_individual(12, 'CT') == 'alto'
    
    # RC: bajo (0-4), medio (5-9), alto (10-32)
    assert clasificar_riesgo_individual(4, 'RC') == 'bajo'
    assert clasificar_riesgo_individual(5, 'RC') == 'medio'
    assert clasificar_riesgo_individual(9, 'RC') == 'medio'
    assert clasificar_riesgo_individual(10, 'RC') == 'alto'
    
    # VA: bajo (0), medio (1-14), alto (15-28)
    assert clasificar_riesgo_individual(0, 'VA') == 'bajo'
    assert clasificar_riesgo_individual(1, 'VA') == 'medio'
    assert clasificar_riesgo_individual(14, 'VA') == 'medio'
    assert clasificar_riesgo_individual(15, 'VA') == 'alto'
    
    print("   ✅ Todas las clasificaciones correctas")


def test_exposicion_dimension():
    """Prueba el cálculo de exposición por dimensión."""
    print("\n📊 Test 3: Exposición por dimensión")
    
    # Crear DataFrame de prueba con 10 trabajadores
    df_test = pd.DataFrame({
        'risk_CT': ['bajo', 'bajo', 'bajo', 'bajo', 'bajo', 
                    'medio', 'medio', 'medio', 'alto', 'alto']
    })
    
    exposicion = calcular_exposicion_dimension(df_test, 'CT')
    
    assert exposicion['bajo'] == 50.0, f"Esperado 50%, obtenido {exposicion['bajo']}%"
    assert exposicion['medio'] == 30.0, f"Esperado 30%, obtenido {exposicion['medio']}%"
    assert exposicion['alto'] == 20.0, f"Esperado 20%, obtenido {exposicion['alto']}%"
    
    print(f"   ✅ Bajo: {exposicion['bajo']}%, Medio: {exposicion['medio']}%, Alto: {exposicion['alto']}%")


def test_asignacion_puntaje_dimension():
    """Prueba la asignación de puntajes (+2, +1, -2, 0)."""
    print("\n📊 Test 4: Asignación de puntajes por dimensión")
    
    # ≥50% en alto → +2
    assert asignar_puntaje_dimension({'bajo': 20, 'medio': 20, 'alto': 60}) == 2
    
    # ≥50% en medio → +1
    assert asignar_puntaje_dimension({'bajo': 20, 'medio': 60, 'alto': 20}) == 1
    
    # ≥50% en bajo → -2
    assert asignar_puntaje_dimension({'bajo': 60, 'medio': 20, 'alto': 20}) == -2
    
    # otro caso → 0
    assert asignar_puntaje_dimension({'bajo': 40, 'medio': 30, 'alto': 30}) == 0
    
    print("   ✅ Asignaciones correctas")


def test_estado_riesgo_ct():
    """Prueba el cálculo del estado de riesgo del CT."""
    print("\n📊 Test 5: Estado de riesgo del centro de trabajo")
    
    # Riesgo bajo: ≤ +1
    assert calcular_estado_riesgo_ct(-24) == 'bajo'
    assert calcular_estado_riesgo_ct(1) == 'bajo'
    
    # Riesgo medio: +2 a +12
    assert calcular_estado_riesgo_ct(2) == 'medio'
    assert calcular_estado_riesgo_ct(12) == 'medio'
    
    # Riesgo alto: ≥ +13
    assert calcular_estado_riesgo_ct(13) == 'alto'
    assert calcular_estado_riesgo_ct(24) == 'alto'
    
    print("   ✅ Estados correctos")


def test_factores_protectores():
    """Prueba la identificación de factores protectores."""
    print("\n📊 Test 6: Factores protectores")
    
    exposiciones = {
        'CT': {'bajo': 60, 'medio': 20, 'alto': 20},
        'EM': {'bajo': 40, 'medio': 30, 'alto': 30},
        'RC': {'bajo': 70, 'medio': 20, 'alto': 10}
    }
    
    protectores = identificar_factores_protectores(exposiciones)
    
    assert len(protectores) == 2
    assert protectores[0]['dimension'] == 'CT'
    assert protectores[1]['dimension'] == 'RC'
    
    print(f"   ✅ Protectores: {[p['dimension'] for p in protectores]}")


def test_procesamiento_completo_con_archivo_real():
    """Prueba el procesamiento completo con archivo simulado."""
    print("\n📊 Test 7: Procesamiento completo")
    
    # Crear archivo de prueba
    df = crear_archivo_prueba()
    archivo_temp = "test_ceal_temp.csv"
    df.to_csv(archivo_temp, index=False)
    
    # Crear organización de prueba
    org_id = crear_organizacion(
        rut="99.999.999-9",
        razon_social="Empresa Test CEAL",
        rubro="servicios"
    )
    
    try:
        # Procesar
        resultado = procesar_ceal_sm(
            organizacion_id=org_id,
            archivo_path=archivo_temp,
            guardar_respuestas=True,
            verbose=True
        )
        
        # Validar resultado
        assert resultado['aplicacion_id'] is not None
        assert resultado['n_respuestas'] == 30
        assert resultado['estado_riesgo_ct'] in ['bajo', 'medio', 'alto']
        assert resultado['puntaje_total'] is not None
        
        print(f"\n   ✅ Procesamiento exitoso")
        print(f"   Aplicación ID: {resultado['aplicacion_id'][:8]}...")
        print(f"   Estado riesgo CT: {resultado['estado_riesgo_ct'].upper()}")
        print(f"   Puntaje total: {resultado['puntaje_total']}")
        
        # Verificar persistencia en BD
        conn = sqlite3.connect(DB_PATH)
        cursor = conn.cursor()
        
        cursor.execute("SELECT COUNT(*) FROM ceal_sm_aplicacion WHERE organizacion_id = ?", (org_id,))
        count = cursor.fetchone()[0]
        assert count == 1
        print(f"   ✅ Registro en ceal_sm_aplicacion: {count}")
        
        cursor.execute("SELECT COUNT(*) FROM ceal_sm_dimension_normativo WHERE aplicacion_id = ?", (resultado['aplicacion_id'],))
        count_dim = cursor.fetchone()[0]
        assert count_dim == 12
        print(f"   ✅ Registros en ceal_sm_dimension_normativo: {count_dim}")
        
        cursor.execute("SELECT COUNT(*) FROM ceal_sm_respuesta WHERE aplicacion_id = ?", (resultado['aplicacion_id'],))
        count_resp = cursor.fetchone()[0]
        assert count_resp == 30
        print(f"   ✅ Registros en ceal_sm_respuesta: {count_resp}")
        
        conn.close()
        
    finally:
        # Limpiar
        if os.path.exists(archivo_temp):
            os.remove(archivo_temp)
        if os.path.exists(DB_PATH):
            os.remove(DB_PATH)


# =====================================================
# 4. EJECUTAR PRUEBAS
# =====================================================

def main():
    print("=" * 70)
    print("PRUEBA DE VALIDACIÓN - PROCESADOR CEAL-SM")
    print("Basado en Manual SUSESO 2023")
    print("=" * 70)
    
    try:
        test_calculo_puntaje_dimension()
        test_clasificacion_riesgo_individual()
        test_exposicion_dimension()
        test_asignacion_puntaje_dimension()
        test_estado_riesgo_ct()
        test_factores_protectores()
        test_procesamiento_completo_con_archivo_real()
        
        print("\n" + "=" * 70)
        print("✅ TODAS LAS PRUEBAS PASARON")
        print("=" * 70)
        
    except AssertionError as e:
        print(f"\n❌ Prueba fallida: {e}")
        sys.exit(1)
    except Exception as e:
        print(f"\n❌ Error inesperado: {e}")
        import traceback
        traceback.print_exc()
        sys.exit(1)


if __name__ == "__main__":
    main()