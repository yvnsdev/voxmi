"""
Motor de Escenarios Contrafactuales - VoxMi ABM v2.0 (MEJORADO)

Mejoras v2.0:
1. Intervenciones combinadas (múltiples dimensiones)
2. Barrido de intensidades (10%, 20%, 30%)
3. Curva de implementación gradual
4. Exportación de resultados para recomendador

Fecha: 28 de Junio 2026
Versión: 2.0
"""
import copy
import numpy as np
import pandas as pd
from typing import Dict, List, Optional, Tuple, Any, Union
from dataclasses import dataclass, field
from datetime import datetime

from app.core.abm.swarm.engine import SimulationEngine
from app.core.abm.swarm.trabajador_adapter import TrabajadorAdapter
from app.core.abm.voxmi_ml_abm import calcular_iep, IGR_CRITICO, IGR_ALERTA


# ============================================================
# DEFINICIONES
# ============================================================

@dataclass
class Intervencion:
    """Definición de una intervención en una dimensión"""
    dimension: str          # CT, EM, QL, VU, etc.
    intensidad: float       # 0.0 - 1.0 (reducción)
    mes_inicio: int = 3     # Mes de inicio (default: 3)
    duracion: str = 'sostenida'  # 'puntual', 'sostenida', 'decreciente'
    lambda_impl: float = 2.0  # meses hasta 63% del efecto


@dataclass
class EscenarioMejorado:
    """Definición de un escenario con intervenciones combinadas"""
    id: str
    nombre: str
    descripcion: str
    intervenciones: List[Intervencion]
    meses: int = 24
    cc_id: Optional[str] = None


@dataclass
class ResultadoEscenarioMejorado:
    """Resultados de un escenario mejorado"""
    escenario_id: str
    nombre: str
    igr_final: float
    iep_final: float
    tvq: int
    igr_historial: List[float]
    iep_historial: List[float]
    delta_igr: float        # vs base
    delta_iep: float        # vs base
    delta_tvq: float        # meses ganados
    reduccion_evento: float # %
    roi: float
    impacto_por_dimension: Dict[str, float]  # impacto de cada dimensión
    recomendacion: str


# ============================================================
# MOTOR DE ESCENARIOS MEJORADO
# ============================================================

