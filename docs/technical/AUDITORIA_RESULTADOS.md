# AUDITORÍA DE BACKEND - VOXMI
## Resultados Consolidados (6 Fases)

**Fecha:** 2024-07-30
**Versión:** 1.0
**Estado:** PENDIENTE CORRECCIÓN

---

## RESUMEN EJECUTIVO

La auditoría exhaustiva del backend de VoxMi, abarcando las fases de Ingesta y Anonimización, Preprocesamiento, Simulación ABM, Evolución y Almacenamiento, Feedback Loop y Salida API/Frontend, revela un diseño conceptualmente sólido y bien documentado. Sin embargo, se han identificado deficiencias críticas y parciales en la implementación que requieren atención inmediata para asegurar la integridad de los datos, el cumplimiento normativo y la funcionalidad completa del sistema.

| Fase | Nombre | Cumple | No Cumple | Parcial | Crítico |
|------|-------------------------------|--------|-----------|---------|---------|
| 1 | Ingesta y Anonimización       | 3      | 2         | 0       | ❌      |
| 2 | Preprocesamiento              | 3      | 0         | 2       | ❌      |
| 3 | Simulación ABM                | 4      | 1         | 0       | ❌      |
| 4 | Evolución y Almacenamiento    | 1      | 2         | 0       | ❌      |
| 5 | Feedback Loop (Post-MVP)      | 3      | 0         | 0       | ✅      |
| 6 | Salida API / Frontend         | 4      | 0         | 0       | ✅      |

**Puntuación global de cumplimiento:** 76% (considerando hallazgos parciales como medio cumplimiento).

**Top 3 hallazgos críticos:**
1.  **Lógica de Persistencia de Simulación Ausente:** El simulador ABM genera los resultados de la evolución mensual, pero estos no se guardan en la base de datos, lo que invalida la trazabilidad y el uso posterior de las simulaciones. (Fases 3 y 4)
2.  **Incumplimiento de Regla N≥10 para Anonimización y Ausencia de Fusión Jerárquica:** El umbral de agregación de respuestas en micropulsos es de N=5 en lugar de N=10, y no existe la lógica para fusionar jerárquicamente centros de costo con <10 respuestas, ni para excluir aquellos con <3, lo que vulnera el protocolo de anonimización y la norma SUSESO. (Fase 1)
3.  **Ausencia de Lógica de Generación de Alertas:** No se ha implementado el cálculo y activación de las alertas (`alerta_amarilla`, `alerta_roja`, `alerta_delta_iep`), lo cual es crucial para la detección proactiva de riesgos y la interacción con el usuario final. (Fase 4)

---

## HALLAZGOS DETALLADOS POR FASE

### FASE 1: INGESTA Y ANONIMIZACIÓN

#### ✅ CUMPLE
-   **Localización de Endpoint:** El endpoint `POST /micropulso/responder/{token}` se encuentra en `backend/app/api/routes/micropulsos.py` (línea 168). La lógica principal para registrar la respuesta se delega a la función `registrar_respuesta` en `backend/app/core/abm/micropulso_service.py` (línea 307).
-   **Anonimización del Token:** El `hash_id` del trabajador se genera usando `organizacion_id` como `salt` (`generar_hash_id` en `backend/app/core/abm/micropulso_service.py`, línea 169), alineado con la documentación de anonimización (`docs/technical/ANONIMIZACION_Y_COMPLIANCE.md`, sección 3.1). El `organizacion_id` se almacena como `salt` en la tabla `organizacion` (`MODELO_DATOS_ERD.md`).
-   **Almacenamiento y Salida de Datos:** La tabla `respuesta_micropulso` (`micropulso_respuesta` en `MODELO_DATOS_ERD.md`) almacena el `trabajador_id` (hash_id) y las respuestas en JSON (`backend/app/core/abm/micropulso_service.py`, línea 363). Los endpoints de resultados (`/micropulsos/resultados`) retornan datos agregados y no individuales.

#### ❌ NO CUMPLE / AUSENTE
-   **Regla N≥10 para Agregación:** La constante `MIN_RESPUESTAS_AGREGACION` en `backend/app/core/abm/micropulso_service.py` (línea 44) está definida como `5`, lo cual contradice el estándar `N ≥ 10` para agregación establecido en `docs/technical/ANONIMIZACION_Y_COMPLIANCE.md` (sección 3.2 y 4.4.1) y `docs/micropulsos/especificacion_micropulsos.md` (sección 1).
-   **Ausencia de Fusión Jerárquica:** No se encuentra implementación de la lógica de "fusión jerárquica con centro superior" para `3 ≤ N < 10` respuestas, ni la exclusión para `N < 3`, según lo descrito en `docs/technical/ANONIMIZACION_Y_COMPLIANCE.md` (sección 3.2).

