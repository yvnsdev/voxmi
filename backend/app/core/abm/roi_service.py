"""
Módulo de cálculo del Retorno sobre la Inversión (ROI) para VoxMi ABM

Este módulo implementa el cálculo del ROI basado en la taxonomía de costos
financieros invisibles asociados al riesgo psicosocial.

Principios rectores:
    1. Datos disponibles: solo usa datos que VoxMi ya tiene o la OAL puede proporcionar
    2. Conservadurismo: usa valores conservadores (límite inferior de rangos)
    3. Transparencia: declara explícitamente los supuestos y fuentes
    4. Auditabilidad: cada parámetro es trazable a una fuente normativa o científica

Referencias:
    - Alvarado et al. (2023): Prevalencia ausentismo/presentismo, OR
    - DS 67: Cotización adicional diferenciada
    - Ley 16.744: Cotizaciones y prestaciones
    - CEAL-SM 2023-2024: Probabilidad de deterioro por sector
    - WHO/ILO (2021): Fracción atribuible accidentes
    - SHRM: Costo de rotación
    - Ley 21.643 (Karin): Multas por acoso laboral

Fuentes de datos:
    - organizacion: dotacion, rubro, masa_salarial_anual
    - datos_siniestralidad_empresa: tasa_siniestralidad, tasa_rotacion (opcional)
    - Parámetros globales: prev_aus, dias_aus, FAP, etc.
"""

import os
import sqlite3
import json
import logging
logger = logging.getLogger(__name__)
from datetime import datetime
from typing import Dict, Optional, Any, List
from dataclasses import dataclass, field

logger = logging.getLogger(__name__)

# =====================================================
# CONFIGURACIÓN DE BASE DE DATOS
# =====================================================

DB_PATH = os.getenv("VOXMI_DB_PATH", "voxmi.db")


from app.core.db import get_connection

def _get_connection() -> sqlite3.Connection:
    return get_connection()


# =====================================================
# PARÁMETROS GLOBALES DEL MODELO ROI
# =====================================================

# Parámetros empíricos (Alvarado et al. 2023)
PREV_AUSENTISMO: float = 0.23      # Prevalencia mensual ausentismo
DIAS_AUSENTISMO: float = 6.7       # Días por episodio de ausentismo
PREV_PRESENTISMO: float = 0.55     # Prevalencia mensual presentismo
DIAS_PRESENTISMO: float = 5.1      # Días con productividad reducida
FAP_AUSENTISMO: float = 0.10       # Fracción atribuible a riesgo psicosocial
FAP_PRESENTISMO: float = 0.19      # Fracción atribuible a riesgo psicosocial

# Parámetros de rotación (SHRM + literatura)
TASA_ROTACION_DEFAULT: float = 0.20      # Tasa anual rotación (servicios)
COSTO_REEMPLAZO_PCT: float = 1.00       # 100% del salario anual (SHRM)
FAP_ROTACION: float = 0.35              # Fracción atribuible a clima laboral

# Parámetros de accidentes (ISL + WHO/ILO 2021)
TASA_ACCIDENTES_DEFAULT: float = 0.05   # Tasa anual accidentes (servicios)
COSTO_ACCIDENTE: float = 2_100_000      # Costo promedio accidente (ISL)
FAP_ACCIDENTES: float = 0.25            # Fracción atribuible a estrés laboral

# Parámetros de cotización DS 67
TASA_COTIZACION_BASE: float = 0.009      # 0.9% cotización básica
TASA_ADICIONAL_ALTA: float = 0.034      # 3.4% máximo
TASA_ADICIONAL_BAJA: float = 0.010      # 1.0% mínimo
FAP_COTIZACION: float = 0.30            # Fracción atribuible a riesgo psicosocial
REDUCCION_COTIZACION_PCT: float = 0.30  # Reducción esperada del 30%

