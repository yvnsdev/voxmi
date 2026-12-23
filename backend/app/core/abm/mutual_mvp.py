"""
Módulo Mutual - Mínimo Viable (MVP)
VERSIÓN LIMPIA - SIN SCORE REGULATORIO

Funcionalidades:
1. Proyección de p_evento (desde ABM)
2. Ranking de CC por riesgo (desde ABM)
3. IEI - Índice Efectividad Intervención (desde ABM)

SOLO DATOS REALES - SIN MOCK

Fecha: 28 de Junio 2026
Versión: 2.0
"""
import numpy as np
from typing import Dict, List, Optional, Any
from dataclasses import dataclass

from app.core.abm.swarm.engine import SimulationEngine
from app.core.abm.swarm.trabajador_adapter import TrabajadorAdapter


# ============================================================
# DEFINICIONES
# ============================================================

@dataclass
class RankingCC:
    """Ranking de Centro de Costo"""
    centro_id: str
    nombre: str
    igr: float
    iep: float
    p_evento: float
    score_riesgo: float  # 0-1
    prioridad: int  # 1 = más crítico


@dataclass
class IEIResultado:
    """Resultado del Índice Efectividad Intervención"""
    valor: float
    clasificacion: str  # SUPERIOR, ESPERADO, BAJO
    delta_igr_observado: float
    delta_igr_proyectado: float
    recomendacion: str


# ============================================================
# MÓDULO MUTUAL MVP
# ============================================================

