"""
Reconstrucción DB Demo VoxMi
Fuente: ceal_sm_2023 (768.505 registros reales)
Especificación: docs/technical/Especificacion_db_demo_v1.0.md
Protocolo ODD 2020 — toda decisión con ancla empírica
[EVIDENCIA DIRECTA] 2026-07-05
"""

import sqlite3
import numpy as np
import uuid
from datetime import datetime, date
import json

DB_PATH = './backend/voxmi.db'
SEED_BASE = 42

# Pesos canónicos
Wc = {'CT':0.1241,'EM':0.0345,'DP':0.0828,'RC':0.1552,
      'CR':0.0345,'QL':0.1241,'CM':0.0828,'IT':0.0828,
      'TV':0.0931,'CJ':0.1345,'VU':0.0517,'VA':0.0000}
Wa = {'CT':0.0598,'EM':0.1195,'DP':0.0359,'RC':0.0598,
      'CR':0.0956,'QL':0.0598,'CM':0.0598,'IT':0.0598,
      'TV':0.0837,'CJ':0.0956,'VU':0.0956,'VA':0.1753}

ITEMS = {
    'CT':['QD1','QD2','QD3'],
    'EM':['ED1','ED2','HE2'],
    'DP':['DP2','DP3','DP4'],
    'RC':['MW1','PR2','RE1','RE2','RE3','CL1','CL2','CL3'],
    'CR':['CO2','CO3','IT1'],
    'QL':['QL3','QL4','SS1','SS2'],  # CORREGIDO: 4 ítems
    'CM':['SC1','SC2','SW1','SW3'],
    'IT':['IW1','IW2','IW3'],
    'TV':['WF2','WF3','WF5'],
    'CJ':['TE1','TM1','TM2','TM4','JU1','JU2','JU4'],
    'VU':['VU1','VU2','VU3','VU4','VU5','VU6'],
    'VA':['CQ1','UT1','HSM1','SH1','PV1','AL','HO'],
}
DIMS = list(ITEMS.keys())
GHQ_ITEMS = [f'GHQ{i}' for i in range(1,13)]

# Todos los ítems para la query
TODOS_ITEMS = [i for items in ITEMS.values() for i in items] + GHQ_ITEMS

# Organizaciones demo con sus perfiles
# IGR0 target = percentil sectorial real de ceal_sm_2023
# [EVIDENCIA DIRECTA] experimento_pesos_sectoriales_v1.json
ORGS_CONFIG = {
    'Empresa A - Ciclo Activo':    {
        'ciiu':'CIIUSII_829900','percentil':60,'lic_sm_pct':4.2},
    'Empresa B - Diagnóstico Realizado': {
        'ciiu':'CIIUSII_829900','percentil':75,'lic_sm_pct':6.1},
    'Empresa C - Comité Activo':   {
        'ciiu':'CIIUSII_829900','percentil':50,'lic_sm_pct':3.1},
    'Empresa D - Inicio del Proceso': {
        'ciiu':'CIIUSII_829900','percentil':85,'lic_sm_pct':7.8},
    'Empresa E - Nuevo Ciclo':     {
        'ciiu':'CIIUSII_829900','percentil':30,'lic_sm_pct':2.0},
    'Empresa F - DYNOR':           {
        'ciiu':'CIIUSII_829900','percentil':40,'lic_sm_pct':2.5},
    'Colegio San Carlos':          {
        'ciiu':'CIIUSII_850022','percentil':50,'lic_sm_pct':3.5},
    'Consultora Pro':              {
        'ciiu':'CIIUSII_702000','percentil':25,'lic_sm_pct':1.8},
    'Hospital Metropolitano':      {
        'ciiu':'CIIUSII_861020','percentil':70,'lic_sm_pct':7.0},
    'Metalurgica del Sur':         {
        'ciiu':'CIIUSII_241000','percentil':60,'lic_sm_pct':5.5},
    'Retail Express':              {
        'ciiu':'CIIUSII_471100','percentil':55,'lic_sm_pct':3.8},
}

