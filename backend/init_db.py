# backend/init_db.py
"""
Script de inicialización de la base de datos VoxMi ABM
Arquitectura alineada con Memoria Técnica TRL3 v6.0, Manual CEAL-SM/SUSESO,
Protocolo MINSAL 2022 y requerimientos OAL.

Este es el ÚNICO punto de verdad (SSOT) para la estructura de la base de datos.

Ejecución:
    python init_db.py           # Crear nueva base de datos
    python init_db.py --force   # Forzar recreación
    python init_db.py --check   # Verificar integridad
"""

import sqlite3
import os
import sys
from datetime import datetime

DB_PATH = os.getenv("VOXMI_DB_PATH", "voxmi.db")

# =====================================================
# COMANDOS SQL - CREATE TABLE
# =====================================================

SQL_COMMANDS = [
    # Entidades del dominio
    """
    CREATE TABLE IF NOT EXISTS organizacion (
        id TEXT PRIMARY KEY,
        rut TEXT UNIQUE NOT NULL,
        razon_social TEXT NOT NULL,
        rubro TEXT NOT NULL,
        dotacion_referencia INTEGER,
        entrega_licencias_sm BOOLEAN DEFAULT 0,
        created_at TEXT NOT NULL,
        updated_at TEXT NOT NULL
    )
    """,
    """
    CREATE TABLE IF NOT EXISTS centro_costo (
        id TEXT PRIMARY KEY,
        organizacion_id TEXT NOT NULL,
        codigo TEXT NOT NULL,
        nombre TEXT NOT NULL,
        perfil_puesto TEXT NOT NULL,
        carga_base REAL NOT NULL,
        dotacion INTEGER NOT NULL,
        created_at TEXT NOT NULL,
        updated_at TEXT NOT NULL,
        FOREIGN KEY (organizacion_id) REFERENCES organizacion(id) ON DELETE CASCADE,
        UNIQUE(organizacion_id, codigo)
    )
    """,
    # Calibración
    """
    CREATE TABLE IF NOT EXISTS calibracion (
        id TEXT PRIMARY KEY,
        organizacion_id TEXT NOT NULL,
        fecha_calibracion TEXT NOT NULL,
        p_base REAL NOT NULL,
        alpha0 REAL NOT NULL,
        nivel_confiabilidad TEXT NOT NULL,
        peso_w REAL NOT NULL,
        persona_meses INTEGER NOT NULL,
        licencias_ajustadas INTEGER,
        p_obs REAL NOT NULL,
        fuente_p_obs TEXT,
        proxy_utilizado REAL NOT NULL,
        fuente_proxy TEXT,
        created_at TEXT NOT NULL,
        FOREIGN KEY (organizacion_id) REFERENCES organizacion(id) ON DELETE CASCADE
    )
    """,
    # Simulaciones
    """
    CREATE TABLE IF NOT EXISTS simulacion (
        id TEXT PRIMARY KEY,
        calibracion_id TEXT NOT NULL,
        organizacion_id TEXT NOT NULL,
        seed INTEGER NOT NULL,
        meses_simulados INTEGER NOT NULL,
        fecha_ejecucion TEXT NOT NULL,
        baseline_iep_max REAL NOT NULL,
        baseline_meses INTEGER DEFAULT 3,
        eventos_totales INTEGER DEFAULT 0,
        iep_promedio_final REAL,
        igr_promedio_final REAL,
        estado_final TEXT,
        tag TEXT DEFAULT NULL,
        created_at TEXT NOT NULL,
        FOREIGN KEY (calibracion_id) REFERENCES calibracion(id),
        FOREIGN KEY (organizacion_id) REFERENCES organizacion(id) ON DELETE CASCADE
    )
    """,
    """
    CREATE TABLE IF NOT EXISTS evolucion_mensual (
        id TEXT PRIMARY KEY,
        simulacion_id TEXT NOT NULL,
        centro_costo_id TEXT,
        mes INTEGER NOT NULL,
        iep_promedio REAL NOT NULL,
        iep_max REAL NOT NULL,
        iep_min REAL NOT NULL,
        iep_desviacion REAL,
        igr_promedio REAL NOT NULL,
        irc_promedio REAL NOT NULL,
        ira_promedio REAL NOT NULL,
        proporcion_riesgo REAL,
        proporcion_riesgo_critico REAL,
        eventos_mes INTEGER DEFAULT 0,
        delta_iep REAL,
        tipo_presion TEXT,
        estado TEXT,
        alerta_amarilla BOOLEAN DEFAULT 0,
        alerta_roja BOOLEAN DEFAULT 0,
        alerta_delta_iep TEXT DEFAULT 'NINGUNA',
        created_at TEXT NOT NULL,
        FOREIGN KEY (simulacion_id) REFERENCES simulacion(id) ON DELETE CASCADE
    )
    """,
    # Tablas de referencia
    """
    CREATE TABLE IF NOT EXISTS referencia_sector (
        id TEXT PRIMARY KEY,
        nombre TEXT NOT NULL,
        descripcion TEXT,
        created_at TEXT DEFAULT CURRENT_TIMESTAMP
    )
    """,
    """
    CREATE TABLE IF NOT EXISTS referencia_proxy_sectorial (
        sector_id TEXT NOT NULL,
        año INTEGER NOT NULL,
        p_base_mensual REAL NOT NULL,
        multiplicidad REAL DEFAULT 2.0,
        confianza TEXT DEFAULT 'media',
        fuente TEXT,
        created_at TEXT DEFAULT CURRENT_TIMESTAMP,
        PRIMARY KEY (sector_id, año),
        FOREIGN KEY (sector_id) REFERENCES referencia_sector(id)
    )
    """,
    """
    CREATE TABLE IF NOT EXISTS referencia_perfil (
        id TEXT PRIMARY KEY,
        nombre TEXT NOT NULL,
        descripcion TEXT,
        ct REAL NOT NULL,
        em REAL NOT NULL,
        dp REAL NOT NULL,
        rc REAL NOT NULL,
        cr REAL NOT NULL,
        ql REAL NOT NULL,
        cm REAL NOT NULL,
        it REAL NOT NULL,
        tv REAL NOT NULL,
        cj REAL NOT NULL,
        vu REAL NOT NULL,
        va REAL NOT NULL,
        created_at TEXT DEFAULT CURRENT_TIMESTAMP
    )
    """,
    """
    CREATE TABLE IF NOT EXISTS referencia_benchmark (
        sector_id TEXT,
        año INTEGER NOT NULL,
        iep_p70 REAL NOT NULL,
        iep_p85 REAL NOT NULL,
        igr_p70 REAL,
        igr_p85 REAL,
        fuente TEXT,
        created_at TEXT DEFAULT CURRENT_TIMESTAMP,
        PRIMARY KEY (sector_id, año),
        FOREIGN KEY (sector_id) REFERENCES referencia_sector(id)
    )
    """,
    """
    CREATE TABLE IF NOT EXISTS referencia_distribucion_perfiles (
        sector_id TEXT NOT NULL,
        perfil_id TEXT NOT NULL,
        porcentaje REAL NOT NULL,
        carga_base_default REAL DEFAULT 0.5,
        PRIMARY KEY (sector_id, perfil_id),
        FOREIGN KEY (sector_id) REFERENCES referencia_sector(id),
        FOREIGN KEY (perfil_id) REFERENCES referencia_perfil(id)
    )
    """,
    # Tablas CEAL-SM
    """
    CREATE TABLE IF NOT EXISTS ceal_sm_aplicacion (
        id TEXT PRIMARY KEY,
        organizacion_id TEXT NOT NULL,
        fecha_aplicacion TEXT NOT NULL,
        n_respuestas INTEGER,
        estado_riesgo_ct TEXT,
        puntaje_total INTEGER,
        nivel_granularidad INTEGER,
        columnas_disponibles TEXT,
        n_unidades_geograficas INTEGER,
        n_ocupaciones INTEGER,
        n_departamentos INTEGER,
        archivo_original TEXT,
        created_at TEXT NOT NULL,
        FOREIGN KEY (organizacion_id) REFERENCES organizacion(id) ON DELETE CASCADE
    )
    """,
    """
    CREATE TABLE IF NOT EXISTS ceal_sm_dimension_normativo (
        id TEXT PRIMARY KEY,
        aplicacion_id TEXT NOT NULL,
        dimension TEXT NOT NULL,
        pct_riesgo_bajo REAL,
        pct_riesgo_medio REAL,
        pct_riesgo_alto REAL,
        puntaje_asignado INTEGER,
        pregunta_top_codigo TEXT,
        pregunta_top_puntaje INTEGER,
        created_at TEXT NOT NULL,
        FOREIGN KEY (aplicacion_id) REFERENCES ceal_sm_aplicacion(id) ON DELETE CASCADE,
        UNIQUE(aplicacion_id, dimension)
    )
    """,
    """
    CREATE TABLE IF NOT EXISTS ceal_sm_factor_protector (
        id TEXT PRIMARY KEY,
        aplicacion_id TEXT NOT NULL,
        dimension TEXT NOT NULL,
        porcentaje_riesgo_bajo REAL,
        created_at TEXT NOT NULL,
        FOREIGN KEY (aplicacion_id) REFERENCES ceal_sm_aplicacion(id) ON DELETE CASCADE
    )
    """,
    """
    CREATE TABLE IF NOT EXISTS ceal_sm_unidad_normativo (
        id TEXT PRIMARY KEY,
        aplicacion_id TEXT NOT NULL,
        tipo_unidad TEXT NOT NULL,
        nombre_unidad TEXT NOT NULL,
        n_respuestas INTEGER,
        estado_riesgo_ct TEXT,
        puntaje_total INTEGER,
        dimensiones_json TEXT,
        created_at TEXT NOT NULL,
        FOREIGN KEY (aplicacion_id) REFERENCES ceal_sm_aplicacion(id) ON DELETE CASCADE
    )
    """,
    """
    CREATE TABLE IF NOT EXISTS ceal_sm_respuesta (
        id TEXT PRIMARY KEY,
        aplicacion_id TEXT NOT NULL,
        trabajador_id TEXT,
        unidad_geografica TEXT,
        ocupacion TEXT,
        departamento TEXT,
        ct_puntaje INTEGER,
        em_puntaje INTEGER,
        dp_puntaje INTEGER,
        rc_puntaje INTEGER,
        cr_puntaje INTEGER,
        ql_puntaje INTEGER,
        cm_puntaje INTEGER,
        it_puntaje INTEGER,
        tv_puntaje INTEGER,
        cj_puntaje INTEGER,
        vu_puntaje INTEGER,
        va_puntaje INTEGER,
        ct_nivel TEXT,
        em_nivel TEXT,
        dp_nivel TEXT,
        rc_nivel TEXT,
        cr_nivel TEXT,
        ql_nivel TEXT,
        cm_nivel TEXT,
        it_nivel TEXT,
        tv_nivel TEXT,
        cj_nivel TEXT,
        vu_nivel TEXT,
        va_nivel TEXT,
        created_at TEXT NOT NULL,
        FOREIGN KEY (aplicacion_id) REFERENCES ceal_sm_aplicacion(id) ON DELETE CASCADE
    )
    """,
    # Tablas de siniestralidad
    """
    CREATE TABLE IF NOT EXISTS parametros_siniestralidad (
        id TEXT PRIMARY KEY,
        sector_id TEXT,
        beta REAL NOT NULL,
        referencia_p90 REAL,
        vigencia_desde TEXT,
        vigencia_hasta TEXT,
        fuente TEXT,
        created_at TEXT
    )
    """,
    """
    CREATE TABLE IF NOT EXISTS datos_siniestralidad_empresa (
        id TEXT PRIMARY KEY,
        organizacion_id TEXT NOT NULL,
        periodo TEXT NOT NULL,
        tasa_siniestralidad REAL NOT NULL,
        dias_perdidos INTEGER,
        n_accidentes INTEGER,
        n_ep INTEGER,
        n_denuncias INTEGER,
        masa_salarial_mensual INTEGER,
        created_at TEXT NOT NULL,
        FOREIGN KEY (organizacion_id) REFERENCES organizacion(id)
    )
    """,
    """
    CREATE TABLE IF NOT EXISTS datos_economicos_organizacion (
        id TEXT PRIMARY KEY,
        organizacion_id TEXT NOT NULL,
        masa_salarial_anual INTEGER,
        salario_promedio_mensual INTEGER,
        fecha_actualizacion TEXT NOT NULL,
        fuente TEXT,
        created_at TEXT NOT NULL,
        FOREIGN KEY (organizacion_id) REFERENCES organizacion(id) ON DELETE CASCADE
    )
    """,
    # Tablas de gestión
    """
    CREATE TABLE IF NOT EXISTS comite_aplicacion (
        id TEXT PRIMARY KEY,
        organizacion_id TEXT NOT NULL,
        centro_trabajo TEXT,
        estado TEXT DEFAULT 'no_constituido',
        fecha_constitucion TEXT,
        fecha_inicio_operaciones TEXT,
        fecha_termino TEXT,
        acta_constitucion_firmada BOOLEAN DEFAULT 0,
        acta_constitucion_archivo TEXT,
        vigencia_desde TEXT,
        vigencia_hasta TEXT,
        n_miembros_employer INTEGER DEFAULT 0,
        n_miembros_trabajadores INTEGER DEFAULT 0,
        es_paritario BOOLEAN DEFAULT 0,
        created_at TEXT NOT NULL,
        updated_at TEXT NOT NULL,
        FOREIGN KEY (organizacion_id) REFERENCES organizacion(id)
    )
    """,
    """
    CREATE TABLE IF NOT EXISTS comite_miembro (
        id TEXT PRIMARY KEY,
        comite_id TEXT NOT NULL,
        nombre TEXT NOT NULL,
        tipo TEXT NOT NULL,
        cargo TEXT,
        rol TEXT,
        email TEXT,
        telefono TEXT,
        fecha_incorporacion TEXT NOT NULL,
        fecha_termino TEXT,
        acta_nombramiento TEXT,
        created_at TEXT NOT NULL,
        FOREIGN KEY (comite_id) REFERENCES comite_aplicacion(id)
    )
    """,
    """
    CREATE TABLE IF NOT EXISTS acta_comite (
        id TEXT PRIMARY KEY,
        comite_id TEXT NOT NULL,
        tipo TEXT NOT NULL,
        numero_acta INTEGER NOT NULL,
        fecha_reunion TEXT NOT NULL,
        asistentes TEXT,
        quorum_alcanzado BOOLEAN DEFAULT 1,
        temas_tratados TEXT,
        acuerdos TEXT,
        proxima_reunion TEXT,
        acta_firmada BOOLEAN DEFAULT 0,
        acta_archivo TEXT,
        created_at TEXT NOT NULL,
        FOREIGN KEY (comite_id) REFERENCES comite_aplicacion(id)
    )
    """,
    """
    CREATE TABLE IF NOT EXISTS grupo_discusion (
        id TEXT PRIMARY KEY,
        aplicacion_id TEXT NOT NULL,
        fecha_sesion TEXT NOT NULL,
        n_participantes INTEGER,
        duracion_minutos INTEGER,
        moderador TEXT,
        temas_analizados TEXT,
        conclusiones TEXT,
        propuestas_medidas TEXT,
        archivo_acta TEXT,
        created_at TEXT NOT NULL,
        FOREIGN KEY (aplicacion_id) REFERENCES ceal_sm_aplicacion(id)
    )
    """,
    """
    CREATE TABLE IF NOT EXISTS grupo_discusion_participante (
        id TEXT PRIMARY KEY,
        grupo_id TEXT NOT NULL,
        tipo TEXT NOT NULL,
        created_at TEXT NOT NULL,
        FOREIGN KEY (grupo_id) REFERENCES grupo_discusion(id)
    )
    """,
    """
    CREATE TABLE IF NOT EXISTS medida_intervencion (
        id TEXT PRIMARY KEY,
        organizacion_id TEXT NOT NULL,
        aplicacion_id TEXT,
        dimension TEXT NOT NULL,
        descripcion TEXT NOT NULL,
        origen TEXT NOT NULL,
        plazo_corto INTEGER DEFAULT 180,
        plazo_mediano INTEGER DEFAULT 270,
        plazo_largo INTEGER DEFAULT 360,
        estado TEXT DEFAULT 'propuesta',
        responsable_nombre TEXT,
        responsable_cargo TEXT,
        fecha_prescripcion TEXT,
        fecha_inicio_ejecucion TEXT,
        fecha_verificacion_corto TEXT,
        fecha_verificacion_mediano TEXT,
        fecha_verificacion_largo TEXT,
        evidencia_corto TEXT,
        evidencia_mediano TEXT,
        evidencia_largo TEXT,
        created_at TEXT NOT NULL,
        updated_at TEXT NOT NULL,
        FOREIGN KEY (organizacion_id) REFERENCES organizacion(id),
        FOREIGN KEY (aplicacion_id) REFERENCES ceal_sm_aplicacion(id)
    )
    """,
    """
    CREATE TABLE IF NOT EXISTS medida_historial (
        id TEXT PRIMARY KEY,
        medida_id TEXT NOT NULL,
        estado_anterior TEXT,
        estado_nuevo TEXT,
        fecha_cambio TEXT NOT NULL,
        usuario TEXT,
        observacion TEXT,
        created_at TEXT NOT NULL,
        FOREIGN KEY (medida_id) REFERENCES medida_intervencion(id)
    )
    """,
    """
    CREATE TABLE IF NOT EXISTS ciclo_vigilancia (
        id TEXT PRIMARY KEY,
        organizacion_id TEXT NOT NULL,
        numero_ciclo INTEGER NOT NULL,
        fecha_inicio TEXT NOT NULL,
        fecha_fin TEXT,
        estado TEXT DEFAULT 'iniciado',
        aplicacion_ceal_id TEXT,
        comite_id TEXT,
        estado_riesgo_inicial TEXT,
        estado_riesgo_final TEXT,
        mejora_porcentaje REAL,
        egreso_programa BOOLEAN DEFAULT 0,
        certificado_egreso TEXT,
        created_at TEXT NOT NULL,
        updated_at TEXT NOT NULL,
        FOREIGN KEY (organizacion_id) REFERENCES organizacion(id),
        FOREIGN KEY (aplicacion_ceal_id) REFERENCES ceal_sm_aplicacion(id),
        FOREIGN KEY (comite_id) REFERENCES comite_aplicacion(id)
    )
    """,
    """
    CREATE TABLE IF NOT EXISTS etapa_ciclo (
        id TEXT PRIMARY KEY,
        ciclo_id TEXT NOT NULL,
        etapa TEXT NOT NULL,
        fecha_inicio TEXT NOT NULL,
        fecha_termino TEXT,
        estado TEXT DEFAULT 'pendiente',
        observaciones TEXT,
        created_at TEXT NOT NULL,
        FOREIGN KEY (ciclo_id) REFERENCES ciclo_vigilancia(id)
    )
    """,
    """
    CREATE TABLE IF NOT EXISTS hito_normativo (
        id TEXT PRIMARY KEY,
        organizacion_id TEXT NOT NULL,
        tipo TEXT NOT NULL,
        descripcion TEXT,
        fecha_requerida TEXT NOT NULL,
        fecha_cumplimiento TEXT,
        estado TEXT DEFAULT 'pendiente',
        responsable TEXT,
        evidencia TEXT,
        created_at TEXT NOT NULL,
        FOREIGN KEY (organizacion_id) REFERENCES organizacion(id)
    )
    """,
    # Tabla prediction_abm
    """
    CREATE TABLE IF NOT EXISTS prediction_abm (
        id TEXT PRIMARY KEY,
        organizacion_id TEXT NOT NULL,
        simulacion_id TEXT NOT NULL,
        mes INTEGER NOT NULL,
        estado_predicho TEXT,
        iep_predicho REAL,
        igr_predicho REAL,
        fecha_prediccion TEXT NOT NULL,
        fecha_validacion TEXT,
        estado_real TEXT,
        auc_validacion REAL,
        FOREIGN KEY (organizacion_id) REFERENCES organizacion(id),
        FOREIGN KEY (simulacion_id) REFERENCES simulacion(id)
    )
    """,
    # Tablas de micropulsos
    """
    CREATE TABLE IF NOT EXISTS banco_preguntas (
        id TEXT PRIMARY KEY,
        codigo TEXT UNIQUE NOT NULL,
        dimension TEXT NOT NULL,
        tipo_dimension TEXT NOT NULL,
        pregunta TEXT NOT NULL,
        protector BOOLEAN DEFAULT 0,
        escala INTEGER DEFAULT 4,
        activo BOOLEAN DEFAULT 1,
        created_at TEXT DEFAULT CURRENT_TIMESTAMP
    )
    """,
    """
    CREATE TABLE IF NOT EXISTS config_micropulso (
        id TEXT PRIMARY KEY,
        organizacion_id TEXT NOT NULL,
        frecuencia TEXT DEFAULT 'mensual',
        dia_envio INTEGER DEFAULT 1,
        hora_envio TEXT DEFAULT '09:00',
        dimensiones_priorizadas TEXT,
        activo BOOLEAN DEFAULT 1,
        created_at TEXT NOT NULL,
        updated_at TEXT NOT NULL,
        FOREIGN KEY (organizacion_id) REFERENCES organizacion(id)
    )
    """,
    """
    CREATE TABLE IF NOT EXISTS trabajador (
        id TEXT PRIMARY KEY,
        organizacion_id TEXT NOT NULL,
        centro_costo_id TEXT NOT NULL,
        email TEXT NOT NULL,
        hash_id TEXT UNIQUE NOT NULL,
        activo BOOLEAN DEFAULT 1,
        created_at TEXT NOT NULL,
        updated_at TEXT NOT NULL,
        FOREIGN KEY (organizacion_id) REFERENCES organizacion(id),
        FOREIGN KEY (centro_costo_id) REFERENCES centro_costo(id)
    )
    """,
    """
    CREATE TABLE IF NOT EXISTS link_micropulso (
        id TEXT PRIMARY KEY,
        programacion_id TEXT NOT NULL,
        trabajador_hash TEXT NOT NULL,
        token TEXT UNIQUE NOT NULL,
        fecha_vencimiento TEXT NOT NULL,
        usado BOOLEAN DEFAULT 0,
        created_at TEXT NOT NULL,
        FOREIGN KEY (programacion_id) REFERENCES programacion_micropulso(id)
    )
    """,
    """
    CREATE TABLE IF NOT EXISTS programacion_micropulso (
        id TEXT PRIMARY KEY,
        config_id TEXT NOT NULL,
        mes INTEGER NOT NULL,
        año INTEGER NOT NULL,
        preguntas_seleccionadas TEXT,
        fecha_programada TEXT NOT NULL,
        fecha_envio TEXT,
        fecha_cierre TEXT,
        estado TEXT DEFAULT 'pendiente',
        n_invitados INTEGER,
        n_respuestas INTEGER,
        created_at TEXT NOT NULL,
        FOREIGN KEY (config_id) REFERENCES config_micropulso(id)
    )
    """,
    """
    CREATE TABLE IF NOT EXISTS respuesta_micropulso (
        id TEXT PRIMARY KEY,
        programacion_id TEXT NOT NULL,
        trabajador_id TEXT,
        centro_costo_id TEXT NOT NULL,
        respuestas TEXT NOT NULL,
        fecha_respuesta TEXT NOT NULL,
        created_at TEXT NOT NULL,
        FOREIGN KEY (programacion_id) REFERENCES programacion_micropulso(id)
    )
    """,
    """
    CREATE TABLE IF NOT EXISTS micropulso_agregado (
        id TEXT PRIMARY KEY,
        organizacion_id TEXT NOT NULL,
        centro_costo_id TEXT NOT NULL,
        mes INTEGER NOT NULL,
        año INTEGER NOT NULL,
        dimension TEXT NOT NULL,
        promedio REAL,
        n_respuestas INTEGER,
        created_at TEXT NOT NULL,
        FOREIGN KEY (organizacion_id) REFERENCES organizacion(id)
    )
    """,
    # Tablas de roles y multi-tenencia
    """
    CREATE TABLE IF NOT EXISTS rol (
        id TEXT PRIMARY KEY,
        nombre TEXT NOT NULL,
        nivel INTEGER NOT NULL,
        descripcion TEXT,
        created_at TEXT DEFAULT CURRENT_TIMESTAMP
    )
    """,
    """
    CREATE TABLE IF NOT EXISTS usuario (
        id TEXT PRIMARY KEY,
        email TEXT UNIQUE NOT NULL,
        nombre TEXT NOT NULL,
        password_hash TEXT NOT NULL,
        rol_id TEXT NOT NULL,
        organizacion_id TEXT,
        oal_id TEXT,
        activo BOOLEAN DEFAULT 1,
        refresh_token TEXT,
        created_at TEXT NOT NULL,
        updated_at TEXT NOT NULL,
        FOREIGN KEY (rol_id) REFERENCES rol(id)
    )
    """,
    """
    CREATE TABLE IF NOT EXISTS oal (
        id TEXT PRIMARY KEY,
        nombre TEXT NOT NULL,
        rut TEXT UNIQUE NOT NULL,
        tipo TEXT NOT NULL,
        region TEXT,
        created_at TEXT NOT NULL
    )
    """,
    """
    CREATE TABLE IF NOT EXISTS oal_afiliada (
        id TEXT PRIMARY KEY,
        oal_id TEXT NOT NULL,
        organizacion_id TEXT NOT NULL,
        fecha_afiliacion TEXT NOT NULL,
        estado TEXT DEFAULT 'activa',
        created_at TEXT NOT NULL,
        FOREIGN KEY (oal_id) REFERENCES oal(id),
        FOREIGN KEY (organizacion_id) REFERENCES organizacion(id)
    )
    """,
    """
    CREATE TABLE IF NOT EXISTS tipo_alerta (
        id TEXT PRIMARY KEY,
        nombre TEXT NOT NULL,
        grupo TEXT NOT NULL,
        nivel TEXT NOT NULL,
        descripcion TEXT,
        accion_requerida TEXT,
        responsable TEXT,
        plazo_respuesta_horas INTEGER,
        activo BOOLEAN DEFAULT 1,
        created_at TEXT DEFAULT CURRENT_TIMESTAMP
    )
    """,
    """
    CREATE TABLE IF NOT EXISTS alerta (
        id TEXT PRIMARY KEY,
        organizacion_id TEXT NOT NULL,
        tipo_alerta_id TEXT NOT NULL,
        fecha_generacion TEXT NOT NULL,
        fecha_resolucion TEXT,
        estado TEXT DEFAULT 'activa',
        resuelta_por TEXT,
        comentario_resolucion TEXT,
        detalle_json TEXT,
        created_at TEXT DEFAULT CURRENT_TIMESTAMP,
        FOREIGN KEY (organizacion_id) REFERENCES organizacion(id),
        FOREIGN KEY (tipo_alerta_id) REFERENCES tipo_alerta(id)
    )
    """,
    # Tabla observacion_comite (corregida sin comentarios dentro de la cadena)
    """
    CREATE TABLE IF NOT EXISTS observacion_comite (
        id TEXT PRIMARY KEY,
        medida_id TEXT NOT NULL,
        organizacion_id TEXT NOT NULL,
        autor_id TEXT NOT NULL,
        tipo TEXT NOT NULL,
        texto TEXT NOT NULL,
        estado TEXT DEFAULT 'pendiente',
        respuesta TEXT,
        fecha_creacion TEXT NOT NULL,
        fecha_respuesta TEXT,
        FOREIGN KEY (medida_id) REFERENCES medida_intervencion(id),
        FOREIGN KEY (organizacion_id) REFERENCES organizacion(id),
        FOREIGN KEY (autor_id) REFERENCES usuario(id)
    )
    """,
    # Índices
    "CREATE INDEX IF NOT EXISTS idx_simulacion_organizacion ON simulacion(organizacion_id, fecha_ejecucion DESC)",
    "CREATE INDEX IF NOT EXISTS idx_evolucion_simulacion ON evolucion_mensual(simulacion_id, mes)",
    "CREATE INDEX IF NOT EXISTS idx_calibracion_organizacion ON calibracion(organizacion_id, fecha_calibracion DESC)",
    "CREATE INDEX IF NOT EXISTS idx_evolucion_estado ON evolucion_mensual(estado, mes)",
    "CREATE INDEX IF NOT EXISTS idx_centro_costo_org ON centro_costo(organizacion_id)",
    "CREATE INDEX IF NOT EXISTS idx_ceal_aplicacion_org ON ceal_sm_aplicacion(organizacion_id, fecha_aplicacion DESC)",
    "CREATE INDEX IF NOT EXISTS idx_ceal_dimension_aplicacion ON ceal_sm_dimension_normativo(aplicacion_id)",
    "CREATE INDEX IF NOT EXISTS idx_ceal_unidad_aplicacion ON ceal_sm_unidad_normativo(aplicacion_id, tipo_unidad)",
    "CREATE INDEX IF NOT EXISTS idx_ceal_respuesta_aplicacion ON ceal_sm_respuesta(aplicacion_id)",
    "CREATE INDEX IF NOT EXISTS idx_siniestralidad_empresa ON datos_siniestralidad_empresa(organizacion_id, periodo)",
    "CREATE INDEX IF NOT EXISTS idx_usuario_organizacion ON usuario(organizacion_id)",
    "CREATE INDEX IF NOT EXISTS idx_oal_afiliada ON oal_afiliada(oal_id, organizacion_id)",
    "CREATE INDEX IF NOT EXISTS idx_economicos_org ON datos_economicos_organizacion(organizacion_id)",
    "CREATE INDEX IF NOT EXISTS idx_comite_org ON comite_aplicacion(organizacion_id)",
    "CREATE INDEX IF NOT EXISTS idx_acta_comite ON acta_comite(comite_id)",
    "CREATE INDEX IF NOT EXISTS idx_medida_org ON medida_intervencion(organizacion_id)",
    "CREATE INDEX IF NOT EXISTS idx_medida_estado ON medida_intervencion(estado)",
    "CREATE INDEX IF NOT EXISTS idx_ciclo_org ON ciclo_vigilancia(organizacion_id, numero_ciclo)",
    "CREATE INDEX IF NOT EXISTS idx_hito_org ON hito_normativo(organizacion_id, fecha_requerida)",
    "CREATE INDEX IF NOT EXISTS idx_config_micropulso_org ON config_micropulso(organizacion_id)",
    "CREATE INDEX IF NOT EXISTS idx_programacion_config ON programacion_micropulso(config_id)",
    "CREATE INDEX IF NOT EXISTS idx_respuesta_programacion ON respuesta_micropulso(programacion_id)",
    "CREATE INDEX IF NOT EXISTS idx_agregado_org ON micropulso_agregado(organizacion_id, centro_costo_id, año, mes)",
    "CREATE INDEX IF NOT EXISTS idx_trabajador_org ON trabajador(organizacion_id)",
    "CREATE INDEX IF NOT EXISTS idx_trabajador_centro ON trabajador(centro_costo_id)",
    "CREATE INDEX IF NOT EXISTS idx_link_token ON link_micropulso(token)",
    "CREATE INDEX IF NOT EXISTS idx_link_programacion ON link_micropulso(programacion_id)",
    "CREATE INDEX IF NOT EXISTS idx_observacion_medida ON observacion_comite(medida_id)",
    "CREATE INDEX IF NOT EXISTS idx_observacion_org_estado ON observacion_comite(organizacion_id, estado)"
]


