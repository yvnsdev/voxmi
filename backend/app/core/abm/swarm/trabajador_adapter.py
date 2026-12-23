# backend/app/core/abm/swarm/trabajador_adapter.py

import sqlite3
from app.core.db import connect
import os
import json
import random
import pandas as pd # Importar pandas
import numpy as np # Importar numpy para np.nan
from typing import List, Dict, Any, Optional

DB_PATH = os.path.join(os.path.dirname(__file__), "../../../../voxmi.db")
DB_PATH = os.path.abspath(DB_PATH)

print(f"[SWARM] DB PATH => {DB_PATH}")


def obtener_perfil_para_centro(nombre_centro: str) -> str:
    """Asigna perfil dimensional según el nombre del centro de costo."""
    nombre_lower = nombre_centro.lower()
    if "terreno" in nombre_lower or "terren" in nombre_lower:
        return "terreno"
    elif "call" in nombre_lower or "contacto" in nombre_lower:
        return "callcenter"
    elif "bodega" in nombre_lower or "logistica" in nombre_lower:
        return "bodega"
    else:
        return "oficina"


class TrabajadorAdapter:
    """Adaptador para conectar SQLite con el motor ABM (DYNOR con heterogeneidad)"""

    def __init__(self, db_path: str = None):
        self.db_path = db_path or DB_PATH

    def obtener_organizacion_default(self) -> str:
        return "aadc8505-fa4a-4749-aa9a-4406817cb670"

    def cargar_empresa(self, organizacion_id: str = None) -> List[Dict[str, Any]]:
        if organizacion_id is None:
            organizacion_id = self.obtener_organizacion_default()

        conn = connect(self.db_path)
        conn.row_factory = sqlite3.Row
        cursor = conn.cursor()

        cursor.execute("""
            SELECT id, nombre, carga_base, dotacion
            FROM centro_costo
            WHERE organizacion_id = ?
        """, (organizacion_id,))

        centros = []
        for row in cursor.fetchall():
            centros.append({
                "id": row["id"],
                "nombre": row["nombre"],
                "carga_base": row["carga_base"] if row["carga_base"] is not None else 0.5,
                "dotacion": row["dotacion"] if row["dotacion"] is not None else 30,
            })

        cursor.execute("""
            SELECT id, organizacion_id, centro_costo_id
            FROM trabajador
            WHERE organizacion_id = ? AND activo = 1
        """, (organizacion_id,))

        centro_info = {c["id"]: c for c in centros}

        trabajadores_data = []
        for row in cursor.fetchall():
            centro_id = row["centro_costo_id"]
            info = centro_info.get(centro_id, {})
            centro_nombre = info.get("nombre", "Desconocido")
            carga_base = info.get("carga_base", 0.5)

            perfil_key = obtener_perfil_para_centro(centro_nombre)

            trabajadores_data.append({
                "id_agente": row["id"],
                "trabajador_id": row["id"],  # <-- NUEVO: ID del trabajador para relación
                "organizacion_id": row["organizacion_id"],
                "centro_id": centro_id,
                "centro_nombre": centro_nombre,
                "perfil": perfil_key,
                "carga_base": carga_base,
            })
        conn.close()

        print(f"[ADAPTER] Datos de trabajadores cargados: {len(trabajadores_data)} para org {organizacion_id}")

        return trabajadores_data

    def cargar_agentes(self, organizacion_id: str = None) -> List[Dict[str, Any]]:
        return self.cargar_empresa(organizacion_id)

    def listar_empresas(self, db_path: str = None) -> List[Dict[str, Any]]:
        conn = connect(self.db_path)
        conn.row_factory = sqlite3.Row
        cursor = conn.cursor()

        cursor.execute("""
            SELECT id, razon_social, rubro
            FROM organizacion
            ORDER BY razon_social
        """)

        empresas = [dict(row) for row in cursor.fetchall()]
        conn.close()
        return empresas

    # ================================================================
    # NUEVO: CARGA DE DIMENSIONES INDIVIDUALES POR TRABAJADOR
    # ================================================================

    def cargar_dimensiones_individuales(self, organizacion_id: str) -> Dict[str, Dict[str, float]]:
        """
        Carga dimensiones CEAL-SM por trabajador desde ceal_sm_respuesta.
        Busca la aplicación que tenga respuestas.
        """
        conn = connect(self.db_path)
        conn.row_factory = sqlite3.Row
        cursor = conn.cursor()
        
        # Obtener la última aplicación CEAL de la organización QUE TENGA RESPUESTAS
        cursor.execute('''
            SELECT a.id 
            FROM ceal_sm_aplicacion a
            JOIN ceal_sm_respuesta r ON a.id = r.aplicacion_id
            WHERE a.organizacion_id = ?
            GROUP BY a.id
            ORDER BY a.fecha_aplicacion DESC
            LIMIT 1
        ''', (organizacion_id,))
        
        app_row = cursor.fetchone()
        if not app_row:
            print(f"[ADAPTER] ⚠️ No hay aplicación CEAL con respuestas para org {organizacion_id}")
            conn.close()
            return {}
        
        aplicacion_id = app_row['id']
        print(f"[ADAPTER] Usando aplicación con respuestas: {aplicacion_id[:8]}...")
        
        cursor.execute('''
            SELECT 
                trabajador_id,
                ct_puntaje, em_puntaje, dp_puntaje, rc_puntaje,
                cr_puntaje, ql_puntaje, cm_puntaje, it_puntaje,
                tv_puntaje, cj_puntaje, vu_puntaje, va_puntaje
            FROM ceal_sm_respuesta
            WHERE aplicacion_id = ?
        ''', (aplicacion_id,))
        
        dims = {}
        for row in cursor.fetchall():
            trabajador_id = row['trabajador_id']
            if not trabajador_id:
                continue
            dims[trabajador_id] = {
                # [EVIDENCIA DIRECTA] 2026-07-05 — *_puntaje es promedio
                # de ítems ya en escala [0,4]. No dividir nuevamente.
                # VU tiene escala [1,4] — el clip en equilibrio lo maneja.
                'CT': float(row['ct_puntaje'] or 0),
                'EM': float(row['em_puntaje'] or 0),
                'DP': float(row['dp_puntaje'] or 0),
                'RC': float(row['rc_puntaje'] or 0),
                'CR': float(row['cr_puntaje'] or 0),
                'QL': float(row['ql_puntaje'] or 0),
                'CM': float(row['cm_puntaje'] or 0),
                'IT': float(row['it_puntaje'] or 0),
                'TV': float(row['tv_puntaje'] or 0),
                'CJ': float(row['cj_puntaje'] or 0),
                'VU': float(row['vu_puntaje'] or 0),
                'VA': float(row['va_puntaje'] or 0)
            }
        
        conn.close()
        print(f"[ADAPTER] Dimensiones individuales cargadas para {len(dims)} trabajadores")
        return dims

    def cargar_ceal_sm_dataframe(self, organizacion_id: str) -> pd.DataFrame:
        """
        Carga las respuestas CEAL-SM (dimensiones y GHQ-12) para una organización
        y las devuelve como un pandas DataFrame.
        """
        conn = connect(self.db_path)
        conn.row_factory = sqlite3.Row
        cursor = conn.cursor()

        # Obtener la última aplicación CEAL de la organización QUE TENGA RESPUESTAS
        cursor.execute('''
            SELECT a.id
            FROM ceal_sm_aplicacion a
            JOIN ceal_sm_respuesta r ON a.id = r.aplicacion_id
            WHERE a.organizacion_id = ?
            GROUP BY a.id
            ORDER BY a.fecha_aplicacion DESC
            LIMIT 1
        ''', (organizacion_id,))

        app_row = cursor.fetchone()
        if not app_row:
            print(f"[ADAPTER] ⚠️ No hay aplicación CEAL con respuestas para org {organizacion_id}")
            conn.close()
            return pd.DataFrame() # Devolver DataFrame vacío si no hay respuestas
        aplicacion_id = app_row['id']
        print(f"[ADAPTER] Usando aplicación CEAL-SM con respuestas: {aplicacion_id[:8]}...")

        # [EVIDENCIA DIRECTA] 2026-07-05:
        # 1. resultado_salud_mental no existe → ghq12_score
        #    (suma GHQ1-GHQ12, N=2.475, rango 12-48)
        # 2. Columnas renombradas a códigos cortos (CT, EM...)
        #    para coincidir con DIMENSIONES_IEP en
        #    personalizar_pesos() línea 162
        cursor.execute('''
            SELECT
                ct_puntaje  AS CT,
                em_puntaje  AS EM,
                dp_puntaje  AS DP,
                rc_puntaje  AS RC,
                cr_puntaje  AS CR,
                ql_puntaje  AS QL,
                cm_puntaje  AS CM,
                it_puntaje  AS IT,
                tv_puntaje  AS TV,
                cj_puntaje  AS CJ,
                vu_puntaje  AS VU,
                va_puntaje  AS VA,
                ghq12_score AS GHQ12
            FROM ceal_sm_respuesta
            WHERE aplicacion_id = ?
        ''', (aplicacion_id,))

        data = []
        for row in cursor.fetchall():
            row_dict = dict(row)
            # Escalar dimensiones de 1-4 a 0-1 (si es necesario para personalizador,
            # aunque el personalizador espera 1-4 para correlación y luego normaliza)
            # Mantendremos la escala original 1-4 aquí para GHQ12 y el personalizador lo manejará.
            # Sin embargo, el personalizador recibe las dimensiones sin escalar en sus métodos internos.
            # Por simplicidad y para evitar doble escalado, pasamos los puntajes crudos y
            # el personalizador manejará la normalización a la suma objetivo.

            # Convertir todos los puntajes a float y manejar None
            processed_row = {k: float(v) if v is not None else np.nan for k, v in row_dict.items()}
            data.append(processed_row)
        conn.close() # Moved conn.close() outside the loop
        df_ceal = pd.DataFrame(data)
        print(f"[ADAPTER] DataFrame CEAL-SM cargado con {len(df_ceal)} filas.")
        return df_ceal

    def obtener_dotacion_total(self, organizacion_id: str) -> int:
        """
        Obtiene la dotación total de la organización sumando la dotación
        de todos sus centros de costo.
        """
        conn = connect(self.db_path)
        cursor = conn.cursor()
        cursor.execute("""
            SELECT SUM(dotacion)
            FROM centro_costo
            WHERE organizacion_id = ?
        """, (organizacion_id,))
        total_dotacion = cursor.fetchone()[0]
        conn.close()
        return total_dotacion if total_dotacion is not None else 0

    # ================================================================
    # MÉTODO PARA OBTENER DIMENSIONES CEAL-SM POR CENTRO (FALLBACK)
    # ================================================================

    def obtener_dimensiones_por_centro(self, org_id: str) -> Dict[str, Dict[str, float]]:
        """
        Obtiene dimensiones CEAL-SM desde ceal_sm_dimension_normativo.
        Usa pct_riesgo_alto para calcular puntaje en escala 1-4.
        Si no hay datos, genera dimensiones sintéticas.
        """
        import json

        conn = connect(self.db_path)
        conn.row_factory = sqlite3.Row
        cursor = conn.cursor()

        cursor.execute("""
            SELECT DISTINCT a.id
            FROM ceal_sm_aplicacion a
            JOIN ceal_sm_dimension_normativo d ON a.id = d.aplicacion_id
            WHERE a.organizacion_id = ?
            ORDER BY a.fecha_aplicacion DESC
            LIMIT 1
        """, (org_id,))

        app_row = cursor.fetchone()
        if not app_row:
            print(f"[ADAPTER] ⚠️ No hay dimensión normativa para org {org_id}")
            conn.close()
            return self._generar_dimensiones_sinteticas(org_id)

        aplicacion_id = app_row["id"]

        cursor.execute("""
            SELECT
                dimension,
                pct_riesgo_alto,
                puntaje_asignado
            FROM ceal_sm_dimension_normativo
            WHERE aplicacion_id = ?
        """, (aplicacion_id,))

        rows = cursor.fetchall()

        dims = {}
        for row in rows:
            dim = row["dimension"]
            pct_alto = row["pct_riesgo_alto"] or 0

            valor = 1.0 + (pct_alto / 100) * 3.0
            dims[dim] = max(1.0, min(4.0, valor))

        if not dims:
            print(f"[ADAPTER] ⚠️ No hay dimensiones en ceal_sm_dimension_normativo para org {org_id}")
            conn.close()
            return self._generar_dimensiones_sinteticas(org_id)

        cursor.execute("""
            SELECT id FROM centro_costo
            WHERE organizacion_id = ?
        """, (org_id,))
        centros = cursor.fetchall()
        conn.close()

        dims_por_centro = {}
        for centro in centros:
            centro_id = centro[0]
            dims_por_centro[centro_id] = dims.copy()

        print(f"[ADAPTER] Dimensiones normativas cargadas para {len(dims_por_centro)} centros desde aplicación {aplicacion_id}")
        return dims_por_centro

    def _generar_dimensiones_sinteticas(self, org_id: str) -> Dict[str, Dict[str, float]]:
        """
        Genera dimensiones sintéticas para trabajadores basadas en datos reales.
        Usa la distribución de perfiles y datos de la organización.
        """
        import random
        import sqlite3
        
        # Obtener todos los trabajadores de la organización
        conn = connect(self.db_path)
        conn.row_factory = sqlite3.Row
        cursor = conn.cursor()
        
        cursor.execute("""
            SELECT 
                t.id,
                t.centro_costo_id,
                c.nombre as centro_nombre,
                c.carga_base
            FROM trabajador t
            JOIN centro_costo c ON t.centro_costo_id = c.id
            WHERE t.organizacion_id = ? AND t.activo = 1
        """, (org_id,))
        
        trabajadores = cursor.fetchall()
        conn.close()
        
        if not trabajadores:
            print(f"[ADAPTER] ⚠️ No hay trabajadores para org {org_id}")
            return {}
        
        # Dimensiones base por tipo de centro/perfil
        perfiles_base = {
            'terreno': {
                'seguridad': 0.35,
                'salud': 0.40,
                'normativo': 0.30,
                'social': 0.50,
                'psicosocial': 0.55
            },
            'callcenter': {
                'seguridad': 0.70,
                'salud': 0.45,
                'normativo': 0.60,
                'social': 0.65,
                'psicosocial': 0.70
            },
            'bodega': {
                'seguridad': 0.40,
                'salud': 0.50,
                'normativo': 0.35,
                'social': 0.45,
                'psicosocial': 0.50
            },
            'oficina': {
                'seguridad': 0.75,
                'salud': 0.60,
                'normativo': 0.65,
                'social': 0.60,
                'psicosocial': 0.55
            }
        }
        
        # Usar semilla fija por organización para reproducibilidad
        seed = hash(org_id) % 2**32
        random.seed(seed)
        
        dims_por_trabajador = {}
        
        for t in trabajadores:
            trabajador_id = t['id']
            centro_id = t['centro_costo_id']
            centro_nombre = t['centro_nombre'] or ''
            carga_base = t['carga_base'] or 0.5
            
            # Determinar perfil basado en el nombre del centro
            perfil_key = 'oficina'
            nombre_lower = centro_nombre.lower()
            if 'terreno' in nombre_lower or 'terren' in nombre_lower or 'campo' in nombre_lower:
                perfil_key = 'terreno'
            elif 'call' in nombre_lower or 'contacto' in nombre_lower:
                perfil_key = 'callcenter'
            elif 'bodega' in nombre_lower or 'logistica' in nombre_lower or 'almacen' in nombre_lower:
                perfil_key = 'bodega'
            
            base = perfiles_base.get(perfil_key, perfiles_base['oficina'])
            
            # Variación individual aleatoria (±15%)
            variacion = 0.15
            
            dims = {}
            for dim, valor_base in base.items():
                # Ajustar por carga base del centro
                ajuste_carga = (carga_base - 0.5) * 0.1
                
                # Variación individual
                variacion_individual = random.uniform(-variacion, variacion)
                
                # Calcular valor final (entre 0.1 y 0.95)
                valor = max(0.1, min(0.95, valor_base + ajuste_carga + variacion_individual))
                dims[dim] = round(valor, 4)
            
            dims_por_trabajador[trabajador_id] = dims
        
        print(f"[ADAPTER] Dimensiones sintéticas generadas para {len(dims_por_trabajador)} trabajadores en org {org_id}")
        return dims_por_trabajador