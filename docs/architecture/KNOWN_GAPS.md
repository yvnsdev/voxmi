# KNOWN GAPS - VoxMi ABM

Registro de brechas identificadas durante el desarrollo, auditorías y verificaciones.

---

## Leyenda

| Estado | Significado |
|--------|-------------|
| `[ ]` | Pendiente |
| `[x]` | Resuelto |
| `[~]` | En progreso |

---

## Sprint 1 — Seguridad y Estabilidad

| Brecha | Estado | Sprint resuelto |
|--------|--------|-----------------|
| SHA-256 sin salt en contraseñas | [x] | Sprint 1 |
| Logout no invalida tokens JWT | [x] | Sprint 1 |
| JWT_SECRET_KEY por defecto insegura | [x] | Sprint 1 |
| SQLite sin WAL mode | [x] | Sprint 1 |
| 8+ conexiones sqlite3.connect() dispersas | [x] | Sprint 1 |
| Imports duplicados en main.py | [x] | Sprint 1 |

---

## Sprint 2 — Módulos Ausentes y Cadena Micropulsos

| Brecha | Estado | Sprint resuelto |
|--------|--------|-----------------|
| alertas_service.py ausente → ImportError | [x] | Sprint 2 |
| SMTP mock (emails nunca se envían) | [x] | Sprint 2 |
| centro_costo_id=None en respuestas micropulsos | [x] | Sprint 2 |
| Scheduler micropulsos ausente | [x] | Sprint 2 |
| masa_salarial_anual sin endpoint de carga | [x] | Sprint 2 |
| Endpoint exportar-todo sin anonimizar | [x] | Sprint 2 |

---

## Sprint 3 — Correctitud Metodológica

| Brecha | Estado | Sprint resuelto |
|--------|--------|-----------------|
| AgenteTrabajador declarada dos veces | [x] | Sprint 3 |
| pesos_iep nunca llegan a AgenteTrabajador (TODO/pass) | [x] | Sprint 3 |
| Conversión escala CEAL→VoxMi incorrecta (5-valor) | [x] | Sprint 3 |
| P_deterioro estático (no usa CEAL-SM real) | [x] | Sprint 3 |
| Orden de precedencia R3 vs R5 incorrecto | [x] | Sprint 3 |
| Validación N≥26 en CEAL-SM ausente | [x] | Sprint 3 |
| Subquery OAL anidada incorrectamente | [x] | Sprint 3 |

---

## Sprint 4 — Schema, Calidad y Tests

| Brecha | Estado | Sprint resuelto |
|--------|--------|-----------------|
| schema_voxmi.sql activo (dos fuentes de verdad) | [x] | Sprint 4 |
| DDL faltante: hora_envio en config_micropulso | [x] | Sprint 4 |
| DDL faltante: evidencia en hito_normativo | [x] | Sprint 4 |
| Tabla prediction_abm ausente | [x] | Sprint 4 |
| Tests de clasificar_estado() | [x] | Sprint 4 |
| Tests de calcular_iep() y pesos | [x] | Sprint 4 |
| Tests de ROI (fallback, riesgo alto) | [x] | Sprint 4 |
| ARCHITECTURE_DECISIONS.md ausente | [x] | Sprint 4 |
| KNOWN_GAPS.md ausente | [x] | Sprint 4 |

---

## Sprint 5 — Feedback Loop e Integración ML

| Brecha | Estado | Sprint resuelto |
|--------|--------|-----------------|
| predicciones no guardadas en abm_service | [x] | Sprint 18 |
| feedback_validator.py ausente | [ ] | Sprint 5 |
| drift_detector.py ausente | [ ] | Sprint 5 |
| incremental_retrainer.py ausente | [ ] | Sprint 5 |
| AUC validation sin implementar | [ ] | Sprint 5 |

---

## Sprint 6 — Calibración Automática

