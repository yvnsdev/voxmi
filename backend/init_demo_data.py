# -*- coding: utf-8 -*-
"""
Inicialización de datos demo para las 5 empresas.
Sprint 18 — Versión definitiva para demo end-to-end.

Genera:
- Centros de costo (14)
- Trabajadores (595) vinculados a centros
- Respuestas CEAL-SM (380) con perfiles de riesgo definidos
- Datos económicos y siniestralidad
- Medidas, ciclos, comités, alertas
- Hitos normativos para estado de cumplimiento
- Calibración ML y simulación ABM
"""

import sqlite3
import os
import uuid
import random
from datetime import datetime

# ============================================================================
# CONFIGURACIÓN GLOBAL
# ============================================================================

DB = os.getenv("VOXMI_DB_PATH", "voxmi.db")
AHORA = datetime.now().isoformat()
random.seed(42)

def _hash_password(password: str) -> str:
    """Delega el hashing a la capa de auth para reutilizar el backend configurado."""
    from app.api.routes.auth import hash_password
    return hash_password(password)

# IDs fijos de las empresas
EMPRESAS = {
    "A": "aadc8505-fa4a-4749-aa9a-4406817cb670",
    "B": "0cc27751-4678-4a20-a708-26805978c6bb",
    "C": "31661ac5-48f2-4672-a38c-3229e4fc8a9d",
    "D": "bfe7e03e-0092-4d31-abcd-bfe69ad8f947",
    "E": "f38c2952-b6cb-4de9-8202-525014414a76",
}

# ============================================================================
# 1. LIMPIEZA DE DATOS EXISTENTES
# ============================================================================

def limpiar_datos(cursor):
    """Elimina datos existentes en orden correcto por claves foráneas.
    Solo borra tablas que realmente existen en el esquema actual."""
    tablas_deseadas = [
        'evolucion_mensual', 'simulacion', 'prediction_abm',
        'respuesta_micropulso', 'link_micropulso', 'programacion_micropulso',
        'micropulso_agregado', 'validacion_abm_micropulso',
        'ceal_sm_respuesta', 'ceal_sm_dimension_normativo',
        'ceal_sm_aplicacion', 'trabajador', 'centro_costo',
        'medida_intervencion', 'medida_historial', 'ciclo_vigilancia',
        'etapa_ciclo', 'comite_miembro', 'acta_comite', 'comite_aplicacion',
        'alerta', 'datos_siniestralidad_empresa', 'datos_economicos_organizacion',
        'calibracion', 'oal_afiliada', 'hito_normativo'
    ]
    # Obtener tablas que realmente existen en la BD
    cursor.execute("SELECT name FROM sqlite_master WHERE type='table'")
    tablas_existentes = {row[0] for row in cursor.fetchall()}
    for tabla in tablas_deseadas:
        if tabla in tablas_existentes:
            cursor.execute(f"DELETE FROM {tabla}")
        else:
            print(f"  [skip] tabla '{tabla}' no existe en este esquema")
    print("  Datos eliminados")

# ============================================================================
# 2. CENTROS DE COSTO Y TRABAJADORES
# ============================================================================

CENTROS_CONFIG = {
    "A": [("Oficina Central", 60), ("Terreno", 50), ("Comercial", 40)],
    "B": [("Clinica", 40), ("Administracion", 25), ("Urgencias", 15)],
    "C": [("Docentes", 100), ("Administrativos", 60), ("Auxiliares", 40)],
    "D": [("Tienda Principal", 30), ("Bodega", 15)],
    "E": [("Planta", 70), ("Mantenimiento", 30), ("Oficina Tecnica", 20)],
}

PERFILES_SECTOR = {"A": "servicios", "B": "salud", "C": "educacion", "D": "comercio", "E": "industria"}

def get_carga_base(nombre):
    if 'Urgencias' in nombre: return 0.85
    if 'Terreno' in nombre: return 0.75
    if 'Clinica' in nombre or 'Docentes' in nombre or 'Planta' in nombre: return 0.70
    if 'Comercial' in nombre or 'Mantenimiento' in nombre: return 0.65
    if 'Auxiliares' in nombre or 'Tienda' in nombre: return 0.55
    if 'Oficina' in nombre or 'Administr' in nombre or 'Tecnica' in nombre or 'Bodega' in nombre: return 0.45
    return 0.50

