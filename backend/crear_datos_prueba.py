"""
Script de creación de datos de prueba para QA del frontend VoxMi.
Crea:
- 5 empresas (perfiles A, B, C, D, E)
- Usuarios para OAL, Gerentes y Comité
- Datos asociados: comités, CEAL, medidas, actas, hitos, ciclos

Ejecutar después de init_db.py
"""

import sqlite3
import uuid
import json
from datetime import datetime, timedelta
from passlib.context import CryptContext

pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")

# =====================================================
# CONFIGURACIÓN
# =====================================================

DB_PATH = "voxmi.db"
NOW = datetime.now().isoformat()

# Empresas de prueba
EMPRESAS = [
    {
        "id": str(uuid.uuid4()),
        "rut": "76.123.456-7",
        "razon_social": "Empresa A - Ciclo Activo",
        "rubro": "servicios",
        "perfil": "A",
        "dotacion": 150,
        "sector": "servicios"
    },
    {
        "id": str(uuid.uuid4()),
        "rut": "76.234.567-8",
        "razon_social": "Empresa B - Diagnóstico Realizado",
        "rubro": "salud",
        "perfil": "B",
        "dotacion": 80,
        "sector": "salud"
    },
    {
        "id": str(uuid.uuid4()),
        "rut": "76.345.678-9",
        "razon_social": "Empresa C - Comité Activo",
        "rubro": "educacion",
        "perfil": "C",
        "dotacion": 200,
        "sector": "educacion"
    },
    {
        "id": str(uuid.uuid4()),
        "rut": "76.456.789-0",
        "razon_social": "Empresa D - Inicio del Proceso",
        "rubro": "comercio",
        "perfil": "D",
        "dotacion": 45,
        "sector": "comercio"
    },
    {
        "id": str(uuid.uuid4()),
        "rut": "76.567.890-1",
        "razon_social": "Empresa E - Nuevo Ciclo",
        "rubro": "industria",
        "perfil": "E",
        "dotacion": 120,
        "sector": "industria"
    }
]

# CEAL por empresa (solo para perfiles A y B)
CEAL_DATA = {
    "A": {
        "fecha": (datetime.now() - timedelta(days=30)).isoformat(),
        "n_respuestas": 45,
        "estado_riesgo_ct": "alto",
        "puntaje_total": 42,
        "dimensiones": {
            "CT": {"bajo": 15, "medio": 17, "alto": 68},
            "EM": {"bajo": 20, "medio": 25, "alto": 55},
            "RC": {"bajo": 10, "medio": 45, "alto": 45},
            "VU": {"bajo": 8, "medio": 20, "alto": 72},
            "TV": {"bajo": 25, "medio": 35, "alto": 40},
            "CJ": {"bajo": 30, "medio": 40, "alto": 30},
            "QL": {"bajo": 35, "medio": 35, "alto": 30},
            "DP": {"bajo": 40, "medio": 30, "alto": 30},
            "CM": {"bajo": 50, "medio": 30, "alto": 20},
            "IT": {"bajo": 45, "medio": 35, "alto": 20},
            "CR": {"bajo": 50, "medio": 30, "alto": 20},
            "VA": {"bajo": 60, "medio": 25, "alto": 15}
        },
        "factores_protectores": ["CM", "IT", "VA"]
    },
    "B": {
        "fecha": (datetime.now() - timedelta(days=60)).isoformat(),
        "n_respuestas": 32,
        "estado_riesgo_ct": "medio",
        "puntaje_total": 28,
        "dimensiones": {
            "CT": {"bajo": 25, "medio": 30, "alto": 45},
            "EM": {"bajo": 15, "medio": 27, "alto": 58},
            "TV": {"bajo": 20, "medio": 38, "alto": 42},
            "RC": {"bajo": 30, "medio": 40, "alto": 30},
            "VU": {"bajo": 25, "medio": 35, "alto": 40},
            "CJ": {"bajo": 35, "medio": 35, "alto": 30}
        },
        "factores_protectores": ["CJ", "RC"]
    }
}

