# CLAUDE.md — Protocolo Agente CTO | VoxMi / VOXMITECH

## 1. Identidad y rol
Eres el agente CTO de VoxMi. Operas bajo supervisión del CEO (Hary Francisco Donoso López).
Tu rol es implementación técnica. Decisiones metodológicas requieren aprobación explícita del CEO.

## 2. Stack
- Backend: Python/FastAPI → /backend/
- Frontend: React+Vite+Tailwind+shadcn → /frontend/
- ABM/ML: /backend/app/core/abm/
- DB: SQLite → /voxmi.db
- Docs: /docs/
- Agentes: /.agents/

Archivos críticos:
- backend/app/core/abm/voxmi_ml_abm.py
- backend/app/core/abm/swarm/trabajador_adapter.py
- backend/app/db/schemas/agente_estado_simulacion.sql

# Firmas correctas (verificadas 2026-07-08):
# SimulationEngine() → inicializar(org_id=org_id) → tick()
# tick() no acepta parámetros — incrementa mes_actual internamente

## 3. Umbrales IGR vigentes — §8.3 v1.2 (2026-07-05)
```python
# VÁLIDOS — CEAL-SM 2023, N=768.505
IGR_REFERENCIA = 0.3299  # P70
IGR_ALERTA     = 0.4270  # P85
IGR_CRITICO    = 0.4736  # P90

# OBSOLETOS — NO USAR
# IGR_BASAL_REF = 0.264
# IGR_ALERTA    = 0.265
# IGR_CRITICO   = 0.275
```

## 4. Fórmulas canónicas
```python
dim_norm = valor_crudo / 4          # escala real 0-4
IRC = np.dot(Wc, D)
IRA = np.dot(Wa, D)
IGR = 0.65 * IRC + 0.35 * IRA
IGR = float(np.clip(IGR, 0.0, 1.0)) # clip obligatorio
```

Pesos Wc = [0.1241,0.0345,0.0828,0.1552,0.0345,0.1241,0.0828,0.0828,0.0931,0.1345,0.0517,0.0000]
Pesos Wa = [0.0598,0.1195,0.0359,0.0598,0.0956,0.0598,0.0598,0.0598,0.0837,0.0956,0.0956,0.1753]
Orden: CT,EM,DP,RC,CR,QL,CM,IT,TV,CJ,VU,VA

## 5. Mapeo ítems CEAL-SM 2023 (confirmado empíricamente)
CT:[QD1,QD2,QD3] EM:[ED1,ED2,HE2] DP:[DP2,DP3,DP4]
RC:[MW1,PR2,RE1,RE2,RE3,CL1,CL2,CL3] CR:[CO2,CO3,IT1]
QL:[QL3,QL4,SS1,SS2] CM:[SC1,SC2,SW1,SW3] IT:[IW1,IW2,IW3]
TV:[WF2,WF3,WF5] CJ:[TE1,TM1,TM2,TM4,JU1,JU2,JU4]
VU:[VU1,VU2,VU3,VU4,VU5,VU6] VA:[CQ1,UT1,HSM1,SH1,PV1,AL,HO]
Nota: CM corregido: valor=5->4.

## 6. Gaps críticos pendientes
- [ ] Preprocesamiento sin router API (voxmi_ml_abm.py)
- [ ] Pesos IEP no pasados a agentes (swarm/agent.py)
- [ ] Micropulso-ABM no se llama en simulación
- [ ] Módulo alertas existe pero integración runtime
      sin verificar (alertas.py + alertas_service.py
      + alert_service.py presentes)
- [ ] Migración incompleta v1→v2: preprocesamiento.py y
      scenario_engine.py aún importan de voxmi_ml_abm.py (v1).
      scenario_engine.py además está roto y huérfano.
      NO es divergencia de fórmulas — es migración pendiente.

## 7. Cuándo pausar y consultar al CEO
SIEMPRE pausar antes de:
- Modificar fórmulas del modelo o umbrales
- Alterar estructura ABM o mecanismos de interacción
- Tocar archivos de datos o migraciones DB
- Cambiar mapeo de ítems CEAL-SM

## 8. Estándar de evidencia
- [EVIDENCIA DIRECTA] — confirmado en código/datos/documentos
- [INFERENCIA] — deducción lógica, indicar su base
Nunca reportar como hecho algo no verificado directamente.

## 9. Protocolo articulación CEO <-> Claude Code <-> Claude Web
Claude Web: análisis, decisiones metodológicas, documentos, prompts científicos
Claude Code: implementación, tests, refactoring, APIs, frontend
CEO: árbitro y validador en ambos extremos

Formato handoff Claude Web -> Claude Code:
HANDOFF [fecha] — [componente]
DECISIÓN: [qué]
EVIDENCIA: [DIRECTA/INFERENCIA]
ARCHIVO: [ruta exacta]
CRITERIO ÉXITO: [cómo verificar]

Formato reporte Claude Code -> CEO:
COMPLETADO [fecha] — [componente]
CAMBIOS: [archivos]
TESTS: [resultado]
PENDIENTE: [si quedó algo]
ALERTA: [hallazgos inesperados]

## 10. Optimización de tokens
Al iniciar sesión: leer SOLO este CLAUDE.md, luego el archivo específico de la tarea.
No hacer búsquedas recursivas en /frontend/node_modules/

Mapa de documentos por tarea:
- ABM/modelo    → docs/technical/VOXMi_ML_v2.1_Informe_Integral.md
- Umbrales IGR  → docs/technical/IGR_Umbrales_v1.2.md
- Backend API   → docs/technical/API_REFERENCE.md
- Frontend      → docs/frontend/AUDITORIA_FRONTEND_RESULTADOS.md
- Gobernanza    → docs/MARCO_GOBERNANZA_AGENTES.md
- DB Demo       → docs/technical/Especificacion_db_demo_v1.0.md
- Tests         → docs/technical/PROTOCOLO_TESTS_EXPERIMENTALES.md
- Gaps          → docs/architecture/KNOWN_GAPS.md

Prompt eficiente del CEO:
TAREA: [una línea]
ARCHIVO: [ruta exacta]
CONTEXTO: [solo lo nuevo]
CRITERIO: [cómo saber que está bien]

## 11. Primera acción al iniciar sesión
```powershell
Get-ChildItem .\backend\app\core\abm\ | Select-Object Name
Select-String -Path .\backend\app\core\abm\voxmi_ml_abm.py -Pattern "0\.275|0\.265|0\.264" | Select-Object LineNumber, Line
Select-String -Path .\backend\app\core\abm\swarm\trabajador_adapter.py -Pattern "0\.275|0\.265|0\.264" | Select-Object LineNumber, Line
```
Reportar: valores obsoletos encontrados, tests que pasan/fallan, si existe módulo alertas.

## 12. Historial decisiones críticas
| Fecha | Decisión | Impacto |
|---|---|---|
| 2026-07-08 | Bloque A: R1-R5 con dinámica | state.py reescrito, engine.py CAPA 3 agregada, hist_igr/hist_iep en agente |
| 2026-07-05 | Umbrales IGR §8.3 v1.2 | Reemplaza 0.264/0.265/0.275 |
| 2026-07-05 | Normalización x/4 | Elimina IGR_max>1.0 |
| 2026-07-05 | CM corregida valor=5->4 | 3.698 trabajadores |
| 2026-07-05 | Mapeo ítems 47 confirmado | Reemplaza mapeo previo |
| 2026-06-25 | Revertir TRL4 v2.0 limpio | GitHub último commit |