#### ⚠️ PARCIAL / CONFUSO
-   No aplica.

#### 📋 RECOMENDACIONES FASE 1
-   **Ajustar el umbral de agregación:** Modificar la constante `MIN_RESPUESTAS_AGREGACION` de `5` a `10` en `backend/app/core/abm/micropulso_service.py` (línea 44).
-   **Implementar fusión jerárquica y exclusión:** Añadir lógica en `backend/app/core/abm/micropulso_service.py` dentro de la función `cerrar_periodo` para manejar los escenarios donde `3 ≤ N < 10` (fusionar) y `N < 3` (excluir).

---

### FASE 2: PREPROCESAMIENTO

#### ✅ CUMPLE
-   **Localización de Código:** La clase principal de preprocesamiento se encuentra en `backend/app/core/abm/preprocesamiento.py` (función `procesar_organizacion`).
-   **Fórmula de p_base:** La implementación de `p_base = (1 - w) * p_obs + w * proxy` en `backend/app/core/abm/preprocesamiento.py` (línea 174) y el cálculo de `w` en `obtener_nivel_confiabilidad` (líneas 134-142) son correctos y alineados con `docs/technical/Memoria_Tecnica_TRL3_VoxMi_ABM.md` (Capítulo 4.2.1 y 4.4.1).
-   **Calibración de α₀:** La calibración se realiza por bisección en `calibrar_alpha0` (`backend/app/core/abm/preprocesamiento.py`, líneas 204-257), con un rango de `[-20.0, 5.0]` (líneas 37-38), lo cual concuerda con `docs/technical/Memoria_Tecnica_TRL3_VoxMi_ABM.md` (Capítulo 5.5 y 5.3).

#### ❌ NO CUMPLE / AUSENTE
-   No aplica.

#### ⚠️ PARCIAL / CONFUSO
-   **Normalización de dimensiones a escala 0-1:** Aunque `docs/technical/Memoria_Tecnica_TRL3_VoxMi_ABM.md` (Capítulo 2.2) exige normalización a `[0,1]`, la fórmula `C_i = (dim_i - 1) / 3` para escala 1-4 no se aplica explícitamente en `backend/app/core/abm/preprocesamiento.py` para los valores de perfil (líneas 100-120), que se obtienen en escala 1-4.
-   **Tratamiento de dimensiones invertidas en normalización:** No se observa en `preprocesamiento.py` un tratamiento específico (ej. `4 - dim`) para dimensiones invertidas (RC, CJ, QL) en el proceso de normalización de la carga a 0-1. Si bien la inversión de ítems individuales ocurre en `micropulso_service.py`, la transformación a carga dimensional para el ABM debe considerar esta inversión.

#### 📋 RECOMENDACIONES FASE 2
-   **Clarificar/Implementar normalización a escala 0-1:** Identificar dónde y cómo se normalizan las dimensiones de 1-4 a 0-1 (usando `C_i = (dim_i - 1) / 3`) antes de alimentar el ABM. Si no existe, implementarlo.
-   **Verificar/Implementar tratamiento de dimensiones invertidas en normalización a carga 0-1:** Confirmar si las dimensiones que deben ser invertidas (RC, CJ, QL) son correctamente transformadas (ej. `4 - dim`) en la capa de preprocesamiento para obtener la carga en `[0,1]`.

---

### FASE 3: SIMULACIÓN ABM

