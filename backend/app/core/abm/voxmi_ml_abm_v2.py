# =============================================================================
# VOXMi - NÚCLEO DINÁMICO DEL SISTEMA v2.0
# =============================================================================
# Versión: 6.1 (MLParameters Integrado)
# Fecha: Junio 2026
# =============================================================================

import numpy as np
import pandas as pd
from typing import Dict, List, Optional, Tuple, Any
from dataclasses import dataclass, field
from copy import deepcopy
import warnings
import random

warnings.filterwarnings('ignore')

from app.core.abm.ml_inference import MLParameters, get_ml_parameters
from app.core.abm.constantes import (
    clasificar_estado,
    IGR_REFERENCIA, IGR_ALERTA, IGR_CRITICO,
    IGR_BASAL_REF  # alias compatibilidad — deprecar Paso 7
)

# =============================================================================
# 1. PARÁMETROS DE FALLBACK
# =============================================================================

FALLBACK_PESOS_IEP: Dict[str, float] = {
    'VU': 0.700, 'RC': 0.418, 'CJ': 0.403,
    'TV': 0.348, 'CT': 0.346, 'EM': 0.313, 'QL': 0.287
}

FALLBACK_Wc: Dict[str, float] = {
    'RC': 0.1488, 'CT': 0.1190, 'QL': 0.1190, 'CJ': 0.1296,
    'DP': 0.0797, 'TV': 0.0893, 'CM': 0.0797, 'IT': 0.0797,
    'VU': 0.0499, 'VA': 0.0384, 'EM': 0.0336, 'CR': 0.0336
}

FALLBACK_Wa: Dict[str, float] = {
    'RC': 0.0624, 'CT': 0.0624, 'QL': 0.0624, 'CJ': 0.0998,
    'DP': 0.0374, 'TV': 0.0873, 'CM': 0.0624, 'IT': 0.0624,
    'VU': 0.0998, 'VA': 0.1403, 'EM': 0.1237, 'CR': 0.0998
}

FALLBACK_GAMMA_C: float = 0.12
FALLBACK_GAMMA_A: float = 0.20
FALLBACK_GAMMA_A_VA_CR: float = 0.28
FALLBACK_LAMBDA_IGR: float = 0.65
FALLBACK_ALPHA: float = 0.08
FALLBACK_BETA: float = 0.10
FALLBACK_SIGMA_IRA: float = 0.015
FALLBACK_P_BASE: float = 0.0145
FALLBACK_ALPHA0: float = -4.219

UMBRAL_IEP_VA: float = 2.371
UMBRAL_IEP_AR: float = 2.615
# Umbrales IGR importados desde constantes.py §8.3 v1.2
# [EVIDENCIA DIRECTA] 2026-07-05 — eliminadas definiciones
# locales. Fuente única: app.core.abm.constantes
SUMA_PESOS_IEP: float = 2.815

DIMS_INVERTIDAS: set = {'RC', 'CJ', 'QL'}
DIMS_VA_CR: set = {'VA', 'CR'}

BETA1_Z: float = 1.2
BETA2_Z: float = 1.6
BETA3_Z: float = 1.0
K_MA: int = 3
SIGMA_TAU: float = 0.20
COOLDOWN_MESES: int = 1

CARGAS_FACTORIALES: Dict[str, Dict[str, float]] = {
    'F1': {'RC': 0.73, 'CJ': 0.72, 'QL': 0.77, 'VU': 0.65},
    'F2': {'CT': 0.79, 'EM': 0.70, 'TV': 0.55},
    'F3': {'CM': 0.64, 'IT': 0.60},
    'F4': {'DP': 0.78},
    'F5': {'CR': 0.73, 'RC': 0.15, 'CJ': 0.15},
    'F6': {'VA': 0.60}
}
SIGMA_FACTORES: Dict[str, float] = {
    'F1': 0.18, 'F2': 0.18, 'F3': 0.20, 'F4': 0.15, 'F5': 0.22, 'F6': 0.15
}
SIGMA_RUIDO: float = 0.10
DIMS_TODAS: List[str] = ['CT', 'EM', 'DP', 'RC', 'CR', 'QL',
                         'CM', 'IT', 'TV', 'CJ', 'VU', 'VA']


# =============================================================================
# 2. FUNCIONES AUXILIARES
# =============================================================================

