"""
Módulo Mutual - Clase Base
Contiene métodos comunes para todos los niveles
"""
from typing import Dict, List, Optional, Any
import time
from app.core.abm.swarm.engine import SimulationEngine
from app.core.abm.swarm.trabajador_adapter import TrabajadorAdapter


class MutualBaseService:
    """Clase base con métodos comunes para el módulo mutual"""

    # ================================================================
    # CACHE GLOBAL A NIVEL DE CLASE (Compartido entre todas las instancias)
    # ================================================================
    _empresas_cache = None

    def __init__(self, org_id: str = None, seed: int = 42, avanzar: int = 12):
        self.org_id = org_id
        self.seed = seed
        self.avanzar = avanzar  # Número de ticks a avanzar para tener datos reales
        self._target_org = org_id or "aadc8505-fa4a-4749-aa9a-4406817cb670"

    def _get_engine(self, org_id: str = None) -> SimulationEngine:
        """
        Obtiene el engine para una organización específica.
        Usa cache global por org_id.
        """
        target_org = org_id or self._target_org
        
        # Usar la función global con cache por org_id
        engine = get_global_engine(target_org, self.seed, self.avanzar)
        return engine

    def _get_estado_actual(self, org_id: str = None) -> Dict[str, Any]:
        """Obtiene el estado actual del engine"""
        engine = self._get_engine(org_id)
        return engine.get_estado_actual()

    def _get_agentes_objetos(self, org_id: str = None) -> List:
        """Obtiene lista de objetos agentes del engine"""
        engine = self._get_engine(org_id)
        return engine.agentes

    def _calcular_igr_promedio(self, agentes: List) -> float:
        """
        Calcula IGR promedio de agentes usando la fórmula λ·IRC + (1-λ)·IRA
        MT Capítulo 4.3.3
        """
        if not agentes:
            return 0.0
        try:
            lambda_igr = 0.65  # MT Capítulo 4.3.3
            igrs = []
            for a in agentes:
                if hasattr(a, 'igr') and a.igr is not None:
                    igrs.append(a.igr)
                elif hasattr(a, 'irc') and hasattr(a, 'ira'):
                    # Calcular IGR según MT Capítulo 4.3.3
                    igr = lambda_igr * a.irc + (1 - lambda_igr) * a.ira
                    igrs.append(igr)
                else:
                    igrs.append(0.0)
            return sum(igrs) / len(igrs) if igrs else 0.0
        except:
            return 0.0

    def _calcular_iep_promedio(self, agentes: List) -> float:
        """Calcula IEP promedio de agentes"""
        if not agentes:
            return 0.0
        try:
            ieps = []
            for a in agentes:
                if hasattr(a, 'iep') and a.iep is not None:
                    ieps.append(a.iep)
                else:
                    ieps.append(0.0)
            return sum(ieps) / len(ieps) if ieps else 0.0
        except:
            return 0.0

    def _calcular_p_evento(self, igr: float) -> float:
        """Calcula p_evento desde IGR"""
        return min(0.95, igr * 0.3)

    def listar_empresas(self) -> List[Dict[str, str]]:
        """Lista todas las empresas disponibles"""
        if self._empresas_cache is not None:
            return self._empresas_cache

        try:
            adapter = TrabajadorAdapter()
            empresas = adapter.listar_empresas()
            self._empresas_cache = empresas
            return empresas
        except Exception as e:
            print(f"[MUTUAL] Error listando empresas: {e}")
            return [
                {'id': 'aadc8505-fa4a-4749-aa9a-4406817cb670', 'razon_social': 'Empresa A - Ciclo Activo'},
                {'id': 'bfe7e03e-0092-4d31-abcd-bfe69ad8f947', 'razon_social': 'Empresa B - Diagnóstico Realizado'},
                {'id': '31661ac5-48f2-4672-a38c-3229e4fc8a9d', 'razon_social': 'Empresa C - Comité Activo'},
            ]

    def get_estado_empresa(self, org_id: str) -> Dict[str, Any]:
        """Obtiene estado completo de una empresa"""
        try:
            agentes = self._get_agentes_objetos(org_id)
            igr = self._calcular_igr_promedio(agentes)
            iep = self._calcular_iep_promedio(agentes)
            n_agentes = len(agentes)
        except Exception as e:
            print(f"[MUTUAL] Error obteniendo estado de empresa {org_id}: {e}")
            igr = 0.0
            iep = 0.0
            n_agentes = 0

        p_evento = self._calcular_p_evento(igr)

        # Tendencia basada en IGR
        if igr < 0.10:
            tendencia = 'decreciente'
        elif igr < 0.20:
            tendencia = 'estable'
        else:
            tendencia = 'creciente'

        return {
            'organizacion_id': org_id,
            'igr': round(igr, 4),
            'iep': round(iep, 4),
            'p_evento': round(p_evento, 4),
            'tendencia': tendencia,
            'n_agentes': n_agentes,
            'score': round(min(1.0, igr * 2), 3),
            'nivel': self._get_nivel_riesgo(igr),
            'riesgo': self._get_riesgo_texto(igr)
        }

    def _get_nivel_riesgo(self, igr: float) -> str:
        if igr >= 0.30: return 'C'
        if igr >= 0.20: return 'B-'
        if igr >= 0.10: return 'B+'
        return 'A'

    def _get_riesgo_texto(self, igr: float) -> str:
        if igr >= 0.30: return 'Crítico'
        if igr >= 0.20: return 'Alto'
        if igr >= 0.10: return 'Moderado'
        return 'Bajo'


