-- =====================================================
-- DEPRECADO - Este archivo ya NO es la fuente de verdad
-- =====================================================
-- La fuente de verdad única (SSOT) del DDL es:
--   backend/app/init_db.py
--
-- No usar este archivo. Fue movido a /docs/archive
-- como referencia histórica.
-- =====================================================

-- =====================================================
-- BASE DE DATOS VOXMi ABM
-- Memoria Técnica TRL3 v6.0 - Marzo 2026
-- 
-- Este esquema implementa todas las entidades necesarias
-- para el funcionamiento completo del sistema:
-- - Gestión de empresas y parámetros calibrados
-- - Simulaciones ABM con todas las métricas
-- - Tablas de referencia sectorial
-- - Trazabilidad completa de resultados
-- =====================================================

-- =====================================================
-- 1. TABLAS PRINCIPALES
-- =====================================================

-- 1.1 Empresas
-- Almacena información básica de las organizaciones usuarias
CREATE TABLE IF NOT EXISTS empresa (
    id TEXT PRIMARY KEY,                      -- UUID
    rut TEXT UNIQUE NOT NULL,                 -- RUT único
    razon_social TEXT NOT NULL,               -- Razón social o nombre comercial
    rubro TEXT NOT NULL,                      -- Sector económico (educacion, salud, etc.)
    dotacion INTEGER,                         -- Dotación total (opcional, para referencia)
    created_at TEXT NOT NULL,                 -- ISO timestamp
    updated_at TEXT NOT NULL                  -- ISO timestamp
);

-- 1.2 Parámetros ABM (output del PreprocesadorVOXMi)
-- Contiene los parámetros calibrados por organización
-- MT Capítulo 5: PreprocesadorVOXMi
CREATE TABLE IF NOT EXISTS parametros_abm (
    id TEXT PRIMARY KEY,                      -- UUID
    empresa_id TEXT NOT NULL,                 -- FK a empresa
    fecha_calibracion TEXT NOT NULL,          -- ISO timestamp
    
    -- Parámetros centrales (MT Capítulo 4.2)
    p_base REAL NOT NULL,                     -- Probabilidad basal mensual (0.001-0.05)
    alpha0 REAL NOT NULL,                     -- α₀ calibrado por bisección (MT 5.3)
    
    -- Metadata del cálculo (MT Capítulo 5.1)
    fuente_proxy TEXT,                        -- Fuente del proxy (ej: 'SUSESO 2024')
    proxy_utilizado REAL,                     -- Proxy sectorial usado
    multiplicidad_utilizada REAL,             -- Factor de multiplicidad aplicado
    peso_w REAL,                              -- Peso del proxy en combinación
    confiabilidad TEXT,                       -- 'ALTA', 'MEDIA', 'BAJA', 'MINIMA'
    persona_meses INTEGER,                    -- Total persona-meses del período
    licencias_ajustadas INTEGER,              -- Licencias ajustadas por multiplicidad
    
    -- Trazabilidad
    created_at TEXT NOT NULL,
    updated_at TEXT NOT NULL,
    
    FOREIGN KEY (empresa_id) REFERENCES empresa(id) ON DELETE CASCADE
);

-- 1.3 Simulaciones ABM
-- Registro maestro de cada simulación ejecutada
CREATE TABLE IF NOT EXISTS simulacion_abm (
    id TEXT PRIMARY KEY,                      -- UUID
    parametro_id TEXT NOT NULL,               -- FK a parametros_abm
    empresa_id TEXT NOT NULL,                 -- FK a empresa (denormalizado por rendimiento)
    
    -- Configuración de simulación
    fecha_inicio TEXT NOT NULL,               -- ISO timestamp
    meses_simulados INTEGER NOT NULL,         -- Meses simulados
    seed INTEGER DEFAULT 42,                  -- Semilla utilizada
    
    -- Baseline (Proposición P8 - MT)
    baseline_iep_max REAL DEFAULT 0.0,        -- IEP_max_base (primeros 3 meses, seed=0)
    baseline_meses INTEGER DEFAULT 3,         -- Meses usados para baseline
    
    -- Resultados agregados
    eventos_simulados INTEGER DEFAULT 0,      -- Total eventos en simulación
    iep_global_final REAL,                    -- IEP promedio final
    igr_global_final REAL,                    -- IGR promedio final
    estado_final TEXT,                        -- Estado final (R1_NORMAL, etc.)
    tipo_presion_final TEXT,                  -- Tipo de presión final
    
    -- Trazabilidad
    created_at TEXT NOT NULL,
    updated_at TEXT NOT NULL,
    
    FOREIGN KEY (parametro_id) REFERENCES parametros_abm(id),
    FOREIGN KEY (empresa_id) REFERENCES empresa(id) ON DELETE CASCADE
);

