"""
Rutas de CEAL-SM para la API VoxMi
"""

import os
import tempfile
from fastapi import APIRouter, Depends, File, UploadFile, Form
import sqlite3
import pandas as pd

from app.api.dependencies import get_db, get_current_user, get_current_empresa, success_response, error_response
from app.core.abm.ceal_sm_processor import procesar_ceal_sm
from app.core.abm.feedback_validator import comparar_prediccion_con_realidad

router = APIRouter(prefix="/ceal-sm", tags=["CEAL-SM"])


# =====================================================
# B2.2 — Nombres simples de dimensiones (lenguaje normativo)
# =====================================================

NOMBRES_DIMENSIONES = {
    "CT": "Carga de trabajo",
    "EM": "Exigencias emocionales",
    "DP": "Desarrollo profesional",
    "RC": "Reconocimiento",
    "CR": "Conflicto de rol",
    "QL": "Calidad del liderazgo",
    "CM": "Compañerismo",
    "IT": "Seguridad laboral",
    "TV": "Equilibrio trabajo-vida",
    "CJ": "Confianza y justicia",
    "VU": "Vulnerabilidad",
    "VA": "Violencia y acoso"
}

DESCRIPCION_RESULTADO_CT = {
    "bajo":  "La organización no presenta riesgo significativo. Se recomienda mantener el monitoreo preventivo.",
    "medio": "La organización presenta riesgo moderado. El Protocolo MINSAL 2022 establece la obligación de implementar medidas preventivas.",
    "alto":  "La organización presenta riesgo alto. El Protocolo MINSAL 2022 activa el ciclo de vigilancia obligatorio con prescripción de medidas por la OAL."
}


@router.post("/cargar")
async def cargar_ceal_sm(
    organizacion_id: str = Form(...),
    archivo: UploadFile = File(...),
    db: sqlite3.Connection = Depends(get_db),
    current_user: dict = Depends(get_current_empresa)
):
    """
    Carga un archivo CEAL-SM y lo procesa.
    """
    # Verificar permisos
    if current_user['rol'] != 'super_admin_oal':
        if current_user.get('organizacion_id') != organizacion_id:
            return error_response("FORBIDDEN", "No tiene permisos para esta organización")
    
    # Validar extensión
    filename = archivo.filename
    if not (filename.endswith('.csv') or filename.endswith('.xlsx')):
        return error_response("INVALID_FORMAT", "Formato no soportado. Use .csv o .xlsx")
    
    # Guardar archivo temporal
    with tempfile.NamedTemporaryFile(delete=False, suffix=os.path.splitext(filename)[1]) as tmp:
        content = await archivo.read()
        tmp.write(content)
        tmp_path = tmp.name
    
    try:
        # Leer archivo para contar respuestas antes de procesar
        if filename.endswith('.csv'):
            df = pd.read_csv(tmp_path)
        else:
            df = pd.read_excel(tmp_path)
        
        # Validar muestra mínima (Manual SUSESO pág. 18)
        if len(df) < 26:
            return error_response(
                "INSUFFICIENT_SAMPLE",
                f"La muestra debe tener al menos 26 respuestas. Se recibieron {len(df)}."
            )
        
        resultado = procesar_ceal_sm(
            organizacion_id=organizacion_id,
            archivo_path=tmp_path,
            guardar_respuestas=True,
            verbose=False
        )
        
        # =====================================================
        # Sprint 5: Validar predicciones con feedback real
        # =====================================================
        try:
            from app.core.abm.feedback_validator import comparar_prediccion_con_realidad
            comparar_prediccion_con_realidad(organizacion_id, resultado['aplicacion_id'])
        except Exception as e:
            import logging
            logging.warning(f"Error en validación de feedback: {e}")
        
        return success_response({
            "aplicacion_id": resultado['aplicacion_id'],
            "estado_riesgo_ct": resultado['estado_riesgo_ct'],
            "puntaje_total": resultado['puntaje_total'],
            "n_respuestas": resultado['n_respuestas'],
            "factores_protectores": resultado['factores_protectores'],
            "resumen_dimensiones": resultado['resumen_dimensiones']
        })
    except Exception as e:
        return error_response("PROCESSING_ERROR", f"Error procesando archivo: {str(e)}")
    finally:
        if os.path.exists(tmp_path):
            os.unlink(tmp_path)


@router.get("/{aplicacion_id}")
async def obtener_resultados(
    aplicacion_id: str,
    db: sqlite3.Connection = Depends(get_db),
    current_user: dict = Depends(get_current_user)
):
    """
    Obtiene los resultados de una aplicación CEAL-SM.
    """
    cursor = db.cursor()
    
    cursor.execute("""
        SELECT id, organizacion_id, fecha_aplicacion, n_respuestas,
               estado_riesgo_ct, puntaje_total, nivel_granularidad
        FROM ceal_sm_aplicacion
        WHERE id = ?
    """, (aplicacion_id,))
    
    aplicacion = cursor.fetchone()
    
    if not aplicacion:
        return error_response("NOT_FOUND", "Aplicación no encontrada")
    
    # Verificar permisos
    if current_user['rol'] != 'super_admin_oal':
        if current_user.get('organizacion_id') != aplicacion['organizacion_id']:
            return error_response("FORBIDDEN", "No tiene permisos")
    
    cursor.execute("""
        SELECT dimension, pct_riesgo_bajo, pct_riesgo_medio, pct_riesgo_alto,
               puntaje_asignado, pregunta_top_codigo, pregunta_top_puntaje
        FROM ceal_sm_dimension_normativo
        WHERE aplicacion_id = ?
        ORDER BY dimension
    """, (aplicacion_id,))
    
    dimensiones = []
    for row in cursor.fetchall():
        dimensiones.append({
            "dimension": row[0],
            "pct_riesgo_bajo": row[1],
            "pct_riesgo_medio": row[2],
            "pct_riesgo_alto": row[3],
            "puntaje_asignado": row[4],
            "pregunta_critica_codigo": row[5],
            "pregunta_critica_puntaje": row[6]
        })
    
    cursor.execute("""
        SELECT dimension, porcentaje_riesgo_bajo
        FROM ceal_sm_factor_protector
        WHERE aplicacion_id = ?
    """, (aplicacion_id,))
    
    factores_protectores = [
        {"dimension": row[0], "porcentaje_riesgo_bajo": row[1]}
        for row in cursor.fetchall()
    ]
    
    return success_response({
        "id": aplicacion[0],
        "organizacion_id": aplicacion[1],
        "fecha_aplicacion": aplicacion[2],
        "n_respuestas": aplicacion[3],
        "estado_riesgo_ct": aplicacion[4],
        "puntaje_total": aplicacion[5],
        "nivel_granularidad": aplicacion[6],
        "dimensiones": dimensiones,
        "factores_protectores": factores_protectores
    })