def crear_centros_y_trabajadores(cursor):
    """Crea centros de costo y trabajadores asociados."""
    centros_ids = {}
    total_trabajadores = 0
    
    for emp_key, centros in CENTROS_CONFIG.items():
        org_id = EMPRESAS[emp_key]
        for nombre, dotacion in centros:
            codigo = nombre[:3].upper().replace(" ", "") + "_" + emp_key
            perfil = PERFILES_SECTOR[emp_key]
            carga = get_carga_base(nombre)
            centro_id = str(uuid.uuid4())
            
            cursor.execute("""
                INSERT INTO centro_costo (id, organizacion_id, codigo, nombre, perfil_puesto, carga_base, dotacion, created_at, updated_at)
                VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
            """, (centro_id, org_id, codigo, nombre, perfil, carga, dotacion, AHORA, AHORA))
            
            centros_ids[(emp_key, nombre)] = centro_id
            
            for i in range(dotacion):
                worker_id = str(uuid.uuid4())
                email = f"trab_{emp_key}_{codigo}_{i}@demo.cl"
                hash_id = str(uuid.uuid4())
                cursor.execute("""
                    INSERT INTO trabajador (id, organizacion_id, centro_costo_id, email, hash_id, activo, created_at, updated_at)
                    VALUES (?, ?, ?, ?, ?, 1, ?, ?)
                """, (worker_id, org_id, centro_id, email, hash_id, AHORA, AHORA))
            
            total_trabajadores += dotacion
            print(f"  {emp_key} - {nombre}: {dotacion} trabajadores")
    
    print(f"  Total trabajadores: {total_trabajadores}")
    return centros_ids

# ============================================================================
# 3. APLICACIONES CEAL-SM
# ============================================================================

def crear_aplicaciones_ceal(cursor):
    """Crea aplicaciones CEAL-SM para cada empresa."""
    aplicaciones = {}
    n_respuestas = {"A": 135, "B": 80, "C": 120, "D": 45, "E": 0}
    
    for emp_key, org_id in EMPRESAS.items():
        app_id = str(uuid.uuid4())
        fecha = "2026-03-15T10:00:00" if emp_key != "E" else "2026-01-15T10:00:00"
        cursor.execute("""
            INSERT INTO ceal_sm_aplicacion (id, organizacion_id, fecha_aplicacion, n_respuestas, created_at)
            VALUES (?, ?, ?, ?, ?)
        """, (app_id, org_id, fecha, n_respuestas[emp_key], AHORA))
        aplicaciones[emp_key] = app_id
        print(f"  Empresa {emp_key}: app_id={app_id[:8]}..., {n_respuestas[emp_key]} respuestas")
    
    return aplicaciones

# ============================================================================
# 4. PERFILES Y RANGOS CEAL-SM
# ============================================================================

RANGOS = {
    "CT": {"bajo": (0, 1), "medio": (2, 4), "alto": (10, 12)},
    "EM": {"bajo": (0, 1), "medio": (2, 5), "alto": (10, 12)},
    "DP": {"bajo": (0, 1), "medio": (2, 5), "alto": (6, 12)},
    "RC": {"bajo": (10, 32), "medio": (5, 9), "alto": (0, 4)},
    "CR": {"bajo": (0, 2), "medio": (3, 5), "alto": (6, 12)},
    "QL": {"bajo": (8, 16), "medio": (4, 8), "alto": (0, 3)},
    "CM": {"bajo": (5, 16), "medio": (2, 5), "alto": (0, 1)},
    "IT": {"bajo": (0, 2), "medio": (3, 5), "alto": (6, 12)},
    "TV": {"bajo": (0, 2), "medio": (3, 5), "alto": (6, 12)},
    "CJ": {"bajo": (13, 28), "medio": (8, 12), "alto": (0, 7)},
    "VU": {"bajo": (1, 6), "medio": (7, 11), "alto": (12, 24)},
    "VA": {"bajo": (0, 0), "medio": (1, 14), "alto": (15, 28)},
}

DIMS = ["CT", "EM", "DP", "RC", "CR", "QL", "CM", "IT", "TV", "CJ", "VU", "VA"]
DIMS_INVERTIDAS = {"RC", "CJ", "QL"}

PERFILES_EMPRESA = {
    "A": {
        "CT": "alto", "EM": "alto", "DP": "medio", "RC": "alto",
        "CR": "alto", "QL": "alto", "CM": "bajo", "IT": "alto",
        "TV": "alto", "CJ": "alto", "VU": "alto", "VA": "bajo"
    },
    "B": {
        "CT": "medio", "EM": "alto", "DP": "medio", "RC": "alto",
        "CR": "medio", "QL": "bajo", "CM": "medio", "IT": "medio",
        "TV": "alto", "CJ": "bajo", "VU": "alto", "VA": "medio"
    },
    "C": {
        "CT": "bajo", "EM": "bajo", "DP": "alto", "RC": "alto",
        "CR": "bajo", "QL": "alto", "CM": "alto", "IT": "bajo",
        "TV": "medio", "CJ": "alto", "VU": "bajo", "VA": "bajo"
    },
    "D": {
        "CT": "alto", "EM": "medio", "DP": "bajo", "RC": "alto",
        "CR": "alto", "QL": "alto", "CM": "medio", "IT": "alto",
        "TV": "alto", "CJ": "alto", "VU": "alto", "VA": "alto"
    },
    "E": {
        "CT": "medio", "EM": "medio", "DP": "medio", "RC": "bajo",
        "CR": "medio", "QL": "medio", "CM": "alto", "IT": "bajo",
        "TV": "medio", "CJ": "medio", "VU": "medio", "VA": "bajo"
    },
}

