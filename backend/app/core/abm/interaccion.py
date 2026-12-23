"""
Mecanismos de Interacción entre Agentes - VoxMi ABM v2.0

Este módulo implementa los mecanismos de interacción social entre agentes
dentro del mismo centro de costo, basados en la calibración ICC de CEAL-SM 2023.

Mecanismos implementados:
- B: Contagio Emocional (EM) - κ_EM = 0.15
- H: Modificador CT → EM - λ_CT = 0.30
- A: Redistribución de Carga (CT) - κ_CT = 0.03
- F: Contagio de Confianza (CJ) - κ_CJ = 0.03  ← NUEVO

Fuentes:
- Bakker et al. 2005 (contagio emocional, r=0.21)
- JD-R Model (Demerouti et al. 2001, λ_CT=0.30)
- Karasek 1979 (redistribución de carga)
- Mayer et al. 1995 (confianza organizacional)
- ICC CEAL-SM 2023 (validación empírica)

Fecha: 28 de Junio 2026
Versión: 2.0
"""
import numpy as np
from typing import List, Dict, Tuple, Optional
from dataclasses import dataclass


# ============================================================
# COEFICIENTES CALIBRADOS (desde ICC CEAL-SM + Literatura)
# ============================================================

@dataclass
class CoeficientesInteraccion:
    """Coeficientes de interacción calibrados"""
    kappa_em: float = 0.15      # Contagio Emocional (Bakker 2005 + ICC CEAL-SM)
    lambda_ct: float = 0.30     # Modificador CT → EM (JD-R Model)
    kappa_ct: float = 0.03      # Redistribución de Carga (Karasek 1979)
    kappa_cj: float = 0.03      # Contagio de Confianza (Mayer 1995 + ICC CEAL-SM)
    alpha_ql: float = 0.01      # Modulación por Liderazgo (no activo)


# ============================================================
# FUNCIÓN DE PROXIMIDAD
# ============================================================

def calcular_proximidad(perfil_i: str, perfil_j: str) -> float:
    """
    Calcula la proximidad entre dos agentes según su perfil/cargo.
    
    Args:
        perfil_i: Perfil del agente i (ej: 'oficina', 'jefatura')
        perfil_j: Perfil del agente j
    
    Returns:
        Factor de proximidad (0-1)
    """
    # Mapeo de perfiles a categorías de proximidad
    perfiles_jefatura = ['jefatura', 'gerente', 'supervisor', 'coordinador']
    perfiles_operativos = ['oficina', 'terreno', 'callcenter', 'bodega', 'operativo']
    
    es_jefatura_i = perfil_i in perfiles_jefatura
    es_jefatura_j = perfil_j in perfiles_jefatura
    
    # Mismo cargo exacto
    if perfil_i == perfil_j:
        return 1.0
    
    # Ambos son jefaturas (distinto tipo)
    if es_jefatura_i and es_jefatura_j:
        return 0.6
    
    # Jefatura → equipo (influencia descendente)
    if es_jefatura_i and not es_jefatura_j:
        return 0.8
    
    # Equipo → jefatura (influencia ascendente, menor)
    if not es_jefatura_i and es_jefatura_j:
        return 0.4
    
    # Distintos perfiles operativos
    return 0.3


# ============================================================
# MECANISMO B - CONTAGIO EMOCIONAL (EM)
# ============================================================

def calcular_contagio_emocional(
    agente_j: any,
    agentes_cc: List[any],
    kappa_em: float,
    coeficientes: CoeficientesInteraccion
) -> float:
    """
    Calcula el delta de EM para un agente debido al contagio emocional.
    
    Fórmula:
    δ_EM_j = Σ_i [κ_EM × max(0, EM_i - EM_j) × proximidad_ij]
    
    Args:
        agente_j: Agente destino
        agentes_cc: Lista de agentes del mismo centro de costo
        kappa_em: Coeficiente de contagio emocional
        coeficientes: Coeficientes de interacción (para λ_CT)
    
    Returns:
        Delta de EM a aplicar al agente j
    """
    em_j = agente_j.dims_reales.get('EM', 2.0) if agente_j.dims_reales else 2.0
    perfil_j = agente_j.perfil
    
    delta_em = 0.0
    
    for agente_i in agentes_cc:
        if agente_i.id == agente_j.id:
            continue
        
        # Obtener EM del agente i
        em_i = agente_i.dims_reales.get('EM', 2.0) if agente_i.dims_reales else 2.0
        
        # Solo si i tiene mayor EM que j
        if em_i <= em_j:
            continue
        
        # Calcular proximidad
        proximidad = calcular_proximidad(perfil_j, agente_i.perfil)
        
        # Aplicar κ_EM_efectivo (incluye modificador λ_CT)
        # κ_EM_efectivo = κ_EM × (1 + λ_CT × CT_CC_norm)
        # CT_CC_norm se calcula en el engine principal
        # Aquí usamos κ_EM directamente, la modulación se aplica en el engine
        
        delta_em += kappa_em * (em_i - em_j) * proximidad
    
    return delta_em


