"""
Módulo de Micropulsos para VoxMi ABM

Este módulo implementa el servicio de monitoreo continuo mediante micropulsos,
permitiendo:

1. Configuración de micropulsos por organización
2. Carga de trabajadores (emails) desde archivo CSV
3. Programación automática de envíos
4. Generación de links únicos y envío de correos
5. Registro de respuestas anonimizadas
6. Agregación de resultados por centro de costo
7. Integración con el ABM para actualización de dimensiones

Basado en:
- Especificaciones técnicas de micropulsos (96 ítems, 12 dimensiones)
- MT Capítulo 3.2, 4.1, 4.2
- Protocolo de anonimato y confidencialidad
"""

import os
import sqlite3
import uuid
import json
import hashlib
import secrets
import logging
import csv
import io
import secrets
from datetime import datetime, timedelta
from typing import Dict, List, Optional, Any, Tuple
from dataclasses import dataclass, field
from pathlib import Path

logger = logging.getLogger(__name__)

# =====================================================
# CONFIGURACIÓN
# =====================================================

DB_PATH = os.getenv("VOXMI_DB_PATH", "voxmi.db")
BASE_URL = os.getenv("VOXMI_BASE_URL", "https://app.voxmi.com")
EMAIL_FROM = os.getenv("VOXMI_EMAIL_FROM", "micropulsos@voxmi.com")

# Parámetros por defecto
FRECUENCIA_DEFAULT = "mensual"
DIA_ENVIO_DEFAULT = 1
HORA_ENVIO_DEFAULT = "09:00"
DIAS_ABIERTOS = 7
PESO_MICROPULSO = 0.60  # α = 60% datos reales, 40% modelo
MIN_RESPUESTAS_AGREGACION = 10 # Mínimo de respuestas para mostrar datos


from app.core.db import get_connection

def _get_connection() -> sqlite3.Connection:
    return get_connection()


# =====================================================
# MODELOS DE DATOS
# =====================================================

@dataclass
class ConfigMicropulso:
    """Configuración de micropulsos de una organización."""
    id: str = field(default_factory=lambda: str(uuid.uuid4()))
    organizacion_id: str = ""
    frecuencia: str = FRECUENCIA_DEFAULT
    dia_envio: int = DIA_ENVIO_DEFAULT
    hora_envio: str = HORA_ENVIO_DEFAULT
    dimensiones_priorizadas: Optional[List[str]] = None
    activo: bool = True
    created_at: str = field(default_factory=lambda: datetime.now().isoformat())
    updated_at: str = field(default_factory=lambda: datetime.now().isoformat())


@dataclass
class Trabajador:
    """Trabajador de una organización."""
    id: str = field(default_factory=lambda: str(uuid.uuid4()))
    organizacion_id: str = ""
    centro_costo_id: str = ""
    email: str = ""
    hash_id: str = ""
    activo: bool = True
    created_at: str = field(default_factory=lambda: datetime.now().isoformat())
    updated_at: str = field(default_factory=lambda: datetime.now().isoformat())


# =====================================================
# FUNCIONES DE CONFIGURACIÓN
# =====================================================

