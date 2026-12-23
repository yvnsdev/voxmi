# backend/app/core/abm/ceal_sm_processor.py
"""
Procesamiento Normativo CEAL-SM/SUSESO
Basado en Manual del Método CEAL-SM (SUSESO, 2023)

Este módulo procesa archivos exportados desde la plataforma SUSESO
y calcula los resultados según la normativa chilena.

Niveles de granularidad soportados:
    - Nivel 1: Solo respuestas (análisis global del CT)
    - Nivel 2: Con TEA2 (análisis por ocupación)
    - Nivel 3: Con TEA1, TEA2, TEA3 (análisis granular completo)

Referencia: Manual CEAL-SM, Sección 3.2.4 (páginas 24-33)
"""

import os
import sqlite3
import uuid
import json
from datetime import datetime
from typing import Dict, List, Optional, Tuple, Any
import pandas as pd
import numpy as np

# =====================================================
# CONSTANTES - MAPEO DE PREGUNTAS A DIMENSIONES
# =====================================================

# Mapeo de columnas del archivo CEAL-SM a dimensiones
# Basado en manual páginas 6-12
DIMENSION_PREGUNTAS: Dict[str, List[str]] = {
    'CT': ['QD1', 'QD2', 'QD3'],           # Carga de trabajo (3 preguntas)
    'EM': ['ED1', 'ED2', 'HE2'],           # Exigencias emocionales (3)
    'DP': ['DP2', 'DP3', 'DP4'],           # Desarrollo profesional (3)
    'RC': ['MW1', 'PR2', 'RE1', 'RE2', 'RE3', 'CL1', 'CL2', 'CL3'],  # Reconocimiento (8)
    'CR': ['CO2', 'CO3', 'IT1'],           # Conflicto de rol (3)
    'QL': ['QL3', 'QL4', 'SS1', 'SS2'],    # Calidad del liderazgo (4)
    'CM': ['SC1', 'SC2', 'SW1', 'SW3'],    # Compañerismo (4)
    'IT': ['IW1', 'IW2', 'IW3'],           # Inseguridad condiciones trabajo (3)
    'TV': ['WF2', 'WF3', 'WF5'],           # Equilibrio trabajo-vida (3)
    'CJ': ['TE1', 'TM1', 'TM2', 'TM4', 'JU1', 'JU2', 'JU4'],  # Confianza/justicia (7)
    'VU': ['VU1', 'VU2', 'VU3', 'VU4', 'VU5', 'VU6'],  # Vulnerabilidad (6, escala 1-4)
    'VA': ['CQ1', 'UT1', 'HSM1', 'SH1', 'PV1', 'AL', 'HO']  # Violencia/acoso (7)
}

# =====================================================
# CONSTANTES - UMBRALES DE RIESGO POR DIMENSIÓN
# =====================================================
# Basado en manual Tabla 2, página 27
# Formato: (limite_bajo, limite_medio) - riesgo alto es > limite_medio
UMBRALES_DIMENSION: Dict[str, Tuple[int, int]] = {
    'CT': (1, 4),     # bajo: 0-1, medio: 2-4, alto: 5-12
    'EM': (1, 5),     # bajo: 0-1, medio: 2-5, alto: 6-12
    'DP': (1, 5),     # bajo: 0-1, medio: 2-5, alto: 6-12
    'RC': (4, 9),     # bajo: 0-4, medio: 5-9, alto: 10-32
    'CR': (2, 5),     # bajo: 0-2, medio: 3-5, alto: 6-12
    'QL': (2, 7),     # bajo: 0-2, medio: 3-7, alto: 8-16
    'CM': (0, 4),     # bajo: 0, medio: 1-4, alto: 5-16
    'IT': (2, 5),     # bajo: 0-2, medio: 3-5, alto: 6-12
    'TV': (2, 5),     # bajo: 0-2, medio: 3-5, alto: 6-12
    'CJ': (7, 12),    # bajo: 0-7, medio: 8-12, alto: 13-28
    'VU': (6, 11),    # bajo: 1-6, medio: 7-11, alto: 12-24 (escala especial)
    'VA': (0, 14)     # bajo: 0, medio: 1-14, alto: 15-28
}

# Puntajes máximos por dimensión (para validación)
MAX_PUNTAJE_DIMENSION: Dict[str, int] = {
    'CT': 12, 'EM': 12, 'DP': 12, 'RC': 32, 'CR': 12,
    'QL': 16, 'CM': 16, 'IT': 12, 'TV': 12, 'CJ': 28,
    'VU': 24, 'VA': 28
}

# =====================================================
# CONSTANTES - COLUMNAS DE SEGMENTACIÓN
# =====================================================

COLUMNAS_SEGMENTACION = ['TEA1', 'TEA2', 'TEA3', 'id_trabajador']

# =====================================================
# CONEXIÓN A BASE DE DATOS
# =====================================================

DB_PATH = os.getenv("VOXMI_DB_PATH", "voxmi.db")

from app.core.db import get_connection

def _get_connection() -> sqlite3.Connection:
    return get_connection()

# =====================================================
# VALIDADOR DE ARCHIVO Y DETECCIÓN DE GRANULARIDAD
# =====================================================