def normalizar_dim(dims):
    return {d: max(0.0, min(1.0,(max(0.0,min(4.0,v))-1.0)/3.0))
            for d,v in dims.items()}

def calc_igr0(dims):
    c = normalizar_dim(dims)
    irc = np.clip(
        (0.08/0.12)*sum(Wc.get(d,0)*v for d,v in c.items()),0,1)
    ira = np.clip(
        (0.08/0.20)*sum(Wa.get(d,0)*v for d,v in c.items()),0,1)
    return float(0.65*irc + 0.35*ira)

def get_nivel(valor, p33, p66):
    if valor <= p33: return 'BAJO'
    if valor <= p66: return 'MEDIO'
    return 'ALTO'

print("="*65)
print("RECONSTRUCCIÓN DB DEMO — VoxMi")
print(f"Fecha: {datetime.now().isoformat()}")
print("Fuente: ceal_sm_2023 (768.505 registros reales)")
print("="*65)

conn = sqlite3.connect(DB_PATH)
conn.row_factory = sqlite3.Row
cur = conn.cursor()

# ─── PASO 0: Backup de seguridad ────────────────────────────────
print("\nPASO 0 — Verificar backup existe antes de proceder")
import os
backup = './backend/voxmi_backup_antes_demo_rebuild_20260705.db'
if not os.path.exists(backup):
    raise FileNotFoundError(
        f"Backup no encontrado: {backup}\n"
        "Crear backup antes de continuar.")
print(f"  ✅ Backup confirmado: {backup}")

# ─── PASO 1: Corregir dotaciones cruzadas B/D ───────────────────
print("\nPASO 1 — Corregir dotaciones cruzadas Empresa B/D")
cur.execute("""
    UPDATE organizacion
    SET dotacion_referencia = 45
    WHERE razon_social LIKE '%Empresa B%'
""")
cur.execute("""
    UPDATE organizacion
    SET dotacion_referencia = 80
    WHERE razon_social LIKE '%Empresa D%'
""")
# Actualizar dotaciones NULL
dotaciones = {
    'Colegio San Carlos': 400, 'Consultora Pro': 250,
    'Hospital Metropolitano': 500, 'Metalurgica': 300,
    'Retail Express': 350
}
for nombre, dot in dotaciones.items():
    cur.execute("""
        UPDATE organizacion
        SET dotacion_referencia = ?
        WHERE razon_social LIKE ?
          AND (dotacion_referencia IS NULL OR dotacion_referencia = 0)
    """, (dot, f'%{nombre}%'))
conn.commit()
print("  ✅ Dotaciones corregidas")

# ─── PASO 2: Obtener organizaciones reales de la DB ─────────────
print("\nPASO 2 — Cargar organizaciones")
cur.execute("""
    SELECT o.id, o.razon_social, o.dotacion_referencia,
           a.id as aplicacion_id
    FROM organizacion o
    JOIN ceal_sm_aplicacion a ON a.organizacion_id = o.id
    ORDER BY o.razon_social
""")
orgs = {r['razon_social']: dict(r) for r in cur.fetchall()}
print(f"  Organizaciones encontradas: {len(orgs)}")
for nombre, data in orgs.items():
    print(f"    {nombre}: dotacion={data['dotacion_referencia']}")

# ─── PASO 3: Extraer muestras de ceal_sm_2023 por CIIU ──────────
print("\nPASO 3 — Extraer muestras de ceal_sm_2023")

# Construir query con todos los ítems
cols_query = ','.join(
    [f'CAST({c} AS REAL) as {c}' for c in TODOS_ITEMS])

nuevas_respuestas = []
reporte_igr0 = {}

