"""
Módulo de Gestión para VoxMi ABM

Este módulo implementa la capa de gestión y cumplimiento normativo,
permitiendo registrar y dar seguimiento a:

1. Comité de Aplicación (CdeA) - constitución, miembros, actas
2. Grupos de discusión - sesiones, participantes, conclusiones
3. Medidas de intervención - prescripción, plazos, verificación
4. Ciclo de vigilancia - seguimiento de etapas normativas
5. Hitos normativos - calendario de obligaciones

Basado en:
- Protocolo MINSAL 2022
- Manual CEAL-SM/SUSESO
- Ley 21.643 (Karin)
"""

import os
import sqlite3
import uuid
import json
import logging
from datetime import datetime, timedelta
from typing import Dict, List, Optional, Any, Tuple
from dataclasses import dataclass, field, asdict

logger = logging.getLogger(__name__)

# =====================================================
# CONFIGURACIÓN DE BASE DE DATOS
# =====================================================

DB_PATH = os.getenv("VOXMI_DB_PATH", "voxmi.db")


from app.core.db import get_connection

def _get_connection() -> sqlite3.Connection:
    return get_connection()


# =====================================================
# MODELOS DE DATOS
# =====================================================

@dataclass
class ComiteAplicacion:
    """Comité de Aplicación (CdeA)."""
    id: str = field(default_factory=lambda: str(uuid.uuid4()))
    organizacion_id: str = ""
    centro_trabajo: Optional[str] = None
    estado: str = "no_constituido"
    fecha_constitucion: Optional[str] = None
    fecha_inicio_operaciones: Optional[str] = None
    fecha_termino: Optional[str] = None
    acta_constitucion_firmada: bool = False
    acta_constitucion_archivo: Optional[str] = None
    vigencia_desde: Optional[str] = None
    vigencia_hasta: Optional[str] = None
    n_miembros_empleador: int = 0
    n_miembros_trabajadores: int = 0
    es_paritario: bool = False
    created_at: str = field(default_factory=lambda: datetime.now().isoformat())
    updated_at: str = field(default_factory=lambda: datetime.now().isoformat())


@dataclass
class ComiteMiembro:
    """Miembro del Comité de Aplicación."""
    id: str = field(default_factory=lambda: str(uuid.uuid4()))
    comite_id: str = ""
    nombre: str = ""
    tipo: str = ""  # 'empleador', 'trabajador'
    cargo: Optional[str] = None  # 'presidente', 'secretario', 'miembro'
    rol: Optional[str] = None  # 'titular', 'suplente'
    email: Optional[str] = None
    telefono: Optional[str] = None
    fecha_incorporacion: str = field(default_factory=lambda: datetime.now().isoformat())
    fecha_termino: Optional[str] = None
    acta_nombramiento: Optional[str] = None
    created_at: str = field(default_factory=lambda: datetime.now().isoformat())


@dataclass
class ActaComite:
    """Acta de reunión del Comité."""
    id: str = field(default_factory=lambda: str(uuid.uuid4()))
    comite_id: str = ""
    tipo: str = ""  # 'constitucion', 'ordinaria', 'extraordinaria', 'cierre'
    numero_acta: int = 0
    fecha_reunion: str = field(default_factory=lambda: datetime.now().isoformat())
    asistentes: Optional[str] = None  # JSON
    quorum_alcanzado: bool = True
    temas_tratados: Optional[str] = None
    acuerdos: Optional[str] = None
    proxima_reunion: Optional[str] = None
    acta_firmada: bool = False
    acta_archivo: Optional[str] = None
    created_at: str = field(default_factory=lambda: datetime.now().isoformat())


@dataclass
class MedidaIntervencion:
    """Medida de intervención prescrita."""
    id: str = field(default_factory=lambda: str(uuid.uuid4()))
    organizacion_id: str = ""
    aplicacion_id: Optional[str] = None
    dimension: str = ""  # CT, EM, DP, RC, CR, QL, CM, IT, TV, CJ, VU, VA
    descripcion: str = ""
    origen: str = ""  # 'grupo_discusion', 'comite', 'oal'
    plazo_corto: int = 180
    plazo_mediano: int = 270
    plazo_largo: int = 360
    estado: str = "propuesta"  # propuesta, prescrita, ejecucion, verificada, cerrada
    responsable_nombre: Optional[str] = None
    responsable_cargo: Optional[str] = None
    fecha_prescripcion: Optional[str] = None
    fecha_inicio_ejecucion: Optional[str] = None
    fecha_verificacion_corto: Optional[str] = None
    fecha_verificacion_mediano: Optional[str] = None
    fecha_verificacion_largo: Optional[str] = None
    evidencia_corto: Optional[str] = None
    evidencia_mediano: Optional[str] = None
    evidencia_largo: Optional[str] = None
    created_at: str = field(default_factory=lambda: datetime.now().isoformat())
    updated_at: str = field(default_factory=lambda: datetime.now().isoformat())


