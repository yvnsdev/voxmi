"""
Rutas de Gestión para la API VoxMi
"""

from fastapi import APIRouter, Depends, HTTPException
from typing import Optional, List
import sqlite3
from datetime import datetime
import uuid

from app.api.dependencies import get_db, get_current_user, get_current_oal, get_current_empresa, success_response, error_response
from app.core.abm.gestion_service import (
    registrar_comite,
    agregar_miembro,
    registrar_acta,
    obtener_comite,
    prescribir_medida,
    actualizar_estado_medida,
    obtener_medidas_por_organizacion,
    iniciar_ciclo_vigilancia,
    avanzar_etapa_ciclo,
    obtener_ciclo_activo,
    obtener_hitos_pendientes,
    registrar_cumplimiento_hito,
    registrar_grupo_discusion
)
from app.core.abm.gestion_service import ComiteAplicacion, ComiteMiembro, ActaComite, MedidaIntervencion

router = APIRouter(prefix="/gestion", tags=["Gestión"])


# =====================================================
# B2.1 — Definición de las 7 etapas del ciclo de vigilancia
# =====================================================

ETAPAS_CICLO = [
    {
        "numero": 1,
        "nombre": "Constitución del Comité de Aplicación",
        "descripcion": "Formar el comité paritario que liderará el proceso de vigilancia",
        "normativa": "Protocolo MINSAL 2022",
        "tabla_fuente": "comite_aplicacion",
        "accion_disponible": "Registrar constitución del comité"
    },
    {
        "numero": 2,
        "nombre": "Planificación de la aplicación",
        "descripcion": "Definir las unidades de análisis y comunicar el proceso a los trabajadores",
        "normativa": "Manual SUSESO",
        "tabla_fuente": "etapa_ciclo",
        "accion_disponible": "Registrar planificación"
    },
    {
        "numero": 3,
        "nombre": "Aplicación del cuestionario CEAL-SM",
        "descripcion": "Aplicar el cuestionario oficial y procesar los resultados",
        "normativa": "Manual SUSESO / SUSESO 2023",
        "tabla_fuente": "ceal_sm_aplicacion",
        "accion_disponible": "Cargar cuestionario CEAL-SM"
    },
    {
        "numero": 4,
        "nombre": "Análisis participativo",
        "descripcion": "Realizar grupos de discusión para analizar los resultados con los trabajadores",
        "normativa": "Protocolo MINSAL 2022",
        "tabla_fuente": "etapa_ciclo",
        "accion_disponible": "Registrar grupo de discusión"
    },
    {
        "numero": 5,
        "nombre": "Prescripción de medidas",
        "descripcion": "La OAL prescribe las medidas de intervención según los resultados",
        "normativa": "Protocolo MINSAL 2022",
        "tabla_fuente": "medida_intervencion",
        "accion_disponible": None
    },
    {
        "numero": 6,
        "nombre": "Implementación y seguimiento de medidas",
        "descripcion": "Ejecutar las medidas prescritas y verificar su avance en los plazos definidos",
        "normativa": "Protocolo MINSAL 2022",
        "tabla_fuente": "medida_intervencion",
        "accion_disponible": "Actualizar estado de medidas"
    },
    {
        "numero": 7,
        "nombre": "Verificación y evaluación del ciclo",
        "descripcion": "Verificar el cumplimiento de las medidas y evaluar los resultados del ciclo",
        "normativa": "Protocolo MINSAL 2022",
        "tabla_fuente": "ciclo_vigilancia",
        "accion_disponible": "Registrar verificación final"
    }
]


# =====================================================
# Comité de Aplicación
# =====================================================

@router.get("/comite")
async def get_comite(
    organizacion_id: str,
    db: sqlite3.Connection = Depends(get_db),
    current_user: dict = Depends(get_current_user)
):
    """
    Obtiene el comité de aplicación activo de una organización.
    """
    # Verificar permisos
    if current_user['rol'] != 'super_admin_oal':
        if current_user.get('organizacion_id') != organizacion_id:
            return error_response("FORBIDDEN", "No tiene permisos")
    
    comite = obtener_comite(organizacion_id)
    
    if not comite:
        return success_response({"existe": False})
    
    return success_response({
        "existe": True,
        "id": comite['id'],
        "estado": comite['estado'],
        "fecha_constitucion": comite['fecha_constitucion'],
        "es_paritario": comite['es_paritario'],
        "miembros": comite.get('miembros', []),
        "actas": comite.get('actas', [])
    })


