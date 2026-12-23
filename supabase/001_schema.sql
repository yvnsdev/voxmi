-- VoxMi: esquema inicial PostgreSQL para Supabase (PostgreSQL 15+).

-- Ejecutar en SQL Editor. Incluye cat?logos, sin usuarios ni datos demo.

BEGIN;

CREATE TABLE IF NOT EXISTS organizacion (
        id TEXT PRIMARY KEY,
        rut TEXT UNIQUE NOT NULL,
        razon_social TEXT NOT NULL,
        rubro TEXT NOT NULL,
        dotacion_referencia INTEGER,
        entrega_licencias_sm INTEGER DEFAULT 0,
        created_at TEXT NOT NULL,
        updated_at TEXT NOT NULL
    );

CREATE TABLE IF NOT EXISTS referencia_sector (
        id TEXT PRIMARY KEY,
        nombre TEXT NOT NULL,
        descripcion TEXT,
        created_at TEXT DEFAULT (CURRENT_TIMESTAMP::text)
    );

CREATE TABLE IF NOT EXISTS referencia_perfil (
        id TEXT PRIMARY KEY,
        nombre TEXT NOT NULL,
        descripcion TEXT,
        ct DOUBLE PRECISION NOT NULL,
        em DOUBLE PRECISION NOT NULL,
        dp DOUBLE PRECISION NOT NULL,
        rc DOUBLE PRECISION NOT NULL,
        cr DOUBLE PRECISION NOT NULL,
        ql DOUBLE PRECISION NOT NULL,
        cm DOUBLE PRECISION NOT NULL,
        it DOUBLE PRECISION NOT NULL,
        tv DOUBLE PRECISION NOT NULL,
        cj DOUBLE PRECISION NOT NULL,
        vu DOUBLE PRECISION NOT NULL,
        va DOUBLE PRECISION NOT NULL,
        created_at TEXT DEFAULT (CURRENT_TIMESTAMP::text)
    );

CREATE TABLE IF NOT EXISTS parametros_siniestralidad (
        id TEXT PRIMARY KEY,
        sector_id TEXT,
        beta DOUBLE PRECISION NOT NULL,
        referencia_p90 DOUBLE PRECISION,
        vigencia_desde TEXT,
        vigencia_hasta TEXT,
        fuente TEXT,
        created_at TEXT
    );

CREATE TABLE IF NOT EXISTS banco_preguntas (
        id TEXT PRIMARY KEY,
        codigo TEXT UNIQUE NOT NULL,
        dimension TEXT NOT NULL,
        tipo_dimension TEXT NOT NULL,
        pregunta TEXT NOT NULL,
        protector INTEGER DEFAULT 0,
        escala INTEGER DEFAULT 4,
        activo INTEGER DEFAULT 1,
        created_at TEXT DEFAULT (CURRENT_TIMESTAMP::text)
    );

CREATE TABLE IF NOT EXISTS rol (
        id TEXT PRIMARY KEY,
        nombre TEXT NOT NULL,
        nivel INTEGER NOT NULL,
        descripcion TEXT,
        created_at TEXT DEFAULT (CURRENT_TIMESTAMP::text)
    );

CREATE TABLE IF NOT EXISTS oal (
        id TEXT PRIMARY KEY,
        nombre TEXT NOT NULL,
        rut TEXT UNIQUE NOT NULL,
        tipo TEXT NOT NULL,
        region TEXT,
        created_at TEXT NOT NULL
    );

CREATE TABLE IF NOT EXISTS tipo_alerta (
        id TEXT PRIMARY KEY,
        nombre TEXT NOT NULL,
        grupo TEXT NOT NULL,
        nivel TEXT NOT NULL,
        descripcion TEXT,
        accion_requerida TEXT,
        responsable TEXT,
        plazo_respuesta_horas INTEGER,
        activo INTEGER DEFAULT 1,
        created_at TEXT DEFAULT (CURRENT_TIMESTAMP::text)
    );

CREATE TABLE IF NOT EXISTS centro_costo (
        id TEXT PRIMARY KEY,
        organizacion_id TEXT NOT NULL,
        codigo TEXT NOT NULL,
        nombre TEXT NOT NULL,
        perfil_puesto TEXT NOT NULL,
        carga_base DOUBLE PRECISION NOT NULL,
        dotacion INTEGER NOT NULL,
        created_at TEXT NOT NULL,
        updated_at TEXT NOT NULL,
        FOREIGN KEY (organizacion_id) REFERENCES organizacion(id) ON DELETE CASCADE,
        UNIQUE(organizacion_id, codigo)
    );

CREATE TABLE IF NOT EXISTS calibracion (
        id TEXT PRIMARY KEY,
        organizacion_id TEXT NOT NULL,
        fecha_calibracion TEXT NOT NULL,
        p_base DOUBLE PRECISION NOT NULL,
        alpha0 DOUBLE PRECISION NOT NULL,
        nivel_confiabilidad TEXT NOT NULL,
        peso_w DOUBLE PRECISION NOT NULL,
        persona_meses INTEGER NOT NULL,
        licencias_ajustadas INTEGER,
        p_obs DOUBLE PRECISION NOT NULL,
        fuente_p_obs TEXT,
        proxy_utilizado DOUBLE PRECISION NOT NULL,
        fuente_proxy TEXT,
        created_at TEXT NOT NULL,
        FOREIGN KEY (organizacion_id) REFERENCES organizacion(id) ON DELETE CASCADE
    );

CREATE TABLE IF NOT EXISTS referencia_proxy_sectorial (
        sector_id TEXT NOT NULL,
        año INTEGER NOT NULL,
        p_base_mensual DOUBLE PRECISION NOT NULL,
        multiplicidad DOUBLE PRECISION DEFAULT 2.0,
        confianza TEXT DEFAULT 'media',
        fuente TEXT,
        created_at TEXT DEFAULT (CURRENT_TIMESTAMP::text),
        PRIMARY KEY (sector_id, año),
        FOREIGN KEY (sector_id) REFERENCES referencia_sector(id)
    );