-- 1.4 Evolución Mensual
-- Métricas por mes, por simulación (granularidad fina)
-- MT Capítulos 3, 4, 11
CREATE TABLE IF NOT EXISTS evolucion_abm (
    id TEXT PRIMARY KEY,                      -- UUID
    simulacion_id TEXT NOT NULL,              -- FK a simulacion_abm
    mes INTEGER NOT NULL,                     -- Número de mes (1-indexed)
    
    -- ==========================================
    -- MÉTRICAS BASE (MT Capítulos 3 y 4)
    -- ==========================================
    
    -- Rama Observacional (MT 3.2)
    iep_promedio REAL NOT NULL,               -- IEP promedio del mes
    iep_max REAL DEFAULT 0.0,                 -- IEP máximo del mes (para ΔIEP)
    iep_min REAL DEFAULT 0.0,                 -- IEP mínimo del mes
    iep_desviacion REAL DEFAULT 0.0,          -- Desviación estándar IEP
    
    -- Rama Dinámica (MT 3.1)
    igr_promedio REAL NOT NULL,               -- IGR promedio del mes
    irc_promedio REAL NOT NULL,               -- IRC promedio del mes
    ira_promedio REAL NOT NULL,               -- IRA promedio del mes
    
    -- Distribución por trabajador
    proporcion_riesgo REAL DEFAULT 0.0,       -- % trabajadores con IEP > P85 (MT R4)
    proporcion_riesgo_critico REAL DEFAULT 0.0, -- % trabajadores con IEP > P85*1.1
    
    -- ==========================================
    -- MÉTRICAS DERIVADAS (Proposición P8 y MT Capítulo 11)
    -- ==========================================
    
    -- ΔIEP (Proposición P8)
    delta_iep REAL DEFAULT 0.0,               -- ΔIEP = IEP_max - baseline_iep_max
    delta_iep_acumulado REAL DEFAULT 0.0,     -- ΔIEP acumulado desde baseline
    
    -- Tipo de presión (MT Capítulo 11 - Regla Transversal)
    tipo_presion TEXT DEFAULT 'MIXTA',        -- 'CRONICA_ESTRUCTURAL', 'AGUDA_REACTIVA', 'MIXTA'
    cociente_irc_ira REAL,                    -- IRC / IRA (para diagnóstico)
    
    -- Tendencia (MT Capítulo 11)
    tendencia_iep TEXT DEFAULT 'ESTABLE',     -- 'ASCENDENTE', 'DESCENDENTE', 'ESTABLE'
    tendencia_igr TEXT DEFAULT 'ESTABLE',     -- Tendencia IGR
    meses_tendencia INTEGER DEFAULT 3,        -- Ventana usada para tendencia
    
    -- ==========================================
    -- CLASIFICACIÓN DE ESTADO (MT Capítulo 11)
    -- ==========================================
    
    estado TEXT DEFAULT 'R1_NORMAL',          -- R1_NORMAL, R2_INICIPIENTE, R3_SEDIMENTANDO,
                                              -- R4_NORMATIVO, R4_NORMATIVO_CRITICO, R5_RECUPERACION
    
    -- Alertas operacionales
    alerta_amarilla INTEGER DEFAULT 0,        -- 1 si R2 o R3
    alerta_roja INTEGER DEFAULT 0,            -- 1 si R4 o R4_CRITICO
    alerta_delta_iep TEXT DEFAULT 'NINGUNA',  -- 'NINGUNA', 'ALERTA', 'CRITICA'
    
    -- ==========================================
    -- EVENTOS
    -- ==========================================
    
    eventos_mes INTEGER DEFAULT 0,            -- Eventos en el mes (licencias)
    eventos_acumulados INTEGER DEFAULT 0,     -- Eventos acumulados hasta el mes
    
    -- Trazabilidad
    created_at TEXT NOT NULL,
    
    FOREIGN KEY (simulacion_id) REFERENCES simulacion_abm(id) ON DELETE CASCADE
);

-- Índices para rendimiento
CREATE INDEX IF NOT EXISTS idx_evolucion_simulacion ON evolucion_abm(simulacion_id);
CREATE INDEX IF NOT EXISTS idx_evolucion_mes ON evolucion_abm(simulacion_id, mes);
CREATE INDEX IF NOT EXISTS idx_simulacion_empresa ON simulacion_abm(empresa_id);
CREATE INDEX IF NOT EXISTS idx_simulacion_fecha ON simulacion_abm(fecha_inicio DESC);
CREATE INDEX IF NOT EXISTS idx_parametros_empresa ON parametros_abm(empresa_id, fecha_calibracion DESC);


-- =====================================================
-- 2. TABLAS DE REFERENCIA (MT Capítulos 4.4, 7.1)
-- =====================================================