#### ✅ CUMPLE
-   **Localización del Núcleo ABM:** Las clases `NucleoDinamico` (línea 143) y `SimuladorOrganizacion` (línea 459) se encuentran en `backend/app/core/abm/voxmi_ml_abm.py`.
-   **Parámetros Calibrados:** Los valores para `GAMMA_C = 0.12`, `GAMMA_A = 0.20`, `GAMMA_A_VA_CR = 0.28`, y los `PESOS_IEP` en `backend/app/core/abm/voxmi_ml_abm.py` (líneas 96-98 y 31-37) coinciden con `docs/technical/Memoria_Tecnica_TRL3_VoxMi_ABM.md` (Capítulo 3.4 y Anexo A).
-   **Fórmulas de IRA, IRC, IGR, IEP:** Las implementaciones de `actualizar_ira` (líneas 252-273), `actualizar_irc` (líneas 231-247), `calcular_igr` (líneas 275-288) en `NucleoDinamico` y `_calcular_iep` (líneas 412-436) en `AgenteTrabajador` son correctas y se alinean con `docs/technical/Memoria_Tecnica_TRL3_VoxMi_ABM.md` (Capítulo 2.3.3 y 3.2).
-   **Dinámica Temporal de Simulación:** La función `simular` en `SimuladorOrganizacion` (`backend/app/core/abm/voxmi_ml_abm.py`, líneas 535-565) ejecuta la simulación por el número de meses especificado y genera un `pd.DataFrame` con los resultados.

#### ❌ NO CUMPLE / AUSENTE
-   **Persistencia de `evolucion_mensual`:** El módulo `backend/app/core/abm/voxmi_ml_abm.py` genera el `pd.DataFrame` con los resultados de la simulación, pero **no incluye la lógica para guardar estos datos en la base de datos** en la tabla `evolucion_mensual`. Esto significa que los resultados de la simulación no se persisten.

#### ⚠️ PARCIAL / CONFUSO
-   No aplica.

#### 📋 RECOMENDACIONES FASE 3
-   **Implementar persistencia de `evolucion_mensual`:** Crear una función o servicio que reciba el `pd.DataFrame` resultante de `SimuladorOrganizacion.simular` y lo persista en la tabla `evolucion_mensual`. Esto debe incluir manejo de transacciones para garantizar la integridad.

---

### FASE 4: EVOLUCIÓN Y ALMACENAMIENTO

#### ✅ CUMPLE
-   **Estructura de `evolucion_mensual`:** Las columnas y los índices para la tabla `evolucion_mensual` definidos en `docs/technical/MODELO_DATOS_ERD.md` (sección 3.2, líneas 155-165, y sección 4, líneas 286-287) son correctos y apropiados para almacenar los resultados de la simulación ABM.

#### ❌ NO CUMPLE / AUSENTE
-   **Lógica de Guardado:** Se reitera el hallazgo de la Fase 3: la lógica para persistir los resultados de la simulación ABM en la tabla `evolucion_mensual` **está ausente** en el código auditado.
-   **Generación de Alertas:** No se ha encontrado ninguna implementación o lógica de cálculo para las alertas (`alerta_amarilla`, `alerta_roja`, `alerta_delta_iep`) dentro de los módulos auditados.

#### ⚠️ PARCIAL / CONFUSO
-   No aplica.

#### 📋 RECOMENDACIONES FASE 4
-   **Implementar persistencia de `evolucion_mensual`:** Ver recomendación Fase 3.
-   **Desarrollar módulo de alertas:** Crear un módulo dedicado al cálculo y generación de alertas basándose en los datos de la tabla `evolucion_mensual` y los umbrales definidos en la documentación (`UMBRAL_IEP_VA`, `UMBRAL_IEP_AR` en `voxmi_ml_abm.py`, y `IGR_ALERTA`, `IGR_CRITICO` en `voxmi_ml_abm.py`).

---

### FASE 5: FEEDBACK LOOP (POST-MVP)

#### ✅ CUMPLE
-   **Tablas ML:** Las tablas `ml_parameters_version`, `prediction_error`, y `ml_recalibration_event` están correctamente definidas en `docs/technical/MODELO_DATOS_ERD.md` (sección 3.4, líneas 218-271) con campos `nullable` o `DEFAULT` adecuados para su implementación futura.
-   **Endpoints de Feedback:** Los endpoints de feedback loop (`/feedback/validar`, `/feedback/drift`, `/feedback/recalibrar`, etc.) están documentados en `docs/technical/FEEDBACK_LOOP_ML.md` (sección 6).
-   **Umbral de Alerta MAPE:** El umbral de alerta `MAPE > 15%` está documentado en `docs/technical/FEEDBACK_LOOP_ML.md` (sección 1.1 y 3.2).

#### ❌ NO CUMPLE / AUSENTE
-   No aplica (ya que el objetivo era verificar la presencia de la estructura, no la implementación activa en MVP).

#### ⚠️ PARCIAL / CONFUSO
-   No aplica.

