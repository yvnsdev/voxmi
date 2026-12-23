# backend/app/core/abm/preprocesamiento.py
"""
PreprocesadorVOXMi - Capa de inicialización organizacional (v2 - Rápida)

Este módulo implementa el PreprocesadorVOXMi descrito en la
Memoria Técnica TRL3 v6.0, Capítulo 5.

**REDISEÑO v2**: Calibración de α₀ por fórmula directa (sin simulación ABM)
- Tiempo de ejecución: segundos (no horas)
- Sigue la MT: α₀ = logit(p_base) - Z_base
- Z_base calculado con valores promedio del sector

Responsabilidades:
- Calcular p_base combinando datos propios y proxy sectorial (MT 5.1)
- Determinar nivel de confiabilidad según persona-meses (MT 5.1)
- Calibrar α₀ por fórmula directa (MT 5.3)
- Persistir calibración en tabla 'calibracion'
"""
import os 
import sqlite3
import uuid
import numpy as np
from datetime import datetime
from typing import Optional, Dict, Any, List, Tuple

# =====================================================
# CONSTANTES (MT Capítulos 4.2, 5.3)
# =====================================================

# Límites para p_base (valores razonables)
P_BASE_MIN = 0.001
P_BASE_MAX = 0.050

# Umbrales de persona-meses para niveles de confiabilidad (MT 5.1)
UMBRALES_CONFIABILIDAD = [
    (2000, 'ALTA', 0.15),
    (1000, 'MEDIA', 0.40),
    (500, 'BAJA', 0.60),
    (0, 'MINIMA', 0.80),
]

# Parámetros para Z_base (MT Capítulo 6)
Z_BETA1 = 1.2
Z_BETA2 = 1.6
Z_BETA3 = 1.0
GAMMA_C = 0.12
GAMMA_A = 0.20
LAMBDA_IGR = 0.65
ALPHA = 0.08

# =====================================================
# CONEXIÓN A BASE DE DATOS
# =====================================================

DB_PATH = os.getenv("VOXMI_DB_PATH", "voxmi.db")

def set_db_path(path: str) -> None:
    global DB_PATH
    DB_PATH = path

from app.core.db import get_connection

def _get_connection() -> sqlite3.Connection:
    return get_connection()


# =====================================================
# FUNCIONES DE CONSULTA A TABLAS DE REFERENCIA (MT 4.4, 7.1)
# =====================================================

def obtener_proxy_sectorial(sector_id: str, año: int = 2022) -> Dict[str, Any]:
    """Obtiene el proxy sectorial para p_base (MT Capítulo 4.4)."""
    conn = _get_connection()
    cursor = conn.cursor()
    
    cursor.execute("""
        SELECT p_base_mensual, multiplicidad, confianza, fuente
        FROM referencia_proxy_sectorial
        WHERE sector_id = ? AND año = ?
    """, (sector_id, año))
    
    resultado = cursor.fetchone()
    conn.close()
    
    if resultado:
        return {
            'p_base_mensual': resultado[0],
            'multiplicidad': resultado[1],
            'confianza': resultado[2],
            'fuente': resultado[3]
        }
    else:
        return {
            'p_base_mensual': 0.010000,
            'multiplicidad': 2.0,
            'confianza': 'baja',
            'fuente': 'default_suseso_2024'
        }


def obtener_distribucion_perfiles(sector_id: str) -> List[Dict[str, Any]]:
    """Obtiene la distribución de perfiles típicos para un sector (MT Capítulo 7.1)."""
    conn = _get_connection()
    cursor = conn.cursor()
    
    cursor.execute("""
        SELECT perfil_id, porcentaje, carga_base_default
        FROM referencia_distribucion_perfiles
        WHERE sector_id = ? OR sector_id = 'default'
        ORDER BY sector_id = ? DESC, porcentaje DESC
    """, (sector_id, sector_id))
    
    resultados = cursor.fetchall()
    conn.close()
    
    if resultados:
        return [
            {
                'perfil_id': r[0],
                'porcentaje': r[1],
                'carga_base_default': r[2]
            }
            for r in resultados
        ]
    
    return [
        {'perfil_id': 'oficina', 'porcentaje': 50, 'carga_base_default': 0.45},
        {'perfil_id': 'terreno', 'porcentaje': 50, 'carga_base_default': 0.70}
    ]