def validar_archivo_ceal(df: pd.DataFrame) -> Dict[str, Any]:
    """
    Valida que el archivo CEAL-SM tenga las columnas requeridas.
    
    Criterios:
    - Debe contener todas las columnas de preguntas (54 preguntas)
    - Las columnas de segmentación son opcionales
    
    Args:
        df: DataFrame con datos del archivo CEAL-SM
        
    Returns:
        Diccionario con:
        - valido: bool
        - errores: List[str] - columnas faltantes críticas
        - advertencias: List[str] - columnas de segmentación faltantes
        - nivel_granularidad: int (1, 2 o 3)
        - columnas_disponibles: dict
    """
    
    # 1. Verificar columnas de preguntas (obligatorias)
    preguntas_requeridas = []
    for preguntas in DIMENSION_PREGUNTAS.values():
        preguntas_requeridas.extend(preguntas)
    
    columnas_df = set(df.columns)
    columnas_faltantes = [p for p in preguntas_requeridas if p not in columnas_df]
    
    if columnas_faltantes:
        return {
            'valido': False,
            'errores': [f"Columnas faltantes: {columnas_faltantes[:5]}..."],
            'advertencias': [],
            'nivel_granularidad': 0,
            'columnas_disponibles': {}
        }
    
    # 2. Detectar columnas de segmentación
    columnas_disponibles = {
        'tiene_id': 'id_trabajador' in columnas_df,
        'tiene_tea1': 'TEA1' in columnas_df,
        'tiene_tea2': 'TEA2' in columnas_df,
        'tiene_tea3': 'TEA3' in columnas_df
    }
    
    # 3. Determinar nivel de granularidad
    if columnas_disponibles['tiene_tea1'] and columnas_disponibles['tiene_tea2'] and columnas_disponibles['tiene_tea3']:
        nivel = 3
    elif columnas_disponibles['tiene_tea2']:
        nivel = 2
    else:
        nivel = 1
    
    # 4. Generar advertencias
    advertencias = []
    if not columnas_disponibles['tiene_tea2']:
        advertencias.append(
            "No se detectó columna TEA2 (ocupación). "
            "No se podrá analizar por perfil de puesto."
        )
    if not columnas_disponibles['tiene_tea1']:
        advertencias.append(
            "No se detectó columna TEA1 (unidad geográfica). "
            "No se podrá analizar por sucursal o área."
        )
    if not columnas_disponibles['tiene_tea3']:
        advertencias.append(
            "No se detectó columna TEA3 (departamento). "
            "No se podrá analizar por unidad o sección."
        )
    if not columnas_disponibles['tiene_id']:
        advertencias.append(
            "No se detectó columna id_trabajador. "
            "No se podrá realizar seguimiento longitudinal."
        )
    
    return {
        'valido': True,
        'errores': [],
        'advertencias': advertencias,
        'nivel_granularidad': nivel,
        'columnas_disponibles': columnas_disponibles
    }


def detectar_granularidad(df: pd.DataFrame) -> Dict[str, Any]:
    """
    Detecta el nivel de granularidad del archivo CEAL-SM.
    
    Args:
        df: DataFrame con datos del archivo CEAL-SM
        
    Returns:
        Diccionario con nivel y metadata
    """
    resultado = validar_archivo_ceal(df)
    
    if not resultado['valido']:
        return {
            'nivel_granularidad': 0,
            'columnas_disponibles': {},
            'puede_procesar': False,
            'mensaje': f"Archivo inválido: {resultado['errores']}"
        }
    
    # Contar unidades por nivel
    stats = {}
    if resultado['columnas_disponibles']['tiene_tea1']:
        stats['n_unidades_geograficas'] = df['TEA1'].nunique()
    if resultado['columnas_disponibles']['tiene_tea2']:
        stats['n_ocupaciones'] = df['TEA2'].nunique()
    if resultado['columnas_disponibles']['tiene_tea3']:
        stats['n_departamentos'] = df['TEA3'].nunique()
    
    return {
        'nivel_granularidad': resultado['nivel_granularidad'],
        'columnas_disponibles': resultado['columnas_disponibles'],
        'puede_procesar': True,
        'advertencias': resultado['advertencias'],
        'stats': stats
    }

# =====================================================
# CÁLCULO DE PUNTAJES POR DIMENSIÓN
# =====================================================

def calcular_puntaje_dimension(
    row: pd.Series, 
    dimension: str, 
    preguntas: List[str]
) -> int:
    """
    Calcula el puntaje de una dimensión para un trabajador.
    
    Basado en manual CEAL-SM sección 3.2.4.1.2 (página 26-27):
    - Cada respuesta tiene puntaje 0-4 (0=mejor, 4=peor)
    - Excepción: Vulnerabilidad (VU) tiene escala 1-4 (1=mejor, 4=peor)
    - El puntaje de la dimensión es la suma de los puntajes de sus preguntas
    
    Args:
        row: Fila del DataFrame con respuestas
        dimension: Código de la dimensión (CT, EM, DP, etc.)
        preguntas: Lista de códigos de preguntas de esa dimensión
        
    Returns:
        Puntaje total de la dimensión (0- máximo según N preguntas)
    """
    puntaje_total = 0
    
    for pregunta in preguntas:
        valor = row.get(pregunta)
        
        # Validar que el valor existe y es numérico
        if pd.isna(valor):
            continue
        
        # Vulnerabilidad ya viene en escala 1-4 (manual página 27)
        # Las demás dimensiones vienen en escala 0-4
        # Ambas se suman directamente
        puntaje_total += int(valor)
    
    return puntaje_total


def clasificar_riesgo_individual(
    puntaje: int, 
    dimension: str
) -> str:
    """
    Clasifica el nivel de riesgo individual para una dimensión.
    
    Basado en manual CEAL-SM Tabla 2 (página 27):
    - Riesgo bajo: puntaje ≤ límite_bajo
    - Riesgo medio: límite_bajo < puntaje ≤ límite_medio
    - Riesgo alto: puntaje > límite_medio
    
    Args:
        puntaje: Puntaje de la dimensión para un trabajador
        dimension: Código de la dimensión
        
    Returns:
        'bajo', 'medio' o 'alto'
    """
    limite_bajo, limite_medio = UMBRALES_DIMENSION[dimension]
    
    if puntaje <= limite_bajo:
        return 'bajo'
    elif puntaje <= limite_medio:
        return 'medio'
    else:
        return 'alto'


