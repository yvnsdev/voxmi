import sqlite3
import uuid
import bcrypt
from datetime import datetime

conn = sqlite3.connect("voxmi.db")
cursor = conn.cursor()

# Obtener rol OAL
cursor.execute("SELECT id FROM rol WHERE nombre = 'oal'")
rol_row = cursor.fetchone()
if not rol_row:
    print("Error: Rol OAL no encontrado")
    exit()
rol_id = rol_row[0]
print(f"Rol ID: {rol_id}")

# Obtener OAL
cursor.execute("SELECT id FROM oal LIMIT 1")
oal_row = cursor.fetchone()
if not oal_row:
    print("Error: OAL no encontrada, creando una...")
    oal_id = str(uuid.uuid4())
    now = datetime.now().isoformat()
    cursor.execute("""
        INSERT INTO oal (id, nombre, tipo, region, created_at)
        VALUES (?, ?, ?, ?, ?)
    """, (oal_id, "OAL Central", "administradora", "Metropolitana", now))
else:
    oal_id = oal_row[0]
print(f"OAL ID: {oal_id}")

# Crear usuario OAL
email = "oal@voxmi.cl"
password = "oal123"
password_hash = bcrypt.hashpw(password.encode("utf-8"), bcrypt.gensalt())

user_id = str(uuid.uuid4())
now = datetime.now().isoformat()

cursor.execute("""
    INSERT OR REPLACE INTO usuario (id, email, nombre, password_hash, rol_id, oal_id, activo, created_at, updated_at)
    VALUES (?, ?, ?, ?, ?, ?, 1, ?, ?)
""", (user_id, email, "OAL Principal", password_hash, rol_id, oal_id, now, now))

conn.commit()
print(f"✅ Usuario OAL creado: {email} / {password}")
conn.close()