@router.post("/comite/registrar")
async def create_comite(
    organizacion_id: str,
    miembros: List[dict],
    centro_trabajo: Optional[str] = None,
    acta_constitucion_base64: Optional[str] = None,
    db: sqlite3.Connection = Depends(get_db),
    current_user: dict = Depends(get_current_empresa)
):
    """
    Registra un nuevo comité de aplicación.
    """
    # Verificar permisos
    if current_user['rol'] != 'super_admin_oal':
        if current_user.get('organizacion_id') != organizacion_id:
            return error_response("FORBIDDEN", "No tiene permisos")
    
    try:
        comite = ComiteAplicacion(
            organizacion_id=organizacion_id,
            centro_trabajo=centro_trabajo,
            estado="constituido",
            fecha_constitucion=datetime.now().isoformat(),
            fecha_inicio_operaciones=datetime.now().isoformat(),
            acta_constitucion_firmada=acta_constitucion_base64 is not None,
            acta_constitucion_archivo=acta_constitucion_base64,
            n_miembros_empleador=len([m for m in miembros if m.get('tipo') == 'empleador']),
            n_miembros_trabajadores=len([m for m in miembros if m.get('tipo') == 'trabajador']),
            es_paritario=True
        )
        
        comite_id = registrar_comite(comite)
        
        for miembro in miembros:
            miembro_obj = ComiteMiembro(
                comite_id=comite_id,
                nombre=miembro['nombre'],
                tipo=miembro['tipo'],
                cargo=miembro.get('cargo'),
                rol=miembro.get('rol', 'titular'),
                email=miembro.get('email'),
                telefono=miembro.get('telefono')
            )
            agregar_miembro(miembro_obj)
        
        return success_response({
            "comite_id": comite_id,
            "message": "Comité registrado correctamente"
        })
        
    except Exception as e:
        return error_response("COMITE_ERROR", str(e))


@router.post("/comite/acta")
async def create_acta(
    comite_id: str,
    tipo: str,
    temas_tratados: str,
    acuerdos: str,
    asistentes: List[str],
    numero_acta: Optional[int] = None,
    db: sqlite3.Connection = Depends(get_db),
    current_user: dict = Depends(get_current_empresa)
):
    """
    Registra una nueva acta del comité.
    """
    try:
        acta = ActaComite(
            comite_id=comite_id,
            tipo=tipo,
            numero_acta=numero_acta or 1,
            fecha_reunion=datetime.now().isoformat(),
            asistentes=",".join(asistentes),
            temas_tratados=temas_tratados,
            acuerdos=acuerdos,
            acta_firmada=False
        )
        
        acta_id = registrar_acta(acta)
        
        return success_response({
            "acta_id": acta_id,
            "message": "Acta registrada correctamente"
        })
        
    except Exception as e:
        return error_response("ACTA_ERROR", str(e))


# =====================================================
# B2.1 — Estado del ciclo de vigilancia consolidado
# =====================================================

def _obtener_estado_etapa(organizacion_id: str, etapa_def: dict, ciclo, cursor) -> tuple:
    fuente = etapa_def["tabla_fuente"]
    print(f"DEBUG_FUENTE: etapa={etapa_def['numero']}, fuente={fuente}")  
    
    if fuente == "comite_aplicacion":
        cursor.execute("""
            SELECT fecha_constitucion, acta_constitucion_archivo
            FROM comite_aplicacion
            WHERE organizacion_id = ? AND (estado = 'constituido' OR estado = 'activo')
            ORDER BY fecha_constitucion DESC LIMIT 1
        """, (organizacion_id,))
        row = cursor.fetchone()
        if row:
            return ("completada", row["fecha_constitucion"], None, bool(row["acta_constitucion_archivo"]))
        return ("pendiente", None, None, False)
    
    elif fuente == "etapa_ciclo":
        mapeo_etapas = {
            2: "planificacion",
            4: "analisis_participativo",
        }
        etapa_nombre = mapeo_etapas.get(etapa_def["numero"])
        
        # === LÍNEAS AGREGADAS PARA DEBUG ===
        print(f"DEBUG: etapa_numero={etapa_def['numero']}, nombre={etapa_nombre}")
        if ciclo:
            print(f"DEBUG: ciclo_id={ciclo['id']}")
        else:
            print("DEBUG: ciclo es None")
        # =================================
        
        if etapa_nombre and ciclo:
            cursor.execute("""
                SELECT estado, fecha_termino
                FROM etapa_ciclo
                WHERE ciclo_id = ? AND etapa = ?
                ORDER BY created_at DESC LIMIT 1
            """, (ciclo["id"], etapa_nombre))
            row = cursor.fetchone()
            
            # === LÍNEA AGREGADA ===
            print(f"DEBUG: estado={row['estado'] if row else 'None'}, fecha_termino={row['fecha_termino'] if row else 'None'}")
            # =======================
            
            if row:
                estado_bd = row["estado"]
                if estado_bd == "completada":
                    return ("completada", row["fecha_termino"], None, False)
                elif estado_bd == "en_curso":
                    return ("en_curso", None, None, False)
            return ("pendiente", None, None, False)
        
        return ("pendiente", None, None, False)
    elif fuente == "ceal_sm_aplicacion":
        cursor.execute("""
            SELECT fecha_aplicacion, n_respuestas
            FROM ceal_sm_aplicacion
            WHERE organizacion_id = ? AND n_respuestas >= 26
            ORDER BY fecha_aplicacion DESC LIMIT 1
        """, (organizacion_id,))
        row = cursor.fetchone()
        if row:
            return ("completada", row["fecha_aplicacion"], None, True)
        return ("pendiente", None, None, False)
    
    elif fuente == "grupo_discusion":
        cursor.execute("""
            SELECT fecha_sesion, archivo_acta
            FROM grupo_discusion gd
            JOIN ceal_sm_aplicacion ca ON gd.aplicacion_id = ca.id
            WHERE ca.organizacion_id = ?
            ORDER BY fecha_sesion DESC LIMIT 1
        """, (organizacion_id,))
        row = cursor.fetchone()
        if row:
            return ("completada", row["fecha_sesion"], None, bool(row["archivo_acta"]))
        return ("pendiente", None, None, False)
    
    elif fuente == "medida_intervencion":
        cursor.execute("""
            SELECT fecha_prescripcion
            FROM medida_intervencion
            WHERE organizacion_id = ?
            ORDER BY fecha_prescripcion DESC LIMIT 1
        """, (organizacion_id,))
        row = cursor.fetchone()
        if row:
            return ("completada", row["fecha_prescripcion"], None, False)
        return ("pendiente", None, None, False)
    
    elif fuente == "ciclo_vigilancia":
        if ciclo and ciclo["estado"] == "cerrado":
            return ("completada", ciclo["fecha_inicio"], None, False)
        return ("en_curso" if ciclo else "pendiente", None, None, False)
    
    else:
        return ("pendiente", None, None, False)