# ============================================================
# MECANISMO A - REDISTRIBUCIÓN DE CARGA (CT)
# ============================================================

def calcular_redistribucion_carga(
    agente_j: any,
    agentes_cc: List[any],
    kappa_ct: float
) -> float:
    """
    Calcula el delta de CT para un agente debido a redistribución de carga.
    
    Fórmula:
    Capacidad_ef_i = 1 - IRC_i^1.5
    Carga_redistribuida = Σ(carga_base_i × (1 - cap_ef_i)) / N_activos
    δ_CT_j = κ_CT × carga_redistribuida × (1 - η_j)
    
    Args:
        agente_j: Agente destino
        agentes_cc: Lista de agentes del mismo centro de costo
        kappa_ct: Coeficiente de redistribución de carga
    
    Returns:
        Delta de CT a aplicar al agente j
    """
    # Calcular carga total redistribuible en el CC
    carga_total_redistribuible = 0.0
    n_activos = len(agentes_cc)
    
    for agente_i in agentes_cc:
        # Capacidad efectiva: agentes con IRC alto tienen menos capacidad
        irc_i = agente_i.irc if hasattr(agente_i, 'irc') else 0.0
        capacidad_ef_i = 1 - (irc_i ** 1.5)
        
        # Carga base del agente
        carga_base_i = agente_i.carga_base if hasattr(agente_i, 'carga_base') else 0.5
        
        # Carga que el agente no puede absorber
        carga_redistribuible_i = carga_base_i * (1 - capacidad_ef_i)
        carga_total_redistribuible += carga_redistribuible_i
    
    if n_activos == 0 or carga_total_redistribuible == 0:
        return 0.0
    
    # Carga redistribuida promedio
    carga_redistribuida = carga_total_redistribuible / n_activos
    
    # Aplicar al agente j
    eta_j = agente_j.eta if hasattr(agente_j, 'eta') else 0.0
    delta_ct = kappa_ct * carga_redistribuida * (1 - eta_j)
    
    return delta_ct


# ============================================================
# MECANISMO F - CONTAGIO DE CONFIANZA (CJ)
# ============================================================

def calcular_contagio_confianza(
    agente_j: any,
    agentes_cc: List[any],
    kappa_cj: float
) -> float:
    """
    Calcula el delta de CJ para un agente por contagio de confianza.
    
    CJ es una dimensión PROTECTORA (mayor score = menor riesgo).
    El mecanismo modela cómo la confianza del agente se ajusta
    hacia el promedio del centro de costo.
    
    Fórmula:
    δ_CJ_j = -κ_CJ × max(0, CJ_j - CJ_promedio_CC) × Factor_modulador
    
    Args:
        agente_j: Agente destino
        agentes_cc: Lista de agentes del mismo centro de costo
        kappa_cj: Coeficiente de contagio de confianza
    
    Returns:
        Delta de CJ a aplicar al agente j (normalmente negativo)
    """
    # Obtener CJ del agente j
    cj_j = agente_j.dims_reales.get('CJ', 2.5) if agente_j.dims_reales else 2.5
    
    # Calcular promedio de CJ en el CC
    cj_values = []
    for a in agentes_cc:
        if a.dims_reales and 'CJ' in a.dims_reales:
            cj_values.append(a.dims_reales['CJ'])
    
    if not cj_values:
        return 0.0
    
    cj_promedio = sum(cj_values) / len(cj_values)
    
    # Solo afecta si el agente tiene MÁS confianza que el promedio
    if cj_j <= cj_promedio:
        return 0.0
    
    # Deterioro: la confianza del agente baja hacia el promedio
    # Es asimétrico: no mejora automáticamente
    delta_cj = -kappa_cj * (cj_j - cj_promedio)
    
    return delta_cj


# ============================================================
# MECANISMO H - MODIFICADOR CT → EM
# ============================================================

def calcular_kappa_em_efectivo(
    ct_cc_norm: float,
    kappa_em_base: float,
    lambda_ct: float
) -> float:
    """
    Calcula κ_EM_efectivo incluyendo el modificador por carga de trabajo.
    
    Fórmula:
    κ_EM_efectivo = κ_EM × (1 + λ_CT × CT_CC_norm)
    
    Args:
        ct_cc_norm: Carga promedio del CC normalizada (0-1)
        kappa_em_base: κ_EM base (0.15)
        lambda_ct: Coeficiente modificador (0.30)
    
    Returns:
        κ_EM_efectivo
    """
    return kappa_em_base * (1 + lambda_ct * min(1.0, max(0.0, ct_cc_norm)))


# ============================================================
# FUNCIÓN PRINCIPAL - CALCULAR DELTAS DE INTERACCIÓN
# ============================================================

