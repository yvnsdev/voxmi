# IGR_Umbrales_v1.2.md — Especificación técnica umbrales IGR
<!-- Versión: 1.2 | Fecha: 2026-07-05 | Protocolo ODD 2020 -->
<!-- Referencia completa: Actualizacion_ManualTecnico_8.3_IGR_v1.0.docx -->

## Umbrales vigentes

| Umbral | Valor | Percentil | Fuente |
|---|---|---|---|
| IGR_REFERENCIA | 0.3299 | P70 | CEAL-SM 2023, N=768.505 |
| IGR_ALERTA | 0.4270 | P85 | CEAL-SM 2023, N=768.505 |
| IGR_CRITICO | 0.4736 | P90 | CEAL-SM 2023, N=768.505 |

## Lógica de activación
- IGR_ALERTA: activa cuando IGR > IGR_REFERENCIA durante 2 períodos consecutivos
- IGR_CRITICO: activa cuando IGR > 0.4736 en una sola medición

## Implementación en código
```python
IGR_REFERENCIA = 0.3299
IGR_ALERTA     = 0.4270
IGR_CRITICO    = 0.4736

igr_value = float(np.clip(igr_value, 0.0, 1.0))  # obligatorio

if igr_value > IGR_CRITICO:
    estado = "CRITICO"
elif igr_value > IGR_ALERTA:
    estado = "ALERTA"
elif igr_value > IGR_REFERENCIA:
    estado = "VIGILANCIA"
else:
    estado = "NORMAL"
```

## Arquitectura dual nacional/sectorial
- Nivel 1 (nacional): usar umbrales arriba para comparabilidad
- Nivel 2 (sectorial): usar P70/P85/P90 del CIIU si N_sector >= 500

## Valores obsoletos — NO USAR
IGR_BASAL_REF=0.264, IGR_ALERTA=0.265, IGR_CRITICO=0.275
Estos valores corresponden al §8.3 anterior, invalidado el 2026-07-05.

## Trazabilidad
v1.0 → errores: escala (x-1)/4, mapeo incompleto, VA excluida
v1.1 → corregidos errores, delta<0.001
v1.2 → CM valor=5->4 corregido, delta<0.0001, IGR_max=1.0000
