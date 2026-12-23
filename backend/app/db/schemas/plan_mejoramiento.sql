-- ============================================================
-- PLAN PLURIANUAL DE MEJORAMIENTO DE LOS ENTORNOS DE TRABAJO
-- SUSESO - Etapa 2
-- ============================================================
-- Basado en las directrices técnicas de la SUSESO para el
-- Sistema de Gestión de Riesgos Psicosociales (SRPSL)
-- ============================================================

-- ============================================================
-- 1. TABLA PRINCIPAL: plan_mejoramiento
-- ============================================================

CREATE TABLE IF NOT EXISTS plan_mejoramiento (
    id TEXT PRIMARY KEY DEFAULT (LOWER(HEX(RANDOMBLOB(16)))),
    
    -- IDENTIFICACIÓN
    organizacion_id TEXT NOT NULL,
    centro_trabajo_id TEXT,  -- NULL si es organizacional
    ciclo_vigilancia_id TEXT NOT NULL,  -- FK a ciclo_vigilancia
    nombre TEXT NOT NULL,
    descripcion TEXT,
    
    -- 1. ANTECEDENTES Y CONTEXTO
    politica_vinculo TEXT,  -- Vínculo con política de gestión
    cda_integrantes TEXT,  -- JSON con miembros del Comité de Aplicación
    
    -- 2. DIAGNÓSTICO DE BASE (resumen cuantitativo)
    diagnostico_resumen TEXT,
    fecha_diagnostico TEXT,
    
    -- 3. ANÁLISIS CUALITATIVO
    analisis_cualitativo TEXT,  -- Hallazgos de grupos de discusión
    origen_riesgo TEXT,  -- Organización / Liderazgo / Procesos / Herramientas
    
    -- 4. FACTORES PROTECTORES
    factores_protectores TEXT,  -- JSON con dimensiones verdes
    
    -- 5. ESTADO DEL PLAN (flujo SUSESO)
    estado TEXT DEFAULT 'borrador' CHECK (estado IN (
        'borrador',                 -- Elaboración inicial
        'en_revision_cda',          -- Revisión por Comité de Aplicación
        'pendiente_otf',            -- Esperando Opinión Técnica Favorable
        'otf_aprobado',             -- OTF emitida favorablemente
        'pendiente_resolucion',     -- Esperando Resolución Exenta
        'aprobado',                 -- Plan formalmente aprobado
        'en_curso',                 -- Implementación activa
        'completado',               -- Plan finalizado
        'cancelado'                 -- Plan cancelado/archivado
    )),
    
    -- METADATOS DE APROBACIÓN (SUSESO)
    cda_aprobacion_fecha TEXT,
    cda_aprobacion_acta_url TEXT,   -- URL del acta en sistema
    cda_aprobacion_listado_url TEXT, -- URL del listado de asistencia
    
    otf_aprobacion_fecha TEXT,
    otf_numero TEXT,                -- Número de OTF emitida
    otf_resolucion_url TEXT,        -- URL de la resolución OTF
    
    resolucion_exenta_numero TEXT,
    resolucion_exenta_fecha TEXT,
    resolucion_exenta_archivo_url TEXT,  -- URL del archivo escaneado
    
    -- FECHAS DEL PLAN (SUSESO)
    fecha_inicio TEXT,
    fecha_fin_esperada TEXT,        -- 270 o 360 días desde inicio
    fecha_fin_real TEXT,
    
    -- DIFUSIÓN Y COMUNICACIÓN
    plan_difusion TEXT,             -- Descripción del plan de comunicación
    fecha_difusion TEXT,
    
    -- METADATOS DE AUDITORÍA
    created_at TEXT DEFAULT CURRENT_TIMESTAMP,
    updated_at TEXT DEFAULT CURRENT_TIMESTAMP,
    created_by TEXT,                -- FK a usuario
    updated_by TEXT,                -- FK a usuario
    
    FOREIGN KEY (organizacion_id) REFERENCES organizacion(id) ON DELETE CASCADE,
    FOREIGN KEY (centro_trabajo_id) REFERENCES centro_costo(id) ON DELETE SET NULL,
    FOREIGN KEY (ciclo_vigilancia_id) REFERENCES ciclo_vigilancia(id) ON DELETE CASCADE,
    FOREIGN KEY (created_by) REFERENCES usuario(id) ON DELETE SET NULL,
    FOREIGN KEY (updated_by) REFERENCES usuario(id) ON DELETE SET NULL
);

-- Índices para rendimiento
CREATE INDEX IF NOT EXISTS idx_plan_mejoramiento_org ON plan_mejoramiento(organizacion_id);
CREATE INDEX IF NOT EXISTS idx_plan_mejoramiento_estado ON plan_mejoramiento(estado);
CREATE INDEX IF NOT EXISTS idx_plan_mejoramiento_ciclo ON plan_mejoramiento(ciclo_vigilancia_id);
CREATE INDEX IF NOT EXISTS idx_plan_mejoramiento_created ON plan_mejoramiento(created_at);


