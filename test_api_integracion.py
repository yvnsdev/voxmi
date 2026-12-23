#!/usr/bin/env python3
"""
Prueba de integración de la API VoxMi

Flujo completo:
1. Health check
2. Autenticación (login)
3. Crear organización
4. Ejecutar preprocesamiento (calibración)
5. Ejecutar simulación ABM
6. Obtener resultados
7. Ver dashboard

Estandarizado para CI/CD y auditorías.
"""

import os
import sys
import requests
import json
import time
from datetime import datetime

# Configuración
BASE_URL = "http://127.0.0.1:8000"
API_URL = BASE_URL

# Agregar backend al path para imports locales
sys.path.insert(0, os.path.join(os.path.dirname(__file__), 'backend'))


def print_test(name: str, result: bool, data: any = None):
    """Imprime resultado de prueba con formato estandarizado."""
    status = "✅" if result else "❌"
    print(f"{status} {name}")
    if data and not result:
        print(f"   └── Error: {data}")
    elif data and result:
        print(f"   └── {data}")


def test_health():
    """Prueba 1: Health check."""
    try:
        response = requests.get(f"{API_URL}/health", timeout=5)
        result = response.status_code == 200 and response.json().get("status") == "ok"
        print_test("Health check", result)
        return result
    except Exception as e:
        print_test("Health check", False, str(e))
        return False


def test_login():
    """Prueba 2: Autenticación."""
    try:
        response = requests.post(
            f"{API_URL}/auth/login",
            json={"email": "test@voxmi.com", "password": "password"},
            timeout=10
        )
        
        if response.status_code == 200:
            data = response.json()
            if data.get("success"):
                token = data["data"]["access_token"]
                print_test("Login", True, "Token obtenido")
                return token
            else:
                print_test("Login", False, data.get("error"))
                return None
        else:
            print_test("Login", False, f"HTTP {response.status_code}")
            return None
    except Exception as e:
        print_test("Login", False, str(e))
        return None


def test_create_organizacion(token):
    """Prueba 3: Crear organización."""
    try:
        headers = {"Authorization": f"Bearer {token}"}
        data = {
            "rut": f"76.{hash(time.time()) % 1000000}-{hash(time.time()) % 10}",
            "razon_social": f"Empresa Test {datetime.now().strftime('%Y%m%d%H%M%S')}",
            "rubro": "servicios",
            "dotacion_referencia": 200
        }
        response = requests.post(
            f"{API_URL}/organizaciones/",
            json=data,
            headers=headers,
            timeout=10
        )
        
        if response.status_code == 200:
            data = response.json()
            if data.get("success"):
                org_id = data["data"]["id"]
                print_test("Crear organización", True, f"ID: {org_id}")
                return org_id
            else:
                print_test("Crear organización", False, data.get("error"))
                return None
        else:
            print_test("Crear organización", False, f"HTTP {response.status_code}")
            return None
    except Exception as e:
        print_test("Crear organización", False, str(e))
        return None


def test_preprocesamiento(token, org_id):
    """Prueba 4: Ejecutar preprocesamiento (calibración)."""
    try:
        import os
        # Establecer variable de entorno para la BD
        os.environ["VOXMI_DB_PATH"] = "backend/voxmi.db"
        
        from app.core.abm.preprocesamiento import procesar_organizacion, set_db_path
        set_db_path("backend/voxmi.db")
        
        print_test("Preprocesamiento", True, "Ejecutando calibración...")
        
        resultado = procesar_organizacion(
            organizacion_id=org_id,
            dotacion=200,
            meses_historia=12,
            usar_siniestralidad=True,
            verbose=False
        )
        
        print(f"   ├── p_base: {resultado['p_base']:.6f}")
        print(f"   ├── alpha0: {resultado['alpha0']:.6f}")
        print(f"   └── calibracion_id: {resultado['calibracion_id'][:8]}...")
        
        return True
    except Exception as e:
        print_test("Preprocesamiento", False, str(e))
        return False


def test_get_organizacion(token, org_id):
    """Prueba 5: Obtener organización."""
    try:
        headers = {"Authorization": f"Bearer {token}"}
        response = requests.get(
            f"{API_URL}/organizaciones/{org_id}",
            headers=headers,
            timeout=10
        )
        
        if response.status_code == 200:
            data = response.json()
            if data.get("success"):
                nombre = data["data"]["razon_social"]
                print_test("Obtener organización", True, f"Nombre: {nombre}")
                return True
            else:
                print_test("Obtener organización", False, data.get("error"))
                return False
        else:
            print_test("Obtener organización", False, f"HTTP {response.status_code}")
            return False
    except Exception as e:
        print_test("Obtener organización", False, str(e))
        return False


def test_simulacion(token, org_id):
    """Prueba 6: Ejecutar simulación."""
    try:
        headers = {"Authorization": f"Bearer {token}"}
        params = {
            "organizacion_id": org_id,
            "meses": 6,
            "usar_ml": True,
            "personalizar_pesos_ml": False,
            "calcular_baseline": True,
            "seed": 42
        }
        response = requests.post(
            f"{API_URL}/simulacion/ejecutar",
            params=params,
            headers=headers,
            timeout=30
        )
        
        if response.status_code == 200:
            data = response.json()
            if data.get("success"):
                sim_data = data["data"]
                print_test("Ejecutar simulación", True, 
                          f"Eventos: {sim_data['eventos_totales']}, Estado: {sim_data['estado_final']}")
                return sim_data.get("simulacion_id")
            else:
                print_test("Ejecutar simulación", False, data.get("error"))
                return None
        else:
            print_test("Ejecutar simulación", False, f"HTTP {response.status_code}")
            return None
    except Exception as e:
        print_test("Ejecutar simulación", False, str(e))
        return None


