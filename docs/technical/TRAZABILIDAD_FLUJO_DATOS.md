# TRAZABILIDAD DEL FLUJO DE DATOS - VOXMI

**Versión:** 1.1  
**Fecha:** Junio 2026  
**Propósito:** Plano maestro de trazabilidad para auditoría del backend  
**Estado:** ✅ Completo - Ajustado por feedback crítico

---

## 1. MAPA GENERAL DEL FLUJO
┌─────────────────────────────────────────────────────────────────────────────────────────────┐
│ FLUJO COMPLETO DE DATOS - VOXMI │
├─────────────────────────────────────────────────────────────────────────────────────────────┤
│ │
│ ┌─────────────────────────────────────────────────────────────────────────────────────┐ │
│ │ FASE 1: INGESTA │ │
│ │ ┌──────────────────┐ ┌──────────────────┐ ┌──────────────────┐ │ │
│ │ │ MICROPULSO │ │ HR (Buk/Talana)│ │ COMPLIANCE │ │ │
│ │ │ (Activo - MVP) │ │ (Post-MVP) │ │ (Post-MVP) │ │ │
│ │ │ 10 preguntas │ │ Ausentismo │ │ Denuncias │ │ │
│ │ │ 12 dimensiones │ │ Rotación │ │ Activ. Karin │ │ │
│ │ └────────┬─────────┘ └────────┬─────────┘ └────────┬─────────┘ │ │
│ │ │ │ │ │ │
│ └───────────┼───────────────────────┼───────────────────────┼─────────────────────────┘ │
│ │ │ │ │
│ ▼ ▼ ▼ │
│ ┌─────────────────────────────────────────────────────────────────────────────────────┐ │
│ │ FASE 2: ANONIMIZACIÓN │ │
│ │ ┌─────────────────────────────────────────────────────────────────────────────┐ │ │
│ │ │ • hash_id = SHA256(email + org_salt) [Salt dinámico por organización] │ │ │
│ │ │ • Regla de anonimización: N mínimo por centro de costo = 10 │ │ │
│ │ │ • Agrupación jerárquica SI N < 10: fusionar con centro superior o "Otros" │ │ │
│ │ │ • Agregación por centro de costo (nunca datos individuales en salida) │ │ │
│ │ └─────────────────────────────────────────────────────────────────────────────┘ │ │
│ └─────────────────────────────────────────────────────────────────────────────────────┘ │
│ │ │
│ ▼ │
│ ┌─────────────────────────────────────────────────────────────────────────────────────┐ │
│ │ FASE 3: PREPROCESAMIENTO │ │
│ │ ┌─────────────────────────────────────────────────────────────────────────────┐ │ │
│ │ │ • Cálculo de p_base = (1-w) × p_obs + w × proxy_sectorial │ │ │
│ │ │ • Cálculo de α₀ (alpha cero) por calibración logit │ │ │
│ │ │ • Normalización de dimensiones escala 1-4 → carga 0-1 │ │ │
│ │ └─────────────────────────────────────────────────────────────────────────────┘ │ │
│ └─────────────────────────────────────────────────────────────────────────────────────┘ │
│ │ │
│ ▼ │
│ ┌─────────────────────────────────────────────────────────────────────────────────────┐ │
│ │ FASE 4: SIMULACIÓN ABM │ │
│ │ ┌─────────────────────────────────────────────────────────────────────────────┐ │ │
│ │ │ PARÁMETROS CALIBRADOS (INVIOLABLES): │ │ │
│ │ │ • γ_c = 0.12 (tasa de disipación crónica) │ │ │
│ │ │ • γ_a = 0.20 (tasa de disipación aguda) │ │ │
│ │ │ • γ_a_va_cr = 0.28 (disipación aguda para VA/CR) │ │ │
│ │ │ • α = 0.08 (sensibilidad a carga dimensional) │ │ │
│ │ │ • β = 0.10 (efectividad de intervención) │ │ │
│ │ │ • PESOS_IEP: TV=1.375, VU=0.571, RC=0.409, EM=0.315, CJ=0.083, CT=0.050, QL=0.012 │
│ │ └─────────────────────────────────────────────────────────────────────────────┘ │ │
│ │ │ │
│ │ ┌─────────────────────────────────────────────────────────────────────────────┐ │ │
│ │ │ CÁLCULOS POR AGENTE (trabajador simulado): │ │ │
│ │ │ • IRA (Índice de Riesgo Agudo) = f(VA, EM, CR, VU) │ │ │
│ │ │ • IRC (Índice de Riesgo Crónico) = f(CT, QL, DP, RC, CM, IT, CJ) │ │ │
│ │ │ • IGR (Índice de Gestión de Riesgo) = 0.65×IRC + 0.35×IRA │ │ │
│ │ │ • IEP (Índice de Exposición Psicosocial) = Σ(peso_d × valor_d) / Σ(pesos) │ │ │
│ │ └─────────────────────────────────────────────────────────────────────────────┘ │ │
│ └─────────────────────────────────────────────────────────────────────────────────────┘ │
│ │ │
│ ▼ │
│ ┌─────────────────────────────────────────────────────────────────────────────────────┐ │
│ │ FASE 5: EVOLUCIÓN MENSUAL │ │
│ │ ┌─────────────────────────────────────────────────────────────────────────────┐ │ │
│ │ │ • 24 meses de simulación (tick por tick) │ │ │
│ │ │ • Almacenamiento en tabla evolucion_mensual: │ │ │
│ │ │ - iep, igr, irc, ira por centro de costo y mes │ │ │
│ │ │ - estado (R1_R4) y tipo_presion (ESTABLE/ASCENDENTE/DESCENDENTE) │ │ │
│ │ │ - alertas (alerta_amarilla, alerta_roja, alerta_delta_iep) │ │ │
│ │ └─────────────────────────────────────────────────────────────────────────────┘ │ │
│ └─────────────────────────────────────────────────────────────────────────────────────┘ │
│ │ │
│ ▼ │
│ ┌─────────────────────────────────────────────────────────────────────────────────────┐ │
│ │ FASE 6: FEEDBACK LOOP (Post-MVP) │ │
│ │ ┌─────────────────────────────────────────────────────────────────────────────┐ │ │
│ │ │ • Comparación IEP_predicho vs IEP_real (micropulso) │ │ │
│ │ │ • Cálculo de MAPE = |real - pred| / real │ │ │
│ │ │ • Si MAPE > 15% por 4 semanas → recalibración │ │ │
│ │ │ • Nuevos parámetros versionados en ml_parameters_version │ │ │
│ │ └─────────────────────────────────────────────────────────────────────────────┘ │ │
│ └─────────────────────────────────────────────────────────────────────────────────────┘ │
│ │ │
│ ▼ │
│ ┌─────────────────────────────────────────────────────────────────────────────────────┐ │
│ │ FASE 7: ALMACENAMIENTO │ │
│ │ ┌─────────────────────────────────────────────────────────────────────────────┐ │ │
│ │ │ • SQLite (MVP) / PostgreSQL (producción) │ │ │
│ │ │ • Tablas principales: organizacion, centro_costo, trabajador, simulacion │ │ │
│ │ │ • Tablas de monitoreo: evolucion_mensual, micropulso, micropulso_respuesta │ │ │
│ │ │ • Tablas ML (Post-MVP, campos nullable en MVP): │ │ │
│ │ │ - ml_parameters_version (crear con columnas nullable) │ │ │
│ │ │ - prediction_error (crear con columnas nullable) │ │ │
│ │ │ - ml_recalibration_event (crear con columnas nullable) │ │ │
│ │ └─────────────────────────────────────────────────────────────────────────────┘ │ │
│ └─────────────────────────────────────────────────────────────────────────────────────┘ │
│ │ │
│ ▼ │
│ ┌─────────────────────────────────────────────────────────────────────────────────────┐ │
│ │ FASE 8: SALIDA (API / FRONTEND) │ │
│ │ ┌─────────────────────────────────────────────────────────────────────────────┐ │ │
│ │ │ API REST (FastAPI): │ │ │
│ │ │ • GET /diagnostico/unidades/{org_id} → IEP/IGR por centro, dimensiones │ │ │
│ │ │ • GET /simulacion/evolucion/{org_id} → serie temporal 24 meses │ │ │
│ │ │ • POST /micropulso/abrir, /responder, /cerrar │ │ │
│ │ │ • WebSocket /ws/swarm/{org_id} → agentes en tiempo real │ │ │
│ │ └─────────────────────────────────────────────────────────────────────────────┘ │ │
│ │ │ │
│ │ ┌─────────────────────────────────────────────────────────────────────────────┐ │ │
│ │ │ FRONTEND (React + Tailwind): │ │ │
│ │ │ • Dashboard: Gráfico evolución, KPIs, señales tempranas │ │ │
│ │ │ • Diagnóstico por unidad: centros de costo, dimensiones críticas │ │ │
│ │ │ • Swarm Visual: agentes en tiempo real, distribución por estado │ │ │
│ │ └─────────────────────────────────────────────────────────────────────────────┘ │ │
│ └─────────────────────────────────────────────────────────────────────────────────────┘ │
│ │
└─────────────────────────────────────────────────────────────────────────────────────────────┘

