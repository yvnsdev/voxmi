@"
# MODELO DE DATOS / ERD - VoxMi
## Esquema de Base de Datos para MVP y Evolución

**Versión:** 1.0  
**Fecha:** Junio 2026  
**Estado:** ✅ MVP (incluye trazabilidad ML) - Evolutivo post-MVP

---

## 1. Visión General

### 1.1 Motor de Base de Datos

| Entorno | Motor | Razón |
|---------|-------|-------|
| Desarrollo / MVP | SQLite | Simplicidad, portabilidad |
| Producción (escala) | PostgreSQL | Concurrencia, integridad referencial |

### 1.2 Convenciones

| Elemento | Convención | Ejemplo |
|----------|------------|---------|
| Tablas | snake_case | `centro_costo` |
| Columnas | snake_case | `fecha_creacion` |
| Primary Key | UUID | `id UUID PRIMARY KEY` |
| Foreign Key | `{tabla}_id` | `organizacion_id` |
| Timestamps | `created_at`, `updated_at` | ISO 8601 |

---

## 2. Diagrama de Entidades (Texto)
┌─────────────────────────────────────────────────────────────────────────────────────┐
│ ORGANIZACIÓN │
│ ┌─────────────────┐ ┌─────────────────┐ ┌─────────────────┐ │
│ │ organizacion │ │ centro_costo │ │ trabajador │ │
│ ├─────────────────┤ ├─────────────────┤ ├─────────────────┤ │
│ │ id (PK) │◄───│ organizacion_id │ │ id (PK) │ │
│ │ nombre │ │ id (PK) │◄───│ centro_costo_id │ │
│ │ rubro │ │ nombre │ │ organizacion_id │ │
│ │ fecha_creacion │ │ dotacion │ │ email │ │
│ │ activa │ │ created_at │ │ hash_id │ │
│ └────────┬────────┘ └─────────────────┘ │ activo │ │
│ │ │ created_at │ │
│ │ └─────────────────┘ │
│ │ │
│ ├─────────────────────────────────────────────────────────────────────┐ │
│ │ │ │
│ ┌────────┴────────┐ ┌─────────────────┐ ┌─────────────────┐ │ │
│ │ usuario │ │ rol │ │ simulacion_abm │ │ │
│ ├─────────────────┤ ├─────────────────┤ ├─────────────────┤ │ │
│ │ id (PK) │ │ id (PK) │ │ id (PK) │ │ │
│ │ organizacion_id │ │ nombre │ │ organizacion_id │ │ │
│ │ email │ │ permisos (JSON) │ │ fecha_ejecucion │ │ │
│ │ password_hash │ └─────────────────┘ │ meses │ │ │
│ │ rol_id (FK) │ │ parametro_version│ │ │
│ │ activo │ │ estado │ │ │
│ └─────────────────┘ └────────┬────────┘ │ │
│ │ │ │
│ │ │ │
│ ┌──────────────────────────────────────────────────────┴────────────────────┐ │ │
│ │ │ │ │
│ │ ┌─────────────────┐ ┌─────────────────┐ ┌─────────────────────┐ │ │ │
│ │ │evolucion_mensual│ │ micropulso │ │ prediction_error │ │ │ │
│ │ ├─────────────────┤ ├─────────────────┤ ├─────────────────────┤ │ │ │
│ │ │ id (PK) │ │ id (PK) │ │ id (PK) │ │ │ │
│ │ │ simulacion_id │ │ organizacion_id │ │ simulacion_id (FK) │ │ │ │
│ │ │ centro_costo_id │ │ centro_costo_id │ │ parametro_version │ │ │ │
│ │ │ mes │ │ fecha_inicio │ │ iep_predicho │ │ │ │
│ │ │ iep │ │ fecha_fin │ │ iep_real │ │ │ │
│ │ │ igr │ │ total_preguntas │ │ error_iep_mape │ │ │ │
│ │ │ irc │ │ tasa_respuesta │ │ error_por_dimension │ │ │ │
│ │ │ ira │ │ iep_calculado │ │ estado │ │ │ │
│ │ │ estado │ │ estado │ │ created_at │ │ │ │
│ │ └─────────────────┘ └────────┬────────┘ └─────────────────────┘ │ │ │
│ │ │ │ │ │
│ │ │ │ │ │
│ │ ┌────────┴────────┐ │ │ │
│ │ │ │ │ │ │
│ │ ┌──────┴──────┐ ┌──────┴──────┐ │ │ │
│ │ │micropulso_ │ │ pregunta │ │ │ │
│ │ │ respuesta │ │ (catálogo) │ │ │ │
│ │ ├─────────────┤ ├─────────────┤ │ │ │
│ │ │ id (PK) │ │ id (PK) │ │ │ │
│ │ │ micropulso │ │ codigo │ │ │ │
│ │ │ trabajador │ │ dimension │ │ │ │
│ │ │ respuestas │ │ texto │ │ │ │
│ │ │ fecha_resp │ │ tipo │ │ │ │
│ │ └─────────────┘ └─────────────┘ │ │ │
│ │ │ │ │
│ └─────────────────────────────────────────────────────────────────────────────┘ │ │
│ │ │
│ ┌─────────────────────────────────────────────────────────────────────────────┐ │ │
│ │ ML / FEEDBACK LOOP │ │ │
│ │ ┌─────────────────────────┐ ┌─────────────────────────────────────┐ │ │ │
│ │ │ ml_parameters_version │ │ ml_recalibration_event │ │ │ │
│ │ ├─────────────────────────┤ ├─────────────────────────────────────┤ │ │ │
│ │ │ id (PK) │ │ id (PK) │ │ │ │
│ │ │ version │ │ version_anterior │ │ │ │
│ │ │ pesos_iep (JSON) │ │ version_nueva │ │ │ │
│ │ │ wc (JSON) │ │ causa │ │ │ │
│ │ │ wa (JSON) │ │ mape_promedio_trigger │ │ │ │
│ │ │ gamma_c │ │ mejora_porcentaje │ │ │ │
│ │ │ gamma_a │ │ datos_usados_n │ │ │ │
│ │ │ gamma_a_va_cr │ │ empresas_incluidas │ │ │ │
│ │ │ umbral_iep_va │ │ status │ │ │ │
│ │ │ umbral_iep_ar │ │ deployed_at │ │ │ │
│ │ │ fuente │ │ created_at │ │ │ │
│ │ │ estado │ └─────────────────────────────────────┘ │ │ │
│ │ │ fecha_creacion │ │ │ │
│ │ │ fecha_activacion │ │ │ │
│ │ └─────────────────────────┘ │ │ │
│ └─────────────────────────────────────────────────────────────────────────────┘ │ │
│ │ │
└─────────────────────────────────────────────────────────────────────────────────────┘ │

