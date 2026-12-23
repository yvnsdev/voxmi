# =============================================================================
# VOXMi - NÚCLEO DINÁMICO DEL SISTEMA
# =============================================================================
# Versión: 6.1 (Alineada con MT TRL3 v6.0)
# Fecha: Abril 2026
#
# DESCRIPCIÓN:
#   Este módulo implementa el Modelo Basado en Agentes (ABM) para el monitoreo
#   continuo de riesgos psicosociales organizacionales.
#
#   NO incluye preprocesamiento ni calibración - esas responsabilidades
#   pertenecen al módulo preprocesamiento.py (MT Capítulo 5).
#
# ALINEACIÓN CON MT TRL3 v6.0:
#   - Capítulo 3.2: Pesos IEP y umbrales P70/P85
#   - Capítulo 4.1: Pesos Wc y Wa
#   - Capítulo 4.2: Parámetros dinámicos (γc, γa, α, β, etc.)
#   - Capítulo 4.3: Factores latentes F1-F6
#   - Capítulo 6: Ecuaciones centrales IRC/IRA/IGR/Z
#   - Capítulo 7.1: Perfiles de puesto (valores base)
#   - Capítulo 12: SimuladorOrganizacion
# =============================================================================

import numpy as np
import pandas as pd
from typing import Dict, List, Optional, Tuple, Any
from dataclasses import dataclass, field
from copy import deepcopy
import warnings

from app.core.abm.constantes import (
    IGR_REFERENCIA, IGR_ALERTA, IGR_CRITICO,
    IGR_BASAL_REF  # alias — deprecar Paso 7
)

warnings.filterwarnings('ignore')
from app.core.abm.ml_inference import MLParameters

# =============================================================================
# 1. PARÁMETROS GLOBALES (MT Capítulos 3.2, 4.1, 4.2)
# =============================================================================

# -----------------------------------------------------------------------------
# 1.1 Pesos IEP - Calibrados por CEAL-SM 2023 (MT Capítulo 3.2)
# -----------------------------------------------------------------------------
# Fuente: Correlación con GHQ-12, N=768.505 trabajadores chilenos
PESOS_IEP: Dict[str, float] = {
    'VU': 0.700,    # Vulnerabilidad (directa, normalizada por percentil)
    'RC': 0.418,    # Reconocimiento (invertida: 4 - valor)
    'CJ': 0.403,    # Confianza/Justicia (invertida: 4 - valor)
    'TV': 0.348,    # Equilibrio trabajo-vida (directa)
    'CT': 0.346,    # Carga de trabajo (directa)
    'EM': 0.313,    # Exigencias emocionales (directa)
    'QL': 0.287     # Calidad del liderazgo (invertida: 4 - valor)
}
SUMA_PESOS_IEP: float = sum(PESOS_IEP.values())  # = 2.815

# Dimensiones invertidas (mayor valor = menor riesgo)
DIMS_INVERTIDAS: set = {'RC', 'CJ', 'QL'}

# -----------------------------------------------------------------------------
# 1.2 Umbrales IEP (MT Capítulo 3.2)
# -----------------------------------------------------------------------------
UMBRAL_IEP_VA: float = 2.371    # Verde → Amarillo (P70 poblacional)
UMBRAL_IEP_AR: float = 2.615    # Amarillo → Rojo (P85 poblacional)

# -----------------------------------------------------------------------------
# 1.3 Umbrales IGR - Derivados empíricamente (MT Capítulo 8.3)
# -----------------------------------------------------------------------------
# Umbrales IGR importados de constantes.py §8.3 v1.2
# [EVIDENCIA DIRECTA] 2026-07-05 — fuente única de verdad

# -----------------------------------------------------------------------------
# 1.4 Pesos Wc (Crónico) y Wa (Agudo) - MT Capítulo 4.1
# -----------------------------------------------------------------------------
# Pesos para IRC - normalizados a suma = 1.0
Wc: Dict[str, float] = {
    'RC': 0.1488, 'CT': 0.1190, 'QL': 0.1190, 'CJ': 0.1296,
    'DP': 0.0797, 'TV': 0.0893, 'CM': 0.0797, 'IT': 0.0797,
    'VU': 0.0499, 'VA': 0.0384, 'EM': 0.0336, 'CR': 0.0336
}

# Pesos para IRA - normalizados a suma = 1.0
Wa: Dict[str, float] = {
    'RC': 0.0624, 'CT': 0.0624, 'QL': 0.0624, 'CJ': 0.0998,
    'DP': 0.0374, 'TV': 0.0873, 'CM': 0.0624, 'IT': 0.0624,
    'VU': 0.0998, 'VA': 0.1403, 'EM': 0.1237, 'CR': 0.0998
}

# Dimensiones con tratamiento especial (γa aumentado)
DIMS_VA_CR: set = {'VA', 'CR'}