def configurar_micropulso(
    organizacion_id: str,
    frecuencia: str = FRECUENCIA_DEFAULT,
    dia_envio: int = DIA_ENVIO_DEFAULT,
    hora_envio: str = HORA_ENVIO_DEFAULT,
    dimensiones_priorizadas: Optional[List[str]] = None
) -> str:
    """
    Configura o actualiza los micropulsos de una organización.
    
    Args:
        organizacion_id: UUID de la organización
        frecuencia: 'mensual' o 'quincenal'
        dia_envio: Día del mes para el envío (1-28)
        hora_envio: Hora del envío (formato HH:MM)
        dimensiones_priorizadas: Lista de dimensiones a medir
        
    Returns:
        ID de la configuración
    """
    if frecuencia not in ['mensual', 'quincenal']:
        raise ValueError(f"Frecuencia no válida: {frecuencia}. Use 'mensual' o 'quincenal'")
    
    conn = _get_connection()
    cursor = conn.cursor()
    
    # Verificar si ya existe configuración
    cursor.execute("""
        SELECT id FROM config_micropulso
        WHERE organizacion_id = ?
    """, (organizacion_id,))
    
    existing = cursor.fetchone()
    
    if existing:
        config_id = existing[0]
        cursor.execute("""
            UPDATE config_micropulso
            SET frecuencia = ?, dia_envio = ?, hora_envio = ?,
                dimensiones_priorizadas = ?, updated_at = ?
            WHERE id = ?
        """, (
            frecuencia, dia_envio, hora_envio,
            json.dumps(dimensiones_priorizadas) if dimensiones_priorizadas else None,
            datetime.now().isoformat(), config_id
        ))
    else:
        config_id = str(uuid.uuid4())
        cursor.execute("""
            INSERT INTO config_micropulso (
                id, organizacion_id, frecuencia, dia_envio, hora_envio,
                dimensiones_priorizadas, activo, created_at, updated_at
            ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
        """, (
            config_id, organizacion_id, frecuencia, dia_envio, hora_envio,
            json.dumps(dimensiones_priorizadas) if dimensiones_priorizadas else None,
            1, datetime.now().isoformat(), datetime.now().isoformat()
        ))
    
    conn.commit()
    conn.close()
    
    return config_id


def obtener_configuracion(organizacion_id: str) -> Optional[Dict[str, Any]]:
    """Obtiene la configuración de micropulsos de una organización."""
    conn = _get_connection()
    cursor = conn.cursor()
    
    cursor.execute("""
        SELECT id, frecuencia, dia_envio, hora_envio, dimensiones_priorizadas, activo
        FROM config_micropulso
        WHERE organizacion_id = ?
    """, (organizacion_id,))
    
    row = cursor.fetchone()
    conn.close()
    
    if not row:
        return None
    
    return {
        'id': row[0],
        'frecuencia': row[1],
        'dia_envio': row[2],
        'hora_envio': row[3],
        'dimensiones_priorizadas': json.loads(row[4]) if row[4] else None,
        'activo': bool(row[5])
    }


# =====================================================
# FUNCIONES DE CARGA DE TRABAJADORES
# =====================================================

def generar_hash_id(email: str, organizacion_id: str) -> str:
    """Genera un hash único para anonimizar al trabajador."""
    salt = organizacion_id
    return hashlib.sha256(f"{email}{salt}".encode()).hexdigest()[:16]


def cargar_trabajadores_csv(
    organizacion_id: str,
    archivo_csv: str,
    centro_costo_id: str
) -> Dict[str, Any]:
    """
    Carga trabajadores desde un archivo CSV.
    
    Formato esperado del CSV: una columna 'email'
    
    Args:
        organizacion_id: UUID de la organización
        archivo_csv: Ruta al archivo CSV
        centro_costo_id: Centro de costo al que pertenecen
        
    Returns:
        Diccionario con estadísticas de carga
    """
    conn = _get_connection()
    cursor = conn.cursor()
    
    cargados = 0
    errores = 0
    
    with open(archivo_csv, 'r', encoding='utf-8') as f:
        reader = csv.DictReader(f)
        
        for row in reader:
            email = row.get('email', '').strip()
            if not email:
                errores += 1
                continue
            
            hash_id = generar_hash_id(email, organizacion_id)
            
            try:
                cursor.execute("""
                    INSERT INTO trabajador (
                        id, organizacion_id, centro_costo_id, email, hash_id, activo,
                        created_at, updated_at
                    ) VALUES (?, ?, ?, ?, ?, ?, ?, ?)
                """, (
                    str(uuid.uuid4()), organizacion_id, centro_costo_id, email, hash_id, 1,
                    datetime.now().isoformat(), datetime.now().isoformat()
                ))
                cargados += 1
            except Exception as e:
                logger.error(f"Error cargando {email}: {e}")
                errores += 1
    
    conn.commit()
    conn.close()
    
    return {
        'cargados': cargados,
        'errores': errores,
        'total': cargados + errores
    }


