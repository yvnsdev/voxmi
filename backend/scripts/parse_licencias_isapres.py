# scripts/parse_licencias_isapres.py
import pandas as pd
import sqlite3
import os
import sys

# Columnas identificadas (basado en análisis de primeras líneas)
COLUMNAS = [
    'codigo_empresa', 'periodo', 'id_trabajador', 'periodo_licencia', 'n_licencia',
    'periodo_inicio', 'rango_etario', 'genero', 'sector', 'ocupacion',
    'tipo_licencia', 'tipo_reposo', 'rut_anon', 'especialidad_medica',
    'diagnostico_general', 'dias_licencia', 'cie10', 'estado_licencia',
    'tipo_licencia_detalle', 'tipo_reposo_detalle', 'verificado',
    'col22', 'col23', 'col24', 'col25', 'col26', 'col27', 'col28', 'col29',
    'col30', 'col31', 'col32', 'col33', 'col34', 'col35', 'col36', 'col37',
    'col38', 'col39', 'col40'
]

# Códigos CIE-10 de salud mental (F32, F33, F41, F43, Z73)
CODIGOS_SM = ['F32', 'F33', 'F41', 'F43', 'Z73']

def parsear_archivo(file_path, conn):
    """Parsea un archivo de licencias y lo inserta en BD"""
    print(f"  Procesando: {os.path.basename(file_path)}")
    
    try:
        chunk_iter = pd.read_csv(
            file_path, sep='|', header=None, names=COLUMNAS,
            dtype=str, chunksize=50000, on_bad_lines='skip'
        )
        
        total = 0
        for chunk in chunk_iter:
            # Limpiar días
            chunk['dias_licencia'] = pd.to_numeric(chunk['dias_licencia'], errors='coerce').fillna(0).astype(int)
            
            # Extraer año y trimestre (ej. 2020t1 → año=2020, trimestre=1)
            chunk['año'] = chunk['periodo'].str.extract(r'(\d{4})')[0]
            chunk['año'] = pd.to_numeric(chunk['año'], errors='coerce').fillna(0).astype(int)
            chunk['trimestre'] = chunk['periodo'].str.extract(r't(\d)')[0]
            chunk['trimestre'] = pd.to_numeric(chunk['trimestre'], errors='coerce').fillna(0).astype(int)
            
            # Identificar salud mental por CIE-10
            chunk['es_salud_mental'] = chunk['cie10'].isin(CODIGOS_SM).astype(int)
            
            # Insertar
            chunk.to_sql('licencias_medicas_nacional', conn, if_exists='append', index=False)
            total += len(chunk)
            print(f"    Insertadas {total} filas...", end='\r')
        
        print(f"\n    ✅ Total: {total} registros")
        return total
    except Exception as e:
        print(f"\n    ❌ Error: {e}")
        return 0

def main():
    print("=== PARSEO DE LICENCIAS ISAPRES 2020-2023 ===\n")
    
    # Conectar a BD
    conn = sqlite3.connect('voxmi.db')
    
    # Crear tabla
    conn.execute('''
        CREATE TABLE IF NOT EXISTS licencias_medicas_nacional (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            codigo_empresa TEXT,
            periodo TEXT,
            id_trabajador TEXT,
            periodo_licencia TEXT,
            n_licencia TEXT,
            periodo_inicio TEXT,
            rango_etario TEXT,
            genero TEXT,
            sector TEXT,
            ocupacion TEXT,
            tipo_licencia TEXT,
            tipo_reposo TEXT,
            rut_anon TEXT,
            especialidad_medica TEXT,
            diagnostico_general TEXT,
            dias_licencia INTEGER,
            cie10 TEXT,
            estado_licencia TEXT,
            tipo_licencia_detalle TEXT,
            tipo_reposo_detalle TEXT,
            verificado TEXT,
            año INTEGER,
            trimestre INTEGER,
            es_salud_mental INTEGER DEFAULT 0,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
    ''')
    
    # Crear índices
    conn.execute('CREATE INDEX IF NOT EXISTS idx_licencias_sector ON licencias_medicas_nacional(sector)')
    conn.execute('CREATE INDEX IF NOT EXISTS idx_licencias_salud_mental ON licencias_medicas_nacional(es_salud_mental)')
    conn.execute('CREATE INDEX IF NOT EXISTS idx_licencias_periodo ON licencias_medicas_nacional(año, trimestre)')
    
    base = r'C:\Users\Usuario\Desktop\VOXMI\Proyecto VoxMi\Documentos operativos VoxMi\Bases de datos\bbdd suseso\bbdd\BBDD Licencias médicas SUPERSALUD'
    
    total_general = 0
    años = ['2020', '2021', '2022', '2023']
    
    for año in años:
        for t in ['t1', 't2', 't3', 't4']:
            archivo = os.path.join(base, año, f'Licencias_Medicas_{año}{t}.txt')
            if os.path.exists(archivo):
                total = parsear_archivo(archivo, conn)
                total_general += total
                conn.commit()
            else:
                print(f"  ⚠️ No encontrado: Licencias_Medicas_{año}{t}.txt")
    
    print(f"\n📊 TOTAL GENERAL: {total_general} registros")
    conn.close()

if __name__ == "__main__":
    main()