def _obtener_proximo_hito(organizacion_id: str, cursor) -> dict:
    cursor.execute("""
        SELECT tipo, descripcion, fecha_requerida
        FROM hito_normativo
        WHERE organizacion_id = ? AND estado = 'pendiente'
        AND fecha_requerida >= date('now')
        ORDER BY fecha_requerida ASC
        LIMIT 1
    """, (organizacion_id,))
    row = cursor.fetchone()
    if row:
        from datetime import datetime
        dias = (datetime.fromisoformat(row["fecha_requerida"]) - datetime.now()).days
        return {
            "descripcion": row["descripcion"],
            "fecha_requerida": row["fecha_requerida"],
            "dias_restantes": max(0, dias)
        }
    return None


def _calcular_primer_paso(etapas: list) -> str:
    for etapa in etapas:
        if etapa["estado"] in ["pendiente", "en_curso"] and etapa["accion_disponible"]:
            return etapa["accion_disponible"]
    return None


@router.get("/ciclo/estado/{organizacion_id}")
async def estado_ciclo_consolidado(
    organizacion_id: str,
    db: sqlite3.Connection = Depends(get_db),
    current_user: dict = Depends(get_current_user)
):
    if current_user["rol"] != "super_admin_oal":
        if current_user.get("organizacion_id") != organizacion_id:
            return error_response("FORBIDDEN", "No tiene permisos")

    cursor = db.cursor()
    cursor.execute("""
        SELECT id, numero_ciclo, fecha_inicio, estado
        FROM ciclo_vigilancia
        WHERE organizacion_id = ? AND (egreso_programa = 0 OR egreso_programa IS NULL)
        ORDER BY numero_ciclo DESC LIMIT 1
    """, (organizacion_id,))
    ciclo = cursor.fetchone()

    etapas = []
    for etapa_def in ETAPAS_CICLO:
        estado, fecha_cumplimiento, fecha_limite, tiene_evidencia = _obtener_estado_etapa(
            organizacion_id, etapa_def, ciclo, cursor
        )
        etapas.append({
            "numero": etapa_def["numero"],
            "nombre": etapa_def["nombre"],
            "descripcion": etapa_def["descripcion"],
            "normativa": etapa_def["normativa"],
            "estado": estado,
            "fecha_cumplimiento": fecha_cumplimiento,
            "fecha_limite": fecha_limite,
            "tiene_evidencia": tiene_evidencia,
            "accion_disponible": etapa_def["accion_disponible"] if estado in ["en_curso", "pendiente"] else None
        })

    etapa_actual = next((e for e in etapas if e["estado"] == "en_curso"), None)
    proximo_hito = _obtener_proximo_hito(organizacion_id, cursor)
    completadas = sum(1 for e in etapas if e["estado"] == "completada")
    porcentaje = round(completadas / 7 * 100, 1)

    return success_response({
        "disponible": ciclo is not None,
        "ciclo_activo": {
            "id": ciclo["id"] if ciclo else None,
            "numero": ciclo["numero_ciclo"] if ciclo else None,
            "fecha_inicio": ciclo["fecha_inicio"] if ciclo else None,
            "estado": ciclo["estado"] if ciclo else None,
        } if ciclo else None,
        "etapas": etapas,
        "etapa_actual": etapa_actual,
        "proximo_hito": proximo_hito,
        "porcentaje_avance": porcentaje,
        "primer_paso": _calcular_primer_paso(etapas)
    })