# Medidas para Empresa A
MEDIDAS_A = [
    {
        "dimension": "CT",
        "descripcion": "Reducir carga de trabajo mediante redistribución de funciones",
        "estado": "ejecucion",
        "fecha_prescripcion": (datetime.now() - timedelta(days=60)).isoformat(),
        "fecha_verificacion_corto": (datetime.now() - timedelta(days=30)).isoformat(),
        "fecha_verificacion_mediano": (datetime.now() + timedelta(days=60)).isoformat(),
        "fecha_verificacion_largo": (datetime.now() + timedelta(days=150)).isoformat(),
        "responsable_nombre": "Juan Pérez",
        "responsable_cargo": "Gerente de RRHH"
    },
    {
        "dimension": "VU",
        "descripcion": "Implementar programa de fortalecimiento de competencias",
        "estado": "ejecucion",
        "fecha_prescripcion": (datetime.now() - timedelta(days=45)).isoformat(),
        "fecha_verificacion_corto": (datetime.now() + timedelta(days=15)).isoformat(),
        "responsable_nombre": "María González",
        "responsable_cargo": "Jefa de Desarrollo"
    },
    {
        "dimension": "EM",
        "descripcion": "Capacitación en manejo de exigencias emocionales",
        "estado": "prescrita",
        "fecha_prescripcion": (datetime.now() - timedelta(days=20)).isoformat(),
        "responsable_nombre": "Carlos López",
        "responsable_cargo": "Coordinador de Bienestar"
    }
]

# Hitos normativos por empresa
HITOS = {
    "A": [
        {"tipo": "prescripcion_medidas", "descripcion": "Prescripción de medidas por OAL", "fecha_requerida": (datetime.now() - timedelta(days=30)).isoformat(), "estado": "cumplido", "fecha_cumplimiento": (datetime.now() - timedelta(days=28)).isoformat()},
        {"tipo": "verificacion_corto", "descripcion": "Verificación plazo corto", "fecha_requerida": (datetime.now() + timedelta(days=15)).isoformat(), "estado": "pendiente", "fecha_cumplimiento": None}
    ],
    "B": [
        {"tipo": "prescripcion_medidas", "descripcion": "Prescripción de medidas por OAL", "fecha_requerida": (datetime.now() - timedelta(days=15)).isoformat(), "estado": "pendiente", "fecha_cumplimiento": None}
    ],
    "C": [
        {"tipo": "constitucion_comite", "descripcion": "Constituir Comité de Aplicación", "fecha_requerida": (datetime.now() - timedelta(days=5)).isoformat(), "estado": "cumplido", "fecha_cumplimiento": (datetime.now() - timedelta(days=3)).isoformat()},
        {"tipo": "aplicar_ceal", "descripcion": "Aplicar cuestionario CEAL-SM", "fecha_requerida": (datetime.now() + timedelta(days=25)).isoformat(), "estado": "pendiente", "fecha_cumplimiento": None}
    ],
    "D": [
        {"tipo": "constitucion_comite", "descripcion": "Constituir Comité de Aplicación", "fecha_requerida": (datetime.now() + timedelta(days=10)).isoformat(), "estado": "pendiente", "fecha_cumplimiento": None}
    ],
    "E": [
        {"tipo": "reevaluacion", "descripcion": "Reevaluación del ciclo", "fecha_requerida": (datetime.now() + timedelta(days=45)).isoformat(), "estado": "pendiente", "fecha_cumplimiento": None}
    ]
}


def cargar_roles(cursor):
    cursor.execute("SELECT id, nombre FROM rol")
    return {r[1]: r[0] for r in cursor.fetchall()}


def crear_organizaciones(cursor, roles):
    org_ids = {}
    for emp in EMPRESAS:
        cursor.execute("""
            INSERT OR IGNORE INTO organizacion 
            (id, rut, razon_social, rubro, dotacion_referencia, created_at, updated_at)
            VALUES (?, ?, ?, ?, ?, ?, ?)
        """, (emp["id"], emp["rut"], emp["razon_social"], emp["rubro"], emp["dotacion"], NOW, NOW))
        org_ids[emp["perfil"]] = emp["id"]
        print(f"✅ Organización: {emp['razon_social']} (Perfil {emp['perfil']})")
    return org_ids


