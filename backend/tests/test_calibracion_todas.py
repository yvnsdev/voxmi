"""
Script de prueba de calibración para TODAS las empresas demo
"""
import sys
import os
sys.path.insert(0, os.path.dirname(__file__))

import sqlite3
from app.core.abm.calibracion_auto import CalibradorAutomatico

DB_PATH = "voxmi.db"

def probar_calibracion(org_id, nombre_org):
    """Prueba calibración para una organización específica"""
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    
    try:
        calibrador = CalibradorAutomatico(conn)
        
        # Verificar que existe
        cursor = conn.cursor()
        cursor.execute("SELECT razon_social, rubro, dotacion_referencia FROM organizacion WHERE id = ?", (org_id,))
        org = cursor.fetchone()
        
        if not org:
            return {"error": f"Organización no encontrada", "org_id": org_id}
        
        # Ejecutar calibración
        calibracion = calibrador.calibrar_organizacion(org_id)
        
        return {
            "org_id": org_id,
            "nombre": org['razon_social'],
            "rubro": org['rubro'],
            "dotacion_referencia": org['dotacion_referencia'],
            "p_base": calibracion['p_base'],
            "alpha0": calibracion['alpha0'],
            "confiabilidad": calibracion['nivel_confiabilidad'],
            "peso_w": calibracion['peso_w'],
            "persona_meses": calibracion['persona_meses'],
            "p_obs": calibracion['p_obs'],
            "proxy": calibracion['proxy_utilizado'],
            "fuente": calibracion['fuente_proxy'],
            "error": None
        }
        
    except Exception as e:
        return {"error": str(e), "org_id": org_id}
    finally:
        conn.close()

def main():
    print("=" * 70)
    print("  PRUEBA DE CALIBRACIÓN AUTOMÁTICA - TODAS LAS EMPRESAS")
    print("=" * 70)
    
    # Verificar BD
    if not os.path.exists(DB_PATH):
        print(f"\n❌ ERROR: No se encuentra '{DB_PATH}'")
        return
    
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    cursor = conn.cursor()
    
    # Obtener TODAS las organizaciones
    cursor.execute("""
        SELECT id, razon_social, rubro, dotacion_referencia 
        FROM organizacion 
        ORDER BY razon_social
    """)
    organizaciones = cursor.fetchall()
    conn.close()
    
    if not organizaciones:
        print("\n❌ No hay organizaciones en la base de datos")
        return
    
    print(f"\n📊 Total organizaciones: {len(organizaciones)}\n")
    
    resultados = []
    exitos = 0
    fallos = 0
    
    for i, org in enumerate(organizaciones, 1):
        org_id = org['id']
        nombre = org['razon_social']
        rubro = org['rubro']
        dotacion_referencia = org['dotacion_referencia']
        
        print(f"{'─' * 70}")
        print(f"📋 {i}/{len(organizaciones)}: {nombre}")
        print(f"   Rubro: {rubro} | Dotación: {dotacion_referencia}")
        
        resultado = probar_calibracion(org_id, nombre)
        
        if resultado.get('error'):
            print(f"   ❌ ERROR: {resultado['error']}")
            fallos += 1
        else:
            print(f"   ✅ p_base={resultado['p_base']:.4f} | alpha0={resultado['alpha0']:.4f}")
            print(f"   ✅ Confiabilidad: {resultado['confiabilidad']} | β={resultado['peso_w']:.4f}")
            print(f"   ✅ Fuente: {resultado['fuente']}")
            exitos += 1
        
        resultados.append(resultado)
    
    # RESUMEN
    print(f"\n{'=' * 70}")
    print(f"  RESUMEN FINAL")
    print(f"{'=' * 70}")
    print(f"  ✅ Éxitos: {exitos}  |  ❌ Fallos: {fallos}  |  📊 Total: {len(organizaciones)}")
    
    # Tabla comparativa
    print(f"\n{'─' * 70}")
    print(f"  TABLA COMPARATIVA")
    print(f"{'─' * 70}")
    print(f"{'Empresa':<25} {'p_base':>7} {'alpha0':>7} {'Conf.':>6} {'β':>6}")
    print(f"{'─' * 70}")
    
    for r in resultados:
        if r.get('error'):
            print(f"{r['org_id'][:24]:<25} {'ERROR'}")
        else:
            print(f"{r['nombre'][:24]:<25} {r['p_base']:>7.4f} {r['alpha0']:>7.4f} {r['confiabilidad']:>6} {r['peso_w']:>6.4f}")
    
    print(f"{'=' * 70}")
    
    if exitos == len(organizaciones):
        print("\n🎉 ¡TODAS LAS EMPRESAS CALIBRADAS EXITOSAMENTE!")
    else:
        print(f"\n⚠️  {fallos} error(es) - revisar arriba")

if __name__ == "__main__":
    main()