def procesar_respuestas_individuales(
    df: pd.DataFrame,
    verbose: bool = False
) -> pd.DataFrame:
    """
    Procesa todas las respuestas individuales y calcula puntajes por dimensión.
    
    Para cada fila (trabajador), calcula:
    - Puntaje por cada dimensión
    - Nivel de riesgo por cada dimensión
    
    Args:
        df: DataFrame con respuestas crudas
        verbose: Si True, imprime progreso
        
    Returns:
        DataFrame con columnas adicionales:
        - score_{dim}: puntaje de la dimensión
        - risk_{dim}: nivel de riesgo ('bajo', 'medio', 'alto')
    """
    if verbose:
        print(f"📊 Procesando {len(df)} respuestas individuales...")
    
    df_resultado = df.copy()
    
    for dimension, preguntas in DIMENSION_PREGUNTAS.items():
        if verbose:
            print(f"   Calculando {dimension}...")
        
        # Calcular puntaje para cada fila
        df_resultado[f'score_{dimension}'] = df_resultado.apply(
            lambda row: calcular_puntaje_dimension(row, dimension, preguntas),
            axis=1
        )
        
        # Clasificar riesgo
        df_resultado[f'risk_{dimension}'] = df_resultado[f'score_{dimension}'].apply(
            lambda x: clasificar_riesgo_individual(x, dimension)
        )
    
    if verbose:
        print(f"✅ Procesadas {len(df_resultado)} respuestas")
    
    return df_resultado


def validar_puntajes(df_procesado: pd.DataFrame) -> Dict[str, Any]:
    """
    Valida que los puntajes calculados estén dentro de rangos esperados.
    
    Args:
        df_procesado: DataFrame con columnas score_{dimension}
        
    Returns:
        Diccionario con validación por dimensión
    """
    validacion = {}
    
    for dimension, max_puntaje in MAX_PUNTAJE_DIMENSION.items():
        columna = f'score_{dimension}'
        if columna in df_procesado.columns:
            valores = df_procesado[columna]
            fuera_rango = (valores < 0) | (valores > max_puntaje)
            n_fuera = fuera_rango.sum()
            
            validacion[dimension] = {
                'max_esperado': max_puntaje,
                'max_encontrado': int(valores.max()),
                'min_encontrado': int(valores.min()),
                'n_fuera_rango': int(n_fuera),
                'valido': n_fuera == 0
            }
    
    return validacion

# =====================================================
# CÁLCULO DE EXPOSICIÓN DEL CENTRO DE TRABAJO (NORMATIVO)
# =====================================================

def calcular_exposicion_dimension(
    df: pd.DataFrame,
    dimension: str
) -> Dict[str, float]:
    """
    Calcula el porcentaje de trabajadores en cada nivel de riesgo para una dimensión.
    
    Basado en manual CEAL-SM sección 3.2.4.1.3 (página 28-29)
    
    Args:
        df: DataFrame con columna f'risk_{dimension}'
        dimension: Código de la dimensión
        
    Returns:
        Diccionario con porcentajes de riesgo bajo, medio y alto
    """
    columna_risk = f'risk_{dimension}'
    
    if columna_risk not in df.columns:
        return {'bajo': 0.0, 'medio': 0.0, 'alto': 0.0}
    
    total = len(df)
    if total == 0:
        return {'bajo': 0.0, 'medio': 0.0, 'alto': 0.0}
    
    conteos = df[columna_risk].value_counts()
    
    return {
        'bajo': round(conteos.get('bajo', 0) / total * 100, 1),
        'medio': round(conteos.get('medio', 0) / total * 100, 1),
        'alto': round(conteos.get('alto', 0) / total * 100, 1)
    }


def asignar_puntaje_dimension(
    exposicion: Dict[str, float]
) -> int:
    """
    Asigna puntaje a una dimensión según regla del manual.
    
    Basado en manual CEAL-SM sección 3.2.4.1.4 (página 31):
    - ≥50% en riesgo alto → +2 puntos
    - ≥50% en riesgo medio → +1 punto
    - ≥50% en riesgo bajo → -2 puntos
    - otro caso → 0 puntos
    
    Args:
        exposicion: Diccionario con porcentajes bajo, medio, alto
        
    Returns:
        Puntaje asignado (-2, -1, 0, +1, +2)
    """
    if exposicion['alto'] >= 50.0:
        return 2
    elif exposicion['medio'] >= 50.0:
        return 1
    elif exposicion['bajo'] >= 50.0:
        return -2
    else:
        return 0


def calcular_estado_riesgo_ct(
    puntaje_total: int
) -> str:
    """
    Calcula el estado de riesgo del centro de trabajo.
    
    Basado en manual CEAL-SM Tabla 4 (página 31):
    - De -24 a +1 puntos → Riesgo bajo
    - De +2 a +12 puntos → Riesgo medio
    - Desde +13 puntos → Riesgo alto
    
    Args:
        puntaje_total: Suma de puntajes de todas las dimensiones
        
    Returns:
        'bajo', 'medio' o 'alto'
    """
    if puntaje_total <= 1:
        return 'bajo'
    elif puntaje_total <= 12:
        return 'medio'
    else:
        return 'alto'


def identificar_factores_protectores(
    exposiciones: Dict[str, Dict[str, float]]
) -> List[Dict[str, Any]]:
    """
    Identifica dimensiones que actúan como factores protectores.
    
    Basado en manual CEAL-SM sección 3.2.4.1.4 (página 31):
    - Una dimensión es factor protector cuando ≥50% de los trabajadores
      están en riesgo bajo
    
    Args:
        exposiciones: Diccionario {dimension: {'bajo': %, 'medio': %, 'alto': %}}
        
    Returns:
        Lista de dimensiones protectoras con su porcentaje
    """
    protectores = []
    
    for dimension, exp in exposiciones.items():
        if exp['bajo'] >= 50.0:
            protectores.append({
                'dimension': dimension,
                'porcentaje_riesgo_bajo': exp['bajo']
            })
    
    return protectores