class MutualMVPService:
    """
    Servicio mutual mínimo viable.
    SOLO DATOS REALES - SIN MOCK
    """

    def __init__(self, org_id: str, seed: int = 42):
        self.org_id = org_id
        self.seed = seed
        self._engine = None

    def _get_engine(self) -> SimulationEngine:
        """Obtiene o crea el engine ABM"""
        if self._engine is None:
            adapter = TrabajadorAdapter()
            self._engine = SimulationEngine(adapter)
            self._engine.inicializar(self.org_id, seed=self.seed)
        return self._engine

    def _get_estado_actual(self) -> Dict[str, Any]:
        """Obtiene el estado actual del engine"""
        engine = self._get_engine()
        return engine.get_estado_actual()

    # ============================================================
    # 1. PROYECCIÓN DE p_evento (DESDE ABM REAL)
    # ============================================================

    def proyectar_p_evento(self, meses: int = 12) -> Dict[str, Any]:
        """
        Proyecta p_evento a 12 y 24 meses.
        
        Basado en IGR real del ABM.
        """
        engine = self._get_engine()
        estado = engine.get_estado_actual()
        agentes = estado.get('agentes', [])

        if not agentes:
            return {
                'p_evento_promedio_12m': 0.0,
                'p_evento_promedio_24m': 0.0,
                'p_evento_actual': 0.0,
                'tendencia': 'sin_datos',
                'p_evento_por_cc': {}
            }

        # Calcular p_evento actual desde IGR
        igr_actual = sum([a.get('igr', 0) for a in agentes]) / len(agentes)
        p_evento_actual = min(0.95, igr_actual * 0.3)  # Escala realista

        # Proyección basada en tendencia real
        if igr_actual < 0.10:
            tendencia = 'decreciente'
            factor_12m = 0.8
            factor_24m = 0.6
        elif igr_actual < 0.20:
            tendencia = 'estable'
            factor_12m = 0.9
            factor_24m = 0.8
        else:
            tendencia = 'creciente'
            factor_12m = 1.2
            factor_24m = 1.5

        p_evento_12m = min(0.95, p_evento_actual * factor_12m)
        p_evento_24m = min(0.95, p_evento_actual * factor_24m)

        # p_evento por CC (desde ABM)
        p_evento_por_cc = {}
        agentes_por_cc = {}
        for a in agentes:
            cc_id = a.get('centro_costo_id', 'unknown')
            if cc_id not in agentes_por_cc:
                agentes_por_cc[cc_id] = []
            agentes_por_cc[cc_id].append(a)

        for cc_id, cc_agentes in agentes_por_cc.items():
            igr_cc = sum([a.get('igr', 0) for a in cc_agentes]) / len(cc_agentes)
            p_evento_cc = min(0.95, igr_cc * 0.3)
            p_evento_por_cc[cc_id] = round(p_evento_cc, 4)

        return {
            'p_evento_promedio_12m': round(p_evento_12m, 4),
            'p_evento_promedio_24m': round(p_evento_24m, 4),
            'p_evento_actual': round(p_evento_actual, 4),
            'tendencia': tendencia,
            'p_evento_por_cc': p_evento_por_cc
        }

    # ============================================================
    # 2. RANKING DE CC POR RIESGO (DESDE ABM REAL)
    # ============================================================

    def ranking_cc(self, top_n: int = 5) -> List[RankingCC]:
        """
        Genera ranking de centros de costo por riesgo.
        
        Factores (desde ABM real):
        - IGR (40%)
        - IEP (35%)
        - p_evento (25%)
        """
        engine = self._get_engine()
        estado = engine.get_estado_actual()
        agentes = estado.get('agentes', [])

        if not agentes:
            return []

        # Agrupar por CC
        agentes_por_cc = {}
        for a in agentes:
            cc_id = a.get('centro_costo_id', 'unknown')
            cc_nombre = a.get('centro_costo_nombre', cc_id)
            if cc_id not in agentes_por_cc:
                agentes_por_cc[cc_id] = {
                    'nombre': cc_nombre,
                    'agentes': []
                }
            agentes_por_cc[cc_id]['agentes'].append(a)

        # Calcular métricas por CC
        rankings = []
        for cc_id, data in agentes_por_cc.items():
            cc_agentes = data['agentes']
            igr_cc = sum([a.get('igr', 0) for a in cc_agentes]) / len(cc_agentes)
            iep_cc = sum([a.get('iep', 0) for a in cc_agentes]) / len(cc_agentes)
            p_evento_cc = min(0.95, igr_cc * 0.3)

            # Score de riesgo (0-1)
            igr_norm = min(1.0, igr_cc * 3)
            iep_norm = min(1.0, iep_cc / 4)
            p_evento_norm = min(1.0, p_evento_cc * 3)

            score = igr_norm * 0.40 + iep_norm * 0.35 + p_evento_norm * 0.25

            rankings.append(RankingCC(
                centro_id=cc_id,
                nombre=data['nombre'],
                igr=round(igr_cc, 4),
                iep=round(iep_cc, 4),
                p_evento=round(p_evento_cc, 4),
                score_riesgo=round(score, 3),
                prioridad=0
            ))

        # Ordenar por score (mayor a menor)
        rankings.sort(key=lambda x: x.score_riesgo, reverse=True)

        # Asignar prioridad
        for i, r in enumerate(rankings):
            r.prioridad = i + 1

        return rankings[:top_n]

    # ============================================================
    # 3. IEI - Índice Efectividad Intervención (DESDE ABM REAL)
    # ============================================================

    def calcular_iei(
        self,
        antes: Dict[str, float],
        despues: Dict[str, float],
        proyectado: Dict[str, float]
    ) -> IEIResultado:
        """
        Calcula el Índice Efectividad Intervención.
        
        IEI = ΔIGR_observado / ΔIGR_proyectado
        
        > 1.0: SUPERIOR (superó expectativa)
        = 1.0: ESPERADO (cumplió expectativa)
        < 1.0: BAJO (no cumplió expectativa)
        """
        delta_obs = antes.get('igr', 0) - despues.get('igr', 0)
        delta_proy = antes.get('igr', 0) - proyectado.get('igr', 0)

        if delta_proy <= 0:
            iei = 0.0
            clasificacion = 'BAJO'
            recomendacion = 'La intervención no tuvo efecto esperado'
        else:
            iei = delta_obs / delta_proy
            if iei > 1.5:
                clasificacion = 'SUPERIOR'
                recomendacion = 'La intervención superó ampliamente las expectativas'
            elif iei > 1.0:
                clasificacion = 'ESPERADO'
                recomendacion = 'La intervención cumplió con lo esperado'
            elif iei > 0.5:
                clasificacion = 'BAJO'
                recomendacion = 'La intervención no cumplió las expectativas'
            else:
                clasificacion = 'MUY BAJO'
                recomendacion = 'La intervención fue inefectiva, revisar estrategia'

        return IEIResultado(
            valor=round(iei, 3),
            clasificacion=clasificacion,
            delta_igr_observado=round(delta_obs, 4),
            delta_igr_proyectado=round(delta_proy, 4),
            recomendacion=recomendacion
        )


# ============================================================
# FUNCIÓN DE FÁBRICA
# ============================================================

def get_mutual_mvp_service(org_id: str, seed: int = 42) -> MutualMVPService:
    """Fábrica para obtener instancia del servicio mutual MVP"""
    return MutualMVPService(org_id, seed)