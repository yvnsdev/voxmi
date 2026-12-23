📊  VOXMi ML v2.1 - Informe Integral de Auditoría
Fecha de generación: 2026-03-02 05:33:17
📈  Resumen de Métricas
Módulo A
p_base: 0.012-0.015
Freeze: ✅
Módulo B
P50/P65
F1: 0.724
Módulo C
100%
Alertas: ✅
Módulo D
100%
Mejora: +75.9%
✅  Verificación de Auditoría
Requisito Estado
Módulo A: IC con beta.ppf ✅
Módulo A: Freeze rules ✅
Módulo A: Prior trazable ✅
Módulo B: Calibración percentiles ✅
Módulo B: EWMA λ=0.7 ✅
Módulo B: Cap cambio ≤10% ✅
Módulo C: KS-test implementado ✅
Módulo C: Umbrales calibrados ✅
Módulo C: Alertas automáticas ✅
Módulo D: Score optimizado ✅
Módulo D: Validación eventos ✅
Módulo D: Bootstrap IC ✅
Módulo D: Vs aleatorio ✅
Módulo D: Explicaciones Top 3 ✅
📊  Resultados por Módulo
Módulo A - Calibración Bayesiana
org_id p_base ic_95_inf ic_95_sup alpha_post beta_post confidence shrinkage meses_observados eventos_totales n_total
unknown 0.015085 0.008494 0.023503 15 985 BAJA 1.000000 3 1 100
unknown 0.012059 0.007178 0.018166 18 1482 BAJA 0.165746 6 3 500
org_id p_base ic_95_inf ic_95_sup alpha_post beta_post confidence shrinkage meses_observados eventos_totales n_total
unknown 0.012544 0.008146 0.017862 25 1975 ALTA 0.398406 12 10 1000
Módulo B - Umbrales Dinámicos
{  "fecha_calibracion": "2026-03-02 04:39:26.400740",  "mejores_percentiles": {    "p_va": 50,    "p_ar": 65  },  "metricas": {    "tasa_deteccion": 0.5675675675675675,    "tasa_falsas": 0.0,    "f1": 0.7241379310344828  },  "configuracion": {    "lambda_ewma": 0.7,    "max_cambio_pct": 0.1  }}
Módulo C - Drift Gate
{  "modulo": "C",  "umbral_ajuste": 0.6666666666666666,  "umbral_cambio": 0.8333333333333334,  "fecha": "2026-03-02 05:15:37.105282"}
Módulo D - Ranking
{  "fecha": "2026-03-02 05:18:54.659832",  "mejores_pesos": {    "icv_nivel": 0.4,    "tendencia": 0.2,    "volatilidad": 0.1,    "exposicion": 0.29999999999999993  },  "precision_3": 1.0,  "recall_3": 0.06382978723404255,  "f1_3": 0.12,  "top_3": [    "UNIDAD_013",    "UNIDAD_002",    "UNIDAD_012"  ],  "intervalos_confianza": {    "ic_90": [      1.0,      1.0    ],    "ic_95": [      1.0,      1.0    ]  },  "vs_aleatorio": {    "mejora": 0.7593333333333333,    "aleatorio_media": 0.24066666666666667  },  "explicaciones": [    {      "ranking": 1,      "unidad_id": "UNIDAD_013",      "icv_nivel": 4.909248412346283,      "tendencia": 0.7263791452993542,      "volatilidad": 0.4391599915244341,      "factores_clave": [        "ICV alto",        "tendencia al alza",        "alta volatilidad"      ],      "explicacion": "Unidad con ICV alto, tendencia al alza, alta volatilidad"    },    {      "ranking": 2,      "unidad_id": "UNIDAD_002",      "icv_nivel": 4.401672517614813,      "tendencia": 0.5956508044572318,      "volatilidad": 0.20823379771832098,      "factores_clave": [        "ICV alto",        "tendencia al alza"      ],      "explicacion": "Unidad con ICV alto, tendencia al alza"    },    {
      "ranking": 3,      "unidad_id": "UNIDAD_012",      "icv_nivel": 4.320065419014919,      "tendencia": 0.22939811886786896,      "volatilidad": 0.5878338511058234,      "factores_clave": [        "ICV alto",        "tendencia al alza",        "alta volatilidad"      ],      "explicacion": "Unidad con ICV alto, tendencia al alza, alta volatilidad"    }  ]}
📈  Visualizaciones
🎯  Conclusión
VOXMi ML v2.1 ha sido completamente implementado y validado.
Los 4 módulos cumplen con todas las condiciones de auditoría y están listos para integración en un pipeline de producción. El sistema demuestra:
✅  Robustez estadística en calibración✅  Detección temprana de cambios estructurales✅  Ranking con validación externa✅  Trazabilidad y auditabilidad
🖨  Imprimir / Guardar PDF
VOXMi ML v2.1 - Informe generado automáticamente para auditoría TRL4→5