def identificar_preguntas_criticas(
    df: pd.DataFrame,
    dimension: str,
    preguntas: List[str],
    top_n: int = 2
) -> List[Dict[str, Any]]:
    """
    Identifica las preguntas con mayor puntaje acumulado en una dimensión.
    
    Basado en manual CEAL-SM sección 3.2.4.1.5 (página 32-33):
    - Sumar los puntajes de cada pregunta en la dimensión
    - Las preguntas con mayor puntaje son las que más contribuyen al riesgo
    
    Args:
        df: DataFrame con respuestas crudas
        dimension: Código de la dimensión
        preguntas: Lista de códigos de preguntas
        top_n: Número de preguntas a retornar
        
    Returns:
        Lista de preguntas críticas ordenadas por puntaje descendente
    """
    suma_preguntas = {}
    
    for pregunta in preguntas:
        if pregunta in df.columns:
            # Sumar puntajes (0-4 según escala CEAL)
            suma_preguntas[pregunta] = int(df[pregunta].sum())
    
    # Ordenar por puntaje descendente
    preguntas_ordenadas = sorted(
        suma_preguntas.items(),
        key=lambda x: x[1],
        reverse=True
    )
    
    return [
        {'codigo': p[0], 'puntaje_total': p[1]}
        for p in preguntas_ordenadas[:top_n]
    ]


def procesar_nivel_ct(
    df_procesado: pd.DataFrame,
    df_original: pd.DataFrame,
    verbose: bool = False
) -> Dict[str, Any]:
    """
    Procesa el análisis a nivel de centro de trabajo (Nivel 1).
    
    Este es el procesamiento base que todos los niveles comparten.
    
    Args:
        df_procesado: DataFrame con columnas score_{dim} y risk_{dim}
        df_original: DataFrame original (para preguntas críticas)
        verbose: Si True, imprime progreso
        
    Returns:
        Diccionario con resultados normativos del CT
    """
    if verbose:
        print("\n📊 Calculando exposición del centro de trabajo...")
    
    # 1. Calcular exposición por dimensión
    exposiciones = {}
    puntajes_asignados = {}
    
    for dimension in DIMENSION_PREGUNTAS.keys():
        exposicion = calcular_exposicion_dimension(df_procesado, dimension)
        exposiciones[dimension] = exposicion
        puntajes_asignados[dimension] = asignar_puntaje_dimension(exposicion)
    
    # 2. Calcular puntaje total del CT
    puntaje_total = sum(puntajes_asignados.values())
    
    # 3. Determinar estado de riesgo
    estado_riesgo = calcular_estado_riesgo_ct(puntaje_total)
    
    # 4. Identificar factores protectores
    protectores = identificar_factores_protectores(exposiciones)
    
    # 5. Identificar preguntas críticas por dimensión
    preguntas_criticas = {}
    for dimension, preguntas in DIMENSION_PREGUNTAS.items():
        criticas = identificar_preguntas_criticas(
            df_original, dimension, preguntas, top_n=2
        )
        if criticas:
            preguntas_criticas[dimension] = criticas
    
    if verbose:
        print(f"   Puntaje total CT: {puntaje_total}")
        print(f"   Estado riesgo CT: {estado_riesgo.upper()}")
        print(f"   Factores protectores: {len(protectores)}")
    
    return {
        'exposiciones': exposiciones,
        'puntajes_asignados': puntajes_asignados,
        'puntaje_total': puntaje_total,
        'estado_riesgo_ct': estado_riesgo,
        'factores_protectores': protectores,
        'preguntas_criticas': preguntas_criticas,
        'n_respuestas': len(df_procesado)
    }

# =====================================================
# PROCESAMIENTO POR NIVEL DE GRANULARIDAD
# =====================================================

def procesar_nivel_ocupacion(
    df_procesado: pd.DataFrame,
    df_original: pd.DataFrame,
    verbose: bool = False
) -> Dict[str, Any]:
    """
    Procesa el análisis por ocupación (Nivel 2).
    
    Basado en manual CEAL-SM sección 3.2.1.2 (página 18-20):
    - La ocupación (TEA2) es una unidad de análisis fundamental
    - Se agrupa usando CIUO 08.cl
    - Permite focalizar intervenciones por perfil de puesto
    
    Args:
        df_procesado: DataFrame con columnas score_{dim} y risk_{dim}
        df_original: DataFrame original (para metadata)
        verbose: Si True, imprime progreso
        
    Returns:
        Diccionario con resultados por ocupación
    """
    if verbose:
        print("\n📊 Procesando análisis por ocupación (Nivel 2)...")
    
    if 'TEA2' not in df_procesado.columns:
        if verbose:
            print("   ⚠️ Columna TEA2 no disponible")
        return {}
    
    resultados_por_ocupacion = {}
    
    for ocupacion in df_procesado['TEA2'].unique():
        if pd.isna(ocupacion) or ocupacion == '':
            continue
        
        # Filtrar por ocupación
        mask = df_procesado['TEA2'] == ocupacion
        df_ocupacion = df_procesado[mask]
        df_original_ocupacion = df_original[mask]
        
        if len(df_ocupacion) < 3:
            if verbose:
                print(f"   ⚠️ Ocupación '{ocupacion}' tiene solo {len(df_ocupacion)} respuestas (mínimo 3 para anonimato)")
            continue
        
        # Calcular resultados para esta ocupación
        resultado = procesar_nivel_ct(
            df_ocupacion, 
            df_original_ocupacion, 
            verbose=False
        )
        
        resultados_por_ocupacion[ocupacion] = {
            'nombre': ocupacion,
            'n_respuestas': len(df_ocupacion),
            **resultado
        }
    
    if verbose:
        print(f"   ✅ Procesadas {len(resultados_por_ocupacion)} ocupaciones")
    
    return resultados_por_ocupacion