def obtener_trabajadores_activos(organizacion_id: str) -> List[Dict[str, Any]]:
    """Obtiene todos los trabajadores activos de una organización."""
    conn = _get_connection()
    cursor = conn.cursor()
    
    cursor.execute("""
        SELECT id, centro_costo_id, email, hash_id
        FROM trabajador
        WHERE organizacion_id = ? AND activo = 1
    """, (organizacion_id,))
    
    rows = cursor.fetchall()
    conn.close()
    
    return [
        {'id': r[0], 'centro_costo_id': r[1], 'email': r[2], 'hash_id': r[3]}
        for r in rows
    ]


# =====================================================
# FUNCIONES DE SELECCIÓN DE PREGUNTAS
# =====================================================

def seleccionar_preguntas_por_dimension(
    dimensiones: List[str],
    excluir_ids: Optional[List[str]] = None,
    preguntas_por_dimension: int = 2
) -> List[Dict[str, Any]]:
    """
    Selecciona preguntas del banco para las dimensiones indicadas.
    
    Args:
        dimensiones: Lista de dimensiones a cubrir
        excluir_ids: IDs de preguntas ya usadas en ciclos anteriores
        preguntas_por_dimension: Número de preguntas por dimensión
        
    Returns:
        Lista de preguntas seleccionadas
    """
    conn = _get_connection()
    cursor = conn.cursor()
    
    excluir_condition = ""
    excluir_params = []
    
    if excluir_ids:
        excluir_condition = f"AND id NOT IN ({','.join(['?'] * len(excluir_ids))})"
        excluir_params = excluir_ids
    
    preguntas_seleccionadas = []
    
    for dim in dimensiones:
        params = [dim] + excluir_params
        cursor.execute(f"""
            SELECT id, codigo, dimension, pregunta, protector
            FROM banco_preguntas
            WHERE dimension = ? AND activo = 1
            {excluir_condition}
            ORDER BY RANDOM()
            LIMIT ?
        """, params + [preguntas_por_dimension])
        
        rows = cursor.fetchall()
        for row in rows:
            preguntas_seleccionadas.append({
                'id': row[0],
                'codigo': row[1],
                'dimension': row[2],
                'pregunta': row[3],
                'protector': bool(row[4])
            })
    
    conn.close()
    return preguntas_seleccionadas


# =====================================================
# FUNCIONES DE PROGRAMACIÓN
# =====================================================

def programar_micropulsos(organizacion_id: str) -> Dict[str, Any]:
    """
    Programa los micropulsos para una organización según su configuración.
    
    Args:
        organizacion_id: UUID de la organización
        
    Returns:
        Diccionario con resultado de la programación
    """
    config = obtener_configuracion(organizacion_id)
    if not config:
        return {'error': 'No hay configuración de micropulsos'}
    
    if not config['activo']:
        return {'error': 'Micropulsos desactivados'}
    
    # Verificar si ya hay programación para este mes
    ahora = datetime.now()
    mes_actual = ahora.month
    año_actual = ahora.year
    
    conn = _get_connection()
    cursor = conn.cursor()
    
    cursor.execute("""
        SELECT id FROM programacion_micropulso
        WHERE config_id = ? AND mes = ? AND año = ?
    """, (config['id'], mes_actual, año_actual))
    
    if cursor.fetchone():
        conn.close()
        return {'error': 'Ya existe programación para este mes'}
    
    # Obtener dimensiones priorizadas
    dimensiones = config.get('dimensiones_priorizadas')
    if not dimensiones:
        # Dimensiones por defecto
        dimensiones = ['TV', 'RC', 'VU', 'EM', 'CJ']
    
    # Seleccionar preguntas
    preguntas = seleccionar_preguntas_por_dimension(dimensiones)
    
    # Fecha programada
    dia_envio = min(config['dia_envio'], 28)
    fecha_programada = datetime(año_actual, mes_actual, dia_envio,
                                int(config['hora_envio'].split(':')[0]),
                                int(config['hora_envio'].split(':')[1]))
    
    # Si la fecha ya pasó, programar para el próximo mes
    if fecha_programada < ahora:
        if mes_actual == 12:
            fecha_programada = datetime(año_actual + 1, 1, dia_envio,
                                        fecha_programada.hour, fecha_programada.minute)
        else:
            fecha_programada = datetime(año_actual, mes_actual + 1, dia_envio,
                                        fecha_programada.hour, fecha_programada.minute)
    
    # Crear programación
    programacion_id = str(uuid.uuid4())
    fecha_cierre = fecha_programada + timedelta(days=DIAS_ABIERTOS)
    
    cursor.execute("""
        INSERT INTO programacion_micropulso (
            id, config_id, mes, año, preguntas_seleccionadas,
            fecha_programada, fecha_cierre, estado, created_at
        ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
    """, (
        programacion_id, config['id'], mes_actual, año_actual,
        json.dumps(preguntas), fecha_programada.isoformat(),
        fecha_cierre.isoformat(), 'pendiente', datetime.now().isoformat()
    ))
    
    conn.commit()
    conn.close()
    
    return {
        'programacion_id': programacion_id,
        'fecha_programada': fecha_programada.isoformat(),
        'n_preguntas': len(preguntas),
        'dimensiones': dimensiones
    }


