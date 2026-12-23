"""
Rutas de Micropulsos para la API VoxMi
"""

from fastapi import APIRouter, Depends, HTTPException, Request
from typing import Optional, List
import sqlite3
from datetime import datetime
import json

from app.api.dependencies import get_db, get_current_user, get_current_empresa, get_current_worker, success_response, error_response
from app.core.abm.micropulso_service import (
    configurar_micropulso,
    obtener_configuracion,
    cargar_trabajadores_csv,
    programar_micropulsos,
    enviar_micropulsos,
    registrar_respuesta,
    cerrar_periodo,
    obtener_ultimo_agregado
)

router = APIRouter(prefix="/micropulsos", tags=["Micropulsos"])


@router.get("/mis-encuestas")
async def mis_encuestas(
    db=Depends(get_db),
    current_user: dict = Depends(get_current_worker),
):
    rows = db.execute("""
        SELECT l.token, l.fecha_vencimiento, l.usado, p.mes, p.año, p.estado
        FROM link_micropulso l
        JOIN trabajador t ON t.hash_id = l.trabajador_hash
        JOIN programacion_micropulso p ON p.id = l.programacion_id
        JOIN config_micropulso c ON c.id = p.config_id AND c.organizacion_id = t.organizacion_id
        WHERE LOWER(t.email) = LOWER(?) AND t.organizacion_id = ? AND t.activo = 1
        ORDER BY p.año DESC, p.mes DESC
    """, (current_user['email'], current_user['organizacion_id'])).fetchall()
    ahora = datetime.now().isoformat()
    return success_response([
        {
            'token': row['token'] if not row['usado'] and row['fecha_vencimiento'] >= ahora and row['estado'] == 'enviado' else None,
            'fecha_vencimiento': row['fecha_vencimiento'],
            'mes': row['mes'], 'año': row['año'],
            'estado': 'respondida' if row['usado'] else ('pendiente' if row['fecha_vencimiento'] >= ahora and row['estado'] == 'enviado' else 'cerrada'),
        }
        for row in rows
    ])


@router.get("/preguntas/{token}")
async def preguntas_micropulso(token: str, db=Depends(get_db)):
    row = db.execute("""
        SELECT l.fecha_vencimiento, l.usado, p.estado, p.preguntas_seleccionadas
        FROM link_micropulso l JOIN programacion_micropulso p ON p.id = l.programacion_id
        WHERE l.token = ?
    """, (token,)).fetchone()
    if not row or row['usado'] or row['estado'] != 'enviado' or row['fecha_vencimiento'] < datetime.now().isoformat():
        return error_response('LINK_INVALIDO', 'La encuesta ya no está disponible')
    preguntas = json.loads(row['preguntas_seleccionadas'] or '[]')
    return success_response({
        'preguntas': [{'codigo': p['codigo'], 'pregunta': p['pregunta']} for p in preguntas],
        'info': {'titulo': 'Encuesta de seguimiento', 'fecha_limite': row['fecha_vencimiento'][:10]},
    })


@router.get("/config")
async def get_configuracion(
    organizacion_id: str,
    db: sqlite3.Connection = Depends(get_db),
    current_user: dict = Depends(get_current_user)
):
    """
    Obtiene la configuración de micropulsos de una organización.
    """
    # Verificar permisos
    if current_user['rol'] != 'super_admin_oal':
        if current_user.get('organizacion_id') != organizacion_id:
            return error_response("FORBIDDEN", "No tiene permisos")
    
    config = obtener_configuracion(organizacion_id)
    
    if not config:
        return success_response({"configurado": False})
    
    return success_response({
        "configurado": True,
        "frecuencia": config['frecuencia'],
        "dia_envio": config['dia_envio'],
        "hora_envio": config['hora_envio'],
        "dimensiones_priorizadas": config['dimensiones_priorizadas'],
        "activo": config['activo']
    })


@router.put("/config")
async def update_configuracion(
    organizacion_id: str,
    frecuencia: str = "mensual",
    dia_envio: int = 1,
    hora_envio: str = "09:00",
    dimensiones_priorizadas: Optional[List[str]] = None,
    db: sqlite3.Connection = Depends(get_db),
    current_user: dict = Depends(get_current_empresa)
):
    """
    Actualiza la configuración de micropulsos.
    """
    # Verificar permisos
    if current_user['rol'] != 'super_admin_oal':
        if current_user.get('organizacion_id') != organizacion_id:
            return error_response("FORBIDDEN", "No tiene permisos")
    
    try:
        config_id = configurar_micropulso(
            organizacion_id=organizacion_id,
            frecuencia=frecuencia,
            dia_envio=dia_envio,
            hora_envio=hora_envio,
            dimensiones_priorizadas=dimensiones_priorizadas
        )
        
        return success_response({
            "config_id": config_id,
            "message": "Configuración actualizada"
        })
        
    except Exception as e:
        return error_response("CONFIG_ERROR", str(e))