def procesar_nivel_geografico(
    df_procesado: pd.DataFrame,
    df_original: pd.DataFrame,
    verbose: bool = False
) -> Dict[str, Any]:
    """
    Procesa el análisis por unidad geográfica (Nivel 3).
    
    Basado en manual CEAL-SM sección 3.2.1.1 (página 17-18):
    - TEA1: unidad geográfica (sucursal, área, piso, etc.)
    - Las unidades no deben tener menos de 26 personas para mantener anonimato
    
    Args:
        df_procesado: DataFrame con columnas score_{dim} y risk_{dim}
        df_original: DataFrame original (para metadata)
        verbose: Si True, imprime progreso
        
    Returns:
        Diccionario con resultados por unidad geográfica
    """
    if verbose:
        print("\n📊 Procesando análisis por unidad geográfica (Nivel 3)...")
    
    if 'TEA1' not in df_procesado.columns:
        if verbose:
            print("   ⚠️ Columna TEA1 no disponible")
        return {}
    
    resultados_por_geografia = {}
    
    for geografia in df_procesado['TEA1'].unique():
        if pd.isna(geografia) or geografia == '':
            continue
        
        # Filtrar por unidad geográfica
        mask = df_procesado['TEA1'] == geografia
        df_geo = df_procesado[mask]
        df_original_geo = df_original[mask]
        
        n_respuestas = len(df_geo)
        
        # Advertencia por anonimato (manual página 18)
        if n_respuestas < 26:
            if verbose:
                print(f"   ⚠️ Unidad '{geografia}' tiene solo {n_respuestas} respuestas (recomendado ≥26 para anonimato)")
        
        # Calcular resultados para esta unidad
        resultado = procesar_nivel_ct(
            df_geo, 
            df_original_geo, 
            verbose=False
        )
        
        resultados_por_geografia[geografia] = {
            'nombre': geografia,
            'n_respuestas': n_respuestas,
            'anonimato_ok': n_respuestas >= 26,
            **resultado
        }
    
    if verbose:
        print(f"   ✅ Procesadas {len(resultados_por_geografia)} unidades geográficas")
    
    return resultados_por_geografia


def procesar_nivel_departamento(
    df_procesado: pd.DataFrame,
    df_original: pd.DataFrame,
    verbose: bool = False
) -> Dict[str, Any]:
    """
    Procesa el análisis por departamento/unidad/sección (Nivel 3).
    
    Basado en manual CEAL-SM sección 3.2.1.1 (página 17-18):
    - TEA3: departamento, unidad o sección
    - Permite focalizar intervenciones a nivel micro
    
    Args:
        df_procesado: DataFrame con columnas score_{dim} y risk_{dim}
        df_original: DataFrame original (para metadata)
        verbose: Si True, imprime progreso
        
    Returns:
        Diccionario con resultados por departamento
    """
    if verbose:
        print("\n📊 Procesando análisis por departamento (Nivel 3)...")
    
    if 'TEA3' not in df_procesado.columns:
        if verbose:
            print("   ⚠️ Columna TEA3 no disponible")
        return {}
    
    resultados_por_departamento = {}
    
    for departamento in df_procesado['TEA3'].unique():
        if pd.isna(departamento) or departamento == '':
            continue
        
        # Filtrar por departamento
        mask = df_procesado['TEA3'] == departamento
        df_depto = df_procesado[mask]
        df_original_depto = df_original[mask]
        
        n_respuestas = len(df_depto)
        
        # Advertencia por anonimato (manual página 18)
        if n_respuestas < 26:
            if verbose:
                print(f"   ⚠️ Departamento '{departamento}' tiene solo {n_respuestas} respuestas (recomendado ≥26 para anonimato)")
        
        # Calcular resultados para este departamento
        resultado = procesar_nivel_ct(
            df_depto, 
            df_original_depto, 
            verbose=False
        )
        
        resultados_por_departamento[departamento] = {
            'nombre': departamento,
            'n_respuestas': n_respuestas,
            'anonimato_ok': n_respuestas >= 26,
            **resultado
        }
    
    if verbose:
        print(f"   ✅ Procesados {len(resultados_por_departamento)} departamentos")
    
    return resultados_por_departamento


def procesar_segun_granularidad(
    df_procesado: pd.DataFrame,
    df_original: pd.DataFrame,
    nivel_granularidad: int,
    columnas_disponibles: Dict[str, bool],
    verbose: bool = False
) -> Dict[str, Any]:
    """
    Procesa el análisis según el nivel de granularidad disponible.
    
    Args:
        df_procesado: DataFrame con columnas score_{dim} y risk_{dim}
        df_original: DataFrame original (para metadata)
        nivel_granularidad: 1, 2 o 3
        columnas_disponibles: Dict con flags de columnas presentes
        verbose: Si True, imprime progreso
        
    Returns:
        Diccionario con resultados por nivel
    """
    if verbose:
        print(f"\n{'='*60}")
        print(f"PROCESANDO CON NIVEL DE GRANULARIDAD {nivel_granularidad}")
        print(f"{'='*60}")
    
    resultados = {
        'nivel_granularidad': nivel_granularidad,
        'columnas_disponibles': columnas_disponibles,
        'ct_global': None,
        'por_ocupacion': {},
        'por_geografia': {},
        'por_departamento': {}
    }
    
    # Nivel 1 (siempre): Análisis global del CT
    if verbose:
        print("\n📍 Nivel 1: Análisis global del centro de trabajo")
    
    resultados['ct_global'] = procesar_nivel_ct(
        df_procesado, 
        df_original, 
        verbose=verbose
    )
    
    # Nivel 2: Análisis por ocupación (si TEA2 disponible)
    if nivel_granularidad >= 2 and columnas_disponibles.get('tiene_tea2', False):
        if verbose:
            print("\n📍 Nivel 2: Análisis por ocupación")
        
        resultados['por_ocupacion'] = procesar_nivel_ocupacion(
            df_procesado, 
            df_original, 
            verbose=verbose
        )
    
    # Nivel 3: Análisis por geografía y departamento
    if nivel_granularidad >= 3:
        if columnas_disponibles.get('tiene_tea1', False):
            if verbose:
                print("\n📍 Nivel 3a: Análisis por unidad geográfica")
            
            resultados['por_geografia'] = procesar_nivel_geografico(
                df_procesado, 
                df_original, 
                verbose=verbose
            )
        
        if columnas_disponibles.get('tiene_tea3', False):
            if verbose:
                print("\n📍 Nivel 3b: Análisis por departamento")
            
            resultados['por_departamento'] = procesar_nivel_departamento(
                df_procesado, 
                df_original, 
                verbose=verbose
            )
    
    return resultados

    # =====================================================