-- ============================================================
-- 2. DIAGNÓSTICO DE BASE (Dimensiones en Riesgo)
-- ============================================================

CREATE TABLE IF NOT EXISTS plan_dimension_riesgo (
    id TEXT PRIMARY KEY DEFAULT (LOWER(HEX(RANDOMBLOB(16)))),
    plan_id TEXT NOT NULL,
    
    -- IDENTIFICACIÓN DE DIMENSIÓN
    dimension TEXT NOT NULL,  -- CT, EM, RC, QL, DP, CR, CM, IT, TV, CJ, VU, VA
    dimension_nombre TEXT,    -- Nombre completo: Carga de trabajo, etc.
    
    -- RESULTADOS CEAL-SM (porcentajes)
    pct_riesgo_bajo REAL DEFAULT 0,
    pct_riesgo_medio REAL DEFAULT 0,
    pct_riesgo_alto REAL DEFAULT 0,
    pct_riesgo_no_optimo REAL DEFAULT 0,  -- medio + alto
    
    -- PREGUNTAS CRÍTICAS (items con puntajes más altos)
    preguntas_criticas TEXT,  -- JSON: [{"id": "CT1", "texto": "...", "puntaje": 4.2}]
    
    -- CLASIFICACIÓN SUSESO
    clasificacion TEXT CHECK (clasificacion IN ('verde', 'amarillo', 'rojo')),
    
    created_at TEXT DEFAULT CURRENT_TIMESTAMP,
    
    FOREIGN KEY (plan_id) REFERENCES plan_mejoramiento(id) ON DELETE CASCADE
);

CREATE INDEX IF NOT EXISTS idx_plan_dimension_plan ON plan_dimension_riesgo(plan_id);
CREATE INDEX IF NOT EXISTS idx_plan_dimension_dim ON plan_dimension_riesgo(dimension);


-- ============================================================
-- 3. MATRIZ DEL PROGRAMA DE TRABAJO (Medidas)
-- ============================================================

CREATE TABLE IF NOT EXISTS plan_medidas (
    id TEXT PRIMARY KEY DEFAULT (LOWER(HEX(RANDOMBLOB(16)))),
    plan_id TEXT NOT NULL,
    
    -- VINCULACIÓN CON DIAGNÓSTICO
    dimension_riesgo_id TEXT,  -- FK a plan_dimension_riesgo
    dimension TEXT NOT NULL,   -- CT, EM, RC, etc. (denormalizado)
    
    -- CLASIFICACIÓN SUSESO
    tipo_medida TEXT NOT NULL CHECK (tipo_medida IN ('correctiva', 'preventiva')),
    jerarquia TEXT NOT NULL CHECK (jerarquia IN ('primaria', 'secundaria', 'terciaria')),
    es_prescripcion_oal BOOLEAN DEFAULT 0,  -- 1 = prescrita por OAL
    
    -- DESCRIPCIÓN DE LA INTERVENCIÓN
    descripcion TEXT NOT NULL,
    como_ejecutar TEXT,  -- Detalle del "cómo" se ejecutará
    
    -- ORIGEN DEL RIESGO (cualitativo)
    origen_riesgo TEXT CHECK (origen_riesgo IN ('organizacion', 'liderazgo', 'procesos', 'herramientas', 'otros')),
    
    -- PLAZOS SUSESO
    plazo_tipo TEXT NOT NULL CHECK (plazo_tipo IN ('mediano', 'largo')),
    plazo_dias INTEGER DEFAULT 270,  -- 270 (mediano) o 360 (largo)
    fecha_inicio TEXT,
    fecha_fin_esperada TEXT,
    fecha_fin_real TEXT,
    
    -- RESPONSABLES
    responsable_ejecucion_id TEXT,  -- FK a usuario
    responsable_monitoreo_id TEXT,  -- FK a usuario
    responsable_ejecucion_nombre TEXT,  -- Denormalizado
    responsable_monitoreo_nombre TEXT,  -- Denormalizado
    
    -- SEGUIMIENTO
    estado TEXT DEFAULT 'pendiente' CHECK (estado IN (
        'pendiente',
        'en_curso',
        'completado',
        'bloqueado',
        'cancelado'
    )),
    progreso REAL DEFAULT 0.0,  -- 0-100
    
    -- IMPACTO ESPERADO (para simulación ABM - FASE 6)
    impacto_esperado REAL,  -- Reducción esperada en la dimensión (0-1)
    
    -- EVIDENCIAS
    evidencia_url TEXT,  -- URL de archivo de evidencia de implementación
    
    -- METADATOS
    created_at TEXT DEFAULT CURRENT_TIMESTAMP,
    updated_at TEXT DEFAULT CURRENT_TIMESTAMP,
    created_by TEXT,
    updated_by TEXT,
    
    FOREIGN KEY (plan_id) REFERENCES plan_mejoramiento(id) ON DELETE CASCADE,
    FOREIGN KEY (dimension_riesgo_id) REFERENCES plan_dimension_riesgo(id) ON DELETE SET NULL,
    FOREIGN KEY (responsable_ejecucion_id) REFERENCES usuario(id) ON DELETE SET NULL,
    FOREIGN KEY (responsable_monitoreo_id) REFERENCES usuario(id) ON DELETE SET NULL,
    FOREIGN KEY (created_by) REFERENCES usuario(id) ON DELETE SET NULL,
    FOREIGN KEY (updated_by) REFERENCES usuario(id) ON DELETE SET NULL
);

