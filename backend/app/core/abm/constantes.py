"""Constantes compartidas del ABM - Evita importaciones circulares"""

# Umbrales IEP (percentiles de la distribución)
IEP_P70 = 2.371
IEP_P85 = 2.615
IEP_P95 = 2.859

# Umbrales IGR — §8.3 v1.2 | CEAL-SM 2023 N=768.505
# [EVIDENCIA DIRECTA] P70/P85/P90 empíricos
# Actualizado: 2026-07-05 | Reemplaza valores sintéticos
IGR_REFERENCIA = 0.3299  # P70 nacional
IGR_ALERTA     = 0.4270  # P85 nacional
IGR_CRITICO    = 0.4736  # P90 nacional

# Alias de compatibilidad — deprecar en Paso 7
# [PENDIENTE] Migrar abm_service.py, alert_service.py
# y abm_service_backup.py antes de eliminar estos alias
IGR_BASAL_REF = IGR_REFERENCIA  # alias → IGR_REFERENCIA

# Pesos IEP (calibrados desde ML)
PESOS_IEP = {
    'TV': 1.375,
    'VU': 0.571,
    'RC': 0.409,
    'EM': 0.315,
    'CJ': 0.083,
    'CT': 0.050,
    'QL': 0.012
}

# Umbrales de alerta
ALERTA_AMARILLA_IEP_PCT = 70   # Percentil 70 para alerta amarilla
ALERTA_ROJA_IEP_PCT = 85       # Percentil 85 para alerta roja

# DELTA IEP para alertas
DELTA_IEP_ALERTA = 0.15
DELTA_IEP_CRITICO = 0.30

def clasificar_estado(iep: float, igr: float) -> str:
    """Clasifica el estado según IEP e IGR.
    
    Args:
        iep: Índice de Exposición Psicosocial
        igr: Índice de Gestión de Riesgo
    
    Returns:
        str: R1_NORMAL, R2_INICIPIENTE, R3_SEDIMENTANDO, 
              R4_NORMATIVO, R4_NORMATIVO_CRITICO
    """
    if iep <= IEP_P70:
        return "R1_NORMAL"
    elif iep <= IEP_P85:
        return "R2_INICIPIENTE"
    elif iep <= IEP_P95:
        return "R3_SEDIMENTANDO"
    else:
        if igr >= IGR_CRITICO:
            return "R4_NORMATIVO_CRITICO"
        return "R4_NORMATIVO"