# =====================================================
# Medidas de Intervención
# =====================================================

@router.get("/medidas")
async def get_medidas(
    organizacion_id: str,
    estado: Optional[str] = None,
    db: sqlite3.Connection = Depends(get_db),
    current_user: dict = Depends(get_current_user)
):
    if current_user['rol'] != 'super_admin_oal':
        if current_user.get('organizacion_id') != organizacion_id:
            return error_response("FORBIDDEN", "No tiene permisos")
    
    medidas = obtener_medidas_por_organizacion(organizacion_id, estado)
    return success_response(medidas)


@router.post("/medidas/prescribir")
async def create_medida(
    organizacion_id: str,
    dimension: str,
    descripcion: str,
    responsable_nombre: str,
    responsable_cargo: str,
    aplicacion_id: Optional[str] = None,
    origen: str = "oal",
    db: sqlite3.Connection = Depends(get_db),
    current_user: dict = Depends(get_current_oal)
):
    cursor = db.cursor()
    cursor.execute("""
        SELECT oa.id FROM oal_afiliada oa
        JOIN usuario u ON u.oal_id = oa.oal_id
        WHERE u.id = ? AND oa.organizacion_id = ? AND oa.estado = 'activa'
    """, (current_user["id"], organizacion_id))
    
    if not cursor.fetchone():
        return error_response("FORBIDDEN", "Esta organización no está afiliada a su OAL")
    
    try:
        medida = MedidaIntervencion(
            organizacion_id=organizacion_id,
            aplicacion_id=aplicacion_id,
            dimension=dimension,
            descripcion=descripcion,
            origen=origen,
            estado="prescrita",
            responsable_nombre=responsable_nombre,
            responsable_cargo=responsable_cargo,
            fecha_prescripcion=datetime.now().isoformat()
        )
        medida_id = prescribir_medida(medida)
        return success_response({"medida_id": medida_id, "message": "Medida prescrita correctamente"})
    except Exception as e:
        return error_response("MEDIDA_ERROR", str(e))


# =====================================================
# Ciclo de Vigilancia
# =====================================================

@router.get("/ciclo")
async def get_ciclo(
    organizacion_id: str,
    db: sqlite3.Connection = Depends(get_db),
    current_user: dict = Depends(get_current_user)
):
    if current_user['rol'] != 'super_admin_oal':
        if current_user.get('organizacion_id') != organizacion_id:
            return error_response("FORBIDDEN", "No tiene permisos")
    
    ciclo = obtener_ciclo_activo(organizacion_id)
    if not ciclo:
        return success_response({"existe": False})
    return success_response(ciclo)


@router.post("/ciclo/iniciar")
async def start_ciclo(
    organizacion_id: str,
    aplicacion_ceal_id: str,
    estado_riesgo: str,
    db: sqlite3.Connection = Depends(get_db),
    current_user: dict = Depends(get_current_empresa)
):
    if current_user['rol'] != 'super_admin_oal':
        if current_user.get('organizacion_id') != organizacion_id:
            return error_response("FORBIDDEN", "No tiene permisos")
    
    try:
        ciclo_id = iniciar_ciclo_vigilancia(
            organizacion_id=organizacion_id,
            aplicacion_ceal_id=aplicacion_ceal_id,
            estado_riesgo=estado_riesgo
        )
        return success_response({"ciclo_id": ciclo_id, "message": "Ciclo de vigilancia iniciado"})
    except Exception as e:
        return error_response("CICLO_ERROR", str(e))


@router.put("/ciclo/{ciclo_id}/etapa")
async def update_etapa(
    ciclo_id: str,
    etapa: str,
    db: sqlite3.Connection = Depends(get_db),
    current_user: dict = Depends(get_current_empresa)
):
    try:
        resultado = avanzar_etapa_ciclo(ciclo_id, etapa)
        if not resultado:
            return error_response("ETAPA_ERROR", "Ciclo no encontrado")
        return success_response({"message": f"Etapa avanzada a {etapa}"})
    except Exception as e:
        return error_response("ETAPA_ERROR", str(e))


# =====================================================
# Hitos Normativos
# =====================================================

@router.get("/hitos")
async def get_hitos(
    organizacion_id: str,
    solo_pendientes: bool = True,
    db: sqlite3.Connection = Depends(get_db),
    current_user: dict = Depends(get_current_user)
):
    if current_user['rol'] != 'super_admin_oal':
        if current_user.get('organizacion_id') != organizacion_id:
            return error_response("FORBIDDEN", "No tiene permisos")
    
    if solo_pendientes:
        hitos = obtener_hitos_pendientes(organizacion_id)
    else:
        cursor = db.cursor()
        cursor.execute("""
            SELECT id, tipo, descripcion, fecha_requerida, estado
            FROM hito_normativo
            WHERE organizacion_id = ?
            ORDER BY fecha_requerida ASC
        """, (organizacion_id,))
        hitos = [dict(row) for row in cursor.fetchall()]
    
    return success_response(hitos)


