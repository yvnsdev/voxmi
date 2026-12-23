VoxMi ABM — Memoria Técnica de Metodología Backend v6.1     Clasificación: Documento Técnico Interno













VOXMI ABM

MEMORIA TÉCNICA DE METODOLOGÍA



Sistema de Vigilancia Psicosocial Continua — Backend v6.1

Memoria Técnica TRL3 v6.0 | Alineada con Manual CEAL-SM/SUSESO 2023









Clasificación: Documento Técnico Interno | Versión: 1.0 | Abril 2026




1. Resumen Ejecutivo

VoxMi es un sistema de vigilancia continua de riesgos psicosociales en el trabajo, orientado a organizaciones chilenas sujetas al Protocolo de Vigilancia de Riesgos Psicosociales del MINSAL (2022) y al instrumento CEAL-SM/SUSESO (2023). Su arquitectura de backend integra un Modelo Basado en Agentes (ABM), procesamiento normativo del cuestionario CEAL-SM, calibración estadística organizacional, vigilancia mediante micropulsos mensuales, gestión del ciclo normativo, y cálculo de retorno sobre la inversión (ROI).

La plataforma está diseñada para ser operada por dos tipos de actores: (i) Organismos Administradores de la Ley (OAL/Mutuales) en rol supervisor, y (ii) organizaciones empleadoras adheridas. El backend expone una API REST construida con FastAPI (Python) y persiste datos en SQLite, con un esquema de 35 tablas normalizado y semillado con datos de referencia sectorial calibrados sobre datos CEAL-SM 2023 (N=768.505 trabajadores).

El núcleo diferenciador del sistema es el motor ABM que implementa las ecuaciones dinámicas de la Memoria Técnica TRL3 v6.0, produciendo índices IRC, IRA, IGR e IEP por agente y mes, con clasificación de estados organizacionales R1 a R5 y detección temprana basada en la Proposición P8 (ΔIEP respecto al baseline propio). Los parámetros del modelo son calibrados por organización mediante bisección numérica y enriquecidos con pesos derivados de XGBoost+SHAP sobre el corpus CEAL-SM 2023.



1.1 Estado actual del sistema (Auditoría Abril 2026)

Dimensión

Puntaje

Observación principal

Cobertura funcional

72%

Módulos core implementados; alertas_service ausente

Coherencia metodológica

81%

Alineación alta con MT TRL3; brecha en conversión CEAL→VoxMi

Madurez operativa

51%

SMTP mock, sin scheduler, pesos IEP no propagados a agentes

Brechas críticas

9

Incluye seguridad (SHA-256, logout vacío), módulo ausente

Estado MVP

Demo viable

Requiere 4–5 semanas de corrección para MVP vendible




2. Marco Normativo y Referencial

El backend de VoxMi fue diseñado en estricta alineación con el marco normativo chileno de vigilancia de riesgos psicosociales en el trabajo. Los documentos de referencia que estructuran su lógica metodológica son:



2.1 Instrumentos normativos

Protocolo de Vigilancia de Riesgos Psicosociales en el Trabajo, MINSAL (2022): Define el ciclo bienal obligatorio de medición, los sujetos responsables (OAL y empleadores), las etapas de intervención y verificación, y los plazos normativos.

Manual del Método CEAL-SM, SUSESO (2023): Define el cuestionario de 54 ítems, 12 dimensiones, escala de respuesta (0–4 general, 1–4 para Vulnerabilidad), umbrales de riesgo por dimensión, cálculo del puntaje del Centro de Trabajo (CT), factores protectores y granularidad de análisis (TEA1, TEA2, TEA3).

DS 67 (Ley 16.744): Marco de cotizaciones por siniestralidad laboral. Sustenta el componente de ahorro en cotización del módulo ROI.

Ley 21.643 (Ley Karin, 2024): Regula el acoso laboral y sexual; su dimensión VA (Violencia/Acoso) es tratada con disipación diferenciada en el motor ABM (γa_VA_CR = 0.28 vs. γa = 0.20).



2.2 Memoria Técnica TRL3 v6.0

La Memoria Técnica TRL3 v6.0 (MT) es el documento fundacional de la metodología VoxMi. Establece el modelo formal que el backend implementa computacionalmente. Sus capítulos de mayor impacto en la arquitectura son:

Capítulo MT

Contenido implementado en backend

Cap. 3.2

Pesos IEP por dimensión (PESOS_IEP), umbrales P70=2.371 y P85=2.615, normalización especial de VU por percentil rank

Cap. 4.1

Pesos Wc (crónico) y Wa (agudo) para IRC e IRA, clasificación temporal de dimensiones

Cap. 4.2

Parámetros dinámicos: γc=0.12, γa=0.20, γa_VA_CR=0.28, α=0.08, β=0.10, σ_IRA=0.015, λ_IGR=0.65

Cap. 4.3

Factores latentes F1–F6 con cargas factoriales sobre las 12 dimensiones CEAL-SM

Cap. 5.1

Fórmula p_base = (1-w)·p_obs + w·proxy; niveles ALTA/MEDIA/BAJA/MÍNIMA por persona-meses

Cap. 5.3

Calibración α₀ por bisección numérica: intervalo [-20, 5], tolerancia 1e-6, máx. 200 iteraciones

Cap. 6

Ecuaciones centrales IRC/IRA/IGR/Z; predictor de evento P(L=1) = σ(α₀ + Z - η)

Cap. 7.1

Perfiles de puesto (oficina, terreno, callcenter, comercial, bodega, técnico, atención) con valores base dimensionales