CREATE INDEX IF NOT EXISTS idx_plan_medidas_plan ON plan_medidas(plan_id);
CREATE INDEX IF NOT EXISTS idx_plan_medidas_estado ON plan_medidas(estado);
CREATE INDEX IF NOT EXISTS idx_plan_medidas_dimension ON plan_medidas(dimension);
CREATE INDEX IF NOT EXISTS idx_plan_medidas_responsable ON plan_medidas(responsable_ejecucion_id);


-- ============================================================
-- 4. GRUPOS DE DISCUSIÓN (Participación Cualitativa)
-- ============================================================

CREATE TABLE IF NOT EXISTS plan_grupo_discusion (
    id TEXT PRIMARY KEY DEFAULT (LOWER(HEX(RANDOMBLOB(16)))),
    plan_id TEXT NOT NULL,
    
    fecha TEXT NOT NULL,
    participantes TEXT,  -- JSON: [{"nombre": "...", "cargo": "..."}]
    tema TEXT,
    hallazgos TEXT,      -- Resumen de hallazgos cualitativos
    conclusiones TEXT,
    acta_url TEXT,       -- URL del acta escaneada
    
    created_at TEXT DEFAULT CURRENT_TIMESTAMP,
    
    FOREIGN KEY (plan_id) REFERENCES plan_mejoramiento(id) ON DELETE CASCADE
);

CREATE INDEX IF NOT EXISTS idx_plan_grupo_plan ON plan_grupo_discusion(plan_id);


-- ============================================================
-- 5. DIFUSIÓN Y COMUNICACIÓN
-- ============================================================

CREATE TABLE IF NOT EXISTS plan_difusion (
    id TEXT PRIMARY KEY DEFAULT (LOWER(HEX(RANDOMBLOB(16)))),
    plan_id TEXT NOT NULL,
    
    fecha TEXT NOT NULL,
    medio TEXT,  -- Correo, reunión, intranet, cartelera, etc.
    audiencia TEXT,  -- A quién se difundió: "todos", "jefaturas", etc.
    contenido TEXT,
    evidencia_url TEXT,  -- URL de archivo de evidencia
    
    created_at TEXT DEFAULT CURRENT_TIMESTAMP,
    
    FOREIGN KEY (plan_id) REFERENCES plan_mejoramiento(id) ON DELETE CASCADE
);

CREATE INDEX IF NOT EXISTS idx_plan_difusion_plan ON plan_difusion(plan_id);


-- ============================================================
-- 6. SIMULACIONES ABM (FASE 6 - DIFERIDO)
-- ============================================================

CREATE TABLE IF NOT EXISTS plan_simulaciones (
    id TEXT PRIMARY KEY DEFAULT (LOWER(HEX(RANDOMBLOB(16)))),
    plan_id TEXT NOT NULL,
    
    escenario TEXT NOT NULL CHECK (escenario IN ('sin_plan', 'con_plan')),
    parametros TEXT,  -- JSON: {"gamma_c": 0.12, "gamma_a": 0.20, "mitigacion": {...}}
    resultados TEXT,  -- JSON: {"igr_final": 0.25, "iep_final": 2.8, "reduccion": 0.07}
    
    created_at TEXT DEFAULT CURRENT_TIMESTAMP,
    
    FOREIGN KEY (plan_id) REFERENCES plan_mejoramiento(id) ON DELETE CASCADE
);

CREATE INDEX IF NOT EXISTS idx_plan_simulaciones_plan ON plan_simulaciones(plan_id);


-- ============================================================
-- 7. AUDITORÍA Y ACTIVIDADES
-- ============================================================

CREATE TABLE IF NOT EXISTS plan_actividades (
    id TEXT PRIMARY KEY DEFAULT (LOWER(HEX(RANDOMBLOB(16)))),
    plan_id TEXT NOT NULL,
    medida_id TEXT,  -- NULL si es actividad general del plan
    
    descripcion TEXT NOT NULL,
    fecha_programada TEXT,
    fecha_realizada TEXT,
    estado TEXT DEFAULT 'pendiente' CHECK (estado IN ('pendiente', 'realizada', 'cancelada')),
    observaciones TEXT,
    
    created_at TEXT DEFAULT CURRENT_TIMESTAMP,
    
    FOREIGN KEY (plan_id) REFERENCES plan_mejoramiento(id) ON DELETE CASCADE,
    FOREIGN KEY (medida_id) REFERENCES plan_medidas(id) ON DELETE CASCADE
);

CREATE INDEX IF NOT EXISTS idx_plan_actividades_plan ON plan_actividades(plan_id);