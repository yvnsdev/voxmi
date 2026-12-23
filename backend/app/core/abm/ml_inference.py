"""
Módulo de inferencia ML para VoxMi ABM

Propósito:
    Proveer una interfaz unificada para que el ABM obtenga parámetros
    calibrados por Machine Learning.

Arquitectura:
    - Los parámetros se cargan desde config_ml.json (fijos)
    - Futuro: se puede integrar modelo .pkl para inferencia dinámica
    - Fallback a parámetros MT si ML no está disponible

Referencias MT:
    - Capítulo 3.2: Pesos IEP
    - Capítulo 4.1: Clasificación temporal (Wc/Wa)
    - Capítulo 15.3: Dimensiones clave
    - Capítulo 4.2: Parámetros dinámicos

Estandares:
    - PEP 8
    - Type hints
    - Docstrings
    - Logging en lugar de print
"""

import json
import logging
from pathlib import Path
from typing import Dict, List, Optional, Any, Tuple
from dataclasses import dataclass, field

# Configurar logging
logger = logging.getLogger(__name__)

# Rutas
MODELOS_DIR = Path(__file__).parent / "modelos"
CONFIG_PATH = MODELOS_DIR / "config_ml.json"


# -----------------------------------------------------------------------------
# Funciones auxiliares para clasificacion temporal
# -----------------------------------------------------------------------------

def _calcular_pesos_wc_wa_desde_clasificacion(clasificacion: Dict[str, str]) -> Tuple[Dict[str, float], Dict[str, float]]:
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
@dataclass
class ParametrosML:
    """Estructura de parámetros calibrados por ML."""
    version: str
    pesos_iep: Dict[str, float]
    clasificacion_temporal: Dict[str, str]
    dimensiones_clave: List[str]
    parametros_dinamicos: Dict[str, float]
    confianza: float
    disponible: bool
    wc: Dict[str, float] = field(default_factory=dict)
    wa: Dict[str, float] = field(default_factory=dict)
class InferenciaML:
    """
    Clase para inferir parámetros ABM desde ML.

    Los parámetros se cargan desde config_ml.json (calibrados offline).
    En el futuro, puede integrar un modelo .pkl para inferencia dinámica.
    """

    def __init__(self):
        self._parametros: Optional[ParametrosML] = None
        self._cargar_configuracion()

    def _cargar_configuracion(self) -> None:
        """Carga la configuración ML desde archivo JSON."""
        if not CONFIG_PATH.exists():
            logger.warning(f"Archivo de configuración ML no encontrado: {CONFIG_PATH}")
            self._parametros = self._parametros_default()
            return

        try:
            with open(CONFIG_PATH, 'r', encoding='utf-8') as f:
                config = json.load(f)

            # Aquí se procesa la clasificación temporal para obtener Wc y Wa
            clasificacion = config.get('output', {}).get('clasificacion_temporal', {}).get('valores', {})
            wc, wa = _calcular_pesos_wc_wa_desde_clasificacion(clasificacion)

            self._parametros = ParametrosML(
                version=config.get('version', 'desconocida'),
                pesos_iep=config.get('output', {}).get('pesos_iep', {}).get('valores', {}),
                clasificacion_temporal=clasificacion,
                dimensiones_clave=config.get('output', {}).get('dimensiones_clave', {}).get('valores', []),
                parametros_dinamicos=config.get('output', {}).get('parametros_dinamicos', {}).get('valores', {}),
                confianza=config.get('rendimiento', {}).get('auc_cv_mean', 0.86),
                disponible=True,
                # Añadir Wc y Wa directamente al ParametrosML
                wc=wc,
                wa=wa
            )
            logger.info(f"Configuración ML cargada (versión {self._parametros.version})")

        except Exception as e:
            logger.error(f"Error cargando configuración ML: {e}")
            self._parametros = self._parametros_default()

    def _parametros_default(self) -> ParametrosML:
        """Parámetros por defecto (MT, sin ML)."""
        default_clasificacion = {
            'RC': 'CRONICO', 'CT': 'CRONICO', 'QL': 'CRONICO', 'CJ': 'MIXTO',
            'DP': 'CRONICO', 'TV': 'MIXTO', 'CM': 'MIXTO', 'IT': 'MIXTO',
            'VU': 'AGUDO', 'EM': 'AGUDO', 'CR': 'AGUDO', 'VA': 'AGUDO'
        }
        wc, wa = _calcular_pesos_wc_wa_desde_clasificacion(default_clasificacion)

        return ParametrosML(
            version="5.0",
            pesos_iep={
                'VU': 0.700, 'RC': 0.418, 'CJ': 0.403,
                'TV': 0.348, 'CT': 0.346, 'EM': 0.313, 'QL': 0.287
            },
            clasificacion_temporal=default_clasificacion,
            dimensiones_clave=['TV', 'RC', 'VU', 'EM', 'CJ'],
            parametros_dinamicos={
                'gamma_c': 0.12, 'gamma_a': 0.20, 'gamma_a_va_cr': 0.28,
                'alpha': 0.08, 'beta': 0.10, 'sigma_ira': 0.015,
                'lambda_igr': 0.65
            },
            confianza=0.50,
            disponible=False,
            wc=wc,
            wa=wa
        )

    def esta_disponible(self) -> bool:
        """Verifica si ML está disponible."""
        return self._parametros.disponible if self._parametros else False

    def get_pesos_iep(self) -> Dict[str, float]:
        """Retorna los pesos IEP calibrados."""
        return self._parametros.pesos_iep if self._parametros else {}

    def get_clasificacion_temporal(self) -> Dict[str, str]:
        """Retorna la clasificación temporal de dimensiones."""
        return self._parametros.clasificacion_temporal if self._parametros else {}

    def get_dimensiones_clave(self) -> List[str]:
        """Retorna las dimensiones clave (99.8% poder predictivo)."""
        return self._parametros.dimensiones_clave if self._parametros else []

    def get_parametros_dinamicos(self) -> Dict[str, float]:
        """Retorna los parámetros dinámicos (γc, γa, α, β, etc.)."""
        return self._parametros.parametros_dinamicos if self._parametros else {}

    def get_version(self) -> str:
        """Retorna la versión de los parámetros ML."""
        return self._parametros.version if self._parametros else "desconocida"

    def get_confianza(self) -> float:
        """Retorna la confianza del modelo (AUC)."""
        return self._parametros.confianza if self._parametros else 0.5

    def obtener_todos(self) -> Dict[str, Any]:
        """Retorna todos los parámetros en un solo diccionario."""
        return {
            'version': self.get_version(),
            'disponible': self.esta_disponible(),
            'confianza': self.get_confianza(),
            'pesos_iep': self.get_pesos_iep(),
            'clasificacion_temporal': self.get_clasificacion_temporal(),
            'dimensiones_clave': self.get_dimensiones_clave(),
            'parametros_dinamicos': self.get_parametros_dinamicos(),
            'wc': self._parametros.wc if self._parametros else {}, # Add Wc
            'wa': self._parametros.wa if self._parametros else {}  # Add Wa
        }