def obtener_valores_perfil(perfil_id: str) -> Dict[str, float]:
    """Obtiene los valores base de un perfil (MT Capítulo 7.1)."""
    conn = _get_connection()
    cursor = conn.cursor()
    
    cursor.execute("""
        SELECT ct, em, dp, rc, cr, ql, cm, it, tv, cj, vu, va
        FROM referencia_perfil
        WHERE id = ?
    """, (perfil_id,))
    
    resultado = cursor.fetchone()
    conn.close()
    
    if resultado:
        return {
            'ct': resultado[0], 'em': resultado[1], 'dp': resultado[2],
            'rc': resultado[3], 'cr': resultado[4], 'ql': resultado[5],
            'cm': resultado[6], 'it': resultado[7], 'tv': resultado[8],
            'cj': resultado[9], 'vu': resultado[10], 'va': resultado[11]
        }
    else:
        return {
            'ct': 2.10, 'em': 2.20, 'dp': 2.50, 'rc': 2.80, 'cr': 2.00,
            'ql': 2.60, 'cm': 2.70, 'it': 2.30, 'tv': 2.50, 'cj': 2.70,
            'vu': 2.10, 'va': 1.20
        }


# =====================================================
# FUNCIONES DE CÁLCULO (MT Capítulo 5.1)
# =====================================================

def obtener_nivel_confiabilidad(persona_meses: int) -> Tuple[str, float]:
    """Determina nivel de confiabilidad según persona-meses (MT Capítulo 5.1)."""
    for umbral, nivel, w in UMBRALES_CONFIABILIDAD:
        if persona_meses >= umbral:
            return nivel, w
    return 'MINIMA', 0.80


def normalizar_carga(dims: Dict[str, float]) -> Dict[str, float]:
    """Normaliza dimensiones de escala [1,4] a carga [0,1]."""
    return {d: (v - 1.0) / 3.0 for d, v in dims.items()}


def producto_peso_carga(pesos: Dict[str, float], carga: Dict[str, float]) -> float:
    """Calcula el producto punto entre pesos y carga."""
    return sum(pesos.get(d, 0.0) * c for d, c in carga.items())


def calcular_estado_estacionario(
    dims_promedio: Dict[str, float]
) -> Dict[str, float]:
    """
    Calcula IRC, IRA, IGR en estado estacionario sin simulaciones.
    
    Basado en MT Capítulo 6:
        IRC = α * (Wc · C) / γc
        IRA = α * (Wa · C) / γa
        IGR = λ * IRC + (1-λ) * IRA
    """
    from app.core.abm.voxmi_ml_abm import Wc, Wa
    
    carga = normalizar_carga(dims_promedio)
    
    wc_c = producto_peso_carga(Wc, carga)
    wa_c = producto_peso_carga(Wa, carga)
    
    irc = ALPHA * wc_c / GAMMA_C
    ira = ALPHA * wa_c / GAMMA_A
    igr = LAMBDA_IGR * irc + (1 - LAMBDA_IGR) * ira
    
    return {
        'irc': min(irc, 1.0),
        'ira': min(ira, 1.0),
        'igr': min(igr, 1.0)
    }


def calcular_z_base(dims_promedio: Dict[str, float]) -> float:
    """
    Calcula Z_base en condiciones basales (MT Capítulo 6.5).
    
    Z = β₁·IGR + β₂·IRC + β₃·IRA
    """
    estado = calcular_estado_estacionario(dims_promedio)
    
    z = (
        Z_BETA1 * estado['igr'] +
        Z_BETA2 * estado['irc'] +
        Z_BETA3 * estado['ira']
    )
    
    return z


