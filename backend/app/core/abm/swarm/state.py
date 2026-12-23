"""
state.py — Clasificación R1-R5 con componente dinámico
VoxMi / Framework DYNOR
[EVIDENCIA DIRECTA] 2026-07-08
Umbrales: §8.3 v1.2, CEAL-SM 2023, N=768.505
"""
from typing import Optional, List, Tuple
from app.core.abm.constantes import (
    IGR_REFERENCIA, IGR_ALERTA, IGR_CRITICO,
    IEP_P70 as UMBRAL_IEP_VA,
    IEP_P85 as UMBRAL_IEP_AR,
)

# ── Umbrales de recuperación ─────────────────────────
# [EVIDENCIA DIRECTA] derivados de §8.3 v1.2
# Recuperación = retorno bajo P70 en ambos indicadores
IGR_RECUPERACION = IGR_REFERENCIA   # 0.3299
IEP_RECUPERACION = UMBRAL_IEP_VA    # 2.371

# ── Eliminado con trazabilidad ────────────────────────
# IGR_CRITICO_SEVERO = 0.33
# [ELIMINADO] 2026-07-08 — sin trazabilidad ODD
# Reemplazado por condición compuesta R4_NORMATIVO_CRITICO:
# IGR >= IGR_CRITICO Y IEP >= UMBRAL_IEP_AR Y delta_igr > 0


def _calcular_tendencia(delta_igr: float,
                        delta_iep: float) -> str:
    """
    Información interna — no expuesta al usuario/API.
    Usada para priorización del plan bianual.
    """
    if delta_igr > 0.005 or delta_iep > 0.05:
        return "ASCENDENTE"
    if delta_igr < -0.005 or delta_iep < -0.05:
        return "DESCENDENTE"
    return "ESTABLE"


def _calcular_subtipo_r3(delta_igr: float) -> str:
    """
    Información interna para plan de acción.
    R3a: acelerándose | R3b: estabilizado | R3c: cediendo
    """
    if delta_igr > 0.005:  return "R3a"
    if delta_igr < -0.005: return "R3c"
    return "R3b"


def _n_periodos_deterioro(hist_igr: List[float],
                          umbral: float) -> int:
    """Cuenta períodos consecutivos sobre el umbral."""
    count = 0
    for v in reversed(hist_igr):
        if v >= umbral:
            count += 1
        else:
            break
    return count


def clasificar_estado(
    iep: float,
    igr: float,
    estado_anterior: Optional[str] = None,
    hist_igr: Optional[List[float]] = None,
    hist_iep: Optional[List[float]] = None,
) -> Tuple[str, dict]:
    """
    Clasificación R1-R5 con componente dinámico.

    Returns:
        (estado, info_interna)
        estado      → visible al usuario / API
        info_interna → para motor y plan de acción
    """
    hist_igr = hist_igr or []
    hist_iep = hist_iep or []

    # ── Calcular deltas ───────────────────────────────
    delta_igr = 0.0
    delta_iep = 0.0
    if len(hist_igr) >= 2:
        delta_igr = hist_igr[-1] - hist_igr[-2]
    if len(hist_iep) >= 2:
        delta_iep = hist_iep[-1] - hist_iep[-2]
        # [PENDIENTE TRL5] delta_iep será señal real
        # cuando micropulsos conecten dims_reales

    tendencia   = _calcular_tendencia(delta_igr, delta_iep)
    n_deterioro = _n_periodos_deterioro(hist_igr,
                                        IGR_REFERENCIA)

    info = {
        "tendencia":    tendencia,
        "delta_igr":    round(delta_igr, 4),
        "delta_iep":    round(delta_iep, 4),
        "n_deterioro":  n_deterioro,
        "subtipo_r3":   None,
    }

    # ── R4_NORMATIVO_CRITICO ──────────────────────────
    # Quiebre institucional — convergencia + deterioro activo
    if (igr >= IGR_CRITICO
            and iep >= UMBRAL_IEP_AR
            and delta_igr > 0):
        return "R4_NORMATIVO_CRITICO", info

    # ── R4_NORMATIVO ─────────────────────────────────
    # Umbral DS67/Ley Karin cruzado
    if (igr >= IGR_CRITICO
            or (iep >= UMBRAL_IEP_AR
                and igr >= IGR_ALERTA)):
        return "R4_NORMATIVO", info

    # ── R3_SEDIMENTANDO ──────────────────────────────
    # Deterioro organizacional en curso
    if igr >= IGR_REFERENCIA:
        info["subtipo_r3"] = _calcular_subtipo_r3(delta_igr)
        return "R3_SEDIMENTANDO", info

    # ── R5_RECUPERACION ──────────────────────────────
    # Descenso post-intervención confirmado por trayectoria
    if (estado_anterior in [
            "R3_SEDIMENTANDO", "R4_NORMATIVO",
            "R4_NORMATIVO_CRITICO"]
            and igr < IGR_RECUPERACION
            and iep < IEP_RECUPERACION
            and delta_igr <= 0):
        return "R5_RECUPERACION", info

    # ── R2_INCIPIENTE ────────────────────────────────
    # Señal temprana — exposición elevada O tendencia
    if (iep >= UMBRAL_IEP_VA
            or (delta_igr > 0
                and n_deterioro >= 2)):
        return "R2_INCIPIENTE", info

    # ── R1_NORMAL ────────────────────────────────────
    return "R1_NORMAL", info


def actualizar_estados(agentes) -> dict:
    """
    Actualiza estados de todos los agentes.
    Retorna resumen de transiciones.
    """
    cambios = []
    for agente in agentes:
        estado_anterior = getattr(agente, 'estado', None)
        nuevo_estado, info = clasificar_estado(
            iep=agente.iep,
            igr=getattr(agente, 'igr_actual',
                        0.65 * agente.irc + 0.35 * agente.ira),
            estado_anterior=estado_anterior,
            hist_igr=getattr(agente, 'hist_igr', []),
            hist_iep=getattr(agente, 'hist_iep', []),
        )
        if nuevo_estado != estado_anterior:
            agente.estado = nuevo_estado
            cambios.append({
                "agente_id":  agente.id,
                "anterior":   estado_anterior,
                "nuevo":      nuevo_estado,
                "tendencia":  info["tendencia"],
                "delta_igr":  info["delta_igr"],
                "subtipo_r3": info["subtipo_r3"],
            })
    return {
        "hubo_cambios": len(cambios) > 0,
        "n_cambios":    len(cambios),
        "transiciones": cambios,
    }