# Instancia global (singleton)
_inferencia: Optional[InferenciaML] = None


def get_inferencia() -> InferenciaML:
    """Obtiene la instancia global de InferenciaML."""
    global _inferencia
    if _inferencia is None:
        _inferencia = InferenciaML()
    return _inferencia


# Funciones de conveniencia (API pública)
def ml_disponible() -> bool:
    """Verifica si ML está disponible."""
    return get_inferencia().esta_disponible()


def get_pesos_iep() -> Dict[str, float]:
    """Retorna pesos IEP calibrados."""
    return get_inferencia().get_pesos_iep()


def get_clasificacion_temporal() -> Dict[str, str]:
    """Retorna clasificación temporal."""
    return get_inferencia().get_clasificacion_temporal()


def get_dimensiones_clave() -> List[str]:
    """Retorna dimensiones clave."""
    return get_inferencia().get_dimensiones_clave()


def get_parametros_ml() -> Dict[str, Any]:
    """Retorna todos los parámetros ML."""
    return get_inferencia().obtener_todos()

# ============================================================
# MLParameters - Estructura unificada para el motor ABM
# ============================================================

@dataclass
class MLParameters:
    """Parámetros unificados para el motor ABM.

    Esta es la FUENTE DE VERDAD para todos los parámetros del sistema.
    """
    # Identificación
    version: str

    # Parámetros dinámicos (universales)
    gamma_c: float
    gamma_a: float
    gamma_a_va_cr: float
    lambda_igr: float
    alpha: float
    beta: float
    sigma_ira: float

    # Pesos dimensionales
    pesos_iep: Dict[str, float]
    wc: Dict[str, float]
    wa: Dict[str, float]

    # Calibración por organización
    p_base: float
    alpha0: float

    # Umbrales
    umbral_iep_va: float = 2.371
    umbral_iep_ar: float = 2.615


def get_ml_parameters(
    p_base: Optional[float] = None,
    alpha0: Optional[float] = None,
    pesos_iep: Optional[Dict[str, float]] = None,
    organizacion_id: Optional[str] = None
) -> MLParameters:
    """Obtiene parámetros ML para el motor ABM."""
    inferencia = get_inferencia()
    params = inferencia._parametros  # Acceder directamente a _parametros

    # Valores por defecto de parametros_dinamicos, wc y wa ahora vienen directamente de params
    dinamicos_ml = params.parametros_dinamicos if params else {}
    wc_ml = params.wc if params else {}
    wa_ml = params.wa if params else {}

    # Obtener pesos IEP (personalizados o ML nacional)
    if pesos_iep is None:
        pesos_iep = params.pesos_iep if params else {}

    # Valores por defecto
    if p_base is None:
        p_base = 0.0145
    if alpha0 is None:
        alpha0 = -4.219

    # Si hay organizacion_id, intentar cargar calibración
    if organizacion_id:
        try:
            import sqlite3
            from app.core.db import connect
            import os
            DB_PATH = os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(__file__)))), 'voxmi.db')
            conn = connect(DB_PATH)
            cursor = conn.cursor()
            cursor.execute("""
                SELECT p_base, alpha0
                FROM calibracion
                WHERE organizacion_id = ?
                ORDER BY fecha_calibracion DESC
                LIMIT 1
            """, (organizacion_id,))
            row = cursor.fetchone()
            conn.close()
            if row and row[0] is not None:
                p_base = row[0]
                alpha0 = row[1] if row[1] is not None else alpha0
        except Exception as e:
            logger.error(f"Error al cargar calibración de organización {organizacion_id}: {e}")

    return MLParameters(
        version=params.version if params else '6.0',
        gamma_c=dinamicos_ml.get('gamma_c', 0.12),
        gamma_a=dinamicos_ml.get('gamma_a', 0.20),
        gamma_a_va_cr=dinamicos_ml.get('gamma_a_va_cr', 0.28),
        lambda_igr=dinamicos_ml.get('lambda_igr', 0.65),
        alpha=dinamicos_ml.get('alpha', 0.08),
        beta=dinamicos_ml.get('beta', 0.10),
        sigma_ira=dinamicos_ml.get('sigma_ira', 0.015),
        pesos_iep=pesos_iep,
        wc=wc_ml,
        wa=wa_ml,
        p_base=p_base,
        alpha0=alpha0,
        umbral_iep_va=2.371,
        umbral_iep_ar=2.615
    )