def calcular_alpha0_directo(
    p_base: float,
    dims_promedio: Dict[str, float]
) -> float:
    """
    Calcula α₀ directamente sin simulaciones (MT Capítulo 5.3).
    
    Fórmula: α₀ = logit(p_base) - Z_base
    """
    # Calcular Z_base
    z_base = calcular_z_base(dims_promedio)
    
    # Calcular logit(p_base)
    logit_p = np.log(p_base / (1 - p_base)) if 0 < p_base < 1 else 0.0
    
    # α₀
    alpha0 = logit_p - z_base
    
    return round(alpha0, 6)


def calcular_dims_promedio_sector(sector_id: str) -> Dict[str, float]:
    """
    Calcula el promedio ponderado de dimensiones para un sector.
    
    Usa la distribución de perfiles del sector y los valores base de cada perfil.
    """
    perfiles = obtener_distribucion_perfiles(sector_id)
    
    dims_acum = {}
    total_porcentaje = 0
    
    for perfil_info in perfiles:
        perfil_id = perfil_info['perfil_id']
        porcentaje = perfil_info['porcentaje']
        valores = obtener_valores_perfil(perfil_id)
        
        for dim, valor in valores.items():
            if dim not in dims_acum:
                dims_acum[dim] = 0.0
            dims_acum[dim] += valor * (porcentaje / 100.0)
        
        total_porcentaje += porcentaje
    
    # Normalizar si no suma 100%
    if total_porcentaje != 100:
        for dim in dims_acum:
            dims_acum[dim] = dims_acum[dim] * (100.0 / total_porcentaje) if total_porcentaje > 0 else 0
    
    return dims_acum


def calcular_p_base(
    organizacion_id: str,
    sector_id: str,
    dotacion: int,
    meses_historia: int = 12,
    usar_siniestralidad: bool = True,
    licencias_sm: Optional[int] = None,
    factores_adicionales: Optional[Dict[str, float]] = None
) -> Dict[str, Any]:
    """
    Calcula p_base (probabilidad basal mensual) según MT Capítulo 5.1.
    
    Fórmula: p_base = (1 - w) · p_obs + w · proxy_sectorial
    """
    persona_meses = dotacion * meses_historia
    
    # Calcular p_obs
    if usar_siniestralidad:
        resultado_p_obs = calcular_p_obs_desde_siniestralidad(
            organizacion_id=organizacion_id,
            sector_id=sector_id,
            dotacion=dotacion,
            meses_historia=meses_historia
        )
        p_obs = resultado_p_obs['p_obs']
        fuente_p_obs = resultado_p_obs['fuente']
    elif licencias_sm is not None:
        p_obs = licencias_sm / persona_meses if persona_meses > 0 else 0.0
        fuente_p_obs = 'licencias_reales'
        resultado_p_obs = {'p_obs': p_obs, 'fuente': fuente_p_obs}
    else:
        raise ValueError(
            "Debe especificar usar_siniestralidad=True o proporcionar licencias_sm"
        )
    
    # Obtener proxy sectorial
    proxy_data = obtener_proxy_sectorial(sector_id)
    proxy = proxy_data['p_base_mensual']
    
    # Obtener nivel de confiabilidad y peso w
    nivel, w = obtener_nivel_confiabilidad(persona_meses)
    
    # Combinación bayesiana (MT 5.1)
    p_base = (1 - w) * p_obs + w * proxy
    
    # Aplicar factores de ajuste
    if factores_adicionales:
        if 'factor_siniestralidad' in factores_adicionales:
            p_base *= factores_adicionales['factor_siniestralidad']
        if 'factor_institucional' in factores_adicionales:
            p_base *= factores_adicionales['factor_institucional']
        if 'factor_regional' in factores_adicionales:
            p_base *= factores_adicionales['factor_regional']
    
    p_base = max(P_BASE_MIN, min(P_BASE_MAX, p_base))
    
    return {
        'p_base': round(p_base, 6),
        'p_obs': round(p_obs, 6),
        'fuente_p_obs': fuente_p_obs,
        'proxy_utilizado': proxy,
        'peso_w': w,
        'nivel_confiabilidad': nivel,
        'persona_meses': persona_meses,
        **resultado_p_obs
    }


