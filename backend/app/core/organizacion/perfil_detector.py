"""
Detector de perfil normativo de empresa para VoxMi MVP.

Perfiles:
    A — Comité activo + CEAL vigente + medidas activas    → Ciclo en ejecución
    B — Comité activo + CEAL vigente + sin medidas        → Diagnóstico realizado
    C — Comité activo + sin CEAL vigente                  → Comité activo
    D — Sin comité                                        → Inicio del proceso
    E — Ciclo anterior cerrado                            → Nuevo ciclo

Regla crítica: Esta función es de LECTURA PURA.
No persiste nada. Se cachea en memoria máx. 5 minutos.
"""

import sqlite3
from datetime import datetime, timedelta
from typing import Optional
from functools import lru_cache

CEAL_VIGENCIA_DIAS = 730       # 2 años
CEAL_MINIMO_RESPUESTAS = 26    # Manual SUSESO pág. 18
CACHE_MINUTOS = 5


# Mapeo de perfiles a etiquetas en lenguaje simple
PERFIL_LABEL = {
    "A": "Ciclo activo",
    "B": "Diagnóstico realizado",
    "C": "Comité activo",
    "D": "Inicio del proceso",
    "E": "Nuevo ciclo"
}

PERFIL_DESCRIPCION = {
    "A": "El proceso de vigilancia está en ejecución",
    "B": "El diagnóstico está completo. Faltan las medidas de intervención",
    "C": "El comité está constituido. Falta aplicar el cuestionario CEAL-SM",
    "D": "La organización aún no ha iniciado el proceso de vigilancia normativo",
    "E": "La organización inicia su segundo ciclo de vigilancia"
}

PERFIL_PRIMER_PASO = {
    "A": None,
    "B": "prescribir_medidas",
    "C": "aplicar_ceal",
    "D": "constituir_comite",
    "E": None
}


def detectar_perfil_empresa(organizacion_id: str, db: sqlite3.Connection) -> dict:
    """
    Detecta el perfil normativo de una empresa en tiempo real.
    Retorna perfil, etiqueta, descripción, primer paso y
    lista de visualizaciones disponibles según el perfil.
    """
    tiene_comite = _verificar_comite_activo(organizacion_id, db)
    tiene_ceal = _verificar_ceal_vigente(organizacion_id, db)
    tiene_medidas = _verificar_medidas_activas(organizacion_id, db)
    tiene_historial = _verificar_ciclo_anterior(organizacion_id, db)

    if tiene_historial:
        perfil = "E"
    elif tiene_comite and tiene_ceal and tiene_medidas:
        perfil = "A"
    elif tiene_comite and tiene_ceal and not tiene_medidas:
        perfil = "B"
    elif tiene_comite and not tiene_ceal:
        perfil = "C"
    else:
        perfil = "D"

    return {
        "perfil": perfil,
        "label": PERFIL_LABEL[perfil],
        "descripcion": PERFIL_DESCRIPCION[perfil],
        "primer_paso": PERFIL_PRIMER_PASO[perfil],
        "tiene_comite": tiene_comite,
        "tiene_ceal_vigente": tiene_ceal,
        "tiene_medidas_activas": tiene_medidas,
        "visualizaciones_disponibles": _calcular_visualizaciones(perfil)
    }


def _verificar_comite_activo(organizacion_id: str, db: sqlite3.Connection) -> bool:
    cursor = db.cursor()
    cursor.execute("""
        SELECT id FROM comite_aplicacion
        WHERE organizacion_id = ?
          AND estado = 'constituido'
          AND (fecha_termino IS NULL OR fecha_termino > date('now'))
        LIMIT 1
    """, (organizacion_id,))
    return cursor.fetchone() is not None


def _verificar_ceal_vigente(organizacion_id: str, db: sqlite3.Connection) -> bool:
    """
    CEAL vigente = aplicado en los últimos 730 días Y n_respuestas >= 26.
    Ambas condiciones son necesarias para validez normativa.
    """
    fecha_limite = (datetime.now() - timedelta(days=CEAL_VIGENCIA_DIAS)).isoformat()
    cursor = db.cursor()
    cursor.execute("""
        SELECT id FROM ceal_sm_aplicacion
        WHERE organizacion_id = ?
          AND fecha_aplicacion >= ?
          AND n_respuestas >= ?
        ORDER BY fecha_aplicacion DESC
        LIMIT 1
    """, (organizacion_id, fecha_limite, CEAL_MINIMO_RESPUESTAS))
    return cursor.fetchone() is not None


def _verificar_medidas_activas(organizacion_id: str, db: sqlite3.Connection) -> bool:
    cursor = db.cursor()
    cursor.execute("""
        SELECT id FROM medida_intervencion
        WHERE organizacion_id = ?
          AND estado IN ('prescrita', 'ejecucion')
        LIMIT 1
    """, (organizacion_id,))
    return cursor.fetchone() is not None


def _verificar_ciclo_anterior(organizacion_id: str, db: sqlite3.Connection) -> bool:
    cursor = db.cursor()
    cursor.execute("""
        SELECT id FROM ciclo_vigilancia
        WHERE organizacion_id = ?
          AND (egreso_programa = 1 OR estado = 'cerrado')
        LIMIT 1
    """, (organizacion_id,))
    return cursor.fetchone() is not None


def _calcular_visualizaciones(perfil: str) -> list:
    """
    Retorna los códigos de visualización disponibles según el perfil.
    El frontend usa esta lista para decidir qué mostrar y qué estado vacío usar.
    """
    # Siempre disponibles (con estado vacío diferenciado)
    base = ["VIZ-RRHH-N1", "VIZ-GG-N1", "VIZ-LC-N1"]

    if perfil in ["A", "B", "C", "E"]:
        base.append("VIZ-RRHH-N5")    # Estado del comité

    if perfil in ["A", "B", "E"]:
        base += [
            "VIZ-RRHH-N2",   # Resultados CEAL
            "VIZ-RRHH-N3",   # Conexión diagnóstico-acciones
            "VIZ-RRHH-N4",   # Seguimiento de medidas
            "VIZ-CP-N1",     # Resultados comité
            "VIZ-CP-N2",     # Compromisos comité
            "VIZ-RRHH-I1",   # Proyección del riesgo
        ]

    if perfil in ["A", "B", "C", "E"]:
        base.append("VIZ-RRHH-I2")    # Encuestas de seguimiento

    return base