@dataclass
class CicloVigilancia:
    """Ciclo de vigilancia completo."""
    id: str = field(default_factory=lambda: str(uuid.uuid4()))
    organizacion_id: str = ""
    numero_ciclo: int = 1
    fecha_inicio: str = field(default_factory=lambda: datetime.now().isoformat())
    fecha_fin: Optional[str] = None
    estado: str = "iniciado"
    aplicacion_ceal_id: Optional[str] = None
    comite_id: Optional[str] = None
    estado_riesgo_inicial: Optional[str] = None
    estado_riesgo_final: Optional[str] = None
    mejora_porcentaje: Optional[float] = None
    egreso_programa: bool = False
    certificado_egreso: Optional[str] = None
    created_at: str = field(default_factory=lambda: datetime.now().isoformat())
    updated_at: str = field(default_factory=lambda: datetime.now().isoformat())


# =====================================================
# FUNCIONES DE COMITÉ DE APLICACIÓN
# =====================================================

def registrar_comite(comite: ComiteAplicacion) -> str:
    """
    Registra un nuevo Comité de Aplicación.
    
    Args:
        comite: Datos del comité
        
    Returns:
        ID del comité creado
    """
    conn = _get_connection()
    cursor = conn.cursor()
    
    cursor.execute("""
        INSERT INTO comite_aplicacion (
            id, organizacion_id, centro_trabajo, estado,
            fecha_constitucion, fecha_inicio_operaciones, fecha_termino,
            acta_constitucion_firmada, acta_constitucion_archivo,
            vigencia_desde, vigencia_hasta,
            n_miembros_empleador, n_miembros_trabajadores, es_paritario,
            created_at, updated_at
        ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
    """, (
        comite.id, comite.organizacion_id, comite.centro_trabajo, comite.estado,
        comite.fecha_constitucion, comite.fecha_inicio_operaciones, comite.fecha_termino,
        comite.acta_constitucion_firmada, comite.acta_constitucion_archivo,
        comite.vigencia_desde, comite.vigencia_hasta,
        comite.n_miembros_empleador, comite.n_miembros_trabajadores, comite.es_paritario,
        comite.created_at, comite.updated_at
    ))
    
    conn.commit()
    conn.close()
    
    return comite.id


def agregar_miembro(miembro: ComiteMiembro) -> str:
    """
    Agrega un miembro al Comité de Aplicación.
    
    Args:
        miembro: Datos del miembro
        
    Returns:
        ID del miembro creado
    """
    conn = _get_connection()
    cursor = conn.cursor()
    
    cursor.execute("""
        INSERT INTO comite_miembro (
            id, comite_id, nombre, tipo, cargo, rol,
            email, telefono, fecha_incorporacion, fecha_termino,
            acta_nombramiento, created_at
        ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
    """, (
        miembro.id, miembro.comite_id, miembro.nombre, miembro.tipo,
        miembro.cargo, miembro.rol, miembro.email, miembro.telefono,
        miembro.fecha_incorporacion, miembro.fecha_termino,
        miembro.acta_nombramiento, miembro.created_at
    ))
    
    conn.commit()
    conn.close()
    
    return miembro.id


def registrar_acta(acta: ActaComite) -> str:
    """
    Registra un acta de reunión del Comité.
    
    Args:
        acta: Datos del acta
        
    Returns:
        ID del acta creada
    """
    conn = _get_connection()
    cursor = conn.cursor()
    
    cursor.execute("""
        INSERT INTO acta_comite (
            id, comite_id, tipo, numero_acta, fecha_reunion,
            asistentes, quorum_alcanzado, temas_tratados, acuerdos,
            proxima_reunion, acta_firmada, acta_archivo, created_at
        ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
    """, (
        acta.id, acta.comite_id, acta.tipo, acta.numero_acta, acta.fecha_reunion,
        acta.asistentes, acta.quorum_alcanzado, acta.temas_tratados, acta.acuerdos,
        acta.proxima_reunion, acta.acta_firmada, acta.acta_archivo, acta.created_at
    ))
    
    conn.commit()
    conn.close()
    
    return acta.id