DISTRIBUCION_NIVELES = {
    "A": {"alto": 0.70, "medio": 0.20, "bajo": 0.10},
    "B": {"alto": 0.45, "medio": 0.35, "bajo": 0.20},
    "C": {"alto": 0.10, "medio": 0.25, "bajo": 0.65},
    "D": {"alto": 0.75, "medio": 0.15, "bajo": 0.10},
    "E": {"alto": 0.30, "medio": 0.40, "bajo": 0.30},
}

# ============================================================================
# 5. RESPUESTAS CEAL-SM
# ============================================================================

def crear_respuestas_ceal(cursor, aplicaciones, centros_ids):
    """Genera respuestas CEAL-SM vinculadas a trabajadores."""
    n_respuestas = {"A": 135, "B": 80, "C": 120, "D": 45}
    
    for emp_key in ["A", "B", "C", "D"]:
        app_id = aplicaciones[emp_key]
        perfil_base = PERFILES_EMPRESA[emp_key]
        distribucion = DISTRIBUCION_NIVELES[emp_key]
        n = n_respuestas[emp_key]
        
        cursor.execute('SELECT id FROM trabajador WHERE organizacion_id = ?', (EMPRESAS[emp_key],))
        trabajadores = [row[0] for row in cursor.fetchall()]
        
        if len(trabajadores) < n:
            n = len(trabajadores)
        
        trabajadores_seleccionados = random.sample(trabajadores, n) if len(trabajadores) >= n else trabajadores
        
        print(f"  Empresa {emp_key}: generando {n} respuestas vinculadas...")
        
        for worker_id in trabajadores_seleccionados:
            r = random.random()
            if r < distribucion["alto"]:
                nivel_trabajador = "alto"
            elif r < distribucion["alto"] + distribucion["medio"]:
                nivel_trabajador = "medio"
            else:
                nivel_trabajador = "bajo"
            
            puntajes = {}
            niveles = {}
            
            for dim in DIMS:
                nivel_base = perfil_base[dim]
                
                if dim in DIMS_INVERTIDAS and nivel_base == "alto":
                    if dim == "RC" or dim == "CJ":
                        puntaje = random.randint(0, 2)
                    else:
                        puntaje = random.randint(0, 1)
                    nivel_dim = "alto"
                else:
                    if nivel_trabajador == "alto":
                        if random.random() < 0.2:
                            nivel_dim = "alto"
                        else:
                            nivel_dim = nivel_base
                    elif nivel_trabajador == "medio":
                        if random.random() < 0.15:
                            nivel_dim = "alto"
                        elif random.random() < 0.2:
                            nivel_dim = "bajo"
                        else:
                            nivel_dim = nivel_base
                    else:
                        if random.random() < 0.15:
                            nivel_dim = "medio"
                        else:
                            nivel_dim = nivel_base
                    
                    rango = RANGOS[dim][nivel_dim]
                    puntaje = random.randint(rango[0], rango[1])
                
                puntajes[dim] = puntaje
                niveles[dim] = nivel_dim
            
            cursor.execute("""
                INSERT INTO ceal_sm_respuesta (
                    id, aplicacion_id, trabajador_id, unidad_geografica, ocupacion, departamento,
                    ct_puntaje, em_puntaje, dp_puntaje, rc_puntaje, cr_puntaje,
                    ql_puntaje, cm_puntaje, it_puntaje, tv_puntaje, cj_puntaje,
                    vu_puntaje, va_puntaje,
                    ct_nivel, em_nivel, dp_nivel, rc_nivel, cr_nivel,
                    ql_nivel, cm_nivel, it_nivel, tv_nivel, cj_nivel,
                    vu_nivel, va_nivel,
                    created_at
                ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            """, (
                str(uuid.uuid4()), app_id, worker_id, "", "", "",
                puntajes["CT"], puntajes["EM"], puntajes["DP"], puntajes["RC"], puntajes["CR"],
                puntajes["QL"], puntajes["CM"], puntajes["IT"], puntajes["TV"], puntajes["CJ"],
                puntajes["VU"], puntajes["VA"],
                niveles["CT"], niveles["EM"], niveles["DP"], niveles["RC"], niveles["CR"],
                niveles["QL"], niveles["CM"], niveles["IT"], niveles["TV"], niveles["CJ"],
                niveles["VU"], niveles["VA"],
                AHORA
            ))
        
        print(f"    Generadas {n} respuestas vinculadas")
        
        for dim in DIMS:
            col_nivel = f"{dim.lower()}_nivel"
            cursor.execute(f"""
                SELECT 
                    COUNT(CASE WHEN {col_nivel} = 'bajo' THEN 1 END),
                    COUNT(CASE WHEN {col_nivel} = 'medio' THEN 1 END),
                    COUNT(CASE WHEN {col_nivel} = 'alto' THEN 1 END),
                    COUNT(*)
                FROM ceal_sm_respuesta WHERE aplicacion_id = ?
            """, (app_id,))
            
            bajos, medios, altos, total = cursor.fetchone()
            
            if total > 0:
                pct_bajo = round(bajos * 100 / total)
                pct_medio = round(medios * 100 / total)
                pct_alto = round(altos * 100 / total)
                
                cursor.execute("""
                    INSERT INTO ceal_sm_dimension_normativo (
                        id, aplicacion_id, dimension,
                        pct_riesgo_bajo, pct_riesgo_medio, pct_riesgo_alto,
                        created_at
                    ) VALUES (?, ?, ?, ?, ?, ?, ?)
                """, (str(uuid.uuid4()), app_id, dim, pct_bajo, pct_medio, pct_alto, AHORA))
        
        cursor.execute("SELECT AVG(pct_riesgo_alto) FROM ceal_sm_dimension_normativo WHERE aplicacion_id = ?", (app_id,))
        avg_pct_alto = cursor.fetchone()[0] or 0
        
        if avg_pct_alto >= 50:
            estado_general = "alto"
        elif avg_pct_alto >= 25:
            estado_general = "medio"
        else:
            estado_general = "bajo"
        
        cursor.execute("UPDATE ceal_sm_aplicacion SET estado_riesgo_ct = ?, puntaje_total = ? WHERE id = ?",
                       (estado_general, int(avg_pct_alto), app_id))
        
        print(f"    Estado CEAL: {estado_general} (promedio alto: {avg_pct_alto:.1f}%)")