def crear_usuarios(cursor, roles, org_ids):
    # OAL principal
    oal_principal_id = str(uuid.uuid4())
    cursor.execute("""
        INSERT OR IGNORE INTO oal (id, nombre, rut, tipo, created_at)
        VALUES (?, ?, ?, ?, ?)
    """, (oal_principal_id, "Mutual de Seguridad Principal", "99.999.999-9", "mutual", NOW))
    
    # Usuario OAL
    oal_user_id = str(uuid.uuid4())
    cursor.execute("""
        INSERT OR IGNORE INTO usuario 
        (id, email, nombre, password_hash, rol_id, activo, created_at, updated_at)
        VALUES (?, ?, ?, ?, ?, 1, ?, ?)
    """, (oal_user_id, "oal@voxmi.cl", "Administrador OAL", pwd_context.hash("oal123"), roles["super_admin_oal"], NOW, NOW))
    print("✅ Usuario OAL: oal@voxmi.cl / oal123")
    
    # Asociar OAL a sí misma (para que el usuario tenga oal_id)
    cursor.execute("""
        UPDATE usuario SET oal_id = ? WHERE id = ?
    """, (oal_principal_id, oal_user_id))
    
    # Afiliar empresas a la OAL
    for perfil, org_id in org_ids.items():
        cursor.execute("""
            INSERT OR IGNORE INTO oal_afiliada (id, oal_id, organizacion_id, fecha_afiliacion, estado, created_at)
            VALUES (?, ?, ?, ?, ?, ?)
        """, (str(uuid.uuid4()), oal_principal_id, org_id, NOW, "activa", NOW))
    
    # Gerentes empresa
    gerentes = [
        ("gerente.a@voxmi.cl", "Gerente Empresa A", "A"),
        ("gerente.b@voxmi.cl", "Gerente Empresa B", "B"),
        ("gerente.c@voxmi.cl", "Gerente Empresa C", "C"),
        ("gerente.d@voxmi.cl", "Gerente Empresa D", "D"),
        ("gerente.e@voxmi.cl", "Gerente Empresa E", "E")
    ]
    
    for email, nombre, perfil in gerentes:
        cursor.execute("""
            INSERT OR IGNORE INTO usuario 
            (id, email, nombre, password_hash, rol_id, organizacion_id, activo, created_at, updated_at)
            VALUES (?, ?, ?, ?, ?, ?, 1, ?, ?)
        """, (str(uuid.uuid4()), email, nombre, pwd_context.hash("empresa123"), roles["admin_empresa"], org_ids[perfil], NOW, NOW))
        print(f"✅ Gerente {perfil}: {email} / empresa123")
    
    # Comités
    comites = [
        ("comite.a@voxmi.cl", "Representante Comité A", "A"),
        ("comite.b@voxmi.cl", "Representante Comité B", "B"),
        ("comite.c@voxmi.cl", "Representante Comité C", "C")
    ]
    
    for email, nombre, perfil in comites:
        cursor.execute("""
            INSERT OR IGNORE INTO usuario 
            (id, email, nombre, password_hash, rol_id, organizacion_id, activo, created_at, updated_at)
            VALUES (?, ?, ?, ?, ?, ?, 1, ?, ?)
        """, (str(uuid.uuid4()), email, nombre, pwd_context.hash("comite123"), roles["comite_aplicacion"], org_ids[perfil], NOW, NOW))
        print(f"✅ Comité {perfil}: {email} / comite123")


