import sqlite3

conn = sqlite3.connect('voxmi.db')
cursor = conn.cursor()

# Obtener todas las tablas
cursor.execute("SELECT name FROM sqlite_master WHERE type='table' ORDER BY name")
tablas = [row[0] for row in cursor.fetchall()]

print("=== ESTRUCTURA COMPLETA DE LA BASE DE DATOS ===\n")

for tabla in tablas:
    print(f"📋 TABLA: {tabla}")
    cursor.execute(f"PRAGMA table_info({tabla})")
    columnas = cursor.fetchall()
    print("   Columnas:")
    for col in columnas:
        print(f"      - {col[1]} ({col[2]})")
    
    cursor.execute(f"SELECT COUNT(*) FROM {tabla}")
    count = cursor.fetchone()[0]
    print(f"   Registros: {count}\n")

# Relaciones clave: claves foráneas
print("\n=== CLAVES FORÁNEAS ===")
for tabla in tablas:
    cursor.execute(f"PRAGMA foreign_key_list({tabla})")
    fks = cursor.fetchall()
    if fks:
        print(f"\n{tabla}:")
        for fk in fks:
            print(f"   {fk[3]} → {fk[2]}({fk[4]})")

conn.close()
