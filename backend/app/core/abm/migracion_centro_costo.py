# -*- coding: utf-8 -*-
\"\"\"
Migración: Agregar centro_costo_id a evolucion_mensual
Sprint 16 - Granularidad por centro de costo
\"\"\"
import sqlite3

def migrar(db_path='voxmi.db'):
    conn = sqlite3.connect(db_path)
    cursor = conn.cursor()
    try:
        cursor.execute('ALTER TABLE evolucion_mensual ADD COLUMN centro_costo_id TEXT')
        conn.commit()
        print('Migracion completada: centro_costo_id agregado a evolucion_mensual')
    except sqlite3.OperationalError as e:
        if 'duplicate column' in str(e).lower():
            print('La columna ya existe')
        else:
            raise
    finally:
        conn.close()

if __name__ == '__main__':
    migrar()
