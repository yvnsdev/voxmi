import sqlite3
import uuid
import bcrypt
from datetime import datetime

conn = sqlite3.connect("voxmi.db")
cursor = conn.cursor()

cursor.execute("SELECT id FROM rol WHERE nombre = 'oal'")
rol_row = cursor.fetchone()
if not rol_row:
    print("Rol OAL no encontrado")
    exit()
rol_id = rol_row[0]

cursor.execute("SELECT id FROM oal LIMIT 1")
oal_row = cursor.fetchone()
if not oal_row:
    print("OAL no encontrada")
    exit()
oal_id = oal_row[0]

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
print(f"Usuario OAL creado: {email} / {password}")
conn.close()