| Brecha | Estado | Sprint resuelto |
|--------|--------|-----------------|
| Calibración p_base sin validación empírica | [x] | Sprint 6 |
| α₀ calibrado manualmente | [x] | Sprint 6 |
| Proxies sectoriales sin actualizar | [x] | Sprint 6 |
| Método de bisección sin tolerancia configurable | [x] | Sprint 6 |

---

## Sprint 7 — Endpoints de Diagnóstico

| Brecha | Estado | Sprint resuelto |
|--------|--------|-----------------|
| Endpoint /diagnostico/unidades sin filtro por centro | [x] | Sprint 7 |
| Estado R1-R5 no persistía en evolucion_mensual | [x] | Sprint 7 |
| IEP/IGR sin transformación de escala | [x] | Sprint 18 |
| Dimensiones sin retornar en diagnóstico | [x] | Sprint 18 |

---

## Sprint 8 — Refactor Frontend

| Brecha | Estado | Sprint resuelto |
|--------|--------|-----------------|
| Componentes duplicados en layouts | [x] | Sprint 8 |
| Estado de autenticación sin persistencia | [x] | Sprint 18 |
| Rutas anidadas mal configuradas | [x] | Sprint 8 |
| Llamadas API sin manejo de errores | [x] | Sprint 8 |

---

## Sprint 9 — Componentes Nuevos

| Brecha | Estado | Sprint resuelto |
|--------|--------|-----------------|
| FichaCentroCard sin datos reales | [x] | Sprint 18 |
| Gráfico de evolución sin normalización | [x] | Sprint 18 |
| Señales tempranas hardcodeadas | [x] | Sprint 18 |
| Panel de aprendizaje sin datos | [ ] | Post-MVP |

---

## Sprint 10 — Integración QA

| Brecha | Estado | Sprint resuelto |
|--------|--------|-----------------|
| Tests end-to-end ausentes | [ ] | Sprint 10 |
| Validación de datos CEAL incompleta | [x] | Sprint 18 |
| CORS mal configurado | [x] | Sprint 10 |

---

## Sprint 11 — Corrección Calibración

| Brecha | Estado | Sprint resuelto |
|--------|--------|-----------------|
| p_base usando n_respuestas en lugar de persona-meses | [x] | Sprint 11 |
| Proxies sectoriales con multiplicidad incorrecta | [x] | Sprint 11 |
| w basado en persona-meses (MT 5.1) | [x] | Sprint 11 |

---

## Sprint 12 — Datos Demo

| Brecha | Estado | Sprint resuelto |
|--------|--------|-----------------|
| init_demo_data.py incompleto | [x] | Sprint 18 |
| Trabajadores sin asignación a centros | [x] | Sprint 18 |
| Respuestas CEAL sin trabajador_id | [x] | Sprint 18 |
| Perfiles de empresa mal definidos | [x] | Sprint 18 |

---

## Sprint 13 — Gráfico Dinámico

| Brecha | Estado | Sprint resuelto |
|--------|--------|-----------------|
| Gráfico con datos fijos | [x] | Sprint 13 |
| Normalización IEP (1-4 → 0-100%) | [x] | Sprint 18 |
| Selector de escenarios sin datos | [ ] | Post-MVP |

---

## Sprint 14 — Carga de Datos

| Brecha | Estado | Sprint resuelto |
|--------|--------|-----------------|
| Carga de licencias por salud mental | [x] | Sprint 14 |
| Validación de archivos CEAL | [x] | Sprint 14 |
| Procesamiento asíncrono de cargas | [ ] | Post-MVP |

---

## Sprint 15 — Gráfico Final

| Brecha | Estado | Sprint resuelto |
|--------|--------|-----------------|
| Duplicación de meses en gráfico | [x] | Sprint 15 |
| Vista de centros de costo en gráfico | [x] | Sprint 15 |
| Leyenda interactiva | [x] | Sprint 15 |

---

## Sprint 16 — Granularidad por Centros