# ================================================================
# INICIALIZACIÓN DEL ENGINE CON CACHE POR ORGANIZACIÓN
# ================================================================

_engine_cache = {}  # Cache global por org_id

def get_global_engine(org_id: str = "aadc8505-fa4a-4749-aa9a-4406817cb670", seed: int = 42, avanzar: int = 12):
    """
    Obtiene el engine para una organización, inicializándolo si es necesario.
    Cada organización tiene su propio engine en cache.
    """
    cache_key = f"{org_id}_{seed}"
    
    # Verificar si ya existe en cache
    if cache_key in _engine_cache:
        engine = _engine_cache[cache_key]
        if engine.mes_actual >= avanzar:
            return engine
        else:
            print(f"[MUTUAL] ⚠️ Engine para {org_id[:8]} solo tiene {engine.mes_actual} ticks, necesito {avanzar}")
    
    print(f"[MUTUAL] ⏳ Inicializando engine para {org_id[:8]}...")
    start = time.time()
    
    try:
        adapter = TrabajadorAdapter()
        engine = SimulationEngine(adapter)
        engine.inicializar(org_id, seed=seed)
        
        for i in range(avanzar):
            engine.tick()
        
        _engine_cache[cache_key] = engine
        elapsed = time.time() - start
        print(f"[MUTUAL] ✅ Engine para {org_id[:8]} inicializado en {elapsed:.1f}s con {len(engine.agentes)} agentes")
        return engine
        
    except Exception as e:
        print(f"[MUTUAL] ❌ Error inicializando engine para {org_id[:8]}: {e}")
        raise


def get_all_engines():
    """
    Inicializa los engines para todas las organizaciones con datos CEAL-SM.
    """
    from app.core.abm.swarm.trabajador_adapter import TrabajadorAdapter
    import time
    
    adapter = TrabajadorAdapter()
    empresas = adapter.listar_empresas()
    
    print(f"[MUTUAL] 📊 Inicializando engines para {len(empresas)} organizaciones...")
    
    for empresa in empresas:
        org_id = empresa['id']
        try:
            get_global_engine(org_id)
        except Exception as e:
            print(f"[MUTUAL] ⚠️ Error inicializando engine para {org_id[:8]}: {e}")
    
    print(f"[MUTUAL] ✅ Todos los engines inicializados")