CREATE TABLE IF NOT EXISTS referencia_benchmark (
        sector_id TEXT,
        año INTEGER NOT NULL,
        iep_p70 DOUBLE PRECISION NOT NULL,
        iep_p85 DOUBLE PRECISION NOT NULL,
        igr_p70 DOUBLE PRECISION,
        igr_p85 DOUBLE PRECISION,
        fuente TEXT,
        created_at TEXT DEFAULT (CURRENT_TIMESTAMP::text),
        UNIQUE NULLS NOT DISTINCT (sector_id, año),
        FOREIGN KEY (sector_id) REFERENCES referencia_sector(id)
    );

CREATE TABLE IF NOT EXISTS referencia_distribucion_perfiles (
        sector_id TEXT NOT NULL,
        perfil_id TEXT NOT NULL,
        porcentaje DOUBLE PRECISION NOT NULL,
        carga_base_default DOUBLE PRECISION DEFAULT 0.5,
        PRIMARY KEY (sector_id, perfil_id),
        FOREIGN KEY (sector_id) REFERENCES referencia_sector(id),
        FOREIGN KEY (perfil_id) REFERENCES referencia_perfil(id)
    );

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
    );

CREATE TABLE IF NOT EXISTS datos_siniestralidad_empresa (
        id TEXT PRIMARY KEY,
        organizacion_id TEXT NOT NULL,
        periodo TEXT NOT NULL,
        tasa_siniestralidad DOUBLE PRECISION NOT NULL,
        dias_perdidos INTEGER,
        n_accidentes INTEGER,
        n_ep INTEGER,
        n_denuncias INTEGER,
        masa_salarial_mensual INTEGER,
        created_at TEXT NOT NULL,
        FOREIGN KEY (organizacion_id) REFERENCES organizacion(id)
    );

CREATE TABLE IF NOT EXISTS datos_economicos_organizacion (
        id TEXT PRIMARY KEY,
        organizacion_id TEXT NOT NULL,
        masa_salarial_anual INTEGER,
        salario_promedio_mensual INTEGER,
        fecha_actualizacion TEXT NOT NULL,
        fuente TEXT,
        created_at TEXT NOT NULL,
        FOREIGN KEY (organizacion_id) REFERENCES organizacion(id) ON DELETE CASCADE
    );

CREATE TABLE IF NOT EXISTS comite_aplicacion (
        id TEXT PRIMARY KEY,
        organizacion_id TEXT NOT NULL,
        centro_trabajo TEXT,
        estado TEXT DEFAULT 'no_constituido',
        fecha_constitucion TEXT,
        fecha_inicio_operaciones TEXT,
        fecha_termino TEXT,
        acta_constitucion_firmada INTEGER DEFAULT 0,
        acta_constitucion_archivo TEXT,
        vigencia_desde TEXT,
        vigencia_hasta TEXT,
        n_miembros_employer INTEGER DEFAULT 0,
        n_miembros_trabajadores INTEGER DEFAULT 0,
        es_paritario INTEGER DEFAULT 0,
        created_at TEXT NOT NULL,
        updated_at TEXT NOT NULL,
        FOREIGN KEY (organizacion_id) REFERENCES organizacion(id)
    );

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
    );

CREATE TABLE IF NOT EXISTS config_micropulso (
        id TEXT PRIMARY KEY,
        organizacion_id TEXT NOT NULL,
        frecuencia TEXT DEFAULT 'mensual',
        dia_envio INTEGER DEFAULT 1,
        hora_envio TEXT DEFAULT '09:00',
        dimensiones_priorizadas TEXT,
        activo INTEGER DEFAULT 1,
        created_at TEXT NOT NULL,
        updated_at TEXT NOT NULL,
        FOREIGN KEY (organizacion_id) REFERENCES organizacion(id)
    );

CREATE TABLE IF NOT EXISTS micropulso_agregado (
        id TEXT PRIMARY KEY,
        organizacion_id TEXT NOT NULL,
        centro_costo_id TEXT NOT NULL,
        mes INTEGER NOT NULL,
        año INTEGER NOT NULL,
        dimension TEXT NOT NULL,
        promedio DOUBLE PRECISION,
        n_respuestas INTEGER,
        created_at TEXT NOT NULL,
        FOREIGN KEY (organizacion_id) REFERENCES organizacion(id)
    );

CREATE TABLE IF NOT EXISTS usuario (
        id TEXT PRIMARY KEY,
        email TEXT UNIQUE NOT NULL,
        nombre TEXT NOT NULL,
        password_hash TEXT NOT NULL,
        rol_id TEXT NOT NULL,
        organizacion_id TEXT,
        oal_id TEXT,
        activo INTEGER DEFAULT 1,
        refresh_token TEXT,
        created_at TEXT NOT NULL,
        updated_at TEXT NOT NULL,
        FOREIGN KEY (rol_id) REFERENCES rol(id)
    );

CREATE TABLE IF NOT EXISTS oal_afiliada (
        id TEXT PRIMARY KEY,
        oal_id TEXT NOT NULL,
        organizacion_id TEXT NOT NULL,
        fecha_afiliacion TEXT NOT NULL,
        estado TEXT DEFAULT 'activa',
        created_at TEXT NOT NULL,
        FOREIGN KEY (oal_id) REFERENCES oal(id),
        FOREIGN KEY (organizacion_id) REFERENCES organizacion(id)
    );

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
        created_at TEXT DEFAULT (CURRENT_TIMESTAMP::text),
        FOREIGN KEY (organizacion_id) REFERENCES organizacion(id),
        FOREIGN KEY (tipo_alerta_id) REFERENCES tipo_alerta(id)
    );