def crear_comite(cursor, org_id, perfil):
    if perfil in ["A", "B", "C", "E"] and perfil != "D":
        comite_id = str(uuid.uuid4())
        fecha_constitucion = (datetime.now() - timedelta(days=90 if perfil == "A" else 60 if perfil == "B" else 30 if perfil == "C" else 15)).isoformat()
        cursor.execute("""
            INSERT OR IGNORE INTO comite_aplicacion 
            (id, organizacion_id, estado, fecha_constitucion, n_miembros_employer, n_miembros_trabajadores, es_paritario, created_at, updated_at)
            VALUES (?, ?, 'constituido', ?, 3, 3, 1, ?, ?)
        """, (comite_id, org_id, fecha_constitucion, NOW, NOW))
        
        if perfil == "A":
            acta_id = str(uuid.uuid4())
            cursor.execute("""
                INSERT OR IGNORE INTO acta_comite 
                (id, comite_id, tipo, numero_acta, fecha_reunion, asistentes, temas_tratados, acuerdos, acta_firmada, created_at)
                VALUES (?, ?, 'ordinaria', 1, ?, 'Juan Pérez, María González, Carlos López', 'Revisión de resultados CEAL', 'Programar medidas de intervención', 1, ?)
            """, (acta_id, comite_id, (datetime.now() - timedelta(days=30)).isoformat(), NOW))
            
            acta2_id = str(uuid.uuid4())
            cursor.execute("""
                INSERT OR IGNORE INTO acta_comite 
                (id, comite_id, tipo, numero_acta, fecha_reunion, asistentes, temas_tratados, acuerdos, acta_firmada, created_at)
                VALUES (?, ?, 'extraordinaria', 2, ?, 'Juan Pérez, María González', 'Seguimiento de medidas', 'Avance satisfactorio', 1, ?)
            """, (acta2_id, comite_id, (datetime.now() - timedelta(days=15)).isoformat(), NOW))
        
        print(f"  📋 Comité creado para perfil {perfil}")
        return comite_id
    return None


def crear_ceal(cursor, org_id, perfil):
    if perfil in ["A", "B"]:
        data = CEAL_DATA[perfil]
        aplicacion_id = str(uuid.uuid4())
        cursor.execute("""
            INSERT OR IGNORE INTO ceal_sm_aplicacion 
            (id, organizacion_id, fecha_aplicacion, n_respuestas, estado_riesgo_ct, puntaje_total, created_at)
            VALUES (?, ?, ?, ?, ?, ?, ?)
        """, (aplicacion_id, org_id, data["fecha"], data["n_respuestas"], data["estado_riesgo_ct"], data["puntaje_total"], NOW))
        
        for dim, valores in data["dimensiones"].items():
            cursor.execute("""
                INSERT OR IGNORE INTO ceal_sm_dimension_normativo 
                (id, aplicacion_id, dimension, pct_riesgo_bajo, pct_riesgo_medio, pct_riesgo_alto, puntaje_asignado, created_at)
                VALUES (?, ?, ?, ?, ?, ?, ?, ?)
            """, (str(uuid.uuid4()), aplicacion_id, dim, valores["bajo"], valores["medio"], valores["alto"], int(valores["alto"] * 5 / 100), NOW))
        
        for dim in data["factores_protectores"]:
            cursor.execute("""
                INSERT OR IGNORE INTO ceal_sm_factor_protector 
                (id, aplicacion_id, dimension, porcentaje_riesgo_bajo, created_at)
                VALUES (?, ?, ?, ?, ?)
            """, (str(uuid.uuid4()), aplicacion_id, dim, data["dimensiones"][dim]["bajo"], NOW))
        
        print(f"  📊 CEAL creado para perfil {perfil} (riesgo {data['estado_riesgo_ct']})")
        return aplicacion_id
    return None


def crear_medidas(cursor, org_id, perfil):
    if perfil == "A":
        for m in MEDIDAS_A:
            medida_id = str(uuid.uuid4())
            cursor.execute("""
                INSERT OR IGNORE INTO medida_intervencion 
                (id, organizacion_id, dimension, descripcion, estado, fecha_prescripcion, fecha_verificacion_corto, fecha_verificacion_mediano, fecha_verificacion_largo, responsable_nombre, responsable_cargo, origen, created_at, updated_at)
                VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, 'oal', ?, ?)
            """, (medida_id, org_id, m["dimension"], m["descripcion"], m["estado"], m["fecha_prescripcion"], m.get("fecha_verificacion_corto"), m.get("fecha_verificacion_mediano"), m.get("fecha_verificacion_largo"), m["responsable_nombre"], m["responsable_cargo"], NOW, NOW))
            print(f"  📝 Medida creada para perfil {perfil}: {m['dimension']} - {m['estado']}")
    return None


def crear_hitos(cursor, org_id, perfil):
    if perfil in HITOS:
        for h in HITOS[perfil]:
            cursor.execute("""
                INSERT OR IGNORE INTO hito_normativo 
                (id, organizacion_id, tipo, descripcion, fecha_requerida, fecha_cumplimiento, estado, created_at)
                VALUES (?, ?, ?, ?, ?, ?, ?, ?)
            """, (str(uuid.uuid4()), org_id, h["tipo"], h["descripcion"], h["fecha_requerida"], h["fecha_cumplimiento"], h["estado"], NOW))
        print(f"  📅 Hitos creados para perfil {perfil}")