def normalizar_vu(vu_raw: float) -> float:
    """Normaliza Vulnerabilidad (VU) por percentil rank."""
    breakpoints = [
        (1.0, 0.0), (1.0, 0.2), (1.0, 0.4), (1.0, 1.0),
        (1.333, 2.0), (2.0, 3.0), (2.5, 3.6), (3.0, 3.8), (3.667, 4.0)
    ]
    if vu_raw <= breakpoints[0][0]:
        return breakpoints[0][1]
    if vu_raw >= breakpoints[-1][0]:
        return breakpoints[-1][1]
    for i in range(len(breakpoints) - 1):
        x0, y0 = breakpoints[i]
        x1, y1 = breakpoints[i + 1]
        if x0 <= vu_raw <= x1:
            t = (vu_raw - x0) / (x1 - x0) if x1 > x0 else 0
            return y0 + t * (y1 - y0)
    return vu_raw


def normalizar_carga(dims: Dict[str, float]) -> Dict[str, float]:
    """Normaliza dimensiones de escala [1,4] a carga [0,1]."""
    return {d: (v - 1.0) / 3.0 for d, v in dims.items()}


def producto_peso_carga(pesos: Dict[str, float], carga: Dict[str, float]) -> float:
    """Calcula el producto punto entre pesos y carga."""
    return sum(pesos.get(d, 0.0) * c for d, c in carga.items())


def semaforo_individual(iep: float) -> str:
    """Determina el estado de semáforo individual según IEP."""
    if iep < UMBRAL_IEP_VA:
        return 'verde'
    elif iep < UMBRAL_IEP_AR:
        return 'amarillo'
    return 'rojo'


def semaforo_organizacional(proporcion_riesgo: float) -> str:
    """Determina el estado de semáforo organizacional."""
    if proporcion_riesgo < 0.214:
        return 'verde'
    elif proporcion_riesgo < 0.340:
        return 'amarillo'
    return 'rojo'


# =============================================================================
# 3. NÚCLEO DINÁMICO
# =============================================================================

class NucleoDinamico:
    def __init__(self, params: Optional[MLParameters] = None, rng: Optional[np.random.Generator] = None):
        self.rng = rng or np.random.default_rng()
        
        if params is not None:
            self.gamma_c = params.gamma_c
            self.gamma_a = params.gamma_a
            self.gamma_a_va_cr = params.gamma_a_va_cr
            self.lambda_igr = params.lambda_igr
            self.alpha = params.alpha
            self.beta = params.beta
            self.sigma_ira = params.sigma_ira
            self.pesos_iep = params.pesos_iep
            self.Wc = params.wc
            self.Wa = params.wa
            self.p_base = params.p_base
            self.alpha0 = params.alpha0
        else:
            self.gamma_c = FALLBACK_GAMMA_C
            self.gamma_a = FALLBACK_GAMMA_A
            self.gamma_a_va_cr = FALLBACK_GAMMA_A_VA_CR
            self.lambda_igr = FALLBACK_LAMBDA_IGR
            self.alpha = FALLBACK_ALPHA
            self.beta = FALLBACK_BETA
            self.sigma_ira = FALLBACK_SIGMA_IRA
            self.pesos_iep = FALLBACK_PESOS_IEP
            self.Wc = FALLBACK_Wc
            self.Wa = FALLBACK_Wa
            self.p_base = FALLBACK_P_BASE
            self.alpha0 = FALLBACK_ALPHA0
        
        self.beta1_z = BETA1_Z
        self.beta2_z = BETA2_Z
        self.beta3_z = BETA3_Z
        self.k_ma = K_MA
        self.sigma_tau = SIGMA_TAU
        self.cargas = CARGAS_FACTORIALES
        self.sigma_factores = SIGMA_FACTORES
        self.sigma_ruido = SIGMA_RUIDO

    def _tiene_dims_va_cr(self, carga: Dict[str, float]) -> bool:
        return any(dim in DIMS_VA_CR and carga.get(dim, 0.0) > 0.0 for dim in DIMS_VA_CR)
    
    def actualizar_irc(self, irc_prev: float, dims: Dict[str, float], mitigacion: float = 0.0) -> float:
        carga = normalizar_carga(dims)
        wc_c = producto_peso_carga(self.Wc, carga)
        irc_nuevo = (1.0 - self.gamma_c) * irc_prev + self.alpha * wc_c - self.beta * mitigacion
        return float(np.clip(irc_nuevo, 0.0, 1.0))
    
    def actualizar_ira(self, ira_prev: float, dims: Dict[str, float], mitigacion: float = 0.0) -> float:
        carga = normalizar_carga(dims)
        gamma = self.gamma_a_va_cr if self._tiene_dims_va_cr(carga) else self.gamma_a
        wa_c = producto_peso_carga(self.Wa, carga)
        eps = self.sigma_ira * self.rng.standard_normal()
        ira_nuevo = (1.0 - gamma) * ira_prev + self.alpha * wa_c - self.beta * mitigacion + eps
        return float(np.clip(ira_nuevo, 0.0, 1.0))
    
    def calcular_igr(self, irc: float, ira: float) -> float:
        return self.lambda_igr * irc + (1.0 - self.lambda_igr) * ira
    
    def calcular_probabilidad_evento(self, igr: float, historial_irc: List[float],
                                     historial_ira_quincenas: List[float],
                                     alpha0: float, eta_i: float = 0.0) -> float:
        ventana_irc = historial_irc[-self.k_ma:] if len(historial_irc) >= self.k_ma else historial_irc
        ma_k = float(np.mean(ventana_irc)) if ventana_irc else igr
        ventana_ira = historial_ira_quincenas[-2:]
        ira_peak = float(np.max(ventana_ira)) if ventana_ira else igr
        z = self.beta1_z * igr + self.beta2_z * ma_k + self.beta3_z * ira_peak
        return float(1.0 / (1.0 + np.exp(-(alpha0 + z - eta_i))))


