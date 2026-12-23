import sqlite3
conn = sqlite3.connect('voxmi.db')
cursor = conn.cursor()
cursor.execute('SELECT id, razon_social FROM organizacion WHERE razon_social LIKE "%Empresa A%"')
row = cursor.fetchone()
if row:
    print(f'ID: {row[0]}, Empresa: {row[1]}')
else:
    print('No encontrada')
conn.close()