import sqlite3

DB = "voxmi.db"
conn = sqlite3.connect(DB)
cursor = conn.cursor()

print("=" * 70)
print("DIAGNOSTICO DE BASE DE DATOS")
print("=" * 70)

# 1. Todas las tablas
print("\nTABLAS EXISTENTES:")
cursor.execute("SELECT name FROM sqlite_master WHERE type='table' ORDER BY name")
for t in cursor.fetchall():
    print(f"  - {t[0]}")

# 2. Tablas clave
tablas_clave = [
    'organizacion',
    'calibracion', 
    'referencia_proxy_sectorial',
    'ceal_sm_respuesta',
    'licencia_medica',
    'ceal_sm_aplicacion'
]

for tabla in tablas_clave:
    print(f"\nTABLA: {tabla}")
    try:
        cursor.execute(f"PRAGMA table_info({tabla})")
        columnas = cursor.fetchall()
        if columnas:
            print(f"  Columnas: {len(columnas)}")
            for col in columnas:
                print(f"    {col[1]:<30} {col[2]:<10}")
            
            cursor.execute(f"SELECT COUNT(*) FROM {tabla}")
            count = cursor.fetchone()[0]
            print(f"  Registros: {count}")
        else:
            print("  (sin columnas)")
    except Exception as e:
        print(f"  ERROR: {e}")

conn.close()
print("=" * 70)