Cap. 8.3

Umbrales IGR empíricos: basal=0.264, alerta=0.265, crítico=0.275

Cap. 11

Reglas de gestión R1 a R5 con condiciones compuestas; ΔIEP y tipo de presión (Proposición P8)

Cap. 12

Flujo SimuladorOrganizacion: definir_estructura → inicializar → simular → reporte_ejecutivo



2.3 Corpus empírico de calibración ML

Los parámetros de Machine Learning que alimentan el sistema fueron calibrados sobre los siguientes corpus nacionales:

CEAL-SM 2023: N=768.505 trabajadores chilenos. Fuente para pesos IEP (XGBoost feature importance + SHAP), AUC_CV=0.8605.

ISTAS 2020-2022: N=281.382 registros. Validación de parámetros dinámicos (γc, γa, α, β) y clasificación temporal de dimensiones.

SUSESO 2015-2022: Proxies sectoriales para p_base_mensual (educación=0.012618, salud=0.014500, servicios=0.011000, etc.).




3. Arquitectura del Sistema

3.1 Stack tecnológico

Componente

Tecnología

Justificación

API REST

FastAPI 0.115 + Uvicorn

Soporte nativo async, validación Pydantic, OpenAPI automático

Lenguaje

Python 3.10+

Ecosistema científico (NumPy, Pandas, SciPy, XGBoost, SHAP)

Base de datos

SQLite + WAL mode*

Despliegue local simple; migración a PostgreSQL en producción

Autenticación

JWT (python-jose) + bcrypt*

Tokens de acceso (8h) + refresh (7d)

Motor ABM

NumPy + Pandas

Vectorización de cálculos por agente; seed reproducible

ML Inference

XGBoost + SHAP (offline)

Parámetros calibrados en config_ml.json; inferencia en tiempo de inicialización

Email*

SMTP (pendiente integración)

Soporte configurado vía variables de entorno; actualmente mock

* Pendiente: WAL mode, bcrypt y SMTP real son correcciones de Sprint 1 identificadas en auditoría.



3.2 Estructura de capas

El backend adopta una arquitectura de tres capas estrictamente separadas:



Capa 1 — API / Routing (app/api/)

Contiene los routers FastAPI organizados por dominio funcional. Cada router delega la lógica de negocio al Core ABM y solo gestiona validación de entrada, autorización de rol y serialización de respuesta.

auth.py: Login, refresh y logout. Genera JWT y persiste refresh_token en BD.

organizaciones.py: CRUD de organizaciones. Restringido a rol super_admin_oal.

ceal_sm.py: Carga y consulta de aplicaciones CEAL-SM (CSV/XLSX).

simulacion.py: Ejecución ABM, consulta de resultados, cálculo ROI por simulación, dashboard.

micropulsos.py: Configuración, carga de trabajadores, programación, envío, respuesta y cierre.

gestion.py: Comité de Aplicación, medidas de intervención, ciclo de vigilancia, hitos normativos.

alertas.py: Listado, detalle, resolución y generación de alertas.

reportes.py: Reporte normativo CEAL-SM, gestión, ROI, consolidado OAL, exportación.



Capa 2 — Core ABM (app/core/abm/)

Núcleo metodológico del sistema. Implementa los modelos formales de la MT TRL3 v6.0:

voxmi_ml_abm.py: Motor ABM completo. Clases NucleoDinamico, GeneradorDimensiones, AgenteTrabajador y SimuladorOrganizacion.

abm_service.py: Orquestador de simulación. Conecta calibración → estructura → ML → ABM → métricas → persistencia.

preprocesamiento.py: PreprocesadorVOXMi. Calcula p_base y calibra α₀ por bisección.

ceal_sm_processor.py: Procesamiento normativo CEAL-SM. Tres niveles de granularidad (CT, ocupación, geografía/departamento).

ml_inference.py: Carga y expone parámetros ML desde config_ml.json con fallback a defaults MT.

pesos_personalizacion.py: Combina pesos ML nacionales con datos locales CEAL-SM usando factor β según nivel de confianza.

confianza_ml.py: Determina nivel (ALTA/MEDIA/BAJA/MÍNIMA) y peso β según N respuestas CEAL-SM.

gestion_service.py: Gestión normativa: ComiteAplicacion, MedidaIntervencion, CicloVigilancia, HitoNormativo.

micropulso_service.py: Ciclo completo de micropulsos: configuración → trabajadores → programación → envío → respuesta → agregación.

roi_service.py: Cálculo de ROI en 5 componentes (cotización DS67, ausentismo, presentismo, rotación, accidentes).



Capa 3 — Persistencia (SQLite / init_db.py)

Esquema relacional de 35 tablas con índices optimizados. init_db.py es el único punto de verdad (SSOT) del DDL. Los datos de referencia sectorial se insertan como seed en la inicialización.




4. Motor ABM: Metodología Formal

El motor ABM es el componente de mayor complejidad metodológica del sistema. Implementa un modelo estocástico de tiempo discreto (mensual con actualización quincenal de IRA) que simula la evolución del riesgo psicosocial de cada trabajador como agente autónomo.



4.1 Estructura de agentes

Cada agente representa a un trabajador y se inicializa con los siguientes atributos:

perfil: Tipo de puesto (oficina, terreno, callcenter, comercial, bodega, técnico, atención). Determina los valores base dimensionales según MT Cap. 7.1.

