@"
# FEEDBACK LOOP ML - VoxMi
## Sistema de Recalibración Continua del Modelo ABM

**Versión:** 1.0  
**Fecha:** Junio 2026  
**Responsable:** CDO Agent  
**Estado:** ✅ Diseño especificado - Pendiente implementación

---

## 1. Propósito

El Feedback Loop ML es el mecanismo que permite a VoxMi **aprender de sus propios errores de predicción** y **recalibrar automáticamente** los parámetros del modelo ABM basándose en datos reales observados (micropulsos, CEAL-SM, data pasiva).

### 1.1 Objetivos

| Objetivo | Métrica | Umbral |
|----------|---------|--------|
| Detectar deriva del modelo | MAPE semanal | > 15% activa alerta |
| Recalibrar automáticamente | Frecuencia | Cada 4 semanas o por trigger |
| Mejorar precisión predictiva | MAPE post-recalibración | Reducción > 10% |
| Mantener trazabilidad | Versiones de parámetros | Todas versionadas en BD |

### 1.2 Principio fundamental

> **"El modelo que no aprende de sus errores, se vuelve obsoleto."**

VoxMi compara:
- **IEP_predicho** (por ABM antes del micropulso)
- **IEP_real** (medido por micropulso o CEAL-SM)

La diferencia (error) alimenta la recalibración.

---

## 2. Arquitectura del Feedback Loop
┌─────────────────────────────────────────────────────────────────────────────┐
│ FEEDBACK LOOP ML │
└─────────────────────────────────────────────────────────────────────────────┘

┌─────────────────────┐ ┌─────────────────────┐ ┌─────────────────────┐
│ MICROPULSO (t) │ │ SIMULACIÓN (t) │ │ CEAL-SM (anual) │
│ IEP_real │ │ IEP_predicho │ │ IEP_real_anual │
└─────────┬───────────┘ └─────────┬───────────┘ └─────────┬───────────┘
│ │ │
└─────────────┬─────────────┘ │
│ │
▼ │
┌─────────────────────────┐ │
│ CÁLCULO DE ERROR │ │
│ MAPE = |real-pred|/real│◄───────────────────────────┘
└─────────────┬───────────┘
│
▼
┌─────────────────────────┐
│ DETECTOR DE DRIFT │
│ ¿MAPE > 15% por 4s? │
└─────────────┬───────────┘
│
┌─────────┴─────────┐
│ │
▼ ▼
┌─────────────┐ ┌─────────────────────┐
│ ALERTA │ │ RECALIBRACIÓN │
│ Notificar │ │ Automática │
└─────────────┘ └─────────┬───────────┘
│
▼
┌─────────────────────────────────────────┐
│ PARÁMETROS A RECALIBRAR │
├─────────────────────────────────────────┤
│ • p_base (probabilidad base) │
│ • α₀ (alpha cero) │
│ • PESOS_IEP (por dimensión) │
│ • γc, γa (tasas disipación) │
│ • Umbrales de alerta │
└─────────────────┬───────────────────────┘
│
▼
┌─────────────────────────────────────────┐
│ VALIDACIÓN POST-RECALIBRACIÓN │
│ ¿Mejora MAPE > 10%? │
└─────────────────┬───────────────────────┘
│
┌─────────────┴─────────────┐
│ │
▼ ▼
┌─────────────────┐ ┌─────────────────┐
│ DEPLOY NUEVOS │ │ ROLLBACK │
│ PARÁMETROS │ │ Versión anterior│
└─────────────────┘ └─────────────────┘

text

---

## 3. Componentes del Feedback Loop

### 3.1 Validador de Predicciones (`prediction_validator.py`)

**Responsabilidad:** Comparar IEP predicho vs IEP real.