# =============================================================================
# 4. GENERADOR DE DIMENSIONES
# =============================================================================

class GeneradorDimensiones:
    PERFILES_BASE: Dict[str, Dict[str, float]] = {
        'oficina': {'CT': 2.10, 'EM': 2.20, 'DP': 2.50, 'RC': 2.80, 'CR': 2.00,
                    'QL': 2.60, 'CM': 2.70, 'IT': 2.30, 'TV': 2.50, 'CJ': 2.70,
                    'VU': 2.10, 'VA': 1.20},
        'terreno': {'CT': 2.90, 'EM': 2.70, 'DP': 2.30, 'RC': 2.30, 'CR': 2.30,
                    'QL': 2.50, 'CM': 2.40, 'IT': 2.50, 'TV': 2.40, 'CJ': 2.40,
                    'VU': 2.80, 'VA': 1.40},
        'callcenter': {'CT': 3.20, 'EM': 3.10, 'DP': 2.20, 'RC': 2.20, 'CR': 2.50,
                       'QL': 2.30, 'CM': 2.30, 'IT': 2.40, 'TV': 2.20, 'CJ': 2.20,
                       'VU': 2.70, 'VA': 1.50},
        'comercial': {'CT': 3.10, 'EM': 2.90, 'DP': 2.40, 'RC': 2.40, 'CR': 2.40,
                      'QL': 2.40, 'CM': 2.50, 'IT': 2.40, 'TV': 2.30, 'CJ': 2.30,
                      'VU': 2.60, 'VA': 1.30},
        'bodega': {'CT': 2.80, 'EM': 2.40, 'DP': 2.30, 'RC': 2.50, 'CR': 2.20,
                   'QL': 2.40, 'CM': 2.60, 'IT': 2.30, 'TV': 2.60, 'CJ': 2.50,
                   'VU': 2.50, 'VA': 1.20},
        'tecnico': {'CT': 2.70, 'EM': 2.50, 'DP': 2.40, 'RC': 2.60, 'CR': 2.10,
                    'QL': 2.50, 'CM': 2.50, 'IT': 2.40, 'TV': 2.50, 'CJ': 2.60,
                    'VU': 2.40, 'VA': 1.20},
        'atencion': {'CT': 2.50, 'EM': 2.60, 'DP': 2.40, 'RC': 2.70, 'CR': 2.20,
                     'QL': 2.60, 'CM': 2.60, 'IT': 2.40, 'TV': 2.40, 'CJ': 2.70,
                     'VU': 2.30, 'VA': 1.30}
    }
    
    def __init__(self, params: Optional[MLParameters] = None, rng: Optional[np.random.Generator] = None):
        self.rng = rng or np.random.default_rng()
        self.params = params
        self.cargas = CARGAS_FACTORIALES
        self.sigma_factores = SIGMA_FACTORES
        self.sigma_ruido = SIGMA_RUIDO
    
    def _generar_factores(self) -> Dict[str, float]:
        factores = {}
        for factor, sigma in self.sigma_factores.items():
            factores[factor] = self.rng.uniform(0, sigma)
        return factores
    
    def _aplicar_factores(self, base: Dict[str, float], factores: Dict[str, float]) -> Dict[str, float]:
        resultado = base.copy()
        for factor, valor_factor in factores.items():
            cargas_factor = self.cargas.get(factor, {})
            for dim, carga in cargas_factor.items():
                if dim in resultado:
                    resultado[dim] += carga * valor_factor
        return resultado
    
    def generar(self, perfil: str, incluir_va: bool = True, dims_reales: Dict[str, float] = None) -> Dict[str, float]:
        """Genera dimensiones para un período."""
        if dims_reales:
            # ✅ USAR DATOS REALES SIN MODIFICACIONES
            dims = {k: max(1.0, min(4.0, v)) for k, v in dims_reales.items()}
        else:
            base = self.PERFILES_BASE.get(perfil, self.PERFILES_BASE['oficina']).copy()
            factores = self._generar_factores()
            dims = self._aplicar_factores(base, factores)
            
            for d in dims:
                dims[d] += self.rng.normal(0, self.sigma_ruido)
                dims[d] = np.clip(dims[d], 1.0, 4.0)
        
        if not incluir_va:
            dims.pop('VA', None)
        
        return dims