-- 2.1 Proxies Sectoriales
-- Base para cálculo de p_base (MT Capítulo 4.4)
CREATE TABLE IF NOT EXISTS referencia_proxy_sectorial (
    sector TEXT PRIMARY KEY,                  -- educacion, salud, comercio, etc.
    p_base_mensual REAL NOT NULL,             -- Probabilidad basal mensual del sector
    multiplicidad REAL DEFAULT 2.0,           -- Licencias por persona (factor)
    confianza TEXT DEFAULT 'media',           -- 'alta', 'media', 'baja'
    fuente TEXT,                              -- Fuente de los datos
    año_referencia INTEGER,                   -- Año de los datos
    created_at TEXT DEFAULT CURRENT_TIMESTAMP
);

-- 2.2 Perfiles Típicos por Sector (MT Capítulo 7.1)
-- Distribución de perfiles por sector económico
CREATE TABLE IF NOT EXISTS referencia_perfil_tipico (
    sector TEXT NOT NULL,                     -- Sector económico
    perfil TEXT NOT NULL,                     -- Perfil: oficina, terreno, callcenter, etc.
    porcentaje REAL NOT NULL,                 -- Porcentaje en el sector (0-100)
    carga_base_default REAL DEFAULT 0.5,      -- Carga base por defecto (MT 7.2)
    PRIMARY KEY (sector, perfil)
);

-- 2.3 Benchmarks por Sector (MT Capítulo 3.2)
-- Umbrales poblacionales por sector
CREATE TABLE IF NOT EXISTS referencia_benchmark (
    sector TEXT PRIMARY KEY,                  -- Sector o 'general' para default
    iep_p70 REAL NOT NULL,                    -- Percentil 70 IEP (default: 2.371)
    iep_p85 REAL NOT NULL,                    -- Percentil 85 IEP (default: 2.615)
    igr_p70 REAL,                             -- Percentil 70 IGR (por definir)
    igr_p85 REAL,                             -- Percentil 85 IGR (por definir)
    fuente TEXT,                              -- Fuente de los datos
    año_referencia INTEGER,
    created_at TEXT DEFAULT CURRENT_TIMESTAMP
);

-- 2.4 Factores de Ajuste (opcional)
-- Para ajustes regionales o institucionales
CREATE TABLE IF NOT EXISTS referencia_factores_ajuste (
    id TEXT PRIMARY KEY,
    tipo TEXT NOT NULL,                       -- 'siniestralidad', 'regional', 'institucional'
    codigo TEXT NOT NULL,                     -- Código del factor
    nombre TEXT,
    factor REAL NOT NULL,                     -- Factor multiplicador
    vigencia_desde TEXT,
    vigencia_hasta TEXT,
    created_at TEXT DEFAULT CURRENT_TIMESTAMP
);


-- =====================================================
-- 3. DATOS INICIALES (Seed Data)
-- Basados en MT Capítulo 4.4 y 7.1
-- =====================================================

-- 3.1 Proxies Sectoriales (MT Capítulo 4.4)
INSERT OR REPLACE INTO referencia_proxy_sectorial (sector, p_base_mensual, multiplicidad, confianza, fuente, año_referencia) VALUES
('educacion', 0.012618, 2.0, 'alta', 'SUSESO 2015-2022 (validado TRL3)', 2022),
('salud', 0.014500, 2.2, 'media', 'SUSESO 2015-2022 (pendiente validación)', 2022),
('administracion_pub', 0.014000, 2.1, 'media', 'SUSESO 2015-2022 (pendiente validación)', 2022),
('servicios', 0.011000, 2.0, 'media', 'Estimado SUSESO', 2022),
('comercio', 0.011000, 2.0, 'media', 'Estimado SUSESO', 2022),
('mineria', 0.011000, 1.8, 'baja', 'Estimado SUSESO', 2022),
('industria', 0.008500, 2.0, 'media', 'Estimado SUSESO', 2022),
('otros', 0.010000, 2.0, 'baja', 'Default conservador', 2022);

-- 3.2 Perfiles Típicos por Sector (MT Capítulo 7.1)
-- Sector Servicios
INSERT OR REPLACE INTO referencia_perfil_tipico (sector, perfil, porcentaje, carga_base_default) VALUES
('servicios', 'oficina', 35, 0.45),
('servicios', 'terreno', 25, 0.70),
('servicios', 'atencion', 20, 0.58),
('servicios', 'tecnico', 20, 0.50);

-- Sector Comercio
INSERT OR REPLACE INTO referencia_perfil_tipico (sector, perfil, porcentaje, carga_base_default) VALUES
('comercio', 'oficina', 30, 0.45),
('comercio', 'comercial', 40, 0.65),
('comercio', 'bodega', 30, 0.55);