# Parámetros transversales
E_MIN: float = 0.30                      # Efectividad mínima intervención (percentil 25)
P_DETERIORO_GLOBAL: float = 0.22        # Probabilidad deterioro (CEAL-SM 2023)
P_DETERIORO_CRITICO: float = 0.38       # Probabilidad deterioro sectores críticos
VDT2_FACTOR: float = 1.24               # Factor de costo laboral (Ley 16.744)

# Sectores críticos (P_deterioro alto)
SECTORES_CRITICOS: List[str] = ['salud', 'educacion', 'administracion_pub']

# Factores de ajuste por sector para tasa de accidentes y rotación
AJUSTES_POR_SECTOR: Dict[str, Dict[str, float]] = {
    'servicios': {'tasa_rotacion': 0.20, 'tasa_accidentes': 0.04, 'factor_fap': 1.0},
    'comercio': {'tasa_rotacion': 0.25, 'tasa_accidentes': 0.04, 'factor_fap': 1.0},
    'industria': {'tasa_rotacion': 0.15, 'tasa_accidentes': 0.07, 'factor_fap': 0.7},
    'construccion': {'tasa_rotacion': 0.20, 'tasa_accidentes': 0.10, 'factor_fap': 0.5},
    'mineria': {'tasa_rotacion': 0.15, 'tasa_accidentes': 0.08, 'factor_fap': 0.7},
    'salud': {'tasa_rotacion': 0.20, 'tasa_accidentes': 0.05, 'factor_fap': 1.2},
    'educacion': {'tasa_rotacion': 0.15, 'tasa_accidentes': 0.03, 'factor_fap': 1.2},
    'administracion_pub': {'tasa_rotacion': 0.12, 'tasa_accidentes': 0.03, 'factor_fap': 1.2},
    'default': {'tasa_rotacion': 0.18, 'tasa_accidentes': 0.05, 'factor_fap': 1.0}
}

# Ponderadores por confianza empírica
PONDERADOR_PRESENTISMO: float = 0.5    # Costo revelado, no evitado directo
PONDERADOR_ROTACION: float = 0.7       # Incertidumbre empírica en contexto chileno
PONDERADOR_ACCIDENTES: float = 0.8     # Confianza alta en datos ISL


# =====================================================
# MODELOS DE DATOS
# =====================================================

@dataclass
class DatosOrganizacion:
    """Datos de la organización para cálculo de ROI."""
    organizacion_id: str
    nombre: str
    rubro: str
    dotacion: int
    masa_salarial_anual: Optional[float] = None
    tasa_siniestralidad: Optional[float] = None
    tasa_rotacion: Optional[float] = None


@dataclass
class ParametrosROI:
    """Parámetros configurables del modelo ROI."""
    prev_ausentismo: float = PREV_AUSENTISMO
    dias_ausentismo: float = DIAS_AUSENTISMO
    prev_presentismo: float = PREV_PRESENTISMO
    dias_presentismo: float = DIAS_PRESENTISMO
    fap_ausentismo: float = FAP_AUSENTISMO
    fap_presentismo: float = FAP_PRESENTISMO
    fap_rotacion: float = FAP_ROTACION
    fap_accidentes: float = FAP_ACCIDENTES
    fap_cotizacion: float = FAP_COTIZACION
    e_min: float = E_MIN
    costo_accidente: float = COSTO_ACCIDENTE
    costo_reemplazo_pct: float = COSTO_REEMPLAZO_PCT
    vdt2_factor: float = VDT2_FACTOR
    ponderador_presentismo: float = PONDERADOR_PRESENTISMO
    ponderador_rotacion: float = PONDERADOR_ROTACION
    ponderador_accidentes: float = PONDERADOR_ACCIDENTES


@dataclass
class ResultadoROI:
    """Resultado del cálculo de ROI."""
    ahorro_cotizacion: float
    ahorro_ausentismo: float
    ahorro_presentismo: float
    ahorro_rotacion: float
    ahorro_accidentes: float
    ahorro_total: float
    costo_voxmi_anual: float
    roi_porcentaje: float
    punto_equilibrio_mensual: float
    componentes_detalle: Dict[str, Any]
    parametros_usados: Dict[str, Any]
    limitaciones: List[str]