@router.post("/cargar-trabajadores")
async def cargar_trabajadores(
    organizacion_id: str,
    centro_costo_id: str,
    archivo_base64: str,
    db: sqlite3.Connection = Depends(get_db),
    current_user: dict = Depends(get_current_empresa)
):
    """
    Carga trabajadores desde archivo CSV (base64).
    
    El archivo debe tener una columna 'email'.
    """
    import base64
    import tempfile
    
    # Verificar permisos
    if current_user['rol'] != 'super_admin_oal':
        if current_user.get('organizacion_id') != organizacion_id:
            return error_response("FORBIDDEN", "No tiene permisos")
    
    try:
        # Decodificar base64
        csv_content = base64.b64decode(archivo_base64).decode('utf-8')
        
        # Guardar temporalmente
        with tempfile.NamedTemporaryFile(mode='w', delete=False, suffix='.csv') as tmp:
            tmp.write(csv_content)
            tmp_path = tmp.name
        
        resultado = cargar_trabajadores_csv(
            organizacion_id=organizacion_id,
            archivo_csv=tmp_path,
            centro_costo_id=centro_costo_id
        )
        
        import os
        os.unlink(tmp_path)
        
        return success_response(resultado)
        
    except Exception as e:
        return error_response("UPLOAD_ERROR", str(e))


@router.post("/programar")
async def programar(
    organizacion_id: str,
    db: sqlite3.Connection = Depends(get_db),
    current_user: dict = Depends(get_current_empresa)
):
    """
    Programa manualmente el envío de micropulsos.
    """
    # Verificar permisos
    if current_user['rol'] != 'super_admin_oal':
        if current_user.get('organizacion_id') != organizacion_id:
            return error_response("FORBIDDEN", "No tiene permisos")
    
    try:
        resultado = programar_micropulsos(organizacion_id)
        
        if 'error' in resultado:
            return error_response("PROGRAM_ERROR", resultado['error'])
        
        return success_response(resultado)
        
    except Exception as e:
        return error_response("PROGRAM_ERROR", str(e))


@router.post("/enviar/{programacion_id}")
async def enviar(
    programacion_id: str,
    db: sqlite3.Connection = Depends(get_db),
    current_user: dict = Depends(get_current_empresa)
):
    """
    Envía los micropulsos programados.
    """
    try:
        resultado = enviar_micropulsos(programacion_id)
        
        if 'error' in resultado:
            return error_response("SEND_ERROR", resultado['error'])
        
        return success_response(resultado)
        
    except Exception as e:
        return error_response("SEND_ERROR", str(e))


@router.post("/responder/{token}")
async def responder(
    token: str,
    respuestas: dict,
    request: Request
):
    """
    Registra las respuestas de un trabajador (endpoint público).
    """
    try:
        resultado = registrar_respuesta(token, respuestas)
        
        if 'error' in resultado:
            return error_response("RESPONSE_ERROR", resultado['error'])
        
        return success_response({"message": "Respuesta registrada"})
        
    except Exception as e:
        return error_response("RESPONSE_ERROR", str(e))


@router.post("/cerrar/{programacion_id}")
async def cerrar(
    programacion_id: str,
    db: sqlite3.Connection = Depends(get_db),
    current_user: dict = Depends(get_current_empresa)
):
    """
    Cierra el período de micropulsos y calcula agregaciones.
    """
    try:
        resultado = cerrar_periodo(programacion_id)
        
        if 'error' in resultado:
            return error_response("CLOSE_ERROR", resultado['error'])
        
        return success_response(resultado)
        
    except Exception as e:
        return error_response("CLOSE_ERROR", str(e))


@router.get("/resultados")
async def get_resultados(
    organizacion_id: str,
    centro_costo_id: Optional[str] = None,
    db: sqlite3.Connection = Depends(get_db),
    current_user: dict = Depends(get_current_user)
):
    """
    Obtiene los resultados agregados de micropulsos.
    """
    # Verificar permisos
    if current_user['rol'] != 'super_admin_oal':
        if current_user.get('organizacion_id') != organizacion_id:
            return error_response("FORBIDDEN", "No tiene permisos")
    
    agregado = obtener_ultimo_agregado(organizacion_id, centro_costo_id)
    
    if not agregado:
        return success_response({"message": "No hay datos de micropulsos"})
    
    return success_response(agregado)


# =====================================================
# B4.6 — Resultados de encuestas con referente
# =====================================================