# PERSISTENCIA EN BASE DE DATOS
# =====================================================

def guardar_aplicacion_ceal(
    organizacion_id: str,
    df_original: pd.DataFrame,
    resultados_normativos: Dict[str, Any],
    nivel_granularidad: int,
    columnas_disponibles: Dict[str, bool],
    archivo_nombre: str = None
) -> str:
    """
    Guarda la aplicación CEAL-SM en la base de datos.
    
    Crea registros en:
    - ceal_sm_aplicacion (cabecera)
    - ceal_sm_dimension_normativo (resultados por dimensión)
    - ceal_sm_unidad_normativo (resultados por unidad de análisis)
    
    Args:
        organizacion_id: UUID de la organización
        df_original: DataFrame original (para contar respuestas)
        resultados_normativos: Output de procesar_segun_granularidad()
        nivel_granularidad: 1, 2 o 3
        columnas_disponibles: Dict con flags de columnas presentes
        archivo_nombre: Nombre del archivo original (opcional)
        
    Returns:
        aplicacion_id: UUID de la aplicación creada
    """
    aplicacion_id = str(uuid.uuid4())
    ahora = datetime.now().isoformat()
    
    # Contar respuestas válidas
    n_respuestas = len(df_original)
    
    # Obtener estado global del CT
    ct_global = resultados_normativos['ct_global']
    estado_riesgo_ct = ct_global['estado_riesgo_ct']
    puntaje_total = ct_global['puntaje_total']
    
    # Calcular estadísticas de granularidad
    n_ocupaciones = len(resultados_normativos.get('por_ocupacion', {}))
    n_geografias = len(resultados_normativos.get('por_geografia', {}))
    n_departamentos = len(resultados_normativos.get('por_departamento', {}))
    
    conn = _get_connection()
    cursor = conn.cursor()
    
    try:
        # 1. Insertar cabecera en ceal_sm_aplicacion
        cursor.execute("""
            INSERT INTO ceal_sm_aplicacion (
                id, organizacion_id, fecha_aplicacion,
                n_respuestas, estado_riesgo_ct, puntaje_total,
                nivel_granularidad, columnas_disponibles,
                n_unidades_geograficas, n_ocupaciones, n_departamentos,
                archivo_original, created_at
            ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
        """, (
            aplicacion_id, organizacion_id, ahora,
            n_respuestas, estado_riesgo_ct, puntaje_total,
            nivel_granularidad, json.dumps(columnas_disponibles),
            n_geografias, n_ocupaciones, n_departamentos,
            archivo_nombre, ahora
        ))
        
        # 2. Insertar resultados por dimensión
        for dimension, exposicion in ct_global['exposiciones'].items():
            puntaje_asignado = ct_global['puntajes_asignados'][dimension]
            
            # Obtener preguntas críticas para esta dimensión
            preguntas_criticas = ct_global.get('preguntas_criticas', {}).get(dimension, [])
            pregunta_top_codigo = preguntas_criticas[0]['codigo'] if preguntas_criticas else None
            pregunta_top_puntaje = preguntas_criticas[0]['puntaje_total'] if preguntas_criticas else None
            
            cursor.execute("""
                INSERT INTO ceal_sm_dimension_normativo (
                    id, aplicacion_id, dimension,
                    pct_riesgo_bajo, pct_riesgo_medio, pct_riesgo_alto,
                    puntaje_asignado,
                    pregunta_top_codigo, pregunta_top_puntaje,
                    created_at
                ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            """, (
                str(uuid.uuid4()), aplicacion_id, dimension,
                exposicion['bajo'], exposicion['medio'], exposicion['alto'],
                puntaje_asignado,
                pregunta_top_codigo, pregunta_top_puntaje,
                ahora
            ))
        
        # 3. Insertar factores protectores
        for protector in ct_global.get('factores_protectores', []):
            cursor.execute("""
                INSERT INTO ceal_sm_factor_protector (
                    id, aplicacion_id, dimension, porcentaje_riesgo_bajo, created_at
                ) VALUES (?, ?, ?, ?, ?)
            """, (
                str(uuid.uuid4()), aplicacion_id,
                protector['dimension'], protector['porcentaje_riesgo_bajo'],
                ahora
            ))
        
        # 4. Insertar resultados por ocupación (Nivel 2 o 3)
        for ocupacion, data in resultados_normativos.get('por_ocupacion', {}).items():
            cursor.execute("""
                INSERT INTO ceal_sm_unidad_normativo (
                    id, aplicacion_id, tipo_unidad, nombre_unidad,
                    n_respuestas, estado_riesgo_ct, puntaje_total,
                    dimensiones_json, created_at
                ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
            """, (
                str(uuid.uuid4()), aplicacion_id, 'ocupacion', ocupacion,
                data['n_respuestas'], data['estado_riesgo_ct'], data['puntaje_total'],
                json.dumps(data['exposiciones']), ahora
            ))
        
        # 5. Insertar resultados por unidad geográfica (Nivel 3)
        for geografia, data in resultados_normativos.get('por_geografia', {}).items():
            cursor.execute("""
                INSERT INTO ceal_sm_unidad_normativo (
                    id, aplicacion_id, tipo_unidad, nombre_unidad,
                    n_respuestas, estado_riesgo_ct, puntaje_total,
                    dimensiones_json, created_at
                ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
            """, (
                str(uuid.uuid4()), aplicacion_id, 'geografica', geografia,
                data['n_respuestas'], data['estado_riesgo_ct'], data['puntaje_total'],
                json.dumps(data['exposiciones']), ahora
            ))
        
        # 6. Insertar resultados por departamento (Nivel 3)
        for departamento, data in resultados_normativos.get('por_departamento', {}).items():
            cursor.execute("""
                INSERT INTO ceal_sm_unidad_normativo (
                    id, aplicacion_id, tipo_unidad, nombre_unidad,
                    n_respuestas, estado_riesgo_ct, puntaje_total,
                    dimensiones_json, created_at
                ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
            """, (
                str(uuid.uuid4()), aplicacion_id, 'departamento', departamento,
                data['n_respuestas'], data['estado_riesgo_ct'], data['puntaje_total'],
                json.dumps(data['exposiciones']), ahora
            ))
        
        conn.commit()
        
    except Exception as e:
        conn.rollback()
        raise e
    finally:
        conn.close()
    
    return aplicacion_id


