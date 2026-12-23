"""
Módulo de Personalización de Pesos IEP - VoxMi ABM

Propósito:
    Calcular pesos IEP personalizados para una organización,
    combinando:
    - ML nacional (base científica con N=1,049,887)
    - Datos locales de la organización (CEAL-SM)

Principio:
    A mayor volumen de datos CEAL-SM de la organización,
    mayor peso a sus datos locales y menor peso al ML nacional.

Referencias:
    MT Capítulo 3.2: Pesos IEP
    MT Capítulo 5.1: Niveles de confiabilidad (homologado)
    Fase 2.1c del notebook ML: Pesos calibrados

Uso:
    personalizador = PersonalizadorPesos()
    pesos = personalizador.calcular(
        df_ceal=df_ceal,
        pesos_base=pesos_ml,
        n_respuestas=150,
        dotacion=200
    )
"""

import logging
import numpy as np
import pandas as pd
from typing import Dict, Optional, Tuple, List
from dataclasses import dataclass

from app.core.abm.confianza_ml import get_nivel_confianza_ml, get_peso_ml_segun_confianza

logger = logging.getLogger(__name__)

# Dimensiones IEP (orden fijo para consistencia)
DIMENSIONES_IEP = ['TV', 'VU', 'RC', 'EM', 'CJ', 'CT', 'QL']

# Suma objetivo de pesos IEP (MT Capítulo 3.2)
SUMA_PESOS_IEP = 2.815


def calcular_beta_por_tasa(tasa_respuesta: float) -> float:
    """
    Calcula el peso del ML nacional (β) según la tasa de respuesta CEAL.
    
    A mayor participación, menor peso del ML nacional.
    
    Args:
        tasa_respuesta: n_respuestas / dotacion_total (0.0 - 1.0)
    
    Returns:
        beta: peso del ML nacional (entre 0.00 y 0.90)
    """
    if tasa_respuesta >= 0.80:
        return 0.00  # 0% ML, 100% datos locales
    elif tasa_respuesta >= 0.70:
        return 0.15  # 15% ML, 85% datos locales
    elif tasa_respuesta >= 0.60:
        return 0.30  # 30% ML, 70% datos locales
    elif tasa_respuesta >= 0.50:
        return 0.45  # 45% ML, 55% datos locales
    elif tasa_respuesta >= 0.40:
        return 0.60  # 60% ML, 40% datos locales
    elif tasa_respuesta >= 0.30:
        return 0.75  # 75% ML, 25% datos locales
    else:
        return 0.90  # 90% ML, 10% datos locales


def get_nivel_por_tasa(tasa_respuesta: float) -> str:
    """
    Determina el nivel de confianza según la tasa de respuesta.
    
    Args:
        tasa_respuesta: n_respuestas / dotacion_total (0.0 - 1.0)
    
    Returns:
        Nivel de confianza: ALTA, MEDIA, BAJA, MÍNIMA
    """
    if tasa_respuesta >= 0.80:
        return "ALTA"
    elif tasa_respuesta >= 0.60:
        return "MEDIA"
    elif tasa_respuesta >= 0.40:
        return "BAJA"
    else:
        return "MÍNIMA"


@dataclass
class ResultadoPersonalizacion:
    """Resultado del proceso de personalización de pesos."""
    pesos_finales: Dict[str, float]
    pesos_locales: Dict[str, float]
    nivel_confianza: str
    beta: float
    n_respuestas: int
    metodo_local: str
    suma_pesos: float