@router.get("/resultados/{organizacion_id}")
async def resultados_encuesta(
    organizacion_id: str,
    db: sqlite3.Connection = Depends(get_db),
    current_user: dict = Depends(get_current_user)
):
    """
    Resultados de la encuesta de seguimiento con referente e interpretación.
    Para VIZ-RRHH-I2.
    """
    if current_user["rol"] != "super_admin_oal":
        if current_user.get("organizacion_id") != organizacion_id:
            return error_response("FORBIDDEN", "No tiene permisos")

    from app.core.abm.micropulso_service import _seleccionar_dimensiones_y_referente
    from app.api.routes.ceal_sm import NOMBRES_DIMENSIONES

    cursor = db.cursor()
    sel = _seleccionar_dimensiones_y_referente(organizacion_id, db)

    # Obtener último período de encuesta
    cursor.execute("""
        SELECT dimension, promedio, n_respuestas, mes, año
        FROM micropulso_agregado
        WHERE organizacion_id = ?
        ORDER BY año DESC, mes DESC
        LIMIT 12
    """, (organizacion_id,))
    datos = cursor.fetchall()

    if not datos:
        return success_response({
            "disponible": False,
            "mensaje": "Aún no hay encuestas de seguimiento registradas.",
            "referente": sel["referente"],
            "referente_descripcion": sel["referente_descripcion"],
            "advertencia_referente": sel["advertencia"]
        })

    # Último período
    ultimo_mes = datos[0]["mes"]
    ultimo_año = datos[0]["año"]
    ultimo_periodo = {r["dimension"]: r["promedio"]
                      for r in datos if r["mes"] == ultimo_mes and r["año"] == ultimo_año}

    # Período anterior para tendencia
    anterior_periodo = {}
    for r in datos:
        if r["mes"] != ultimo_mes or r["año"] != ultimo_año:
            if r["dimension"] not in anterior_periodo:
                anterior_periodo[r["dimension"]] = r["promedio"]

    # Valores de referente (benchmark)
    referente_vals = {
        "TV": 2.8, "RC": 2.6, "VU": 2.4, "EM": 2.7, "CJ": 2.5,
        "CT": 2.6, "QL": 2.7, "VA": 2.0, "IT": 2.5, "DP": 2.8
    }

    def _generar_interpretacion(nombre: str, tendencia: str, diferencia: float, tipo_referente: str) -> str:
        if tendencia == "aumentando":
            base = f"'{nombre}' muestra señales de aumento"
        elif tendencia == "disminuyendo":
            base = f"'{nombre}' muestra mejora"
        else:
            base = f"'{nombre}' se mantiene estable"

        if diferencia is not None and tipo_referente == "ceal_propio":
            if diferencia > 0.2:
                base += " — por encima del nivel registrado en el diagnóstico"
            elif diferencia < -0.2:
                base += " — por debajo del nivel registrado en el diagnóstico"

        return base

    dimensiones_resultado = []
    for dim in sel["dimensiones"]:
        val_actual = ultimo_periodo.get(dim)
        if val_actual is None:
            continue
        val_ref = referente_vals.get(dim, 2.5)
        val_ant = anterior_periodo.get(dim)

        diferencia = round(val_actual - val_ref, 2) if val_ref else None
        tendencia = ("aumentando" if val_ant and val_actual > val_ant + 0.1
                     else "disminuyendo" if val_ant and val_actual < val_ant - 0.1
                     else "estable")

        nombre = NOMBRES_DIMENSIONES.get(dim, dim)
        interpretacion = _generar_interpretacion(nombre, tendencia, diferencia, sel["referente"])

        dimensiones_resultado.append({
            "nombre": nombre,
            "valor_actual": round(val_actual, 2),
            "valor_referente": round(val_ref, 2) if val_ref else None,
            "diferencia": diferencia,
            "tendencia": tendencia,
            "interpretacion": interpretacion
        })

    # Mensaje general
    n_aumentando = sum(1 for d in dimensiones_resultado if d["tendencia"] == "aumentando")
    n_mejorando = sum(1 for d in dimensiones_resultado if d["tendencia"] == "disminuyendo")
    total = len(dimensiones_resultado)

    if total == 0 or n_aumentando > total / 2:
        mensaje_general = "Las encuestas de seguimiento muestran señales de aumento del riesgo en varias áreas."
    elif n_mejorando > total / 2:
        mensaje_general = "Las encuestas de seguimiento muestran mejora en las áreas monitoreadas."
    else:
        mensaje_general = "Las encuestas de seguimiento muestran una situación estable."

    return success_response({
        "disponible": True,
        "periodo": {"mes": ultimo_mes, "año": ultimo_año},
        "referente": sel["referente"],
        "referente_descripcion": sel["referente_descripcion"],
        "advertencia_referente": sel["advertencia"],
        "dimensiones": dimensiones_resultado,
        "mensaje_general": mensaje_general
    })