# =====================================================
# FUNCIONES DE ENVÍO DE CORREOS
# =====================================================

def generar_token_unico() -> str:
    """Genera un token único para el link del micropulso."""
    return secrets.token_urlsafe(32)


def generar_link(token: str) -> str:
    """Genera la URL completa para responder el micropulso."""
    return f"{BASE_URL}/micropulso/{token}"


def enviar_micropulsos(programacion_id: str) -> Dict[str, Any]:
    """
    Envía los micropulsos a todos los trabajadores activos.
    
    Args:
        programacion_id: ID de la programación
        
    Returns:
        Diccionario con estadísticas de envío
    """
    from app.core.email_service import send_micropulso_email
    
    conn = _get_connection()
    cursor = conn.cursor()
    
    # Obtener programación
    cursor.execute("""
        SELECT config_id, preguntas_seleccionadas, fecha_cierre
        FROM programacion_micropulso
        WHERE id = ?
    """, (programacion_id,))
    
    row = cursor.fetchone()
    if not row:
        conn.close()
        return {'error': 'Programación no encontrada'}
    
    config_id = row[0]
    preguntas = json.loads(row[1])
    fecha_cierre = row[2]
    
    # Obtener configuración para obtener organizacion_id
    cursor.execute("""
        SELECT organizacion_id FROM config_micropulso WHERE id = ?
    """, (config_id,))
    
    org_row = cursor.fetchone()
    if not org_row:
        conn.close()
        return {'error': 'Configuración no encontrada'}
    
    organizacion_id = org_row[0]
    
    # Obtener trabajadores activos
    trabajadores = obtener_trabajadores_activos(organizacion_id)
    
    if not trabajadores:
        conn.close()
        return {'error': 'No hay trabajadores activos'}
    
    enviados = 0
    errores = 0
    micropulso_id = str(uuid.uuid4())
    
    for t in trabajadores:
        token = generar_token_unico()
        link = generar_link(token)
        
        # Guardar link
        cursor.execute("""
            INSERT INTO link_micropulso (
                id, programacion_id, trabajador_hash, token, fecha_vencimiento, usado, created_at
            ) VALUES (?, ?, ?, ?, ?, ?, ?)
        """, (
            str(uuid.uuid4()), programacion_id, t['hash_id'], token,
            fecha_cierre, 0, datetime.now().isoformat()
        ))
        
        # Envío real de correo
        if send_micropulso_email(t['email'], t['hash_id'], micropulso_id):
            enviados += 1
            logger.info(f"Micropulso enviado a {t['email']}")
        else:
            errores += 1
            logger.error(f"Error enviando micropulso a {t['email']}")
    
    # Actualizar estado de la programación
    cursor.execute("""
        UPDATE programacion_micropulso
        SET estado = 'enviado', fecha_envio = ?, n_invitados = ?
        WHERE id = ?
    """, (datetime.now().isoformat(), enviados, programacion_id))
    
    conn.commit()
    conn.close()
    
    return {
        'enviados': enviados,
        'errores': errores,
        'total': len(trabajadores)
    }


