"""
Consolidador del expediente de cumplimiento normativo.
Consolida eventos de 7 tablas en orden cronológico.
"""

import hashlib
import json
import sqlite3
from datetime import datetime
from typing import List, Optional

# Mapeo de códigos de dimensión a nombres simples
NOMBRES_DIM = {
    "CT": "Carga de trabajo", "EM": "Exigencias emocionales",
    "DP": "Desarrollo profesional", "RC": "Reconocimiento",
    "CR": "Conflicto de rol", "QL": "Calidad del liderazgo",
    "CM": "Compañerismo", "IT": "Seguridad laboral",
    "TV": "Equilibrio trabajo-vida", "CJ": "Confianza y justicia",
    "VU": "Vulnerabilidad", "VA": "Violencia y acoso"
}

# Categorías para cada tabla fuente
CATEGORIAS = {
    "ciclo_vigilancia":    "Proceso de vigilancia",
    "comite_aplicacion":   "Comité",
    "acta_comite":         "Comité",
    "ceal_sm_aplicacion":  "Diagnóstico CEAL-SM",
    "grupo_discusion":     "Análisis participativo",
    "medida_intervencion": "Medidas",
    "medida_historial":    "Medidas",
    "hito_normativo":      "Hitos normativos"
}


def _evento(categoria, fecha, descripcion, responsable, estado, tiene_evidencia, dimension=None):
    """Crea un objeto evento estándar."""
    return {
        "categoria": categoria,
        "fecha": fecha,
        "descripcion": descripcion,
        "responsable": responsable,
        "estado": estado,
        "tiene_evidencia": tiene_evidencia,
        "dimension": dimension
    }