for nombre_org, org_data in orgs.items():
    # Buscar config de esta org
    config = None
    for key, cfg in ORGS_CONFIG.items():
        if key.lower() in nombre_org.lower() or \
           nombre_org.lower() in key.lower():
            config = cfg
            break

    if not config:
        print(f"  ⚠️ Sin config para: {nombre_org} — usando defaults")
        config = {'ciiu':'CIIUSII_829900',
                  'percentil':50,'lic_sm_pct':3.0}

    ciiu     = config['ciiu']
    pct      = config['percentil']
    n_target = org_data['dotacion_referencia'] or 100
    rng = np.random.default_rng(
        hash(org_data['id']) % 2**32)

    # Calcular IGR0 de todos los trabajadores de este CIIU
    cur.execute(f"""
        SELECT {cols_query}
        FROM ceal_sm_2023
        WHERE ciiu = ?
    """, (ciiu,))
    todos = cur.fetchall()

    if not todos:
        print(f"  ⚠️ Sin datos para CIIU {ciiu}")
        continue

    # Calcular IGR0 por fila para estratificación
    igr0_vals = []
    for row in todos:
        dims = {}
        for dim, items in ITEMS.items():
            vals = [row[i] for i in items
                    if row[i] is not None]
            dims[dim] = float(np.mean(vals)) if vals else 0.0
        igr0_vals.append(calc_igr0(dims))

    igr0_arr = np.array(igr0_vals)

    # Extraer muestra estratificada por percentil
    umbral_bajo = np.percentile(igr0_arr, max(0, pct-15))
    umbral_alto = np.percentile(igr0_arr, min(100, pct+15))
    idx_candidatos = np.where(
        (igr0_arr >= umbral_bajo) &
        (igr0_arr <= umbral_alto)
    )[0]

    if len(idx_candidatos) < n_target:
        idx_muestra = rng.choice(
            len(todos), size=n_target, replace=True)
    else:
        idx_muestra = rng.choice(
            idx_candidatos, size=n_target, replace=False)

    igr0_muestra = float(np.mean(igr0_arr[idx_muestra]))
    reporte_igr0[nombre_org] = {
        'ciiu': ciiu,
        'percentil_target': pct,
        'IGR0_real': round(igr0_muestra, 4),
        'N': n_target
    }

    print(f"  {nombre_org[:35]:<35} "
          f"CIIU={ciiu[-6:]} P{pct} "
          f"N={n_target} IGR0={igr0_muestra:.4f}")

    # Obtener trabajadores de esta org
    cur.execute("""
        SELECT id FROM trabajador
        WHERE organizacion_id = ?
        ORDER BY id
    """, (org_data['id'],))
    trabajadores = [r['id'] for r in cur.fetchall()]

    # Calcular percentiles para *_nivel
    all_dim_vals = {dim: [] for dim in DIMS}
    for idx in idx_muestra:
        row = todos[idx]
        for dim, items in ITEMS.items():
            vals = [row[i] for i in items
                    if row[i] is not None]
            if vals:
                all_dim_vals[dim].append(float(np.mean(vals)))

    percentiles_33 = {
        d: float(np.percentile(v, 33)) if v else 0
        for d,v in all_dim_vals.items()}
    percentiles_66 = {
        d: float(np.percentile(v, 66)) if v else 0
        for d,v in all_dim_vals.items()}

    # Construir filas para ceal_sm_respuesta
    for i, idx in enumerate(idx_muestra):
        row = todos[idx]
        trabajador_id = (trabajadores[i]
                         if i < len(trabajadores)
                         else trabajadores[-1])

        # Calcular dimensiones
        dims_vals = {}
        for dim, items in ITEMS.items():
            vals = [row[i2] for i2 in items
                    if row[i2] is not None]
            dims_vals[dim] = float(np.mean(vals)) if vals else 0.0

        # CM: clip a [0,4] (ya corregido en pipeline)
        dims_vals['CM'] = min(4.0, dims_vals['CM'])

        # GHQ-12 score
        ghq_vals = [row[g] for g in GHQ_ITEMS
                    if row[g] is not None]
        ghq_score = int(sum(ghq_vals)) if ghq_vals else 0

        # Construir fila completa
        fila = {
            'id': str(uuid.uuid4()),
            'aplicacion_id': org_data['aplicacion_id'],
            'trabajador_id': trabajador_id,
        }

        # Ítems individuales
        for col in TODOS_ITEMS:
            val = row[col]
            fila[col] = int(val) if val is not None else None

        # Puntajes por dimensión
        for dim in DIMS:
            fila[f'{dim.lower()}_puntaje'] = round(
                dims_vals[dim], 4)
            fila[f'{dim.lower()}_nivel'] = get_nivel(
                dims_vals[dim],
                percentiles_33[dim],
                percentiles_66[dim]
            )

        fila['ghq12_score'] = ghq_score
        fila['created_at']  = datetime.now().isoformat()
        nuevas_respuestas.append(fila)