def obtener_comite(organizacion_id: str) -> Optional[Dict[str, Any]]:
    """
    Obtiene el comité activo de una organización.
    
    Args:
        organizacion_id: UUID de la organización
        
    Returns:
        Diccionario con datos del comité y sus miembros
    """
    conn = _get_connection()
    cursor = conn.cursor()
    
    cursor.execute("""
        SELECT * FROM comite_aplicacion
        WHERE organizacion_id = ? AND (fecha_termino IS NULL OR fecha_termino > date('now'))
        ORDER BY created_at DESC LIMIT 1
    """, (organizacion_id,))
    
    comite_row = cursor.fetchone()
    
    if not comite_row:
        conn.close()
        return None
    
    # Obtener columnas
    columns = [description[0] for description in cursor.description]
    comite = dict(zip(columns, comite_row))
    
    # Obtener miembros
    cursor.execute("""
        SELECT * FROM comite_miembro
        WHERE comite_id = ? AND (fecha_termino IS NULL OR fecha_termino > date('now'))
        ORDER BY tipo, cargo
    """, (comite['id'],))
    
    miembros_rows = cursor.fetchall()
    miembros_columns = [description[0] for description in cursor.description]
    comite['miembros'] = [dict(zip(miembros_columns, row)) for row in miembros_rows]
    
    # Obtener actas
    cursor.execute("""
        SELECT * FROM acta_comite
        WHERE comite_id = ?
        ORDER BY fecha_reunion DESC
        LIMIT 10
    """, (comite['id'],))
    
    actas_rows = cursor.fetchall()
    actas_columns = [description[0] for description in cursor.description]
    comite['actas'] = [dict(zip(actas_columns, row)) for row in actas_rows]
    
    conn.close()
    
    return comite


# =====================================================
# FUNCIONES DE MEDIDAS DE INTERVENCIÓN
# =====================================================

def prescribir_medida(medida: MedidaIntervencion) -> str:
    """
    Prescribe una nueva medida de intervención (rol OAL).
    
    Args:
        medida: Datos de la medida
        
    Returns:
        ID de la medida creada
    """
    conn = _get_connection()
    cursor = conn.cursor()
    
    cursor.execute("""
        INSERT INTO medida_intervencion (
            id, organizacion_id, aplicacion_id, dimension, descripcion, origen,
            plazo_corto, plazo_mediano, plazo_largo, estado,
            responsable_nombre, responsable_cargo,
            fecha_prescripcion, fecha_inicio_ejecucion,
            fecha_verificacion_corto, fecha_verificacion_mediano, fecha_verificacion_largo,
            evidencia_corto, evidencia_mediano, evidencia_largo,
            created_at, updated_at
        ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
    """, (
        medida.id, medida.organizacion_id, medida.aplicacion_id, medida.dimension,
        medida.descripcion, medida.origen, medida.plazo_corto, medida.plazo_mediano,
        medida.plazo_largo, medida.estado, medida.responsable_nombre,
        medida.responsable_cargo, medida.fecha_prescripcion,
        medida.fecha_inicio_ejecucion, medida.fecha_verificacion_corto,
        medida.fecha_verificacion_mediano, medida.fecha_verificacion_largo,
        medida.evidencia_corto, medida.evidencia_mediano, medida.evidencia_largo,
        medida.created_at, medida.updated_at
    ))
    
    # Registrar en historial
    cursor.execute("""
        INSERT INTO medida_historial (
            id, medida_id, estado_anterior, estado_nuevo, fecha_cambio, observacion, created_at
        ) VALUES (?, ?, ?, ?, ?, ?, ?)
    """, (
        str(uuid.uuid4()), medida.id, None, medida.estado,
        datetime.now().isoformat(), "Medida prescrita", datetime.now().isoformat()
    ))
    
    conn.commit()
    conn.close()
    
    return medida.id