# =============================================================================
# 5. AGENTE TRABAJADOR
# =============================================================================

@dataclass
class EstadoAgente:
    irc: float
    ira: float
    igr: float
    iep: float
    p_evento: float
    licencia: bool
    dims: Dict[str, float]


class AgenteTrabajador:
    def __init__(
        self,
        id_agente: str,
        perfil: str,
        carga_base: float,
        generador_dimensiones: GeneradorDimensiones,
        p_base: float,
        alpha0: float,
        centro_id: str = '',
        centro_nombre: str = '',
        pos_x: float = 0.0,
        pos_y: float = 0.0,
        pesos_iep: Optional[Dict[str, float]] = None,
        dims_reales: Optional[Dict[str, float]] = None,
        rng: Optional[np.random.Generator] = None,
        eta_i: Optional[float] = None,
        ml_params: Optional[MLParameters] = None
    ):
        self.id = id_agente
        self.perfil = perfil
        self.carga_base = carga_base
        self.centro_id = centro_id
        self.centro_nombre = centro_nombre
        self.pos_x = pos_x
        self.pos_y = pos_y
        self.dims_reales = dims_reales or {}

        # CAPA MICROPULSO — percepción observada mes a mes
        # Separada de dims_reales (ancla CEAL-SM) para trazabilidad
        # [EVIDENCIA DIRECTA] 2026-07-08 — Bloque B
        # Estructura: {dimension: {mes: valor_percibido}}
        # Poblado por SimulationEngine.actualizar_dims_desde_micropulso()
        # [PENDIENTE TRL5] conectar a registrar_respuesta()
        self.dims_micropulso: Dict[str, Dict[int, float]] = {}

        self.rng = rng or np.random.default_rng()
        
        self._nucleo = NucleoDinamico(params=ml_params, rng=self.rng)
        
        if ml_params is not None:
            self.pesos_iep = ml_params.pesos_iep
            self.p_base = ml_params.p_base
            self.alpha0 = ml_params.alpha0
        else:
            self.pesos_iep = pesos_iep or FALLBACK_PESOS_IEP
            self.p_base = p_base or FALLBACK_P_BASE
            self.alpha0 = alpha0 or FALLBACK_ALPHA0
        
        self.generador_dimensiones = generador_dimensiones
        self.eta = eta_i if eta_i is not None else float(self.rng.normal(0.0, SIGMA_TAU))
        
        # Inicializar desde equilibrio dimensional si hay datos reales
        # [EVIDENCIA DIRECTA] 2026-07-05 — CEO aprobado
        # Fórmula: irc0 = (alpha/gamma_c)*Wc·normalizar(dims_reales)
        # Protocolo ODD: heterogeneidad inicial desde CEAL-SM real
        if self.dims_reales:
            self.irc, self.ira = \
                self._calcular_irc0_ira0_desde_dims(self.dims_reales)
        else:
            self.irc = 0.0
            self.ira = 0.0
            import logging
            logging.getLogger(__name__).warning(
                f"Agente {self.id}: sin dims_reales — "
                f"IRC/IRA inicializados en 0.0"
            )
        self.hist_irc = []
        self.hist_ira_quincenas = []
        self.hist_igr = []   # IGR por mes — señal real del ABM
        self.hist_iep = []   # IEP por mes — [PENDIENTE] señal real
                             # cuando micropulsos conecten dims_reales
        self._meses_cooldown = 0
        self.iep = self._calcular_iep(self.dims_reales) if self.dims_reales else 0.0

    def _calcular_iep(self, dims: Dict[str, float]) -> float:
        """
        Calcula el IEP para este agente usando sus pesos.
        NOTA: dims YA están en escala [1,4] (normalizadas por el generador)
        """
        # 1. Obtener pesos
        if self.pesos_iep is not None and self.pesos_iep:
            pesos = self.pesos_iep
        else:
            pesos = FALLBACK_PESOS_IEP
        
        # 2. Calcular IEP (sin re-normalizar)
        numerador = 0.0
        for dim, peso in pesos.items():
            valor = dims[dim]
            if dim == 'VU':
                valor = normalizar_vu(valor)
            elif dim in DIMS_INVERTIDAS:
                valor = 4.0 - valor
            numerador += peso * valor
        
        return numerador / SUMA_PESOS_IEP

    def _calcular_irc0_ira0_desde_dims(
        self,
        dims_reales: Dict[str, float]
    ) -> tuple:
        """
        Calcula IRC0/IRA0 desde punto de equilibrio dimensional.
        [EVIDENCIA DIRECTA] 2026-07-05 — CEO aprobado
        Protocolo ODD: inicialización heterogénea desde datos reales.
        Fórmula: irc0 = (alpha/gamma_c) * Wc·normalizar(dims)
        normalizar: (v-1)/3.0 — igual que NucleoDinamico.normalizar_carga()
        Lee parámetros de self._nucleo — respeta MLParameters por org.
        """
        if not dims_reales:
            return 0.0, 0.0

        # Clipear a [1,4] antes de normalizar — igual que
        # GeneradorDimensiones.generar() — evita cargas negativas
        # por valores fuera de rango en ceal_sm_respuesta
        # [EVIDENCIA DIRECTA] 2026-07-05 — 5 agentes con IRC0=0.0
        # por dims < 1.0 en DB (DP=0.0, RC=0.0, etc.)
        carga = {
            d: max(0.0, min(1.0, (max(1.0, min(4.0, v)) - 1.0) / 3.0))
            for d, v in dims_reales.items()
        }

        # Producto punto con pesos del NucleoDinamico de este agente
        wc_d = sum(
            self._nucleo.Wc.get(d, 0.0) * c
            for d, c in carga.items()
        )
        wa_d = sum(
            self._nucleo.Wa.get(d, 0.0) * c
            for d, c in carga.items()
        )

        # Punto de equilibrio: irc_eq = (alpha/gamma_c)*Wc·D
        irc0 = float(np.clip(
            (self._nucleo.alpha / self._nucleo.gamma_c) * wc_d,
            0.0, 1.0
        ))
        ira0 = float(np.clip(
            (self._nucleo.alpha / self._nucleo.gamma_a) * wa_d,
            0.0, 1.0
        ))
        return irc0, ira0

    def _calcular_iep_dinamico(
        self, mes_actual: int
    ) -> float:
        """
        IEP dinámico que integra dims_reales (CEAL-SM)
        y dims_micropulso (percepción observada).

        Ponderación temporal: el micropulso gana peso
        gradualmente. Máximo 70% para preservar ancla CEAL-SM.

        [EVIDENCIA DIRECTA] 2026-07-08
        [PENDIENTE TRL5] delta_iep real cuando micropulsos
        conecten dims_reales.
        """
        if not self.dims_micropulso:
            # Sin micropulsos: IEP desde dims_reales puro
            return self._calcular_iep(self.dims_reales)

        dims_efectivas = {}
        for dim in self.dims_reales:
            valor_ceal = self.dims_reales.get(dim, 0.0)

            if dim in self.dims_micropulso:
                # Micropulsos disponibles para esta dimensión
                meses_mp = [
                    m for m in self.dims_micropulso[dim]
                    if m <= mes_actual
                ]
                if meses_mp:
                    valor_mp = self.dims_micropulso[dim][
                        max(meses_mp)]
                    # Peso crece con N micropulsos, máx 70%
                    peso_mp = min(0.70, 0.10 * len(meses_mp))
                    dims_efectivas[dim] = (
                        (1 - peso_mp) * valor_ceal +
                        peso_mp * valor_mp
                    )
                else:
                    dims_efectivas[dim] = valor_ceal
            else:
                dims_efectivas[dim] = valor_ceal

        return self._calcular_iep(dims_efectivas)

    def get_estado_granular(self) -> Dict[str, Any]:
        current_iep = self._calcular_iep(self.generador_dimensiones.generar(self.perfil, True, self.dims_reales))
        current_igr = self._nucleo.calcular_igr(self.irc, self.ira)
        return {
            "agente_id": self.id,
            "centro_costo_id": self.centro_id,
            "pos_x": self.pos_x,
            "pos_y": self.pos_y,
            "estado_salud_mental": clasificar_estado(iep=current_iep, igr=current_igr)
        }

    def actualizar(self, mes: int, mitigacion: float = 0.0, incluir_va: bool = True) -> Dict:
        dims_q1 = self.generador_dimensiones.generar(self.perfil, incluir_va, self.dims_reales)
        dims_q2 = self.generador_dimensiones.generar(self.perfil, incluir_va, self.dims_reales)

        ira_q1 = self._nucleo.actualizar_ira(self.ira, dims_q1, mitigacion)
        ira_q2 = self._nucleo.actualizar_ira(ira_q1, dims_q2, mitigacion)

        dims_promedio = {
            d: (dims_q1.get(d, 0.0) + dims_q2.get(d, 0.0)) / 2.0
            for d in set(dims_q1) | set(dims_q2)
        }
        irc_nuevo = self._nucleo.actualizar_irc(self.irc, dims_promedio, mitigacion)

        self.irc = irc_nuevo
        self.ira = ira_q2
        self.hist_irc.append(self.irc)
        self.hist_ira_quincenas.extend([ira_q1, ira_q2])

        igr = self._nucleo.calcular_igr(self.irc, self.ira)
        # Usar IEP dinámico si hay micropulsos, estático si no
        iep = self._calcular_iep_dinamico(mes)

        self.hist_igr.append(round(igr, 4))
        self.hist_iep.append(round(iep, 4))

        p_evento = self._nucleo.calcular_probabilidad_evento(
            igr=igr, historial_irc=self.hist_irc,
            historial_ira_quincenas=self.hist_ira_quincenas,
            alpha0=self.alpha0, eta_i=self.eta
        )

        if self._meses_cooldown > 0:
            p_evento = 0.0
            self._meses_cooldown -= 1

        licencia = bool(self.rng.random() < p_evento)
        if licencia:
            self._meses_cooldown = COOLDOWN_MESES
        
        return {
            'mes': mes, 'agente_id': self.id,
            'centro_id': self.centro_id, 'centro_nombre': self.centro_nombre,
            'perfil': self.perfil, 'irc': round(self.irc, 4),
            'ira': round(self.ira, 4), 'igr': round(igr, 4),
            'iep': round(iep, 4), 'p_evento': round(p_evento, 6),
            'licencia': licencia,
            **{f'dim_{k}': round(v, 3) for k, v in dims_q2.items()}
        }