def consolidar_linea_tiempo(
    organizacion_id: str,
    db: sqlite3.Connection,
    fecha_inicio: Optional[str] = None,
    fecha_fin: Optional[str] = None
) -> List[dict]:
    """
    Consolida todos los eventos normativos en orden cronológico.
    Cada evento tiene categoría, descripción en lenguaje simple y estado.
    """
    eventos = []
    fin = fecha_fin or datetime.now().isoformat()
    inicio = fecha_inicio or "2020-01-01"

    cursor = db.cursor()

    # 1. Ciclo de vigilancia
    cursor.execute("""
        SELECT fecha_inicio, numero_ciclo, egreso_programa, estado
        FROM ciclo_vigilancia
        WHERE organizacion_id = ? AND fecha_inicio BETWEEN ? AND ?
    """, (organizacion_id, inicio, fin))
    for row in cursor.fetchall():
        fecha = row[0]
        numero = row[1]
        egreso = row[2]
        desc = (f"Egreso del Programa de Vigilancia — Ciclo N°{numero}"
                if egreso
                else f"Inicio del Ciclo de Vigilancia N°{numero}")
        eventos.append(_evento("Proceso de vigilancia", fecha,
                               desc, "Organización", "cumplido", False, None))

    # 2. Constitución del comité
    cursor.execute("""
        SELECT fecha_constitucion, n_miembros_employer, n_miembros_trabajadores, es_paritario
        FROM comite_aplicacion
        WHERE organizacion_id = ? AND fecha_constitucion BETWEEN ? AND ?
    """, (organizacion_id, inicio, fin))
    for row in cursor.fetchall():
        fecha = row[0]
        n_emp = row[1] or 0
        n_trab = row[2] or 0
        n = n_emp + n_trab
        paritario = "paritario" if row[3] else "no paritario"
        eventos.append(_evento("Comité", fecha,
                               f"Constitución del Comité de Aplicación — {n} integrantes, {paritario}",
                               "Organización", "cumplido", True, None))

    # 3. Actas del comité
    cursor.execute("""
        SELECT ac.fecha_reunion, ac.acta_archivo
        FROM acta_comite ac
        JOIN comite_aplicacion ca ON ac.comite_id = ca.id
        WHERE ca.organizacion_id = ? AND ac.fecha_reunion BETWEEN ? AND ?
        ORDER BY ac.fecha_reunion
    """, (organizacion_id, inicio, fin))
    for row in cursor.fetchall():
        fecha = row[0]
        tiene_ev = bool(row[1])
        eventos.append(_evento("Comité", fecha,
                               "Acta de reunión del Comité de Aplicación",
                               "Secretaría", "cumplido", tiene_ev, None))

    # 4. Aplicación CEAL-SM
    cursor.execute("""
        SELECT fecha_aplicacion, n_respuestas, estado_riesgo_ct
        FROM ceal_sm_aplicacion
        WHERE organizacion_id = ? AND fecha_aplicacion BETWEEN ? AND ?
    """, (organizacion_id, inicio, fin))
    for row in cursor.fetchall():
        fecha = row[0]
        n_resp = row[1]
        estado_riesgo = row[2] or "no determinado"
        valido = n_resp and n_resp >= 26
        estado = "cumplido" if valido else "pendiente"
        desc = f"Aplicación del cuestionario CEAL-SM — {n_resp or 0} respuestas, riesgo {estado_riesgo}"
        eventos.append(_evento("Diagnóstico CEAL-SM", fecha, desc,
                               "Organización", estado, valido, None))

    # 5. Grupos de discusión (análisis participativo)
    cursor.execute("""
        SELECT gd.fecha_sesion, gd.archivo_acta
        FROM grupo_discusion gd
        JOIN ceal_sm_aplicacion ca ON gd.aplicacion_id = ca.id
        WHERE ca.organizacion_id = ? AND gd.fecha_sesion BETWEEN ? AND ?
    """, (organizacion_id, inicio, fin))
    for row in cursor.fetchall():
        fecha = row[0]
        tiene_ev = bool(row[1])
        eventos.append(_evento("Análisis participativo", fecha,
                               "Sesión de grupo de discusión para análisis de resultados",
                               "Organización", "cumplido", tiene_ev, None))

    # 6. Medidas de intervención
    cursor.execute("""
        SELECT fecha_prescripcion, dimension, descripcion, estado,
               evidencia_corto, evidencia_mediano, evidencia_largo
        FROM medida_intervencion
        WHERE organizacion_id = ? AND fecha_prescripcion BETWEEN ? AND ?
    """, (organizacion_id, inicio, fin))
    for row in cursor.fetchall():
        fecha = row[0]
        dim = row[1]
        descripcion = row[2]
        estado_med = row[3]
        tiene_ev = bool(row[4] or row[5] or row[6])
        nombre_dim = NOMBRES_DIM.get(dim, dim)
        estado_evento = "cumplido" if estado_med in ["verificada", "ejecucion"] else "pendiente"
        eventos.append(_evento("Medidas", fecha,
                               f"Prescripción de medida: {descripcion[:60]} — Dimensión: {nombre_dim}",
                               "OAL", estado_evento, tiene_ev, dim))

    # 7. Historial de medidas (cambios de estado)
    cursor.execute("""
        SELECT mh.fecha_cambio, mh.estado_nuevo, mi.descripcion
        FROM medida_historial mh
        JOIN medida_intervencion mi ON mh.medida_id = mi.id
        WHERE mi.organizacion_id = ? AND mh.fecha_cambio BETWEEN ? AND ?
        ORDER BY mh.fecha_cambio
    """, (organizacion_id, inicio, fin))
    for row in cursor.fetchall():
        fecha = row[0]
        estado_nuevo = row[1]
        descripcion = row[2]
        eventos.append(_evento("Medidas", fecha,
                               f"Actualización de medida '{descripcion[:50]}...' — {estado_nuevo}",
                               "Organización", "cumplido", False, None))

    # 8. Hitos normativos
    cursor.execute("""
        SELECT fecha_requerida, fecha_cumplimiento, descripcion, tipo, estado
        FROM hito_normativo
        WHERE organizacion_id = ? AND fecha_requerida BETWEEN ? AND ?
        ORDER BY fecha_requerida
    """, (organizacion_id, inicio, fin))
    for row in cursor.fetchall():
        fecha_req = row[0]
        fecha_cumpl = row[1]
        descripcion = row[2]
        tipo = row[3]
        estado_hito = row[4]
        
        estado_evento = "cumplido" if fecha_cumpl else ("vencido" if fecha_req < datetime.now().isoformat() else "pendiente")
        eventos.append(_evento("Hitos normativos", fecha_req,
                               f"{tipo.replace('_', ' ').title()}: {descripcion}",
                               "Organización", estado_evento, bool(fecha_cumpl), None))

    # Ordenar cronológicamente
    eventos.sort(key=lambda e: e["fecha"])
    
    return eventos


def calcular_resumen_cumplimiento(linea_tiempo: List[dict]) -> dict:
    """Calcula resumen estadístico de cumplimiento."""
    total = len(linea_tiempo)
    if total == 0:
        return {"total": 0, "cumplidos": 0, "porcentaje": 0}
    
    cumplidos = sum(1 for e in linea_tiempo if e["estado"] == "cumplido")
    porcentaje = round(cumplidos * 100 / total, 1)
    
    # Agrupar por categoría
    por_categoria = {}
    for e in linea_tiempo:
        cat = e["categoria"]
        if cat not in por_categoria:
            por_categoria[cat] = {"total": 0, "cumplidos": 0}
        por_categoria[cat]["total"] += 1
        if e["estado"] == "cumplido":
            por_categoria[cat]["cumplidos"] += 1
    
    return {
        "total": total,
        "cumplidos": cumplidos,
        "porcentaje": porcentaje,
        "por_categoria": por_categoria
    }


def calcular_hash_integridad(linea_tiempo: List[dict]) -> str:
    """Calcula hash SHA-256 de la línea de tiempo para integridad."""
    contenido = json.dumps(linea_tiempo, sort_keys=True, default=str)
    return hashlib.sha256(contenido.encode()).hexdigest()