@router.post("/hitos/{hito_id}/cumplir")
async def cumplir_hito(
    hito_id: str,
    evidencia: Optional[str] = None,
    db: sqlite3.Connection = Depends(get_db),
    current_user: dict = Depends(get_current_empresa)
):
    try:
        resultado = registrar_cumplimiento_hito(hito_id, evidencia)
        if not resultado:
            return error_response("HITO_ERROR", "Hito no encontrado")
        return success_response({"message": "Hito marcado como cumplido"})
    except Exception as e:
        return error_response("HITO_ERROR", str(e))


# =====================================================
# Grupos de Discusión
# =====================================================

@router.post("/grupo-discusion")
async def create_grupo_discusion(
    aplicacion_id: str,
    fecha_sesion: str,
    n_participantes: int,
    temas_analizados: str,
    conclusiones: str,
    propuestas_medidas: str,
    moderador: Optional[str] = None,
    archivo_acta: Optional[str] = None,
    db: sqlite3.Connection = Depends(get_db),
    current_user: dict = Depends(get_current_empresa)
):
    try:
        grupo_id = registrar_grupo_discusion(
            aplicacion_id=aplicacion_id,
            fecha_sesion=fecha_sesion,
            n_participantes=n_participantes,
            temas_analizados=temas_analizados,
            conclusiones=conclusiones,
            propuestas_medidas=propuestas_medidas,
            moderador=moderador,
            archivo_acta=archivo_acta
        )
        return success_response({"grupo_id": grupo_id, "message": "Grupo de discusión registrado"})
    except Exception as e:
        return error_response("GRUPO_ERROR", str(e))


# =====================================================
# B2.3 — Conexión diagnóstico → acciones
# =====================================================

@router.get("/diagnostico-acciones/{organizacion_id}")
async def diagnostico_acciones(
    organizacion_id: str,
    db: sqlite3.Connection = Depends(get_db),
    current_user: dict = Depends(get_current_user)
):
    """
    Cruza dimensiones CEAL críticas con medidas prescritas.
    Es la pieza central de VIZ-RRHH-N3.
    """
    if current_user["rol"] != "super_admin_oal":
        if current_user.get("organizacion_id") != organizacion_id:
            return error_response("FORBIDDEN", "No tiene permisos")

    cursor = db.cursor()

    cursor.execute("""
        SELECT dn.dimension, dn.pct_riesgo_alto, dn.pct_riesgo_medio
        FROM ceal_sm_dimension_normativo dn
        JOIN ceal_sm_aplicacion ca ON dn.aplicacion_id = ca.id
        WHERE ca.organizacion_id = ?
        AND ca.fecha_aplicacion = (
            SELECT MAX(ca2.fecha_aplicacion) FROM ceal_sm_aplicacion ca2
            WHERE ca2.organizacion_id = ? AND ca2.n_respuestas >= 26
        )
        ORDER BY dn.pct_riesgo_alto DESC
    """, (organizacion_id, organizacion_id))
    dimensiones_ceal = cursor.fetchall()

    if not dimensiones_ceal:
        return success_response({
            "disponible": False,
            "mensaje": "No hay resultados CEAL-SM disponibles para esta organización."
        })

    from app.api.routes.ceal_sm import NOMBRES_DIMENSIONES

    ESTADOS_MEDIDA_SIMPLE = {
        "propuesta":  "Propuesta",
        "prescrita":  "Pendiente de inicio",
        "ejecucion":  "En ejecución",
        "verificada": "Verificada",
        "cerrada":    "Cerrada",
        "vencida":    "Vencida sin verificar"
    }

    conexiones = []
    for dim in dimensiones_ceal:
        codigo = dim["dimension"]
        es_critica = dim["pct_riesgo_alto"] >= 50.0 or dim["pct_riesgo_medio"] >= 50.0

        cursor.execute("""
            SELECT id, descripcion, estado, fecha_prescripcion,
                   fecha_verificacion_corto, fecha_verificacion_mediano,
                   fecha_verificacion_largo
            FROM medida_intervencion
            WHERE organizacion_id = ? AND dimension = ?
            AND estado NOT IN ('cerrada')
            ORDER BY fecha_prescripcion DESC
        """, (organizacion_id, codigo))
        medidas_raw = cursor.fetchall()

        medidas = []
        for m in medidas_raw:
            fecha_limite = None
            plazo = None
            if m["fecha_verificacion_corto"]:
                fecha_limite = m["fecha_verificacion_corto"]
                plazo = "corto"
            elif m["fecha_verificacion_mediano"]:
                fecha_limite = m["fecha_verificacion_mediano"]
                plazo = "mediano"
            elif m["fecha_verificacion_largo"]:
                fecha_limite = m["fecha_verificacion_largo"]
                plazo = "largo"

            dias_restantes = None
            if fecha_limite:
                delta = (datetime.fromisoformat(fecha_limite) - datetime.now()).days
                dias_restantes = max(0, delta)

            medidas.append({
                "id": m["id"],
                "descripcion": m["descripcion"],
                "estado": m["estado"],
                "estado_etiqueta": ESTADOS_MEDIDA_SIMPLE.get(m["estado"], m["estado"]),
                "plazo_vigente": plazo,
                "dias_restantes": dias_restantes if plazo else None
            })

        sin_medidas = len(medidas) == 0
        conexiones.append({
            "dimension_codigo": codigo,
            "dimension_nombre": NOMBRES_DIMENSIONES.get(codigo, codigo),
            "pct_riesgo_alto": dim["pct_riesgo_alto"],
            "es_critica": es_critica,
            "medidas": medidas,
            "sin_medidas": sin_medidas,
            "mensaje_sin_medidas": (
                "La OAL debe prescribir medidas para esta área de riesgo."
                if sin_medidas else None
            )
        })

    dims_con_medida = sum(1 for c in conexiones if not c["sin_medidas"])

    return success_response({
        "disponible": True,
        "conexiones": conexiones,
        "dimensiones_sin_medida": len(conexiones) - dims_con_medida,
        "dimensiones_con_medida": dims_con_medida
    })