# =====================================================
# FUNCIONES DE REGISTRO DE RESPUESTAS
# =====================================================

def registrar_respuesta(
    token: str,
    respuestas: Dict[str, int]
) -> Dict[str, Any]:
    """
    Registra las respuestas de un trabajador al micropulso.
    
    Args:
        token: Token único del link
        respuestas: Diccionario {codigo_pregunta: valor} (escala 1-4)
        
    Returns:
        Diccionario con resultado del registro
    """
    conn = _get_connection()
    cursor = conn.cursor()
    
    # Verificar token
    cursor.execute("""
        SELECT l.id, l.programacion_id, l.trabajador_hash, l.usado, l.fecha_vencimiento,
               p.preguntas_seleccionadas, p.estado
        FROM link_micropulso l
        JOIN programacion_micropulso p ON p.id = l.programacion_id
        WHERE l.token = ?
    """, (token,))
    
    row = cursor.fetchone()
    if not row:
        conn.close()
        return {'error': 'Token inválido'}
    
    link_id, programacion_id, trabajador_hash, usado, fecha_vencimiento, preguntas_json, estado = row
    
    if usado:
        conn.close()
        return {'error': 'Este link ya fue utilizado'}
    
    if datetime.now().isoformat() > fecha_vencimiento:
        conn.close()
        return {'error': 'Este link ha expirado'}

    preguntas = json.loads(preguntas_json or '[]')
    codigos_esperados = {pregunta['codigo'] for pregunta in preguntas}
    if estado != 'enviado' or not codigos_esperados:
        conn.close()
        return {'error': 'La encuesta no está disponible'}
    if set(respuestas) != codigos_esperados or any(type(valor) is not int or valor not in (1, 2, 3, 4) for valor in respuestas.values()):
        conn.close()
        return {'error': 'Responde todas las preguntas usando la escala de 1 a 4'}
    
    # Obtener centro_costo_id del trabajador
    cursor.execute("""
        SELECT centro_costo_id FROM trabajador WHERE hash_id = ?
    """, (trabajador_hash,))
    trabajador_row = cursor.fetchone()
    centro_costo_id = trabajador_row["centro_costo_id"] if trabajador_row else None
    
    # Invertir respuestas de preguntas protectoras
    # Obtener preguntas protectoras
    codigos = list(respuestas.keys())
    placeholders = ','.join(['?' for _ in codigos])
    
    cursor.execute(f"""
        SELECT codigo, protector FROM banco_preguntas
        WHERE codigo IN ({placeholders})
    """, codigos)
    
    protectores = {r[0]: bool(r[1]) for r in cursor.fetchall()}
    
    respuestas_procesadas = {}
    for codigo, valor in respuestas.items():
        if protectores.get(codigo, False):
            # Invertir escala: 1->4, 2->3, 3->2, 3->1
            respuestas_procesadas[codigo] = 5 - valor
        else:
            respuestas_procesadas[codigo] = valor
    
    # Reservar el link dentro de la misma transacción para evitar respuestas duplicadas.
    cursor.execute("UPDATE link_micropulso SET usado = 1 WHERE id = ? AND usado = 0", (link_id,))
    if cursor.rowcount != 1:
        conn.rollback()
        conn.close()
        return {'error': 'Este link ya fue utilizado'}

    # Guardar respuesta
    cursor.execute("""
        INSERT INTO respuesta_micropulso (
            id, programacion_id, trabajador_id, centro_costo_id, respuestas, fecha_respuesta, created_at
        ) VALUES (?, ?, ?, ?, ?, ?, ?)
    """, (
        str(uuid.uuid4()), programacion_id, trabajador_hash, centro_costo_id,
        json.dumps(respuestas_procesadas), datetime.now().isoformat(),
        datetime.now().isoformat()
    ))
    
    conn.commit()
    conn.close()
    
    return {'success': True, 'message': 'Respuesta registrada'}


