#!/usr/bin/env python3
# =============================================================================
# PRUEBA DE INTEGRACIÓN VOXMi - END TO END
# =============================================================================
# Esta prueba verifica el flujo completo:
#   1. Inicialización de base de datos
#   2. Creación de organización
#   3. Preprocesamiento (calibración)
#   4. Simulación ABM
#   5. Verificación de resultados en BD
#
# Ejecución: python test_integracion.py
# =============================================================================

#!/usr/bin/env python3
# =============================================================================
# PRUEBA DE INTEGRACIÓN VOXMi - END TO END
# =============================================================================

import os
import sys

# 🔧 CRÍTICO: Configurar ruta ANTES de cualquier import
os.environ["VOXMI_DB_PATH"] = "test_voxmi.db"

# Ahora importar los módulos
import sqlite3
import numpy as np

from backend.app.core.abm.preprocesamiento import (
    crear_organizacion,
    procesar_organizacion,
    obtener_ultima_calibracion,
    set_db_path
)
from backend.app.core.abm.abm_service import ejecutar_simulacion, obtener_ultima_simulacion
from backend.app.core.abm.voxmi_ml_abm import SimuladorOrganizacion

# Configurar ruta también en preprocesamiento
set_db_path("test_voxmi.db")

DB_PATH = "test_voxmi.db"


# =============================================================================
# 1. INICIALIZAR BASE DE DATOS
# =============================================================================

def inicializar_bd_test():
    """Crea las tablas necesarias para la prueba."""
    print("\n" + "=" * 70)
    print("PASO 1: INICIALIZAR BASE DE DATOS")
    print("=" * 70)
    
    # Ejecutar init_db.py (importar y ejecutar)
    from backend import init_db
    init_db.DB_PATH = DB_PATH
    init_db.inicializar_bd(force=True)
    
    # Verificar que las tablas existen
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()
    cursor.execute("SELECT name FROM sqlite_master WHERE type='table'")
    tablas = [t[0] for t in cursor.fetchall()]
    conn.close()
    
    print(f"✅ Tablas creadas: {len(tablas)}")
    for t in ['organizacion', 'calibracion', 'simulacion', 'evolucion_mensual']:
        assert t in tablas, f"Tabla {t} no existe"
        print(f"   - {t}: OK")
    
    return True


# =============================================================================
# 2. CREAR ORGANIZACIÓN
# =============================================================================

def test_crear_organizacion():
    """Crea una organización de prueba."""
    print("\n" + "=" * 70)
    print("PASO 2: CREAR ORGANIZACIÓN")
    print("=" * 70)
    
    org_id = crear_organizacion(
        rut="99.999.999-9",
        razon_social="Empresa Test Integración",
        rubro="servicios",
        dotacion_referencia=200
    )
    
    print(f"✅ Organización creada: {org_id}")
    assert org_id is not None
    assert len(org_id) == 36  # UUID
    
    return org_id


# =============================================================================
# 3. PREPROCESAMIENTO (CALIBRACIÓN)
# =============================================================================

def test_preprocesamiento(org_id: str):
    """Ejecuta el preprocesador y verifica la calibración."""
    print("\n" + "=" * 70)
    print("PASO 3: PREPROCESAMIENTO (Calibración)")
    print("=" * 70)
    
    # Datos simulados de la organización
    dotacion = 200
    meses_historia = 12
    licencias_sm = 25  # 25 licencias en 12 meses
    licencias_son_personas = False  # Son eventos, no personas
    
    print(f"   Dotación: {dotacion}")
    print(f"   Meses historia: {meses_historia}")
    print(f"   Licencias SM: {licencias_sm}")
    print(f"   Persona-meses: {dotacion * meses_historia}")
    
    # Ejecutar preprocesamiento
    resultado = procesar_organizacion(
        organizacion_id=org_id,
        dotacion=dotacion,
        meses_historia=meses_historia,
        licencias_sm=licencias_sm,
        licencias_son_personas=licencias_son_personas,
        usar_biseccion=True,
        verbose=True
    )
    
    print(f"\n📊 Resultados calibración:")
    print(f"   calibracion_id: {resultado['calibracion_id'][:8]}...")
    print(f"   p_base: {resultado['p_base']:.6f} ({resultado['p_base']*100:.4f}%)")
    print(f"   alpha0: {resultado['alpha0']:.6f}")
    print(f"   método: {resultado['metodo_calibracion']}")
    
    # Validaciones
    assert resultado['p_base'] > 0.001
    assert resultado['p_base'] < 0.050
    assert -20 < resultado['alpha0'] < 5
    
    # Verificar que se guardó en BD
    calibracion = obtener_ultima_calibracion(org_id)
    assert calibracion is not None
    assert calibracion['calibracion_id'] == resultado['calibracion_id']
    assert abs(calibracion['p_base'] - resultado['p_base']) < 0.0001
    
    print(f"\n✅ Calibración guardada en BD correctamente")
    
    return resultado


# =============================================================================
# 4. SIMULACIÓN ABM
# =============================================================================