# =====================================================
# FUNCIONES AUXILIARES
# =====================================================

def obtener_datos_organizacion(organizacion_id: str) -> Optional[DatosOrganizacion]:
    """
    Obtiene los datos de una organización desde la base de datos.
    
    Args:
        organizacion_id: UUID de la organización
        
    Returns:
        DatosOrganizacion o None si no existe
    """
    conn = _get_connection()
    cursor = conn.cursor()
    
    cursor.execute("""
        SELECT id, razon_social, rubro, dotacion_referencia
        FROM organizacion
        WHERE id = ?
    """, (organizacion_id,))
    
    resultado = cursor.fetchone()
    
    if not resultado:
        conn.close()
        return None
    
    org = DatosOrganizacion(
        organizacion_id=resultado[0],
        nombre=resultado[1],
        rubro=resultado[2],
        dotacion=resultado[3] or 0
    )
    
    # Obtener datos económicos (si existen)
    cursor.execute("""
        SELECT masa_salarial_anual
        FROM datos_economicos_organizacion
        WHERE organizacion_id = ?
        ORDER BY fecha_actualizacion DESC
        LIMIT 1
    """, (organizacion_id,))
    
    econ_resultado = cursor.fetchone()
    if econ_resultado:
        org.masa_salarial_anual = econ_resultado[0]
    
    # Obtener datos de siniestralidad
    cursor.execute("""
        SELECT tasa_siniestralidad
        FROM datos_siniestralidad_empresa
        WHERE organizacion_id = ?
        ORDER BY periodo DESC
        LIMIT 1
    """, (organizacion_id,))
    
    sin_resultado = cursor.fetchone()
    if sin_resultado:
        org.tasa_siniestralidad = sin_resultado[0]
    
    conn.close()
    
    return org


def obtener_ajustes_por_sector(rubro: str) -> Dict[str, float]:
    """
    Obtiene los ajustes de parámetros por sector económico.
    
    Args:
        rubro: Sector económico de la organización
        
    Returns:
        Diccionario con tasa_rotacion, tasa_accidentes, factor_fap
    """
    return AJUSTES_POR_SECTOR.get(rubro, AJUSTES_POR_SECTOR['default'])


def calcular_p_deterioro(organizacion_id: str, rubro: str = None) -> float:
    """
    Calcula la probabilidad de deterioro según el estado CEAL-SM de la organización.
    
    Prioridad:
    1. Si existe aplicación CEAL-SM con estado_riesgo_ct:
       - 'alto' → 0.85
       - 'medio' → 0.45
       - 'bajo' → 0.10
    2. Si no hay CEAL-SM, usa fallback por sector:
       - Rubros críticos → 0.38
       - Rubros global → 0.22
    
    Args:
        organizacion_id: ID de la organización
        rubro: Sector económico (para fallback)
        
    Returns:
        Probabilidad de deterioro (0-1)
    """
    from app.core.db import get_connection
    
    conn = get_connection()
    
    try:
        # Obtener la última aplicación CEAL-SM con estado_riesgo_ct
        cursor = conn.cursor()
        cursor.execute("""
            SELECT estado_riesgo_ct
            FROM ceal_sm_aplicacion
            WHERE organizacion_id = ?
            ORDER BY fecha_aplicacion DESC
            LIMIT 1
        """, (organizacion_id,))
        
        row = cursor.fetchone()
        
        if row and row[0]:
            estado = row[0]
            if estado == 'alto':
                return 0.85
            elif estado == 'medio':
                return 0.45
            elif estado == 'bajo':
                return 0.10
            else:
                # Estado desconocido, usar fallback
                pass
                
    except Exception as e:
        logger.warning(f"Error obteniendo estado CEAL-SM para {organizacion_id}: {e}")
    finally:
        conn.close()
    
    # Fallback: usar probabilidad por sector
    if rubro and rubro in SECTORES_CRITICOS:
        return P_DETERIORO_CRITICO
    return P_DETERIORO_GLOBAL