# -----------------------------------------------------------------------------
# 1.5 Parámetros dinámicos del núcleo (MT Capítulo 4.2)
# -----------------------------------------------------------------------------
GAMMA_C: float = 0.12           # Disipación IRC (half-life ≈ 5.8 meses)
GAMMA_A: float = 0.20           # Disipación IRA base (half-life ≈ 3.5 meses)
GAMMA_A_VA_CR: float = 0.28     # Disipación IRA para VA/CR (ajuste v4.13)
ALPHA: float = 0.08             # Sensibilidad a carga dimensional
BETA: float = 0.10              # Efectividad de intervención/mitigación
SIGMA_IRA: float = 0.015        # Ruido estocástico ε ~ N(0, σ²)
LAMBDA_IGR: float = 0.65        # Peso IRC en IGR (1-λ = 0.35 para IRA)

# -----------------------------------------------------------------------------
# 1.6 Parámetros del predictor Z (MT Capítulo 4.2)
# -----------------------------------------------------------------------------
BETA1_Z: float = 1.2            # Peso IGR
BETA2_Z: float = 1.6            # Peso MA_k(IRC)
BETA3_Z: float = 1.0            # Peso IRA_peak
K_MA: int = 3                   # Ventana media móvil IRC (meses)
SIGMA_TAU: float = 0.20         # Heterogeneidad individual η ~ N(0, σ²)
COOLDOWN_MESES: int = 1         # Inelegibilidad post-evento (corrección C7)

# -----------------------------------------------------------------------------
# 1.7 Factores latentes (MT Capítulo 4.3)
# -----------------------------------------------------------------------------
# Cargas factoriales F1-F6 (σ_k para cada factor)
CARGAS_FACTORIALES: Dict[str, Dict[str, float]] = {
    # F1: Bienestar Relacional
    # Fuente: Notebook ISTAS - análisis factorial
    'F1': {'RC': 0.73, 'CJ': 0.72, 'QL': 0.77, 'VU': 0.65},
    # F2: Exigencias
    # Fuente: Notebook ISTAS - análisis factorial
    'F2': {'CT': 0.79, 'EM': 0.70, 'TV': 0.55},
    # F3: Compañerismo / Inseguridades
    # Fuente: Notebook ISTAS - análisis factorial
    'F3': {'CM': 0.64, 'IT': 0.60},
    # F4: Desarrollo Profesional
    # Fuente: Notebook ISTAS - análisis factorial
    'F4': {'DP': 0.78},
    # F5: Conflicto de Rol
    # Fuente: Notebook ISTAS - análisis factorial
    'F5': {'CR': 0.73, 'RC': 0.15, 'CJ': 0.15},
    # F6: Violencia/Acoso (solo VA)
    # Fuente: Notebook ISTAS + MT
    'F6': {'VA': 0.60}
}
SIGMA_FACTORES: Dict[str, float] = {
    'F1': 0.18, 'F2': 0.18, 'F3': 0.20, 'F4': 0.15, 'F5': 0.22, 'F6': 0.15
}
SIGMA_RUIDO: float = 0.10       # Ruido idiosincrático

# -----------------------------------------------------------------------------
# 1.8 Dimensiones del sistema
# -----------------------------------------------------------------------------
DIMS_TODAS: List[str] = ['CT', 'EM', 'DP', 'RC', 'CR', 'QL',
                         'CM', 'IT', 'TV', 'CJ', 'VU', 'VA']


# =============================================================================
# 2. FUNCIONES AUXILIARES
# =============================================================================