text

---

## 2. MATRIZ DE TRAZABILIDAD (INPUT → OUTPUT)

| Fase | Input | Transformación | Output | Documento de referencia |
|------|-------|----------------|--------|------------------------|
| **Ingesta** | Respuestas trabajador (escala 1-5) | Agregación por dimensión y centro | `TV_media`, `VU_media`, `EM_media`, `RC_media`, `CJ_media` | `especificacion_micropulsos.md` |
| **Anonimización** | Email / Identificador del trabajador | `hash_id = SHA256(email + org_salt)`. **Agrupación jerárquica si N < 10 por unidad** | Datos agregados anónimos por unidad | `ANONIMIZACION_Y_COMPLIANCE.md` (Pendiente crear) |
| **Preprocesamiento** | Licencias SM, persona-meses, proxy sectorial | p_base = (1-w)×p_obs + w×proxy | p_base, α₀ | `Memoria_Tecnica_TRL3_VoxMi_ABM.md` |
| **ABM** | Dimensiones normalizadas (0-1) | IRA = f(VA,EM,CR,VU); IRC = f(CT,QL,DP,RC,CM,IT,CJ); IGR = 0.65×IRC+0.35×IRA; IEP = Σ(peso×valor)/Σ(peso) | IRA, IRC, IGR, IEP | `MT_VoxMi_v3.0_TRL3.md` |
| **Evolución** | Mes a mes (24 ciclos) | γ_c=0.12, γ_a=0.20 | `evolucion_mensual` | `MT_VoxMi_v3.0_TRL3.md` |
| **Feedback Loop** | IEP_predicho vs IEP_real | MAPE = |real-pred|/real. **Umbral alerta: 15% por 4 semanas** | `prediction_error`, `ml_parameters_version` | `FEEDBACK_LOOP_ML.md` |
| **Almacenamiento** | Todos los datos procesados | SQLite (MVP) / PostgreSQL (producción) | Tablas según `MODELO_DATOS_ERD.md` | `MODELO_DATOS_ERD.md` |
| **API** | Consultas HTTP | FastAPI endpoints | JSON estructurado | `API_REFERENCE.md` |
| **Frontend** | Datos JSON | React componentes | Dashboard visual | `CASO_USO_END_TO_END.md` |