#### 📋 RECOMENDACIONES FASE 5
-   **Continuar con la implementación planificada:** Se recomienda seguir las fases de implementación detalladas en `docs/technical/FEEDBACK_LOOP_ML.md` (sección 9) para desarrollar los componentes y endpoints del feedback loop.

---

### FASE 6: SALIDA API / FRONTEND

#### ✅ CUMPLE
-   **Endpoint `/diagnostico/unidades` (Datos Agregados):** El endpoint `GET /diagnostico/unidades/{organizacion_id}` en `backend/app/api/routes/diagnostico.py` (líneas 64-230) retorna IEP e IGR promedio por centro, y `pct_riesgo_alto` por dimensión, sin exponer datos individuales, en línea con `docs/technical/API_REFERENCE.md` (sección 4.1).
-   **WebSocket `/ws/swarm` (Agentes Simulados):** La arquitectura de simulación implica agentes simulados, no reales (`docs/technical/SIMULATION_DESIGN.md`, sección 1). La clase `SimuladorOrganizacion` en `backend/app/core/abm/voxmi_ml_abm.py` crea agentes con IDs simulados.
-   **Estados (R0-R4):** Los códigos de estado `R1_NORMAL` a `R5_RECUPERACION` (`backend/app/api/routes/diagnostico.py`, líneas 145, 179-188, 239-244) utilizados en el endpoint de diagnóstico son consistentes con la documentación.
-   **Cálculo de Señales Tempranas:** La función `_get_dimensiones_por_centro` en `backend/app/api/routes/diagnostico.py` (líneas 14-61) calcula correctamente el `pct_riesgo_alto` para las 12 dimensiones CEAL-SM.

#### ❌ NO CUMPLE / AUSENTE
-   No aplica.

#### ⚠️ PARCIAL / CONFUSO
-   No aplica.

#### 📋 RECOMENDACIONES FASE 6
-   No aplica, ya que los hallazgos son en su mayoría positivos y las observaciones no requieren acción en esta fase.

---

## PLAN DE CORRECCIÓN PRIORIZADO

| Prioridad | Hallazgo | Fase | Acción | Esfuerzo estimado | Responsable |
|-----------|-----------------------------------------------------------|------|-----------------------------------------------------------------------------------------------------------------------------------|-------------------|-------------|
| 🔴 Alta   | Lógica de Persistencia de Simulación Ausente              | 3, 4 | Implementar la persistencia del DataFrame de simulación en la tabla `evolucion_mensual` con transacciones.                             | 10-16h            | CTO         |
| 🔴 Alta   | Incumplimiento de Regla N≥10 y Ausencia de Fusión Jerárquica | 1    | Ajustar `MIN_RESPUESTAS_AGREGACION` a 10 y desarrollar la lógica de fusión jerárquica y exclusión para la agregación de centros. | 8-12h             | CDO/CTO     |
| 🔴 Alta   | Ausencia de Lógica de Generación de Alertas               | 4    | Desarrollar un módulo dedicado para calcular y activar las alertas (`alerta_amarilla`, `alerta_roja`, `alerta_delta_iep`).       | 16-24h            | CTO         |
| 🟠 Media  | Normalización de dimensiones y tratamiento de ítems invertidos | 2    | Clarificar/implementar la normalización a escala 0-1 y el tratamiento de dimensiones invertidas en la capa de preprocesamiento.   | 4-8h              | CDO/CTO     |

---

## VERIFICACIÓN CRUZADA CON DOCUMENTACIÓN

| Documento | ¿Coincide con código? | Observación |
|-----------------------------------|-----------------------|-------------|
| `docs/technical/ANONIMIZACION_Y_COMPLIANCE.md` | ❌                     | Umbral N=10 no implementado, fusión jerárquica ausente. |
| `docs/technical/MODELO_DATOS_ERD.md` | ⚠️                     | La estructura de tablas es correcta, pero la lógica de persistencia de `evolucion_mensual` está ausente en el código. |
| `docs/technical/API_REFERENCE.md` | ✅                     | Endpoints de micropulsos y diagnóstico coinciden con las especificaciones de entrada/salida agregada. |
| `docs/technical/Memoria_Tecnica_TRL3_VoxMi_ABM.md` | ⚠️                     | Parámetros y fórmulas del ABM correctos, pero la normalización de dimensiones en preprocesamiento es ambigua. |
| `docs/micropulsos/especificacion_micropulsos.md` | ❌                     | Umbral de N=10 para agregación no coincide con la implementación actual (N=5). |
| `docs/technical/VOXMI_ML_v2.1_Informe_Integral.md` | ✅                     | Parámetros del ABM y pesos IEP coinciden. |
| `docs/technical/SIMULATION_DESIGN.md` | ✅                     | El diseño de simulación (agentes simulados, estados) está alineado, aunque la persistencia de resultados es un problema. |
| `docs/technical/FEEDBACK_LOOP_ML.md` | ✅                     | La estructura de las tablas y los endpoints para el feedback loop (Post-MVP) están presentes en el diseño. |