# =====================================================
# COMANDOS SQL - INSERT DE DATOS INICIALES
# =====================================================

INSERT_COMMANDS = [
    """
    INSERT OR REPLACE INTO referencia_sector (id, nombre, descripcion) VALUES
    ('educacion', 'Educación', 'Sector educativo: colegios, universidades, centros de formación'),
    ('salud', 'Salud', 'Sector salud: hospitales, clínicas, centros de atención primaria'),
    ('administracion_pub', 'Administración Pública', 'Sector público: gobierno central, municipalidades'),
    ('servicios', 'Servicios', 'Sector servicios: consultoría, tecnología, profesionales'),
    ('comercio', 'Comercio', 'Sector comercio: retail, mayoristas, distribución'),
    ('mineria', 'Minería', 'Sector minero: extracción, procesamiento de minerales'),
    ('industria', 'Industria', 'Sector industrial: manufactura, producción'),
    ('construccion', 'Construcción', 'Sector construcción: obras civiles, edificación'),
    ('transporte', 'Transporte', 'Sector transporte: logística, movilidad'),
    ('otros', 'Otros', 'Sectores no categorizados'),
    ('default', 'Default', 'Sector por defecto cuando no hay distribución específica')
    """,
    """
    INSERT OR REPLACE INTO referencia_proxy_sectorial (sector_id, año, p_base_mensual, multiplicidad, confianza, fuente) VALUES
    ('educacion', 2022, 0.012618, 2.0, 'alta', 'SUSESO 2015-2022 (validado TRL3)'),
    ('salud', 2022, 0.014500, 2.2, 'media', 'SUSESO 2015-2022 (pendiente validación)'),
    ('administracion_pub', 2022, 0.014000, 2.1, 'media', 'SUSESO 2015-2022 (pendiente validación)'),
    ('servicios', 2022, 0.011000, 2.0, 'media', 'Estimado SUSESO'),
    ('comercio', 2022, 0.011000, 2.0, 'media', 'Estimado SUSESO'),
    ('mineria', 2022, 0.011000, 1.8, 'baja', 'Estimado SUSESO'),
    ('industria', 2022, 0.008500, 2.0, 'media', 'Estimado SUSESO'),
    ('construccion', 2022, 0.012000, 2.0, 'baja', 'Estimado SUSESO'),
    ('transporte', 2022, 0.010000, 2.0, 'baja', 'Estimado SUSESO'),
    ('otros', 2022, 0.010000, 2.0, 'baja', 'Default conservador')
    """,
    """
    INSERT OR REPLACE INTO referencia_perfil (id, nombre, descripcion, ct, em, dp, rc, cr, ql, cm, it, tv, cj, vu, va) VALUES
    ('oficina', 'Oficina', 'Trabajo administrativo en oficina', 2.10, 2.20, 2.50, 2.80, 2.00, 2.60, 2.70, 2.30, 2.50, 2.70, 2.10, 1.20),
    ('terreno', 'Terreno', 'Trabajo en terreno o campo', 2.90, 2.70, 2.30, 2.30, 2.30, 2.50, 2.40, 2.50, 2.40, 2.40, 2.80, 1.40),
    ('callcenter', 'Call Center', 'Atención telefónica masiva', 3.20, 3.10, 2.20, 2.20, 2.50, 2.30, 2.30, 2.40, 2.20, 2.20, 2.70, 1.50),
    ('comercial', 'Comercial', 'Ventas y atención comercial', 3.10, 2.90, 2.40, 2.40, 2.40, 2.40, 2.50, 2.40, 2.30, 2.30, 2.60, 1.30),
    ('bodega', 'Bodega', 'Trabajo en bodega y logística', 2.80, 2.40, 2.30, 2.50, 2.20, 2.40, 2.60, 2.30, 2.60, 2.50, 2.50, 1.20),
    ('tecnico', 'Técnico', 'Trabajo técnico especializado', 2.70, 2.50, 2.40, 2.60, 2.10, 2.50, 2.50, 2.40, 2.50, 2.60, 2.40, 1.20),
    ('atencion', 'Atención al Público', 'Atención directa a clientes', 2.50, 2.60, 2.40, 2.70, 2.20, 2.60, 2.60, 2.40, 2.40, 2.70, 2.30, 1.30)
    """,
    """
    INSERT OR REPLACE INTO referencia_distribucion_perfiles (sector_id, perfil_id, porcentaje, carga_base_default) VALUES
    ('servicios', 'oficina', 35, 0.45),
    ('servicios', 'terreno', 25, 0.70),
    ('servicios', 'atencion', 20, 0.58),
    ('servicios', 'tecnico', 20, 0.50),
    ('comercio', 'oficina', 30, 0.45),
    ('comercio', 'comercial', 40, 0.65),
    ('comercio', 'bodega', 30, 0.55),
    ('salud', 'atencion', 60, 0.58),
    ('salud', 'oficina', 30, 0.45),
    ('salud', 'tecnico', 10, 0.50),
    ('educacion', 'oficina', 70, 0.45),
    ('educacion', 'terreno', 30, 0.70),
    ('industria', 'oficina', 20, 0.45),
    ('industria', 'tecnico', 40, 0.50),
    ('industria', 'bodega', 40, 0.55),
    ('mineria', 'terreno', 60, 0.70),
    ('mineria', 'tecnico', 40, 0.50),
    ('construccion', 'terreno', 70, 0.70),
    ('construccion', 'oficina', 30, 0.45),
    ('transporte', 'terreno', 50, 0.70),
    ('transporte', 'oficina', 30, 0.45),
    ('transporte', 'bodega', 20, 0.55),
    ('default', 'oficina', 50, 0.45),
    ('default', 'terreno', 50, 0.70)
    """,
    """
    INSERT OR REPLACE INTO referencia_benchmark (sector_id, año, iep_p70, iep_p85, fuente) VALUES
    (NULL, 2023, 2.371, 2.615, 'CEAL-SM 2023, N=768.505'),
    ('educacion', 2023, 2.371, 2.615, 'CEAL-SM 2023'),
    ('salud', 2023, 2.371, 2.615, 'CEAL-SM 2023'),
    ('servicios', 2023, 2.371, 2.615, 'CEAL-SM 2023'),
    ('comercio', 2023, 2.371, 2.615, 'CEAL-SM 2023')
    """,
    """
    INSERT OR REPLACE INTO parametros_siniestralidad (id, sector_id, beta, referencia_p90, fuente) VALUES
    ('default_global', NULL, 0.85, 0.05, 'Estimación inicial - requiere calibración')
    """,
    """
    INSERT OR REPLACE INTO rol (id, nombre, nivel, descripcion) VALUES
    ('rol_oal', 'super_admin_oal', 100, 'Administrador de Mutual'),
    ('rol_admin_empresa', 'admin_empresa', 50, 'Administrador de empresa'),
    ('rol_comite', 'comite_aplicacion', 20, 'Miembro del Comité de Aplicación'),
    ('rol_trabajador', 'trabajador', 10, 'Trabajador')
    """,
    """
    INSERT OR REPLACE INTO banco_preguntas (id, codigo, dimension, tipo_dimension, pregunta, protector) VALUES
    ('p_va_01', 'VA01', 'VA', 'aguda', 'En el último mes, recibí comentarios descalificadores o humillantes en mi lugar de trabajo.', 0),
    ('p_va_02', 'VA02', 'VA', 'aguda', 'En el último mes, sentí que fui ignorado o excluido deliberadamente por personas de mi trabajo.', 0),
    ('p_em_01', 'EM01', 'EM', 'aguda', 'En el último mes, tuve que ocultar lo que sentía para poder hacer mi trabajo.', 0),
    ('p_em_02', 'EM02', 'EM', 'aguda', 'En el último mes, estuve en contacto con el dolor o situaciones difíciles de otras personas.', 0),
    ('p_cr_01', 'CR01', 'CR', 'aguda', 'En el último mes, recibí instrucciones o demandas que se contradecían entre sí.', 0),
    ('p_cr_02', 'CR02', 'CR', 'aguda', 'En el último mes, me pidieron hacer algo que fue en contra de lo que considero correcto.', 0),
    ('p_vu_01', 'VU01', 'VU', 'aguda', 'En el último mes, sentí que no había nada que yo pudiera hacer para mejorar mi situación en el trabajo.', 0),
    ('p_vu_02', 'VU02', 'VU', 'aguda', 'En el último mes, noté que ya no cuento con la misma energía o capacidad que tenía antes.', 0),
    ('p_ct_01', 'CT01', 'CT', 'cronica', 'Mi carga de trabajo es excesiva para el tiempo disponible.', 0),
    ('p_ct_02', 'CT02', 'CT', 'cronica', 'Puedo decidir el ritmo al que realizo mis tareas.', 1),
    ('p_ql_01', 'QL01', 'QL', 'cronica', 'Mi jefatura directa me da instrucciones claras sobre lo que se espera de mí.', 1),
    ('p_ql_02', 'QL02', 'QL', 'cronica', 'Cuando enfrento problemas en el trabajo, mi jefatura me respalda.', 1),
    ('p_dp_01', 'DP01', 'DP', 'cronica', 'En este trabajo tengo oportunidades reales de aprender y crecer profesionalmente.', 1),
    ('p_dp_02', 'DP02', 'DP', 'cronica', 'Siento que mis conocimientos y habilidades están siendo subutilizados en mi rol.', 0),
    ('p_rc_01', 'RC01', 'RC', 'cronica', 'Tengo claridad sobre cuáles son mis funciones y responsabilidades en el trabajo.', 1),
    ('p_rc_02', 'RC02', 'RC', 'cronica', 'El esfuerzo que pongo en mi trabajo es reconocido por quienes importan.', 1),
    ('p_tv_01', 'TV01', 'TV', 'mixta', 'Logro mantener un equilibrio razonable entre mi vida laboral y personal.', 1),
    ('p_tv_02', 'TV02', 'TV', 'mixta', 'En el último mes, el trabajo ha invadido cada vez más mi tiempo personal.', 0),
    ('p_cm_01', 'CM01', 'CM', 'mixta', 'En mi equipo hay un ambiente de apoyo y colaboración genuina.', 1),
    ('p_cm_02', 'CM02', 'CM', 'mixta', 'En el último mes, el ambiente entre colegas se ha vuelto más tenso o distante.', 0),
    ('p_it_01', 'IT01', 'IT', 'mixta', 'Me siento seguro respecto a la continuidad de mi trabajo.', 1),
    ('p_it_02', 'IT02', 'IT', 'mixta', 'En el último mes, ha habido incertidumbre sobre cambios en mis condiciones de trabajo.', 0),
    ('p_cj_01', 'CJ01', 'CJ', 'mixta', 'Las decisiones que afectan a los trabajadores se toman de manera justa.', 1),
    ('p_cj_02', 'CJ02', 'CJ', 'mixta', 'En el último mes, ha disminuido mi confianza en que la organización actúa con integridad.', 0)
    """,
    """
    INSERT OR REPLACE INTO tipo_alerta (id, nombre, grupo, nivel, descripcion, accion_requerida, responsable, plazo_respuesta_horas) VALUES
    ('a1_r3', 'R3 - Deterioro sedimentando', 'monitoreo', 'alta', 'El IEP está sobre P70 y el IGR en rango 0.264-0.275 por 2 meses', 'Analizar causas y preparar intervención', 'Comité + Gerencia', 72),
    ('a2_r4', 'R4 - Expresión normativa', 'monitoreo', 'critica', 'IEP > P85, proporción >21.4%, IGR >0.275', 'Activar protocolo y notificar OAL', 'Gerencia + OAL', 24),
    ('a3_prescripcion', 'Prescripción pendiente', 'gestion', 'alta', 'Riesgo alto + >15 días sin prescripción', 'Prescribir medidas correctivas', 'OAL', 120),
    ('a4_verificacion', 'Verificación vencida', 'gestion', 'media', '>360 días sin verificación', 'Verificar cumplimiento', 'OAL', 360),
    ('a5_ceal_vencimiento', 'CEAL-SM próximo a vencer', 'gestion', 'baja', '<90 días para nueva aplicación', 'Programar nueva aplicación', 'Empresa', 720)
    """
]


