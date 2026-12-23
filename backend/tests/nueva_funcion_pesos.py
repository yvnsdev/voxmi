# ============================================================
# NUEVA VERSIÓN DE _obtener_pesos_personalizados
# ============================================================
# Esta función debe reemplazar a la existente en abm_service.py
# ============================================================

def _obtener_pesos_personalizados(organizacion_id: str, verbose: bool = False) -> Dict[str, float]:
    """
    Obtiene pesos IEP personalizados para una organización.
    
    Estrategia:
    1. Intentar cargar desde la base de datos (tabla pesos_iep_personalizados)
    2. Si no existen, calcular con personalizar_pesos()
    3. Guardar en la base de datos para futuros usos
    """
    import sqlite3
    import json
    from datetime import datetime
    
    # 1. INTENTAR CARGAR DESDE BD
    try:
        conn = sqlite3.connect("voxmi.db")
        cursor = conn.cursor()
        cursor.execute("""
            SELECT pesos_json, nivel_confianza, fecha_actualizacion
            FROM pesos_iep_personalizados
            WHERE organizacion_id = ?
        """, (organizacion_id,))
        row = cursor.fetchone()
        conn.close()
        
        if row:
            pesos = json.loads(row[0])
            if verbose:
                print(f"[ABM_SERVICE] Pesos cargados desde BD para {organizacion_id[:8]}... (confianza: {row[1]})")
            return pesos
    except Exception as e:
        if verbose:
            print(f"[ABM_SERVICE] Error cargando desde BD: {e}")
    
    # 2. CALCULAR PESOS PERSONALIZADOS
    df_ceal = _obtener_df_ceal_organizacion(organizacion_id)
    dotacion = _obtener_dotacion_organizacion(organizacion_id)
    pesos_ml = get_pesos_iep()
    
    if df_ceal is not None and not df_ceal.empty and dotacion > 0:
        resultado = personalizar_pesos(
            df_ceal=df_ceal,
            pesos_base=pesos_ml,
            n_respuestas=len(df_ceal),
            dotacion=dotacion
        )
        pesos_finales = resultado.pesos_finales
        
        if verbose:
            print(f"[ABM_SERVICE] Pesos personalizados calculados: β={resultado.beta:.3f}, {resultado.nivel_confianza}")
        
        # 3. GUARDAR EN BD
        try:
            conn = sqlite3.connect("voxmi.db")
            cursor = conn.cursor()
            pesos_json = json.dumps(pesos_finales)
            fecha = datetime.now().isoformat()
            
            cursor.execute("""
                INSERT OR REPLACE INTO pesos_iep_personalizados 
                (organizacion_id, pesos_json, fecha_creacion, fecha_actualizacion, nivel_confianza)
                VALUES (?, ?, ?, ?, ?)
            """, (organizacion_id, pesos_json, fecha, fecha, resultado.nivel_confianza))
            conn.commit()
            conn.close()
            
            if verbose:
                print(f"[ABM_SERVICE] Pesos guardados en BD para {organizacion_id[:8]}...")
        except Exception as e:
            if verbose:
                print(f"[ABM_SERVICE] Error guardando pesos: {e}")
        
        return pesos_finales
    
    if verbose:
        print(f"[ABM_SERVICE] Usando pesos ML nacionales (sin datos CEAL)")
    return pesos_ml
