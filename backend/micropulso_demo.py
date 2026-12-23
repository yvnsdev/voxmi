# -*- coding: utf-8 -*-
"""
Generación de datos de micropulsos para demo VoxMi
Sprint 18 — Feedback Loop con estrategia por perfil de empresa

Estrategia:
- Empresa A: Riesgo alto → Mejora gradual post-medidas
- Empresa B: Medio-Alto → Deterioro lento sin medidas
- Empresa C: Bajo riesgo → Estable
- Empresa D: Crítico → Mejora rápida post-medidas
- Empresa E: Sin CEAL → Estable por proxy
"""

import sqlite3
import uuid
import random
from datetime import datetime

DB = "voxmi.db"
AHORA = datetime.now().isoformat()
random.seed(42)

# IDs de las empresas
EMPRESAS = {
    "A": "aadc8505-fa4a-4749-aa9a-4406817cb670",
    "B": "0cc27751-4678-4a20-a708-26805978c6bb",
    "C": "31661ac5-48f2-4672-a38c-3229e4fc8a9d",
    "D": "bfe7e03e-0092-4d31-abcd-bfe69ad8f947",
    "E": "f38c2952-b6cb-4de9-8202-525014414a76",
}

# Dimensiones para micropulsos (12 dimensiones CEAL-SM)
DIMS = ["CT", "EM", "DP", "RC", "CR", "QL", "CM", "IT", "TV", "CJ", "VU", "VA"]

# ============================================================================
# ESTRATEGIA DE IEP_REAL POR EMPRESA (escala 0-4)
# ============================================================================

# Valores base por período (mes 1-24)
IEP_REAL_ESTRATEGIA = {
    "A": [  # Empresa A: Alto riesgo → Mejora gradual
        3.0, 3.0, 2.9,  # Meses 1-3: línea base
        2.8, 2.7, 2.6,  # Meses 4-6: post-medida (mejora)
        2.6, 2.5, 2.5, 2.5, 2.4, 2.4,  # Meses 7-12: sostenido
        2.4, 2.3, 2.3, 2.3, 2.2, 2.2,  # Meses 13-18: consolidación
        2.2, 2.1, 2.1, 2.1, 2.0, 2.0,  # Meses 19-24: nueva normalidad
    ],
    "B": [  # Empresa B: Medio-Alto → Deterioro lento sin medidas
        2.4, 2.4, 2.5,  # Meses 1-3: línea base
        2.5, 2.5, 2.6,  # Meses 4-6
        2.6, 2.6, 2.7, 2.7, 2.7, 2.8,  # Meses 7-12
        2.8, 2.8, 2.9, 2.9, 2.9, 3.0,  # Meses 13-18
        3.0, 3.0, 3.1, 3.1, 3.1, 3.2,  # Meses 19-24
    ],
    "C": [  # Empresa C: Bajo riesgo → Estable
        1.8 for _ in range(24)  # Constante 1.8 todo el período
    ],
    "D": [  # Empresa D: Crítico → Mejora rápida post-medidas
        3.4, 3.4, 3.3,  # Meses 1-3: línea base crítica
        3.0, 2.8, 2.6,  # Meses 4-6: post-medida (mejora rápida)
        2.6, 2.5, 2.5, 2.4, 2.4, 2.3,  # Meses 7-12: sostenido
        2.3, 2.2, 2.2, 2.1, 2.1, 2.0,  # Meses 13-18: consolidación
        2.0, 1.9, 1.9, 1.8, 1.8, 1.7,  # Meses 19-24: nueva normalidad
    ],
    "E": [  # Empresa E: Sin CEAL → Estable por proxy
        2.0, 2.0, 2.0, 2.0, 2.0, 2.0, 2.0, 2.0, 2.0, 2.0,
        2.0, 2.0, 2.0, 2.0, 2.0, 2.0, 2.0, 2.0, 2.0, 2.0,
        2.0, 2.0, 2.0, 2.0,
    ],
}


def obtener_iep_real(emp_key, mes):
    """Obtiene el IEP_real según la estrategia definida"""
    valores = IEP_REAL_ESTRATEGIA.get(emp_key, [2.0] * 24)
    if mes <= len(valores):
        # Agregar pequeña variación aleatoria (±0.05) para simular ruido
        ruido = random.uniform(-0.05, 0.05)
        return round(valores[mes - 1] + ruido, 2)
    return 2.0


def obtener_iep_simulado_abm(emp_key, mes):
    """Obtiene el IEP_simulado por ABM (simulación)"""
    # Simular que el ABM tiene un pequeño rezago respecto a la realidad
    iep_base = obtener_iep_real(emp_key, mes)
    
    # El ABM tiende a sobreestimar ligeramente al inicio
    if emp_key == "A" and mes <= 6:
        iep_sim = iep_base + 0.2
    elif emp_key == "D" and mes <= 6:
        iep_sim = iep_base + 0.3
    elif emp_key == "B":
        iep_sim = iep_base + 0.1
    else:
        iep_sim = iep_base + 0.05
    
    # En meses posteriores, el ABM se ajusta
    if mes > 12:
        iep_sim = iep_base + 0.05
    
    return round(iep_sim, 2)