# =====================================================
# FUNCIONES PRINCIPALES
# =====================================================

def inicializar_bd(force: bool = False) -> None:
    print("=" * 70)
    print("INICIALIZACIÓN DE BASE DE DATOS VOXMi ABM")
    print("Memoria Técnica TRL3 v6.0")
    print("=" * 70)
    print(f"\n📌 Configuración:")
    print(f"   Ruta DB: {DB_PATH}")
    print(f"   Directorio actual: {os.getcwd()}")
    
    if os.path.exists(DB_PATH):
        if force:
            print(f"\n⚠️  Forzando recreación: eliminando {DB_PATH}")
            os.remove(DB_PATH)
        else:
            print(f"\n⚠️  La base de datos {DB_PATH} ya existe.")
            respuesta = input("   ¿Deseas recrearla? Se perderán TODOS los datos. (s/N): ")
            if respuesta.lower() != 's':
                print("\n❌ Operación cancelada.")
                return
            print(f"   Eliminando {DB_PATH}...")
            os.remove(DB_PATH)
    
    print("\n📌 Creando nueva base de datos...")
    
    try:
        conn = sqlite3.connect(DB_PATH)
        cursor = conn.cursor()
        
        print("\n📌 Creando tablas...")
        for i, cmd in enumerate(SQL_COMMANDS, 1):
            try:
                cursor.execute(cmd)
                if i % 10 == 0:
                    print(f"   Progreso: {i}/{len(SQL_COMMANDS)} tablas/índices")
            except sqlite3.Error as e:
                print(f"   ❌ Error en comando {i}: {e}")
                raise
        
        print(f"   ✅ {len(SQL_COMMANDS)} tablas/índices creados")
        
        print("\n📌 Cargando datos iniciales...")
        for i, cmd in enumerate(INSERT_COMMANDS, 1):
            try:
                cursor.execute(cmd)
            except sqlite3.Error as e:
                print(f"   ❌ Error en INSERT {i}: {e}")
                raise
        
        conn.commit()
        print(f"   ✅ {len(INSERT_COMMANDS)} conjuntos de datos cargados")
        
        cursor.execute("SELECT name FROM sqlite_master WHERE type='table' ORDER BY name")
        tablas = cursor.fetchall()
        
        print(f"\n✅ Base de datos creada correctamente")
        print(f"\n📋 Tablas creadas ({len(tablas)}):")
        for tabla in tablas:
            cursor.execute(f"SELECT COUNT(*) FROM {tabla[0]}")
            count = cursor.fetchone()[0] or 0
            print(f"   • {tabla[0]}: {count} registros")
        
        tamaño = os.path.getsize(DB_PATH)
        print(f"\n📁 Base de datos guardada en:")
        print(f"   {os.path.abspath(DB_PATH)}")
        print(f"   Tamaño: {tamaño / 1024:.2f} KB")
        
        conn.close()
        
        print("\n" + "=" * 70)
        print("✅ INICIALIZACIÓN COMPLETADA")
        print("=" * 70)
        
    except Exception as e:
        print(f"\n❌ Error: {e}")
        if 'conn' in locals():
            conn.rollback()
            conn.close()
        sys.exit(1)