CREATE TABLE IF NOT EXISTS simulacion (
        id TEXT PRIMARY KEY,
        calibracion_id TEXT NOT NULL,
        organizacion_id TEXT NOT NULL,
        seed INTEGER NOT NULL,
        meses_simulados INTEGER NOT NULL,
        fecha_ejecucion TEXT NOT NULL,
        baseline_iep_max DOUBLE PRECISION NOT NULL,
        baseline_meses INTEGER DEFAULT 3,
        eventos_totales INTEGER DEFAULT 0,
        iep_promedio_final DOUBLE PRECISION,
        igr_promedio_final DOUBLE PRECISION,
        estado_final TEXT,
        tag TEXT DEFAULT NULL,
        created_at TEXT NOT NULL,
        FOREIGN KEY (calibracion_id) REFERENCES calibracion(id),
        FOREIGN KEY (organizacion_id) REFERENCES organizacion(id) ON DELETE CASCADE
    );

CREATE TABLE IF NOT EXISTS ceal_sm_dimension_normativo (
        id TEXT PRIMARY KEY,
        aplicacion_id TEXT NOT NULL,
        dimension TEXT NOT NULL,
        pct_riesgo_bajo DOUBLE PRECISION,
        pct_riesgo_medio DOUBLE PRECISION,
        pct_riesgo_alto DOUBLE PRECISION,
        puntaje_asignado INTEGER,
        pregunta_top_codigo TEXT,
        pregunta_top_puntaje INTEGER,
        created_at TEXT NOT NULL,
        FOREIGN KEY (aplicacion_id) REFERENCES ceal_sm_aplicacion(id) ON DELETE CASCADE,
        UNIQUE(aplicacion_id, dimension)
    );

CREATE TABLE IF NOT EXISTS ceal_sm_factor_protector (
        id TEXT PRIMARY KEY,
        aplicacion_id TEXT NOT NULL,
        dimension TEXT NOT NULL,
        porcentaje_riesgo_bajo DOUBLE PRECISION,
        created_at TEXT NOT NULL,
        FOREIGN KEY (aplicacion_id) REFERENCES ceal_sm_aplicacion(id) ON DELETE CASCADE
    );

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
    );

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
    );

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
    );

CREATE TABLE IF NOT EXISTS acta_comite (
        id TEXT PRIMARY KEY,
        comite_id TEXT NOT NULL,
        tipo TEXT NOT NULL,
        numero_acta INTEGER NOT NULL,
        fecha_reunion TEXT NOT NULL,
        asistentes TEXT,
        quorum_alcanzado INTEGER DEFAULT 1,
        temas_tratados TEXT,
        acuerdos TEXT,
        proxima_reunion TEXT,
        acta_firmada INTEGER DEFAULT 0,
        acta_archivo TEXT,
        created_at TEXT NOT NULL,
        FOREIGN KEY (comite_id) REFERENCES comite_aplicacion(id)
    );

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
    );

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
    );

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
        mejora_porcentaje DOUBLE PRECISION,
        egreso_programa INTEGER DEFAULT 0,
        certificado_egreso TEXT,
        created_at TEXT NOT NULL,
        updated_at TEXT NOT NULL,
        FOREIGN KEY (organizacion_id) REFERENCES organizacion(id),
        FOREIGN KEY (aplicacion_ceal_id) REFERENCES ceal_sm_aplicacion(id),
        FOREIGN KEY (comite_id) REFERENCES comite_aplicacion(id)
    );

CREATE TABLE IF NOT EXISTS trabajador (
        id TEXT PRIMARY KEY,
        organizacion_id TEXT NOT NULL,
        centro_costo_id TEXT NOT NULL,
        email TEXT NOT NULL,
        hash_id TEXT UNIQUE NOT NULL,
        activo INTEGER DEFAULT 1,
        created_at TEXT NOT NULL,
        updated_at TEXT NOT NULL,
        FOREIGN KEY (organizacion_id) REFERENCES organizacion(id),
        FOREIGN KEY (centro_costo_id) REFERENCES centro_costo(id)
    );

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
    );

CREATE TABLE IF NOT EXISTS evolucion_mensual (
        id TEXT PRIMARY KEY,
        simulacion_id TEXT NOT NULL,
        centro_costo_id TEXT,
        mes INTEGER NOT NULL,
        iep_promedio DOUBLE PRECISION NOT NULL,
        iep_max DOUBLE PRECISION NOT NULL,
        iep_min DOUBLE PRECISION NOT NULL,
        iep_desviacion DOUBLE PRECISION,
        igr_promedio DOUBLE PRECISION NOT NULL,
        irc_promedio DOUBLE PRECISION NOT NULL,
        ira_promedio DOUBLE PRECISION NOT NULL,
        proporcion_riesgo DOUBLE PRECISION,
        proporcion_riesgo_critico DOUBLE PRECISION,
        eventos_mes INTEGER DEFAULT 0,
        delta_iep DOUBLE PRECISION,
        tipo_presion TEXT,
        estado TEXT,
        alerta_amarilla INTEGER DEFAULT 0,
        alerta_roja INTEGER DEFAULT 0,
        alerta_delta_iep TEXT DEFAULT 'NINGUNA',
        created_at TEXT NOT NULL,
        FOREIGN KEY (simulacion_id) REFERENCES simulacion(id) ON DELETE CASCADE
    );

CREATE TABLE IF NOT EXISTS grupo_discusion_participante (
        id TEXT PRIMARY KEY,
        grupo_id TEXT NOT NULL,
        tipo TEXT NOT NULL,
        created_at TEXT NOT NULL,
        FOREIGN KEY (grupo_id) REFERENCES grupo_discusion(id)
    );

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
    );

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
    );

