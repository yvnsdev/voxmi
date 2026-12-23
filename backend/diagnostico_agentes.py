"""
Diagnóstico - Verificar cuántos agentes devuelve get_estado_actual()
"""
import sys
sys.path.insert(0, 'backend')

from app.core.abm.swarm.engine import SimulationEngine
from app.core.abm.swarm.trabajador_adapter import TrabajadorAdapter

adapter = TrabajadorAdapter()
engine = SimulationEngine(adapter)
engine.inicializar('aadc8505-fa4a-4749-aa9a-4406817cb670')

# Avanzar unos meses
for _ in range(3):
    engine.tick()

# Obtener estado
estado = engine.get_estado_actual()
agentes = estado.get("agentes", [])
print(f'get_estado_actual() agentes: {len(agentes)}')

if len(agentes) > 0:
    print(f'Primer agente: {agentes[0].get("id", "sin id")}')