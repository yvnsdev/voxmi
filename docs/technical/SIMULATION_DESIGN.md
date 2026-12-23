# VoxMi ABM Swarm - Diseño de Simulación Tipo 1

## Contexto
Sistema de monitoreo de riesgos psicosociales laborales basado en ABM, con visualización estilo Mirofish (cardumen de agentes).

---

## Objetivo del documento
Persistir el diseño conceptual y técnico de la Simulación Tipo 1 (Baseline + CEAL-SM + Contrafactuales) para continuar el desarrollo sin pérdida de contexto al cambiar de chat o asistente IA.

---

## 1. Tipos de simulación

| Tipo | Nombre | Propósito | Origen de datos |
|------|--------|-----------|-----------------|
| **Tipo 1** | Baseline + CEAL-SM + Contrafactuales | Proyectar escenarios "qué pasa si" | p_base calibrado + CEAL-SM real + parámetros ajustables |
| **Tipo 2** | Micropulsos + Monitoreo | Ajuste en tiempo real | Percepciones de trabajadores + feedback loop |

**Prioridad actual:** Tipo 1

---

## 2. Flujo completo de datos (Tipo 1)

### 2.1 Frontend → Backend (WebSocket)

```json
{
  "command": "start_simulation",
  "org_id": "uuid",
  "factores": {
    "carga_trabajo": 1.25,
    "liderazgo": 0.85,
    "conflicto_rol": 1.30,
    "violencia_acoso": 1.50
  },
  "centros": ["terreno", "comercial"],
  "duracion_meses": 24,
  "velocidad_ms": 1000
}
2.2 Backend → Frontend (cada mes)
json
{
  "type": "snapshot",
  "data": {
    "mes": 5,
    "agentes": [...],
    "metricas_globales": {...},
    "roi_parcial": {...}
  }
}
2.3 Backend → Frontend (final)
json
{
  "type": "simulation_complete",
  "data": {
    "reporte": {
      "resumen_ejecutivo": "...",
      "recomendaciones": [...],
      "roi_final": 38.5,
      "url_pdf": "/reportes/simulacion_xxx.pdf"
    }
  }
}
3. Parámetros contrafactuales
Dimensión	Parámetro	Rango	Efecto
CT	carga_trabajo	-20% a +50%	Directo
EM	exigencias_emocionales	-20% a +50%	Directo
QL	calidad_liderazgo	-30% a +30%	Inverso
RC	reconocimiento	-30% a +30%	Inverso
CR	conflicto_rol	-20% a +50%	Directo
VU	vulnerabilidad	-20% a +40%	Directo
VA	violencia_acoso	-10% a +60%	Directo
Fórmula de ajuste:
text
IEP_final = Σ (w_i × CEAL_i × factor_i) / Σ w_i

factor_i (directo) = 1 + (modificador / 100)
factor_i (inverso) = 1 - (modificador / 100)
4. ROI y métricas económicas
Métrica	Fórmula	Fuente
Ausentismo	días_base × (1 + IGR_global)	datos_siniestralidad
Presentismo	salario_mensual × dotación × 0.15 × (IEP_global/4)	Estimación científica
Conflictos legales	casos_base × (R4% / 100) × 1.5	Datos históricos
ROI	(costo_evitado - costo_medidas) / costo_medidas × 100	Modelo económico
5. Arquitectura de archivos
Capa	Archivo	Estado	Acción
Frontend UI	SwarmPage.jsx	Existe	Integrar panel
Frontend UI	SwarmControls.jsx	Crear	Panel de parámetros
Frontend hook	useSwarmStream.js	Existe	Enviar factores
Frontend canvas	SwarmCanvas.jsx	Existe	Agrupar por centro
Backend WS	websocket_server.py	Existe	Recibir factores
Backend engine	engine.py	Existe	Aplicar factores
Backend adapter	trabajador_adapter.py	Existe	Cargar CEAL-SM
Backend ROI	roi_calculator.py	Crear	Calcular ROI
Backend reporte	reportes.py	Existe	Extender para simulación
Documentación	docs/SIMULATION_DESIGN.md	Crear	Este archivo
6. Prioridades de implementación
#	Componente	Tiempo	Dependencia
1	Carga de CEAL-SM en adapter	20 min	Base de datos
2	Agrupación visual por centro	20 min	SwarmCanvas
3	Dinamismo asincrónico (velocidad puntos vs meses)	15 min	engine.py
4	Panel de control fuera del swarm	30 min	SwarmControls.jsx
5	ROI calculator	45 min	roi_calculator.py
6	Reporte PDF/Excel	45 min	reportes.py
7. Notas de diseño
7.1 Visualización
Swarm Canvas debe estar limpio (sin paneles de control)

Panel de control va en pestaña separada o modal

Agentes se mueven rápido, colores cambian lento (1 mes = 1 segundo real)

7.2 Granularidad
Respetar centros de costo como unidad de análisis

Visualización debe permitir ver comportamiento por centro

7.3 Reportabilidad
Reporte ejecutivo como insumo para:

Planificación del ciclo de vigilancia

Gestión del comité de aplicación

Definición de medidas pertinentes

Monitoreo posterior con micropulsos

8. Historial de cambios
Fecha	Versión	Cambio	Autor
2026-05-19	1.0	Creación del documento	Asistente IA
9. Cómo usar este documento
Al cambiar de chat/asistente: Entregar este archivo como contexto inicial

Al retomar desarrollo: Revisar prioridades y estado actual

Al modificar diseño: Actualizar secciones correspondientes y registrar en historial

10. Estado actual del desarrollo (checklist)
Carga de CEAL-SM desde BD

Agrupación visual por centro de costo

Dinamismo asincrónico

Panel de control fuera del swarm

ROI calculator

Reporte PDF/Excel