def actualizar_estado_medida(
    medida_id: str,
    nuevo_estado: str,
    observacion: Optional[str] = None,
    evidencia: Optional[str] = None,
    plazo: Optional[str] = None
) -> bool:
    """
    Actualiza el estado de una medida de intervención.
    
    Args:
        medida_id: ID de la medida
        nuevo_estado: Nuevo estado ('propuesta', 'prescrita', 'ejecucion', 'verificada', 'cerrada')
        observacion: Observación del cambio
        evidencia: Ruta al archivo de evidencia
        plazo: Plazo específico ('corto', 'mediano', 'largo')
        
    Returns:
        True si se actualizó correctamente
    """
    conn = _get_connection()
    cursor = conn.cursor()
    
    # Obtener estado actual
    cursor.execute("SELECT estado FROM medida_intervencion WHERE id = ?", (medida_id,))
    resultado = cursor.fetchone()
    
    if not resultado:
        conn.close()
        return False
    
    estado_anterior = resultado[0]
    
    # Actualizar medida
    update_fields = ["estado = ?", "updated_at = ?"]
    update_values = [nuevo_estado, datetime.now().isoformat()]
    
    if evidencia and plazo:
        if plazo == 'corto':
            update_fields.append("evidencia_corto = ?")
            update_values.append(evidencia)
            update_fields.append("fecha_verificacion_corto = ?")
            update_values.append(datetime.now().isoformat())
        elif plazo == 'mediano':
            update_fields.append("evidencia_mediano = ?")
            update_values.append(evidencia)
            update_fields.append("fecha_verificacion_mediano = ?")
            update_values.append(datetime.now().isoformat())
        elif plazo == 'largo':
            update_fields.append("evidencia_largo = ?")
            update_values.append(evidencia)
            update_fields.append("fecha_verificacion_largo = ?")
            update_values.append(datetime.now().isoformat())
    
    if nuevo_estado == 'ejecucion' and not observacion:
        update_fields.append("fecha_inicio_ejecucion = ?")
        update_values.append(datetime.now().isoformat())
    
    update_fields_sql = ", ".join(update_fields)
    update_values.append(medida_id)
    
    cursor.execute(f"""
        UPDATE medida_intervencion
        SET {update_fields_sql}
        WHERE id = ?
    """, update_values)
    
    # Registrar en historial
    cursor.execute("""
        INSERT INTO medida_historial (
            id, medida_id, estado_anterior, estado_nuevo, fecha_cambio, observacion, created_at
        ) VALUES (?, ?, ?, ?, ?, ?, ?)
    """, (
        str(uuid.uuid4()), medida_id, estado_anterior, nuevo_estado,
        datetime.now().isoformat(), observacion or "", datetime.now().isoformat()
    ))
    
    conn.commit()
    conn.close()
    
    return True


def obtener_medidas_por_organizacion(
    organizacion_id: str,
    estado: Optional[str] = None
) -> List[Dict[str, Any]]:
    """
    Obtiene las medidas de intervención de una organización.
    
    Args:
        organizacion_id: UUID de la organización
        estado: Filtrar por estado (opcional)
        
    Returns:
        Lista de medidas
    """
    conn = _get_connection()
    cursor = conn.cursor()
    
    if estado:
        cursor.execute("""
            SELECT * FROM medida_intervencion
            WHERE organizacion_id = ? AND estado = ?
            ORDER BY created_at DESC
        """, (organizacion_id, estado))
    else:
        cursor.execute("""
            SELECT * FROM medida_intervencion
            WHERE organizacion_id = ?
            ORDER BY created_at DESC
        """, (organizacion_id,))
    
    rows = cursor.fetchall()
    columns = [description[0] for description in cursor.description]
    medidas = [dict(zip(columns, row)) for row in rows]
    
    conn.close()
    
    return medidas


# =====================================================
# FUNCIONES DE CICLO DE VIGILANCIA
# =====================================================