# =====================================================
# FUNCIONES DE SINIESTRALIDAD (para OAL)
# =====================================================

def obtener_parametros_siniestralidad(sector_id: str = None) -> Dict[str, float]:
    """Obtiene parámetros β y referencia_p90 para un sector."""
    conn = _get_connection()
    cursor = conn.cursor()
    
    if sector_id:
        cursor.execute("""
            SELECT beta, referencia_p90 FROM parametros_siniestralidad
            WHERE sector_id = ? AND (vigencia_hasta IS NULL OR vigencia_hasta > date('now'))
            ORDER BY vigencia_desde DESC LIMIT 1
        """, (sector_id,))
        resultado = cursor.fetchone()
        
        if resultado:
            conn.close()
            return {'beta': resultado[0], 'referencia_p90': resultado[1]}
    
    cursor.execute("""
        SELECT beta, referencia_p90 FROM parametros_siniestralidad
        WHERE sector_id IS NULL AND (vigencia_hasta IS NULL OR vigencia_hasta > date('now'))
        ORDER BY vigencia_desde DESC LIMIT 1
    """)
    resultado = cursor.fetchone()
    conn.close()
    
    if resultado:
        return {'beta': resultado[0], 'referencia_p90': resultado[1]}
    
    return {'beta': 0.85, 'referencia_p90': 0.05}


def obtener_datos_siniestralidad(organizacion_id: str, meses_historia: int = 12) -> Dict[str, Any]:
    """Obtiene los datos de siniestralidad de una organización."""
    conn = _get_connection()
    cursor = conn.cursor()
    
    cursor.execute("""
        SELECT tasa_siniestralidad, dias_perdidos, n_accidentes, n_ep, n_denuncias
        FROM datos_siniestralidad_empresa
        WHERE organizacion_id = ?
        ORDER BY periodo DESC
        LIMIT 1
    """, (organizacion_id,))
    
    resultado = cursor.fetchone()
    conn.close()
    
    if not resultado:
        raise ValueError(
            f"No hay datos de siniestralidad para la organización {organizacion_id}"
        )
    
    return {
        'tasa_siniestralidad': resultado[0],
        'dias_perdidos': resultado[1] or 0,
        'n_accidentes': resultado[2] or 0,
        'n_ep': resultado[3] or 0,
        'n_denuncias': resultado[4] or 0
    }


def calcular_p_obs_desde_siniestralidad(
    organizacion_id: str,
    sector_id: str,
    dotacion: int,
    meses_historia: int = 12
) -> Dict[str, Any]:
    """Calcula p_obs a partir de la tasa de siniestralidad de la empresa."""
    try:
        datos = obtener_datos_siniestralidad(organizacion_id, meses_historia)
        tasa_observada = datos['tasa_siniestralidad']
    except ValueError:
        tasa_observada = 0.03
        datos = {
            'tasa_siniestralidad': tasa_observada,
            'dias_perdidos': 0,
            'n_accidentes': 0,
            'n_ep': 0,
            'n_denuncias': 0
        }
    
    params = obtener_parametros_siniestralidad(sector_id)
    beta = params['beta']
    ref_p90 = params['referencia_p90']
    
    if ref_p90 > 0:
        tasa_normalizada = min(1.0, tasa_observada / ref_p90)
    else:
        tasa_normalizada = 0.5
    
    p_obs = beta * tasa_normalizada
    p_obs = max(P_BASE_MIN, min(P_BASE_MAX, p_obs))
    
    return {
        'p_obs': round(p_obs, 6),
        'tasa_siniestralidad_observada': tasa_observada,
        'tasa_normalizada': round(tasa_normalizada, 4),
        'beta_utilizado': beta,
        'referencia_p90': ref_p90,
        'fuente': 'siniestralidad_oal',
        'datos_siniestralidad': datos
    }


# =====================================================
# FUNCIONES DE PERSISTENCIA
# =====================================================

