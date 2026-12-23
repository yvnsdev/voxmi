# Reporting Service - Control Plane VoxMi
## Reportes Ejecutivo, Científico, Auditoría y Capa Epistemológica
### Versión ABM Emergente v2.2

---

## 1. Principio

El reporte NO es una captura del dashboard.

Es un:

- artefacto científico reproducible
- documento auditable
- snapshot metodológicamente trazable
- evidencia operacional contextualizada
- documento legalmente defendible
- representación limitada de un espacio de simulación

---

## 2. Distinción Epistemológica Fundamental
┌─────────────────────────────────────────────────────────────────────────────┐
│ REPORTING LAYER │
├─────────────────────────────────────────────────────────────────────────────┤
│ │
│ Dashboard (exploratorio) vs Reporte (artefacto formal) │
│ │
│ Interactivo Inmutable │
│ Mutable Versionado │
│ Exploratorio Auditable │
│ Temporal Persistente │
│ Dependiente del usuario Reproducible │
│ Orientado a navegación Orientado a evidencia │
│ Visualización heurística Snapshot metodológico │
│ UI-dependent Científicamente contextualizado │
│ │
└─────────────────────────────────────────────────────────────────────────────┘

text

---

## 3. Principios Epistemológicos

| Principio | Descripción |
|-----------|-------------|
| **Proyección ≠ predicción** | El modelo explora escenarios plausibles, NO predice el futuro |
| **Asociación ≠ causalidad** | No se infieren relaciones causales validadas empíricamente |
| **Estabilidad ≠ verdad** | Baja varianza no implica validez externa del modelo |
| **Simulación ≠ diagnóstico** | El sistema NO diagnostica individuos ni organizaciones |
| **Recomendación ≠ decisión** | El sistema informa; humanos deciden |
| **Ensemble > corrida única** | Las métricas se interpretan como distribuciones |

---

## 4. Tipos de Reporte

| Tipo | Audiencia | Contenido | Formato |
|------|-----------|-----------|---------|
| **Executive Report** | Gerencia y dirección | Resumen narrativo, KPIs, riesgos | PDF (2-3 páginas) |
| **Scientific Report** | Investigación y metodología | Configuración completa y validación | PDF + JSON |
| **Audit Report** | OAL, SUSESO, reguladores | Integridad, trazabilidad y cumplimiento | PDF + JSON |
| **Comparison Report** | Analistas | Comparación baseline vs escenarios | PDF + CSV |

---

## 5. Arquitectura del Reporting Layer
┌─────────────────────────────────────────────────────────────────────────────┐
│ REPORTING SERVICE │
├─────────────────────────────────────────────────────────────────────────────┤
│ │
│ Report Builder │
│ Interpretation Policy Engine │
│ Confidence Layer │
│ Ensemble Layer │
│ Explainability Layer │
│ Narrative Translation Layer │
│ Provenance Engine │
│ Immutable Snapshot Generator │
│ Signature & Verification │
│ Null Models Validator │
│ Emergence Validator │
│ │
└─────────────────────────────────────────────────────────────────────────────┘

text

---

## 6. Executive Report

### 6.1 Objetivo

Comunicar resultados relevantes para toma de decisiones humanas SIN:

- afirmar causalidad
- automatizar decisiones
- exagerar precisión
- ocultar incertidumbre

### 6.2 Estructura