class PersonalizadorPesos:
    """
    Personaliza pesos IEP combinando ML nacional y datos locales.
    
    El proceso:
    1. Verifica si hay GHQ-12 en los datos locales
    2. Calcula pesos locales (correlación o varianza)
    3. Determina β según tasa de respuesta (o n_respuestas como fallback)
    4. Combina: pesos_final = β × pesos_ml + (1-β) × pesos_locales
    5. Normaliza a suma = 2.815
    """
    
    def __init__(self):
        self.logger = logging.getLogger(__name__)
    
    def _tiene_ghq12(self, df_ceal: pd.DataFrame) -> bool:
        """
        Verifica si el DataFrame contiene GHQ-12 (salud mental).
        
        Args:
            df_ceal: DataFrame con datos CEAL-SM
            
        Returns:
            True si existe columna 'resultado_salud' o 'GHQ12'
        """
        return any(col in df_ceal.columns for col in ['resultado_salud', 'GHQ12', 'ghq12'])
    
    def _calcular_pesos_por_correlacion(
        self, 
        df_ceal: pd.DataFrame
    ) -> Dict[str, float]:
        """
        Calcula pesos locales usando correlación con GHQ-12.
        
        Método: Correlación de Pearson entre cada dimensión y GHQ-12.
        Luego se normaliza a suma = SUMA_PESOS_IEP.
        
        Args:
            df_ceal: DataFrame con dimensiones y GHQ-12
            
        Returns:
            Diccionario con pesos normalizados
        """
        # Identificar columna de GHQ-12
        ghq_col = None
        for col in ['resultado_salud', 'GHQ12', 'ghq12']:
            if col in df_ceal.columns:
                ghq_col = col
                break
        
        if ghq_col is None:
            raise ValueError("No se encontró GHQ-12 en los datos")
        
        # Calcular correlaciones
        correlaciones = {}
        for dim in DIMENSIONES_IEP:
            if dim in df_ceal.columns:
                # Correlación absoluta (importancia, no dirección)
                corr = abs(df_ceal[dim].corr(df_ceal[ghq_col]))
                correlaciones[dim] = corr if not np.isnan(corr) else 0.0
            else:
                correlaciones[dim] = 0.0
        
        # Normalizar a suma = SUMA_PESOS_IEP
        suma_corr = sum(correlaciones.values())
        if suma_corr > 0:
            pesos = {dim: (corr / suma_corr) * SUMA_PESOS_IEP 
                    for dim, corr in correlaciones.items()}
        else:
            # Fallback: pesos iguales
            pesos = {dim: SUMA_PESOS_IEP / len(DIMENSIONES_IEP) 
                    for dim in DIMENSIONES_IEP}
        
        return pesos
    
    def _calcular_pesos_por_varianza(
        self, 
        df_ceal: pd.DataFrame
    ) -> Dict[str, float]:
        """
        Calcula pesos locales usando varianza como proxy.
        
        Método: Dimensiones con mayor varianza son más discriminantes.
        Se usa cuando no hay GHQ-12 disponible.
        
        Args:
            df_ceal: DataFrame con dimensiones
            
        Returns:
            Diccionario con pesos normalizados
        """
        varianzas = {}
        for dim in DIMENSIONES_IEP:
            if dim in df_ceal.columns:
                var = df_ceal[dim].var()
                varianzas[dim] = var if not np.isnan(var) else 0.0
            else:
                varianzas[dim] = 0.0
        
        # Normalizar a suma = SUMA_PESOS_IEP
        suma_var = sum(varianzas.values())
        if suma_var > 0:
            pesos = {dim: (var / suma_var) * SUMA_PESOS_IEP 
                    for dim, var in varianzas.items()}
        else:
            # Fallback: pesos iguales
            pesos = {dim: SUMA_PESOS_IEP / len(DIMENSIONES_IEP) 
                    for dim in DIMENSIONES_IEP}
        
        return pesos
    
    def _normalizar_pesos(self, pesos: Dict[str, float]) -> Dict[str, float]:
        """
        Normaliza pesos para que sumen SUMA_PESOS_IEP.
        
        Args:
            pesos: Diccionario de pesos a normalizar
            
        Returns:
            Diccionario con pesos normalizados
        """
        suma_actual = sum(pesos.values())
        if suma_actual == 0:
            return {dim: SUMA_PESOS_IEP / len(pesos) for dim in pesos}
        
        factor = SUMA_PESOS_IEP / suma_actual
        return {dim: round(peso * factor, 4) for dim, peso in pesos.items()}
    
    def calcular(
        self,
        df_ceal: pd.DataFrame,
        pesos_base: Dict[str, float],
        n_respuestas: Optional[int] = None,
        dotacion: Optional[int] = None
    ) -> ResultadoPersonalizacion:
        """
        Calcula pesos IEP personalizados para la organización.
        
        Args:
            df_ceal: DataFrame con datos CEAL-SM de la organización
            pesos_base: Pesos ML nacionales (desde config_ml.json)
            n_respuestas: Número de respuestas (si None, se toma de df_ceal)
            dotacion: Dotación total de la empresa (para calcular tasa respuesta)
            
        Returns:
            ResultadoPersonalizacion con pesos finales y metadatos
        """
        # Determinar N respuestas
        if n_respuestas is None:
            n_respuestas = len(df_ceal)
        
        # Calcular tasa de respuesta y beta según tasa
        if dotacion and dotacion > 0:
            tasa_respuesta = n_respuestas / dotacion
            beta = calcular_beta_por_tasa(tasa_respuesta)
            nivel_confianza = get_nivel_por_tasa(tasa_respuesta)
            self.logger.info(f"Tasa respuesta: {tasa_respuesta:.1%}, β={beta:.2f} (peso ML), nivel={nivel_confianza}")
        else:
            # Fallback: usar método original basado solo en n_respuestas
            nivel_confianza, beta = get_nivel_confianza_ml(n_respuestas)
            self.logger.info(f"Fallback: n_respuestas={n_respuestas}, β={beta:.2f}, nivel={nivel_confianza}")
        
        # Verificar método disponible
        tiene_ghq = self._tiene_ghq12(df_ceal)
        
        # Calcular pesos locales
        if tiene_ghq:
            pesos_locales = self._calcular_pesos_por_correlacion(df_ceal)
            metodo_local = "correlacion_ghq12"
            self.logger.info(f"Usando correlación con GHQ-12 para pesos locales (N={n_respuestas})")
        else:
            pesos_locales = self._calcular_pesos_por_varianza(df_ceal)
            metodo_local = "varianza"
            self.logger.info(f"Usando varianza como proxy para pesos locales (N={n_respuestas})")
        
        # Combinar pesos
        pesos_combinados = {}
        for dim in DIMENSIONES_IEP:
            ml_val = pesos_base.get(dim, 0)
            local_val = pesos_locales.get(dim, ml_val)
            pesos_combinados[dim] = beta * ml_val + (1 - beta) * local_val
        
        # Normalizar
        pesos_finales = self._normalizar_pesos(pesos_combinados)
        
        # Verificar suma
        suma_final = sum(pesos_finales.values())
        self.logger.info(f"Pesos personalizados calculados. Suma: {suma_final:.4f} (objetivo: {SUMA_PESOS_IEP})")
        
        return ResultadoPersonalizacion(
            pesos_finales=pesos_finales,
            pesos_locales=pesos_locales,
            nivel_confianza=nivel_confianza,
            beta=beta,
            n_respuestas=n_respuestas,
            metodo_local=metodo_local,
            suma_pesos=suma_final
        )
    
    def calcular_solo_locales(
        self,
        df_ceal: pd.DataFrame
    ) -> Dict[str, float]:
        """
        Calcula solo pesos locales (sin combinar con ML).
        Útil para depuración o análisis.
        
        Args:
            df_ceal: DataFrame con datos CEAL-SM
            
        Returns:
            Pesos locales normalizados
        """
        tiene_ghq = self._tiene_ghq12(df_ceal)
        
        if tiene_ghq:
            pesos = self._calcular_pesos_por_correlacion(df_ceal)
        else:
            pesos = self._calcular_pesos_por_varianza(df_ceal)
        
        return self._normalizar_pesos(pesos)


# Función de conveniencia
def personalizar_pesos(
    df_ceal: pd.DataFrame,
    pesos_base: Dict[str, float],
    n_respuestas: Optional[int] = None,
    dotacion: Optional[int] = None
) -> ResultadoPersonalizacion:
    """
    Función de conveniencia para personalizar pesos IEP.
    
    Args:
        df_ceal: DataFrame con datos CEAL-SM
        pesos_base: Pesos ML nacionales
        n_respuestas: Número de respuestas (opcional)
        dotacion: Dotación total de la empresa (opcional)
        
    Returns:
        ResultadoPersonalizacion
    """
    personalizador = PersonalizadorPesos()
    return personalizador.calcular(df_ceal, pesos_base, n_respuestas, dotacion)