import sqlite3
conn = sqlite3.connect('voxmi.db')
cursor = conn.cursor()
cursor.execute("UPDATE usuario SET rol_id = (SELECT id FROM rol WHERE nombre = 'super_admin_oal') WHERE email = 'oal@voxmi.cl'")
conn.commit()
print(f'Actualizado: {cursor.rowcount} filas')
conn.close()