# ============================================================================
# 6. ASOCIAR EMPRESAS AL OAL
# ============================================================================

def asociar_empresas_al_oal(cursor):
    """Asocia todas las empresas al OAL por defecto."""
    print("\n2.5 ASOCIANDO EMPRESAS AL OAL...")
    
    cursor.execute("SELECT id FROM oal LIMIT 1")
    oal_row = cursor.fetchone()
    if oal_row:
        oal_id = oal_row[0]
        for emp_key, org_id in EMPRESAS.items():
            cursor.execute("""
                INSERT OR IGNORE INTO oal_afiliada (id, oal_id, organizacion_id, fecha_afiliacion, estado, created_at)
                VALUES (?, ?, ?, ?, 'activa', ?)
            """, (str(uuid.uuid4()), oal_id, org_id, AHORA, AHORA))
        print(f"  Asociadas {len(EMPRESAS)} empresas al OAL")
    else:
        print("  No se encontró OAL - omitiendo")


# ============================================================================
# 6b. USUARIOS DEMO
# ============================================================================

def crear_usuarios_demo(cursor):
    """Crea usuarios demo de acceso para OAL, gerentes y comités."""
    cursor.execute("SELECT id, nombre FROM rol")
    roles = {row[1]: row[0] for row in cursor.fetchall()}

    required = {"super_admin_oal", "admin_empresa", "comite_aplicacion"}
    faltantes = required - set(roles.keys())
    if faltantes:
        print(f"  [skip] roles faltantes para crear usuarios: {sorted(faltantes)}")
        return

    oal_id = "a7c2b7ee-6b82-4e1e-9f42-6a89ac7f4d10"
    cursor.execute(
        """
        INSERT INTO oal (id, nombre, rut, tipo, region, created_at)
        VALUES (?, ?, ?, ?, ?, ?)
        ON CONFLICT(id) DO UPDATE SET
            nombre=excluded.nombre,
            rut=excluded.rut,
            tipo=excluded.tipo,
            region=excluded.region
        """,
        (oal_id, "Mutual de Seguridad Principal", "99.999.999-9", "mutual", "RM", AHORA),
    )

    for org_id in EMPRESAS.values():
        cursor.execute(
            """
            INSERT OR IGNORE INTO oal_afiliada (id, oal_id, organizacion_id, fecha_afiliacion, estado, created_at)
            VALUES (?, ?, ?, ?, 'activa', ?)
            """,
            (str(uuid.uuid4()), oal_id, org_id, AHORA, AHORA),
        )

    usuarios = [
        ("oal@voxmi.cl", "Administrador OAL", "oal123", "super_admin_oal", None, oal_id),
        ("gerente.a@voxmi.cl", "Gerente Empresa A", "empresa123", "admin_empresa", EMPRESAS["A"], None),
        ("gerente.b@voxmi.cl", "Gerente Empresa B", "empresa123", "admin_empresa", EMPRESAS["B"], None),
        ("gerente.c@voxmi.cl", "Gerente Empresa C", "empresa123", "admin_empresa", EMPRESAS["C"], None),
        ("gerente.d@voxmi.cl", "Gerente Empresa D", "empresa123", "admin_empresa", EMPRESAS["D"], None),
        ("gerente.e@voxmi.cl", "Gerente Empresa E", "empresa123", "admin_empresa", EMPRESAS["E"], None),
        ("comite.a@voxmi.cl", "Comité Empresa A", "comite123", "comite_aplicacion", EMPRESAS["A"], None),
        ("comite.b@voxmi.cl", "Comité Empresa B", "comite123", "comite_aplicacion", EMPRESAS["B"], None),
        ("comite.c@voxmi.cl", "Comité Empresa C", "comite123", "comite_aplicacion", EMPRESAS["C"], None),
    ]

    for email, nombre, password, rol, org_id, user_oal_id in usuarios:
        user_id = str(uuid.uuid4())
        password_hash = _hash_password(password)
        cursor.execute(
            """
            INSERT INTO usuario (
                id, email, nombre, password_hash, rol_id,
                organizacion_id, oal_id, activo, refresh_token,
                created_at, updated_at
            ) VALUES (?, ?, ?, ?, ?, ?, ?, 1, NULL, ?, ?)
            ON CONFLICT(email) DO UPDATE SET
                nombre=excluded.nombre,
                password_hash=excluded.password_hash,
                rol_id=excluded.rol_id,
                organizacion_id=excluded.organizacion_id,
                oal_id=excluded.oal_id,
                activo=1,
                updated_at=excluded.updated_at
            """,
            (user_id, email, nombre, password_hash, roles[rol], org_id, user_oal_id, AHORA, AHORA),
        )

    print("  Usuarios demo creados/actualizados:")
    print("    OAL: oal@voxmi.cl / oal123")
    print("    Gerentes: gerente.[a-e]@voxmi.cl / empresa123")
    print("    Comités: comite.[a-c]@voxmi.cl / comite123")