def generar_respuesta_micropulso(emp_key, dim, mes):
    """Genera un puntaje de respuesta para una dimensión específica"""
    iep_real = obtener_iep_real(emp_key, mes)
    
    # Base: el promedio de respuestas se correlaciona con el IEP_real
    base = iep_real
    
    # Ajustes específicos por dimensión
    if dim in ["RC", "CJ", "QL"]:  # Dimensiones invertidas
        base = 4 - base
    
    # Variación por dimensión
    if dim in ["CT", "EM", "TV"]:
        base += 0.2
    elif dim in ["DP", "CM"]:
        base -= 0.1
    
    # Ruido aleatorio
    valor = base + random.uniform(-0.3, 0.3)
    
    # Ajustar al rango 1-4
    return max(1, min(4, round(valor, 1)))


def generar_datos_micropulsos():
    """Genera todos los datos de micropulsos para el demo"""
    conn = sqlite3.connect(DB)
    cursor = conn.cursor()
    
    print("=" * 70)
    print("GENERANDO DATOS DE MICROPULSOS - ESTRATEGIA POR PERFIL")
    print("=" * 70)
    
    # 1. Limpiar datos existentes
    cursor.execute("DELETE FROM validacion_abm_micropulso")
    cursor.execute("DELETE FROM micropulso_agregado")
    cursor.execute("DELETE FROM respuesta_micropulso")
    cursor.execute("DELETE FROM programacion_micropulso")
    print("✓ Datos anteriores eliminados")
    
    # 2. Obtener centros de costo reales
    for emp_key, org_id in EMPRESAS.items():
        cursor.execute("SELECT id FROM centro_costo WHERE organizacion_id = ? LIMIT 1", (org_id,))
        row = cursor.fetchone()
        centro_id = row[0] if row else "00000000-0000-0000-0000-000000000000"
        
        # Crear config_micropulso si no existe
        cursor.execute("SELECT id FROM config_micropulso WHERE organizacion_id = ?", (org_id,))
        config = cursor.fetchone()
        
        if not config:
            config_id = str(uuid.uuid4())
            cursor.execute("""
                INSERT INTO config_micropulso (id, organizacion_id, frecuencia, dia_envio, hora_envio, activo, created_at, updated_at)
                VALUES (?, ?, 'mensual', 1, '09:00', 1, ?, ?)
            """, (config_id, org_id, AHORA, AHORA))
        else:
            config_id = config[0]
        
        # 3. Generar programaciones y respuestas para 24 meses
        for mes in range(1, 25):
            prog_id = str(uuid.uuid4())
            fecha_programada = f"2026-{mes:02d}-01"
            
            cursor.execute("""
                INSERT INTO programacion_micropulso 
                (id, config_id, mes, año, estado, n_invitados, n_respuestas, fecha_programada, created_at)
                VALUES (?, ?, ?, ?, 'cerrado', 50, 45, ?, ?)
            """, (prog_id, config_id, mes, 2026, fecha_programada, AHORA))
            
            # 4. Generar respuestas agregadas por dimensión
            for dim in DIMS:
                promedio = generar_respuesta_micropulso(emp_key, dim, mes)
                
                cursor.execute("""
                    INSERT INTO micropulso_agregado 
                    (id, organizacion_id, centro_costo_id, dimension, mes, año, promedio, n_respuestas, created_at)
                    VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
                """, (str(uuid.uuid4()), org_id, centro_id, dim, mes, 2026, promedio, 45, AHORA))
            
            if mes % 6 == 0:
                print(f"  Empresa {emp_key}: {mes} meses generados")
    
    conn.commit()
    print("✓ Datos de micropulsos generados")
    
    # 5. Generar validación ABM vs Micropulso
    generar_validacion(cursor)
    
    conn.commit()
    conn.close()
    
    print("\n" + "=" * 70)
    print("✅ DATOS DE MICROPULSOS GENERADOS")
    print("=" * 70)


def generar_validacion(cursor):
    """Genera registros de validación ABM vs Micropulso"""
    print("\n📊 Generando validación ABM vs Micropulso...")
    
    for emp_key, org_id in EMPRESAS.items():
        # Obtener centro_id real
        cursor.execute("SELECT id FROM centro_costo WHERE organizacion_id = ? LIMIT 1", (org_id,))
        row = cursor.fetchone()
        centro_id = row[0] if row else None
        
        if not centro_id:
            continue
        
        for mes in range(1, 25):
            # Obtener IEP_real desde micropulso_agregado
            cursor.execute("""
                SELECT AVG(promedio) 
                FROM micropulso_agregado 
                WHERE organizacion_id = ? AND centro_costo_id = ? AND mes = ?
            """, (org_id, centro_id, mes))
            row_iep = cursor.fetchone()
            
            iep_real = row_iep[0] if row_iep and row_iep[0] else obtener_iep_real(emp_key, mes)
            iep_simulado = obtener_iep_simulado_abm(emp_key, mes)
            
            delta_iep = round(abs(iep_simulado - iep_real), 3)
            
            # Determinar si requiere recalibración (delta > 0.15 por 2 meses consecutivos)
            requiere_recalibracion = delta_iep > 0.15
            
            cursor.execute("""
                INSERT OR REPLACE INTO validacion_abm_micropulso 
                (id, organizacion_id, simulacion_id, mes, iep_simulado, iep_real, delta_iep, requiere_recalibracion, created_at)
                VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
            """, (
                str(uuid.uuid4()), org_id, None, mes, 
                iep_simulado, iep_real, delta_iep, 
                1 if requiere_recalibracion else 0,
                AHORA
            ))
    
    print("✓ Validación generada")


if __name__ == "__main__":
    generar_datos_micropulsos()