# =====================================================
# FUNCIONES DE AGREGACIÓN
# =====================================================

def cerrar_periodo(programacion_id: str) -> Dict[str, Any]:
    """
    Cierra el período de micropulso y calcula agregaciones.
    
    Args:
        programacion_id: ID de la programación
        
    Returns:
        Diccionario con resultados de agregación
    """
    conn = _get_connection()
    cursor = conn.cursor()
    
    # Obtener todas las respuestas para esta programación
    cursor.execute("""
        SELECT trabajador_id, centro_costo_id, respuestas
        FROM respuesta_micropulso
        WHERE programacion_id = ?
    """, (programacion_id,))
    
    all_responses_raw = cursor.fetchall()
    
    if not all_responses_raw:
        conn.close()
        return {'error': 'No hay respuestas para esta programación.'}

    # Obtener el organizacion_id real para esta programación
    cursor.execute("SELECT config_id FROM programacion_micropulso WHERE id = ?", (programacion_id,))
    config_row = cursor.fetchone()
    organizacion_id_real = None
    if config_row:
        cursor.execute("SELECT organizacion_id FROM config_micropulso WHERE id = ?", (config_row[0],))
        org_row = cursor.fetchone()
        if org_row:
            organizacion_id_real = org_row[0]
        
    if not organizacion_id_real:
        conn.close()
        return {'error': 'Organización no encontrada para la programación.'}

    # Group responses by centro_costo_id
    responses_by_centro: Dict[Optional[str], List[Dict[str, Any]]] = {}
    for _, centro_costo_id, respuestas_json in all_responses_raw:
        if centro_costo_id not in responses_by_centro:
            responses_by_centro[centro_costo_id] = []
        responses_by_centro[centro_costo_id].append(json.loads(respuestas_json))

    final_aggregations_to_store: List[Dict[str, Any]] = []
    total_processed_responses = 0

    for centro_id, list_of_responses_dicts in responses_by_centro.items():
        n_respuestas_current_group = len(list_of_responses_dicts)

        if n_respuestas_current_group < 3:
            logger.warning(f"Centro '{centro_id}' tiene {n_respuestas_current_group} respuestas. Excluyendo del análisis por insuficiencia para anonimato.")
            continue # Exclude from aggregation

        target_centro_id_for_agg = centro_id

        # Simplified hierarchical fusion: if 3 <= N < 10, aggregate to the organization level.
        if 3 <= n_respuestas_current_group < MIN_RESPUESTAS_AGREGACION: # MIN_RESPUESTAS_AGREGACION is 10
            logger.warning(f"Centro '{centro_id}' tiene {n_respuestas_current_group} respuestas. Fusionando a nivel de organización para anonimato.")
            # Use a virtual ID for organization-level aggregation. This will be stored as NULL in DB.
            target_centro_id_for_agg = f"ORG_AGG_VIRTUAL_{organizacion_id_real}"

        # Calculate averages for the current group (original centro_id or virtual organization-level centro_id)
        promedios_dim = {}
        conteos_dim = {}

        for resp_dict in list_of_responses_dicts:
            for codigo, valor in resp_dict.items():
                cursor.execute("SELECT dimension FROM banco_preguntas WHERE codigo = ?", (codigo,))
                dim_row = cursor.fetchone()
                if dim_row:
                    dim = dim_row[0]
                    promedios_dim.setdefault(dim, 0)
                    conteos_dim.setdefault(dim, 0)
                    promedios_dim[dim] += valor
                    conteos_dim[dim] += 1

        # Calculate final averages for this aggregated group
        aggregated_data_for_group = {}
        for dim, total_sum in promedios_dim.items():
            aggregated_data_for_group[dim] = round(total_sum / conteos_dim[dim], 2)

        # Add to the list of final aggregations, handling merge for virtual ORG_AGG centers
        # This part requires careful handling if multiple small centers merge into the same ORG_AGG_VIRTUAL
        found_in_final_aggregations = False
        for final_agg_entry in final_aggregations_to_store:
            if final_agg_entry['centro_costo_id'] == target_centro_id_for_agg:
                # Merge: if already exists, average the dimensions
                for dim, promedio in aggregated_data_for_group.items():
                    if dim in final_agg_entry['agregados_dim']:
                        final_agg_entry['agregados_dim'][dim] = \
                            (final_agg_entry['agregados_dim'][dim] * final_agg_entry['n_respuestas_agg'] + promedio * n_respuestas_current_group) / (final_agg_entry['n_respuestas_agg'] + n_respuestas_current_group)
                        final_agg_entry['agregados_dim'][dim] = round(final_agg_entry['agregados_dim'][dim], 2)
                    else:
                        final_agg_entry['agregados_dim'][dim] = promedio
                final_agg_entry['n_respuestas_agg'] += n_respuestas_current_group
                found_in_final_aggregations = True
                break

        if not found_in_final_aggregations:
            final_aggregations_to_store.append({
                'centro_costo_id': target_centro_id_for_agg,
                'agregados_dim': aggregated_data_for_group,
                'n_respuestas_agg': n_respuestas_current_group
            })

        total_processed_responses += n_respuestas_current_group

    if not final_aggregations_to_store:
        conn.close()
        return {'error': 'No hay suficientes respuestas para generar agregaciones anonimizadas.'}
    
    # Delete existing aggregates for this program/month/organization to avoid duplicates on re-run
    current_month = datetime.now().month
    current_year = datetime.now().year

    conn.execute("""
        DELETE FROM micropulso_agregado
        WHERE organizacion_id = ? AND mes = ? AND año = ? AND programacion_id = ?
    """, (organizacion_id_real, current_month, current_year, programacion_id))

    # Guardar agregaciones finales en la base de datos
    for agg_entry in final_aggregations_to_store:
        centro_id_to_store_db = agg_entry['centro_costo_id']
        if str(centro_id_to_store_db).startswith("ORG_AGG_VIRTUAL_"):
            centro_id_to_store_db = None # Store as NULL for organization-wide aggregation

        for dim, promedio in agg_entry['agregados_dim'].items():
            cursor.execute("""
                INSERT INTO micropulso_agregado (
                    id, organizacion_id, centro_costo_id, mes, año, dimension, promedio, n_respuestas, programacion_id, created_at
                ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            """, (
                str(uuid.uuid4()),
                organizacion_id_real,
                centro_id_to_store_db,
                datetime.now().month,
                datetime.now().year,
                dim,
                promedio,
                agg_entry['n_respuestas_agg'], # Total responses for this specific aggregate
                programacion_id,
                datetime.now().isoformat()
            ))

    # Actualizar estado de la programación
    cursor.execute("""
        UPDATE programacion_micropulso
        SET estado = 'cerrado', fecha_cierre = ?, n_respuestas = ?
        WHERE id = ?
    """, (datetime.now().isoformat(), total_processed_responses, programacion_id))

    conn.commit()
    conn.close()

    # Reestructurar la salida de "agregados" para que sea más clara si contiene múltiples niveles
    # Para simplicidad en el retorno del API, podemos devolver un resumen plano o la primera agregación
    # o mejor, un diccionario donde la clave sea el centro_id y el valor los agregados
    return_agregados_dict = {entry['centro_costo_id']: entry['agregados_dim'] for entry in final_aggregations_to_store}
    return {
        'agregados': return_agregados_dict,
        'n_respuestas': total_processed_responses,
        'n_preguntas': len(list(return_agregados_dict.values())[0]) if return_agregados_dict else 0
    }