def iniciar_ciclo_vigilancia(
    organizacion_id: str,
    aplicacion_ceal_id: str,
    estado_riesgo: str
) -> str:
    """
    Inicia un nuevo ciclo de vigilancia.
    
    Args:
        organizacion_id: UUID de la organización
        aplicacion_ceal_id: ID de la aplicación CEAL-SM
        estado_riesgo: Estado de riesgo (bajo, medio, alto)
        
    Returns:
        ID del ciclo creado
    """
    conn = _get_connection()
    cursor = conn.cursor()
    
    # Obtener último número de ciclo
    cursor.execute("""
        SELECT MAX(numero_ciclo) FROM ciclo_vigilancia
        WHERE organizacion_id = ?
    """, (organizacion_id,))
    
    resultado = cursor.fetchone()
    numero_ciclo = (resultado[0] or 0) + 1
    
    ciclo = CicloVigilancia(
        organizacion_id=organizacion_id,
        numero_ciclo=numero_ciclo,
        aplicacion_ceal_id=aplicacion_ceal_id,
        estado_riesgo_inicial=estado_riesgo,
        estado="aplicacion_ceal"
    )
    
    cursor.execute("""
        INSERT INTO ciclo_vigilancia (
            id, organizacion_id, numero_ciclo, fecha_inicio, estado,
            aplicacion_ceal_id, estado_riesgo_inicial, created_at, updated_at
        ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
    """, (
        ciclo.id, ciclo.organizacion_id, ciclo.numero_ciclo, ciclo.fecha_inicio,
        ciclo.estado, ciclo.aplicacion_ceal_id, ciclo.estado_riesgo_inicial,
        ciclo.created_at, ciclo.updated_at
    ))
    
    # Registrar etapa inicial
    cursor.execute("""
        INSERT INTO etapa_ciclo (
            id, ciclo_id, etapa, fecha_inicio, estado, created_at
        ) VALUES (?, ?, ?, ?, ?, ?)
    """, (
        str(uuid.uuid4()), ciclo.id, "aplicacion_ceal",
        datetime.now().isoformat(), "completado", datetime.now().isoformat()
    ))
    
    # Crear hitos normativos según estado de riesgo
    if estado_riesgo == "alto":
        _crear_hitos_para_riesgo_alto(organizacion_id, ciclo.id)
    
    conn.commit()
    conn.close()
    
    return ciclo.id


def _crear_hitos_para_riesgo_alto(organizacion_id: str, ciclo_id: str) -> None:
    """Crea hitos normativos para un ciclo con riesgo alto."""
    conn = _get_connection()
    cursor = conn.cursor()
    
    ahora = datetime.now()
    
    hitos = [
        ("prescripcion_medidas", ahora + timedelta(days=15), "Prescripción de medidas por OAL"),
        ("verificacion_corto", ahora + timedelta(days=180), "Verificación de medidas (corto plazo)"),
        ("verificacion_mediano", ahora + timedelta(days=270), "Verificación de medidas (mediano plazo)"),
        ("verificacion_largo", ahora + timedelta(days=360), "Verificación de medidas (largo plazo)"),
        ("reevaluacion", ahora + timedelta(days=730), "Reevaluación CEAL-SM"),
    ]
    
    for tipo, fecha, descripcion in hitos:
        cursor.execute("""
            INSERT INTO hito_normativo (
                id, organizacion_id, tipo, descripcion, fecha_requerida, estado, created_at
            ) VALUES (?, ?, ?, ?, ?, ?, ?)
        """, (
            str(uuid.uuid4()), organizacion_id, tipo, descripcion,
            fecha.isoformat(), "pendiente", datetime.now().isoformat()
        ))
    
    conn.commit()
    conn.close()


def avanzar_etapa_ciclo(ciclo_id: str, etapa: str) -> bool:
    """
    Avanza el ciclo de vigilancia a la siguiente etapa.
    
    Args:
        ciclo_id: ID del ciclo
        etapa: Nueva etapa
        
    Returns:
        True si se avanzó correctamente
    """
    conn = _get_connection()
    cursor = conn.cursor()
    
    # Actualizar ciclo
    cursor.execute("""
        UPDATE ciclo_vigilancia
        SET estado = ?, updated_at = ?
        WHERE id = ?
    """, (etapa, datetime.now().isoformat(), ciclo_id))
    
    # Registrar etapa
    cursor.execute("""
        INSERT INTO etapa_ciclo (
            id, ciclo_id, etapa, fecha_inicio, estado, created_at
        ) VALUES (?, ?, ?, ?, ?, ?)
    """, (
        str(uuid.uuid4()), ciclo_id, etapa,
        datetime.now().isoformat(), "en_curso", datetime.now().isoformat()
    ))
    
    conn.commit()
    conn.close()
    
    return True