carga_base: Intensidad base de riesgo (0–1). Varía por perfil y sector (MT Cap. 7.2). Ejemplo: callcenter=0.75, terreno=0.70, oficina=0.45.

α₀: Parámetro calibrado por organización mediante bisección numérica.

η_i: Heterogeneidad individual, η ~ N(0, σ²_τ = 0.20). Captura variabilidad idiosincrática de susceptibilidad al evento.

pesos_iep: Pesos IEP personalizados (si disponibles) o defaults MT.



4.2 Generación de dimensiones (MT Cap. 4.3)

En cada período, las 12 dimensiones CEAL-SM de cada agente se generan como:

dim_i(t) = base_i(perfil) + Σ_k [β_k(i) · f_k(t)] + ε_i(t)

Donde:

base_i(perfil): Valor base de la dimensión i para el perfil del agente (MT Cap. 7.1).

f_k(t): Factor latente k en el período t. Seis factores F1–F6 con distribución Uniforme(0, σ_k). F1=Bienestar Relacional (σ=0.18), F2=Exigencias (σ=0.18), F3=Compañerismo (σ=0.20), F4=Desarrollo (σ=0.15), F5=Conflicto de Rol (σ=0.22), F6=Violencia/Acoso (σ=0.15).

β_k(i): Carga factorial de la dimensión i en el factor k (matriz de cargas CARGAS_FACTORIALES).

ε_i(t): Ruido idiosincrático ~ N(0, 0.10²). Todos los valores se recortan al rango [1, 4].



4.3 Ecuaciones dinámicas del núcleo (MT Cap. 6)

4.3.1 Índice de Riesgo Crónico (IRC)

El IRC acumula la presión dimensional estructural con memoria larga (half-life ≈ 5.8 meses):

IRC(t) = clip[ (1 - γ_c) · IRC(t-1) + α · (Wc · C(t)) - β · M(t), 0, 1 ]

γ_c = 0.12 | α = 0.08 | β = 0.10 | C(t) = (dim_i - 1) / 3 (normalización [1,4] → [0,1]).



4.3.2 Índice de Riesgo Agudo (IRA)

El IRA responde rápidamente a exposiciones agudas con componente estocástico (actualización quincenal):

IRA(t) = clip[ (1 - γ_a) · IRA(t-1) + α · (Wa · C(t)) - β · M(t) + ε, 0, 1 ]

γ_a = 0.20 (general) | γ_a = 0.28 para dimensiones VA y CR (Corrección C9, mayor disipación por carácter agudo extremo) | ε ~ N(0, 0.015²).



4.3.3 Índice Global de Riesgo (IGR)

IGR(t) = λ · IRC(t) + (1 - λ) · IRA(t) | λ = 0.65

El IGR combina la dimensión crónica (peso 65%) y aguda (peso 35%), reflejando la predominancia de efectos estructurales en el riesgo organizacional.



4.3.4 Predictor Z y probabilidad de evento

El predictor Z sintetiza la historia del agente:

Z(t) = β₁ · IGR(t) + β₂ · MA_k(IRC) + β₃ · IRA_peak

P(L=1) = σ(α₀ + Z(t) - η_i)

β₁=1.2 (peso IGR instantáneo) | β₂=1.6 (peso media móvil IRC últimos k=3 meses, mayor ponderación crónica) | β₃=1.0 (peak IRA últimas 2 quincenas) | σ = función logística.

La corrección C7 implementa un período de cooldown de 1 mes post-evento: el agente que experimenta un evento (licencia) queda inelegible el mes siguiente (P(L=1)=0), evitando re-eventos inmediatos que distorsionarían la distribución.



4.4 Índice de Exposición Psicosocial (IEP) — MT Cap. 3.2

El IEP es el índice observacional que mapea el estado dimensional de un agente a un valor escalar de riesgo en escala [0, 4]:

IEP = Σ (w_j · dim_j*) / Σ w_j

Donde dim_j* aplica transformaciones específicas por dimensión:

VU (Vulnerabilidad): normalización por percentil rank mediante tabla de breakpoints calibrada en CEAL-SM 2023 (N=768.505).

RC, CJ, QL (dimensiones protectoras/inversas): transformación 4 - dim_j.

CT, EM, TV: uso directo del valor dimensional.



Los pesos IEP de la MT TRL3 v6.0 (config_ml.json v6.0):

TV

VU

RC

EM

CJ

CT

QL

1.375

0.571

0.409

0.315

0.083

0.050

0.012

Suma total de pesos = 2.815 (SUMA_PESOS_IEP). Calibrado mediante XGBoost feature importance sobre el target riesgo_alto_ghq12_percentil_75. Nota: los pesos ML v6.0 difieren significativamente de los pesos MT v5.0 (VU=0.700, RC=0.418, TV=0.348), especialmente TV que asciende de 0.348 a 1.375 tras calibración.



4.5 Semáforo individual y organizacional

Verde (bajo riesgo): IEP < 2.371 (P70 poblacional CEAL-SM 2023).

Amarillo (riesgo moderado): 2.371 ≤ IEP < 2.615 (entre P70 y P85).

Rojo (riesgo alto): IEP ≥ 2.615 (P85 poblacional).

El semáforo organizacional clasifica según la proporción de trabajadores en rojo: verde si <21.4%, amarillo si 21.4%–34.0%, rojo si ≥34.0% (MT Cap. 11 - R4).



4.6 Baseline IEP_max y Proposición P8

La Proposición P8 de la MT establece que la métrica operacional de VoxMi es el ΔIEP relativo al baseline propio de la organización, evitando comparaciones inter-organizacionales que descontextualizan el riesgo:

ΔIEP(t) = IEP_max(t) - IEP_max_base

IEP_max_base se calcula ejecutando el ABM con seed=0 durante 3 meses (BASELINE_SEED=0, BASELINE_MESES=3) y tomando el promedio de los IEP máximos por agente. Representa el nivel de referencia sin exposiciones extraordinarias.

Umbrales de alerta ΔIEP: ≥0.05 durante 2 meses consecutivos activa alerta operacional; ≥0.15 activa alerta crítica.




5. Clasificación de Estados Organizacionales (MT Cap. 11)

El módulo de clasificación implementa las cinco reglas de gestión (R1–R5) con precedencia específica. R4 se evalúa primero por ser la condición más específica y de mayor impacto normativo:



Estado

Nombre

Condiciones de activación

Alerta

R1

Equilibrio sistémico

IEP < P70 (2.371) Y IGR < 0.264

Ninguna

R2

Deterioro incipiente

Tendencia IEP ascendente + IEP ≥ P70 + IGR < 0.264

Amarilla

R3

Deterioro sedimentando

IEP ≥ P70 + IGR ∈ [0.264, 0.275] sostenido ≥ 2 meses

Amarilla

R4

Expresión normativa

IEP > P85 (2.615) + proporción ≥ 21.4% + IGR > 0.275

Roja (OAL)

R4c

Expresión crítica

Condiciones R4 + proporción ≥ 34.0%

Roja crítica

R5

Recuperación

Tendencia IEP descendente sostenida + IGR ≥ 0.264

Informativa



La tendencia IEP se calcula mediante regresión lineal simple sobre los últimos 3 meses (ventana configurable). Una pendiente > 0.01 clasifica como ASCENDENTE; < -0.01 como DESCENDENTE; en otro caso, ESTABLE.

El tipo de presión (Regla Transversal) clasifica el origen del riesgo según el cociente IRC/IRA: si IRC > 1.1 × IRA → Crónica Estructural; si IRA > 1.1 × IRC → Aguda Reactiva; en otro caso → Mixta. Este diagnóstico diferencial orienta el tipo de intervención prescrita por la OAL.




6. Preprocesamiento y Calibración Organizacional

El PreprocesadorVOXMi (preprocesamiento.py) implementa la capa de inicialización organizacional descrita en MT Capítulo 5. Es el paso obligatorio previo a cualquier simulación y produce los parámetros p_base y α₀ específicos de la organización.



6.1 Cálculo de p_base (MT Cap. 5.1)

La probabilidad basal mensual de evento de salud mental (p_base) se calcula mediante combinación bayesiana ponderada:

p_base = (1 - w) · p_obs + w · proxy_sectorial

Donde:

p_obs: Probabilidad observada en la organización. Fuentes por prioridad: (1) licencias SM entregadas por la empresa → p_obs = licencias_ajustadas / persona_meses; (2) tasa de siniestralidad OAL → p_obs = β × min(1, tasa_obs / referencia_p90).

proxy_sectorial: Referencia empírica del sector (tabla referencia_proxy_sectorial). Calibrado sobre SUSESO 2015-2022.

w: Peso del proxy según nivel de confiabilidad determinado por los persona-meses del período analizado.



Nivel

Umbral persona-meses

Peso w (proxy)

Interpretación

ALTA

≥ 2.000 p-m

0.15

Datos propios predominan

MEDIA

≥ 1.000 p-m

0.40

Balance datos/proxy

BAJA

≥ 500 p-m

0.60

Proxy predomina

MÍNIMA

< 500 p-m

0.80

Proxy casi exclusivo

p_base se recorta al rango [0.001, 0.050] para asegurar valores computacionalmente estables y metodológicamente razonables.



6.2 Calibración de α₀ por bisección (MT Cap. 5.3)

α₀ es el término independiente del predictor Z que calibra la escala de probabilidad del evento al nivel basal observado en la organización. La MT prescribe bisección numérica (no ML):

Intervalo de búsqueda: [-20, 5] — rango que cubre desde probabilidades muy bajas hasta muy altas.

Tolerancia: 1×10⁻⁶ — garantiza precisión en 6 decimales.

Máximo de iteraciones: 200.

Función objetivo: ejecutar simulación ABM completa y calcular p_evento_promedio = eventos_totales / (agentes × meses).

Condición de parada: |p_evento_promedio - p_base| < tolerancia.

Advertencia de rendimiento: La bisección ejecuta hasta 200 simulaciones ABM completas. Para una organización de 500 trabajadores, cada iteración demanda 1-3 segundos, resultando en latencias de 3-10 minutos. Esta operación debe ejecutarse de forma asíncrona (worker background) y sus resultados cachearse en la tabla calibracion.




7. Procesamiento Normativo CEAL-SM/SUSESO

El módulo ceal_sm_processor.py implementa el procesamiento completo del cuestionario CEAL-SM conforme al Manual SUSESO 2023. Acepta archivos CSV o XLSX exportados desde la plataforma SUSESO y produce resultados normativos trazables por dimensión.



7.1 Estructura del cuestionario

El CEAL-SM consta de 54 ítems distribuidos en 12 dimensiones:

Cód.

Dimensión

Ítems

Escala

Lím. Bajo

Lím. Medio

Riesgo alto si...

CT

Carga de Trabajo

3

0–4

≤1

≤4

>4 (máx. 12)

EM

Exigencias Emocionales

3

0–4