def test_get_simulacion(token, sim_id):
    """Prueba 7: Obtener simulación."""
    try:
        headers = {"Authorization": f"Bearer {token}"}
        response = requests.get(
            f"{API_URL}/simulacion/{sim_id}",
            headers=headers,
            timeout=10
        )
        
        if response.status_code == 200:
            data = response.json()
            if data.get("success"):
                sim_data = data["data"]
                evolucion_len = len(sim_data.get("evolucion", []))
                print_test("Obtener simulación", True, 
                          f"Meses: {sim_data['meses_simulados']}, Registros: {evolucion_len}")
                return True
            else:
                print_test("Obtener simulación", False, data.get("error"))
                return False
        else:
            print_test("Obtener simulación", False, f"HTTP {response.status_code}")
            return False
    except Exception as e:
        print_test("Obtener simulación", False, str(e))
        return False


def test_dashboard(token, org_id):
    """Prueba 8: Obtener dashboard."""
    try:
        headers = {"Authorization": f"Bearer {token}"}
        response = requests.get(
            f"{API_URL}/simulacion/dashboard/{org_id}",
            headers=headers,
            timeout=10
        )
        
        if response.status_code == 200:
            data = response.json()
            if data.get("success"):
                dashboard = data["data"]
                alertas = len(dashboard.get("alertas_activas", []))
                evolucion = len(dashboard.get("evolucion_reciente", []))
                print_test("Dashboard", True, 
                          f"Alertas: {alertas}, Evolución: {evolucion} meses")
                return True
            else:
                print_test("Dashboard", False, data.get("error"))
                return False
        else:
            print_test("Dashboard", False, f"HTTP {response.status_code}")
            return False
    except Exception as e:
        print_test("Dashboard", False, str(e))
        return False


def test_health_check():
    """Verificación rápida de que la API está corriendo."""
    try:
        response = requests.get(f"{API_URL}/health", timeout=3)
        if response.status_code == 200:
            print("✅ API está corriendo")
            return True
        else:
            print(f"❌ API no responde: {response.status_code}")
            return False
    except requests.exceptions.ConnectionError:
        print("❌ No se puede conectar a la API. ¿El servidor está corriendo?")
        print("   Ejecuta: cd backend && py -3.12 -m uvicorn app.main:app --reload")
        return False


def crear_usuario_prueba():
    """Crea usuario de prueba si no existe."""
    try:
        import sqlite3
        import hashlib
        import uuid
        from datetime import datetime
        
        conn = sqlite3.connect('backend/voxmi.db')
        cursor = conn.cursor()
        
        # Verificar si ya existe
        cursor.execute("SELECT id FROM usuario WHERE email = 'test@voxmi.com'")
        if cursor.fetchone():
            print("✅ Usuario de prueba ya existe")
            return True
        
        # Crear usuario
        user_id = str(uuid.uuid4())
        password_hash = hashlib.sha256('password'.encode()).hexdigest()
        ahora = datetime.now().isoformat()
        
        cursor.execute('''
            INSERT INTO usuario (id, email, nombre, password_hash, rol_id, organizacion_id, activo, created_at, updated_at)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
        ''', (user_id, 'test@voxmi.com', 'Usuario Test', password_hash, 'rol_oal', None, 1, ahora, ahora))
        
        conn.commit()
        conn.close()
        print("✅ Usuario de prueba creado: test@voxmi.com / password")
        return True
    except Exception as e:
        print(f"⚠️ Error creando usuario: {e}")
        return False


def main():
    print("=" * 70)
    print("PRUEBA DE INTEGRACIÓN DE LA API VOXMi")
    print("Versión estandarizada - Trazable para auditoría")
    print(f"Fecha: {datetime.now().isoformat()}")
    print("=" * 70)
    
    # Verificar que la API está corriendo
    if not test_health_check():
        print("\n❌ Inicie el servidor antes de ejecutar las pruebas")
        print("\n   Comando:")
        print("   cd backend")
        print("   py -3.12 -m uvicorn app.main:app --reload")
        return 1
    
    # Crear usuario de prueba si no existe
    crear_usuario_prueba()
    
    print("\n" + "=" * 70)
    print("EJECUTANDO PRUEBAS")
    print("=" * 70)
    
    # Login
    token = test_login()
    if not token:
        print("\n❌ No se pudo autenticar. Verifique el usuario.")
        return 1
    
    # Crear organización
    org_id = test_create_organizacion(token)
    if not org_id:
        print("\n❌ No se pudo crear organización.")
        return 1
    
    # Obtener organización
    test_get_organizacion(token, org_id)
    
    # Ejecutar preprocesamiento (calibración)
    if not test_preprocesamiento(token, org_id):
        print("\n⚠️ Preprocesamiento falló. La simulación puede fallar.")
    
    # Ejecutar simulación
    sim_id = test_simulacion(token, org_id)
    
    if sim_id:
        test_get_simulacion(token, sim_id)
    
    # Obtener dashboard
    test_dashboard(token, org_id)
    
    print("\n" + "=" * 70)
    print("PRUEBAS COMPLETADAS")
    print(f"Organización ID: {org_id}")
    if sim_id:
        print(f"Simulación ID: {sim_id}")
    print("=" * 70)
    
    return 0


if __name__ == "__main__":
    sys.exit(main())