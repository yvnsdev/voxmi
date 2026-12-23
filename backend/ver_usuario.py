import sqlite3
conn = sqlite3.connect('voxmi.db')
cursor = conn.cursor()
cursor.execute('SELECT email, password_hash FROM usuario WHERE email = "oal@voxmi.cl"')
row = cursor.fetchone()
if row:
    print(f"Usuario: {row[0]}")
    print(f"Hash: {row[1][:50]}...")
else:
    print("Usuario NO encontrado")
conn.close()