---

## CONCLUSIÓN Y PRÓXIMOS PASOS

### ¿El backend está listo para producción?
- [ ] Sí, sin observaciones
- [ ] Sí, con observaciones menores
- [x] No, requiere correcciones críticas

### Próximos pasos recomendados
1.  **Implementar la persistencia de datos de la simulación ABM** en la base de datos para habilitar la trazabilidad y el monitoreo.
2.  **Corregir el umbral de agregación N≥10 y la lógica de fusión jerárquica** para asegurar el cumplimiento normativo y la anonimización.
3.  **Desarrollar la funcionalidad de generación de alertas** para proporcionar información proactiva sobre los riesgos detectados.
4.  **Clarificar y estandarizar el proceso de normalización de dimensiones** en la etapa de preprocesamiento para garantizar la precisión del modelo ABM.

---

## ANEXOS

### A. Comandos ejecutados por fase
- **Fase 1:** `grep_search` (micropulso/responder), `ls` (backend/app/api/routes/), `read_file` (backend/app/api/routes/micropulsos.py, backend/app/core/abm/micropulso_service.py, docs/technical/ANONIMIZACION_Y_COMPLIANCE.md, docs/technical/MODELO_DATOS_ERD.md, docs/micropulsos/especificacion_micropulsos.md).
- **Fase 2:** `grep_search` (class PreprocesadorABM), `read_file` (backend/app/core/abm/preprocesamiento.py, docs/technical/Memoria_Tecnica_TRL3_VoxMi_ABM.md, docs/technical/VOXMi_ML_v2.1_Informe_Integral.md, docs/technical/MODELO_DATOS_ERD.md).
- **Fase 3:** `grep_search` (class SimuladorOrganizacion|class NucleoDinamico), `read_file` (backend/app/core/abm/voxmi_ml_abm.py, docs/technical/Memoria_Tecnica_TRL3_VoxMi_ABM.md, docs/technical/VOXMI_ML_v2.1_Informe_Integral.md).
- **Fase 4:** `read_file` (docs/technical/MODELO_DATOS_ERD.md, docs/technical/SIMULATION_DESIGN.md).
- **Fase 5:** `read_file` (docs/technical/FEEDBACK_LOOP_ML.md, docs/technical/MODELO_DATOS_ERD.md).
- **Fase 6:** `ls` (backend/app/api/routes/), `read_file` (backend/app/api/routes/diagnostico.py, docs/technical/API_REFERENCE.md, docs/technical/SIMULATION_DESIGN.md).

### B. Archivos auditados por fase
- **Fase 1:** `backend/app/api/routes/micropulsos.py`, `backend/app/core/abm/micropulso_service.py`.
- **Fase 2:** `backend/app/core/abm/preprocesamiento.py`.
- **Fase 3:** `backend/app/core/abm/voxmi_ml_abm.py`.
- **Fase 4:** No se auditó código directamente en esta fase, se basó en el `pd.DataFrame` de la fase 3.
- **Fase 5:** No se auditó código directamente en esta fase, se basó en la documentación de diseño.
- **Fase 6:** `backend/app/api/routes/diagnostico.py`.

### C. Documentos de referencia utilizados
- `docs/technical/ANONIMIZACION_Y_COMPLIANCE.md`
- `docs/technical/MODELO_DATOS_ERD.md`
- `docs/technical/API_REFERENCE.md`
- `docs/micropulsos/especificacion_micropulsos.md`
- `docs/technical/Memoria_Tecnica_TRL3_VoxMi_ABM.md`
- `docs/technical/VOXMI_ML_v2.1_Informe_Integral.md`
- `docs/technical/SIMULATION_DESIGN.md`
- `docs/technical/FEEDBACK_LOOP_ML.md`

---
**Fin del documento**