# =====================================================
# B2.4 — Evidencia base64 con validación y descarga separada
# =====================================================

LIMITE_EVIDENCIA_BYTES = 1_048_576  # 1MB

@router.put("/medidas/{medida_id}/verificar")
async def verificar_medida(
    medida_id: str,
    plazo: str,  # "corto", "mediano", "largo"
    evidencia: Optional[str] = None,
    db: sqlite3.Connection = Depends(get_db),
    current_user: dict = Depends(get_current_empresa)
):
    """
    Verifica una medida en un plazo específico, adjuntando evidencia en base64.
    """
    if plazo not in ("corto", "mediano", "largo"):
        return error_response("INVALID_PARAM", "Plazo debe ser corto, mediano o largo")
    
    # Validar tamaño de evidencia (1MB máximo)
    if evidencia and len(evidencia) > 0:
        tamaño_estimado = len(evidencia) * 3 // 4
        if tamaño_estimado > LIMITE_EVIDENCIA_BYTES:
            return error_response(
                "EVIDENCIA_MUY_GRANDE",
                f"El archivo de evidencia no puede superar 1MB. "
                f"Tamaño estimado: {tamaño_estimado // 1024}KB"
            )
    
    cursor = db.cursor()
    
    # Verificar permisos
    cursor.execute("SELECT organizacion_id FROM medida_intervencion WHERE id = ?", (medida_id,))
    row = cursor.fetchone()
    if not row:
        return error_response("NOT_FOUND", "Medida no encontrada")
    
    if current_user["rol"] != "super_admin_oal":
        if current_user.get("organizacion_id") != row["organizacion_id"]:
            return error_response("FORBIDDEN", "No tiene permisos")
    
    # Actualizar la columna de evidencia según el plazo
    campo_evidencia = f"evidencia_{plazo}"
    campo_fecha = f"fecha_verificacion_{plazo}"
    
    cursor.execute(f"""
        UPDATE medida_intervencion
        SET {campo_evidencia} = ?, {campo_fecha} = ?, estado = 'verificada'
        WHERE id = ?
    """, (evidencia, datetime.now().isoformat(), medida_id))
    
    # Registrar en historial
    cursor.execute("""
        INSERT INTO medida_historial (id, medida_id, estado_anterior, estado_nuevo, fecha_cambio, observacion)
        VALUES (?, ?, ?, ?, ?, ?)
    """, (str(uuid.uuid4()), medida_id, 'ejecucion', 'verificada', datetime.now().isoformat(), 
           f"Verificación plazo {plazo}"))
    
    db.commit()
    
    return success_response({"message": f"Medida verificada correctamente para plazo {plazo}"})


@router.get("/medidas/{medida_id}/evidencia/{plazo}")
async def descargar_evidencia(
    medida_id: str,
    plazo: str,  # "corto" | "mediano" | "largo"
    db: sqlite3.Connection = Depends(get_db),
    current_user: dict = Depends(get_current_user)
):
    """
    Descarga la evidencia de una medida para un plazo específico.
    Separado del listado para no sobrecargar el payload principal.
    """
    if plazo not in ("corto", "mediano", "largo"):
        return error_response("INVALID_PARAM", "Plazo debe ser corto, mediano o largo")

    cursor = db.cursor()
    campo_evidencia = f"evidencia_{plazo}"
    
    cursor.execute(f"""
        SELECT organizacion_id, {campo_evidencia}
        FROM medida_intervencion
        WHERE id = ?
    """, (medida_id,))
    
    row = cursor.fetchone()
    if not row:
        return error_response("NOT_FOUND", "Medida no encontrada")

    # Verificar permisos
    if current_user["rol"] != "super_admin_oal":
        if current_user.get("organizacion_id") != row["organizacion_id"]:
            return error_response("FORBIDDEN", "No tiene permisos")

    evidencia = row[campo_evidencia]
    if not evidencia:
        return error_response("NOT_FOUND", f"No hay evidencia adjunta para el plazo {plazo}")

    return success_response({
        "plazo": plazo,
        "evidencia_base64": evidencia,
        "tiene_evidencia": True
    })