# =====================================================
# FUNCIONES DE INTEGRACIÓN CON ABM
# =====================================================

def obtener_ultimo_agregado(
    organizacion_id: str,
    centro_costo_id: Optional[str] = None
) -> Optional[Dict[str, float]]:
    """
    Obtiene el último agregado de micropulsos para una organización.

    Args:
        organizacion_id: UUID de la organización
        centro_costo_id: UUID del centro de costo (opcional)

    Returns:
        Diccionario con promedios por dimensión
    """
    conn = _get_connection()
    cursor = conn.cursor()

    if centro_costo_id:
        cursor.execute("""
            SELECT dimension, promedio
            FROM micropulso_agregado
            WHERE organizacion_id = ? AND centro_costo_id = ?
            ORDER BY año DESC, mes DESC
        """, (organizacion_id, centro_costo_id))
    else:
        cursor.execute("""
            SELECT dimension, promedio
            FROM micropulso_agregado
            WHERE organizacion_id = ? AND centro_costo_id IS NULL
            ORDER BY año DESC, mes DESC
        """, (organizacion_id,))

    rows = cursor.fetchall()
    conn.close()

    if not rows:
        return None

    return {r[0]: r[1] for r in rows}


def actualizar_dimensiones_abm(
    organizacion_id: str,
    centro_costo_id: str,
    dims_actuales: Dict[str, float]
) -> Dict[str, float]:
    """
    Actualiza las dimensiones del ABM con los últimos micropulsos.

    Fórmula: dim_real = α × micropulso + (1-α) × dim_abm

    Args:
        organizacion_id: UUID de la organización
        centro_costo_id: UUID del centro de costo
        dims_actuales: Dimensiones actuales del ABM

    Returns:
        Dimensiones actualizadas
    """
    agregado = obtener_ultimo_agregado(organizacion_id, centro_costo_id)

    if not agregado:
        return dims_actuales

    dims_actualizadas = dims_actuales.copy()
    alpha = PESO_MICROPULSO

    for dim, valor_micropulso in agregado.items():
        if dim in dims_actualizadas:
            dims_actualizadas[dim] = alpha * valor_micropulso + (1 - alpha) * dims_actualizadas[dim]

    return dims_actualizadas