def guardar_respuestas_individuales(
    aplicacion_id: str,
    df_procesado: pd.DataFrame,
    batch_size: int = 100
) -> int:
    """
    Guarda las respuestas individuales anonimizadas.
    
    Versión reescrita para evitar errores de conteo de columnas.
    Las columnas se definen en una lista (única fuente de verdad).
    
    Args:
        aplicacion_id: UUID de la aplicación CEAL-SM
        df_procesado: DataFrame con puntajes y riesgos calculados
        batch_size: Tamaño de lote para inserción
        
    Returns:
        Número de registros guardados
    """
    # =====================================================
    # DEFINICIÓN ÚNICA DE COLUMNAS (Single Source of Truth)
    # =====================================================
    columnas = [
        'id', 'aplicacion_id', 'trabajador_id',
        'unidad_geografica', 'ocupacion', 'departamento',
        'ct_puntaje', 'em_puntaje', 'dp_puntaje', 'rc_puntaje',
        'cr_puntaje', 'ql_puntaje', 'cm_puntaje', 'it_puntaje',
        'tv_puntaje', 'cj_puntaje', 'vu_puntaje', 'va_puntaje',
        'ct_nivel', 'em_nivel', 'dp_nivel', 'rc_nivel',
        'cr_nivel', 'ql_nivel', 'cm_nivel', 'it_nivel',
        'tv_nivel', 'cj_nivel', 'vu_nivel', 'va_nivel',
        'created_at'
    ]
    
    # Generar placeholders automáticamente
    placeholders = ','.join(['?' for _ in columnas])
    columnas_str = ','.join(columnas)
    
    sql = f"INSERT INTO ceal_sm_respuesta ({columnas_str}) VALUES ({placeholders})"
    
    conn = _get_connection()
    cursor = conn.cursor()
    
    guardados = 0
    
    try:
        for idx, row in df_procesado.iterrows():
            # Generar ID anonimizado si no existe
            trabajador_id = row.get('id_trabajador', str(uuid.uuid4())[:8])
            
            # Construir valores en el MISMO ORDEN que las columnas
            valores = (
                str(uuid.uuid4()),                    # id
                aplicacion_id,                        # aplicacion_id
                str(trabajador_id),                   # trabajador_id
                row.get('TEA1'),                      # unidad_geografica
                row.get('TEA2'),                      # ocupacion
                row.get('TEA3'),                      # departamento
                int(row.get('score_CT', 0)),          # ct_puntaje
                int(row.get('score_EM', 0)),          # em_puntaje
                int(row.get('score_DP', 0)),          # dp_puntaje
                int(row.get('score_RC', 0)),          # rc_puntaje
                int(row.get('score_CR', 0)),          # cr_puntaje
                int(row.get('score_QL', 0)),          # ql_puntaje
                int(row.get('score_CM', 0)),          # cm_puntaje
                int(row.get('score_IT', 0)),          # it_puntaje
                int(row.get('score_TV', 0)),          # tv_puntaje
                int(row.get('score_CJ', 0)),          # cj_puntaje
                int(row.get('score_VU', 0)),          # vu_puntaje
                int(row.get('score_VA', 0)),          # va_puntaje
                row.get('risk_CT'),                   # ct_nivel
                row.get('risk_EM'),                   # em_nivel
                row.get('risk_DP'),                   # dp_nivel
                row.get('risk_RC'),                   # rc_nivel
                row.get('risk_CR'),                   # cr_nivel
                row.get('risk_QL'),                   # ql_nivel
                row.get('risk_CM'),                   # cm_nivel
                row.get('risk_IT'),                   # it_nivel
                row.get('risk_TV'),                   # tv_nivel
                row.get('risk_CJ'),                   # cj_nivel
                row.get('risk_VU'),                   # vu_nivel
                row.get('risk_VA'),                   # va_nivel
                datetime.now().isoformat()            # created_at
            )
            
            # Verificar que el número de valores coincide con las columnas
            if len(valores) != len(columnas):
                raise ValueError(
                    f"Error: {len(valores)} valores para {len(columnas)} columnas. "
                    f"Revisar definición de columnas y valores."
                )
            
            cursor.execute(sql, valores)
            guardados += 1
            
            if guardados % batch_size == 0:
                conn.commit()
        
        conn.commit()
        
    except Exception as e:
        conn.rollback()
        raise e
    finally:
        conn.close()
    
    return guardados
