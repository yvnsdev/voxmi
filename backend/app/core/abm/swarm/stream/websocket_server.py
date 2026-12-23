# backend/app/core/abm/swarm/stream/websocket_server.py

import asyncio
import json
import math
import random
from fastapi import WebSocket, WebSocketDisconnect, APIRouter
from typing import Set, Dict, List, Any, Optional

from ..engine import SimulationEngine
from ..trabajador_adapter import TrabajadorAdapter

router = APIRouter()


# ============================================================
# FORMATEADOR DE AGENTES PARA FRONTEND
# ============================================================

def formatear_agente_para_frontend(
    agente: Dict[str, Any],
    idx: int,
    total_agentes: int,
    centros_info: Optional[Dict[str, Dict[str, float]]] = None
) -> Dict[str, Any]:
    """
    Formatea un agente para el frontend con los campos correctos.
    Obtiene centro_id desde centro_costo_id y genera posiciones reales.
    
    Args:
        agente: Diccionario del agente desde el engine
        idx: Índice del agente para distribución
        total_agentes: Total de agentes para distribución
        centros_info: Información de centros de costo para posicionamiento
    
    Returns:
        Diccionario formateado para el frontend
    """
    # Obtener centro_id (priorizar centro_costo_id del agente)
    centro_id = agente.get('centro_costo_id') or agente.get('centro_id') or 'unknown'
    
    # Obtener o generar posición
    x = agente.get('x', None)
    y = agente.get('y', None)
    
    if x is None or y is None:
        # Distribuir agentes alrededor de su centro
        if centros_info and centro_id in centros_info:
            centro = centros_info[centro_id]
            cx = centro.get('x', 0)
            cy = centro.get('y', 0)
            # Distribuir en círculo con ruido
            angle = (idx / max(1, total_agentes)) * 2 * math.pi
            # Añadir variación aleatoria para evitar líneas perfectas
            angle += random.uniform(-0.1, 0.1)
            radius = random.uniform(5, 45)
            x = cx + radius * math.cos(angle)
            y = cy + radius * math.sin(angle)
        else:
            # Posición aleatoria si no hay centro
            x = random.uniform(-30, 30)
            y = random.uniform(-30, 30)
    
    # Obtener estado (ya mapeado en el código actual)
    estado = agente.get('estado', 'R0_ESTABLE')
    
    # Obtener métricas con valores por defecto
    iep = agente.get('iep', 2.5)
    igr = agente.get('igr', 0.3)
    irc = agente.get('rc', agente.get('irc', 0.15))
    ira = agente.get('ra', agente.get('ira', 0.09))
    
    return {
        'id': agente.get('id', f'agente_{idx}'),
        'centro_id': centro_id,
        'x': round(x, 2),
        'y': round(y, 2),
        'estado': estado,
        'iep': round(iep, 3),
        'igr': round(igr, 3),
        'irc': round(irc, 3),
        'ira': round(ira, 3),
        'perfil': agente.get('perfil', 'oficina'),
        'prob_evento': agente.get('prob_evento', 0.0)
    }


