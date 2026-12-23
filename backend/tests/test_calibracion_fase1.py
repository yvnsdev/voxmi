"""
FASE 1: EXPLORACIÓN DE DATOS - EMPRESA C
Test de Calibración ML (sin ABM)

Objetivo: Confirmar dotación y estructura de datos de Empresa C
"""

import sys
import os
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

import sqlite3

DB_PATH = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 'voxmi.db')
org_id = '31661ac5-48f2-4672-a38c-3229e4fc8a9d'

print('=' * 80)
print('FASE 1: EXPLORACIÓN DE DATOS - EMPRESA C')
print('=' * 80)

conn = sqlite3.connect(DB_PATH)

# 1. Dotación total
print('\n1. DOTACIÓN TOTAL:')
cursor = conn.cursor()
cursor.execute('''
    SELECT 
        COUNT(*) as total_trabajadores,
        COUNT(DISTINCT centro_costo_id) as total_centros
    FROM trabajador
    WHERE organizacion_id = ? AND activo = 1
''', (org_id,))
row = cursor.fetchone()
print(f'  Total trabajadores activos: {row[0]}')
print(f'  Total centros de costo: {row[1]}')

# 2. Centros de costo
print('\n2. CENTROS DE COSTO:')
cursor.execute('''
    SELECT id, nombre, dotacion
    FROM centro_costo
    WHERE organizacion_id = ?
''', (org_id,))
centros = cursor.fetchall()
dotacion_total = 0
for centro in centros:
    dotacion = centro[2] or 0
    dotacion_total += dotacion
    print(f'  {centro[0][:8]}... | {centro[1]} | dotación: {dotacion}')

print(f'\n  DOTACIÓN TOTAL: {dotacion_total}')

# 3. Resumen de respuestas CEAL
print('\n3. RESPUESTAS CEAL-SM:')
cursor.execute('''
    SELECT 
        COUNT(*) as total_respuestas,
        COUNT(DISTINCT r.trabajador_id) as trabajadores_respondieron
    FROM ceal_sm_respuesta r
    JOIN ceal_sm_aplicacion a ON a.id = r.aplicacion_id
    WHERE a.organizacion_id = ?
''', (org_id,))
row = cursor.fetchone()
n_respuestas = row[0] or 0
trabajadores_respondieron = row[1] or 0
print(f'  Total respuestas: {n_respuestas}')
print(f'  Trabajadores que respondieron: {trabajadores_respondieron}')

if dotacion_total > 0:
    tasa_respuesta = n_respuestas / dotacion_total
    print(f'  Tasa de respuesta: {tasa_respuesta:.1%}')
else:
    print('  WARNING: No se pudo calcular tasa de respuesta (dotación total = 0)')

# 4. Verificar si tiene GHQ-12
print('\n4. VERIFICAR GHQ-12:')
cursor.execute('PRAGMA table_info(ceal_sm_respuesta)')
columns = cursor.fetchall()
has_ghq = any('ghq' in col[1].lower() for col in columns)
print(f'  Tiene columna GHQ-12: {"SI" if has_ghq else "NO"}')

# 5. Dimensiones disponibles
print('\n5. DIMENSIONES DISPONIBLES:')
dimensiones = ['ct_puntaje', 'em_puntaje', 'dp_puntaje', 'rc_puntaje',
               'cr_puntaje', 'ql_puntaje', 'cm_puntaje', 'it_puntaje',
               'tv_puntaje', 'cj_puntaje', 'vu_puntaje', 'va_puntaje']
cursor.execute('PRAGMA table_info(ceal_sm_respuesta)')
column_names = [col[1].lower() for col in cursor.fetchall()]
dimensiones_presentes = [d for d in dimensiones if d in column_names]
print(f'  Dimensiones presentes: {len(dimensiones_presentes)} de {len(dimensiones)}')
for dim in dimensiones_presentes:
    print(f'    OK: {dim.upper()}')

# 6. Muestra de datos
print('\n6. MUESTRA DE DATOS (primeras 3 filas):')
cursor.execute('''
    SELECT 
        r.trabajador_id,
        r.ct_puntaje, r.em_puntaje, r.dp_puntaje, r.rc_puntaje,
        r.cr_puntaje, r.ql_puntaje, r.cm_puntaje, r.it_puntaje,
        r.tv_puntaje, r.cj_puntaje, r.vu_puntaje, r.va_puntaje,
        t.centro_costo_id
    FROM ceal_sm_respuesta r
    JOIN ceal_sm_aplicacion a ON a.id = r.aplicacion_id
    JOIN trabajador t ON t.id = r.trabajador_id
    WHERE a.organizacion_id = ?
    LIMIT 3
''', (org_id,))
rows = cursor.fetchall()
for idx, row in enumerate(rows, 1):
    print(f'\n  Fila {idx}:')
    print(f'    trabajador: {row[0][:8] if row[0] else "NULL"}...')
    print(f'    centro: {row[13][:8] if row[13] else "NULL"}...')
    print(f'    CT={row[1]}, EM={row[2]}, DP={row[3]}, RC={row[4]}')
    print(f'    CR={row[5]}, QL={row[6]}, CM={row[7]}, IT={row[8]}')
    print(f'    TV={row[9]}, CJ={row[10]}, VU={row[11]}, VA={row[12]}')

conn.close()

print('\n' + '=' * 80)
print('FASE 1 COMPLETADA')
print('=' * 80)