def calcular_vdt2(salario_mensual: float) -> float:
    """
    Calcula el Valor Día Trabajo (VDT2).
    
    Fórmula: VDT2 = salario_mensual × 1.24 / 22
    
    Args:
        salario_mensual: Salario mensual bruto
        
    Returns:
        Valor día trabajo
    """
    return salario_mensual * VDT2_FACTOR / 22


def calcular_salario_desde_masa_salarial(
    masa_salarial_anual: float, 
    dotacion: int
) -> float:
    """
    Calcula el salario mensual promedio desde la masa salarial anual.
    
    Args:
        masa_salarial_anual: Masa salarial anual total
        dotacion: Número de trabajadores
        
    Returns:
        Salario mensual promedio
    """
    if dotacion <= 0:
        return 0
    return masa_salarial_anual / dotacion / 12


# =====================================================
# FUNCIONES DE CÁLCULO DE COMPONENTES
# =====================================================

def calcular_ahorro_cotizacion(
    masa_salarial_anual: float,
    tasa_siniestralidad: Optional[float],
    rubro: str,
    params: ParametrosROI,
    p_deterioro: float
) -> float:
    """
    Calcula el ahorro potencial en cotización DS 67.
    
    Basado en DS 67 y datos de siniestralidad OAL.
    
    Args:
        masa_salarial_anual: Masa salarial anual
        tasa_siniestralidad: Tasa de siniestralidad de la empresa (opcional)
        rubro: Sector económico
        params: Parámetros del modelo
        p_deterioro: Probabilidad de deterioro
        
    Returns:
        Ahorro anual en cotización (CLP)
    """
    if masa_salarial_anual <= 0:
        return 0
    
    # Si no hay tasa de siniestralidad, usar valor por defecto del sector
    if tasa_siniestralidad is None:
        ajustes = obtener_ajustes_por_sector(rubro)
        # Convertir tasa de accidentes a un proxy de siniestralidad
        tasa_siniestralidad = ajustes.get('tasa_accidentes', 0.05)
    
    # Determinar tasa actual según siniestralidad (simplificado)
    if tasa_siniestralidad > 0.07:
        tasa_actual = TASA_ADICIONAL_ALTA
    elif tasa_siniestralidad > 0.04:
        tasa_actual = (TASA_ADICIONAL_ALTA + TASA_ADICIONAL_BAJA) / 2
    else:
        tasa_actual = TASA_ADICIONAL_BAJA
    
    # Tasa proyectada después de intervención (reducción del 30%)
    tasa_proyectada = tasa_actual * (1 - REDUCCION_COTIZACION_PCT)
    
    # Ahorro bruto
    ahorro_bruto = masa_salarial_anual * (tasa_actual - tasa_proyectada)
    
    # Aplicar fracción atribuible y efectividad
    ahorro = ahorro_bruto * params.fap_cotizacion * params.e_min * p_deterioro
    
    return max(0, ahorro)


def calcular_ahorro_ausentismo(
    dotacion: int,
    salario_mensual: float,
    rubro: str,
    params: ParametrosROI,
    p_deterioro: float
) -> float:
    """
    Calcula el ahorro potencial en ausentismo.
    
    Basado en Alvarado et al. 2023.
    
    Args:
        dotacion: Número de trabajadores
        salario_mensual: Salario mensual promedio
        rubro: Sector económico
        params: Parámetros del modelo
        p_deterioro: Probabilidad de deterioro
        
    Returns:
        Ahorro anual en ausentismo (CLP)
    """
    if dotacion <= 0 or salario_mensual <= 0:
        return 0
    
    vdt2 = calcular_vdt2(salario_mensual)
    
    # Costo anual del ausentismo en la empresa
    costo_anual = (
        dotacion *
        params.prev_ausentismo *
        params.dias_ausentismo *
        vdt2 *
        12  # meses
    )
    
    # Aplicar fracción atribuible, efectividad y probabilidad de deterioro
    ahorro = (
        costo_anual *
        params.fap_ausentismo *
        params.e_min *
        p_deterioro
    )
    
    return max(0, ahorro)


