import sqlite3
import uuid
from datetime import datetime

conn = sqlite3.connect("voxmi.db")
cursor = conn.cursor()

# Crear rol OAL si no existe
cursor.execute("SELECT id FROM rol WHERE nombre = 'oal'")
if not cursor.fetchone():
    rol_id = str(uuid.uuid4())
    now = datetime.now().isoformat()
    cursor.execute("""
        INSERT INTO rol (id, nombre, nivel, descripcion, created_at)
        VALUES (?, ?, ?, ?, ?)
    """, (rol_id, "oal", 100, "Organización Administradora de Ley", now))
    print(f"Rol OAL creado con ID: {rol_id}")
else:
    print("Rol OAL ya existe")

conn.commit()
conn.close()
print("✅ Listo")