≤1

≤5

>5 (máx. 12)

DP

Desarrollo Profesional

3

0–4

≤1

≤5

>5 (máx. 12)

RC

Reconocimiento

8

0–4

≤4

≤9

>9 (máx. 32)

CR

Conflicto de Rol

3

0–4

≤2

≤5

>5 (máx. 12)

QL

Calidad del Liderazgo

4

0–4

≤2

≤7

>7 (máx. 16)

CM

Compañerismo

4

0–4

=0

≤4

>4 (máx. 16)

IT

Inseguridad Condic. Trabajo

3

0–4

≤2

≤5

>5 (máx. 12)

TV

Equilibrio Trabajo-Vida

3

0–4

≤2

≤5

>5 (máx. 12)

CJ

Confianza/Justicia

7

0–4

≤7

≤12

>12 (máx. 28)

VU

Vulnerabilidad

6

1–4*

≤6

≤11

>11 (máx. 24)

VA

Violencia/Acoso

7

0–4

=0

≤14

>14 (máx. 28)

* VU utiliza escala 1–4 en lugar de 0–4 (Manual CEAL-SM pág. 27).



7.2 Cálculo del puntaje del Centro de Trabajo (CT)

La regla de puntaje por dimensión (Manual pág. 31) asigna:

+2 puntos si ≥50% de trabajadores en riesgo ALTO.

+1 punto si ≥50% de trabajadores en riesgo MEDIO.

-2 puntos si ≥50% de trabajadores en riesgo BAJO (factor protector).

0 puntos en cualquier otro caso.

El puntaje total del CT es la suma algebraica de los 12 puntajes dimensionales. La clasificación del CT (Manual Tabla 4, pág. 31) es: Riesgo BAJO si puntaje ≤ 1; Riesgo MEDIO si 2 ≤ puntaje ≤ 12; Riesgo ALTO si puntaje ≥ 13.



7.3 Niveles de granularidad

Nivel 1 (obligatorio): Análisis global del CT. Solo requiere las 54 columnas de ítems.

Nivel 2: Análisis por ocupación (columna TEA2, clasificación CIUO 08.cl). Mínimo 3 respuestas por grupo para anonimato.

Nivel 3: Análisis por unidad geográfica (TEA1) y departamento (TEA3). Mínimo recomendado de 26 respuestas por unidad (Manual pág. 18).



7.4 Brecha metodológica identificada: conversión de escala

Brecha crítica: abm_service.py → _obtener_df_ceal_organizacion() lee puntajes dimensionales agregados (ej: ct_puntaje puede valer 0–12) desde la tabla ceal_sm_respuesta y aplica la transformación '5 - valor' asumiendo escala 0–4. Esta conversión es metodológicamente incorrecta y produce valores fuera de rango. La solución es extraer los puntajes por ítem individual (columnas QD1, QD2... desde el archivo fuente) antes de la transformación.




8. Personalización de Pesos IEP por Organización

El módulo pesos_personalizacion.py implementa un mecanismo de personalización bayesiana que combina los pesos IEP calibrados a nivel nacional (ML, N=1.049.887) con los datos locales de la organización (CEAL-SM propio). Este mecanismo es análogo al cálculo de p_base: a mayor volumen de datos propios, menor peso al modelo nacional.



8.1 Fórmula de combinación

pesos_finales[dim] = β × pesos_ML[dim] + (1 - β) × pesos_locales[dim]

Donde β es el peso asignado al modelo ML nacional, determinado por el nivel de confianza según N respuestas CEAL-SM de la organización:

Nivel

N respuestas CEAL-SM

β (peso ML)

Interpretación

ALTA

≥ 200 respuestas

0.30

70% peso datos locales

MEDIA

≥ 100 respuestas

0.50

Balance 50/50

BAJA

≥ 50 respuestas

0.70

70% peso ML nacional

MÍNIMA

< 50 respuestas

0.90

90% peso ML nacional



8.2 Métodos de cálculo de pesos locales

Con GHQ-12 disponible (columna resultado_salud, GHQ12 o ghq12): correlación de Pearson (valor absoluto) entre cada dimensión IEP y el score de salud mental. Normalizado a suma = 2.815.

Sin GHQ-12 (caso habitual): varianza de cada dimensión como proxy de discriminabilidad. Dimensiones con mayor varianza reciben mayor peso. Normalizado a suma = 2.815.



Brecha de implementación: SimuladorOrganizacion.inicializar() recibe pesos_iep como parámetro pero incluye un TODO y no los transfiere a los AgenteTrabajador. Los agentes siempre usan los defaults MT. Corrección requerida en Sprint 3.




9. Módulo de Micropulsos: Vigilancia Continua

Los micropulsos constituyen el mecanismo de vigilancia continua entre ciclos bienales CEAL-SM. Consisten en encuestas breves (8–10 ítems de las 5 dimensiones clave: TV, RC, VU, EM, CJ) enviadas mensualmente por correo electrónico a los trabajadores con tokens únicos de respuesta. Sus resultados actualizan las dimensiones del ABM con factor α=0.60 (60% datos reales, 40% modelo).



9.1 Flujo del ciclo de micropulsos

Configuración: La organización define frecuencia (mensual/quincenal), día de envío (1–28) y dimensiones priorizadas.

Carga de trabajadores: CSV con columna email. Cada trabajador se anonimiza con hash SHA-256(email + organizacion_id), produciendo hash_id de 16 caracteres.