def calcular_ahorro_presentismo(
    dotacion: int,
    salario_mensual: float,
    rubro: str,
    params: ParametrosROI,
    p_deterioro: float
) -> float:
    """
    Calcula el valor de información del presentismo.
    
    Basado en Alvarado et al. 2023.
    NOTA: Este es un costo revelado, no evitado directo.
    
    Args:
        dotacion: Número de trabajadores
        salario_mensual: Salario mensual promedio
        rubro: Sector económico
        params: Parámetros del modelo
        p_deterioro: Probabilidad de deterioro
        
    Returns:
        Valor anual del presentismo (CLP)
    """
    if dotacion <= 0 or salario_mensual <= 0:
        return 0
    
    vdt2 = calcular_vdt2(salario_mensual)
    
    # Pérdida de productividad por presentismo (30% de productividad perdida)
    productividad_perdida = 0.30
    
    # Costo anual del presentismo en la empresa
    costo_anual = (
        dotacion *
        params.prev_presentismo *
        params.dias_presentismo *
        vdt2 *
        productividad_perdida *
        12  # meses
    )
    
    # Aplicar fracción atribuible, efectividad y ponderador
    ahorro = (
        costo_anual *
        params.fap_presentismo *
        params.e_min *
        p_deterioro *
        params.ponderador_presentismo
    )
    
    return max(0, ahorro)


def calcular_ahorro_rotacion(
    dotacion: int,
    salario_mensual: float,
    rubro: str,
    params: ParametrosROI,
    p_deterioro: float
) -> float:
    """
    Calcula el ahorro potencial en rotación de personal.
    
    Basado en SHRM y literatura internacional.
    
    Args:
        dotacion: Número de trabajadores
        salario_mensual: Salario mensual promedio
        rubro: Sector económico
        params: Parámetros del modelo
        p_deterioro: Probabilidad de deterioro
        
    Returns:
        Ahorro anual en rotación (CLP)
    """
    if dotacion <= 0 or salario_mensual <= 0:
        return 0
    
    ajustes = obtener_ajustes_por_sector(rubro)
    tasa_rotacion = ajustes.get('tasa_rotacion', TASA_ROTACION_DEFAULT)
    
    salario_anual = salario_mensual * 12
    
    # Costo anual de rotación
    costo_anual = (
        dotacion *
        tasa_rotacion *
        salario_anual *
        params.costo_reemplazo_pct
    )
    
    # Aplicar fracción atribuible, efectividad y ponderador
    ahorro = (
        costo_anual *
        params.fap_rotacion *
        params.e_min *
        p_deterioro *
        params.ponderador_rotacion
    )
    
    return max(0, ahorro)


def calcular_ahorro_accidentes(
    dotacion: int,
    salario_mensual: float,
    rubro: str,
    params: ParametrosROI,
    p_deterioro: float
) -> float:
    """
    Calcula el ahorro potencial en accidentes del trabajo.
    
    Basado en ISL y WHO/ILO 2021.
    
    Args:
        dotacion: Número de trabajadores
        salario_mensual: Salario mensual promedio
        rubro: Sector económico
        params: Parámetros del modelo
        p_deterioro: Probabilidad de deterioro
        
    Returns:
        Ahorro anual en accidentes (CLP)
    """
    if dotacion <= 0 or salario_mensual <= 0:
        return 0
    
    ajustes = obtener_ajustes_por_sector(rubro)
    tasa_accidentes = ajustes.get('tasa_accidentes', TASA_ACCIDENTES_DEFAULT)
    
    # Costo anual de accidentes
    costo_anual = dotacion * tasa_accidentes * params.costo_accidente
    
    # Aplicar fracción atribuible, efectividad y ponderador
    ahorro = (
        costo_anual *
        params.fap_accidentes *
        params.e_min *
        p_deterioro *
        params.ponderador_accidentes
    )
    
    return max(0, ahorro)