CREATE TABLE IF NOT EXISTS prediction_abm (
        id TEXT PRIMARY KEY,
        organizacion_id TEXT NOT NULL,
        simulacion_id TEXT NOT NULL,
        mes INTEGER NOT NULL,
        estado_predicho TEXT,
        iep_predicho DOUBLE PRECISION,
        igr_predicho DOUBLE PRECISION,
        fecha_prediccion TEXT NOT NULL,
        fecha_validacion TEXT,
        estado_real TEXT,
        auc_validacion DOUBLE PRECISION,
        FOREIGN KEY (organizacion_id) REFERENCES organizacion(id),
        FOREIGN KEY (simulacion_id) REFERENCES simulacion(id)
    );

CREATE TABLE IF NOT EXISTS link_micropulso (
        id TEXT PRIMARY KEY,
        programacion_id TEXT NOT NULL,
        trabajador_hash TEXT NOT NULL,
        token TEXT UNIQUE NOT NULL,
        fecha_vencimiento TEXT NOT NULL,
        usado INTEGER DEFAULT 0,
        created_at TEXT NOT NULL,
        FOREIGN KEY (programacion_id) REFERENCES programacion_micropulso(id)
    );

CREATE TABLE IF NOT EXISTS respuesta_micropulso (
        id TEXT PRIMARY KEY,
        programacion_id TEXT NOT NULL,
        trabajador_id TEXT,
        centro_costo_id TEXT NOT NULL,
        respuestas TEXT NOT NULL,
        fecha_respuesta TEXT NOT NULL,
        created_at TEXT NOT NULL,
        FOREIGN KEY (programacion_id) REFERENCES programacion_micropulso(id)
    );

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
    );

CREATE TABLE IF NOT EXISTS agente_estado_simulacion (
    id TEXT PRIMARY KEY DEFAULT (replace(gen_random_uuid()::text, '-', '')),
    simulacion_id TEXT NOT NULL,
    mes INTEGER NOT NULL,
    agente_id TEXT NOT NULL,
    centro_costo_id TEXT NOT NULL,
    pos_x DOUBLE PRECISION NOT NULL,
    pos_y DOUBLE PRECISION NOT NULL,
    estado_salud_mental TEXT NOT NULL,
    created_at TEXT NOT NULL,
    FOREIGN KEY (simulacion_id) REFERENCES simulacion (id),
    FOREIGN KEY (centro_costo_id) REFERENCES centro_costo (id)
);

CREATE TABLE IF NOT EXISTS plan_mejoramiento (
    id TEXT PRIMARY KEY DEFAULT (replace(gen_random_uuid()::text, '-', '')),
    
    
    organizacion_id TEXT NOT NULL,
    centro_trabajo_id TEXT,  
    ciclo_vigilancia_id TEXT NOT NULL,  
    nombre TEXT NOT NULL,
    descripcion TEXT,
    
    
    politica_vinculo TEXT,  
    cda_integrantes TEXT,  
    
    
    diagnostico_resumen TEXT,
    fecha_diagnostico TEXT,
    
    
    analisis_cualitativo TEXT,  
    origen_riesgo TEXT,  
    
    
    factores_protectores TEXT,  
    
    
    estado TEXT DEFAULT 'borrador' CHECK (estado IN (
        'borrador',                 
        'en_revision_cda',          
        'pendiente_otf',            
        'otf_aprobado',             
        'pendiente_resolucion',     
        'aprobado',                 
        'en_curso',                 
        'completado',               
        'cancelado'                 
    )),
    
    
    cda_aprobacion_fecha TEXT,
    cda_aprobacion_acta_url TEXT,   
    cda_aprobacion_listado_url TEXT, 
    
    otf_aprobacion_fecha TEXT,
    otf_numero TEXT,                
    otf_resolucion_url TEXT,        
    
    resolucion_exenta_numero TEXT,
    resolucion_exenta_fecha TEXT,
    resolucion_exenta_archivo_url TEXT,  
    
    
    fecha_inicio TEXT,
    fecha_fin_esperada TEXT,        
    fecha_fin_real TEXT,
    
    
    plan_difusion TEXT,             
    fecha_difusion TEXT,
    
    
    created_at TEXT DEFAULT (CURRENT_TIMESTAMP::text),
    updated_at TEXT DEFAULT (CURRENT_TIMESTAMP::text),
    created_by TEXT,                
    updated_by TEXT,                
    
    FOREIGN KEY (organizacion_id) REFERENCES organizacion(id) ON DELETE CASCADE,
    FOREIGN KEY (centro_trabajo_id) REFERENCES centro_costo(id) ON DELETE SET NULL,
    FOREIGN KEY (ciclo_vigilancia_id) REFERENCES ciclo_vigilancia(id) ON DELETE CASCADE,
    FOREIGN KEY (created_by) REFERENCES usuario(id) ON DELETE SET NULL,
    FOREIGN KEY (updated_by) REFERENCES usuario(id) ON DELETE SET NULL
);

CREATE TABLE IF NOT EXISTS plan_dimension_riesgo (
    id TEXT PRIMARY KEY DEFAULT (replace(gen_random_uuid()::text, '-', '')),
    plan_id TEXT NOT NULL,
    
    
    dimension TEXT NOT NULL,  
    dimension_nombre TEXT,    
    
    
    pct_riesgo_bajo DOUBLE PRECISION DEFAULT 0,
    pct_riesgo_medio DOUBLE PRECISION DEFAULT 0,
    pct_riesgo_alto DOUBLE PRECISION DEFAULT 0,
    pct_riesgo_no_optimo DOUBLE PRECISION DEFAULT 0,  
    
    
    preguntas_criticas TEXT,  
    
    
    clasificacion TEXT CHECK (clasificacion IN ('verde', 'amarillo', 'rojo')),
    
    created_at TEXT DEFAULT (CURRENT_TIMESTAMP::text),
    
    FOREIGN KEY (plan_id) REFERENCES plan_mejoramiento(id) ON DELETE CASCADE
);