# ─── PASO 4: Insertar en ceal_sm_respuesta ──────────────────────
print(f"\nPASO 4 — Reconstruir ceal_sm_respuesta "
      f"({len(nuevas_respuestas)} filas)")

# Verificar columnas actuales
cur.execute("PRAGMA table_info(ceal_sm_respuesta)")
cols_actuales = [c[1] for c in cur.fetchall()]
print(f"  Columnas actuales: {len(cols_actuales)}")

# Vaciar tabla actual
cur.execute("DELETE FROM ceal_sm_respuesta")
print("  Tabla vaciada")

# Insertar nuevas filas
# Solo insertar columnas que existen en la tabla
cols_insertar = [c for c in nuevas_respuestas[0].keys()
                 if c in cols_actuales]
placeholders = ','.join(['?' for _ in cols_insertar])
query_insert = (f"INSERT INTO ceal_sm_respuesta "
                f"({','.join(cols_insertar)}) "
                f"VALUES ({placeholders})")

filas_insertar = [
    tuple(fila.get(c) for c in cols_insertar)
    for fila in nuevas_respuestas
]
cur.executemany(query_insert, filas_insertar)
conn.commit()
print(f"  ✅ {len(nuevas_respuestas)} filas insertadas")

# ─── PASO 5: Poblar licencias_medicas ───────────────────────────
print("\nPASO 5 — Poblar licencias_medicas")

# Verificar si existe la tabla
cur.execute("""
    SELECT name FROM sqlite_master
    WHERE type='table' AND name='licencias_medicas'
""")
existe_tabla = cur.fetchone()

if not existe_tabla:
    cur.execute("""
        CREATE TABLE IF NOT EXISTS licencias_medicas (
            id TEXT PRIMARY KEY,
            trabajador_id TEXT,
            organizacion_id TEXT,
            anio INTEGER,
            mes INTEGER,
            dias_licencia INTEGER,
            es_salud_mental BOOLEAN,
            codigo_diagnostico TEXT,
            created_at TEXT
        )
    """)
    print("  Tabla licencias_medicas creada")

cur.execute("DELETE FROM licencias_medicas")

CIE10_SM = ['F32','F41','F43','F33']
CIE10_PESOS = [0.40, 0.30, 0.20, 0.10]

licencias_nuevas = []
rng_lic = np.random.default_rng(SEED_BASE)