@router.get("/medidas/{medida_id}/impacto")
async def impacto_medida(
    medida_id: str,
    db: sqlite3.Connection = Depends(get_db),
    current_user: dict = Depends(get_current_user)
):
    """
    Retorna el impacto de una medida: Antes vs Después.
    
    Compara la dimensión CEAL antes de la medida y después
    de la verificación, usando encuestas de seguimiento.
    """
    cursor = db.cursor()
    
    # Obtener la medida
    cursor.execute("""
        SELECT id, organizacion_id, dimension, descripcion,
               estado, fecha_prescripcion, fecha_verificacion_corto
        FROM medida_intervencion
        WHERE id = ?
    """, (medida_id,))
    
    medida = cursor.fetchone()
    if not medida:
        return error_response("NOT_FOUND", "Medida no encontrada")
    
    organizacion_id = medida[1]
    dimension = medida[2]
    
    # Verificar permisos
    if current_user['rol'] != 'super_admin_oal':
        if current_user.get('organizacion_id') != organizacion_id:
            return error_response("FORBIDDEN", "No tiene permisos")
    
    # Obtener valor CEAL inicial
    cursor.execute("""
        SELECT AVG(
            CASE ?
                WHEN 'CT' THEN ct_puntaje
                WHEN 'EM' THEN em_puntaje
                WHEN 'DP' THEN dp_puntaje
                WHEN 'RC' THEN rc_puntaje
                WHEN 'CR' THEN cr_puntaje
                WHEN 'QL' THEN ql_puntaje
                WHEN 'CM' THEN cm_puntaje
                WHEN 'IT' THEN it_puntaje
                WHEN 'TV' THEN tv_puntaje
                WHEN 'CJ' THEN cj_puntaje
                WHEN 'VU' THEN vu_puntaje
                WHEN 'VA' THEN va_puntaje
            END
        )
        FROM ceal_sm_respuesta r
        JOIN ceal_sm_aplicacion a ON r.aplicacion_id = a.id
        WHERE a.organizacion_id = ?
        ORDER BY a.fecha_aplicacion DESC
        LIMIT 1
    """, (dimension, organizacion_id))
    
    valor_antes_row = cursor.fetchone()
    valor_antes = round(float(valor_antes_row[0]), 2) if valor_antes_row and valor_antes_row[0] else None
    
    # Obtener valor actual de encuesta de seguimiento
    cursor.execute("""
        SELECT promedio
        FROM micropulso_agregado
        WHERE organizacion_id = ? AND dimension = ?
        ORDER BY año DESC, mes DESC
        LIMIT 1
    """, (organizacion_id, dimension))
    
    valor_despues_row = cursor.fetchone()
    valor_despues = round(valor_despues_row[0], 2) if valor_despues_row else None
    
    # Calcular impacto
    impacto = None
    impacto_pct = None
    
    if valor_antes is not None and valor_despues is not None:
        impacto = round(valor_antes - valor_despues, 2)
        if valor_antes > 0:
            impacto_pct = round((impacto / valor_antes) * 100, 1)
    
    # Traducir nombre de dimensión
    nombres_dimension = {
        "CT": "Carga de trabajo", "EM": "Exigencias emocionales",
        "DP": "Desarrollo profesional", "RC": "Reconocimiento",
        "CR": "Conflicto de rol", "QL": "Calidad del liderazgo",
        "CM": "Compañerismo", "IT": "Seguridad laboral",
        "TV": "Equilibrio trabajo-vida", "CJ": "Confianza y justicia",
        "VU": "Vulnerabilidad", "VA": "Violencia y acoso"
    }
    
    return success_response({
        "medida_id": medida_id,
        "descripcion": medida[3],
        "estado": medida[4],
        "dimension": dimension,
        "dimension_nombre": nombres_dimension.get(dimension, dimension),
        "antes": {
            "valor": valor_antes,
            "fuente": "Cuestionario CEAL-SM"
        },
        "despues": {
            "valor": valor_despues,
            "fuente": "Encuesta de seguimiento"
        },
        "impacto": impacto,
        "impacto_porcentaje": impacto_pct,
        "mejora": impacto is not None and impacto > 0,
        "fecha_prescripcion": medida[5],
        "fecha_verificacion": medida[6]
    })