# =====================================================
# FUNCIÓN PRINCIPAL
# =====================================================

def calcular_roi(
    organizacion_id: str,
    costo_voxmi_mensual: float,
    params: Optional[ParametrosROI] = None
) -> ResultadoROI:
    """
    Calcula el ROI completo para una organización.
    
    Args:
        organizacion_id: UUID de la organización
        costo_voxmi_mensual: Costo mensual de VoxMi (CLP)
        params: Parámetros personalizados (opcional)
        
    Returns:
        ResultadoROI con todos los componentes calculados
    """
    # Usar parámetros por defecto si no se proporcionan
    if params is None:
        params = ParametrosROI()
    
    # Obtener datos de la organización
    org = obtener_datos_organizacion(organizacion_id)
    if not org:
        raise ValueError(f"Organización no encontrada: {organizacion_id}")
    
    if org.dotacion <= 0:
        raise ValueError(f"Dotación no válida para organización {organizacion_id}")
    
    # Calcular salario mensual
    if org.masa_salarial_anual and org.masa_salarial_anual > 0:
        salario_mensual = calcular_salario_desde_masa_salarial(
            org.masa_salarial_anual, org.dotacion
        )
    else:
        # Salario por defecto (estimación conservadora)
        salario_mensual = 500_000
    
   # Calcular probabilidad de deterioro según sector
    p_deterioro = calcular_p_deterioro(org.id, org.rubro)
    
    # Calcular cada componente
    ahorro_cotizacion = calcular_ahorro_cotizacion(
        org.masa_salarial_anual or 0,
        org.tasa_siniestralidad,
        org.rubro,
        params,
        p_deterioro
    )
    
    ahorro_ausentismo = calcular_ahorro_ausentismo(
        org.dotacion,
        salario_mensual,
        org.rubro,
        params,
        p_deterioro
    )
    
    ahorro_presentismo = calcular_ahorro_presentismo(
        org.dotacion,
        salario_mensual,
        org.rubro,
        params,
        p_deterioro
    )
    
    ahorro_rotacion = calcular_ahorro_rotacion(
        org.dotacion,
        salario_mensual,
        org.rubro,
        params,
        p_deterioro
    )
    
    ahorro_accidentes = calcular_ahorro_accidentes(
        org.dotacion,
        salario_mensual,
        org.rubro,
        params,
        p_deterioro
    )
    
    # Sumar componentes
    ahorro_total = (
        ahorro_cotizacion +
        ahorro_ausentismo +
        ahorro_presentismo +
        ahorro_rotacion +
        ahorro_accidentes
    )
    
    # Costo anual de VoxMi
    costo_voxmi_anual = costo_voxmi_mensual * 12
    
    # Calcular ROI
    if costo_voxmi_anual > 0:
        roi_porcentaje = ((ahorro_total - costo_voxmi_anual) / costo_voxmi_anual) * 100
    else:
        roi_porcentaje = 0
    
    # Punto de equilibrio (precio mensual que haría ROI = 0)
    punto_equilibrio_mensual = ahorro_total / 12
    
    # Lista de limitaciones del modelo
    limitaciones = [
        "El cálculo no incluye costos de Categoría 2 (knowledge drain, capital social, contagio)",
        "La fracción atribuible (FAP) se basa en literatura internacional y estudios chilenos limitados",
        "El presentismo se incluye como costo revelado con ponderador 0.5",
        "La rotación y accidentes tienen ponderadores por incertidumbre empírica",
        "Los valores son estimaciones conservadoras; el ahorro real puede ser mayor"
    ]
    
    # Detalle de componentes
    componentes_detalle = {
        'ahorro_cotizacion': {
            'valor': ahorro_cotizacion,
            'descripcion': 'Ahorro en cotización DS 67',
            'ponderador': 1.0
        },
        'ahorro_ausentismo': {
            'valor': ahorro_ausentismo,
            'descripcion': 'Ahorro en ausentismo laboral',
            'ponderador': 1.0
        },
        'ahorro_presentismo': {
            'valor': ahorro_presentismo,
            'descripcion': 'Valor de información (costo revelado)',
            'ponderador': params.ponderador_presentismo
        },
        'ahorro_rotacion': {
            'valor': ahorro_rotacion,
            'descripcion': 'Ahorro en rotación de personal',
            'ponderador': params.ponderador_rotacion
        },
        'ahorro_accidentes': {
            'valor': ahorro_accidentes,
            'descripcion': 'Ahorro en accidentes del trabajo',
            'ponderador': params.ponderador_accidentes
        }
    }
    
    # Parámetros usados
    parametros_usados = {
        'prev_ausentismo': params.prev_ausentismo,
        'dias_ausentismo': params.dias_ausentismo,
        'prev_presentismo': params.prev_presentismo,
        'dias_presentismo': params.dias_presentismo,
        'fap_ausentismo': params.fap_ausentismo,
        'fap_presentismo': params.fap_presentismo,
        'fap_rotacion': params.fap_rotacion,
        'fap_accidentes': params.fap_accidentes,
        'fap_cotizacion': params.fap_cotizacion,
        'e_min': params.e_min,
        'p_deterioro': p_deterioro,
        'sector': org.rubro,
        'dotacion': org.dotacion,
        'salario_mensual': round(salario_mensual, 0)
    }
    
    return ResultadoROI(
        ahorro_cotizacion=round(ahorro_cotizacion, 0),
        ahorro_ausentismo=round(ahorro_ausentismo, 0),
        ahorro_presentismo=round(ahorro_presentismo, 0),
        ahorro_rotacion=round(ahorro_rotacion, 0),
        ahorro_accidentes=round(ahorro_accidentes, 0),
        ahorro_total=round(ahorro_total, 0),
        costo_voxmi_anual=round(costo_voxmi_anual, 0),
        roi_porcentaje=round(roi_porcentaje, 1),
        punto_equilibrio_mensual=round(punto_equilibrio_mensual, 0),
        componentes_detalle=componentes_detalle,
        parametros_usados=parametros_usados,
        limitaciones=limitaciones
    )