class ScenarioEngineMejorado:
    """
    Motor para simulación de escenarios con intervenciones combinadas.
    """

    def __init__(self, org_id: str, seed: int = 42):
        self.org_id = org_id
        self.seed = seed
        self.base_resultados = None
        self.cache_escenarios = {}

    def _crear_engine(self) -> SimulationEngine:
        """Crea una instancia del engine ABM"""
        adapter = TrabajadorAdapter()
        engine = SimulationEngine(adapter)
        engine.inicializar(self.org_id, seed=self.seed)
        return engine

    def simular_base(self, meses: int = 24) -> Dict[str, Any]:
        """
        Ejecuta simulación base (sin intervención).
        """
        if self.base_resultados is not None:
            return self.base_resultados

        engine = self._crear_engine()
        historial_igr = []
        historial_iep = []

        for mes in range(1, meses + 1):
            engine.tick()
            estado = engine.get_estado_actual()
            agentes = estado.get('agentes', [])
            
            if agentes:
                ieps = [a.get('iep', 0) for a in agentes]
                igrs = [a.get('igr', 0) for a in agentes]
                iep_prom = sum(ieps) / len(ieps)
                igr_prom = sum(igrs) / len(igrs)
            else:
                iep_prom = 0.0
                igr_prom = 0.0
            
            historial_igr.append(igr_prom)
            historial_iep.append(iep_prom)

        tvq = self._calcular_tvq(historial_igr)

        self.base_resultados = {
            'historial_igr': historial_igr,
            'historial_iep': historial_iep,
            'tvq': tvq,
            'igr_final': historial_igr[-1] if historial_igr else 0,
            'iep_final': historial_iep[-1] if historial_iep else 0,
            'meses': meses
        }
        return self.base_resultados

    def _calcular_tvq(self, historial_igr: List[float]) -> int:
        """Calcula TVQ (primer mes donde IGR ≥ IGR_CRITICO)"""
        meses = len(historial_igr)
        for i, igr in enumerate(historial_igr):
            if igr >= IGR_CRITICO:
                return i + 1
        return meses + 1

    def _calcular_progreso_implementacion(
        self,
        mes_actual: int,
        mes_inicio: int,
        duracion: str,
        lambda_impl: float
    ) -> float:
        """
        Calcula el progreso de la implementación según la curva.
        """
        if mes_actual < mes_inicio:
            return 0.0

        t = mes_actual - mes_inicio

        if duracion == 'puntual':
            return 1.0 if t == 0 else 0.0
        elif duracion == 'sostenida':
            return 1.0
        elif duracion == 'decreciente':
            return np.exp(-t / lambda_impl)
        elif duracion == 'gradual':
            # 30% en mes 0, 60% en mes 3, 100% en mes 6
            if t <= 3:
                return 0.30 + (t / 3) * 0.30
            elif t <= 6:
                return 0.60 + ((t - 3) / 3) * 0.40
            else:
                return 1.0
        else:
            return 1.0

    def _aplicar_intervenciones(
        self,
        engine: SimulationEngine,
        escenario: EscenarioMejorado,
        mes_actual: int
    ) -> None:
        """
        Aplica las intervenciones del escenario al engine.
        """
        for intervencion in escenario.intervenciones:
            progreso = self._calcular_progreso_implementacion(
                mes_actual,
                intervencion.mes_inicio,
                intervencion.duracion,
                intervencion.lambda_impl
            )

            if progreso <= 0:
                continue

            factor = intervencion.intensidad * progreso
            dimension = intervencion.dimension

            for agente in engine.agentes:
                if escenario.cc_id and agente.centro_id != escenario.cc_id:
                    continue

                if agente.dims_reales is None:
                    agente.dims_reales = {}

                valor_actual = agente.dims_reales.get(dimension, 2.5)
                # Reducción de la dimensión
                nuevo_valor = max(0.0, valor_actual * (1 - factor))
                agente.dims_reales[dimension] = nuevo_valor

    def ejecutar_escenario(
        self,
        escenario: EscenarioMejorado
    ) -> ResultadoEscenarioMejorado:
        """
        Ejecuta un escenario completo y retorna resultados comparativos.
        """
        # 1. Simulación base
        base = self.simular_base(escenario.meses)

        # 2. Simulación con escenario
        engine = self._crear_engine()
        historial_igr = []
        historial_iep = []

        for mes in range(1, escenario.meses + 1):
            self._aplicar_intervenciones(engine, escenario, mes)
            engine.tick()

            estado = engine.get_estado_actual()
            agentes = estado.get('agentes', [])

            if agentes:
                ieps = [a.get('iep', 0) for a in agentes]
                igrs = [a.get('igr', 0) for a in agentes]
                iep_prom = sum(ieps) / len(ieps)
                igr_prom = sum(igrs) / len(igrs)
            else:
                iep_prom = 0.0
                igr_prom = 0.0

            historial_igr.append(igr_prom)
            historial_iep.append(iep_prom)

        tvq = self._calcular_tvq(historial_igr)

        # 3. Calcular diferencias
        delta_igr = base['igr_final'] - historial_igr[-1]
        delta_iep = base['iep_final'] - historial_iep[-1]
        delta_tvq = tvq - base['tvq']

        # 4. Calcular reducción de evento (proxy)
        if base['igr_final'] > 0:
            reduccion_evento = (delta_igr / max(base['igr_final'], 0.001)) * 100
        else:
            reduccion_evento = 0.0

        # 5. ROI estimado
        reduccion_licencias = reduccion_evento * 2.0  # 1% IGR = 2% licencias
        roi = reduccion_licencias * 0.5  # Conservador

        # 6. Impacto por dimensión
        impacto_por_dimension = {}
        for intervencion in escenario.intervenciones:
            dim = intervencion.dimension
            # Estimar impacto individual (simplificado)
            # En producción, se haría una simulación por separado
            impacto_por_dimension[dim] = delta_igr * (0.5 / len(escenario.intervenciones))

        # 7. Recomendación
        if delta_igr > 0.05:
            recomendacion = f"ALTA EFECTIVIDAD: reducción de {delta_igr:.3f} en IGR"
        elif delta_igr > 0.02:
            recomendacion = f"EFECTIVIDAD MODERADA: reducción de {delta_igr:.3f} en IGR"
        elif delta_igr > 0:
            recomendacion = f"EFECTIVIDAD BAJA: reducción de {delta_igr:.3f} en IGR"
        else:
            recomendacion = "SIN EFECTO SIGNIFICATIVO"

        return ResultadoEscenarioMejorado(
            escenario_id=escenario.id,
            nombre=escenario.nombre,
            igr_final=historial_igr[-1],
            iep_final=historial_iep[-1],
            tvq=tvq,
            igr_historial=historial_igr,
            iep_historial=historial_iep,
            delta_igr=delta_igr,
            delta_iep=delta_iep,
            delta_tvq=delta_tvq,
            reduccion_evento=reduccion_evento,
            roi=roi,
            impacto_por_dimension=impacto_por_dimension,
            recomendacion=recomendacion
        )

    def ejecutar_barrido_intensidades(
        self,
        dimensiones: List[str],
        intensidades: List[float] = [0.10, 0.20, 0.30],
        mes_inicio: int = 3
    ) -> Dict[str, List[ResultadoEscenarioMejorado]]:
        """
        Ejecuta un barrido de intensidades para cada dimensión.
        """
        resultados = {}

        for dim in dimensiones:
            resultados[dim] = []
            for intensidad in intensidades:
                escenario = EscenarioMejorado(
                    id=f'BARRIO_{dim}_{intensidad:.0f}',
                    nombre=f'Reducción de {dim} en {intensidad*100:.0f}%',
                    descripcion=f'Reducir {dim} en {intensidad*100:.0f}%',
                    intervenciones=[
                        Intervencion(
                            dimension=dim,
                            intensidad=intensidad,
                            mes_inicio=mes_inicio,
                            duracion='gradual'
                        )
                    ]
                )
                resultado = self.ejecutar_escenario(escenario)
                resultados[dim].append(resultado)

        return resultados

    def ejecutar_escenario_combinado(
        self,
        intervenciones: List[Tuple[str, float]],
        nombre: str = None,
        mes_inicio: int = 3
    ) -> ResultadoEscenarioMejorado:
        """
        Ejecuta un escenario con múltiples dimensiones combinadas.
        
        Args:
            intervenciones: Lista de (dimensión, intensidad)
            nombre: Nombre del escenario
            mes_inicio: Mes de inicio de las intervenciones
        """
        if nombre is None:
            nombre = ' + '.join([f'{dim} ({intensidad*100:.0f}%)' for dim, intensidad in intervenciones])

        escenario = EscenarioMejorado(
            id=f'COMB_{"_".join([dim for dim, _ in intervenciones])}',
            nombre=nombre,
            descripcion=f'Intervención combinada: {nombre}',
            intervenciones=[
                Intervencion(
                    dimension=dim,
                    intensidad=intensidad,
                    mes_inicio=mes_inicio,
                    duracion='gradual'
                )
                for dim, intensidad in intervenciones
            ]
        )

        return self.ejecutar_escenario(escenario)


# ============================================================
# FUNCIÓN DE FÁBRICA
# ============================================================

def get_scenario_engine_mejorado(org_id: str, seed: int = 42) -> ScenarioEngineMejorado:
    """Fábrica para obtener instancia del motor de escenarios mejorado"""
    return ScenarioEngineMejorado(org_id, seed)