@router.get("/timeline/{organizacion_id}")
async def timeline_medidas_encuestas(
    organizacion_id: str,
    db: sqlite3.Connection = Depends(get_db),
    current_user: dict = Depends(get_current_user)
):
    """
    Retorna línea de tiempo consolidada con medidas y encuestas.
    
    Incluye eventos ordenados cronológicamente:
    - Medidas prescritas, ejecutadas, verificadas
    - Encuestas de seguimiento realizadas y programadas
    - Próximos vencimientos
    """
    if current_user['rol'] != 'super_admin_oal':
        if current_user.get('organizacion_id') != organizacion_id:
            return error_response("FORBIDDEN", "No tiene permisos para esta organización")
    
    cursor = db.cursor()
    
    eventos = []
    
    # 1. Medidas de intervención
    cursor.execute("""
        SELECT 
            id, descripcion, dimension, estado,
            fecha_prescripcion, fecha_inicio_ejecucion,
            fecha_verificacion_corto, fecha_verificacion_mediano,
            fecha_verificacion_largo, evidencia_corto,
            evidencia_mediano, evidencia_largo
        FROM medida_intervencion
        WHERE organizacion_id = ?
        ORDER BY fecha_prescripcion ASC
    """, (organizacion_id,))
    
    nombres_dimension = {
        "CT": "Carga de trabajo", "EM": "Exigencias emocionales",
        "DP": "Desarrollo profesional", "RC": "Reconocimiento",
        "CR": "Conflicto de rol", "QL": "Calidad del liderazgo",
        "CM": "Compañerismo", "IT": "Seguridad laboral",
        "TV": "Equilibrio trabajo-vida", "CJ": "Confianza y justicia",
        "VU": "Vulnerabilidad", "VA": "Violencia y acoso"
    }
    
    for medida in cursor.fetchall():
        # Evento de prescripción
        if medida[4]:
            eventos.append({
                "tipo": "medida_prescrita",
                "fecha": medida[4],
                "medida_id": medida[0],
                "descripcion": medida[1],
                "dimension": nombres_dimension.get(medida[2], medida[2]),
                "estado": medida[3]
            })
        
        # Evento de verificación corto plazo
        if medida[6] and medida[3] == "verificada":
            eventos.append({
                "tipo": "medida_verificada",
                "fecha": medida[6],
                "medida_id": medida[0],
                "descripcion": medida[1],
                "plazo": "corto",
                "tiene_evidencia": bool(medida[9])
            })
        
        # Evento de verificación programada (si está en ejecución)
        if medida[6] and medida[3] == "ejecucion":
            eventos.append({
                "tipo": "verificacion_programada",
                "fecha": medida[6],
                "medida_id": medida[0],
                "descripcion": medida[1],
                "plazo": "corto"
            })
    
    # 2. Encuestas de seguimiento (micropulsos)
    try:
        cursor.execute("""
            SELECT 
                p.id, p.mes, p.año, p.n_respuestas, p.fecha_envio, p.estado
            FROM programacion_micropulso p
            JOIN config_micropulso c ON p.config_id = c.id
            WHERE c.organizacion_id = ?
            ORDER BY p.año ASC, p.mes ASC
        """, (organizacion_id,))
        
        for prog in cursor.fetchall():
            fecha_str = f"{prog[2]}-{prog[1]:02d}-01"
            
            if prog[5] in ("enviado", "cerrado"):
                eventos.append({
                    "tipo": "encuesta_realizada",
                    "fecha": fecha_str,
                    "programacion_id": prog[0],
                    "mes": prog[1],
                    "año": prog[2],
                    "n_respuestas": prog[3] if prog[3] else 0
                })
            elif prog[5] == "pendiente":
                eventos.append({
                    "tipo": "encuesta_programada",
                    "fecha": fecha_str,
                    "programacion_id": prog[0],
                    "mes": prog[1],
                    "año": prog[2]
                })
    except Exception as e:
        # Si hay error en micropulsos, continuar sin ellos
        print(f"Error al cargar micropulsos: {e}")
    
    # Ordenar cronológicamente
    eventos.sort(key=lambda e: e["fecha"] if e["fecha"] else "9999")
    
    # Próximo vencimiento
    proximo_vencimiento = None
    cursor.execute("""
        SELECT descripcion, fecha_verificacion_corto
        FROM medida_intervencion
        WHERE organizacion_id = ? AND estado = 'ejecucion'
        ORDER BY fecha_verificacion_corto ASC
        LIMIT 1
    """, (organizacion_id,))
    
    vencimiento = cursor.fetchone()
    if vencimiento:
        from datetime import datetime as dt
        try:
            fecha_venc = dt.fromisoformat(vencimiento[1])
            dias_restantes = (fecha_venc - dt.now()).days
        except:
            dias_restantes = None
        
        proximo_vencimiento = {
            "descripcion": vencimiento[0],
            "fecha": vencimiento[1],
            "dias_restantes": dias_restantes
        }
    
    return success_response({
        "organizacion_id": organizacion_id,
        "total_eventos": len(eventos),
        "eventos": eventos,
        "proximo_vencimiento": proximo_vencimiento
    })