def filtrar_duplicados(agentes: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
    """
    Filtra agentes duplicados por ID.
    
    Args:
        agentes: Lista de agentes con campo 'id'
    
    Returns:
        Lista de agentes sin duplicados
    """
    vistos = set()
    agentes_unicos = []
    for agente in agentes:
        agente_id = agente.get('id')
        if agente_id and agente_id not in vistos:
            vistos.add(agente_id)
            agentes_unicos.append(agente)
        elif agente_id:
            print(f"[STREAM] ⚠️ Duplicado eliminado: {agente_id[:8]}...")
    
    if len(agentes_unicos) != len(agentes):
        print(f"[STREAM] ✅ Duplicados eliminados: {len(agentes)} → {len(agentes_unicos)}")
    
    return agentes_unicos


def obtener_centros_info(engine: SimulationEngine) -> Dict[str, Dict[str, float]]:
    """
    Obtiene información de centros de costo del engine para posicionamiento.
    
    Args:
        engine: Instancia del SimulationEngine
    
    Returns:
        Diccionario con información de centros: {centro_id: {x, y}}
    """
    centros_info = {}
    
    # Intentar obtener centros desde el engine
    if hasattr(engine, 'centros') and engine.centros:
        for centro in engine.centros:
            centro_id = centro.get('id') or centro.get('centro_id')
            if centro_id:
                centros_info[centro_id] = {
                    'x': centro.get('x', 0),
                    'y': centro.get('y', 0)
                }
    
    # Si no hay centros, generar posiciones basadas en los agentes
    if not centros_info and hasattr(engine, 'agentes') and engine.agentes:
        # Agrupar agentes por centro
        agentes_por_centro = {}
        for agente in engine.agentes:
            centro_id = getattr(agente, 'centro_id', None) or getattr(agente, 'centro_costo_id', None)
            if centro_id:
                if centro_id not in agentes_por_centro:
                    agentes_por_centro[centro_id] = []
                agentes_por_centro[centro_id].append(agente)
        
        # Posicionar centros en círculo
        total_centros = len(agentes_por_centro)
        if total_centros > 0:
            radio = 200  # Radio de distribución de centros
            for idx, centro_id in enumerate(agentes_por_centro.keys()):
                angle = (idx / total_centros) * 2 * math.pi
                centros_info[centro_id] = {
                    'x': radio * math.cos(angle),
                    'y': radio * math.sin(angle)
                }
    
    return centros_info


# ============================================================
# GESTIÓN DE CONEXIONES
# ============================================================

class SwarmConnectionManager:
    def __init__(self):
        self.engines: Dict[str, SimulationEngine] = {}
        self.connections: Dict[str, Set[WebSocket]] = {}
        self.streaming_tasks: Dict[str, asyncio.Task] = {}
        self.paused: Dict[str, bool] = {}
        self.running: Dict[str, bool] = {}
        self.speed: Dict[str, float] = {}
    
    def get_engine(self, org_id: str) -> SimulationEngine:
        if org_id not in self.engines:
            adapter = TrabajadorAdapter()
            engine = SimulationEngine(adapter)
            engine.inicializar(org_id)
            self.engines[org_id] = engine
            self.paused[org_id] = False
            self.running[org_id] = True
            self.speed[org_id] = 1.0
            print(f"[STREAM] Engine creado para org {org_id}")
        return self.engines[org_id]
    
    def reset_engine(self, org_id: str) -> SimulationEngine:
        """Reinicia la simulación"""
        adapter = TrabajadorAdapter()
        engine = SimulationEngine(adapter)
        engine.inicializar(org_id)
        self.engines[org_id] = engine
        self.paused[org_id] = False
        self.running[org_id] = True
        self.speed[org_id] = 1.0
        print(f"[STREAM] Engine reiniciado para org {org_id}")
        return engine
    
    async def broadcast(self, org_id: str, payload: dict):
        if org_id in self.connections:
            for ws in list(self.connections[org_id]):
                try:
                    await ws.send_text(json.dumps(payload))
                except Exception:
                    self.connections[org_id].discard(ws)


manager = SwarmConnectionManager()


# ============================================================
# MAPEO DE ESTADOS
# ============================================================

ESTADO_MAP = {
    "R1_NORMAL": "R0_ESTABLE",
    "R2_INICIPIENTE": "R1_ALERTA",
    "R3_SEDIMENTANDO": "R2_CONTAGIO",
    "R4_NORMATIVO": "R3_SEDIMENTANDO",
    "R4_NORMATIVO_CRITICO": "R4_NORMATIVO",
    "R5_RECUPERACION": "R0_ESTABLE",
    "R0_ESTABLE": "R0_ESTABLE",
    "R1_ALERTA": "R1_ALERTA",
    "R2_CONTAGIO": "R2_CONTAGIO",
    "R3_SEDIMENTANDO": "R3_SEDIMENTANDO",
    "R4_NORMATIVO": "R4_NORMATIVO"
}


# ============================================================
# BUCLE DE STREAMING
# ============================================================

async def stream_loop(org_id: str):
    """Bucle de streaming para una empresa"""
    engine = manager.get_engine(org_id)
    
    # Forzar reinicio desde mes 0
    engine.reset()
    print(f"[STREAM] Engine reiniciado para org {org_id}, mes actual: {engine.mes_actual}")
    
    # Obtener información de centros para posicionamiento
    centros_info = obtener_centros_info(engine)
    print(f"[STREAM] Centros de costo para posicionamiento: {len(centros_info)} centros")
    
    while manager.running.get(org_id, True):
        if manager.paused.get(org_id, False):
            await asyncio.sleep(0.5)
            continue
        
        # Detener en mes 24
        if engine.mes_actual >= 24:
            # Obtener estado final con agentes
            estado_final = engine.get_estado_actual()
            
            # Mapear estados de los agentes
            for agente in estado_final.get("agentes", []):
                estado_backend = agente.get("estado", "R1_NORMAL")
                agente["estado"] = ESTADO_MAP.get(estado_backend, "R0_ESTABLE")
            
            # Obtener agentes y filtrar duplicados
            agentes_raw = estado_final.get("agentes", [])
            agentes_raw = filtrar_duplicados(agentes_raw)
            
            # Formatear agentes para el frontend
            agentes_formateados = []
            for idx, agente in enumerate(agentes_raw):
                agente_formateado = formatear_agente_para_frontend(
                    agente,
                    idx,
                    len(agentes_raw),
                    centros_info
                )
                agentes_formateados.append(agente_formateado)
            
            # Calcular distribución de estados
            distribucion = calcular_distribucion(agentes_formateados)
            
            await manager.broadcast(org_id, {
                "type": "simulation_complete",
                "data": {
                    "mes_final": 24,
                    "mes_actual": 24,
                    "agentes": agentes_formateados,
                    "total_agentes": len(agentes_formateados),
                    "iep_global": estado_final.get("iep_global", 0),
                    "igr_global": estado_final.get("igr_global", 0),
                    "distribucion_estados": distribucion
                }
            })
            manager.running[org_id] = False
            print(f"[STREAM] Simulación completada para org {org_id}")
            break
        
        # Avanzar un mes
        engine.tick()
        estado = engine.get_estado_actual()
        
        # Obtener agentes y filtrar duplicados
        agentes_raw = estado.get("agentes", [])
        agentes_raw = filtrar_duplicados(agentes_raw)
        
        # Mapear estados de los agentes
        for agente in agentes_raw:
            estado_backend = agente.get("estado", "R1_NORMAL")
            agente["estado"] = ESTADO_MAP.get(estado_backend, "R0_ESTABLE")
        
        # Formatear agentes para el frontend
        agentes_formateados = []
        for idx, agente in enumerate(agentes_raw):
            agente_formateado = formatear_agente_para_frontend(
                agente,
                idx,
                len(agentes_raw),
                centros_info
            )
            agentes_formateados.append(agente_formateado)
        
        # Calcular distribución de estados
        distribucion = calcular_distribucion(agentes_formateados)
        
        # Construir payload con agentes formateados
        payload = {
            "type": "snapshot",
            "data": {
                "agentes": agentes_formateados,
                "total_agentes": len(agentes_formateados),
                "mes_actual": estado.get("mes_actual", 0),
                "mes_restante": 24 - estado.get("mes_actual", 0),
                "iep_global": estado.get("iep_global", 0),
                "igr_global": estado.get("igr_global", 0),
                "distribucion_estados": distribucion
            }
        }
        
        await manager.broadcast(org_id, payload)
        print(f"[STREAM] Snapshot enviado: mes {estado.get('mes_actual', 0)}, {len(agentes_formateados)} agentes")
        
        # Velocidad ajustable (1 segundo por defecto)
        await asyncio.sleep(1.0 / manager.speed.get(org_id, 1.0))
    
    print(f"[STREAM] Loop finalizado para org {org_id}")


def calcular_distribucion(agentes: List[Dict[str, Any]]) -> Dict[str, int]:
    """Calcula la distribución de estados de los agentes"""
    distribucion = {
        "R0_ESTABLE": 0,
        "R1_ALERTA": 0,
        "R2_CONTAGIO": 0,
        "R3_SEDIMENTANDO": 0,
        "R4_NORMATIVO": 0
    }
    
    for agente in agentes:
        estado = agente.get("estado", "R0_ESTABLE")
        if estado in distribucion:
            distribucion[estado] += 1
    
    return distribucion


# ============================================================
# ENDPOINT WEBSOCKET
# ============================================================

@router.websocket("/swarm/{org_id}")
async def swarm_socket(websocket: WebSocket, org_id: str):
    await websocket.accept()
    print(f"[STREAM] Cliente conectado para org {org_id}")
    
    if org_id not in manager.connections:
        manager.connections[org_id] = set()
    manager.connections[org_id].add(websocket)
    
    if org_id not in manager.streaming_tasks or manager.streaming_tasks[org_id].done():
        manager.running[org_id] = True
        manager.paused[org_id] = False
        manager.speed[org_id] = 1.0
        manager.streaming_tasks[org_id] = asyncio.create_task(stream_loop(org_id))
        print(f"[STREAM] Loop iniciado para org {org_id}")
    
    try:
        while True:
            data = await websocket.receive_text()
            try:
                cmd = json.loads(data)
                command = cmd.get("command")
                
                if command == "pause":
                    manager.paused[org_id] = True
                    await websocket.send_text(json.dumps({"type": "status", "paused": True}))
                    print(f"[STREAM] Pausado para org {org_id}")
                    
                elif command == "resume":
                    manager.paused[org_id] = False
                    await websocket.send_text(json.dumps({"type": "status", "paused": False}))
                    print(f"[STREAM] Reanudado para org {org_id}")
                    
                elif command == "reset":
                    engine = manager.reset_engine(org_id)
                    # Obtener centros_info para el nuevo engine
                    centros_info = obtener_centros_info(engine)
                    await websocket.send_text(json.dumps({"type": "status", "reset": True}))
                    print(f"[STREAM] Reiniciado para org {org_id}")
                    
                elif command == "speed":
                    speed = cmd.get("speed", 1.0)
                    manager.speed[org_id] = max(0.1, min(5.0, speed))
                    await websocket.send_text(json.dumps({"type": "status", "speed": manager.speed[org_id]}))
                    print(f"[STREAM] Velocidad ajustada: {manager.speed[org_id]}x")
                    
                elif command == "apply_factors":
                    engine = manager.get_engine(org_id)
                    factores = cmd.get("factores", {})
                    # Aplicar factores al engine si tiene método
                    if hasattr(engine, 'aplicar_factores'):
                        engine.aplicar_factores(factores)
                    await websocket.send_text(json.dumps({"type": "status", "factors_applied": True}))
                    print(f"[STREAM] Factores aplicados: {factores}")
                    
            except json.JSONDecodeError:
                print(f"[STREAM] Error: JSON inválido recibido")
            except Exception as e:
                print(f"[STREAM] Error procesando comando: {e}")
                
    except WebSocketDisconnect:
        print(f"[STREAM] Cliente desconectado para org {org_id}")
        manager.connections[org_id].discard(websocket)