def test_simulacion(org_id: str):
    """Ejecuta la simulación y verifica resultados."""
    print("\n" + "=" * 70)
    print("PASO 4: SIMULACIÓN ABM")
    print("=" * 70)
    
    # Ejecutar simulación
    resultado = ejecutar_simulacion(
        organizacion_id=org_id,
        meses=12,
        calcular_baseline=True,
        seed=42,
        verbose=True
    )
    
    print(f"\n📊 Resultados simulación:")
    print(f"   simulacion_id: {resultado['simulacion_id'][:8]}...")
    print(f"   baseline_iep_max: {resultado['baseline_iep_max']:.4f}")
    print(f"   eventos_totales: {resultado['resumen']['eventos_totales']}")
    print(f"   estado_final: {resultado['resumen']['estado_final']}")
    
    # Validaciones
    assert resultado['simulacion_id'] is not None
    assert len(resultado['evolucion']) == 12  # 12 meses
    assert resultado['resumen']['eventos_totales'] >= 0
    
    # Verificar métricas mensuales
    evolucion = resultado['evolucion']
    for mes in range(1, 13):
        datos_mes = [e for e in evolucion if e['mes'] == mes]
        assert len(datos_mes) == 1, f"Faltan datos para mes {mes}"
        
        datos = datos_mes[0]
        print(f"   Mes {mes:2d}: IEP={datos['iep_promedio']:.3f}, "
              f"ΔIEP={datos['delta_iep']:.3f}, "
              f"Estado={datos['estado']}")
        
        # Validar rangos
        assert 0 <= datos['iep_promedio'] <= 4
        assert 0 <= datos['igr_promedio'] <= 1
        assert 0 <= datos['irc_promedio'] <= 1
        assert 0 <= datos['ira_promedio'] <= 1
    
    return resultado


# =============================================================================
# 5. VERIFICAR BASE DE DATOS
# =============================================================================

def test_verificar_bd(org_id: str):
    """Verifica que los datos se guardaron correctamente en BD."""
    print("\n" + "=" * 70)
    print("PASO 5: VERIFICAR BASE DE DATOS")
    print("=" * 70)
    
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()
    
    # Verificar organización
    cursor.execute("SELECT id, razon_social, rubro FROM organizacion WHERE id = ?", (org_id,))
    org = cursor.fetchone()
    assert org is not None
    print(f"✅ Organización: {org[1]} ({org[2]})")
    
    # Verificar calibración
    cursor.execute("""
        SELECT id, p_base, alpha0, nivel_confiabilidad 
        FROM calibracion WHERE organizacion_id = ?
        ORDER BY fecha_calibracion DESC LIMIT 1
    """, (org_id,))
    cal = cursor.fetchone()
    assert cal is not None
    print(f"✅ Calibración: p_base={cal[1]:.6f}, alpha0={cal[2]:.6f}, nivel={cal[3]}")
    
    # Verificar simulación
    cursor.execute("""
        SELECT id, meses_simulados, eventos_totales, estado_final, baseline_iep_max
        FROM simulacion WHERE organizacion_id = ?
        ORDER BY fecha_ejecucion DESC LIMIT 1
    """, (org_id,))
    sim = cursor.fetchone()
    assert sim is not None
    print(f"✅ Simulación: meses={sim[1]}, eventos={sim[2]}, estado={sim[3]}, baseline={sim[4]:.4f}")
    
    # Verificar evolución
    cursor.execute("""
        SELECT COUNT(*), MIN(mes), MAX(mes), AVG(iep_promedio)
        FROM evolucion_mensual WHERE simulacion_id = ?
    """, (sim[0],))
    evo = cursor.fetchone()
    assert evo is not None
    print(f"✅ Evolución: {evo[0]} registros, meses {evo[1]} a {evo[2]}, IEP promedio={evo[3]:.3f}")
    
    # Verificar integridad referencial
    cursor.execute("PRAGMA foreign_key_check")
    errores_fk = cursor.fetchall()
    assert len(errores_fk) == 0, f"Errores FK: {errores_fk}"
    
    conn.close()
    print("\n✅ Todas las verificaciones pasaron")


# =============================================================================
# 6. LIMPIEZA
# =============================================================================

def limpiar():
    """Elimina la base de datos de prueba."""
    print("\n" + "=" * 70)
    print("PASO 6: LIMPIEZA")
    print("=" * 70)
    
    if os.path.exists(DB_PATH):
        os.remove(DB_PATH)
        print(f"✅ Eliminada base de datos: {DB_PATH}")


# =============================================================================
# MAIN
# =============================================================================

def main():
    print("=" * 70)
    print("PRUEBA DE INTEGRACIÓN VOXMi")
    print("Memoria Técnica TRL3 v6.0")
    print("=" * 70)
    
    try:
        # Paso 1: Inicializar BD
        inicializar_bd_test()
        
        # Paso 2: Crear organización
        org_id = test_crear_organizacion()
        
        # Paso 3: Preprocesamiento
        cal_resultado = test_preprocesamiento(org_id)
        
        # Paso 4: Simulación
        sim_resultado = test_simulacion(org_id)
        
        # Paso 5: Verificar BD
        test_verificar_bd(org_id)
        
        # Resultado final
        print("\n" + "=" * 70)
        print("✅ PRUEBA DE INTEGRACIÓN COMPLETADA CON ÉXITO")
        print("=" * 70)
        print(f"\n📊 Resumen final:")
        print(f"   Organización: {org_id[:8]}...")
        print(f"   Calibración: p_base={cal_resultado['p_base']:.6f}")
        print(f"   Simulación: eventos={sim_resultado['resumen']['eventos_totales']}")
        print(f"   Estado final: {sim_resultado['resumen']['estado_final']}")
        print(f"   Baseline IEP_max: {sim_resultado['baseline_iep_max']:.4f}")
        
    except Exception as e:
        print(f"\n❌ PRUEBA FALLIDA: {e}")
        import traceback
        traceback.print_exc()
        return 1
    finally:
        limpiar()
    
    return 0


if __name__ == "__main__":
    sys.exit(main())