| Brecha | Estado | Sprint resuelto |
|--------|--------|-----------------|
| centro_id en AgenteTrabajador | [x] | Sprint 16 |
| Evolución mensual por centro | [x] | Sprint 16 |
| Estado R1-R5 por centro | [x] | Sprint 18 |
| FichaCentroCard conectada a datos | [x] | Sprint 18 |

---

## Sprint 17 — Correcciones MT

| Brecha | Estado | Sprint resuelto |
|--------|--------|-----------------|
| Regla de cierre por IGR | [x] | Sprint 17 |
| Normalización de escalas CEAL | [x] | Sprint 18 |
| Personalización de pesos por tasa respuesta | [x] | Sprint 18 |
| Estados R1-R4 con regla de cierre | [x] | Sprint 17 |

---

## Sprint 18 — Completar Capa 3 (Dashboard y OAL) y Feedback Loop

| Brecha | Estado | Sprint resuelto |
|--------|--------|-----------------|
| Transformación escalas IEP/IGR (1-4 → 0-100%) | [x] | Sprint 18 |
| KPI Presión hardcodeado (48% → dinámico) | [x] | Sprint 18 |
| Señales tempranas hardcodeadas (solo F5) | [x] | Sprint 18 |
| Clasificación CEAL por nivel predominante | [x] | Sprint 18 |
| Persistencia de usuario/contexto en store | [x] | Sprint 18 |
| Asociación empresas al OAL (oal_afiliada) | [x] | Sprint 18 |
| Dashboard OAL con tendencia IGR | [x] | Sprint 18 |
| Dashboard OAL con estado CEAL | [x] | Sprint 18 |
| Badges de prioridad (ALTA/MEDIA/BAJA) | [x] | Sprint 18 |
| Detalle de empresa (CEAL, comité, ciclo) | [x] | Sprint 18 |
| Modal de prescripción de medidas | [x] | Sprint 18 |
| Navegación OAL (lista → detalle → prescripción) | [x] | Sprint 18 |
| _obtener_df_ceal_organizacion implementada | [x] | Sprint 18 |
| Normalización VU (6-24 → 1-4) | [x] | Sprint 18 |
| Personalización de pesos por tasa respuesta | [x] | Sprint 18 |
| **FEEDBACK LOOP - Recalibración automática** | [x] | **Sprint 18** |
| Tabla `validacion_abm_micropulso` | [x] | Sprint 18 |
| Datos de micropulsos (24 meses × 5 empresas) | [x] | Sprint 18 |
| Cálculo de delta_iep | [x] | Sprint 18 |
| Endpoint `POST /feedback/recalibrar/{org_id}` | [x] | Sprint 18 |
| Endpoint `GET /feedback/estado/{org_id}` | [x] | Sprint 18 |
| Endpoint `POST /feedback/recalibrar-todas` | [x] | Sprint 18 |
| Recalibración de p_base y α₀ basada en ΔIEP | [x] | Sprint 18 |
| Columnas de seguimiento en validacion_abm_micropulso | [x] | Sprint 18 |

---

## Sprint 19 — Pendientes post-MVP (mejora continua)

| Brecha | Estado | Observación |
|--------|--------|-------------|
| Implementación completa del instrumento de micropulsos (96 ítems, rotación quincenal) | [ ] | Especificado, pendiente TRL4 |
| Anclas temporales diferenciadas en micropulsos | [ ] | Agudas: quincenal, mixtas: mensual, crónicas: sin ancla |
| Inversión de escala para ítems protectores | [ ] | 26 ítems (27% del banco) |
| Alerta especial para VU (síntomas físicos) | [ ] | Combinación VU07, VU09, VU12 |
| Validación psicométrica del micropulso (α de Cronbach) | [ ] | TRL4 |
| Scheduler automático de recalibración | [ ] | Actualmente manual vía API |
| Integración de datos pasivos (ausentismo, rotación) | [ ] | Post-MVP |
| Recalibración de pesos IEP (requiere GHQ-12) | [ ] | Post-MVP |
| Recalibración de β (efectividad de medidas) | [ ] | Post-MVP |