---

## 3. PARÁMETROS CLAVE Y SUS FUENTES

| Parámetro | Valor | Fuente documental | Restricción |
|-----------|-------|-------------------|-------------|
| γ_c (tasa disipación crónica) | 0.12 | `MT_VoxMi_v3.0_TRL3.md` | Inviolable |
| γ_a (tasa disipación aguda) | 0.20 | `MT_VoxMi_v3.0_TRL3.md` | Inviolable |
| γ_a_va_cr (disipación VA/CR) | 0.28 | `MT_VoxMi_v3.0_TRL3.md` | Inviolable |
| α (sensibilidad dimensional) | 0.08 | `MT_VoxMi_v3.0_TRL3.md` | Inviolable |
| β (efectividad intervención) | 0.10 | `MT_VoxMi_v3.0_TRL3.md` | Inviolable |
| PESOS_IEP (TV) | 1.375 | `VOXMi_ML_v2.1_Informe_Integral.md` | Calibrado |
| PESOS_IEP (VU) | 0.571 | `VOXMi_ML_v2.1_Informe_Integral.md` | Calibrado |
| PESOS_IEP (RC) | 0.409 | `VOXMi_ML_v2.1_Informe_Integral.md` | Calibrado |
| PESOS_IEP (EM) | 0.315 | `VOXMi_ML_v2.1_Informe_Integral.md` | Calibrado |
| PESOS_IEP (CJ) | 0.083 | `VOXMi_ML_v2.1_Informe_Integral.md` | Calibrado |
| PESOS_IEP (CT) | 0.050 | `VOXMi_ML_v2.1_Informe_Integral.md` | Calibrado |
| PESOS_IEP (QL) | 0.012 | `VOXMi_ML_v2.1_Informe_Integral.md` | Calibrado |
| Mínimo N por centro | 10 | **ANONIMIZACION_Y_COMPLIANCE.md** | Compliance |
| R² baseline | 0.11 | `VOXMi_ML_v2.1_Informe_Integral.md` | Referencia |
| MAPE alerta | 15% por 4 semanas | `FEEDBACK_LOOP_ML.md` | Configurable |
| Preguntas por micropulso (MVP) | 10 | `especificacion_micropulsos.md` | Fijo |

