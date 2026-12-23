@"
# SWARM VISUAL - VoxMi
## Visualización de Agentes ABM en Tiempo Real

**Versión:** 1.0  
**Fecha:** Junio 2026  
**Estado:** ✅ Implementado en MVP

---

## 1. Visión General

El Swarm Visual es la representación gráfica de los **agentes (trabajadores simulados)** en el Modelo Basado en Agentes (ABM). Permite observar en tiempo real la evolución del riesgo psicosocial, la distribución por estado y las interacciones entre agentes.

### 1.1 Propósito

| Objetivo | Descripción |
|----------|-------------|
| **Visualización dinámica** | Mostrar agentes con colores según estado de riesgo |
| **Detección visual** | Identificar concentraciones de riesgo crítico |
| **Simulación interactiva** | Pausar, reanudar, resetear simulación |
| **Feedback inmediato** | Ver cambios mes a mes en tiempo real |

### 1.2 Componentes principales
┌─────────────────────────────────────────────────────────────────────────────┐
│ SWARM VISUAL - ARQUITECTURA │
├─────────────────────────────────────────────────────────────────────────────┤
│ │
│ ┌─────────────────┐ ┌─────────────────┐ ┌─────────────────┐ │
│ │ WebSocket │────►│ useSwarmStream │────►│ SwarmCanvas │ │
│ │ Server │ │ (Hook) │ │ (Componente) │ │
│ │ (Backend) │ │ │ │ │ │
│ └─────────────────┘ └─────────────────┘ └────────┬────────┘ │
│ │ │
│ ▼ │
│ ┌─────────────────┐ ┌─────────────────┐ ┌─────────────────┐ │
│ │ SwarmControls │ │ SwarmVisual │ │ StateBar │ │
│ │ (Componente) │ │ (Componente) │ │ (Subcomponente)│ │
│ └─────────────────┘ └─────────────────┘ └─────────────────┘ │
│ │
└─────────────────────────────────────────────────────────────────────────────┘

text

---

## 2. Estados y Colores de los Agentes

### 2.1 Mapeo de estados