text

---

## 3. DDL Completo

### 3.1 Tablas Base

```sql
-- Organizaciones (empresas cliente)
CREATE TABLE organizacion (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    nombre VARCHAR(200) NOT NULL,
    rubro VARCHAR(100) NOT NULL,
    fecha_creacion DATE NOT NULL,
    activa BOOLEAN DEFAULT TRUE,
    created_at TIMESTAMP DEFAULT NOW(),
    updated_at TIMESTAMP
);

-- Centros de costo (unidades de análisis)
CREATE TABLE centro_costo (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    organizacion_id UUID NOT NULL REFERENCES organizacion(id) ON DELETE CASCADE,
    nombre VARCHAR(200) NOT NULL,
    dotacion INTEGER DEFAULT 0,
    created_at TIMESTAMP DEFAULT NOW(),
    updated_at TIMESTAMP
);

-- Trabajadores
CREATE TABLE trabajador (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    organizacion_id UUID NOT NULL REFERENCES organizacion(id) ON DELETE CASCADE,
    centro_costo_id UUID NOT NULL REFERENCES centro_costo(id) ON DELETE CASCADE,
    email VARCHAR(255) NOT NULL,
    hash_id VARCHAR(64) UNIQUE,  -- Para anonimización en tokens
    activo BOOLEAN DEFAULT TRUE,
    created_at TIMESTAMP DEFAULT NOW(),
    updated_at TIMESTAMP
);

-- Roles
CREATE TABLE rol (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    nombre VARCHAR(50) UNIQUE NOT NULL,  -- 'admin_empresa', 'admin_oal', 'super_admin'
    permisos JSON NOT NULL DEFAULT '{}',
    created_at TIMESTAMP DEFAULT NOW()
);

-- Usuarios (para autenticación)
CREATE TABLE usuario (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    organizacion_id UUID REFERENCES organizacion(id) ON DELETE CASCADE,
    email VARCHAR(255) UNIQUE NOT NULL,
    password_hash VARCHAR(255) NOT NULL,
    rol_id UUID NOT NULL REFERENCES rol(id),
    activo BOOLEAN DEFAULT TRUE,
    created_at TIMESTAMP DEFAULT NOW(),
    updated_at TIMESTAMP
);
3.2 Simulación ABM
sql
-- Simulaciones ejecutadas
CREATE TABLE simulacion_abm (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    organizacion_id UUID NOT NULL REFERENCES organizacion(id) ON DELETE CASCADE,
    fecha_ejecucion TIMESTAMP NOT NULL DEFAULT NOW(),
    meses INTEGER NOT NULL DEFAULT 24,
    parametro_version VARCHAR(20) REFERENCES ml_parameters_version(version),
    estado VARCHAR(20) DEFAULT 'en_progreso',  -- 'en_progreso', 'completada', 'fallida'
    created_at TIMESTAMP DEFAULT NOW()
);

-- Evolución mensual de indicadores
CREATE TABLE evolucion_mensual (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    simulacion_id UUID NOT NULL REFERENCES simulacion_abm(id) ON DELETE CASCADE,
    centro_costo_id UUID NOT NULL REFERENCES centro_costo(id) ON DELETE CASCADE,
    mes INTEGER NOT NULL CHECK (mes BETWEEN 1 AND 24),
    iep FLOAT NOT NULL,  -- Índice de Exposición Psicosocial
    igr FLOAT NOT NULL,  -- Índice de Gestión de Riesgo
    irc FLOAT NOT NULL,  -- Índice de Riesgo Crónico
    ira FLOAT NOT NULL,  -- Índice de Riesgo Agudo
    estado VARCHAR(50),  -- R1_NORMAL, R2_INICIPIENTE, R3_SEDIMENTANDO, R4_NORMATIVO, etc.
    tipo_presion VARCHAR(20), -- ESTABLE, ASCENDENTE, DESCENDENTE
    UNIQUE(simulacion_id, centro_costo_id, mes)
);
3.3 Micropulsos (MVP)
sql
-- Catálogo de preguntas (96 ítems, rotación 6 meses)
CREATE TABLE pregunta (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    codigo VARCHAR(10) UNIQUE NOT NULL,  -- VA01, EM01, CT01, etc.
    dimension VARCHAR(5) NOT NULL,  -- VA, EM, CR, VU, CT, QL, DP, RC, TV, CM, IT, CJ
    texto TEXT NOT NULL,
    tipo VARCHAR(20) DEFAULT 'riesgo',  -- 'riesgo', 'protector'
    orden_ciclo INTEGER NOT NULL,  -- 1-12 (posición en el ciclo de 6 meses)
    created_at TIMESTAMP DEFAULT NOW()
);

-- Ciclo de micropulso
CREATE TABLE micropulso (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    organizacion_id UUID NOT NULL REFERENCES organizacion(id) ON DELETE CASCADE,
    centro_costo_id UUID NOT NULL REFERENCES centro_costo(id) ON DELETE CASCADE,
    fecha_inicio DATE NOT NULL,
    fecha_fin DATE NOT NULL,
    total_preguntas INTEGER DEFAULT 10,  -- MVP: 10 fijas
    tasa_respuesta FLOAT,
    iep_calculado FLOAT,
    estado VARCHAR(20) DEFAULT 'abierto',  -- 'abierto', 'cerrado', 'procesado'
    created_at TIMESTAMP DEFAULT NOW(),
    updated_at TIMESTAMP
);

-- Respuestas individuales de trabajadores
CREATE TABLE micropulso_respuesta (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    micropulso_id UUID NOT NULL REFERENCES micropulso(id) ON DELETE CASCADE,
    trabajador_id UUID NOT NULL REFERENCES trabajador(id) ON DELETE CASCADE,
    respuestas JSON NOT NULL,  -- {"VA01": 2, "EM01": 3, ...}
    fecha_respuesta TIMESTAMP DEFAULT NOW(),
    UNIQUE(micropulso_id, trabajador_id)
);
3.4 ML y Feedback Loop
sql
-- Versionado de parámetros ML
CREATE TABLE ml_parameters_version (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    version VARCHAR(20) UNIQUE NOT NULL,  -- '1.0', '1.1', '2.0'
    pesos_iep JSON NOT NULL,  -- {"TV": 1.375, "VU": 0.571, "RC": 0.409, "EM": 0.315, "CJ": 0.083, "CT": 0.050, "QL": 0.012}
    wc JSON NOT NULL,  -- Pesos crónicos por dimensión
    wa JSON NOT NULL,  -- Pesos agudos por dimensión
    gamma_c FLOAT NOT NULL DEFAULT 0.12,
    gamma_a FLOAT NOT NULL DEFAULT 0.20,
    gamma_a_va_cr FLOAT NOT NULL DEFAULT 0.28,
    umbral_iep_va FLOAT NOT NULL DEFAULT 2.371,
    umbral_iep_ar FLOAT NOT NULL DEFAULT 2.615,
    fuente VARCHAR(50) NOT NULL,  -- 'initial_calibration', 'auto_recalibration', 'manual'
    mape_antes FLOAT,
    estado VARCHAR(20) DEFAULT 'testing',  -- 'testing', 'active', 'archived'
    fecha_creacion TIMESTAMP DEFAULT NOW(),
    fecha_activacion TIMESTAMP,
    created_at TIMESTAMP DEFAULT NOW()
);

-- Errores de predicción (tracking de drift)
CREATE TABLE prediction_error (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    simulacion_id UUID NOT NULL REFERENCES simulacion_abm(id) ON DELETE CASCADE,
    parametro_version VARCHAR(20) REFERENCES ml_parameters_version(version),
    iep_predicho FLOAT NOT NULL,
    iep_real FLOAT NOT NULL,
    error_iep_mape FLOAT NOT NULL,
    error_iep_rmse FLOAT,
    error_por_dimension JSON,  -- {"CT": 5.2, "VA": 12.3, ...}
    empresa_id UUID NOT NULL REFERENCES organizacion(id) ON DELETE CASCADE,
    centro_costo_id UUID REFERENCES centro_costo(id) ON DELETE SET NULL,
    fecha_prediccion TIMESTAMP,
    fecha_medicion TIMESTAMP,
    estado VARCHAR(20) DEFAULT 'pending',  -- 'pending', 'validated', 'incorporated'
    created_at TIMESTAMP DEFAULT NOW()
);

-- Eventos de recalibración (historial)
CREATE TABLE ml_recalibration_event (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    version_anterior VARCHAR(20),
    version_nueva VARCHAR(20) NOT NULL,
    causa VARCHAR(50) NOT NULL,  -- 'scheduled', 'drift', 'manual', 'ceal'
    mape_promedio_trigger FLOAT,
    mejora_porcentaje FLOAT,
    datos_usados_n INTEGER,
    empresas_incluidas INTEGER,
    status VARCHAR(20) DEFAULT 'in_progress',  -- 'in_progress', 'success', 'rollback'
    deployed_at TIMESTAMP,
    notas TEXT,
    created_at TIMESTAMP DEFAULT NOW()
);
3.5 Tablas para Ingesta Dual (Post-MVP)
sql
-- Eventos HR (post-MVP)
CREATE TABLE evento_hr (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    organizacion_id UUID NOT NULL REFERENCES organizacion(id) ON DELETE CASCADE,
    centro_costo_id UUID REFERENCES centro_costo(id) ON DELETE SET NULL,
    tipo VARCHAR(50) NOT NULL,  -- 'ausentismo', 'rotacion', 'horas_extra', 'vacaciones'
    valor FLOAT NOT NULL,
    fecha_evento DATE NOT NULL,
    metadata JSON,
    procesado BOOLEAN DEFAULT FALSE,
    created_at TIMESTAMP DEFAULT NOW()
);

-- Eventos Compliance (post-MVP)
CREATE TABLE evento_compliance (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    organizacion_id UUID NOT NULL REFERENCES organizacion(id) ON DELETE CASCADE,
    centro_costo_id UUID REFERENCES centro_costo(id) ON DELETE SET NULL,
    tipo VARCHAR(50) NOT NULL,  -- 'denuncia', 'karin', 'sancion', 'accidente'
    gravedad VARCHAR(20),  -- 'baja', 'media', 'alta', 'critica'
    fecha_evento DATE NOT NULL,
    metadata JSON,
    procesado BOOLEAN DEFAULT FALSE,
    created_at TIMESTAMP DEFAULT NOW()
);

-- Proxies pasivos por dimensión (post-MVP)
CREATE TABLE proxy_pasivo (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    organizacion_id UUID NOT NULL REFERENCES organizacion(id) ON DELETE CASCADE,
    centro_costo_id UUID NOT NULL REFERENCES centro_costo(id) ON DELETE CASCADE,
    dimension VARCHAR(5) NOT NULL,
    proxy_value FLOAT NOT NULL,  -- 0-1
    confianza FLOAT NOT NULL,  -- 0-1
    fuente VARCHAR(50),  -- 'hr', 'compliance'
    fecha_calculo DATE NOT NULL,
    created_at TIMESTAMP DEFAULT NOW(),
    UNIQUE(organizacion_id, centro_costo_id, dimension, fecha_calculo)
);
4. Índices Recomendados
sql
-- Índices para consultas frecuentes
CREATE INDEX idx_centro_costo_org ON centro_costo(organizacion_id);
CREATE INDEX idx_trabajador_centro ON trabajador(centro_costo_id);
CREATE INDEX idx_trabajador_org ON trabajador(organizacion_id);
CREATE INDEX idx_simulacion_org ON simulacion_abm(organizacion_id);
CREATE INDEX idx_evolucion_simulacion ON evolucion_mensual(simulacion_id);
CREATE INDEX idx_evolucion_centro ON evolucion_mensual(centro_costo_id);
CREATE INDEX idx_micropulso_org ON micropulso(organizacion_id);
CREATE INDEX idx_micropulso_centro ON micropulso(centro_costo_id);
CREATE INDEX idx_respuesta_micropulso ON micropulso_respuesta(micropulso_id);
CREATE INDEX idx_prediction_error_simulacion ON prediction_error(simulacion_id);
CREATE INDEX idx_prediction_error_empresa ON prediction_error(empresa_id);
CREATE INDEX idx_ml_params_version ON ml_parameters_version(version, estado);
5. Datos Iniciales (Seed)
5.1 Roles base
sql
INSERT INTO rol (id, nombre, permisos) VALUES
    (gen_random_uuid(), 'admin_empresa', '{"ver_dashboard": true, "ver_micropulsos": true, "ver_simulacion": true}'),
    (gen_random_uuid(), 'admin_oal', '{"ver_todas_empresas": true, "exportar_reportes": true, "ver_alertas": true}'),
    (gen_random_uuid(), 'super_admin', '{"todo": true}');
5.2 Parámetros ML iniciales (versión 1.0)
sql
INSERT INTO ml_parameters_version (
    id, version, pesos_iep, wc, wa, gamma_c, gamma_a, gamma_a_va_cr,
    umbral_iep_va, umbral_iep_ar, fuente, estado, fecha_creacion, fecha_activacion
) VALUES (
    gen_random_uuid(), '1.0',
    '{"TV": 1.375, "VU": 0.571, "RC": 0.409, "EM": 0.315, "CJ": 0.083, "CT": 0.050, "QL": 0.012}',
    '{"CT": 0.124, "QL": 0.124, "DP": 0.083, "RC": 0.155, "CM": 0.083, "IT": 0.083, "CJ": 0.135}',
    '{"VA": 0.175, "EM": 0.119, "CR": 0.096, "VU": 0.096, "TV": 0.084, "CJ": 0.096}',
    0.12, 0.20, 0.28, 2.371, 2.615,
    'initial_calibration', 'active', NOW(), NOW()
);
6. Migraciones (Alembic)
6.1 Estructura de migraciones
text
backend/migrations/
├── versions/
│   ├── 001_initial_schema.py
│   ├── 002_add_ml_parameters.py
│   ├── 003_add_feedback_loop.py
│   └── 004_add_ingesta_dual.py (post-MVP)
├── env.py
└── alembic.ini
6.2 Comandos de migración
bash
# Crear nueva migración
alembic revision --autogenerate -m "descripcion"

# Aplicar migraciones
alembic upgrade head

# Revertir última migración
alembic downgrade -1
7. Evolución Post-MVP
Fase	Tablas a agregar	Descripción
Fase 2	evento_hr, evento_compliance	Ingesta dual básica
Fase 3	proxy_pasivo	Cálculo de proxies por dimensión
Fase 4	trigger_config	Configuración de micropulso adaptativo
Fase 5	dashboard_metric	Métricas precalculadas para dashboards
8. Referencias
API_REFERENCE.md - Endpoints que usan estas tablas

FEEDBACK_LOOP_ML.md - Uso de prediction_error y ml_parameters_version

especificacion_micropulsos.md - Estructura de preguntas y rotación

MT_VoxMi_v3.0_TRL3.md - Modelo matemático de indicadores

Fin del documento
"@ | Out-File -FilePath "C:\Users\Usuario.vscode\mvp\docs\technical\MODELO_DATOS_ERD.md" -Encoding utf8