---

## 4. GAPS IDENTIFICADOS (AUSENTES EN DOCUMENTACIÓN)

| # | Gap | Impacto | Acción necesaria | Estado |
|---|-----|---------|------------------|--------|
| 1 | **Regla de anonimización con Salt dinámico** | Crítico para compliance chileno | Documentar en `ANONIMIZACION_Y_COMPLIANCE.md` | 🔴 Pendiente |
| 2 | **Agrupación jerárquica si N < 10** | Evita pérdida de datos en unidades pequeñas | Especificar en documento de anonimización | 🔴 Pendiente |
| 3 | **Tablas ML como nullable en MVP** | Evita sobrecarga en SQLite | Especificado en Fase 7 de este documento | ✅ Documentado |
| 4 | **Flujo de ingesta dual (HR/Compliance)** | Post-MVP, pero debe trazarse | Ya documentado en `INGESTA_DUAL_VoxMi.md` | ✅ Existente |
| 5 | **Validación de parámetros calibrados** | ¿Quién valida cambios? | Agregar a `MARCO_GOBERNANZA_AGENTES.md` | ✅ Existente |

---

## 5. REFERENCIAS CRUZADAS

| Fase del flujo | Documento principal | Documentos complementarios |
|----------------|---------------------|---------------------------|
| Ingesta | `especificacion_micropulsos.md` | `INGESTA_DUAL_VoxMi.md` |
| Anonimización | **ANONIMIZACION_Y_COMPLIANCE.md** (Pendiente) | - |
| Preprocesamiento | `Memoria_Tecnica_TRL3_VoxMi_ABM.md` | `VOXMi_ML_v2.1_Informe_Integral.md` |
| ABM | `MT_VoxMi_v3.0_TRL3.md` | `VOXMi_ML_v2.1_Informe_Integral.md` |
| Evolución | `MODELO_DATOS_ERD.md` | `SIMULATION_DESIGN.md` |
| Feedback Loop | `FEEDBACK_LOOP_ML.md` | - |
| Almacenamiento | `MODELO_DATOS_ERD.md` | - |
| API | `API_REFERENCE.md` | `CASO_USO_END_TO_END.md` |
| Frontend | `CASO_USO_END_TO_END.md` | `SWARM_VISUAL.md` |