| Estado interno (Backend) | Estado visual (Frontend) | Color | Significado |
|--------------------------|--------------------------|-------|-------------|
| R1_NORMAL | R0_ESTABLE | Verde (#22c55e) | Sin riesgo significativo |
| R2_INICIPIENTE | R1_ALERTA | Amarillo (#eab308) | Señal de alerta temprana |
| R3_SEDIMENTANDO | R2_CONTAGIO | Naranja (#f97316) | Riesgo activo (contagio) |
| R4_NORMATIVO | R3_SEDIMENTANDO | Rojo (#ef4444) | Riesgo crítico |
| R4_NORMATIVO_CRITICO | R4_NORMATIVO | Rojo oscuro (#a855f7) | Riesgo crítico urgente |
| R5_RECUPERACION | R0_ESTABLE | Verde (#22c55e) | En recuperación |

### 2.2 Mapeo en código

```javascript
// backend/app/core/abm/swarm/stream/websocket_server.py
ESTADO_MAP = {
    "R1_NORMAL": "R0_ESTABLE",
    "R2_INICIPIENTE": "R1_ALERTA",
    "R3_SEDIMENTANDO": "R2_CONTAGIO",
    "R4_NORMATIVO": "R3_SEDIMENTANDO",
    "R4_NORMATIVO_CRITICO": "R4_NORMATIVO",
    "R5_RECUPERACION": "R0_ESTABLE"
}
javascript
// frontend/src/components/swarm/SwarmCanvas.jsx
const COLORES_ESTADO = {
  'R0_ESTABLE': '#22c55e',
  'R1_ALERTA': '#eab308',
  'R2_CONTAGIO': '#f97316',
  'R3_SEDIMENTANDO': '#ef4444',
  'R4_NORMATIVO': '#a855f7'
}
3. WebSocket Protocolo
3.1 Conexión
javascript
// URL del WebSocket
ws://localhost:8000/ws/swarm/{organizacion_id}
3.2 Mensajes (Servidor → Cliente)
Snapshot periódico (durante simulación):

json
{
  "type": "snapshot",
  "data": {
    "agentes": [
      { "id": "uuid", "estado": "R0_ESTABLE", "x": 120, "y": 340, "iep": 2.1 }
    ],
    "total_agentes": 120,
    "mes_actual": 12,
    "mes_restante": 12,
    "iep_global": 2.45,
    "igr_global": 0.35,
    "distribucion_estados": {
      "R0_ESTABLE": 45,
      "R1_ALERTA": 30,
      "R2_CONTAGIO": 25,
      "R3_SEDIMENTANDO": 15,
      "R4_NORMATIVO": 5
    }
  }
}
Simulación completada:

json
{
  "type": "simulation_complete",
  "data": {
    "mes_final": 24,
    "agentes": [...],
    "total_agentes": 120,
    "iep_global": 2.45,
    "igr_global": 0.35
  }
}
3.3 Comandos (Cliente → Servidor)
json
{ "command": "pause" }      // Pausar simulación
{ "command": "resume" }     // Reanudar simulación
{ "command": "reset" }      // Resetear simulación
{ "command": "apply_factors", "factores": {...} }  // Aplicar factores
4. Componentes Frontend
4.1 useSwarmStream.js (Hook)
Responsabilidad: Gestionar conexión WebSocket y estado de la simulación.

Función	Descripción
snapshot	Datos actuales de agentes e indicadores
connected	Estado de conexión WebSocket
isPaused	Estado de pausa de la simulación
isComplete	Indica si simulación terminó
pause()	Envía comando de pausa
resume()	Envía comando de reanudación
reset()	Envía comando de reset
applyFactors(factores)	Aplica factores a la simulación
4.2 SwarmCanvas.jsx
Responsabilidad: Renderizar agentes en canvas HTML5.

Función	Descripción
drawAgents()	Dibuja cada agente como círculo color según estado
drawConnections()	Dibuja líneas entre agentes cercanos (radio 100px)
renderBackground()	Fondo y cuadrícula
updateCamera()	Control de zoom y pan
Parámetros de renderizado:

Parámetro	Valor	Descripción
Radio agente	6-12 px	Varía según zoom
Radio conexión	100 px	Distancia para dibujar línea
Colores	Por estado	Verde → Rojo oscuro
Zoom inicial	1.0	Factor de zoom base
4.3 SwarmVisual.jsx
Responsabilidad: Mostrar centros de costo como burbujas interactivas.

Prop	Tipo	Descripción
centros	Array	Lista de centros de costo
onSelectCentro	Function	Callback al seleccionar centro
selectedCentroId	UUID	Centro actualmente seleccionado
factoresActivos	Object	Factores aplicados a la simulación
Tamaño de burbuja: Proporcional a dotación (60-140px)

4.4 SwarmControls.jsx
Responsabilidad: Controles de simulación.

Control	Acción
▶️ Play	Reanudar simulación
⏸️ Pause	Pausar simulación
🔄 Reset	Resetear simulación
🎯 Factores	Aplicar factores de intervención
5. Backend: WebSocket Server
5.1 Ubicación
text
backend/app/core/abm/swarm/stream/websocket_server.py
5.2 Clase SwarmConnectionManager
Método	Descripción
get_engine(org_id)	Obtiene o crea SimulationEngine para la organización
reset_engine(org_id)	Reinicia la simulación
broadcast(org_id, payload)	Envía mensaje a todos los clientes conectados
5.3 Función stream_loop
python
async def stream_loop(org_id: str):
    """Bucle de streaming para una empresa"""
    engine = manager.get_engine(org_id)
    
    while manager.running.get(org_id, True):
        if manager.paused.get(org_id, False):
            await asyncio.sleep(0.5)
            continue
        
        # Detener en mes 24
        if engine.mes_actual >= 24:
            # Enviar simulation_complete con agentes
            await manager.broadcast(org_id, {
                "type": "simulation_complete",
                "data": {
                    "mes_final": 24,
                    "agentes": estado["agentes"],
                    "total_agentes": len(estado["agentes"])
                }
            })
            break
        
        engine.tick()
        estado = engine.get_estado_actual()
        
        # Enviar snapshot
        await manager.broadcast(org_id, {
            "type": "snapshot",
            "data": {
                "agentes": estado["agentes"],
                "mes_actual": estado["mes_actual"],
                "iep_global": estado["iep_global"]
            }
        })
        
        await asyncio.sleep(1)  # 1 segundo por mes
6. Distribución por Estado (Panel)
6.1 Ubicación en el dashboard
El panel de distribución por estado se encuentra en la esquina superior derecha del SwarmCanvas.

6.2 Formato de visualización
text
┌─────────────────────────────┐
│   Distribución por estado    │
├─────────────────────────────┤
│ 🟢 Estable          ███░░ 45 │
│ 🟡 Alerta           ██░░░ 30 │
│ 🟠 Riesgo           ██░░░ 25 │
│ 🔴 Crítico          █░░░░ 15 │
│ 🟣 Urgente          ░░░░░  5 │
└─────────────────────────────┘
7. Flujo de Datos Completo
text
┌─────────────────────────────────────────────────────────────────────────────┐
│                         FLUJO DE DATOS SWARM VISUAL                          │
├─────────────────────────────────────────────────────────────────────────────┤
│                                                                             │
│  1. Usuario abre dashboard                                                   │
│     └─ MonitoreoInteligente.jsx monta SwarmVisual y SwarmCanvas             │
│                                                                             │
│  2. useSwarmStream establece WebSocket                                       │
│     └─ ws://localhost:8000/ws/swarm/{org_id}                                │
│                                                                             │
│  3. Backend ejecuta stream_loop                                              │
│     └─ Cada tick: engine.tick() → nuevo mes                                │
│                                                                             │
│  4. Backend envía snapshot                                                   │
│     └─ { type: "snapshot", data: { agentes, mes_actual, iep_global } }     │
│                                                                             │
│  5. useSwarmStream actualiza snapshot                                        │
│     └─ setSnapshot(data.data)                                              │
│                                                                             │
│  6. SwarmCanvas recibe snapshot                                              │
│     ├─ drawAgents(): dibuja círculos coloreados                             │
│     └─ drawConnections(): dibuja líneas entre agentes cercanos             │
│                                                                             │
│  7. Usuario interactúa                                                        │
│     ├─ Pausa → sendCommand("pause")                                        │
│     ├─ Resume → sendCommand("resume")                                      │
│     └─ Reset → sendCommand("reset")                                        │
│                                                                             │
│  8. Al completar mes 24                                                      │
│     └─ simulation_complete → isComplete = true                             │
│                                                                             │
└─────────────────────────────────────────────────────────────────────────────┘
8. Interacción de Usuario
8.1 Controles disponibles
Control	Ubicación	Acción
Play/Pause	SwarmControls	Iniciar/detener simulación
Reset	SwarmControls	Reiniciar simulación desde mes 0
Aplicar factores	SwarmControls	Modificar parámetros de simulación
Click en burbuja	SwarmVisual	Seleccionar centro de costo
Zoom/Pan	SwarmCanvas	Navegar por el canvas
8.2 Factores aplicables
Factor	Efecto
γc (crónico)	Modifica tasa de disipación crónica
γa (agudo)	Modifica tasa de disipación aguda
α (sensibilidad)	Ajusta sensibilidad a carga dimensional
β (efectividad)	Ajusta efectividad de intervención
9. Rendimiento y Escalabilidad
9.1 Límites actuales
Parámetro	Valor	Observación
Agentes máximos	500	Por organización (recomendado)
FPS de renderizado	30-60	Depende de cantidad de agentes
Memoria por agente	~200 bytes	Datos básicos (id, estado, x, y, iep)
Latencia WebSocket	< 100ms	En condiciones normales
9.2 Optimizaciones implementadas
Técnica	Aplicación
Canvas 2D	Renderizado eficiente
Limitación de conexiones	Solo se dibujan líneas si distancia < radio
Throttling de actualización	1 segundo entre ticks
Memoización	Evita re-renderizados innecesarios
10. Archivos Relacionados
Archivo	Ruta	Función
SwarmCanvas.jsx	frontend/src/components/swarm/	Renderizado canvas
SwarmVisual.jsx	frontend/src/components/swarm/	Burbujas centros
SwarmControls.jsx	frontend/src/components/swarm/	Controles UI
useSwarmStream.js	frontend/src/hooks/	WebSocket hook
websocket_server.py	backend/app/core/abm/swarm/stream/	Backend WebSocket
engine.py	backend/app/core/abm/swarm/	Motor de simulación
MonitoreoInteligente.jsx	frontend/src/pages/empresa/	Integración principal
11. Evolución Post-MVP
Mejora	Descripción	Prioridad
Agentes en tiempo real	Streaming continuo (no solo por tick)	Media
Heatmap de riesgo	Visualización de concentración por zona	Alta
Exportar video	Grabar simulación completa	Baja
Selector de velocidad	0.5x, 1x, 2x, 4x	Media
Tooltip por agente	Ver IEP individual al hacer hover	Alta
12. Referencias
API_REFERENCE.md - Endpoints WebSocket

CASO_USO_END_TO_END.md - Flujo completo con swarm

MODELO_DATOS_ERD.md - Estructura de agentes en BD

MT_VoxMi_v3.0_TRL3.md - Modelo matemático ABM

Fin del documento
"@ | Out-File -FilePath "C:\Users\Usuario.vscode\mvp\docs\technical\SWARM_VISUAL.md" -Encoding utf8