Selección de preguntas: Banco de 24 preguntas estructurado (2 por dimensión clave). Las preguntas protectoras (escala invertida) se marcan con protector=True.

Programación: Se registra la programación con fecha_programada, preguntas seleccionadas aleatoriamente por dimensión, y fecha_cierre = fecha_programada + 7 días.

Envío: Generación de tokens únicos (secrets.token_urlsafe(32)) y links personalizados. [PENDIENTE: integración SMTP real].

Respuesta: Endpoint público /micropulsos/responder/{token}. Verifica validez del token (no usado, no expirado). Invierte escala para preguntas protectoras: valor_procesado = 5 - valor_original.

Cierre y agregación: Calcula promedios por dimensión con mínimo de 5 respuestas para garantizar anonimato estadístico.

Integración ABM: dim_real = 0.60 × micropulso + 0.40 × dim_abm.



9.2 Banco de preguntas (seed data)

El banco inicial contiene 24 preguntas cobriendo las 12 dimensiones, con clasificación temporal (aguda/crónica/mixta) y marcador de factor protector. Ejemplo de preguntas agudas que capturan deterioro reciente:

VA: 'En el último mes, recibí comentarios descalificadores o humillantes en mi lugar de trabajo.'

VU: 'En el último mes, sentí que no había nada que yo pudiera hacer para mejorar mi situación.'

TV: 'Logro mantener un equilibrio razonable entre mi vida laboral y personal.' [protector=True]



Brechas críticas micropulsos: 1) SMTP es mock (logger.info sin envío real). 2) centro_costo_id se persiste como NULL en respuesta y agregados, rompiendo el análisis por centro. 3) Ausencia de scheduler automático. Estas tres brechas bloquean la propuesta de valor de monitoreo continuo.




10. Gestión Normativa del Ciclo de Vigilancia

El módulo gestion_service.py implementa el ciclo de cumplimiento normativo prescrito por el Protocolo MINSAL 2022 y la Ley 21.643. La gestión cubre cinco entidades principales:



10.1 Entidades del ciclo

Comité de Aplicación (CdeA)

Órgano bipartito (empleador + trabajadores) que gestiona el proceso de medición y las medidas de intervención. El sistema registra constitución, miembros (titular/suplente, empleador/trabajador), actas (constitución, ordinaria, extraordinaria, cierre) y vigencia.

Grupos de Discusión

Sesiones participativas de análisis de resultados CEAL-SM. El sistema registra fecha, N participantes, moderador, temas analizados, conclusiones y propuestas de medidas.

Medidas de Intervención

Prescritas por la OAL en base a los resultados CEAL-SM. Cada medida tiene dimensión objetivo, plazos en tres etapas (corto=180 días, mediano=270 días, largo=360 días), responsable, estado (propuesta→prescrita→ejecución→verificada→cerrada) y evidencia de cumplimiento. El historial de cambios de estado se registra en medida_historial.

Ciclo de Vigilancia

Estructura que agrupa todas las actividades de un ciclo bienal: CEAL-SM → grupos de discusión → comité → medidas → verificaciones → reevaluación. Para organizaciones con riesgo ALTO, el sistema genera automáticamente 5 hitos normativos al iniciar el ciclo.

Hitos Normativos

Calendario de obligaciones con fecha requerida, estado (pendiente/cumplido) y evidencia. Tipos: prescripcion_medidas (día 15), verificacion_corto (día 180), verificacion_mediano (día 270), verificacion_largo (día 360), reevaluacion (día 730).



10.2 Sistema de alertas

El catálogo de tipos de alerta (tabla tipo_alerta) define cinco alertas operacionales con plazos de respuesta:

ID

Nivel

Condición

Plazo respuesta

a1_r3

Alta

Estado R3 activo (deterioro sedimentando)

72 horas

a2_r4

Crítica

Estado R4 activo (expresión normativa)

24 horas

a3_prescripcion

Alta

Riesgo alto + >15 días sin prescripción OAL

120 horas

a4_verificacion

Media

>360 días sin verificación de medidas

360 horas

a5_ceal

Baja

<90 días para nueva aplicación CEAL-SM

720 horas

Módulo ausente: alertas_service.py (función generar_alertas_para_organizacion()) no existe en el repositorio. El endpoint POST /alertas/generar lanza ImportError en runtime. Es la brecha más urgente para el MVP.




11. Módulo de Retorno sobre la Inversión (ROI)

El módulo roi_service.py implementa un modelo de cuantificación de costos invisibles del riesgo psicosocial en cinco componentes. Su diseño sigue cuatro principios: (i) usar solo datos disponibles en el sistema, (ii) estimaciones conservadoras (percentil 25 de efectividad), (iii) declarar explícitamente los supuestos, y (iv) trazabilidad a fuentes normativas y científicas.



11.1 Componentes del ROI

Componente

Fuente base

Fórmula simplificada

Ponderador

Cotización DS 67

DS 67 + siniestralidad

Masa_salarial × Δtasa × FAP_cotización × E_min × P_det

1.00

Ausentismo laboral

Alvarado et al. 2023

N × prev_aus × días_aus × VDT2 × 12 × FAP × E_min × P_det

1.00

Presentismo

Alvarado et al. 2023

N × prev_pres × días_pres × VDT2 × 0.30 × 12 × FAP × E_min × P_det

0.50*

Rotación personal

SHRM + literatura

N × tasa_rot × salario_anual × costo_reemplazo × FAP × E_min × P_det

0.70*

Accidentes trabajo

ISL + WHO/ILO 2021