def guardar_calibracion(
    organizacion_id: str,
    p_base: float,
    alpha0: float,
    metadata: Dict[str, Any]
) -> str:
    """Guarda los parámetros calibrados en la tabla 'calibracion'."""
    calibracion_id = str(uuid.uuid4())
    ahora = datetime.now().isoformat()
    
    conn = _get_connection()
    cursor = conn.cursor()
    
    cursor.execute("""
        INSERT INTO calibracion (
            id, organizacion_id, fecha_calibracion,
            p_base, alpha0,
            nivel_confiabilidad, peso_w,
            persona_meses, licencias_ajustadas, p_obs,
            proxy_utilizado, fuente_proxy,
            created_at
        ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
    """, (
        calibracion_id, organizacion_id, ahora,
        p_base, alpha0,
        metadata.get('nivel_confiabilidad'), metadata.get('peso_w'),
        metadata.get('persona_meses'), metadata.get('licencias_ajustadas'),
        metadata.get('p_obs'), metadata.get('proxy_utilizado'),
        metadata.get('fuente_proxy'), ahora
    ))
    
    conn.commit()
    conn.close()
    
    return calibracion_id


def obtener_organizacion(organizacion_id: str) -> Optional[Dict[str, Any]]:
    """Obtiene los datos de una organización por su ID."""
    conn = _get_connection()
    cursor = conn.cursor()
    
    cursor.execute("""
        SELECT id, rut, razon_social, rubro, dotacion_referencia
        FROM organizacion
        WHERE id = ?
    """, (organizacion_id,))
    
    resultado = cursor.fetchone()
    conn.close()
    
    if resultado:
        return {
            'id': resultado[0],
            'rut': resultado[1],
            'razon_social': resultado[2],
            'rubro': resultado[3],
            'dotacion_referencia': resultado[4]
        }
    return None


# =====================================================
# FUNCIÓN PRINCIPAL DEL PREPROCESADOR (MT Capítulo 5)
# =====================================================