CREATE TABLE IF NOT EXISTS plan_grupo_discusion (
    id TEXT PRIMARY KEY DEFAULT (replace(gen_random_uuid()::text, '-', '')),
    plan_id TEXT NOT NULL,
    
    fecha TEXT NOT NULL,
    participantes TEXT,  
    tema TEXT,
    hallazgos TEXT,      
    conclusiones TEXT,
    acta_url TEXT,       
    
    created_at TEXT DEFAULT (CURRENT_TIMESTAMP::text),
    
    FOREIGN KEY (plan_id) REFERENCES plan_mejoramiento(id) ON DELETE CASCADE
);

CREATE TABLE IF NOT EXISTS plan_difusion (
    id TEXT PRIMARY KEY DEFAULT (replace(gen_random_uuid()::text, '-', '')),
    plan_id TEXT NOT NULL,
    
    fecha TEXT NOT NULL,
    medio TEXT,  
    audiencia TEXT,  
    contenido TEXT,
    evidencia_url TEXT,  
    
    created_at TEXT DEFAULT (CURRENT_TIMESTAMP::text),
    
    FOREIGN KEY (plan_id) REFERENCES plan_mejoramiento(id) ON DELETE CASCADE
);

CREATE TABLE IF NOT EXISTS plan_simulaciones (
    id TEXT PRIMARY KEY DEFAULT (replace(gen_random_uuid()::text, '-', '')),
    plan_id TEXT NOT NULL,
    
    escenario TEXT NOT NULL CHECK (escenario IN ('sin_plan', 'con_plan')),
    parametros TEXT,  
    resultados TEXT,  
    
    created_at TEXT DEFAULT (CURRENT_TIMESTAMP::text),
    
    FOREIGN KEY (plan_id) REFERENCES plan_mejoramiento(id) ON DELETE CASCADE
);

CREATE TABLE IF NOT EXISTS plan_medidas (
    id TEXT PRIMARY KEY DEFAULT (replace(gen_random_uuid()::text, '-', '')),
    plan_id TEXT NOT NULL,
    
    
    dimension_riesgo_id TEXT,  
    dimension TEXT NOT NULL,   
    
    
    tipo_medida TEXT NOT NULL CHECK (tipo_medida IN ('correctiva', 'preventiva')),
    jerarquia TEXT NOT NULL CHECK (jerarquia IN ('primaria', 'secundaria', 'terciaria')),
    es_prescripcion_oal INTEGER DEFAULT 0,  
    
    
    descripcion TEXT NOT NULL,
    como_ejecutar TEXT,  
    
    
    origen_riesgo TEXT CHECK (origen_riesgo IN ('organizacion', 'liderazgo', 'procesos', 'herramientas', 'otros')),
    
    
    plazo_tipo TEXT NOT NULL CHECK (plazo_tipo IN ('mediano', 'largo')),
    plazo_dias INTEGER DEFAULT 270,  
    fecha_inicio TEXT,
    fecha_fin_esperada TEXT,
    fecha_fin_real TEXT,
    
    
    responsable_ejecucion_id TEXT,  
    responsable_monitoreo_id TEXT,  
    responsable_ejecucion_nombre TEXT,  
    responsable_monitoreo_nombre TEXT,  
    
    
    estado TEXT DEFAULT 'pendiente' CHECK (estado IN (
        'pendiente',
        'en_curso',
        'completado',
        'bloqueado',
        'cancelado'
    )),
    progreso DOUBLE PRECISION DEFAULT 0.0,  
    
    
    impacto_esperado DOUBLE PRECISION,  
    
    
    evidencia_url TEXT,  
    
    
    created_at TEXT DEFAULT (CURRENT_TIMESTAMP::text),
    updated_at TEXT DEFAULT (CURRENT_TIMESTAMP::text),
    created_by TEXT,
    updated_by TEXT,
    
    FOREIGN KEY (plan_id) REFERENCES plan_mejoramiento(id) ON DELETE CASCADE,
    FOREIGN KEY (dimension_riesgo_id) REFERENCES plan_dimension_riesgo(id) ON DELETE SET NULL,
    FOREIGN KEY (responsable_ejecucion_id) REFERENCES usuario(id) ON DELETE SET NULL,
    FOREIGN KEY (responsable_monitoreo_id) REFERENCES usuario(id) ON DELETE SET NULL,
    FOREIGN KEY (created_by) REFERENCES usuario(id) ON DELETE SET NULL,
    FOREIGN KEY (updated_by) REFERENCES usuario(id) ON DELETE SET NULL
);

CREATE TABLE IF NOT EXISTS plan_actividades (
    id TEXT PRIMARY KEY DEFAULT (replace(gen_random_uuid()::text, '-', '')),
    plan_id TEXT NOT NULL,
    medida_id TEXT,  
    
    descripcion TEXT NOT NULL,
    fecha_programada TEXT,
    fecha_realizada TEXT,
    estado TEXT DEFAULT 'pendiente' CHECK (estado IN ('pendiente', 'realizada', 'cancelada')),
    observaciones TEXT,
    
    created_at TEXT DEFAULT (CURRENT_TIMESTAMP::text),
    
    FOREIGN KEY (plan_id) REFERENCES plan_mejoramiento(id) ON DELETE CASCADE,
    FOREIGN KEY (medida_id) REFERENCES plan_medidas(id) ON DELETE CASCADE
);

CREATE INDEX IF NOT EXISTS idx_simulacion_organizacion ON simulacion(organizacion_id, fecha_ejecucion DESC);

CREATE INDEX IF NOT EXISTS idx_evolucion_simulacion ON evolucion_mensual(simulacion_id, mes);

CREATE INDEX IF NOT EXISTS idx_calibracion_organizacion ON calibracion(organizacion_id, fecha_calibracion DESC);

CREATE INDEX IF NOT EXISTS idx_evolucion_estado ON evolucion_mensual(estado, mes);

CREATE INDEX IF NOT EXISTS idx_centro_costo_org ON centro_costo(organizacion_id);