def calcular_deltas_interaccion(
    agentes_cc: List[any],
    coeficientes: CoeficientesInteraccion,
    ct_cc_norm: float = 0.5
) -> Dict[str, Dict[str, float]]:
    """
    Calcula los deltas de interacción para todos los agentes del CC.
    
    Args:
        agentes_cc: Lista de agentes del centro de costo
        coeficientes: Coeficientes de interacción
        ct_cc_norm: Carga promedio del CC normalizada (0-1)
    
    Returns:
        Diccionario {agente_id: {'CT': delta, 'EM': delta, 'CJ': delta, 'VU': delta}}
    """
    if not agentes_cc:
        return {}
    
    # Calcular κ_EM_efectivo
    kappa_em_efectivo = calcular_kappa_em_efectivo(
        ct_cc_norm,
        coeficientes.kappa_em,
        coeficientes.lambda_ct
    )
    
    deltas = {}
    
    for agente_j in agentes_cc:
        agente_id = agente_j.id
        
        # Mecanismo B: Contagio EM
        delta_em = calcular_contagio_emocional(
            agente_j,
            agentes_cc,
            kappa_em_efectivo,
            coeficientes
        )
        
        # Mecanismo A: Redistribución CT
        delta_ct = calcular_redistribucion_carga(
            agente_j,
            agentes_cc,
            coeficientes.kappa_ct
        )
        
        # ============================================================
        # Mecanismo F: Contagio de Confianza (CJ)
        # ============================================================
        delta_cj = calcular_contagio_confianza(
            agente_j,
            agentes_cc,
            coeficientes.kappa_cj
        )
        # ============================================================
        
        deltas[agente_id] = {
            'CT': delta_ct,
            'EM': delta_em,
            'VU': 0.0,  # κ_VU es muy bajo (0.02), no implementado
            'CJ': delta_cj  # <-- NUEVO
        }
    
    return deltas


# ============================================================
# APLICAR DELTAS A AGENTES
# ============================================================

def aplicar_deltas(
    agentes_cc: List[any],
    deltas: Dict[str, Dict[str, float]]
) -> None:
    """
    Aplica los deltas de interacción a las dimensiones de los agentes.
    
    Args:
        agentes_cc: Lista de agentes del centro de costo
        deltas: Diccionario con los deltas calculados
    """
    for agente in agentes_cc:
        if agente.id not in deltas:
            continue
        
        delta = deltas[agente.id]
        
        if agente.dims_reales is None:
            agente.dims_reales = {}
        
        # Aplicar delta a CT
        if 'CT' in delta and delta['CT'] != 0:
            valor_actual = agente.dims_reales.get('CT', 0.0)
            nuevo_valor = valor_actual + delta['CT']
            agente.dims_reales['CT'] = max(0.0, min(4.0, nuevo_valor))
        
        # Aplicar delta a EM
        if 'EM' in delta and delta['EM'] != 0:
            valor_actual = agente.dims_reales.get('EM', 0.0)
            nuevo_valor = valor_actual + delta['EM']
            agente.dims_reales['EM'] = max(0.0, min(4.0, nuevo_valor))
        
        # Aplicar delta a VU
        if 'VU' in delta and delta['VU'] != 0:
            valor_actual = agente.dims_reales.get('VU', 0.0)
            nuevo_valor = valor_actual + delta['VU']
            agente.dims_reales['VU'] = max(0.0, min(4.0, nuevo_valor))
        
        # ============================================================
        # Aplicar delta a CJ (dimensión protectora)
        # ============================================================
        if 'CJ' in delta and delta['CJ'] != 0:
            valor_actual = agente.dims_reales.get('CJ', 0.0)
            nuevo_valor = valor_actual + delta['CJ']
            agente.dims_reales['CJ'] = max(0.0, min(4.0, nuevo_valor))
        # ============================================================


# ============================================================
# FUNCIÓN DE INTERFAZ PARA EL ENGINE
# ============================================================

def procesar_interacciones_cc(
    agentes_cc: List[any],
    coeficientes: Optional[CoeficientesInteraccion] = None,
    ct_cc_norm: float = 0.5
) -> None:
    """
    Procesa todas las interacciones dentro de un centro de costo.
    
    Esta es la función principal que debe llamarse desde el engine
    en cada tick, después de actualizar las dimensiones.
    
    Args:
        agentes_cc: Lista de agentes del centro de costo
        coeficientes: Coeficientes de interacción (usa defaults si None)
        ct_cc_norm: Carga promedio del CC normalizada
    """
    if len(agentes_cc) < 2:
        return
    
    if coeficientes is None:
        coeficientes = CoeficientesInteraccion()
    
    # Calcular deltas
    deltas = calcular_deltas_interaccion(
        agentes_cc,
        coeficientes,
        ct_cc_norm
    )
    
    # Aplicar deltas
    aplicar_deltas(agentes_cc, deltas)