# =====================================================
# B2.2 — Resultados CEAL con nombres simples
# =====================================================

@router.get("/resultados/{organizacion_id}")
async def resultados_ceal_organizacion(
    organizacion_id: str,
    db: sqlite3.Connection = Depends(get_db),
    current_user: dict = Depends(get_current_user)
):
    """
    Resultados completos del último CEAL-SM para VIZ-RRHH-N2.
    Retorna nombres simples de dimensiones, nunca códigos técnicos en campos de texto.
    """
    if current_user["rol"] != "super_admin_oal":
        if current_user.get("organizacion_id") != organizacion_id:
            return error_response("FORBIDDEN", "No tiene permisos")

    cursor = db.cursor()

    # Obtener última aplicación válida
    cursor.execute("""
        SELECT id, fecha_aplicacion, n_respuestas, estado_riesgo_ct, puntaje_total
        FROM ceal_sm_aplicacion
        WHERE organizacion_id = ? AND n_respuestas >= 26
        ORDER BY fecha_aplicacion DESC LIMIT 1
    """, (organizacion_id,))
    aplicacion = cursor.fetchone()

    if not aplicacion:
        return success_response({
            "disponible": False,
            "mensaje": "El cuestionario CEAL-SM aún no ha sido aplicado o no tiene el mínimo de respuestas requeridas.",
            "accion_sugerida": "Cargar los resultados del cuestionario CEAL-SM"
        })

    # Obtener dimensiones
    cursor.execute("""
        SELECT dimension, pct_riesgo_bajo, pct_riesgo_medio, pct_riesgo_alto, puntaje_asignado
        FROM ceal_sm_dimension_normativo
        WHERE aplicacion_id = ?
        ORDER BY pct_riesgo_alto DESC
    """, (aplicacion["id"],))
    dimensiones_raw = cursor.fetchall()

    # Obtener factores protectores
    cursor.execute("""
        SELECT dimension, porcentaje_riesgo_bajo
        FROM ceal_sm_factor_protector
        WHERE aplicacion_id = ?
        ORDER BY porcentaje_riesgo_bajo DESC
    """, (aplicacion["id"],))
    protectores_raw = cursor.fetchall()
    dims_protectoras = {r["dimension"] for r in protectores_raw}

    # Ordenar por riesgo alto descendente para identificar top 3 críticas
    dims_ordenadas = sorted(dimensiones_raw,
                            key=lambda x: x["pct_riesgo_alto"], reverse=True)
    top3_criticas = {d["dimension"] for d in dims_ordenadas[:3]}

    dimensiones = []
    for dim in dimensiones_raw:
        codigo = dim["dimension"]
        dimensiones.append({
            "codigo": codigo,
            "nombre": NOMBRES_DIMENSIONES.get(codigo, codigo),
            "pct_riesgo_bajo": dim["pct_riesgo_bajo"],
            "pct_riesgo_medio": dim["pct_riesgo_medio"],
            "pct_riesgo_alto": dim["pct_riesgo_alto"],
            "puntaje_asignado": dim["puntaje_asignado"],
            "es_factor_protector": codigo in dims_protectoras,
            "es_critica": codigo in top3_criticas
        })

    # Aplicación anterior para comparación
    cursor.execute("""
        SELECT fecha_aplicacion, estado_riesgo_ct
        FROM ceal_sm_aplicacion
        WHERE organizacion_id = ? AND n_respuestas >= 26
        AND id != ?
        ORDER BY fecha_aplicacion DESC LIMIT 1
    """, (organizacion_id, aplicacion["id"]))
    anterior = cursor.fetchone()

    estado_ct = aplicacion["estado_riesgo_ct"] or "bajo"

    return success_response({
        "disponible": True,
        "aplicacion_id": aplicacion["id"],
        "fecha_aplicacion": aplicacion["fecha_aplicacion"],
        "n_respuestas": aplicacion["n_respuestas"],
        "resultado_ct": {
            "estado": estado_ct,
            "puntaje_total": aplicacion["puntaje_total"],
            "descripcion": DESCRIPCION_RESULTADO_CT.get(estado_ct, "")
        },
        "dimensiones": dimensiones,
        "factores_protectores": [
            {
                "nombre": NOMBRES_DIMENSIONES.get(r["dimension"], r["dimension"]),
                "porcentaje_riesgo_bajo": r["porcentaje_riesgo_bajo"]
            }
            for r in protectores_raw
        ],
        "aplicacion_anterior": {
            "fecha": anterior["fecha_aplicacion"],
            "estado": anterior["estado_riesgo_ct"]
        } if anterior else None
    })