# =====================================================
# B4.7 — Modo piloto: link único por organización
# =====================================================

def generar_link_organizacion_piloto(
    organizacion_id: str,
    programacion_id: str
) -> str:
    """
    MODO PILOTO: Link único por organización, sin tokens individuales.
    En producción completa: reemplazar por tokens individuales por trabajador.
    Ver KNOWN_GAPS.md — GAP-01.
    """
    token = secrets.token_urlsafe(32)
    conn = _get_connection()
    cursor = conn.cursor()

    BASE_URL = os.getenv("VOXMI_BASE_URL", "http://localhost:8000")

    cursor.execute("""
        INSERT INTO link_micropulso
        (id, programacion_id, trabajador_hash, token, fecha_vencimiento, usado, created_at)
        VALUES (?, ?, ?, ?, date('now', '+7 days'), 0, ?)
    """, (
        str(uuid.uuid4()),
        programacion_id,
        f"anonimo_{organizacion_id}",
        token,
        datetime.now().isoformat()
    ))
    conn.commit()
    conn.close()

    return f"{BASE_URL}/encuesta/{token}"


# =====================================================
# FUNCIÓN DE CONVENIENCIA
# =====================================================

def ejecutar_ciclo_completo(organizacion_id: str) -> Dict[str, Any]:
    """
    Ejecuta el ciclo completo de micropulsos para una organización.

    Args:
        organizacion_id: UUID de la organización

    Returns:
        Diccionario con resultados del ciclo
    """
    # 1. Programar
    programacion = programar_micropulsos(organizacion_id)
    if 'error' in programacion:
        return programacion

    programacion_id = programacion['programacion_id']

    # 2. Enviar (simulado - en producción sería programado)
    envio = enviar_micropulsos(programacion_id)

    # 3. Cerrar período (simulado)
    # En producción, esto se ejecutaría automáticamente después de DIAS_ABIERTOS

    return {
        'programacion': programacion,
        'envio': envio
    }