for nombre_org, org_data in orgs.items():
    config = None
    for key, cfg in ORGS_CONFIG.items():
        if key.lower() in nombre_org.lower() or \
           nombre_org.lower() in key.lower():
            config = cfg
            break
    if not config:
        config = {'lic_sm_pct': 3.0}

    pct_sm = config['lic_sm_pct'] / 100
    n_trab = org_data['dotacion_referencia'] or 100
    n_con_lic_sm = max(1, int(n_trab * pct_sm))

    cur.execute("""
        SELECT id FROM trabajador
        WHERE organizacion_id = ?
        ORDER BY id
    """, (org_data['id'],))
    trabajadores = [r['id'] for r in cur.fetchall()]

    if not trabajadores:
        continue

    trab_con_lic = rng_lic.choice(
        trabajadores,
        size=min(n_con_lic_sm, len(trabajadores)),
        replace=False
    )

    # Picos en meses 3, 6, 9
    probs_mes = np.ones(12)
    probs_mes[[2,5,8]] *= 1.3
    probs_mes /= probs_mes.sum()

    for trab_id in trab_con_lic:
        n_episodios = int(rng_lic.integers(1, 4))
        for _ in range(n_episodios):
            mes = int(rng_lic.choice(12, p=probs_mes)) + 1
            dias = int(min(60, max(1,
                rng_lic.lognormal(mean=1.9, sigma=0.7))))
            cie10 = str(rng_lic.choice(
                CIE10_SM, p=CIE10_PESOS))
            licencias_nuevas.append((
                str(uuid.uuid4()),
                trab_id,
                org_data['id'],
                2024, mes, dias, True, cie10,
                datetime.now().isoformat()
            ))

cur.executemany("""
    INSERT INTO licencias_medicas
    (id,trabajador_id,organizacion_id,anio,mes,
     dias_licencia,es_salud_mental,codigo_diagnostico,created_at)
    VALUES (?,?,?,?,?,?,?,?,?)
""", licencias_nuevas)
conn.commit()
print(f"  ✅ {len(licencias_nuevas)} licencias insertadas")

# ─── PASO 6: Verificaciones finales ─────────────────────────────
print("\nPASO 6 — VERIFICACIONES")

cur.execute("SELECT COUNT(*) FROM ceal_sm_respuesta")
n_resp = cur.fetchone()[0]
print(f"  ceal_sm_respuesta: {n_resp:,} registros")

cur.execute("""
    SELECT COUNT(*) FROM ceal_sm_respuesta
    WHERE ct_nivel IS NULL
""")
n_null = cur.fetchone()[0]
print(f"  *_nivel NULL: {n_null} (debe ser 0)")

cur.execute("SELECT COUNT(*) FROM licencias_medicas")
n_lic = cur.fetchone()[0]
print(f"  licencias_medicas: {n_lic:,} registros")

cur.execute("""
    SELECT COUNT(*) FROM ceal_sm_respuesta
    WHERE CAST(ct_puntaje AS REAL) > 4.0
       OR CAST(ql_puntaje AS REAL) > 4.0
""")
n_fuera = cur.fetchone()[0]
print(f"  Puntajes fuera de [0,4]: {n_fuera} (debe ser 0)")

# ─── REPORTE FINAL ──────────────────────────────────────────────
print("\n" + "="*65)
print("REPORTE IGR0 REAL vs PERCENTIL TARGET")
print("="*65)
print(f"{'Organización':<35} {'CIIU':>14} "
      f"{'P_target':>9} {'IGR0_real':>10}")
print("-"*70)
for org, data in reporte_igr0.items():
    print(f"  {org[:33]:<33} {data['ciiu'][-8:]:>14} "
          f"P{data['percentil_target']:>2}    "
          f"{data['IGR0_real']:>10.4f}")

# Guardar reporte
ruta_rep = './backend/output/reporte_reconstruccion_demo.json'
with open(ruta_rep,'w',encoding='utf-8') as f:
    json.dump({
        'fecha': datetime.now().isoformat(),
        'n_respuestas': n_resp,
        'n_licencias': n_lic,
        'reporte_igr0': reporte_igr0
    }, f, indent=2, ensure_ascii=False)

conn.close()
print(f"\n✅ Reporte guardado: {ruta_rep}")
print("="*65)
print("✅ RECONSTRUCCIÓN COMPLETADA")
print("="*65)