---

## Sprint B (Piloto) — Brechas identificadas y gestión

| ID | Brecha | Estado | Sprint | Observación |
|----|--------|--------|--------|-------------|
| GAP-01 | Tokens individuales de encuesta | [ ] | B4.7 | Modo simplificado: link único por organización. Implementación completa requiere token por trabajador con envío por email. |
| GAP-02 | Almacenamiento de evidencias | [ ] | B2.4 | Base64 en BD con límite 1MB. Post-piloto migrar a S3 o filesystem con URLs firmadas. |
| GAP-03 | Comparación entre ciclos CEAL-SM | [ ] | Post-piloto | Requiere dos ciclos de datos. Disponible cuando la empresa tenga historial bienal. |
| GAP-04 | Proyección con benchmark sectorial desactualizado | [ ] | B4.4 | Se usa CEAL-SM 2023 como referente sectorial. Actualizar cuando haya datos más recientes. |
| GAP-05 | Modo de encuesta para perfil D (sin datos) | [ ] | B4.6 | Las encuestas usan benchmark sectorial como referente. Referente personalizado requiere CEAL propio. |
| GAP-06 | Reentrenamiento automático ML | [ ] | Sprint 5 | Implementado con guardias de AUC. El reentrenamiento automático completo requiere datos longitudinales. |

---

## Brechas post-Sprint 18 (mejora continua)

| Brecha | Estado | Observación |
|--------|--------|-------------|
| Priorización automática de empresas | [ ] | Pendiente calibración con datos reales |
| Tracking completo de prescripciones | [ ] | Pendiente definición flujo con mutualidad |
| Notificaciones email automáticas | [ ] | Requiere infraestructura de email |
| Rol directivo OAL (vista solo lectura) | [ ] | Post-demo comercial |
| Exportar reporte consolidado | [ ] | Post-MVP |
| Calibración de umbrales CEAL (días) | [ ] | Ajustar según normativa vigente |
| feedback_validator.py | [ ] | Sprint 5 pendiente |
| drift_detector.py | [ ] | Sprint 5 pendiente |
| incremental_retrainer.py | [ ] | Sprint 5 pendiente |
| AUC validation sin implementar | [ ] | Sprint 5 pendiente |

---

## Resumen por Sprint

| Sprint | Brechas totales | Resueltas | Pendientes |
|--------|-----------------|-----------|------------|
| Sprint 1 | 6 | 6 | 0 |
| Sprint 2 | 6 | 6 | 0 |
| Sprint 3 | 7 | 7 | 0 |
| Sprint 4 | 9 | 9 | 0 |
| Sprint 5 | 5 | 1 | 4 |
| Sprint 6 | 4 | 4 | 0 |
| Sprint 7 | 4 | 4 | 0 |
| Sprint 8 | 4 | 4 | 0 |
| Sprint 9 | 4 | 3 | 1 |
| Sprint 10 | 3 | 2 | 1 |
| Sprint 11 | 3 | 3 | 0 |
| Sprint 12 | 4 | 4 | 0 |
| Sprint 13 | 3 | 2 | 1 |
| Sprint 14 | 3 | 2 | 1 |
| Sprint 15 | 3 | 3 | 0 |
| Sprint 16 | 4 | 4 | 0 |
| Sprint 17 | 4 | 4 | 0 |
| Sprint 18 | 15 | 15 | 0 |

---

## Resumen por tipo de brecha

| Tipo | Resueltas | Pendientes |
|------|-----------|------------|
| Seguridad | 6 | 0 |
| Metodología MT | 11 | 0 |
| Base de datos | 9 | 0 |
| Dashboard | 15 | 0 |
| Feedback loop | 1 | 4 |
| Piloto | 0 | 6 |
| Frontend | 8 | 1 |
| Infraestructura | 2 | 2 |

---

*Última actualización: 5 de mayo de 2026*