def procesar_organizacion(
    organizacion_id: str,
    dotacion: int,
    meses_historia: int = 12,
    licencias_sm: Optional[int] = None,
    licencias_son_personas: bool = True,
    factores_adicionales: Optional[Dict[str, float]] = None,
    usar_siniestralidad: bool = True,
    verbose: bool = False
) -> Dict[str, Any]:
    """
    Procesa los datos de una organización y calcula los parámetros ABM.
    
    **NUEVO v2**: α₀ calculado por fórmula directa (sin simulación ABM)
    - Tiempo: segundos (no horas)
    - Sigue MT: α₀ = logit(p_base) - Z_base
    """
    # 1. Obtener organización
    org = obtener_organizacion(organizacion_id)
    if not org:
        raise ValueError(f"Organización no encontrada: {organizacion_id}")
    
    sector_id = org['rubro']
    
    if verbose:
        print("\n" + "=" * 60)
        print("PREPROCESADOR VOXMi ABM v2 (RÁPIDO)")
        print("Memoria Técnica TRL3 v6.0 - Capítulo 5")
        print("=" * 60)
        print(f"\n📌 Organización: {org['razon_social']}")
        print(f"   Sector: {sector_id}")
        print(f"   Dotación: {dotacion} trabajadores")
        print(f"   Período: {meses_historia} meses")
        if licencias_sm is not None:
            print(f"   Licencias SM: {licencias_sm} (entregadas por empresa)")
        else:
            print(f"   Fuente p_obs: Siniestralidad OAL (fallback)")
    
    # 2. Obtener distribución de perfiles del sector
    perfiles = obtener_distribucion_perfiles(sector_id)
    
    if verbose:
        print(f"\n📋 Perfiles del sector '{sector_id}':")
        for p in perfiles:
            print(f"   • {p['perfil_id']}: {p['porcentaje']}% (carga_base={p['carga_base_default']})")
    
    # 3. Calcular p_base (MT Capítulo 5.1)
    licencias_ajustadas = licencias_sm
    if licencias_sm is not None and not licencias_son_personas:
        proxy_data = obtener_proxy_sectorial(sector_id)
        multiplicidad = proxy_data.get('multiplicidad', 2.0)
        licencias_ajustadas = licencias_sm / multiplicidad if multiplicidad > 0 else licencias_sm
    
    resultado_p_base = calcular_p_base(
        organizacion_id=organizacion_id,
        sector_id=sector_id,
        dotacion=dotacion,
        meses_historia=meses_historia,
        licencias_sm=licencias_ajustadas,
        usar_siniestralidad=usar_siniestralidad,
        factores_adicionales=factores_adicionales
    )
    
    p_base = resultado_p_base['p_base']
    
    if verbose:
        print(f"\n📊 Cálculo de p_base (MT 5.1):")
        print(f"   Fuente p_obs: {resultado_p_base.get('fuente_p_obs', 'desconocida')}")
        print(f"   p_obs: {resultado_p_base['p_obs']:.6f}")
        if 'tasa_siniestralidad_observada' in resultado_p_base:
            print(f"   Tasa siniestralidad: {resultado_p_base['tasa_siniestralidad_observada']:.4f}")
            print(f"   β utilizado: {resultado_p_base.get('beta_utilizado', 'N/A')}")
        print(f"   Proxy sectorial: {resultado_p_base['proxy_utilizado']:.6f}")
        print(f"   Peso w: {resultado_p_base['peso_w']}")
        print(f"   Confiabilidad: {resultado_p_base['nivel_confiabilidad']}")
        print(f"   → p_base = {p_base:.6f} ({p_base:.4%})")
    
    # 4. Calcular α₀ por fórmula directa (MT Capítulo 5.3)
    # Obtener dimensiones promedio del sector
    dims_promedio = calcular_dims_promedio_sector(sector_id)
    
    if verbose:
        print(f"\n📊 Dimensiones promedio del sector:")
        for dim, val in dims_promedio.items():
            print(f"   {dim}: {val:.2f}")
    
    # Calcular Z_base
    z_base = calcular_z_base(dims_promedio)
    alpha0 = calcular_alpha0_directo(p_base, dims_promedio)
    
    if verbose:
        print(f"\n📊 Cálculo de α₀ (MT 5.3 - fórmula directa):")
        print(f"   Z_base: {z_base:.6f}")
        print(f"   logit(p_base): {np.log(p_base/(1-p_base)):.6f}")
        print(f"   → α₀ = {alpha0:.6f}")
    
    # 5. Guardar calibración
    calibracion_id = guardar_calibracion(
        organizacion_id=organizacion_id,
        p_base=p_base,
        alpha0=alpha0,
        metadata=resultado_p_base
    )
    
    if verbose:
        print(f"\n💾 Calibración guardada en BD")
        print(f"   calibracion_id: {calibracion_id}")
        print("\n" + "=" * 60)
        print("✅ PREPROCESAMIENTO COMPLETADO (v2 - RÁPIDO)")
        print("=" * 60)
    
    return {
        'organizacion_id': organizacion_id,
        'calibracion_id': calibracion_id,
        'p_base': p_base,
        'alpha0': alpha0,
        'metodo_calibracion': 'directo',
        'metadata': resultado_p_base
    }

def obtener_ultima_calibracion(organizacion_id: str):
    """
    Obtiene la última calibración de una organización desde la tabla calibracion.
    
    Args:
        organizacion_id: UUID de la organización
        
    Returns:
        Diccionario con los parámetros o None si no existe
    """
    conn = _get_connection()
    cursor = conn.cursor()
    cursor.execute("""
        SELECT id, p_base, alpha0, nivel_confiabilidad, persona_meses,
               peso_w, fecha_calibracion
        FROM calibracion
        WHERE organizacion_id = ?
        ORDER BY fecha_calibracion DESC
        LIMIT 1
    """, (organizacion_id,))
    
    row = cursor.fetchone()
    conn.close()
    
    if row:
        return {
            'calibracion_id': row[0],
            'p_base': row[1],
            'alpha0': row[2],
            'nivel_confiabilidad': row[3],
            'persona_meses': row[4],
            'peso_w': row[5],
            'fecha_calibracion': row[6]
        }
    return None