def verificar_bd() -> None:
    """Verifica la integridad de la base de datos existente."""
    print("=" * 70)
    print("VERIFICACIÓN DE BASE DE DATOS VOXMi")
    print("=" * 70)
    
    if not os.path.exists(DB_PATH):
        print(f"\n❌ Base de datos no existe: {DB_PATH}")
        print("   Ejecuta: python init_db.py")
        return
    
    tamaño = os.path.getsize(DB_PATH)
    print(f"\n📌 Base de datos: {os.path.abspath(DB_PATH)}")
    print(f"   Tamaño: {tamaño / 1024:.2f} KB")
    
    try:
        conn = sqlite3.connect(DB_PATH)
        cursor = conn.cursor()
        
        cursor.execute("PRAGMA integrity_check")
        resultado = cursor.fetchone()[0]
        
        if resultado == "ok":
            print("\n✅ Integridad de la base de datos: OK")
        else:
            print(f"\n❌ Error de integridad: {resultado}")
            conn.close()
            return
        
        cursor.execute("SELECT name FROM sqlite_master WHERE type='table' ORDER BY name")
        tablas = cursor.fetchall()
        
        if not tablas:
            print("\n❌ No hay tablas en la base de datos")
            conn.close()
            return
        
        print(f"\n📋 Tablas en la base de datos ({len(tablas)}):")
        for tabla in tablas:
            cursor.execute(f"SELECT COUNT(*) FROM {tabla[0]}")
            print(f"   • {tabla[0]}: {cursor.fetchone()[0]} registros")
        
        conn.close()
        
        print("\n" + "=" * 70)
        print("✅ VERIFICACIÓN COMPLETADA")
        print("=" * 70)
        
    except Exception as e:
        print(f"\n❌ Error: {e}")
        sys.exit(1)


def mostrar_ayuda() -> None:
    print("""
VOXMi ABM - Inicialización de Base de Datos
============================================

Uso:
    python init_db.py               Crear nueva base de datos
    python init_db.py --force       Forzar recreación
    python init_db.py --check       Verificar integridad
    python init_db.py --help        Mostrar ayuda
""")


if __name__ == "__main__":
    if "--help" in sys.argv or "-h" in sys.argv:
        mostrar_ayuda()
        sys.exit(0)
    if "--check" in sys.argv:
        verificar_bd()
        sys.exit(0)
    force = "--force" in sys.argv
    inicializar_bd(force=force)