```python
class PredictionValidator:
    def __init__(self, db_session):
        self.db = db_session
    
    def validate_prediction(self, simulacion_id: UUID, micropulso_id: UUID) -> PredictionError:
        """
        Valida una predicción contra un micropulso real.
        
        Returns:
            PredictionError con MAPE, RMSE, etc.
        """
        # 1. Obtener IEP predicho de EvolucionABM
        iep_predicho = self._get_predicted_iep(simulacion_id, micropulso_id.mes)
        
        # 2. Obtener IEP real de Micropulso
        iep_real = self._get_real_iep(micropulso_id)
        
        # 3. Calcular errores
        mape = abs(iep_real - iep_predicho) / iep_real * 100
        rmse = sqrt((iep_real - iep_predicho)**2)
        
        # 4. Guardar en tabla prediction_error
        error = PredictionError(
            simulacion_id=simulacion_id,
            parametro_version=current_version,
            iep_predicho=iep_predicho,
            iep_real=iep_real,
            error_iep_mape=mape,
            estado="validated"
        )
        self.db.add(error)
        self.db.commit()
        
        return error
3.2 Detector de Drift (drift_detector.py)
Responsabilidad: Detectar degradación del modelo a lo largo del tiempo.

python
class DriftDetector:
    # Umbrales configurables
    MAPE_ALERT_THRESHOLD = 15.0  # %
    MAPE_CRITICAL_THRESHOLD = 25.0  # %
    WINDOW_SIZE_WEEKS = 4  # Ventana para evaluar drift
    
    def detect_drift(self, org_id: UUID) -> DriftStatus:
        """
        Analiza errores recientes y detecta si hay drift.
        
        Returns:
            DriftStatus: 'stable', 'alert', 'critical'
        """
        # Obtener errores de últimas N semanas
        errors = self._get_recent_errors(org_id, weeks=self.WINDOW_SIZE_WEEKS)
        
        if not errors:
            return DriftStatus.NO_DATA
        
        # Calcular MAPE promedio
        avg_mape = np.mean([e.error_iep_mape for e in errors])
        
        # Detectar tendencia (slope)
        slopes = self._calculate_trend(errors)
        
        if avg_mape > self.MAPE_CRITICAL_THRESHOLD:
            return DriftStatus.CRITICAL
        elif avg_mape > self.MAPE_ALERT_THRESHOLD or slopes > 0.5:
            return DriftStatus.ALERT
        else:
            return DriftStatus.STABLE
3.3 Recalibrador (recalibrator.py)
Responsabilidad: Ajustar parámetros del modelo basándose en errores históricos.

python
class Recalibrator:
    def __init__(self, db_session, current_params: MLParameters):
        self.db = db_session
        self.current_params = current_params
    
    def recalibrate(self, errors: List[PredictionError]) -> MLParameters:
        """
        Recalibra parámetros usando datos de errores recientes.
        
        Métodos de recalibración (por orden de complejidad):
        1. Ajuste incremental de pesos
        2. Regresión logística
        3. Fine-tuning con XGBoost
        4. Optimización Bayesiana
        """
        # Método 1: Ajuste incremental (simplificado)
        new_params = self._incremental_adjustment(errors)
        
        # Método 2: Regresión por dimensión (cuando hay suficientes datos)
        if len(errors) >= 30:
            new_params = self._dimension_regression(errors)
        
        # Método 3: Bayesian Optimization (recalibración mayor)
        if self._should_full_recalibrate(errors):
            new_params = self._bayesian_optimization(errors)
        
        return new_params
    
    def _incremental_adjustment(self, errors: List[PredictionError]) -> MLParameters:
        """
        Ajuste incremental: cada peso se mueve un 5% hacia el valor óptimo.
        """
        params = self.current_params.copy()
        
        for dim, peso in params.pesos_iep.items():
            # Calcular correlación entre error y dimensión
            correlation = self._calculate_correlation(errors, dim)
            
            # Ajustar peso: si error positivo (sobre-estima), reducir peso
            if correlation > 0:
                params.pesos_iep[dim] = peso * 0.95
            elif correlation < 0:
                params.pesos_iep[dim] = peso * 1.05
        
        # Normalizar suma de pesos
        total = sum(params.pesos_iep.values())
        for dim in params.pesos_iep:
            params.pesos_iep[dim] = params.pesos_iep[dim] / total * 2.815
        
        return params
3.4 Versionador de Parámetros (parameter_versioning.py)
Responsabilidad: Mantener historial completo de parámetros ML.

python
class ParameterVersioning:
    def __init__(self, db_session):
        self.db = db_session
    
    def save_version(self, params: MLParameters, source: str, 
                     errors_trigger: List[PredictionError]) -> str:
        """
        Guarda una nueva versión de parámetros en la BD.
        
        Args:
            params: Nuevos parámetros
            source: 'manual', 'auto_recalibration', 'initial'
            errors_trigger: Errores que motivaron recalibración
        
        Returns:
            version_id: UUID de la nueva versión
        """
        version = MLParametersVersion(
            version=params.version,
            pesos_iep=params.pesos_iep,
            wc=params.wc,
            wa=params.wa,
            gamma_c=params.gamma_c,
            gamma_a=params.gamma_a,
            gamma_a_va_cr=params.gamma_a_va_cr,
            umbral_iep_va=params.umbral_iep_va,
            umbral_iep_ar=params.umbral_iep_ar,
            fuente=source,
            mape_antes=np.mean([e.error_iep_mape for e in errors_trigger]) if errors_trigger else None,
            estado='testing'
        )
        self.db.add(version)
        self.db.commit()
        return version.id
    
    def activate_version(self, version_id: UUID):
        """Activa una versión previamente guardada."""
        # Desactivar versión actual
        self.db.query(MLParametersVersion).update({"estado": "archived"})
        
        # Activar nueva versión
        version = self.db.query(MLParametersVersion).get(version_id)
        version.estado = 'active'
        version.fecha_activacion = datetime.now()
        self.db.commit()
4. Flujo de Recalibración Automática
4.1 Triggers de recalibración
Trigger	Condición	Prioridad	Acción
Temporal	Cada 4 semanas	Normal	Recalibración ligera
Drift detectado	MAPE > 15% por 4 semanas	Alta	Recalibración completa
Nuevo CEAL-SM	Aplicación anual completada	Muy alta	Recalibración total
Manual	Admin solicita	Crítica	Recalibración forzada
4.2 Pipeline completo
python
class FeedbackLoopPipeline:
    def __init__(self, db_session, drift_detector, recalibrator, versioner):
        self.db = db_session
        self.drift_detector = drift_detector
        self.recalibrator = recalibrator
        self.versioner = versioner
    
    def execute(self, org_id: UUID, trigger: str = "scheduled") -> RecalibrationResult:
        """
        Ejecuta el pipeline completo de feedback loop.
        
        Steps:
        1. Detectar drift
        2. Si hay drift, recalibrar
        3. Validar nuevos parámetros
        4. Deployar si mejora
        5. Registrar evento
        """
        logger.info(f"🤖 Iniciando Feedback Loop para org {org_id} (trigger={trigger})")
        
        # Step 1: Detectar drift
        drift_status = self.drift_detector.detect_drift(org_id)
        
        if drift_status == DriftStatus.STABLE and trigger == "scheduled":
            logger.info("✅ Sin drift detectado. No se requiere recalibración.")
            return RecalibrationResult(status="no_action_needed")
        
        # Step 2: Obtener errores recientes
        errors = self._get_recent_errors(org_id, weeks=8)
        
        if len(errors) < 10:
            logger.warning(f"⚠️ Datos insuficientes para recalibración: {len(errors)} errores")
            return RecalibrationResult(status="insufficient_data")
        
        # Step 3: Obtener parámetros actuales
        current_params = MLParameters.get_active()
        
        # Step 4: Recalibrar
        logger.info("📊 Recalibrando parámetros...")
        new_params = self.recalibrator.recalibrate(errors)
        new_params.version = self._generate_version(current_params.version)
        
        # Step 5: Validar (usar últimos 2 errores como test)
        mape_before = np.mean([e.error_iep_mape for e in errors[-4:]])
        mape_after = self._simulate_with_new_params(new_params, errors[-4:])
        improvement = (mape_before - mape_after) / mape_before * 100
        
        logger.info(f"📈 MAPE antes: {mape_before:.2f}%, después: {mape_after:.2f}%, mejora: {improvement:.1f}%")
        
        # Step 6: Decidir deploy o rollback
        if improvement > 5:
            logger.info("✅ Mejora significativa. Deployando nueva versión...")
            version_id = self.versioner.save_version(new_params, trigger, errors)
            self.versioner.activate_version(version_id)
            
            # Notificar
            self._send_notification(org_id, new_params.version, improvement)
            
            return RecalibrationResult(
                status="success",
                version=new_params.version,
                mape_before=mape_before,
                mape_after=mape_after,
                improvement=improvement
            )
        else:
            logger.warning(f"⚠️ Mejora insuficiente ({improvement:.1f}%). No se deploya.")
            return RecalibrationResult(
                status="rejected",
                version=new_params.version,
                mape_before=mape_before,
                mape_after=mape_after,
                improvement=improvement
            )
5. Tablas de Base de Datos
sql
-- Tabla de versionado de parámetros ML
CREATE TABLE ml_parameters_version (
    id UUID PRIMARY KEY,
    version VARCHAR(20) UNIQUE NOT NULL,
    pesos_iep JSON NOT NULL,        -- {"TV": 1.375, "VU": 0.571, ...}
    wc JSON NOT NULL,                -- Pesos crónicos por dimensión
    wa JSON NOT NULL,                -- Pesos agudos por dimensión
    gamma_c FLOAT NOT NULL,
    gamma_a FLOAT NOT NULL,
    gamma_a_va_cr FLOAT NOT NULL,
    umbral_iep_va FLOAT NOT NULL,
    umbral_iep_ar FLOAT NOT NULL,
    fuente VARCHAR(50) NOT NULL,     -- 'initial', 'auto', 'manual'
    mape_antes FLOAT,
    estado VARCHAR(20) DEFAULT 'testing',  -- 'testing', 'active', 'archived'
    fecha_creacion TIMESTAMP,
    fecha_activacion TIMESTAMP,
    created_at TIMESTAMP DEFAULT NOW()
);

-- Tabla de errores de predicción
CREATE TABLE prediction_error (
    id UUID PRIMARY KEY,
    simulacion_id UUID NOT NULL,
    parametro_version VARCHAR(20) NOT NULL,
    iep_predicho FLOAT NOT NULL,
    iep_real FLOAT NOT NULL,
    error_iep_mape FLOAT NOT NULL,
    error_iep_rmse FLOAT,
    error_por_dimension JSON,        -- {"CT": 5.2, "VA": 12.3, ...}
    empresa_id UUID NOT NULL,
    centro_costo_id UUID,
    fecha_prediccion TIMESTAMP,
    fecha_medicion TIMESTAMP,
    estado VARCHAR(20) DEFAULT 'pending',
    created_at TIMESTAMP DEFAULT NOW()
);

-- Tabla de eventos de recalibración
CREATE TABLE ml_recalibration_event (
    id UUID PRIMARY KEY,
    version_anterior VARCHAR(20),
    version_nueva VARCHAR(20) NOT NULL,
    causa VARCHAR(50) NOT NULL,      -- 'scheduled', 'drift', 'manual', 'ceal'
    mape_promedio_trigger FLOAT,
    mejora_porcentaje FLOAT,
    datos_usados_n INTEGER,
    empresas_incluidas INTEGER,
    status VARCHAR(20) DEFAULT 'in_progress',  -- 'in_progress', 'success', 'rollback'
    deployed_at TIMESTAMP,
    notas TEXT,
    created_at TIMESTAMP DEFAULT NOW()
);
6. Endpoints API
Endpoint	Método	Descripción
/api/v1/feedback/validar/{simulacion_id}	POST	Validar predicción contra micropulso
/api/v1/feedback/drift/{org_id}	GET	Detectar drift en organización
/api/v1/feedback/recalibrar/{org_id}	POST	Forzar recalibración manual
/api/v1/feedback/estado/{org_id}	GET	Obtener estado del feedback loop
/api/v1/feedback/parametros	GET	Listar versiones de parámetros
/api/v1/feedback/parametros/activos	GET	Obtener parámetros activos
/api/v1/feedback/parametros/{version}/activar	POST	Activar versión específica
7. Métricas y Alertas
7.1 Métricas a monitorear
Métrica	Descripción	Umbral de alerta
mape_7d	MAPE promedio últimos 7 días	> 15%
mape_30d	MAPE promedio últimos 30 días	> 12%
drift_coefficient	Pendiente de regresión lineal del error	> 0.5
error_std	Desviación estándar del error	> 10%
recalibration_frequency	Frecuencia de recalibraciones	> 1/semana
7.2 Niveles de Alerta
Nivel	Condición	Acción
🟢 Verde	MAPE < 10%	Normal
🟡 Amarillo	MAPE 10-15% o drift detectado	Notificar, programar recalibración
🟠 Naranja	MAPE 15-25% o drift acelerado	Recalibración automática
🔴 Rojo	MAPE > 25%	Alerta crítica, revisión manual
8. Scheduler Automático
python
# backend/tasks/feedback_scheduler.py
from apscheduler.schedulers.background import BackgroundScheduler

scheduler = BackgroundScheduler()

@scheduler.scheduled_job('cron', day_of_week='sun', hour=2)
def weekly_feedback_loop():
    """Ejecuta feedback loop cada domingo a las 2 AM"""
    logger.info("🤖 Ejecutando feedback loop semanal...")
    
    # Obtener todas las organizaciones activas
    orgs = db.query(Organizacion).filter_by(activa=True).all()
    
    for org in orgs:
        try:
            result = feedback_pipeline.execute(org.id, trigger="scheduled")
            if result.status == "success":
                logger.info(f"✅ Recalibración exitosa para {org.id}: v{result.version}")
        except Exception as e:
            logger.error(f"❌ Error en feedback loop para {org.id}: {e}")

@scheduler.scheduled_job('cron', hour='*/6')
def hourly_drift_check():
    """Verifica drift cada 6 horas"""
    # Detección rápida, no recalibración completa
    pass

scheduler.start()
9. Implementación por Fases
Fase	Componente	Esfuerzo	Dependencias
Fase 1	Tablas de BD (ml_parameters_version, prediction_error)	4h	-
Fase 2	PredictionValidator + endpoints de validación	8h	Fase 1
Fase 3	DriftDetector + endpoint de estado	6h	Fase 2
Fase 4	Recalibrator (incremental)	12h	Fase 3
Fase 5	ParameterVersioning + endpoints	8h	Fase 1
Fase 6	FeedbackLoopPipeline completo	10h	Fases 2-5
Fase 7	Scheduler automático	6h	Fase 6
Fase 8	Dashboard de monitoreo ML	8h	Fase 7
Total: 62 horas (~8 días de desarrollo)

10. Diagrama de Estado del Feedback Loop
text
┌─────────────┐
│   MONITOR   │
│   (Siempre) │
└──────┬──────┘
       │
       ▼
┌─────────────┐     ┌─────────────┐
│   STABLE    │────►│   ALERT     │
│   MAPE<10%  │     │  MAPE>15%   │
└─────────────┘     └──────┬──────┘
       ▲                    │
       │                    ▼
       │              ┌─────────────┐
       │              │RECALIBRATING│
       │              │ (Pipeline)  │
       │              └──────┬──────┘
       │                     │
       │            ┌────────┴────────┐
       │            │                 │
       │            ▼                 ▼
       │     ┌─────────────┐   ┌─────────────┐
       │     │  DEPLOYED   │   │  REJECTED   │
       │     │  (mejora)   │   │ (sin mejora)│
       │     └──────┬──────┘   └─────────────┘
       │            │
       └────────────┘
11. Validación del Feedback Loop
11.1 Tests de aceptación
Test	Descripción	Criterio
T1	Detección de drift con datos sintéticos	Drift detectado en < 4 semanas
T2	Recalibración mejora MAPE	Mejora > 10%
T3	Versiones se guardan correctamente	Todas versiones trazables
T4	Rollback funciona	Versión anterior se restaura
T5	Scheduler ejecuta correctamente	Job se ejecuta en horario
11.2 Métricas de éxito
Métrica	Línea base	Objetivo (3 meses)
MAPE promedio	~15%	< 10%
Frecuencia recalibración	0/mes	1-2/mes
Mejora post-recalibración	N/A	> 10%
Tiempo detección drift	∞	< 2 semanas
12. Referencias
KNOWN_GAPS.md - Identificación del gap de feedback loop

INGESTA_DUAL_VoxMi.md - Validación cruzada activo/pasivo

MT_VoxMi_v3.0_TRL3.md - Modelo matemático ABM

TRL4_Protocolo_Validacion_Completa.md - Protocolo de validación

Fin del documento
"@ | Out-File -FilePath "C:\Users\Usuario.vscode\mvp\docs\technical\FEEDBACK_LOOP_ML.md" -Encoding utf8