def obtener_ciclo_activo(organizacion_id: str) -> Optional[Dict[str, Any]]:
    """
    Obtiene el ciclo de vigilancia activo de una organización.
    
    Args:
        organizacion_id: UUID de la organización
        
    Returns:
        Diccionario con datos del ciclo
    """
    conn = _get_connection()
    cursor = conn.cursor()
    
    cursor.execute("""
        SELECT * FROM ciclo_vigilancia
        WHERE organizacion_id = ? AND egreso_programa = 0
        ORDER BY numero_ciclo DESC LIMIT 1
    """, (organizacion_id,))
    
    row = cursor.fetchone()
    
    if not row:
        conn.close()
        return None
    
    columns = [description[0] for description in cursor.description]
    ciclo = dict(zip(columns, row))
    
    # Obtener etapas
    cursor.execute("""
        SELECT * FROM etapa_ciclo
        WHERE ciclo_id = ?
        ORDER BY fecha_inicio ASC
    """, (ciclo['id'],))
    
    etapas_rows = cursor.fetchall()
    etapas_columns = [description[0] for description in cursor.description]
    ciclo['etapas'] = [dict(zip(etapas_columns, row)) for row in etapas_rows]
    
    conn.close()
    
    return ciclo


# =====================================================
# FUNCIONES DE HITOS NORMATIVOS
# =====================================================

def obtener_hitos_pendientes(organizacion_id: str) -> List[Dict[str, Any]]:
    """
    Obtiene los hitos normativos pendientes de una organización.
    
    Args:
        organizacion_id: UUID de la organización
        
    Returns:
        Lista de hitos pendientes
    """
    conn = _get_connection()
    cursor = conn.cursor()
    
    cursor.execute("""
        SELECT * FROM hito_normativo
        WHERE organizacion_id = ? AND estado = 'pendiente' AND fecha_requerida <= date('now')
        ORDER BY fecha_requerida ASC
    """, (organizacion_id,))
    
    rows = cursor.fetchall()
    columns = [description[0] for description in cursor.description]
    hitos = [dict(zip(columns, row)) for row in rows]
    
    conn.close()
    
    return hitos


def registrar_cumplimiento_hito(hito_id: str, evidencia: Optional[str] = None) -> bool:
    """
    Registra el cumplimiento de un hito normativo.
    
    Args:
        hito_id: ID del hito
        evidencia: Ruta al archivo de evidencia
        
    Returns:
        True si se registró correctamente
    """
    conn = _get_connection()
    cursor = conn.cursor()
    
    cursor.execute("""
        UPDATE hito_normativo
        SET estado = 'cumplido', fecha_cumplimiento = ?, evidencia = ?
        WHERE id = ?
    """, (datetime.now().isoformat(), evidencia, hito_id))
    
    conn.commit()
    conn.close()
    
    return True


# =====================================================
# FUNCIONES DE GRUPOS DE DISCUSIÓN
# =====================================================

def registrar_grupo_discusion(
    aplicacion_id: str,
    fecha_sesion: str,
    n_participantes: int,
    temas_analizados: str,
    conclusiones: str,
    propuestas_medidas: str,
    moderador: Optional[str] = None,
    archivo_acta: Optional[str] = None
) -> str:
    """
    Registra un grupo de discusión.
    
    Args:
        aplicacion_id: ID de la aplicación CEAL-SM
        fecha_sesion: Fecha de la sesión
        n_participantes: Número de participantes
        temas_analizados: Temas analizados
        conclusiones: Conclusiones del grupo
        propuestas_medidas: Propuestas de medidas
        moderador: Nombre del moderador
        archivo_acta: Ruta al archivo del acta
        
    Returns:
        ID del grupo creado
    """
    grupo_id = str(uuid.uuid4())
    
    conn = _get_connection()
    cursor = conn.cursor()
    
    cursor.execute("""
        INSERT INTO grupo_discusion (
            id, aplicacion_id, fecha_sesion, n_participantes, duracion_minutos,
            moderador, temas_analizados, conclusiones, propuestas_medidas,
            archivo_acta, created_at
        ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
    """, (
        grupo_id, aplicacion_id, fecha_sesion, n_participantes, 90,
        moderador, temas_analizados, conclusiones, propuestas_medidas,
        archivo_acta, datetime.now().isoformat()
    ))
    
    conn.commit()
    conn.close()
    
    return grupo_id