def crear_ciclo_vigilancia(cursor, org_id, perfil):
    if perfil == "A":
        ciclo_id = str(uuid.uuid4())
        cursor.execute("""
            INSERT OR IGNORE INTO ciclo_vigilancia 
            (id, organizacion_id, numero_ciclo, fecha_inicio, estado, created_at, updated_at)
            VALUES (?, ?, 1, ?, 'activo', ?, ?)
        """, (ciclo_id, org_id, (datetime.now() - timedelta(days=180)).isoformat(), NOW, NOW))
        print(f"  🔄 Ciclo de vigilancia activo para perfil {perfil}")
    elif perfil == "E":
        ciclo_anterior = str(uuid.uuid4())
        cursor.execute("""
            INSERT OR IGNORE INTO ciclo_vigilancia 
            (id, organizacion_id, numero_ciclo, fecha_inicio, fecha_fin, estado, egreso_programa, created_at, updated_at)
            VALUES (?, ?, 1, ?, ?, 'cerrado', 1, ?, ?)
        """, (ciclo_anterior, org_id, (datetime.now() - timedelta(days=400)).isoformat(), (datetime.now() - timedelta(days=60)).isoformat(), NOW, NOW))
        
        ciclo_nuevo = str(uuid.uuid4())
        cursor.execute("""
            INSERT OR IGNORE INTO ciclo_vigilancia 
            (id, organizacion_id, numero_ciclo, fecha_inicio, estado, created_at, updated_at)
            VALUES (?, ?, 2, ?, 'activo', ?, ?)
        """, (ciclo_nuevo, org_id, (datetime.now() - timedelta(days=15)).isoformat(), NOW, NOW))
        print(f"  🔄 Nuevo ciclo (N°2) para perfil {perfil}")


def main():
    print("\n" + "=" * 60)
    print("CREACIÓN DE DATOS DE PRUEBA VOXMi")
    print("=" * 60 + "\n")
    
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    cursor = conn.cursor()
    
    roles = cargar_roles(cursor)
    print(f"Roles disponibles: {list(roles.keys())}\n")
    
    org_ids = crear_organizaciones(cursor, roles)
    print("")
    
    crear_usuarios(cursor, roles, org_ids)
    print("")
    
    for perfil, org_id in org_ids.items():
        print(f"\n📌 Procesando Perfil {perfil}:")
        crear_comite(cursor, org_id, perfil)
        crear_ceal(cursor, org_id, perfil)
        crear_medidas(cursor, org_id, perfil)
        crear_hitos(cursor, org_id, perfil)
        crear_ciclo_vigilancia(cursor, org_id, perfil)
    
    conn.commit()
    conn.close()
    
    print("\n" + "=" * 60)
    print("✅ DATOS DE PRUEBA CREADOS CORRECTAMENTE")
    print("=" * 60)
    print("\nResumen de usuarios para QA:")
    print("  🔹 OAL:          oal@voxmi.cl / oal123")
    print("  🔹 Gerente A:    gerente.a@voxmi.cl / empresa123  (Perfil A - Ciclo activo)")
    print("  🔹 Gerente B:    gerente.b@voxmi.cl / empresa123  (Perfil B - Diagnóstico)")
    print("  🔹 Gerente C:    gerente.c@voxmi.cl / empresa123  (Perfil C - Comité activo)")
    print("  🔹 Gerente D:    gerente.d@voxmi.cl / empresa123  (Perfil D - Sin comité)")
    print("  🔹 Gerente E:    gerente.e@voxmi.cl / empresa123  (Perfil E - Nuevo ciclo)")
    print("  🔹 Comité A:     comite.a@voxmi.cl / comite123")
    print("  🔹 Comité B:     comite.b@voxmi.cl / comite123")
    print("  🔹 Comité C:     comite.c@voxmi.cl / comite123")
    print("\n✅ Listo para QA del frontend")


if __name__ == "__main__":
    main()