-- Sector Salud
INSERT OR REPLACE INTO referencia_perfil_tipico (sector, perfil, porcentaje, carga_base_default) VALUES
('salud', 'atencion', 60, 0.58),
('salud', 'oficina', 30, 0.45),
('salud', 'tecnico', 10, 0.50);

-- Sector Educación
INSERT OR REPLACE INTO referencia_perfil_tipico (sector, perfil, porcentaje, carga_base_default) VALUES
('educacion', 'oficina', 70, 0.45),
('educacion', 'terreno', 30, 0.70);

-- Sector Industria
INSERT OR REPLACE INTO referencia_perfil_tipico (sector, perfil, porcentaje, carga_base_default) VALUES
('industria', 'oficina', 20, 0.45),
('industria', 'tecnico', 40, 0.50),
('industria', 'bodega', 40, 0.55);

-- Perfil por defecto (para sectores no definidos)
INSERT OR REPLACE INTO referencia_perfil_tipico (sector, perfil, porcentaje, carga_base_default) VALUES
('default', 'oficina', 50, 0.45),
('default', 'terreno', 50, 0.70);

-- 3.3 Benchmarks (MT Capítulo 3.2)
INSERT OR REPLACE INTO referencia_benchmark (sector, iep_p70, iep_p85, fuente, año_referencia) VALUES
('general', 2.371, 2.615, 'CEAL-SM 2023, N=768.505', 2023),
('educacion', 2.371, 2.615, 'CEAL-SM 2023', 2023),
('salud', 2.371, 2.615, 'CEAL-SM 2023', 2023),
('servicios', 2.371, 2.615, 'CEAL-SM 2023', 2023);

-- 3.4 Cargas Base por Perfil (MT Capítulo 7.2 - Demo Empresa X)
-- Nota: Estos valores se usan cuando no están definidos en referencia_perfil_tipico
-- Los valores completos según MT 7.2:
-- oficina: 0.45, terreno: 0.70, callcenter: 0.75, comercial: 0.65,
-- bodega: 0.55, tecnico: 0.50, atencion: 0.58


-- =====================================================
-- 4. VISTAS PARA REPORTES (Opcional)
-- =====================================================

-- 4.1 Vista de resumen de simulación
CREATE VIEW IF NOT EXISTS v_resumen_simulacion AS
SELECT 
    s.id AS simulacion_id,
    e.razon_social AS empresa,
    e.rubro AS sector,
    s.fecha_inicio,
    s.meses_simulados,
    s.eventos_simulados,
    s.baseline_iep_max,
    s.estado_final,
    s.tipo_presion_final,
    -- Métricas de cierre
    ev.iep_promedio AS iep_final,
    ev.igr_promedio AS igr_final,
    ev.delta_iep AS delta_iep_final,
    ev.proporcion_riesgo AS riesgo_final
FROM simulacion_abm s
JOIN empresa e ON s.empresa_id = e.id
JOIN evolucion_abm ev ON s.id = ev.simulacion_id
WHERE ev.mes = s.meses_simulados;

-- 4.2 Vista de tendencia por empresa
CREATE VIEW IF NOT EXISTS v_tendencia_empresa AS
SELECT 
    e.id AS empresa_id,
    e.razon_social,
    s.id AS ultima_simulacion,
    s.fecha_inicio AS ultima_fecha,
    s.estado_final AS estado_actual,
    s.tipo_presion_final AS tipo_presion,
    CASE 
        WHEN ev.tendencia_iep = 'ASCENDENTE' THEN '⚠️ Deteriorando'
        WHEN ev.tendencia_iep = 'DESCENDENTE' THEN '✅ Mejorando'
        ELSE '➡️ Estable'
    END AS tendencia
FROM empresa e
JOIN simulacion_abm s ON e.id = s.empresa_id
JOIN evolucion_abm ev ON s.id = ev.simulacion_id
WHERE ev.mes = s.meses_simulados
ORDER BY s.fecha_inicio DESC;


-- =====================================================
-- 5. FUNCIONES DE UTILIDAD (para Python)
-- =====================================================

-- Nota: Estas funciones se implementan en Python,
-- pero se documentan aquí por completitud.

/*
FUNCIÓN: obtener_ultimos_parametros(empresa_id)
RETORNA: p_base, alpha0, metadata
UBICACIÓN: preprocesamiento.py

FUNCIÓN: registrar_simulacion(empresa_id, parametro_id, meses, resultados)
RETORNA: sim_id
UBICACIÓN: abm_service.py

FUNCIÓN: obtener_evolucion(simulacion_id)
RETORNA: DataFrame con evolución mensual
UBICACIÓN: abm_service.py
*/