N × tasa_acc × costo_accidente × FAP × E_min × P_det

0.80*

* Ponderadores menores a 1.0 reflejan mayor incertidumbre empírica en el contexto chileno o carácter de costo revelado (no evitado directo).



11.2 Parámetros empíricos clave

prev_ausentismo = 0.23 (prevalencia mensual), días_ausentismo = 6.7 | FAP_ausentismo = 0.10 (Alvarado et al. 2023).

prev_presentismo = 0.55, días_presentismo = 5.1 | FAP_presentismo = 0.19.

E_min = 0.30 (efectividad mínima de intervención, percentil 25 de la distribución).

P_deterioro: 0.22 (global) o 0.38 (sectores críticos: salud, educación, administración pública).

VDT2 = salario_mensual × 1.24 / 22 (Valor Día Trabajo con carga social, Ley 16.744).

costo_accidente = $2.100.000 CLP (ISL).



Brecha comercial crítica: La tabla datos_economicos_organizacion (masa_salarial_anual) no tiene endpoint de carga. Sin este dato, el modelo usa salario_mensual = $500.000 hardcoded para todos los componentes, produciendo ROI artificialmente subestimado. Solución: crear POST /organizaciones/{id}/datos-economicos en Sprint 2.




12. Esquema de Base de Datos

El esquema relacional de VoxMi consta de 35 tablas organizadas en 8 grupos funcionales. init_db.py es el Único Punto de Verdad (SSOT) del DDL. Existe una versión alternativa en schema_voxmi.sql con nombres de tablas distintos (empresa vs organizacion, simulacion_abm vs simulacion) que debe ser deprecada.



Grupo / Tablas principales

Contenido

Relaciones clave

Dominio (2 tablas)

organizacion, centro_costo

organizacion → todos los módulos

Calibración (1)

calibracion (p_base, α₀, nivel_confiabilidad, peso_w)

organizacion → calibracion → simulacion

Simulación (2)

simulacion, evolucion_mensual (IRC, IRA, IGR, IEP, ΔIEP, estado, alertas)

simulacion → evolucion_mensual

Referencias (5)

referencia_sector, referencia_proxy_sectorial, referencia_perfil, referencia_benchmark, referencia_distribucion_perfiles

Tablas lookup; seed data incluido

CEAL-SM (5)

ceal_sm_aplicacion, ceal_sm_dimension_normativo, ceal_sm_factor_protector, ceal_sm_unidad_normativo, ceal_sm_respuesta

aplicacion → dimensiones/factores/unidades/respuestas

Siniestralidad / Económico (3)

parametros_siniestralidad, datos_siniestralidad_empresa, datos_economicos_organizacion

organizacion → siniestralidad/económico → ROI

Gestión (8)

comite_aplicacion, comite_miembro, acta_comite, grupo_discusion, medida_intervencion, medida_historial, ciclo_vigilancia, etapa_ciclo, hito_normativo

organizacion → comite/ciclo → medidas/hitos

Micropulsos (6)

banco_preguntas, config_micropulso, trabajador, programacion_micropulso, link_micropulso, respuesta_micropulso, micropulso_agregado

organizacion → config → programacion → links/respuestas → agregados

IAM (4)

rol, usuario, oal, oal_afiliada

usuario → rol; usuario → organizacion/oal

Alertas (2)

tipo_alerta, alerta

organizacion → alerta → tipo_alerta




13. Seguridad y Autenticación

13.1 Modelo de roles

El sistema implementa control de acceso basado en roles (RBAC) con tres niveles:

super_admin_oal (nivel 100): Acceso completo a todas las organizaciones afiliadas. Puede listar organizaciones, prescribir medidas, generar alertas y acceder al reporte consolidado OAL.

admin_empresa (nivel 50): Acceso restringido a su propia organización. Gestiona CEAL-SM, micropulsos, comité y ciclo de vigilancia.

comite_aplicacion (nivel 20): Acceso operativo. Registra actas, confirma hitos, responde micropulsos.



La verificación de pertenencia a organización se realiza en cada endpoint mediante la comparación current_user['organizacion_id'] vs. el parámetro organizacion_id de la solicitud. Los usuarios OAL pueden acceder a cualquier organización afiliada mediante la tabla oal_afiliada.



13.2 Gestión de tokens JWT

El sistema usa JWT con dos tipos de tokens:

Access Token: Payload incluye sub (user_id), rol, org_id, exp (8 horas). Firmado con HS256.

Refresh Token: Payload incluye sub y exp (7 días). Se persiste en la tabla usuario (columna refresh_token) y se valida en BD antes de emitir nuevo access token.



13.3 Brechas de seguridad críticas identificadas

Brecha 1 — SHA-256 sin salt: auth.py usa hashlib.sha256(password.encode()).hexdigest() sin salt. Es vulnerable a rainbow tables y ataques de diccionario. passlib[bcrypt] ya está en requirements.txt pero no se usa. Solución: reemplazar hash_password() por pwd_context.hash() con passlib CryptContext.

Brecha 2 — Logout vacío: El endpoint POST /auth/logout retorna success sin anular el refresh_token en BD. El token sigue siendo válido 8 horas post-logout. Para datos de salud mental ocupacional, esto constituye un riesgo de seguridad inaceptable. Solución: UPDATE usuario SET refresh_token=NULL WHERE id=user_id.

Brecha 3 — JWT_SECRET_KEY insegura: El valor por defecto 'voxmi-secret-key-change-in-production' se usa si la variable de entorno JWT_SECRET_KEY no está definida. Solución: generar secreto aleatorio al startup o levantar ValueError si no está configurada.