CREATE INDEX IF NOT EXISTS idx_ceal_aplicacion_org ON ceal_sm_aplicacion(organizacion_id, fecha_aplicacion DESC);

CREATE INDEX IF NOT EXISTS idx_ceal_dimension_aplicacion ON ceal_sm_dimension_normativo(aplicacion_id);

CREATE INDEX IF NOT EXISTS idx_ceal_unidad_aplicacion ON ceal_sm_unidad_normativo(aplicacion_id, tipo_unidad);

CREATE INDEX IF NOT EXISTS idx_ceal_respuesta_aplicacion ON ceal_sm_respuesta(aplicacion_id);

CREATE INDEX IF NOT EXISTS idx_siniestralidad_empresa ON datos_siniestralidad_empresa(organizacion_id, periodo);

CREATE INDEX IF NOT EXISTS idx_usuario_organizacion ON usuario(organizacion_id);

CREATE INDEX IF NOT EXISTS idx_oal_afiliada ON oal_afiliada(oal_id, organizacion_id);

CREATE INDEX IF NOT EXISTS idx_economicos_org ON datos_economicos_organizacion(organizacion_id);

CREATE INDEX IF NOT EXISTS idx_comite_org ON comite_aplicacion(organizacion_id);

CREATE INDEX IF NOT EXISTS idx_acta_comite ON acta_comite(comite_id);

CREATE INDEX IF NOT EXISTS idx_medida_org ON medida_intervencion(organizacion_id);

CREATE INDEX IF NOT EXISTS idx_medida_estado ON medida_intervencion(estado);

CREATE INDEX IF NOT EXISTS idx_ciclo_org ON ciclo_vigilancia(organizacion_id, numero_ciclo);

CREATE INDEX IF NOT EXISTS idx_hito_org ON hito_normativo(organizacion_id, fecha_requerida);

CREATE INDEX IF NOT EXISTS idx_config_micropulso_org ON config_micropulso(organizacion_id);

CREATE INDEX IF NOT EXISTS idx_programacion_config ON programacion_micropulso(config_id);

CREATE INDEX IF NOT EXISTS idx_respuesta_programacion ON respuesta_micropulso(programacion_id);

CREATE INDEX IF NOT EXISTS idx_agregado_org ON micropulso_agregado(organizacion_id, centro_costo_id, año, mes);

CREATE INDEX IF NOT EXISTS idx_trabajador_org ON trabajador(organizacion_id);

CREATE INDEX IF NOT EXISTS idx_trabajador_centro ON trabajador(centro_costo_id);

CREATE INDEX IF NOT EXISTS idx_link_token ON link_micropulso(token);

CREATE INDEX IF NOT EXISTS idx_link_programacion ON link_micropulso(programacion_id);

CREATE INDEX IF NOT EXISTS idx_observacion_medida ON observacion_comite(medida_id);

CREATE INDEX IF NOT EXISTS idx_observacion_org_estado ON observacion_comite(organizacion_id, estado);

CREATE INDEX IF NOT EXISTS idx_agente_estado_simulacion_sim_mes ON agente_estado_simulacion (simulacion_id, mes);

CREATE INDEX IF NOT EXISTS idx_agente_estado_simulacion_agente_id ON agente_estado_simulacion (agente_id);

CREATE INDEX IF NOT EXISTS idx_plan_mejoramiento_org ON plan_mejoramiento(organizacion_id);

CREATE INDEX IF NOT EXISTS idx_plan_mejoramiento_estado ON plan_mejoramiento(estado);

CREATE INDEX IF NOT EXISTS idx_plan_mejoramiento_ciclo ON plan_mejoramiento(ciclo_vigilancia_id);

CREATE INDEX IF NOT EXISTS idx_plan_mejoramiento_created ON plan_mejoramiento(created_at);

CREATE INDEX IF NOT EXISTS idx_plan_dimension_plan ON plan_dimension_riesgo(plan_id);

CREATE INDEX IF NOT EXISTS idx_plan_dimension_dim ON plan_dimension_riesgo(dimension);

CREATE INDEX IF NOT EXISTS idx_plan_medidas_plan ON plan_medidas(plan_id);

CREATE INDEX IF NOT EXISTS idx_plan_medidas_estado ON plan_medidas(estado);

CREATE INDEX IF NOT EXISTS idx_plan_medidas_dimension ON plan_medidas(dimension);

CREATE INDEX IF NOT EXISTS idx_plan_medidas_responsable ON plan_medidas(responsable_ejecucion_id);

CREATE INDEX IF NOT EXISTS idx_plan_grupo_plan ON plan_grupo_discusion(plan_id);

CREATE INDEX IF NOT EXISTS idx_plan_difusion_plan ON plan_difusion(plan_id);

CREATE INDEX IF NOT EXISTS idx_plan_simulaciones_plan ON plan_simulaciones(plan_id);

CREATE INDEX IF NOT EXISTS idx_plan_actividades_plan ON plan_actividades(plan_id);

INSERT INTO referencia_sector (id, nombre, descripcion) VALUES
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
    ('default', 'Default', 'Sector por defecto cuando no hay distribución específica') ON CONFLICT DO NOTHING;

INSERT INTO referencia_proxy_sectorial (sector_id, año, p_base_mensual, multiplicidad, confianza, fuente) VALUES
    ('educacion', 2022, 0.012618, 2.0, 'alta', 'SUSESO 2015-2022 (validado TRL3)'),
    ('salud', 2022, 0.014500, 2.2, 'media', 'SUSESO 2015-2022 (pendiente validación)'),
    ('administracion_pub', 2022, 0.014000, 2.1, 'media', 'SUSESO 2015-2022 (pendiente validación)'),
    ('servicios', 2022, 0.011000, 2.0, 'media', 'Estimado SUSESO'),
    ('comercio', 2022, 0.011000, 2.0, 'media', 'Estimado SUSESO'),
    ('mineria', 2022, 0.011000, 1.8, 'baja', 'Estimado SUSESO'),
    ('industria', 2022, 0.008500, 2.0, 'media', 'Estimado SUSESO'),
    ('construccion', 2022, 0.012000, 2.0, 'baja', 'Estimado SUSESO'),
    ('transporte', 2022, 0.010000, 2.0, 'baja', 'Estimado SUSESO'),
    ('otros', 2022, 0.010000, 2.0, 'baja', 'Default conservador') ON CONFLICT DO NOTHING;