```json
{
  "reporte_id": "rep_exec_001",
  "tipo": "executive",
  "workspace_id": "ws_001",

  "resumen_ejecutivo": {
    "texto": "La simulación sugiere aumento sostenido del riesgo organizacional en el centro Terreno bajo los supuestos configurados.",
    "nivel_interpretacion": "proyeccion"
  },

  "metricas_clave": {
    "igr_promedio": {
      "valor": 0.42,
      "intervalo_confianza_95": [0.36, 0.48],
      "metodo_calculo": "bootstrap_percentile",
      "consistencia_interna": 0.82,
      "consistencia_nivel": "alta",
      "sensibilidad_parametrica": "media"
    }
  },

  "ensemble": {
    "runs": 100,
    "seed_strategy": "incremental",
    "convergencia": true,
    "criterio_convergencia": 0.01,
    "varianza": 0.008,
    "percentiles": {
      "p10": 0.36,
      "p50": 0.42,
      "p90": 0.48
    }
  },

  "factores_asociados": [
    {
      "factor": "carga laboral en Terreno",
      "impacto_estimado": 0.32,
      "tipo_relacion": "correlacional_simulada",
      "metodo_estimacion": "ablation_analysis",
      "confidence": 0.72,
      "confidence_nivel": "media"
    }
  ],

  "decision_boundary": {
    "automatico": false,
    "requiere_revision_humana": true,
    "nivel": "recomendacion_no_vinculante"
  },

  "model_limitations": {
    "obligatoria": true,
    "acknowledged": true
  },

  "provenance": {
    "modelo": "abm_emergente_2.1.4",
    "commit": "a3f5c2b1",
    "dataset": "ceal_v2026_05",
    "worker_id": "worker_04",
    "seed": 42
  }
}
7. Narrative Translation Layer
7.1 Principio
Los reportes ejecutivos NO deben contener términos técnicos sin traducción.

7.2 Tabla de Traducción
Término técnico	Traducción ejecutiva	Contexto
IGR en aumento	El riesgo organizacional agregado muestra tendencia al alza	Proyección
γc (gamma c) alto	La presión entre equipos se propaga rápidamente	Estructura
Sedimentación	El deterioro tiende a persistir en el tiempo	Dinámica
Resiliencia baja	La capacidad de recuperación del equipo es limitada	Capacidad
Susceptibilidad alta	El equipo es especialmente sensible a factores de estrés	Vulnerabilidad
IEP	Índice de exposición a condiciones de riesgo	Exposición
IRC	Acumulación estructural de riesgo	Riesgo estructural
IRA	Presión aguda reciente	Riesgo reciente
Cluster	Grupo de trabajadores con riesgo concentrado	Concentración
7.3 Ejemplo de Aplicación
python
def traducir_a_ejecutivo(texto_tecnico):
    """Traduce texto técnico a narrativa ejecutiva"""
    traducciones = {
        "IGR en aumento": "El riesgo organizacional agregado muestra tendencia al alza",
        "sedimentación": "el deterioro tiende a persistir en el tiempo",
        "resiliencia baja": "la capacidad de recuperación es limitada"
    }
    
    for tecnico, ejecutivo in traducciones.items():
        texto_tecnico = texto_tecnico.replace(tecnico, ejecutivo)
    
    return texto_tecnico
8. Confidence Layer
8.1 Principio
La estabilidad matemática NO implica verdad empírica.

8.2 Niveles de Consistencia (Anclados Numéricamente)
Nivel	Rango	Significado
alta	> 0.80	Alta estabilidad en ensemble, baja sensibilidad
media	0.50 - 0.80	Estabilidad moderada, revisar supuestos
baja	< 0.50	Alta sensibilidad, resultados no robustos
8.3 Método de Cálculo de Intervalos de Confianza
python
def calcular_intervalo_confianza(valores, metodo="bootstrap_percentile"):
    """
    Calcula intervalo de confianza del 95%
    
    Métodos soportados:
    - bootstrap_percentile: percentiles 2.5 y 97.5 de bootstrap (default)
    - quantile_ensemble: percentiles directos del ensemble
    - bayesian_hdi: Highest Density Interval bayesiano
    """
    if metodo == "bootstrap_percentile":
        # 1000 remuestreos con reemplazo
        boots = np.random.choice(valores, (1000, len(valores)), replace=True)
        means = boots.mean(axis=1)
        return np.percentile(means, [2.5, 97.5])
    elif metodo == "quantile_ensemble":
        return np.percentile(valores, [2.5, 97.5])
    # defaults
    return [np.mean(valores) - 1.96 * np.std(valores), 
            np.mean(valores) + 1.96 * np.std(valores)]
8.4 Ejemplo
json
{
  "confidence_layer": {
    "consistencia_interna": 0.82,
    "consistencia_nivel": "alta",
    "sensibilidad_parametrica": "media",
    "convergencia_ensemble": true,
    "intervalo_confianza_95": [0.36, 0.48],
    "metodo_intervalo": "bootstrap_percentile",
    "advertencia": "La estabilidad del modelo no implica validez causal"
  }
}
9. Ensemble Layer
9.1 Principio
Una corrida única NO representa el espacio dinámico del sistema.

Los reportes deben derivarse de múltiples ejecuciones.

9.2 Configuración
json
{
  "ensemble": {
    "runs": 100,
    "seed_strategy": "incremental",
    "modo": "parallel",
    "criterio_convergencia": 0.01,
    "justificacion_criterio": "Basado en análisis de sensibilidad preliminar (N=500, varianza estabiliza en 0.01)"
  }
}
9.3 Resultados Ensemble
json
{
  "distribucion_igr": {
    "mean": 0.42,
    "std": 0.05,
    "p10": 0.36,
    "p50": 0.42,
    "p90": 0.48
  }
}
10. Interpretation Policy Engine
10.1 Principio
El sistema NO puede afirmar:

causalidad validada

inevitabilidad

predicción determinista

certeza futura

10.2 Niveles Interpretativos
Nivel	Permitido	Ejemplo
Observación	✅ Sí	"El IEP del centro Terreno es 3.15"
Proyección	✅ Sí	"La simulación proyecta aumento del IGR"
Asociación	✅ Sí	"Podría asociarse a carga laboral elevada"
Causalidad	❌ No	~~"La carga laboral causa deterioro"~~
Predicción fuerte	❌ No	~~"La empresa tendrá problemas"~~
10.3 Política Semántica
python
INTERPRETATION_POLICY = {
    "permitidos": [
        "sugiere", "proyecta", "podría asociarse",
        "consistente con", "dentro del escenario",
        "bajo los supuestos", "en el modelo"
    ],
    "prohibidos": [
        "causará", "tendrá", "es inevitable",
        "predice", "garantiza", "asegura",
        "concluye", "demuestra"
    ],
    "requiere_advertencia": [
        "reducirá", "aumentará", "mejorará", "empeorará"
    ]
}

def validar_interpretacion(texto):
    """Valida el texto según política interpretativa"""
    
    for prohibido in INTERPRETATION_POLICY["prohibidos"]:
        if prohibido in texto.lower():
            return {
                "valido": False, 
                "razon": f"término prohibido: '{prohibido}'",
                "nivel": "bloqueo"
            }
    
    for palabra in INTERPRETATION_POLICY["requiere_advertencia"]:
        if palabra in texto.lower():
            return {
                "valido": True,
                "advertencia": f"'{palabra}' puede implicar direccionalidad no causal",
                "nivel": "advertencia"
            }
    
    return {"valido": True, "advertencia": None, "nivel": "ok"}
11. Explainability Layer
11.1 Principio
Los sistemas ABM presentan:

no linealidad

feedback loops

dependencia histórica

emergencia

Por lo tanto: Los factores reportados NO representan causalidad directa.

11.2 Semántica Permitida
Permitido	Prohibido
Factores asociados	Factores causales
Variables consistentes	Variables determinantes
Dinámica asociada	Razón del resultado
Correlación simulada	Relación validada
11.3 Ejemplo
json
{
  "factores_asociados": [
    {
      "factor": "alta carga laboral",
      "consistencia_ensemble": 0.82,
      "tipo_relacion": "correlacional_simulada",
      "metodo": "ablation_analysis",
      "confidence": 0.72,
      "confidence_nivel": "media"
    }
  ],
  "advertencia_explicabilidad": "Los factores listados son asociaciones simuladas, no relaciones causales validadas"
}
12. Null Models
12.1 Principio
Toda capa compleja debe justificar su existencia.

12.2 Comparación
json
{
  "null_models": [
    {
      "modelo": "sin_red_social",
      "delta_igr": 0.01,
      "justificacion": "La red social tiene impacto marginal en este escenario"
    },
    {
      "modelo": "sin_memoria",
      "delta_igr": 0.18,
      "justificacion": "La memoria es fundamental para explicar la sedimentación"
    }
  ],
  "conclusion": "La memoria es un componente necesario; la red social es prescindible para este caso"
}
13. Emergence Validation
13.1 Objetivo
Validar que el sistema realmente produce dinámica emergente.

13.2 Métricas
json
{
  "emergence_quality": {
    "diversidad_trayectorias": 0.76,
    "diversidad_nivel": "alta",
    "dependencia_seed": 0.34,
    "dependencia_nivel": "media",
    "atractores_multiples": true,
    "heterogeneidad_dinamica": 0.81,
    "heterogeneidad_nivel": "alta"
  }
}
13.3 Rangos de Emergencia
Nivel	Rango	Significado
alta	> 0.70	Fuerte emergencia, dinámica rica
media	0.40 - 0.70	Emergencia moderada
baja	< 0.40	Dinámica limitada, casi lineal
14. Scientific Report
14.1 Contenido
Incluye TODO el Executive Report más:

configuración completa

métricas detalladas

ensemble completo

sensibilidad paramétrica

validación cruzada

provenance completa

null models

emergence validation

calibración

14.2 Calibration Provenance
json
{
  "calibracion": {
    "gamma_c": {
      "valor": 0.12,
      "origen": "calibrado",
      "dataset": "ceal_2025",
      "metodo": "bayesian_fit",
      "rango_estable": [0.10, 0.15],
      "fuente": "ML_calibration_v2"
    }
  }
}
15. Audit Report
15.1 Objetivo
Garantizar:

trazabilidad

integridad

reproducibilidad

cumplimiento normativo

15.2 Contenido
json
{
  "audit": {
    "workspace_id": "ws_001",
    "job_id": "job_001",
    "usuario": "analyst@voxmi.cl",
    "rol": "Analyst",
    "config_hash": "sha256:abc123...",
    "logs": [
      {"timestamp": "2026-05-16T10:30:00Z", "evento": "VALIDACION_EXITOSA"},
      {"timestamp": "2026-05-16T10:30:05Z", "evento": "SIMULACION_INICIADA"},
      {"timestamp": "2026-05-16T11:00:00Z", "evento": "SIMULACION_COMPLETADA"}
    ],
    "signature": {},
    "compliance": {
      "protocolo_minsal": "cumple",
      "manual_suseso": "cumple",
      "ley_21643": "cumple",
      "referencias": [
        "Protocolo MINSAL 2022 Art. 5",
        "Manual SUSESO 2023 Sección 3",
        "Ley 21.643 Art. 2"
      ]
    }
  }
}
16. Provenance Layer
16.1 Objetivo
Permitir reconstrucción exacta del reporte.

16.2 Provenance Completa
json
{
  "provenance": {
    "modelo": {
      "nombre": "abm_emergente",
      "version": "2.1.4",
      "ontology_version": "2.0",
      "parameters_version": "params_2026_05"
    },
    "datos": {
      "dataset_ceal": "ceal_v2026_05",
      "organizacion_id": "aadc8505-...",
      "fecha_datos": "2026-03-15",
      "hash_datos": "sha256:def456..."
    },
    "codigo": {
      "commit": "a3f5c2b1",
      "branch": "feat/abm-emergente",
      "repo": "https://github.com/voxmitech-max/mvp",
      "hash_repo": "sha256:789abc..."
    },
    "infraestructura": {
      "worker_id": "worker_04",
      "seed": 42,
      "runtime_segundos": 2100,
      "python_version": "3.12.2"
    },
    "pipeline": {
      "version": "risk_pipeline_1.2",
      "fecha_ejecucion": "2026-05-16T10:30:00Z"
    }
  }
}
17. Immutable Snapshot
17.1 Principio
El reporte generado NO puede mutar después de su generación.

17.2 Hash
python
def generar_hash_reporte(reporte):
    """Genera hash inmutable del reporte"""
    
    # Excluir campos temporales y de firma
    contenido_para_hash = {
        k: v for k, v in reporte.items()
        if k not in ['timestamp', 'signature', 'report_hash', 'id']
    }
    
    contenido_str = json.dumps(contenido_para_hash, sort_keys=True)
    return hashlib.sha256(contenido_str.encode()).hexdigest()
17.3 Verificación
json
{
  "report_hash": "sha256:a3f5c2b1d4e5f6g7h8i9j0k1l2m3n4o5p6q7r8s9t0u1v2w3x4y5z6",
  "verificacion": "OK",
  "fecha_verificacion": "2026-05-16T11:05:00Z"
}
18. Signature Layer
18.1 Principio
La firma autentica la autoría y la integridad.

18.2 Firma
json
{
  "signature": {
    "firmado_por": "supervisor@voxmi.cl",
    "rol": "Scientific Supervisor",
    "tipo": "pgp",
    "timestamp": "2026-05-16T11:00:00Z",
    "public_key_fingerprint": "ABC123DEF456...",
    "signature_hash": "sha256:sign123..."
  }
}
19. Blockchain Timestamp (Opcional)
19.1 Principio
NO forma parte obligatoria del core.

Solo se usa para:

timestamp externo

notarización avanzada

evidencia de integridad distribuida

19.2 Servicio Recomendado
json
{
  "blockchain_timestamp": {
    "servicio": "opentimestamps",
    "hash": "sha256:a3f5c2b1...",
    "timestamp": "2026-05-16T11:05:00Z",
    "tx_id": "0x1234567890abcdef",
    "block_height": 19543210
  }
}
Recomendación técnica: Usar OpenTimestamps por su costo cero y verificación pública.

20. Model Limitations (Obligatorio)
20.1 Texto Fijo
Esta sección debe aparecer en TODOS los reportes, en la primera página, en un recuadro destacado:

text
╔═══════════════════════════════════════════════════════════════════════════════╗
║                         LIMITACIONES DEL MODELO                               ║
╠═══════════════════════════════════════════════════════════════════════════════╣
║                                                                               ║
║  Este modelo NO:                                                              ║
║  • Constituye diagnóstico clínico individual                                 ║
║  • Predice conducta de trabajadores específicos                              ║
║  • Reemplaza evaluación organizacional profesional                          ║
║  • Modela factores personales externos al trabajo                            ║
║  • Establece relaciones causales validadas empíricamente                     ║
║                                                                               ║
║  Los resultados:                                                              ║
║  • Son proyecciones bajo supuestos específicos                               ║
║  • Tienen incertidumbre inherente al modelo                                  ║
║  • Deben ser interpretados por personal calificado                           ║
║  • No constituyen asesoría legal ni médica                                   ║
║                                                                               ║
║  El usuario de este reporte acepta estos términos.                           ║
║                                                                               ║
╚═══════════════════════════════════════════════════════════════════════════════╝
21. Decision Boundary
21.1 Principio
El sistema NO toma decisiones. El sistema informa. El humano decide.

21.2 Jerarquía
text
┌─────────────────────────────────────────────────────────────────────────────┐
│                    JERARQUÍA DE DECISIÓN                                      │
├─────────────────────────────────────────────────────────────────────────────┤
│                                                                             │
│  NIVEL 1: OBSERVACIÓN                                                       │
│  "El IEP del centro Terreno es 3.15"                                        │
│  (Hecho medido, NO requiere intervención)                                   │
│                                                                             │
│  NIVEL 2: PROYECCIÓN                                                        │
│  "La simulación proyecta IGR en aumento"                                    │
│  (Resultado del modelo, NO es decisión)                                     │
│                                                                             │
│  NIVEL 3: RECOMENDACIÓN                                                     │
│  "Se sugiere revisar condiciones en Terreno"                                │
│  (Interpretación humana, NO es vinculante)                                  │
│                                                                             │
│  NIVEL 4: DECISIÓN                                                          │
│  "Aprobar intervención"                                                     │
│  (EXCLUSIVAMENTE HUMANA, fuera del sistema)                                 │
│                                                                             │
└─────────────────────────────────────────────────────────────────────────────┘
21.3 En Reporte
json
{
  "decision_boundary": {
    "automatico": false,
    "requiere_revision_humana": true,
    "nivel": "recomendacion_no_vinculante",
    "texto": "Las decisiones de intervención requieren revisión humana calificada"
  }
}
22. API de Reporting
22.1 Endpoints
Endpoint	Método	Descripción
/api/reports/executive	POST	Generar executive report
/api/reports/scientific	POST	Generar scientific report
/api/reports/audit	POST	Generar audit report
/api/reports/verify	POST	Verificar integridad
/api/reports/sign	POST	Firmar reporte
22.2 Ejemplo de Request
http
POST /api/reports/executive
Content-Type: application/json

{
  "workspace_id": "ws_001",
  "formato": "pdf",
  "incluir_ensemble": true,
  "nivel_detalle": "ejecutivo"
}
22.3 Ejemplo de Response
json
{
  "reporte_id": "rep_exec_001",
  "url": "/reports/rep_exec_001.pdf",
  "hash": "sha256:a3f5c2b1...",
  "timestamp": "2026-05-16T11:00:00Z"
}
23. Componentes Finales
Componente	Función
Executive Report	Narrativa ejecutiva para gerencia
Scientific Report	Reproducibilidad científica
Audit Report	Trazabilidad regulatoria
Ensemble Layer	Distribuciones probabilísticas
Confidence Layer	Estabilidad y sensibilidad
Interpretation Policy Engine	Control semántico
Explainability Layer	Factores asociados
Narrative Translation Layer	Traducción técnico→ejecutivo
Provenance Layer	Reconstrucción exacta
Immutable Snapshot	Integridad
Signature Layer	Firma verificable
Null Models	Validación estructural
Emergence Validation	Validación dinámica
Decision Boundary	Separación humano/sistema
24. Conclusión
El Reporting Service NO es una exportación PDF.

Es:

una capa epistemológica (qué se puede decir)

una capa de gobernanza narrativa (cómo se dice)

una capa de trazabilidad científica (de dónde viene)

una capa de defensa metodológica (qué no se puede decir)

una capa de integridad operacional (inmutabilidad)

Su propósito NO es "mostrar resultados".

Su propósito es:

transformar simulaciones complejas en evidencia contextualizada, reproducible, limitada y responsable.

*Documento de reporting - Mayo 2026 - Versión 2.2*