def generar_reporte_roi(resultado: ResultadoROI) -> Dict[str, Any]:
    """
    Genera un reporte estructurado del ROI para presentación.
    
    Args:
        resultado: ResultadoROI del cálculo
        
    Returns:
        Diccionario con reporte formateado
    """
    return {
        'resumen': {
            'ahorro_total_anual': resultado.ahorro_total,
            'costo_voxmi_anual': resultado.costo_voxmi_anual,
            'roi_porcentaje': resultado.roi_porcentaje,
            'punto_equilibrio_mensual': resultado.punto_equilibrio_mensual
        },
        'desglose': resultado.componentes_detalle,
        'parametros': resultado.parametros_usados,
        'limitaciones': resultado.limitaciones,
        'interpretacion': (
            f"El ROI es {resultado.roi_porcentaje:.1f}%. "
            f"Para un costo mensual de ${resultado.costo_voxmi_anual/12:,.0f} CLP, "
            f"el ahorro anual estimado es de ${resultado.ahorro_total:,.0f} CLP. "
            f"El punto de equilibrio es de ${resultado.punto_equilibrio_mensual:,.0f} CLP/mes."
        )
    }


# =====================================================
# FUNCIÓN DE CONVENIENCIA
# =====================================================

def calcular_roi_rapido(
    organizacion_id: str,
    costo_voxmi_mensual: float = 600_000
) -> Dict[str, Any]:
    """
    Calcula el ROI rápidamente con parámetros por defecto.
    
    Args:
        organizacion_id: UUID de la organización
        costo_voxmi_mensual: Costo mensual de VoxMi (default: $600.000)
        
    Returns:
        Diccionario con reporte formateado
    """
    try:
        resultado = calcular_roi(organizacion_id, costo_voxmi_mensual)
        return generar_reporte_roi(resultado)
    except Exception as e:
        logger.error(f"Error calculando ROI: {e}")
        return {
            'error': str(e),
            'resumen': None
        }