def normalizar_vu(vu_raw: float) -> float:
    """
    Normaliza Vulnerabilidad (VU) por percentil rank.
    Recibe VU en escala 1-4 (ya normalizado desde CEAL-SM),
    devuelve percentil en escala 0-4.
    Basado en tabla de percentiles CEAL-SM 2023 (N=768,505).
    """
    # Percentiles CEAL-SM 2023 (N=768,505)
    # Formato: (valor_raw, percentil_escalado_a_4)
    breakpoints = [
        (1.0, 0.0),    # p1
        (1.0, 0.2),    # p5
        (1.0, 0.4),    # p10
        (1.0, 1.0),    # p25
        (1.333, 2.0),  # p50
        (2.0, 3.0),    # p75
        (2.5, 3.6),    # p90
        (3.0, 3.8),    # p95
        (3.667, 4.0)   # p99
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
    
    return vu_raw  # fallback


def normalizar_carga(dims: Dict[str, float]) -> Dict[str, float]:
    """
    Normaliza dimensiones de escala [1,4] a carga [0,1].
    Fórmula: C_i = (dim_i - 1) / 3 (MT Capítulo 4.2)
    
    Args:
        dims: Diccionario con valores de dimensiones en escala 1-4
        
    Returns:
        Diccionario con valores de carga en escala 0-1
    """
    return {d: (v - 1.0) / 3.0 for d, v in dims.items()}


def producto_peso_carga(pesos: Dict[str, float], carga: Dict[str, float]) -> float:
    """
    Calcula el producto punto entre pesos y carga.
    
    Args:
        pesos: Diccionario de pesos por dimensión
        carga: Diccionario de carga por dimensión
        
    Returns:
        Sumatoria de pesos[d] * carga[d]
    """
    return sum(pesos.get(d, 0.0) * c for d, c in carga.items())


def _calcular_iep(self, dims: Dict[str, float]) -> float:
    """
    Calcula el IEP para este agente usando sus pesos.
    Fórmula: IEP = Σ(peso × dim_ajustada) / Σ(pesos)
    """
    # 1. Normalizar dimensiones a [1,4]
    MAX_CEAL_IEP = {
        'VU': 24.0, 'RC': 32.0, 'CJ': 28.0,
        'TV': 12.0, 'CT': 12.0, 'EM': 12.0, 'QL': 16.0
    }
    dims_norm = {}
    for dim, valor in dims.items():
        if dim in MAX_CEAL_IEP:
            dims_norm[dim] = 1.0 + (valor / MAX_CEAL_IEP[dim]) * 3.0
            dims_norm[dim] = max(1.0, min(4.0, dims_norm[dim]))
        else:
            dims_norm[dim] = valor
    
    # 2. Obtener pesos
    if self.pesos_iep is not None and self.pesos_iep:
        pesos = self.pesos_iep
    else:
        pesos = PESOS_IEP
    
    # 3. Calcular IEP
    numerador = 0.0
    for dim, peso in pesos.items():
        valor = dims_norm[dim]
        # VU: normalización por percentil
        if dim == 'VU':
            valor = normalizar_vu(valor)
        # Inversión para RC, CJ, QL
        elif dim in DIMS_INVERTIDAS:
            valor = 4.0 - valor
        numerador += peso * valor
    
    return numerador / SUMA_PESOS_IEP


def semaforo_individual(iep: float) -> str:
    """Determina el estado de semáforo individual según IEP (MT Capítulo 3.2)"""
    if iep < UMBRAL_IEP_VA:
        return 'verde'
    elif iep < UMBRAL_IEP_AR:
        return 'amarillo'
    return 'rojo'


def semaforo_organizacional(proporcion_riesgo: float) -> str:
    """
    Determina el estado de semáforo organizacional según % en riesgo alto.
    (MT Capítulo 11 - R4)
    """
    if proporcion_riesgo < 0.214:
        return 'verde'
    elif proporcion_riesgo < 0.340:
        return 'amarillo'
    return 'rojo'


# =============================================================================
# 3. NÚCLEO DINÁMICO (MT Capítulos 4.2, 6)
# =============================================================================

class NucleoDinamico:
    """
    Implementa las ecuaciones diferenciales en tiempo discreto del ABM.
    
    Este es el núcleo del sistema que modela la evolución temporal del riesgo.
    (MT Capítulo 6)
    
    Ecuaciones:
        IRC(t) = clip[(1-γc)·IRC(t-1) + α·(Wc·C) - β·M, 0, 1]
        IRA(t) = clip[(1-γa)·IRA(t-1) + α·(Wa·C) - β·M + ε, 0, 1]
        IGR(t) = λ·IRC(t) + (1-λ)·IRA(t)
        P(L=1) = σ(α₀ + Z - η)
        Z = β₁·IGR + β₂·MA_k(IRC) + β₃·IRA_peak
    """
    
    def __init__(self, params: Optional['MLParameters'] = None, rng: Optional[np.random.Generator] = None):
        """
        Inicializa el núcleo dinámico.
        
        Args:
            params: MLParameters con parámetros personalizados (opcional)
            rng: Generador de números aleatorios
        """
        self.rng = rng or np.random.default_rng()
        
        # Si se pasan parámetros ML, usarlos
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
            # Fallback a constantes globales
            self.gamma_c = GAMMA_C
            self.gamma_a = GAMMA_A
            self.gamma_a_va_cr = GAMMA_A_VA_CR
            self.lambda_igr = LAMBDA_IGR
            self.alpha = ALPHA
            self.beta = BETA
            self.sigma_ira = SIGMA_IRA
            self.pesos_iep = PESOS_IEP
            self.Wc = Wc
            self.Wa = Wa
            self.p_base = 0.0145
            self.alpha0 = -4.219
        
        # Parámetros estructurales
        self.beta1_z = BETA1_Z
        self.beta2_z = BETA2_Z
        self.beta3_z = BETA3_Z
        self.k_ma = K_MA
        self.sigma_tau = SIGMA_TAU
    
    def actualizar_pesos(self, wc: Optional[Dict[str, float]] = None, 
                         wa: Optional[Dict[str, float]] = None) -> None:
        """
        Actualiza los pesos Wc y Wa dinámicamente.
        
        Basado en MT Capítulo 4.1.
        Permite usar clasificación temporal calibrada por ML.
        
        Args:
            wc: Nuevos pesos para IRC (crónicos). Si None, mantiene actuales.
            wa: Nuevos pesos para IRA (agudos). Si None, mantiene actuales.
        
        Ejemplo:
            nucleo.actualizar_pesos(
                wc={'TV': 0.08, 'RC': 0.06, ...},
                wa={'TV': 0.22, 'RC': 0.18, ...}
            )
        """
        if wc is not None:
            self.Wc = wc
        if wa is not None:
            self.Wa = wa

    def _tiene_dims_va_cr(self, carga: Dict[str, float]) -> bool:
        """
        Verifica si VA o CR tienen carga significativa.
        (Corrección C9 - MT v4.13)
        
        Args:
            carga: Diccionario con carga normalizada
            
        Returns:
            True si VA o CR > 0, False en caso contrario
        """
        return any(
            dim in DIMS_VA_CR and carga.get(dim, 0.0) > 0.0
            for dim in DIMS_VA_CR
        )
    
    def actualizar_irc(self, irc_prev: float, dims: Dict[str, float],
                       mitigacion: float = 0.0) -> float:
        """
        Actualiza el Índice de Riesgo Crónico (IRC).
        
        IRC acumula presión de dimensiones estructurales con memoria larga.
        (MT Capítulo 6.2)
        
        Args:
            irc_prev: Valor de IRC del período anterior
            dims: Dimensiones del período actual (escala 1-4)
            mitigacion: Intensidad de intervención (0-1)
            
        Returns:
            Nuevo valor de IRC (0-1)
        """
        carga = normalizar_carga(dims)
        wc_c = producto_peso_carga(self.Wc, carga)
        
        irc_nuevo = (1.0 - self.gamma_c) * irc_prev + self.alpha * wc_c - self.beta * mitigacion
        return float(np.clip(irc_nuevo, 0.0, 1.0))
    
    def actualizar_ira(self, ira_prev: float, dims: Dict[str, float],
                       mitigacion: float = 0.0) -> float:
        """
        Actualiza el Índice de Riesgo Agudo (IRA).
        
        IRA responde rápidamente a cambios en dimensiones agudas.
        Incluye componente estocástico ε.
        (MT Capítulo 6.3)
        
        Args:
            ira_prev: Valor de IRA del período anterior
            dims: Dimensiones del período actual (escala 1-4)
            mitigacion: Intensidad de intervención (0-1)
            
        Returns:
            Nuevo valor de IRA (0-1)
        """
        carga = normalizar_carga(dims)
        
        # γa especial para VA/CR (Corrección C9)
        gamma = self.gamma_a_va_cr if self._tiene_dims_va_cr(carga) else self.gamma_a
        
        wa_c = producto_peso_carga(self.Wa, carga)
        eps = self.sigma_ira * self.rng.standard_normal()
        
        ira_nuevo = (1.0 - gamma) * ira_prev + self.alpha * wa_c - self.beta * mitigacion + eps
        return float(np.clip(ira_nuevo, 0.0, 1.0))
    
    def calcular_igr(self, irc: float, ira: float) -> float:
        """
        Calcula el Índice Global de Riesgo (IGR).
        
        IGR es la combinación ponderada de IRC e IRA.
        (MT Capítulo 6.4)
        
        Args:
            irc: Valor actual de IRC
            ira: Valor actual de IRA
            
        Returns:
            Valor de IGR (0-1)
        """
        return self.lambda_igr * irc + (1.0 - self.lambda_igr) * ira
    
    def calcular_probabilidad_evento(self, igr: float, historial_irc: List[float],
                                     historial_ira_quincenas: List[float],
                                     alpha0: float, eta_i: float = 0.0) -> float:
        """
        Calcula la probabilidad mensual de evento de salud mental.
        
        P(L=1) = σ(α₀ + Z - η)
        Z = β₁·IGR + β₂·MA_k(IRC) + β₃·IRA_peak
        (MT Capítulo 6.5)
        
        Args:
            igr: Valor actual de IGR
            historial_irc: Historial de IRC mensuales (último al final)
            historial_ira_quincenas: Historial de IRA quincenal
            alpha0: α₀ calibrado por p_base organizacional (externo)
            eta_i: Heterogeneidad individual del agente
            
        Returns:
            Probabilidad de evento (0-1)
        """
        # Media móvil IRC (últimos k meses)
        ventana_irc = historial_irc[-self.k_ma:] if len(historial_irc) >= self.k_ma else historial_irc
        ma_k = float(np.mean(ventana_irc)) if ventana_irc else igr
        
        # Pico IRA (máximo últimas 2 quincenas)
        ventana_ira = historial_ira_quincenas[-2:]
        ira_peak = float(np.max(ventana_ira)) if ventana_ira else igr
        
        z = self.beta1_z * igr + self.beta2_z * ma_k + self.beta3_z * ira_peak
        return float(1.0 / (1.0 + np.exp(-(alpha0 + z - eta_i))))


# =============================================================================
# 4. GENERADOR DE DIMENSIONES (MT Capítulos 4.3, 7.1)
# =============================================================================

class GeneradorDimensiones:
    """
    Genera dimensiones CEAL-SM para un agente en un período dado.
    
    Basado en perfiles de puesto (MT Capítulo 7.1) y factores latentes F1-F6
    (MT Capítulo 4.3).
    """
    
    # Perfiles base (escala 1-4) - MT Capítulo 7.1
    PERFILES_BASE: Dict[str, Dict[str, float]] = {
        'oficina': {
            'CT': 2.10, 'EM': 2.20, 'DP': 2.50, 'RC': 2.80, 'CR': 2.00,
            'QL': 2.60, 'CM': 2.70, 'IT': 2.30, 'TV': 2.50, 'CJ': 2.70,
            'VU': 2.10, 'VA': 1.20
        },
        'terreno': {
            'CT': 2.90, 'EM': 2.70, 'DP': 2.30, 'RC': 2.30, 'CR': 2.30,
            'QL': 2.50, 'CM': 2.40, 'IT': 2.50, 'TV': 2.40, 'CJ': 2.40,
            'VU': 2.80, 'VA': 1.40
        },
        'callcenter': {
            'CT': 3.20, 'EM': 3.10, 'DP': 2.20, 'RC': 2.20, 'CR': 2.50,
            'QL': 2.30, 'CM': 2.30, 'IT': 2.40, 'TV': 2.20, 'CJ': 2.20,
            'VU': 2.70, 'VA': 1.50
        },
        'comercial': {
            'CT': 3.10, 'EM': 2.90, 'DP': 2.40, 'RC': 2.40, 'CR': 2.40,
            'QL': 2.40, 'CM': 2.50, 'IT': 2.40, 'TV': 2.30, 'CJ': 2.30,
            'VU': 2.60, 'VA': 1.30
        },
        'bodega': {
            'CT': 2.80, 'EM': 2.40, 'DP': 2.30, 'RC': 2.50, 'CR': 2.20,
            'QL': 2.40, 'CM': 2.60, 'IT': 2.30, 'TV': 2.60, 'CJ': 2.50,
            'VU': 2.50, 'VA': 1.20
        },
        'tecnico': {
            'CT': 2.70, 'EM': 2.50, 'DP': 2.40, 'RC': 2.60, 'CR': 2.10,
            'QL': 2.50, 'CM': 2.50, 'IT': 2.40, 'TV': 2.50, 'CJ': 2.60,
            'VU': 2.40, 'VA': 1.20
        },
        'atencion': {
            'CT': 2.50, 'EM': 2.60, 'DP': 2.40, 'RC': 2.70, 'CR': 2.20,
            'QL': 2.60, 'CM': 2.60, 'IT': 2.40, 'TV': 2.40, 'CJ': 2.70,
            'VU': 2.30, 'VA': 1.30
        }
    }
    
    def __init__(self, params: Optional['MLParameters'] = None, rng: Optional[np.random.Generator] = None):
        """
        Inicializa el generador de dimensiones.
        
        Args:
            params: MLParameters con parámetros personalizados (opcional)
            rng: Generador de números aleatorios
        """
        self.rng = rng or np.random.default_rng()
        
        # Si se pasan parámetros ML, usarlos
        if params is not None:
            self.gamma_c = params.gamma_c
            self.gamma_a = params.gamma_a
            self.gamma_a_va_cr = params.gamma_a_va_cr
            self.lambda_igr = params.lambda_igr
            self.pesos_iep = params.pesos_iep
            self.p_base = params.p_base
            self.alpha0 = params.alpha0
        else:
            # Fallback a constantes globales
            from app.core.abm.constantes import PESOS_IEP
            self.gamma_c = GAMMA_C
            self.gamma_a = GAMMA_A
            self.gamma_a_va_cr = GAMMA_A_VA_CR
            self.lambda_igr = LAMBDA_IGR
            self.pesos_iep = PESOS_IEP
            self.p_base = 0.0145
            self.alpha0 = -4.219
        
        # Resto de atributos (no cambian)
        self.Wc = Wc
        self.Wa = Wa
        self.alpha = ALPHA
        self.beta = BETA
        self.sigma_ira = SIGMA_IRA
        self.beta1_z = BETA1_Z
        self.beta2_z = BETA2_Z
        self.beta3_z = BETA3_Z
        self.k_ma = K_MA
        self.sigma_tau = SIGMA_TAU
        
        # ============================================================
        # NUEVO: Atributos para generación de dimensiones
        # ============================================================
        self.cargas = CARGAS_FACTORIALES
        self.sigma_factores = SIGMA_FACTORES
        self.sigma_ruido = SIGMA_RUIDO

    
    def _generar_factores(self) -> Dict[str, float]:
        """
        Genera los 6 factores latentes F1-F6.
        Cada factor f_k ~ Uniforme(0, σ_k)
        (MT Capítulo 4.3)
        """
        factores = {}
        for factor, sigma in self.sigma_factores.items():
            factores[factor] = self.rng.uniform(0, sigma)
        return factores
    
    def _aplicar_factores(self, base: Dict[str, float],
                          factores: Dict[str, float]) -> Dict[str, float]:
        """
        Aplica los factores latentes a los valores base.
        (MT Capítulo 4.3)
        
        dim(i) = base(i) + Σ_k [β_k(i) · f_k]
        """
        resultado = base.copy()
        
        for factor, valor_factor in factores.items():
            cargas_factor = self.cargas.get(factor, {})
            for dim, carga in cargas_factor.items():
                if dim in resultado:
                    resultado[dim] += carga * valor_factor
        
        return resultado
    
    def generar(self, perfil: str, incluir_va: bool = True, dims_reales: Dict[str, float] = None) -> Dict[str, float]:
        """
        Genera dimensiones para un período.
        
        Args:
            perfil: Tipo de puesto (oficina, terreno, etc.)
            incluir_va: Si incluir VA en la generación
            
        Returns:
            Diccionario con valores de dimensiones (1-4)
        """
        if dims_reales:
            base = dims_reales.copy()
        else:
            base = self.PERFILES_BASE.get(perfil, self.PERFILES_BASE['oficina']).copy()
        
        # Generar y aplicar factores latentes
        factores = self._generar_factores()
        dims = self._aplicar_factores(base, factores)
        
        # Añadir ruido idiosincrático
        # Reducir ruido cuando hay datos reales para que dominen sobre el ruido
        ruido_efectivo = self.sigma_ruido * 0.3 if dims_reales else self.sigma_ruido
        for dim in dims:
            dims[dim] += self.rng.normal(0, ruido_efectivo)
            dims[dim] = np.clip(dims[dim], 1.0, 4.0)
        
        if not incluir_va:
            dims.pop('VA', None)
        
        return dims


# =============================================================================
# 5. AGENTE TRABAJADOR (MT Capítulos 4.2, 6)
# =============================================================================

@dataclass
class EstadoAgente:
    """Estado interno de un agente en un período dado."""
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
        pesos_iep: Optional[Dict[str, float]] = None,
        dims_reales: Optional[Dict[str, float]] = None,
        rng: Optional[np.random.Generator] = None,
        eta_i: Optional[float] = None,
        ml_params: Optional['MLParameters'] = None  # <-- NUEVO PARÁMETRO
    ):
        """
        Inicializa un agente trabajador.
        
        Args:
            ml_params: MLParameters con parámetros personalizados (opcional)
        """
        self.id = id_agente
        self.perfil = perfil
        self.carga_base = carga_base
        self.centro_id = centro_id
        self.centro_nombre = centro_nombre
        self.dims_reales = dims_reales or {}
        self.rng = rng or np.random.default_rng()
        
        # Si se pasan MLParameters, usarlos
        if ml_params is not None:
            self.pesos_iep = ml_params.pesos_iep
            self.p_base = ml_params.p_base
            self.alpha0 = ml_params.alpha0
            self.gamma_c = ml_params.gamma_c
            self.gamma_a = ml_params.gamma_a
            self.lambda_igr = ml_params.lambda_igr
            self._nucleo = NucleoDinamico(params=ml_params, rng=self.rng)
        else:
            # Fallback: usar parámetros pasados directamente
            self.pesos_iep = pesos_iep
            self.p_base = p_base
            self.alpha0 = alpha0
            self.gamma_c = GAMMA_C
            self.gamma_a = GAMMA_A
            self.lambda_igr = LAMBDA_IGR
            self._nucleo = NucleoDinamico(rng=self.rng)
        
        self.generador_dimensiones = generador_dimensiones
        self.eta = eta_i if eta_i is not None else float(self.rng.normal(0.0, SIGMA_TAU))
          
        # ============================================================
        # ESTADO INICIAL - MODO ESTÁTICO (CEAL-SM + Siniestralidad)
        # ============================================================
        # Inicializar siempre los atributos (seguridad)
        self.irc = 0.0
        self.ira = 0.0
        self.iep = 0.0
        self.igr = 0.0
        # Calcular desde dimensiones individuales si existen
        if self.dims_reales:
            # Normalizar las dimensiones reales a carga [0,1]
            carga_normalizada = normalizar_carga(self.dims_reales)

            # Asumiendo que self._nucleo.Wc y self._nucleo.Wa son diccionarios de pesos
            irc_calc = sum(self._nucleo.Wc.get(dim, 0) * valor
                   for dim, valor in carga_normalizada.items() if dim in self._nucleo.Wc)
            ira_calc = sum(self._nucleo.Wa.get(dim, 0) * valor
                   for dim, valor in carga_normalizada.items() if dim in self._nucleo.Wa)

            self.irc = float(np.clip(irc_calc, 0.0, 1.0))
            self.ira = float(np.clip(ira_calc, 0.0, 1.0))
            self.iep = self._calcular_iep(self.dims_reales)
            self.igr = self._nucleo.calcular_igr(self.irc, self.ira)

        # Historial: solo el estado inicial (t=0)
        self.hist_irc = [self.irc]
        self.hist_ira_quincenas = []  # Se llenará SOLO con micropulsos reales
        self._meses_cooldown = 0

        # Log de inicialización
        if self.dims_reales:
            print(f"[AGENTE] {self.id[:8]}... IRC: {self.irc:.4f}, IRA: {self.ira:.4f}")

    def _calcular_iep(self, dims: Dict[str, float]) -> float:
        """
        Calcula el IEP para este agente usando sus pesos (personalizados o MT).
        Basado en MT Capítulo 3.2.
        """
        # 1. NORMALIZAR dimensiones a escala [1,4]
        MAX_CEAL_IEP = {
            'VU': 24.0, 'RC': 32.0, 'CJ': 28.0,
            'TV': 12.0, 'CT': 12.0, 'EM': 12.0, 'QL': 16.0
        }
        dims_norm = {}
        for dim, valor in dims.items():
            if dim in MAX_CEAL_IEP:
                dims_norm[dim] = 1.0 + (valor / MAX_CEAL_IEP[dim]) * 3.0
                dims_norm[dim] = max(1.0, min(4.0, dims_norm[dim]))
            else:
                dims_norm[dim] = valor
        
        # 2. Calcular IEP con dimensiones normalizadas
        if self.pesos_iep is not None:
            pesos = self.pesos_iep
        else:
            pesos = PESOS_IEP
        
        numerador = 0.0
        for dim, peso in pesos.items():
            valor = dims_norm[dim]
            if dim == 'VU':
                valor = normalizar_vu(valor)
            elif dim in DIMS_INVERTIDAS:
                valor = 4.0 - valor
            numerador += peso * valor
        
        return numerador / SUMA_PESOS_IEP

    def actualizar(self, mes: int, mitigacion: float = 0.0,
                   incluir_va: bool = True) -> Dict:
        """
        Avanza un mes completo (2 quincenas) para el agente.
        MT Capitulo 6.6 - Flujo de actualizacion por mes.
        """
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
        iep = self._calcular_iep(dims_q2)
        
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
# 6. SIMULADOR DE ORGANIZACIÓN (MT Capítulo 12)
# =============================================================================