14. Plan de Corrección para MVP Funcional

Con base en la auditoría técnica realizada, se identifican las correcciones prioritarias organizadas en 4 sprints de trabajo. El tiempo estimado es de 5 semanas para alcanzar un estado MVP vendible.



Sprint

Correcciones

Esfuerzo

Prioridad

Sprint 1 Seguridad (1 sem)

1) bcrypt en auth.py | 2) Logout real (anular refresh_token) | 3) JWT_SECRET_KEY obligatorio | 4) WAL mode SQLite | 5) Limpiar imports main.py

~3 días

Bloqueante (seguridad)

Sprint 2 Módulos ausentes (2 sem)

1) Crear alertas_service.py con reglas R3/R4/prescripción/verificación | 2) Integrar SMTP real (SendGrid/SES) | 3) POST /organizaciones/{id}/datos-economicos | 4) Corregir centro_costo_id=None en micropulsos | 5) APScheduler para envío automático

~7 días

Bloqueante (funcional)

Sprint 3 Correcciones metodológicas (1 sem)

1) Corregir _obtener_df_ceal: usar ítems individuales | 2) Propagar pesos_iep a AgenteTrabajador | 3) Eliminar duplicado clase AgenteTrabajador | 4) P_deterioro dinámico desde estado_riesgo_ct | 5) Validar N≥26 en endpoint CEAL-SM

~5 días

Alta (calidad)

Sprint 4 Calidad y schema (1 sem)

1) Deprecar schema_voxmi.sql | 2) Agregar hora_envio y evidencia al DDL | 3) Corregir query oal_afiliada | 4) Implementar PDF con reportlab | 5) Tests unitarios clasificar_estado() y calcular_roi()

~5 días

Media (calidad)




15. Glosario de Términos

Término

Definición

ABM

Modelo Basado en Agentes (Agent-Based Model). Enfoque de simulación computacional donde cada entidad (trabajador) es modelada como agente autónomo con reglas propias de actualización de estado.

α₀ (alpha0)

Término independiente del predictor Z. Calibrado por bisección para que la tasa de eventos simulada iguale la tasa observada (p_base) de la organización.

CEAL-SM

Cuestionario de Evaluación de Ambientes Laborales de Salud Mental, instrumento oficial SUSESO 2023. 54 ítems, 12 dimensiones, escala 0–4 (excepción VU: 1–4).

CT

Centro de Trabajo. Unidad de análisis normativa del CEAL-SM. El puntaje del CT determina el nivel de riesgo de la organización.

DS 67

Decreto Supremo 67 (Ley 16.744). Regula las cotizaciones diferenciadas por siniestralidad laboral en Chile.

ΔIEP

Variación del IEP respecto al baseline organizacional propio. Métrica operacional VoxMi (Proposición P8 MT TRL3 v6.0).

FAP

Fracción Atribuible Poblacional. Proporción del costo total atribuible al riesgo psicosocial. Parámetro empírico del módulo ROI.

IGR

Índice Global de Riesgo. Combinación ponderada de IRC e IRA. IGR(t) = 0.65·IRC(t) + 0.35·IRA(t).

IEP

Índice de Exposición Psicosocial. Índice observacional que agrega las 7 dimensiones IEP con pesos calibrados. Escala [0,4].

IRC

Índice de Riesgo Crónico. Acumula presión dimensional estructural con memoria larga (γ_c=0.12).

IRA

Índice de Riesgo Agudo. Responde rápidamente a exposiciones puntuales (γ_a=0.20).

OAL

Organismo Administrador de la Ley 16.744. Las mutuales (ACHS, IST, Mutual) en su rol de supervisión del programa de vigilancia psicosocial.

p_base

Probabilidad basal mensual de evento de salud mental en la organización. Calculada mediante combinación bayesiana de datos propios y proxy sectorial.

Proposición P8

Principio metodológico que establece ΔIEP (relativo al baseline propio) como la métrica operacional de VoxMi, evitando comparaciones inter-organizacionales descontextualizadas.

Proxy sectorial

Tasa de referencia sectorial para p_base_mensual, calibrada sobre datos SUSESO 2015-2022.

R1–R5

Reglas de gestión del MT Cap. 11. Clasifican el estado organizacional desde Equilibrio sistémico (R1) hasta Recuperación en curso (R5).

ROI

Retorno sobre la Inversión. Cuantificación del ahorro potencial en costos invisibles del riesgo psicosocial (cotización, ausentismo, presentismo, rotación, accidentes).

SSOT

Single Source of Truth (Único Punto de Verdad). Principio de arquitectura que establece una sola fuente autorizada para cada tipo de dato. init_db.py es el SSOT del DDL.

TEA1/2/3

Tipología de Estrato de Análisis. Columnas de segmentación del CEAL-SM: TEA1=unidad geográfica, TEA2=ocupación, TEA3=departamento.

TRL3

Technology Readiness Level 3. Nivel de madurez tecnológica en que se encuentra documentada la metodología VoxMi.

VDT2

Valor Día Trabajo. Costo diario del trabajo con carga social: salario_mensual × 1.24 / 22 (Ley 16.744).

Wc / Wa

Vectores de pesos para IRC (crónico) y IRA (agudo). Normalizados a suma=1.0. Determinados por clasificación temporal de dimensiones (CRÓNICO/AGUDO/MIXTO).



	Abril 2026 | VoxMi ABM	Página 2