# =============================================================================
# 6. SIMULADOR DE ORGANIZACIÓN
# =============================================================================

class SimuladorOrganizacion:
    def __init__(self, nombre: str, sector: str = "servicios", seed: int = 42):
        self.nombre = nombre
        self.sector = sector
        self.seed = seed
        self.rng = np.random.default_rng(seed)
        self.centros: List[Dict] = []
        self.agentes: List[AgenteTrabajador] = []
        self.ml_params: Optional[MLParameters] = None
        self.organizacion_id: Optional[str] = None

    def definir_estructura(self, centros: List[Dict]) -> 'SimuladorOrganizacion':
        self.centros = deepcopy(centros)
        return self

    def inicializar(
        self,
        ml_params: Optional[MLParameters] = None,
        p_base: Optional[float] = None,
        alpha0: Optional[float] = None,
        pesos_iep: Optional[Dict[str, float]] = None,
        organizacion_id: Optional[str] = None
    ) -> 'SimuladorOrganizacion':
        if not self.centros:
            raise RuntimeError("Debe llamar definir_estructura() primero")

        self.organizacion_id = organizacion_id

        if ml_params is None:
            ml_params = get_ml_parameters(
                organizacion_id=organizacion_id,
                pesos_iep=pesos_iep,
                p_base=p_base,
                alpha0=alpha0
            )

        self.ml_params = ml_params
        generador = GeneradorDimensiones(params=ml_params, rng=self.rng)

        self.agentes = []
        agente_id = 1

        # Posiciones para centros
        centro_posiciones = {}
        for i, centro in enumerate(self.centros):
            num_cols = 3
            col = i % num_cols
            row = i // num_cols

            min_x = col * 30 + 5
            max_x = (col + 1) * 30 - 5
            min_y = row * 30 + 5
            max_y = (row + 1) * 30 - 5

            centro_posiciones[centro['id']] = {
                "min_x": min_x, "max_x": max_x,
                "min_y": min_y, "max_y": max_y
            }

            # ✅ OBTENER DIMENSIONES REALES DEL CENTRO
            dims_reales_cc = centro.get("dims_reales", None)

            for _ in range(centro["n"]):
                pos_x = self.rng.uniform(min_x, max_x)
                pos_y = self.rng.uniform(min_y, max_y)

                agente = AgenteTrabajador(
                    id_agente=f"AG_{centro['id']}_{agente_id:04d}",
                    perfil=centro["perfil"],
                    carga_base=centro["carga_base"],
                    generador_dimensiones=generador,
                    p_base=ml_params.p_base,
                    alpha0=ml_params.alpha0,
                    centro_id=centro.get("id", ""),
                    centro_nombre=centro.get("nombre", ""),
                    pos_x=pos_x,
                    pos_y=pos_y,
                    pesos_iep=ml_params.pesos_iep,
                    dims_reales=dims_reales_cc,
                    rng=np.random.default_rng(self.rng.integers(1_000_000)),
                    ml_params=ml_params
                )
                self.agentes.append(agente)
                agente_id += 1

        print(f"[SIMULADOR] Inicializado con {len(self.agentes)} agentes (MLParameters v{ml_params.version})")
        return self

    def simular(self, meses: int = 12, intervenciones: Optional[Dict[str, float]] = None,
                mes_inicio_intervencion: int = 4, verbose: bool = False) -> Tuple[pd.DataFrame, List[Dict[str, Any]]]:
        if not self.agentes:
            raise RuntimeError("Debe llamar inicializar() primero")

        intervenciones = intervenciones or {}
        registros: List[Dict] = []
        agentes_estado_por_mes: List[Dict[str, Any]] = []

        for mes in range(1, meses + 1):
            mitigacion_por_centro = {}
            if mes >= mes_inicio_intervencion:
                mitigacion_por_centro = intervenciones

            estado_granular_mes = []
            for agente in self.agentes:
                mit = mitigacion_por_centro.get(agente.perfil, 0.0)
                reg = agente.actualizar(mes, mitigacion=mit)
                registros.append(reg)

                estado_agente_actual = agente.get_estado_granular()
                estado_agente_actual["simulacion_id"] = self.nombre
                estado_agente_actual["mes"] = mes
                agentes_estado_por_mes.append(estado_agente_actual)
                estado_granular_mes.append(estado_agente_actual)

            if verbose:
                df_mes = pd.DataFrame([r for r in registros if r['mes'] == mes])
                iep_mean = df_mes['iep'].mean()
                irc_mean = df_mes['irc'].mean()
                ira_mean = df_mes['ira'].mean()
                print(f"  Mes {mes:2d}: IEP={iep_mean:.3f} | IRC={irc_mean:.3f} | IRA={ira_mean:.3f}")

        return pd.DataFrame(registros), agentes_estado_por_mes

    def reporte_ejecutivo(self, df: pd.DataFrame) -> Dict:
        ultimo_mes = df['mes'].max()
        df_ultimo = df[df['mes'] == ultimo_mes]

        iep_global = df_ultimo['iep'].mean()
        riesgo_global = (df_ultimo['iep'] >= UMBRAL_IEP_AR).mean()
        estado_global = semaforo_organizacional(riesgo_global)

        return {
            "iep_global": round(iep_global, 3),
            "riesgo_global": round(riesgo_global, 3),
            "estado_global": estado_global,
            "total_agentes": len(self.agentes),
            "meses": int(ultimo_mes),
            "p_base": self.ml_params.p_base if self.ml_params else None,
            "alpha0": self.ml_params.alpha0 if self.ml_params else None,
            "ml_version": self.ml_params.version if self.ml_params else None
        }