# =====================================================
# FUNCIÓN PRINCIPAL - PROCESAR CEAL-SM
# =====================================================

def procesar_ceal_sm(
    organizacion_id: str,
    archivo_path: str,
    guardar_respuestas: bool = True,
    verbose: bool = False
) -> Dict[str, Any]:
    """
    Función principal para procesar un archivo CEAL-SM completo.
    
    Flujo completo:
    1. Cargar archivo CSV/Excel
    2. Validar estructura
    3. Detectar granularidad
    4. Calcular puntajes por dimensión
    5. Calcular exposición del CT (normativo)
    6. Procesar por nivel de granularidad
    7. Guardar en base de datos
    8. Retornar resultados
    
    Args:
        organizacion_id: UUID de la organización
        archivo_path: Ruta al archivo CSV o Excel
        guardar_respuestas: Si True, guarda respuestas individuales anonimizadas
        verbose: Si True, imprime progreso
        
    Returns:
        Diccionario con resultados completos del procesamiento
    """
    if verbose:
        print("\n" + "=" * 70)
        print("PROCESAMIENTO CEAL-SM")
        print("Basado en Manual SUSESO 2023")
        print("=" * 70)
        print(f"\n📌 Organización ID: {organizacion_id}")
        print(f"📌 Archivo: {archivo_path}")
    
    # 1. Cargar archivo
    if verbose:
        print("\n📂 Cargando archivo...")
    
    if archivo_path.endswith('.csv'):
        df = pd.read_csv(archivo_path)
    elif archivo_path.endswith(('.xlsx', '.xls')):
        df = pd.read_excel(archivo_path)
    else:
        raise ValueError(f"Formato no soportado: {archivo_path}. Use .csv o .xlsx")
    
    if verbose:
        print(f"   {len(df)} filas cargadas")
        print(f"   Columnas: {len(df.columns)}")
    
    # 2. Validar archivo
    if verbose:
        print("\n🔍 Validando archivo...")
    
    validacion = validar_archivo_ceal(df)
    if not validacion['valido']:
        raise ValueError(f"Archivo inválido: {validacion['errores']}")
    
    if verbose:
        print(f"   ✅ Archivo válido")
        print(f"   Nivel de granularidad: {validacion['nivel_granularidad']}")
        for adv in validacion['advertencias']:
            print(f"   ⚠️ {adv}")
    
    # 3. Procesar respuestas individuales
    if verbose:
        print("\n📊 Procesando respuestas individuales...")
    
    df_procesado = procesar_respuestas_individuales(df, verbose=verbose)
    
    # 4. Validar puntajes
    validacion_puntajes = validar_puntajes(df_procesado)
    if verbose:
        print("\n📊 Validación de puntajes:")
        for dim, val in validacion_puntajes.items():
            if not val['valido']:
                print(f"   ⚠️ {dim}: {val['n_fuera_rango']} valores fuera de rango")
    
    # 5. Procesar según granularidad
    if verbose:
        print("\n📍 Procesando por nivel de granularidad...")
    
    resultados_normativos = procesar_segun_granularidad(
        df_procesado=df_procesado,
        df_original=df,
        nivel_granularidad=validacion['nivel_granularidad'],
        columnas_disponibles=validacion['columnas_disponibles'],
        verbose=verbose
    )
    
    # 6. Guardar en base de datos
    if verbose:
        print("\n💾 Guardando resultados en base de datos...")
    
    aplicacion_id = guardar_aplicacion_ceal(
        organizacion_id=organizacion_id,
        df_original=df,
        resultados_normativos=resultados_normativos,
        nivel_granularidad=validacion['nivel_granularidad'],
        columnas_disponibles=validacion['columnas_disponibles'],
        archivo_nombre=os.path.basename(archivo_path)
    )
    
    if verbose:
        print(f"   ✅ Aplicación guardada: {aplicacion_id}")
    
    # 7. Guardar respuestas individuales (opcional)
    if guardar_respuestas:
        if verbose:
            print("\n💾 Guardando respuestas individuales...")
        
        n_guardadas = guardar_respuestas_individuales(aplicacion_id, df_procesado)
        
        if verbose:
            print(f"   ✅ {n_guardadas} respuestas guardadas")
    
    # 8. Preparar resultado
    resultado = {
        'aplicacion_id': aplicacion_id,
        'organizacion_id': organizacion_id,
        'nivel_granularidad': validacion['nivel_granularidad'],
        'n_respuestas': len(df),
        'estado_riesgo_ct': resultados_normativos['ct_global']['estado_riesgo_ct'],
        'puntaje_total': resultados_normativos['ct_global']['puntaje_total'],
        'factores_protectores': resultados_normativos['ct_global']['factores_protectores'],
        'resumen_dimensiones': resultados_normativos['ct_global']['exposiciones'],
        'por_ocupacion': resultados_normativos.get('por_ocupacion', {}),
        'por_geografia': resultados_normativos.get('por_geografia', {}),
        'por_departamento': resultados_normativos.get('por_departamento', {})
    }
    
    if verbose:
        print("\n" + "=" * 70)
        print("✅ PROCESAMIENTO CEAL-SM COMPLETADO")
        print("=" * 70)
        print(f"\n📊 Resumen:")
        print(f"   Aplicación ID: {aplicacion_id}")
        print(f"   Estado riesgo CT: {resultado['estado_riesgo_ct'].upper()}")
        print(f"   Puntaje total: {resultado['puntaje_total']}")
        print(f"   Factores protectores: {len(resultado['factores_protectores'])}")
        if resultado['por_ocupacion']:
            print(f"   Ocupaciones analizadas: {len(resultado['por_ocupacion'])}")
    
    return resultado