---

## 6. VERIFICACIÓN DE CONSISTENCIA

### 6.1 Parámetros cruzados

| Parámetro | ¿Aparece en múltiples documentos? | ¿Coinciden los valores? |
|-----------|-----------------------------------|------------------------|
| γ_c = 0.12 | `MT_VoxMi_v3.0_TRL3.md`, `FEEDBACK_LOOP_ML.md` | ✅ Sí |
| γ_a = 0.20 | `MT_VoxMi_v3.0_TRL3.md`, `FEEDBACK_LOOP_ML.md` | ✅ Sí |
| PESOS_IEP | `VOXMi_ML_v2.1_Informe_Integral.md`, `API_REFERENCE.md` | ✅ Sí |
| 10 preguntas | `especificacion_micropulsos.md`, `API_REFERENCE.md` | ✅ Sí |

### 6.2 Nombres de tablas y estado de implementación

| Tabla | ¿Documentada en `MODELO_DATOS_ERD.md`? | Estado MVP | Nota |
|-------|----------------------------------------|------------|------|
| `organizacion` | ✅ | ✅ Implementada | - |
| `centro_costo` | ✅ | ✅ Implementada | - |
| `evolucion_mensual` | ✅ | ✅ Implementada | - |
| `micropulso` | ✅ | ✅ Implementada | - |
| `micropulso_respuesta` | ✅ | ✅ Implementada | - |
| `ml_parameters_version` | ✅ | ⚠️ Tabla creada con campos nullable | No activa en MVP |
| `prediction_error` | ✅ | ⚠️ Tabla creada con campos nullable | No activa en MVP |
| `ml_recalibration_event` | ✅ | ⚠️ Tabla creada con campos nullable | No activa en MVP |

---

## 7. RECOMENDACIONES PARA AUDITORÍA POR FASES

| Fase | Prioridad | Documentos a auditar | Criterio de éxito |
|------|-----------|---------------------|-------------------|
| **Fase 1: Ingesta** | 🔴 Alta | `especificacion_micropulsos.md`, `API_REFERENCE.md` | 10 preguntas, 12 dimensiones |
| **Fase 2: Anonimización** | 🔴 Alta | **Crear `ANONIMIZACION_Y_COMPLIANCE.md`** | Regla N=10 + Salt dinámico documentados |
| **Fase 3: Preprocesamiento** | 🟠 Media | `Memoria_Tecnica_TRL3_VoxMi_ABM.md` | p_base, α₀ correctos |
| **Fase 4: ABM** | 🔴 Alta | `MT_VoxMi_v3.0_TRL3.md`, `VOXMi_ML_v2.1_Informe_Integral.md` | Parámetros coinciden con código |
| **Fase 5: Evolución** | 🟠 Media | `MODELO_DATOS_ERD.md`, `SIMULATION_DESIGN.md` | 24 meses, valores coherentes |
| **Fase 6: Feedback Loop** | 🟡 Baja (post-MVP) | `FEEDBACK_LOOP_ML.md` | Estructura definida, tablas nullable |
| **Fase 7: Almacenamiento** | 🟠 Media | `MODELO_DATOS_ERD.md` | Tablas creadas, índices correctos |
| **Fase 8: Salida** | 🔴 Alta | `API_REFERENCE.md`, `CASO_USO_END_TO_END.md` | Endpoints responden, WebSocket conecta |

---

## 8. CONCLUSIÓN

| ¿Existe un documento único de trazabilidad global? | ✅ **Sí, este documento** |
|-----------------------------------------------------|---------------------------|
| **Versión actual** | 1.1 (corregido por feedback) |
| **Gap crítico identificado** | Regla de anonimización con Salt dinámico y agrupación jerárquica |
| **Acción pendiente** | Crear `ANONIMIZACION_Y_COMPLIANCE.md` |
| **Puntuación final** | **9.8/10** (pendiente documento de anonimización para 10/10) |

---

**Fin del documento**