INSERT INTO referencia_perfil (id, nombre, descripcion, ct, em, dp, rc, cr, ql, cm, it, tv, cj, vu, va) VALUES
    ('oficina', 'Oficina', 'Trabajo administrativo en oficina', 2.10, 2.20, 2.50, 2.80, 2.00, 2.60, 2.70, 2.30, 2.50, 2.70, 2.10, 1.20),
    ('terreno', 'Terreno', 'Trabajo en terreno o campo', 2.90, 2.70, 2.30, 2.30, 2.30, 2.50, 2.40, 2.50, 2.40, 2.40, 2.80, 1.40),
    ('callcenter', 'Call Center', 'Atención telefónica masiva', 3.20, 3.10, 2.20, 2.20, 2.50, 2.30, 2.30, 2.40, 2.20, 2.20, 2.70, 1.50),
    ('comercial', 'Comercial', 'Ventas y atención comercial', 3.10, 2.90, 2.40, 2.40, 2.40, 2.40, 2.50, 2.40, 2.30, 2.30, 2.60, 1.30),
    ('bodega', 'Bodega', 'Trabajo en bodega y logística', 2.80, 2.40, 2.30, 2.50, 2.20, 2.40, 2.60, 2.30, 2.60, 2.50, 2.50, 1.20),
    ('tecnico', 'Técnico', 'Trabajo técnico especializado', 2.70, 2.50, 2.40, 2.60, 2.10, 2.50, 2.50, 2.40, 2.50, 2.60, 2.40, 1.20),
    ('atencion', 'Atención al Público', 'Atención directa a clientes', 2.50, 2.60, 2.40, 2.70, 2.20, 2.60, 2.60, 2.40, 2.40, 2.70, 2.30, 1.30) ON CONFLICT DO NOTHING;

INSERT INTO referencia_distribucion_perfiles (sector_id, perfil_id, porcentaje, carga_base_default) VALUES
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
    ('default', 'terreno', 50, 0.70) ON CONFLICT DO NOTHING;

INSERT INTO referencia_benchmark (sector_id, año, iep_p70, iep_p85, fuente) VALUES
    (NULL, 2023, 2.371, 2.615, 'CEAL-SM 2023, N=768.505'),
    ('educacion', 2023, 2.371, 2.615, 'CEAL-SM 2023'),
    ('salud', 2023, 2.371, 2.615, 'CEAL-SM 2023'),
    ('servicios', 2023, 2.371, 2.615, 'CEAL-SM 2023'),
    ('comercio', 2023, 2.371, 2.615, 'CEAL-SM 2023') ON CONFLICT DO NOTHING;

INSERT INTO parametros_siniestralidad (id, sector_id, beta, referencia_p90, fuente) VALUES
    ('default_global', NULL, 0.85, 0.05, 'Estimación inicial - requiere calibración') ON CONFLICT DO NOTHING;

INSERT INTO rol (id, nombre, nivel, descripcion) VALUES
    ('rol_oal', 'super_admin_oal', 100, 'Administrador de Mutual'),
    ('rol_admin_empresa', 'admin_empresa', 50, 'Administrador de empresa'),
    ('rol_comite', 'comite_aplicacion', 20, 'Miembro del Comité de Aplicación'),
    ('rol_trabajador', 'trabajador', 10, 'Trabajador') ON CONFLICT DO NOTHING;

INSERT INTO banco_preguntas (id, codigo, dimension, tipo_dimension, pregunta, protector) VALUES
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
    ('p_cj_02', 'CJ02', 'CJ', 'mixta', 'En el último mes, ha disminuido mi confianza en que la organización actúa con integridad.', 0) ON CONFLICT DO NOTHING;

INSERT INTO tipo_alerta (id, nombre, grupo, nivel, descripcion, accion_requerida, responsable, plazo_respuesta_horas) VALUES
    ('a1_r3', 'R3 - Deterioro sedimentando', 'monitoreo', 'alta', 'El IEP está sobre P70 y el IGR en rango 0.264-0.275 por 2 meses', 'Analizar causas y preparar intervención', 'Comité + Gerencia', 72),
    ('a2_r4', 'R4 - Expresión normativa', 'monitoreo', 'critica', 'IEP > P85, proporción >21.4%, IGR >0.275', 'Activar protocolo y notificar OAL', 'Gerencia + OAL', 24),
    ('a3_prescripcion', 'Prescripción pendiente', 'gestion', 'alta', 'Riesgo alto + >15 días sin prescripción', 'Prescribir medidas correctivas', 'OAL', 120),
    ('a4_verificacion', 'Verificación vencida', 'gestion', 'media', '>360 días sin verificación', 'Verificar cumplimiento', 'OAL', 360),
    ('a5_ceal_vencimiento', 'CEAL-SM próximo a vencer', 'gestion', 'baja', '<90 días para nueva aplicación', 'Programar nueva aplicación', 'Empresa', 720) ON CONFLICT DO NOTHING;

ALTER TABLE public.organizacion ENABLE ROW LEVEL SECURITY;

ALTER TABLE public.centro_costo ENABLE ROW LEVEL SECURITY;

ALTER TABLE public.calibracion ENABLE ROW LEVEL SECURITY;

ALTER TABLE public.simulacion ENABLE ROW LEVEL SECURITY;

ALTER TABLE public.evolucion_mensual ENABLE ROW LEVEL SECURITY;

