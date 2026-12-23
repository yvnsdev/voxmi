"""
Módulo de Confianza para ML - VoxMi ABM

Propósito:
    Homologar el criterio de confianza de MT Capítulo 5.1 al componente ML.
    
Principio:
    A mayor volumen de datos CEAL-SM de la organización,
    mayor confianza en sus datos propios y menor peso del ML nacional.

Referencia MT:
    Capítulo 5.1 - Niveles de confiabilidad para p_base
    Los umbrales se adaptan de persona-meses a N respuestas CEAL-SM

Homologación:
    ALTA:   N ≥ 200 respuestas → β = 0.30 (poco peso a ML)
    MEDIA:  N ≥ 100 respuestas → β = 0.50
    BAJA:   N ≥ 50 respuestas  → β = 0.70
    MÍNIMA: N < 50 respuestas  → β = 0.90 (mucho peso a ML)

Uso:
    nivel, beta = get_nivel_confianza_ml(n_respuestas=150)
    # nivel = "MEDIA", beta = 0.50
"""

from typing import Tuple
import logging

logger = logging.getLogger(__name__)

# Umbrales homologados con MT Capítulo 5.1
# (convertidos de persona-meses a N respuestas CEAL-SM)
UMBRALES_CONFIANZA_ML = [
    (200, "ALTA", 0.30),    # N ≥ 200 → ALTA confianza, β=0.30
    (100, "MEDIA", 0.50),   # N ≥ 100 → MEDIA confianza, β=0.50
    (50, "BAJA", 0.70),     # N ≥ 50  → BAJA confianza, β=0.70
    (0, "MINIMA", 0.90),    # N < 50  → MÍNIMA confianza, β=0.90
]


def get_nivel_confianza_ml(n_respuestas: int) -> Tuple[str, float]:
    """
    Determina el nivel de confianza ML según N respuestas CEAL-SM.
    
    Homologado con MT Capítulo 5.1:
    - ALTA:   N ≥ 200  → β = 0.30 (poco peso a ML, más peso a datos locales)
    - MEDIA:  N ≥ 100  → β = 0.50 (balance)
    - BAJA:   N ≥ 50   → β = 0.70 (más peso a ML)
    - MÍNIMA: N < 50   → β = 0.90 (casi todo peso a ML)
    
    Args:
        n_respuestas: Número de respuestas CEAL-SM de la organización
        
    Returns:
        Tupla (nivel, beta) donde beta es el peso del ML nacional (0-1)
        
    Example:
        >>> nivel, beta = get_nivel_confianza_ml(150)
        >>> print(nivel, beta)
        MEDIA 0.5
    """
    for umbral, nivel, beta in UMBRALES_CONFIANZA_ML:
        if n_respuestas >= umbral:
            logger.debug(f"Nivel confianza ML: {nivel} (N={n_respuestas}, β={beta})")
            return nivel, beta
    
    # Fallback (no debería ocurrir por el umbral 0)
    return "MINIMA", 0.90


def get_peso_ml_segun_confianza(n_respuestas: int) -> float:
    """
    Retorna el peso β del ML nacional según el nivel de confianza.
    
    Args:
        n_respuestas: Número de respuestas CEAL-SM de la organización
        
    Returns:
        β (float) entre 0.30 y 0.90
    """
    _, beta = get_nivel_confianza_ml(n_respuestas)
    return beta


def get_descripcion_confianza(n_respuestas: int) -> str:
    """
    Retorna descripción textual del nivel de confianza.
    
    Args:
        n_respuestas: Número de respuestas CEAL-SM de la organización
        
    Returns:
        Descripción del nivel de confianza
    """
    nivel, beta = get_nivel_confianza_ml(n_respuestas)
    
    descripciones = {
        "ALTA": f"Alta confianza (N={n_respuestas}≥200). β={beta}: 70% peso a datos locales.",
        "MEDIA": f"Confianza media (N={n_respuestas}≥100). β={beta}: 50% peso a ML, 50% a datos locales.",
        "BAJA": f"Baja confianza (N={n_respuestas}≥50). β={beta}: 70% peso a ML nacional.",
        "MINIMA": f"Mínima confianza (N={n_respuestas}<50). β={beta}: 90% peso a ML nacional."
    }
    
    return descripciones.get(nivel, f"Confianza {nivel} (β={beta})")