class SimuladorOrganizacion:
    """
    Orquesta la simulación del ABM para una organización completa.
    
    Este simulador NO realiza preprocesamiento ni calibración.
    Recibe p_base y alpha0 ya calibrados desde el módulo preprocesamiento.py.
    
    Flujo (MT Capítulo 12.1):
        1. definir_estructura(centros)
        2. inicializar(p_base, alpha0)
        3. simular(meses)
        4. reporte_ejecutivo(df)
    
    Args:
        nombre: Nombre de la organización
        sector: Sector económico (para referencia, no usado en simulación)
        seed: Semilla para reproducibilidad
    """
    
    def __init__(self, nombre: str, sector: str = "servicios", seed: int = 42):
        """
        Inicializa el simulador de organización.
        
        Args:
            nombre: Nombre de la organización
            sector: Sector económico (referencia, no afecta simulación)
            seed: Semilla para reproducibilidad
        """
        self.nombre = nombre
        self.sector = sector
        self.seed = seed
        self.rng = np.random.default_rng(seed)
        
        self._generador_dimensiones = GeneradorDimensiones(rng=self.rng)
        
        self.centros: List[Dict] = []
        self.agentes: List[AgenteTrabajador] = []
        self.p_base: Optional[float] = None
        self.alpha0: Optional[float] = None
        self.pesos_iep: Optional[Dict[str, float]] = None
    
    def definir_estructura(self, centros: List[Dict]) -> 'SimuladorOrganizacion':
        """
        Define los centros de costo de la organización.
        
        Cada centro debe contener:
            - id: Identificador único
            - nombre: Nombre del centro
            - n: Dotación (número de trabajadores)
            - perfil: Tipo de puesto (oficina, terreno, etc.)
            - carga_base: Intensidad base de riesgo (0-1) - MT Capítulo 7.2
        
        Args:
            centros: Lista de diccionarios con estructura de centros
            
        Returns:
            self (para encadenamiento)
        """
        self.centros = deepcopy(centros)
        return self
    
    def inicializar(
        self, 
        p_base: float, 
        alpha0: float,
        pesos_iep: Optional[Dict[str, float]] = None,
        clasificacion_temporal: Optional[Dict[str, str]] = None,
        organizacion_id: str = None
    ) -> 'SimuladorOrganizacion':
        """
        Inicializa todos los agentes segun la estructura de centros.
        
        Recibe parametros calibrados externamente por preprocesamiento.py.
        Las dimensiones reales se obtienen por centro (granularidad TEA3)
        si estan disponibles en la estructura de centros.
        """
        if not self.centros:
            raise RuntimeError("Debe llamar definir_estructura() primero")
        
        self.p_base = p_base
        self.alpha0 = alpha0
        self.pesos_iep = pesos_iep
        
        wc_ml = None
        wa_ml = None
        if clasificacion_temporal is not None:
            wc_ml, wa_ml = self._clasificacion_a_pesos(clasificacion_temporal)
        
        # NOTA: Ya no se calcula dims_reales global.
        # Las dimensiones reales vienen por centro desde abm_service.py
        dims_reales = None
        
        self.agentes = []
        agente_id = 1
        
        for centro in self.centros:
            # Obtener dimensiones especificas de este centro si existen
            dims_reales_cc = centro.get("dims_reales", None)
            
            for _ in range(centro["n"]):
                agente = AgenteTrabajador(
                    id_agente=f"AG_{centro['id']}_{agente_id:04d}",
                    perfil=centro["perfil"],
                    carga_base=centro["carga_base"],
                    generador_dimensiones=self._generador_dimensiones,
                    p_base=self.p_base,
                    alpha0=self.alpha0,
                    centro_id=centro.get("id", ""),
                    centro_nombre=centro.get("nombre", ""),
                    pesos_iep=self.pesos_iep,
                    dims_reales=dims_reales_cc,
                    rng=np.random.default_rng(self.rng.integers(1_000_000))
                )
                self.agentes.append(agente)
                agente_id += 1
        
        return self

    def simular(self, meses: int = 12, intervenciones: Optional[Dict[str, float]] = None,
            mes_inicio_intervencion: int = 4, verbose: bool = False) -> pd.DataFrame:
        """
        Simula N meses para toda la organización.
        
        Args:
            meses: Número de meses a simular
            intervenciones: Dict[nombre_centro, intensidad_mitigacion] (0-1)
            mes_inicio_intervencion: Mes desde el cual aplican intervenciones
            verbose: Si True, imprime progreso mensual
            
        Returns:
            DataFrame con resultados de la simulación
        """
        if not self.agentes:
            raise RuntimeError("Debe llamar inicializar() primero")
        
        intervenciones = intervenciones or {}
        registros: List[Dict] = []
        
        for mes in range(1, meses + 1):
            mitigacion_por_centro = {}
            if mes >= mes_inicio_intervencion:
                mitigacion_por_centro = intervenciones
            
            for agente in self.agentes:
                mit = mitigacion_por_centro.get(agente.perfil, 0.0)
                reg = agente.actualizar(mes, mitigacion=mit)
                registros.append(reg)
            
            if verbose:
                df_mes = pd.DataFrame([r for r in registros if r['mes'] == mes])
                iep_mean = df_mes['iep'].mean()
                irc_mean = df_mes['irc'].mean()
                ira_mean = df_mes['ira'].mean()
                print(f"  Mes {mes:2d}: IEP={iep_mean:.3f} | IRC={irc_mean:.3f} | IRA={ira_mean:.3f}")
        
        return pd.DataFrame(registros)
    
    def _clasificacion_a_pesos(self, clasificacion: Dict[str, str]) -> tuple:
        """
        Convierte clasificación temporal en pesos Wc y Wa.
        
        Basado en MT Capítulo 4.1:
        - CRÓNICO → mayor peso en Wc, menor en Wa
        - AGUDO → mayor peso en Wa, menor en Wc
        - MIXTO → pesos equilibrados
        
        Args:
            clasificacion: Dict con dimensión → 'CRONICO', 'AGUDO', 'MIXTO'
                          Ejemplo: {'TV': 'AGUDO', 'RC': 'AGUDO', 'CT': 'CRONICO'}
        
        Returns:
            tuple: (Wc, Wa) diccionarios con pesos normalizados a suma 1.0
        
        Ejemplo:
            wc, wa = simulador._clasificacion_a_pesos(
                {'TV': 'AGUDO', 'RC': 'AGUDO', 'CT': 'CRONICO'}
            )
        """
        # Pesos base por tipo
        pesos_base = {
            'CRONICO': {'wc': 0.15, 'wa': 0.05},
            'AGUDO': {'wc': 0.05, 'wa': 0.15},
            'MIXTO': {'wc': 0.10, 'wa': 0.10}
        }
        
        wc = {}
        wa = {}
        
        for dim, tipo in clasificacion.items():
            base = pesos_base.get(tipo, {'wc': 0.10, 'wa': 0.10})
            wc[dim] = base['wc']
            wa[dim] = base['wa']
        
        # Normalizar a suma 1.0
        suma_wc = sum(wc.values())
        suma_wa = sum(wa.values())
        
        if suma_wc > 0:
            wc = {k: v / suma_wc for k, v in wc.items()}
        if suma_wa > 0:
            wa = {k: v / suma_wa for k, v in wa.items()}
        
        return wc, wa

    def reporte_ejecutivo(self, df: pd.DataFrame) -> Dict:
        """
        Genera reporte ejecutivo al final de la simulación.
        
        Args:
            df: DataFrame resultado de simular()
            
        Returns:
            Diccionario con métricas consolidadas
        """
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
            "p_base": self.p_base,
            "alpha0": self.alpha0
        }