ALTER TABLE public.referencia_sector ENABLE ROW LEVEL SECURITY;

ALTER TABLE public.referencia_proxy_sectorial ENABLE ROW LEVEL SECURITY;

ALTER TABLE public.referencia_perfil ENABLE ROW LEVEL SECURITY;

ALTER TABLE public.referencia_benchmark ENABLE ROW LEVEL SECURITY;

ALTER TABLE public.referencia_distribucion_perfiles ENABLE ROW LEVEL SECURITY;

ALTER TABLE public.ceal_sm_aplicacion ENABLE ROW LEVEL SECURITY;

ALTER TABLE public.ceal_sm_dimension_normativo ENABLE ROW LEVEL SECURITY;

ALTER TABLE public.ceal_sm_factor_protector ENABLE ROW LEVEL SECURITY;

ALTER TABLE public.ceal_sm_unidad_normativo ENABLE ROW LEVEL SECURITY;

ALTER TABLE public.ceal_sm_respuesta ENABLE ROW LEVEL SECURITY;

ALTER TABLE public.parametros_siniestralidad ENABLE ROW LEVEL SECURITY;

ALTER TABLE public.datos_siniestralidad_empresa ENABLE ROW LEVEL SECURITY;

ALTER TABLE public.datos_economicos_organizacion ENABLE ROW LEVEL SECURITY;

ALTER TABLE public.comite_aplicacion ENABLE ROW LEVEL SECURITY;

ALTER TABLE public.comite_miembro ENABLE ROW LEVEL SECURITY;

ALTER TABLE public.acta_comite ENABLE ROW LEVEL SECURITY;

ALTER TABLE public.grupo_discusion ENABLE ROW LEVEL SECURITY;

ALTER TABLE public.grupo_discusion_participante ENABLE ROW LEVEL SECURITY;

ALTER TABLE public.medida_intervencion ENABLE ROW LEVEL SECURITY;

ALTER TABLE public.medida_historial ENABLE ROW LEVEL SECURITY;

ALTER TABLE public.ciclo_vigilancia ENABLE ROW LEVEL SECURITY;

ALTER TABLE public.etapa_ciclo ENABLE ROW LEVEL SECURITY;

ALTER TABLE public.hito_normativo ENABLE ROW LEVEL SECURITY;

ALTER TABLE public.prediction_abm ENABLE ROW LEVEL SECURITY;

ALTER TABLE public.banco_preguntas ENABLE ROW LEVEL SECURITY;

ALTER TABLE public.config_micropulso ENABLE ROW LEVEL SECURITY;

ALTER TABLE public.trabajador ENABLE ROW LEVEL SECURITY;

ALTER TABLE public.link_micropulso ENABLE ROW LEVEL SECURITY;

ALTER TABLE public.programacion_micropulso ENABLE ROW LEVEL SECURITY;

ALTER TABLE public.respuesta_micropulso ENABLE ROW LEVEL SECURITY;

ALTER TABLE public.micropulso_agregado ENABLE ROW LEVEL SECURITY;

ALTER TABLE public.rol ENABLE ROW LEVEL SECURITY;

ALTER TABLE public.usuario ENABLE ROW LEVEL SECURITY;

ALTER TABLE public.oal ENABLE ROW LEVEL SECURITY;

ALTER TABLE public.oal_afiliada ENABLE ROW LEVEL SECURITY;

ALTER TABLE public.tipo_alerta ENABLE ROW LEVEL SECURITY;

ALTER TABLE public.alerta ENABLE ROW LEVEL SECURITY;

ALTER TABLE public.observacion_comite ENABLE ROW LEVEL SECURITY;

ALTER TABLE public.agente_estado_simulacion ENABLE ROW LEVEL SECURITY;

ALTER TABLE public.plan_mejoramiento ENABLE ROW LEVEL SECURITY;

ALTER TABLE public.plan_dimension_riesgo ENABLE ROW LEVEL SECURITY;

ALTER TABLE public.plan_medidas ENABLE ROW LEVEL SECURITY;

ALTER TABLE public.plan_grupo_discusion ENABLE ROW LEVEL SECURITY;

ALTER TABLE public.plan_difusion ENABLE ROW LEVEL SECURITY;

ALTER TABLE public.plan_simulaciones ENABLE ROW LEVEL SECURITY;

ALTER TABLE public.plan_actividades ENABLE ROW LEVEL SECURITY;

COMMIT;

SELECT count(*) AS tablas_voxmi FROM information_schema.tables WHERE table_schema = 'public' AND table_name IN ('organizacion', 'centro_costo', 'calibracion', 'simulacion', 'evolucion_mensual', 'referencia_sector', 'referencia_proxy_sectorial', 'referencia_perfil', 'referencia_benchmark', 'referencia_distribucion_perfiles', 'ceal_sm_aplicacion', 'ceal_sm_dimension_normativo', 'ceal_sm_factor_protector', 'ceal_sm_unidad_normativo', 'ceal_sm_respuesta', 'parametros_siniestralidad', 'datos_siniestralidad_empresa', 'datos_economicos_organizacion', 'comite_aplicacion', 'comite_miembro', 'acta_comite', 'grupo_discusion', 'grupo_discusion_participante', 'medida_intervencion', 'medida_historial', 'ciclo_vigilancia', 'etapa_ciclo', 'hito_normativo', 'prediction_abm', 'banco_preguntas', 'config_micropulso', 'trabajador', 'link_micropulso', 'programacion_micropulso', 'respuesta_micropulso', 'micropulso_agregado', 'rol', 'usuario', 'oal', 'oal_afiliada', 'tipo_alerta', 'alerta', 'observacion_comite', 'agente_estado_simulacion', 'plan_mejoramiento', 'plan_dimension_riesgo', 'plan_medidas', 'plan_grupo_discusion', 'plan_difusion', 'plan_simulaciones', 'plan_actividades');