# ============================================================================
# 7. SINIESTRALIDAD Y DATOS ECONÓMICOS
# ============================================================================

def crear_siniestralidad_economicos(cursor):
    """Crea datos de siniestralidad y económicos por empresa."""
    
    siniestralidad = {"A": 18, "B": 12, "C": 8, "D": 22, "E": 10}
    for emp, dias in siniestralidad.items():
        cursor.execute("""
            INSERT INTO datos_siniestralidad_empresa (id, organizacion_id, periodo, dias_perdidos, tasa_siniestralidad, n_accidentes, created_at)
            VALUES (?, ?, ?, ?, ?, ?, ?)
        """, (str(uuid.uuid4()), EMPRESAS[emp], "2026-03", dias, 0.03, 0, AHORA))
    
    datos_economicos = {"A": 5000000, "B": 3500000, "C": 4200000, "D": 2800000, "E": 3800000}
    for emp, masa in datos_economicos.items():
        cursor.execute("""
            INSERT INTO datos_economicos_organizacion (id, organizacion_id, masa_salarial_anual, salario_promedio_mensual, fecha_actualizacion, fuente, created_at)
            VALUES (?, ?, ?, ?, ?, ?, ?)
        """, (str(uuid.uuid4()), EMPRESAS[emp], masa, masa//12, AHORA, "demo", AHORA))
    
    print("  5 empresas registradas")

# ============================================================================
# 8. MEDIDAS DE INTERVENCIÓN
# ============================================================================

def crear_medidas(cursor):
    """Crea medidas de intervención para Empresas A y D."""
    
    medidas_a = [
        ("Rotación de horarios", "CT", "verificada", "2026-01-15", "2026-04-15"),
        ("Pausas activas programadas", "EM", "ejecucion", "2026-03-01", "2026-06-15"),
        ("Capacitación en liderazgo", "QL", "propuesta", "2026-04-01", None),
    ]
    for desc, dim, estado, fp, fv in medidas_a:
        cursor.execute("""
            INSERT INTO medida_intervencion (id, organizacion_id, dimension, descripcion, origen, estado, fecha_prescripcion, fecha_verificacion_corto, created_at, updated_at)
            VALUES (?, ?, ?, ?, 'comite', ?, ?, ?, ?, ?)
        """, (str(uuid.uuid4()), EMPRESAS["A"], dim, desc, estado, fp, fv, AHORA, AHORA))
    
    medidas_d = [
        ("Protocolo anti-acoso", "VA", "ejecucion", "2026-02-01", "2026-05-15"),
        ("Rediseño de cargas", "CT", "verificada", "2025-11-15", "2026-02-15"),
    ]
    for desc, dim, estado, fp, fv in medidas_d:
        cursor.execute("""
            INSERT INTO medida_intervencion (id, organizacion_id, dimension, descripcion, origen, estado, fecha_prescripcion, fecha_verificacion_corto, created_at, updated_at)
            VALUES (?, ?, ?, ?, 'comite', ?, ?, ?, ?, ?)
        """, (str(uuid.uuid4()), EMPRESAS["D"], dim, desc, estado, fp, fv, AHORA, AHORA))
    
    print("  Empresa A: 3 medidas, Empresa D: 2 medidas")

# ============================================================================
# 9. CICLOS DE VIGILANCIA Y COMITÉS
# ============================================================================

def crear_ciclos_y_comites(cursor):
    """Crea ciclos de vigilancia y comités."""
    
    for emp_key in ["A", "B", "C", "D", "E"]:
        ciclo_id = str(uuid.uuid4())
        fecha_inicio = "2025-03-15" if emp_key in ["A", "B", "C"] else "2026-01-15"
        cursor.execute("""
            INSERT INTO ciclo_vigilancia (id, organizacion_id, numero_ciclo, fecha_inicio, estado, created_at, updated_at)
            VALUES (?, ?, 1, ?, 'en_curso', ?, ?)
        """, (ciclo_id, EMPRESAS[emp_key], fecha_inicio, AHORA, AHORA))
        
        etapas = [
            ("constitucion_comite", "completada"),
            ("planificacion", "completada"),
            ("aplicacion_ceal", "completada" if emp_key in ["A", "B", "C", "D"] else "pendiente"),
            ("analisis_participativo", "completada" if emp_key in ["A", "B", "D"] else "pendiente"),
            ("prescripcion_medidas", "completada" if emp_key in ["A", "D"] else "pendiente"),
            ("implementacion", "en_curso" if emp_key in ["A", "D"] else "pendiente"),
            ("verificacion", "pendiente"),
        ]
        for etapa, estado in etapas:
            cursor.execute("""
                INSERT INTO etapa_ciclo (id, ciclo_id, etapa, fecha_inicio, estado, created_at)
                VALUES (?, ?, ?, ?, ?, ?)
            """, (str(uuid.uuid4()), ciclo_id, etapa, fecha_inicio, estado, AHORA))
    
    for emp_key in ["A", "B", "C", "D"]:
        comite_id = str(uuid.uuid4())
        cursor.execute("""
            INSERT INTO comite_aplicacion (id, organizacion_id, estado, fecha_constitucion, n_miembros_employer, n_miembros_trabajadores, es_paritario, created_at, updated_at)
            VALUES (?, ?, 'activo', '2025-03-01', 3, 3, 1, ?, ?)
        """, (comite_id, EMPRESAS[emp_key], AHORA, AHORA))
        
        miembros = [
            ("Presidente RRHH", "empleador", "presidente"),
            ("Secretario", "empleador", "secretario"),
            ("Prevencionista", "empleador", "miembro"),
            ("Rep. Sindical 1", "trabajador", "miembro"),
            ("Rep. Sindical 2", "trabajador", "miembro"),
            ("Rep. Trabajadores", "trabajador", "miembro"),
        ]
        for nombre, tipo, cargo in miembros:
            cursor.execute("""
                INSERT INTO comite_miembro (id, comite_id, nombre, tipo, cargo, fecha_incorporacion, created_at)
                VALUES (?, ?, ?, ?, ?, ?, ?)
            """, (str(uuid.uuid4()), comite_id, nombre, tipo, cargo, AHORA, AHORA))
        
        if emp_key in ["A", "D"]:
            for i in range(2):
                cursor.execute("""
                    INSERT INTO acta_comite (id, comite_id, tipo, numero_acta, fecha_reunion, quorum_alcanzado, created_at)
                    VALUES (?, ?, 'ordinaria', ?, ?, 1, ?)
                """, (str(uuid.uuid4()), comite_id, i+1, f"2025-{3+i*3:02d}-15", AHORA))
    
    print("  Ciclos: 5 empresas, Comités: 4 empresas")

# ============================================================================
# 10. ALERTAS
# ============================================================================

def crear_alertas(cursor):
    """Crea alertas para empresas con riesgos detectados."""
    alertas = [
        ("A", "riesgo_alto", "CT y VU requieren atención prioritaria"),
        ("B", "medidas_pendientes", "La OAL debe prescribir medidas"),
        ("D", "riesgo_critico", "VA y CT en nivel crítico - R4 normativo"),
    ]
    for emp_key, tipo, desc in alertas:
        cursor.execute("""
            INSERT INTO alerta (id, organizacion_id, tipo_alerta_id, detalle_json, estado, fecha_generacion, created_at)
            VALUES (?, ?, ?, ?, 'activa', ?, ?)
        """, (str(uuid.uuid4()), EMPRESAS[emp_key], tipo, desc, AHORA, AHORA))
    print(f"  {len(alertas)} alertas")

# ============================================================================
# 11. HITOS NORMATIVOS (ESTADO DE CUMPLIMIENTO)
# ============================================================================

def crear_hitos_normativos(cursor):
    """Crea hitos normativos para el estado de cumplimiento."""
    print("\n11. CREANDO HITOS NORMATIVOS...")
    
    hitos_por_empresa = {
        "A": [
            {"tipo": "constitucion_comite", "descripcion": "Constituir Comité de Aplicación", "fecha_requerida": "2025-04-15", "estado": "completado", "fecha_cumplimiento": "2025-03-28"},
            {"tipo": "planificacion", "descripcion": "Planificar la aplicación del CEAL-SM", "fecha_requerida": "2025-05-01", "estado": "completado", "fecha_cumplimiento": "2025-04-20"},
            {"tipo": "aplicacion_ceal", "descripcion": "Aplicar cuestionario CEAL-SM", "fecha_requerida": "2025-06-30", "estado": "completado", "fecha_cumplimiento": "2026-03-15"},
            {"tipo": "analisis_participativo", "descripcion": "Realizar análisis participativo", "fecha_requerida": "2025-08-15", "estado": "completado", "fecha_cumplimiento": "2026-04-10"},
            {"tipo": "prescripcion_medidas", "descripcion": "Prescribir medidas correctivas", "fecha_requerida": "2025-10-01", "estado": "completado", "fecha_cumplimiento": "2026-04-01"},
            {"tipo": "verificacion_corto", "descripcion": "Verificar medidas (plazo corto)", "fecha_requerida": "2026-07-15", "estado": "pendiente", "fecha_cumplimiento": None},
        ],
        "B": [
            {"tipo": "constitucion_comite", "descripcion": "Constituir Comité de Aplicación", "fecha_requerida": "2025-04-15", "estado": "completado", "fecha_cumplimiento": "2025-04-01"},
            {"tipo": "aplicacion_ceal", "descripcion": "Aplicar cuestionario CEAL-SM", "fecha_requerida": "2025-06-30", "estado": "completado", "fecha_cumplimiento": "2026-03-15"},
            {"tipo": "prescripcion_medidas", "descripcion": "Prescribir medidas correctivas", "fecha_requerida": "2025-10-01", "estado": "pendiente", "fecha_cumplimiento": None},
        ],
        "C": [
            {"tipo": "constitucion_comite", "descripcion": "Constituir Comité de Aplicación", "fecha_requerida": "2025-04-15", "estado": "completado", "fecha_cumplimiento": "2025-04-10"},
            {"tipo": "aplicacion_ceal", "descripcion": "Aplicar cuestionario CEAL-SM", "fecha_requerida": "2025-06-30", "estado": "completado", "fecha_cumplimiento": "2026-03-15"},
        ],
        "D": [
            {"tipo": "constitucion_comite", "descripcion": "Constituir Comité de Aplicación", "fecha_requerida": "2026-02-15", "estado": "completado", "fecha_cumplimiento": "2026-02-20"},
            {"tipo": "aplicacion_ceal", "descripcion": "Aplicar cuestionario CEAL-SM", "fecha_requerida": "2026-03-30", "estado": "completado", "fecha_cumplimiento": "2026-03-15"},
            {"tipo": "prescripcion_medidas", "descripcion": "Prescribir medidas correctivas", "fecha_requerida": "2026-05-15", "estado": "completado", "fecha_cumplimiento": "2026-04-01"},
            {"tipo": "verificacion_corto", "descripcion": "Verificar medidas (plazo corto)", "fecha_requerida": "2026-08-01", "estado": "pendiente", "fecha_cumplimiento": None},
        ],
        "E": [
            {"tipo": "constitucion_comite", "descripcion": "Constituir Comité de Aplicación", "fecha_requerida": "2026-02-15", "estado": "pendiente", "fecha_cumplimiento": None},
        ],
    }
    
    for emp_key, org_id in EMPRESAS.items():
        hitos = hitos_por_empresa.get(emp_key, [])
        for hito in hitos:
            cursor.execute("""
                INSERT INTO hito_normativo (
                    id, organizacion_id, tipo, descripcion,
                    fecha_requerida, fecha_cumplimiento, estado,
                    responsable, created_at
                ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
            """, (
                str(uuid.uuid4()), org_id, hito["tipo"], hito["descripcion"],
                hito["fecha_requerida"], hito["fecha_cumplimiento"], hito["estado"],
                "Gerencia", AHORA
            ))
        print(f"  Empresa {emp_key}: {len(hitos)} hitos")
    
    print("  Hitos normativos creados")

# ============================================================================
# 12. CALIBRACIÓN ML
# ============================================================================

def crear_calibraciones(cursor):
    """Crea calibraciones ML para cada empresa."""
    for emp_key, org_id in EMPRESAS.items():
        calib_id = str(uuid.uuid4())
        cursor.execute("""
            INSERT INTO calibracion (id, organizacion_id, fecha_calibracion, p_base, alpha0, nivel_confiabilidad, peso_w, persona_meses, licencias_ajustadas, p_obs, proxy_utilizado, fuente_proxy, created_at)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
        """, (calib_id, org_id, AHORA, 0.021, 0.087, "MEDIA", 0.40, 2000, 0, 0.03, 0.0, "demo", AHORA))
    print("  5 calibraciones")

# ============================================================================
# 13. SIMULACIÓN ABM
# ============================================================================

def ejecutar_simulaciones():
    """Ejecuta simulación ABM para todas las empresas."""
    from app.core.abm.abm_service import ejecutar_simulacion
    
    print("\n   Simulando empresas...")
    resultados = {}
    
    for emp_key, org_id in EMPRESAS.items():
        print(f"   Simulando Empresa {emp_key}...")
        try:
            resultado = ejecutar_simulacion(organizacion_id=org_id, meses=24, verbose=False)
            estado = resultado['resumen']['estado_final']
            resultados[emp_key] = estado
            print(f"     ✓ Estado final: {estado}")
        except Exception as e:
            print(f"     ✗ Error: {e}")
            resultados[emp_key] = "ERROR"
    
    return resultados

# ============================================================================
# 14. FUNCIÓN PRINCIPAL
# ============================================================================

def main():
    print("=" * 70)
    print("INICIALIZACIÓN DEMO - VERSIÓN DEFINITIVA")
    print("=" * 70)
    
    conn = sqlite3.connect(DB)
    cursor = conn.cursor()
    
    try:
        print("\n1. LIMPIANDO DATOS EXISTENTES...")
        limpiar_datos(cursor)
        
        print("\n2. CREANDO CENTROS DE COSTO Y TRABAJADORES...")
        centros_ids = crear_centros_y_trabajadores(cursor)
        
        print("\n3. CREANDO APLICACIONES CEAL-SM...")
        aplicaciones = crear_aplicaciones_ceal(cursor)
        
        print("\n4. CREANDO RESPUESTAS CEAL-SM...")
        crear_respuestas_ceal(cursor, aplicaciones, centros_ids)
        
        print("\n5. ASOCIANDO EMPRESAS AL OAL...")
        asociar_empresas_al_oal(cursor)

        print("\n5.1 CREANDO USUARIOS DEMO...")
        crear_usuarios_demo(cursor)
        
        print("\n6. CREANDO SINIESTRALIDAD Y DATOS ECONÓMICOS...")
        crear_siniestralidad_economicos(cursor)
        
        print("\n7. CREANDO MEDIDAS DE INTERVENCIÓN...")
        crear_medidas(cursor)
        
        print("\n8. CREANDO CICLOS DE VIGILANCIA Y COMITÉS...")
        crear_ciclos_y_comites(cursor)
        
        print("\n9. CREANDO ALERTAS...")
        crear_alertas(cursor)
        
        print("\n10. CREANDO HITOS NORMATIVOS...")
        crear_hitos_normativos(cursor)
        
        print("\n11. CREANDO CALIBRACIÓN ML...")
        crear_calibraciones(cursor)
        
        conn.commit()
        
    except Exception as e:
        print(f"\n❌ ERROR: {e}")
        conn.rollback()
        raise
    finally:
        conn.close()
    
    resultados = ejecutar_simulaciones()
    
    print("\n" + "=" * 70)
    print("RESUMEN DE ESTADOS FINALES POR EMPRESA")
    print("=" * 70)
    mapeo = {
        "R1_NORMAL": "Sin riesgo significativo",
        "R2_INICIPIENTE": "Señal de alerta temprana",
        "R3_SEDIMENTANDO": "Riesgo activo",
        "R4_NORMATIVO": "Riesgo crítico",
        "R4_NORMATIVO_CRITICO": "Riesgo crítico urgente",
    }
    for emp, estado in resultados.items():
        nombre = mapeo.get(estado, estado)
        print(f"  Empresa {emp}: {nombre} ({estado})")
    
    print("\n" + "=" * 70)
    print("✅ DATOS DEMO COMPLETOS")
    print("=" * 70)


if __name__ == "__main__":
    main()