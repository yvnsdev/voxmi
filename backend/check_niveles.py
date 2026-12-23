import sqlite3

conn = sqlite3.connect('voxmi.db')
cursor = conn.cursor()

cursor.execute('SELECT id FROM ceal_sm_aplicacion WHERE organizacion_id = ?', ('aadc8505-fa4a-4749-aa9a-4406817cb670',))
app_id = cursor.fetchone()[0]

dimensiones = ['CT', 'EM', 'DP', 'RC', 'CR', 'QL', 'CM', 'IT', 'TV', 'CJ', 'VU', 'VA']

print('=== DISTRIBUCION DE NIVELES POR DIMENSION (Empresa A) ===')
print()

for dim in dimensiones:
    col = dim.lower() + '_nivel'
    
    cursor.execute(f'SELECT COUNT(*) FROM ceal_sm_respuesta WHERE aplicacion_id = ? AND {col} = "alto"', (app_id,))
    alto = cursor.fetchone()[0]
    
    cursor.execute(f'SELECT COUNT(*) FROM ceal_sm_respuesta WHERE aplicacion_id = ? AND {col} = "medio"', (app_id,))
    medio = cursor.fetchone()[0]
    
    cursor.execute(f'SELECT COUNT(*) FROM ceal_sm_respuesta WHERE aplicacion_id = ? AND {col} = "bajo"', (app_id,))
    bajo = cursor.fetchone()[0]
    
    total = alto + medio + bajo
    print(f'{dim}: alto={alto} ({alto*100/total:.0f}%), medio={medio} ({medio*100/total:.0f}%), bajo={bajo} ({bajo*100/total:.0f}%)')

conn.close()
