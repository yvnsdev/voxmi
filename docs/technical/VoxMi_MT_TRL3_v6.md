VoxMi ABM

Memoria Técnica TRL3 · Versión 5.0

 

Marco Técnico Consolidado del Sistema de Vigilancia Continua

Indicadores · Arquitectura · Reglas de Gestión · Parámetros · Correcciones

 

 

Autor

Hary Francisco Donoso López

Investigador Independiente · Santiago, Chile

ORCID: 0009-0003-0429-2506  ·  haryfran1@gmail.com

 

Documento de uso interno — Versión 5.0 · Marzo 2026







1. Propósito, Alcance y Versiones

 

Este documento es la Memoria Técnica consolidada del sistema VoxMi ABM v4.13. Reúne en un único cuerpo los contenidos de la MT TRL3 v3.0 (código limpio y operacional) y la MT TRL3 v4.0 (marco conceptual y reglas de gestión), incorpora los desarrollos conceptuales de la sesión del 11 de marzo de 2026 —incluyendo las proposiciones P6, P7 y P8 completadas y la nomenclatura IEP definitiva— y cierra los pendientes técnicos de versiones anteriores.

VoxMi es un sistema de vigilancia continua de riesgo psicosocial organizacional basado en modelamiento basado en agentes (ABM). Su propósito es detectar deterioro psicosocial concentrado en centros de costo antes de que se manifieste clínicamente, entregando información oportuna, granular y fundada empíricamente para apoyar la toma de decisiones en gestión de salud mental organizacional.

VoxMi no reemplaza el instrumento normativo obligatorio (CEAL-SM/SUSESO). No prescribe intervenciones. No diagnostica condiciones de salud. Informa. El gestor decide.

 

Versión

Fecha

Contenido principal

v3.0

Marzo 2026

Código limpio y operacional ABM v4.13. Siete módulos principales.

v4.0

Marzo 2026

Marco conceptual, 8 proposiciones base, 5 reglas de gestión.

v5.0 (este doc)

Marzo 2026

Consolidación completa. Nomenclatura IEP definitiva. P6, P7, P8 finales.

 




2. Decisión de Nomenclatura: ICV → IEP

 

A partir de esta versión, el constructo denominado ICV (Índice de Clima de Trato/Vulnerabilidad) en versiones anteriores se denomina IEP (Índice de Exposición Psicosocial) en todos los planos del sistema — técnico, científico y comercial. Esta decisión es definitiva e irreversible.

Fundamento

IEP nombra con precisión lo que el constructo mide: la exposición a condiciones de trabajo que son precursoras de daño a la salud mental, con anclaje en la correlación empírica con GHQ-12 (r=0.49, N=768.505).

ICV era un nombre parcialmente descriptivo sin anclaje en el lenguaje normativo chileno vigente.

IEP es coherente con el lenguaje del Protocolo de Vigilancia SUSESO 2023 y reconocible para auditores, médicos del trabajo e inspectores.

Alcance de la migración

La migración de nomenclatura en el código cubre: CalculadorICV → CalculadorIEP, PESOS_ICV → PESOS_IEP, UMBRAL_ICV_VA/AR → UMBRAL_IEP_VA/AR, y todas las variables icv → iep en clases, DataFrames y docstrings. En esta MT el símbolo IEP se usa en toda la documentación; el código TRL3 v3.0 todavía usa ICV internamente — la migración es pendiente técnico del roadmap.

 




3. Arquitectura del Sistema de Indicadores

 

El sistema opera sobre dos ramas paralelas e independientes que nacen de las mismas dimensiones CEAL-SM pero procesan la información de manera distinta y cumplen roles distintos.

3.1 Rama Dinámica: IRC → IRA → IGR → Z → p_evento

Modela la acumulación interna de presión psicosocial del agente. Opera sobre las 12 dimensiones CEAL-SM completas. Produce los indicadores mecanísticos del sistema.

IRC (Índice de Riesgo Crónico): acumula presión de dimensiones estructurales con memoria larga (γc=0.12, half-life≈5.8 meses). Responde a RC, CT, QL, CJ, DP, TV con pesos Wc.

IRA (Índice de Riesgo Agudo): acumula presión de dimensiones reactivas con memoria corta (γa=0.20, half-life≈3.5 meses; γa=0.28 para VA/CR). Incorpora componente estocástico ε~N(0,σ²), σ=0.015.

IGR (Índice Global de Riesgo): IGR(t) = 0.65·IRC(t) + 0.35·IRA(t). Hereda ambas temporalidades. Alimenta directamente el predictor Z.

Z (predictor de evento): Z = β₁·IGR + β₂·MA_k(IRC) + β₃·IRA_peak = 1.2·IGR + 1.6·MA₃(IRC) + 1.0·IRA_peak. La media móvil IRC (últimos 3 meses) tiene el mayor peso.

p_evento: P(L=1) = σ(α₀ + Z - η). Probabilidad mensual de evento de salud mental, calibrada contra p_base sectorial mediante bisección de α₀.

3.2 Rama Observacional: Dimensiones CEAL-SM → IEP

Calcula el estado de exposición psicosocial observable del trabajador. Opera sobre 7 de las 12 dimensiones CEAL-SM — las de mayor correlación con GHQ-12. Regla de oro (MT Cap.14): el IEP lee el output del ABM pero NO retroalimenta el ABM.

Dim

Descripción

Peso IEP

Tipo

VU

Vulnerabilidad

0.700

Directa (normaliz. percentil)

RC

Reconocimiento

0.418

Invertida (4 – dim)

CJ

Confianza/Justicia

0.403

Invertida (4 – dim)

TV

Equilibrio trabajo-vida

0.348

Directa

CT

Carga de trabajo

0.346

Directa

EM

Exigencias emocionales

0.313

Directa

QL

Calidad del liderazgo

0.287

Invertida (4 – dim)

IEP = [Σ (w_j · dim_j_transformada)] / 2.815. Umbrales poblacionales: P70=2.371 (verde/amarillo), P85=2.615 (amarillo/rojo). N=768.505 trabajadores, CEAL-SM 2023.

3.3 Relación temporal entre ramas

El IEP adelanta al IGR en aproximadamente 4 quincenas (2 meses). El IEP reacciona inmediatamente porque es una fotografía directa sin memoria. El IGR reacciona con rezago porque IRC e IRA tienen inercia acumulativa.

IEP subiendo + IGR todavía estable → deterioro reciente y superficial, máxima ventana preventiva. Exclusiva de VoxMi: invisible para el instrumento normativo bienal.

IEP elevado + IGR en ascenso → deterioro confirmándose estructuralmente, ventana de intervención reduciéndose.

IEP descendente + IGR todavía elevado → intervención actuando, inercia del sistema requiere tiempo para disiparse (desfase 4 quincenas esperado).

 




4. Parámetros Globales del Sistema

 

4.1 Vectores de pesos Wc y Wa

Derivados de la clasificación temporal de cada dimensión (crónico / mixto / agudo). Normalizados a suma exacta = 1.0. Ajuste v4.13: VA Wc 0%→4%, Wa 17.5%→13.5%. Pendiente calibración empírica en TRL5.

Dim

Descripción

Wc

Wa

Perfil temporal

RC

Reconocimiento

0.1488

0.0624

Crónico

CT

Carga de trabajo

0.1190

0.0624

Crónico/mixto

QL

Calidad liderazgo

0.1190

0.0624

Crónico

CJ

Confianza/Justicia

0.1296

0.0998

Mixto

DP

Desarrollo profesional

0.0797

0.0374

Crónico puro

TV

Equilibrio trabajo-vida

0.0893

0.0873

Mixto

CM

Compañerismo

0.0797

0.0624

Mixto

IT

Inseguridad trabajo

0.0797

0.0624

Mixto

VU

Vulnerabilidad

0.0499

0.0998

Agudo (reclasif. v4.13)

VA

Violencia/Acoso

0.0384

0.1403

Agudo F6

EM

Exigencias emocionales

0.0336

0.1237

Agudo

CR

Conflicto de rol

0.0336

0.0998

Agudo

4.2 Parámetros dinámicos del núcleo (MT Cap.4.3)

Parámetro

Valor

Descripción

γc

0.12

Disipación IRC. Half-life ≈ 5.8 meses.

γa

0.20

Disipación IRA base. Half-life ≈ 3.5 meses.

γa (VA/CR)

0.28

Disipación IRA para VA y CR. Ajuste v4.13.

α

0.08

Sensibilidad a carga dimensional.

β

0.10

Efectividad de intervención/mitigación.

σ_IRA

0.015

Ruido estocástico ε ~ N(0, σ²) en IRA.

λ_IGR

0.65

Peso IRC en IGR. Peso IRA = 1 − λ = 0.35.

β₁_Z

1.2

Peso IGR en predictor Z.

β₂_Z

1.6

Peso MA_k(IRC) en predictor Z (mayor peso).

β₃_Z

1.0

Peso IRA_peak en predictor Z.

k_MA

3

Ventana media móvil IRC (meses).

σ_τ

0.20

Heterogeneidad individual η ~ N(0, σ_τ²).

cooldown

1 mes

Inelegibilidad completa post-evento (corrección C7).

4.3 Factores latentes ABM v4.13

Ecuación generadora de dimensiones: dim(i) = base(i) + Σ_k [β_k(i) · f_k] + σ_ruido · ε, donde f_k ~ U[0, σ_k]. Cada f_k es independiente.

Factor

σ_k

Dimensiones que afecta

F1

0.18

Bienestar Relacional: RC, CJ, QL, VU

F2

0.18

Exigencias: CT, EM, TV

F3

0.20

Compañerismo: CM, IT

F4

0.15

Desarrollo Profesional: DP

F5

0.22

Conflicto de Rol: CR (también RC, CJ, QL, VU con carga baja)

F6

0.15

Violencia/Acoso: VA únicamente (corrección C3)

σ_ruido idiosincrático = 0.10. Todas las dimensiones generadas acotadas a [1.0, 4.0] (corrección C5).

4.4 Proxies sectoriales p_base (SUSESO 2024)

Sector

p_base

Estado de validación

educacion

0.012618

✅ Validado TRL3

salud

0.014500

Pendiente validación

administracion_pub

0.014000

Pendiente validación

servicios

0.011000

Estimado

comercio

0.011000

Estimado

mineria

0.011000

Estimado

industria

0.008500

Estimado

otros

0.010000

Default conservador

4.5 Parámetros de validación organizacional (Demo DYNOR v4.0)

Organización de referencia para derivación empírica de umbrales IGR. Sector: servicios. Trabajadores: 215. Centros: 5. SEED: 42. Persona-meses: 2.600. Nivel confiabilidad: ALTA. p_base=0.008188. α₀=−5.2689. MAE=0.155.

 




5. PreprocesadorVOXMi (MT Cap.5)

 

Capa de inicialización organizacional. Calcula p_base y C_base antes de activar el ABM. Es la primera capa en el flujo de ejecución.

5.1 Cálculo de p_base

p_base = (1 − w) · p_obs + w · proxy_sectorial

p_obs = licencias_sm / persona_meses. El parámetro w controla el peso del proxy vs los datos propios de la organización según el volumen histórico disponible.

Nivel

Persona-meses

Rango w

Error estimado

ALTA

≥ 2.000

0.00 – 0.30

0.083

MEDIA

≥ 1.000

0.30 – 0.50

0.148

BAJA

≥ 500

0.50 – 0.70

0.239

MÍNIMA

< 500

0.70 – 0.90

0.300

5.2 C_base sectorial

Perfil inicial de condiciones cuando no hay CEAL-SM previo disponible (Opción C, MT Cap.5.3). Valores medios nacionales en escala 1-4: CT=2.40, EM=2.35, DP=2.55, RC=2.70, CR=2.10, QL=2.60, CM=2.65, IT=2.30, TV=2.45, CJ=2.60, VU=2.20, VA=1.25.

5.3 Calibración de α₀

α₀ se calibra por bisección (no Machine Learning) para que E[P(L=1)] ≈ p_base en condiciones de estado estacionario. Algoritmo: bisección en intervalo [−20, 5], tolerancia 1e-6, máximo 200 iteraciones. El valor resultante ancla el modelo probabilístico a la realidad empírica de la organización.

 




6. Núcleo Dinámico — Ecuaciones Centrales (MT Cap.4.2)

 

6.1 Normalización de carga dimensional

Antes de ingresar al núcleo dinámico, cada dimensión Likert [1,4] se normaliza: C_i = (dim_i − 1) / 3. Resultado garantizado C_i ∈ [0,1]. Corrección C4.

6.2 IRC — Índice de Riesgo Crónico

IRC(t) = clip[(1−γc)·IRC(t−1) + α·(Wc·C) − β·M, 0, 1]

Donde Wc·C es el producto punto entre el vector de pesos crónicos y el vector de carga normalizada. M es la intensidad de mitigación activa en el período.

6.3 IRA — Índice de Riesgo Agudo

IRA(t) = clip[(1−γa)·IRA(t−1) + α·(Wa·C) − β·M + ε, 0, 1]

γa = GAMMA_A_VA_CR (0.28) si CR o VA tienen carga > 0; GAMMA_A (0.20) en caso contrario. ε ~ N(0, σ_IRA²). Corrección C9. El agente actualiza IRA en dos pasos quincenal dentro de cada mes (Q1 → Q2).

6.4 IGR — Índice Global de Riesgo

IGR(t) = λ·IRC(t) + (1−λ)·IRA(t) = 0.65·IRC(t) + 0.35·IRA(t)

6.5 Predictor Z y p_evento

Z = β₁·IGR + β₂·MA_k(IRC) + β₃·IRA_peak = 1.2·IGR + 1.6·MA₃(IRC) + 1.0·IRA_peak

IRA_peak = max(IRA de las últimas 2 quincenas). MA₃(IRC) = media de IRC de los últimos 3 meses.

P(L=1) = σ(α₀ + Z − η_i), donde η_i ~ N(0, σ_τ²) es la heterogeneidad individual del agente, fija para cada agente durante toda la simulación. Cooldown duro: inelegibilidad de 1 mes post-evento (corrección C7).

6.6 Flujo de actualización por mes

Q1: Generar dims_q1. Actualizar IRA → ira_q1.

Q2: Generar dims_q2. Actualizar IRA → ira_q2 (estado IRA del mes).

Mensual: Calcular dims_promedio (Q1+Q2). Actualizar IRC mensual.

Calcular IGR sobre irc y ira_q2.

Calcular IEP sobre dims_q2 (7 dimensiones).

Calcular p_evento usando historial_irc y historial_ira_quincenas.

Sortear licencia binomial. Si licencia → activar cooldown.

 




7. Perfiles de Puesto y Demo Empresa X

 

7.1 Perfiles de puesto — valores base

Cada perfil define los valores base de las 12 dimensiones CEAL-SM, en escala [1,4]. Los factores latentes F1–F6 modulan estos valores quincenalmente.

Perfil

CT

EM

DP

RC

CR

QL

CM

IT

TV

CJ

VU

VA

oficina

2.10

2.20

2.50

2.80

2.00

2.60

2.70

2.30

2.50

2.70

2.10

1.20

terreno

2.90

2.70

2.30

2.30

2.30

2.50

2.40

2.50

2.40

2.40

2.80

1.40

callcenter

3.20

3.10

2.20

2.20

2.50

2.30

2.30

2.40

2.20

2.20

2.70

1.50

comercial

3.10

2.90

2.40

2.40

2.40

2.40

2.50

2.40

2.30

2.30

2.60

1.30

bodega

2.80

2.40

2.30

2.50

2.20

2.40

2.60

2.30

2.60

2.50

2.50

1.20

tecnico

2.70

2.50

2.40

2.60

2.10

2.50

2.50

2.40

2.50

2.60

2.40

1.20

atencion

2.50

2.60

2.40

2.70

2.20

2.60

2.60

2.40

2.40

2.70

2.30

1.30

7.2 Demo Empresa X — Estructura

Organización de demostración: 12 centros de costo (CC01–CC12), 300 trabajadores, 12 meses, seed=42. Intervenciones desde mes 4 en CC02 (0.15), CC05 (0.12) y CC04 (0.10).

ID

Perfil

N

Carga base

Notas

CC01

oficina

25

0.45

Centro de referencia bajo riesgo

CC02

terreno

40

0.70

⚠️ Intervenido desde mes 4 (β=0.15)

CC03

terreno

38

0.68

Alta carga, sin intervención

CC04

comercial

35

0.65

⚠️ Intervenido desde mes 4 (β=0.10)

CC05

callcenter

28

0.75

⚠️ Intervenido desde mes 4 (β=0.12)

CC06

bodega

30

0.55



CC07

tecnico

22

0.50



CC08

oficina

18

0.40



CC09

oficina

12

0.42



CC10

oficina

15

0.40



CC11

atencion

22

0.58



CC12

atencion

15

0.55



 




8. Resultados DYNOR v4.0 — Cuatro Escenarios

 

Corridos 4 escenarios en organización experimental DYNOR (215 trabajadores, 5 centros, 24 meses, seed=42, 20.640 registros totales). El modelo benchmark aplica un único umbral IEP absoluto (P70) al promedio organizacional mensual — sin granularidad por centro, sin detección temprana.

Escenario

DYNOR%

BM%

Mes mediano

ΔIEP_max mes 24

A — Crónico concentrado (2 centros)

100%

0%

1

+0.285

B — Shock agudo puro

100%

0%

3

+0.210

C — Deterioro distribuido (todos)

100%

100%

4

+0.370

D — Solo ruido estocástico

0%

0%

—

≈0.001

Fisher p=1.10×10⁻⁵⁹. Morris Sensitivity: DELTA_ALERTA μ*=41.54 (parámetro más influyente). Sensibilidad DYNOR vs Benchmark: Escenarios A y B son el territorio exclusivo de VoxMi — detecta lo que el instrumento normativo no puede ver.

8.1 Trayectoria de referencia — Escenario A

Mes

IGR

IEP

IEP > P70

Interpretación

1

0.185

2.400

66%

Deterioro reciente. IEP sobre P70. IGR todavía bajo ruido.

12

0.262

2.577

—

IGR aproximándose al umbral basal (0.264).

14

0.270

2.605

—

IGR sobre umbral alerta. IEP rozando P85.

16

0.276

2.643

>50% sobre P85

Nivel normativo. Regla R4 activa.

24

0.289

2.641

—

IGR crítico consolidado.

8.2 IGR basal (Escenario D — solo ruido)

Media IGR=0.2344, P75=0.2561, P90=0.2639. El P90 del escenario de solo ruido establece el umbral de referencia: IGR_BASAL_REF=0.264. Es el límite superior del espacio de variación esperada por estocásticidad nominal del sistema.

8.3 Umbrales IGR derivados empíricamente

Umbral

Valor

Significado operacional

IGR_BASAL_REF

0.264

P90 Escenario D. Límite superior del ruido nominal. Referencia de equilibrio sistémico.

IGR_ALERTA

0.265

Supera P90 basal durante 2 meses consecutivos. Presión acumulada por encima del ruido esperado.

IGR_CRITICO

0.275

Deterioro profundamente sedimentado. IEP ya con expresión normativa consistente en proporción elevada.

Estos umbrales son válidos para la organización experimental DYNOR (sector servicios, 2.600 persona-meses, confiabilidad ALTA). Cada organización requiere sus propios meses basales antes de que sean operacionales.

 




9. Correcciones Técnicas Incorporadas (v4.0 → v4.13)

 

ID

Módulo afectado

Descripción de la corrección

C1

CalculadorIEP

Eliminado multiplicador ×4 espúreo. IEP = numerador / SUMA_PESOS (2.815). Resultado ∈ [0,4] aprox.

C2

Semáforo

Redefinición de umbrales organizacionales: 21.4% (P_media_nacional, verde/amarillo), 34.0% (P70_org, amarillo/rojo).

C3

CARGAS_FACTORIALES

VU reclasificado desde F6 a F1 únicamente. VA solo carga en F6. Eliminadas cargas débiles espúreas.

C4

NucleoDinamico

Eliminado feedback loop IRC/IRA → generación de dimensiones. Normalización C_i=(dim−1)/3 garantiza C_i≥0.

C5

GeneradorFactoresLatentes

Todas las dimensiones generadas acotadas explícitamente a [1.0, 4.0].

C6

NucleoDinamico.calibrar_alpha0

α₀ calibrado por bisección contra p_base. Eliminada calibración ad hoc.

C7

AgenteTrabajador

Cooldown duro 1 mes post-evento: p_evento=0.0 durante inelegibilidad. Elimina sesgo de recurrencia inmediata.

C8

AgenteTrabajador

η_i ~ N(0, σ_τ²) en lugar de distribución Logística. Mayor coherencia teórica con modelo IRT.

C9

NucleoDinamico.actualizar_ira

γa especial (0.28) para VA/CR activado solo cuando carga dimensional > 0, no siempre.

 




10. Las Ocho Proposiciones Base del Sistema VoxMi

 

Las siguientes proposiciones constituyen el marco epistemológico y ético del sistema. Deben encabezar cualquier instancia de uso, capacitación o comunicación de VoxMi.

 

ID

Proposición

Estado

P1

VoxMi informa, no prescribe

✅ Validada

P2

VoxMi y CEAL-SM son complementarios en planos distintos

✅ Validada

P3

El IEP mide precursores de daño, no daño

✅ Validada

P4

El IGR mide presión acumulada del sistema, no riesgo individual

✅ Validada

P5

El IEP adelanta al IGR en aproximadamente 4 quincenas

✅ Validada

P6

Los umbrales IGR son organizacionalmente específicos

✅ Validada

P7

p_evento es propiedad emergente del IGR, no del IEP

✅ Validada

P8

La métrica operacional de VoxMi es ΔIEP relativo al baseline propio

✅ Validada

 

P1 — VoxMi informa, no prescribe

VoxMi produce señales de deterioro psicosocial basadas en un modelo computacional validado. No diagnostica condiciones de salud, no prescribe intervenciones, no reemplaza el juicio del profesional competente ni el instrumento normativo obligatorio. Su propósito es entregar la mejor información disponible para que quien debe decidir, decida con fundamento.

VoxMi informa. El gestor decide.

 

P2 — VoxMi y el CEAL-SM son instrumentos complementarios en planos distintos

El CEAL-SM certifica el nivel absoluto de riesgo psicosocial en un punto temporal reglamentario (cada 2 años), a nivel organizacional agregado. Responde: ¿cumple la norma SUSESO?

VoxMi detecta cambio en el estado de exposición de forma continua, mensual y granular por centro de costo. Responde: ¿está deteriorándose algún centro entre mediciones?

No son alternativos ni competidores. Son instrumentos que responden preguntas distintas en escalas de tiempo distintas.

 

P3 — El IEP mide precursores de daño a la salud mental, no daño

El IEP cuantifica la exposición a condiciones de trabajo que en la población chilena correlacionan con deterioro de salud mental (r=0.49, N=768.505, GHQ-12). Un IEP elevado no significa que el trabajador está dañado — significa que está expuesto a condiciones que históricamente se asocian con daño.

Esta distinción es crítica para el uso responsable del sistema. El IEP es una señal de riesgo, no un diagnóstico. Cruzar el umbral P85 activa la necesidad de revisión de condiciones — no de tratamiento.

 

P4 — El IGR mide presión acumulada del sistema, no riesgo individual

El IGR es una propiedad emergente del modelo dinámico que sintetiza la carga interna acumulada del centro de costo: IGR(t) = 0.65·IRC(t) + 0.35·IRA(t). No es un indicador de riesgo individual del trabajador ni tiene anclaje en una distribución poblacional externa.

Sus umbrales son propiedades empíricas del modelo derivadas de los cuatro escenarios DYNOR v4.0. Son organizacionalmente específicos e intransferibles sin recalibración.

 

P5 — El IEP adelanta al IGR en aproximadamente 4 quincenas

El IEP reacciona inmediatamente al deterioro de condiciones porque es una fotografía directa de las dimensiones CEAL-SM sin memoria. El IGR reacciona con rezago porque IRC e IRA tienen inercia acumulativa (half-life 5.8 y 3.5 meses respectivamente).

La brecha temporal IEP→IGR es la señal diagnóstica central de VoxMi: cuando el IEP sube pero el IGR todavía no, el sistema está en deterioro superficial recuperable. Cuando el IGR también sube, el deterioro se está volviendo estructural. Esta secuencia es la que el instrumento normativo bienal no puede detectar.

 




P6 — Los umbrales IGR son organizacionalmente específicos

A diferencia del IEP cuyos umbrales son poblacionales (P70 y P85 del CEAL-SM 2023), los umbrales del IGR se derivan del comportamiento basal de cada organización a través de la capa de preprocesamiento.

Esa capa establece la línea de base en dos dimensiones: (1) calibra p_base como combinación ponderada entre la tasa de licencias observada en la propia organización (p_obs) y el proxy sectorial SUSESO (p_proxy), con peso w que depende del volumen histórico de persona-meses disponibles; (2) inicializa las condiciones de carga dimensional usando valores medios nacionales por sector cuando no hay CEAL-SM previo disponible.

El umbral IGR=0.264 es válido para la organización experimental DYNOR (sector servicios, 2.600 persona-meses, confiabilidad ALTA). Cada organización requiere sus propios primeros meses de operación sin deterioro inducido para establecer su P90 basal antes de que los umbrales IGR sean operacionales.

 

P7 — p_evento es una propiedad emergente del IGR, no del IEP

p_evento es la probabilidad mensual de que un agente experimente un evento de salud mental: P(L=1) = σ(α₀ + Z − η), donde Z sintetiza el estado de carga presente (IGR, β₁=1.2), la tendencia crónica sostenida (MA_k IRC últimos 3 meses, β₂=1.6, mayor peso) y el peak de tensión aguda reciente (IRA_peak, β₃=1.0). El parámetro α₀ ancla el modelo a la tasa de licencias por salud mental SUSESO del sector productivo mediante calibración por bisección.

p_evento no es una predicción individual — es una propiedad emergente de la dinámica acumulativa del sistema. En la TRL3 actual el evento calibrado es la licencia por salud mental, por ser el único outcome psicosocial registrado sistemáticamente por SUSESO. La arquitectura admite recalibración hacia otros eventos (denuncias, rotación, ausentismo) cuando existan datos sectoriales que lo sustenten.

El IEP opera en una rama paralela e independiente: detecta los precursores de daño a la salud mental que el trabajador está experimentando. No alimenta Z ni modifica α₀. La relación entre IEP elevado y mayor riesgo de evento no es causal dentro del modelo — es una correlación de origen común, ya que ambos responden al deterioro de las mismas dimensiones CEAL-SM.

Cuando IGR e IEP suben simultáneamente, el sistema confirma el deterioro desde dos ángulos independientes — el mecanístico y el fenomenológico. Esa convergencia es la señal diagnóstica más robusta que VoxMi puede entregar.

 

P8 — La métrica operacional de VoxMi es ΔIEP relativo al baseline organizacional propio

VoxMi no evalúa el IEP contra umbrales poblacionales absolutos como criterio operacional de alerta — evalúa el cambio del IEP respecto al estado basal propio de la organización: ΔIEP_max(t) = IEP_max(t) − IEP_max_base.

Esta decisión resuelve un problema estructural de especificidad. Organizaciones con perfiles de alta carga estructural — terreno, callcenter — operan en condiciones nominales con IEP sobre P70 sin que eso indique deterioro real. Un sistema basado en umbral absoluto generaría falsas alarmas permanentes. ΔIEP elimina ese problema midiendo desviación respecto al propio estado basal.

El baseline interno se construye en los primeros 3 meses de operación sin deterioro inducido, usando seed=0 para separarlo del espacio experimental. Esos meses establecen IEP_max_base e IEP_org_base como referencias organizacionales propias — análogo a la calibración p_base de la capa de preprocesamiento, pero en el plano de la exposición declarada.

La alerta VoxMi se activa cuando ΔIEP_max ≥ 0.05 durante 2 meses consecutivos. El nivel crítico cuando ΔIEP_max ≥ 0.15. Ambos umbrales son relativos al baseline propio e intransferibles entre organizaciones sin recalibración.

La relación con el IGR es confirmatoria: ΔIEP detecta el cambio primero. Cuando el IGR supera su umbral basal en los meses siguientes, confirma que el deterioro se está sedimentando estructuralmente. La convergencia ΔIEP elevado sostenido + IGR sobre umbral es el criterio de mayor robustez diagnóstica del sistema.

 




11. Reglas de Gestión IEP/IGR

 

Las reglas traducen el comportamiento conjunto de IEP e IGR en señales accionables para el gestor. Principio rector: VoxMi informa. El gestor decide. VoxMi no prescribe, no diagnostica, no reemplaza al profesional competente ni al instrumento normativo.

 

Regla

Estado del sistema

Condición IEP

Condición IGR

Señal

R1

Equilibrio sistémico

IEP < P70

IGR < 0.264

🟢 Normal

R2

Deterioro superficial incipiente

IEP subiendo sobre P70

IGR < 0.264

🟡 Incipiente

R3

Deterioro en sedimentación

IEP sobre P70

IGR 0.264–0.275 (2m)

🟡 Sedimentando

R4

Expresión normativa consistente

IEP > P85 en >21.4%

IGR > 0.275

🔴 Normativo

R5

Recuperación en curso

IEP descendente

IGR todavía elevado

🔵 Recuperando

 

R1 — Equilibrio sistémico

Condición: IEP bajo P70 (2.371) + IGR bajo 0.264 + proporción de trabajadores en riesgo bajo 21.4%. El sistema no está acumulando presión ni expresando precursores de daño. Señal: El sistema opera dentro de parámetros normales. Indicación: monitoreo rutinario, sin intervención requerida.

R2 — Deterioro superficial incipiente

Condición: IEP subiendo sobre P70 + IGR todavía bajo 0.264. Las condiciones de trabajo se están deteriorando y el trabajador ya lo declara, pero la presión aún no se ha sedimentado. Esta es la ventana de intervención de mayor valor preventivo — exclusiva de VoxMi, invisible para el instrumento normativo bienal.

Señal VoxMi: El sistema muestra señales de deterioro incipiente. Se sugiere revisar las condiciones del centro con los responsables competentes.

R3 — Deterioro en sedimentación

Condición: IEP sobre P70 + IGR entre 0.264 y 0.275 sostenido 2 meses consecutivos. La presión acumulada superó la ventana de intervención temprana y está sedimentándose. La ventana de intervención eficiente se está cerrando.

Señal VoxMi: El sistema muestra deterioro en proceso de sedimentación. Se sugiere evaluar con los actores competentes la pertinencia de una intervención sostenida.

R4 — Deterioro con expresión normativa consistente

Condición: IEP sobre P85 (2.615) + proporción en riesgo elevado superior al 21.4% (crítico sobre 34.0%) + IGR sobre 0.275. El deterioro es avanzado y consistente con resultados que activarían medidas correctivas bajo el Protocolo SUSESO 2023 si fueran confirmados por la aplicación formal del CEAL-SM.

Señal VoxMi: El nivel detectado es consistente con resultados que activarían medidas correctivas bajo el Protocolo SUSESO 2023 si fueran confirmados por la aplicación formal del CEAL-SM. Se sugiere consultar con el organismo administrador.

R5 — Recuperación en curso

Condición: IEP con tendencia descendente sostenida + IGR todavía sobre 0.264. Las condiciones han mejorado y el trabajador ya lo declara, pero la presión acumulada aún no se ha disipado. Estado transitorio normal post-intervención.

Señal VoxMi: El sistema muestra señales de recuperación. Se sugiere sostener las intervenciones implementadas. El IGR tardará 4 quincenas adicionales en reflejar la mejora que el IEP ya está mostrando.

Regla Transversal — Tipo de presión orienta la revisión

Aplicable en R2, R3 y R4. El cociente IRC/IRA orienta el tipo de condiciones a examinar:

Condición

Tipo

Naturaleza

Intervención prioritaria

IRC > IRA

Crónica estructural

Sedimentada, lenta, sistémica

Liderazgo, reconocimiento, justicia, carga sostenida

IRA > IRC

Aguda reactiva

Reciente, rápida, identificable

Evento perturbador, exigencias emocionales, VA si activo

IRC ≈ IRA

Presión mixta

Acumulación con perturbación

Ambos ejes, prioridad por magnitud relativa

 




12. Módulos del Código TRL3 v3.0

 

El código VoxMi ABM TRL3 v3.0 está organizado en siete módulos principales. El archivo canónico es abm_final_tlr3.py, generado en Google Colab, versión limpia y operacional.

Módulo

Clase / Función

Responsabilidad

1. Parámetros

Constantes globales

Wc, Wa, γc/γa, α, β, SIGMA, PESOS_IEP, umbrales, perfiles base, proxies sectoriales.

2. Preprocesador

PreprocesadorVOXMi

Calcula p_base, nivel de confiabilidad, construye C_base sectorial.

3. Generador

GeneradorFactoresLatentes

Genera 12 dimensiones CEAL-SM por quincena usando 6 factores latentes. 7 perfiles de puesto.

4. Núcleo

NucleoDinamico

Ecuaciones IRC, IRA, IGR, Z, p_evento. Calibración α₀ por bisección.

5. Calculador IEP

CalculadorICV (→IEP)

Calcula IEP sobre 7 dimensiones. Semáforo individual y organizacional.

6. Agente

AgenteTrabajador

Estado interno. Ciclo mensual (2 quincenas). Cooldown. Historial IRC/IRA.

7. Simulador

SimuladorOrganizacion

Orquesta: preprocesar() → inicializar() → simular(N). Reporte ejecutivo.

12.1 Flujo de ejecución completo

org = SimuladorOrganizacion('Empresa', sector='servicios', seed=42)

org.definir_estructura(centros) — lista de dicts con id, nombre, n, perfil, carga_base

org.preprocesar(licencias_sm=N, persona_meses=M) — calcula p_base y calibra α₀

org.inicializar() — crea todos los agentes

df, df_resumen = org.simular(meses=24, intervenciones={...}, mes_inicio=4)

org.reporte_ejecutivo(df_resumen) — métricas consolidadas de cierre

 




13. Roadmap de Pendientes y Líneas de Desarrollo

 

13.1 Pendientes técnicos inmediatos (TRL3 → cierre)

#

Tarea

Estado

1

Renombre ICV → IEP en todo el código (clases, variables, docstrings, DataFrames)

PENDIENTE

2

Agregar constantes IGR_BASAL_REF=0.264, IGR_ALERTA=0.265, IGR_CRITICO=0.275 con documentación de origen empírico

PENDIENTE

3

Corregir semáforo motor.py y App.jsx: criterio normativo IEP (proporción ≥P85) + predictivo IGR (sobre umbral empírico)

PENDIENTE — chat de desarrollo

4

Subir cambios nomenclatura al repo GitHub voxmitech-max/voxmiABM

PENDIENTE

13.2 Publicación científica

#

Tarea

Estado

5

Envío paper DYNOR a CSP/FIOCRUZ

PENDIENTE

6

Depósito SciELO Preprints + obtención DOI

PENDIENTE

13.3 Líneas de desarrollo TRL5

Recalibración de umbrales IGR con datos reales de organizaciones en múltiples sectores productivos.

Validación empírica de proxies sectoriales p_base más allá de educación (único sector validado TRL3).

Extensión de p_evento hacia otros outcomes (denuncias, rotación, ausentismo) cuando existan datos SUSESO que lo sustenten.

Calibración empírica de vectores Wc y Wa — actualmente derivados de clasificación teórica temporal, pendiente validación en TRL5.

Formulario de micropulso para trabajadores como fuente de datos continua para el generador de factores latentes.

Validación de detección temprana con datos longitudinales reales de una organización cooperante.

 







15. Evidencia Empírica de Base del Sistema

 

Esta sección documenta el proceso analítico que origina los parámetros, pesos y decisiones arquitectónicas de VoxMi. Las fuentes son CEAL-SM 2023 (N=768.505), ISTAS-21 2020–2022 (N=281.382) y licencias por salud mental SUSESO 2015–2022 (62 registros agregados país). El notebook de referencia es ml_istas_ceal.py (Google Colab, 8.567 líneas).

 

15.1 Corpus de datos y volumen total procesado

Fuente

Año

Registros

Tipo

Uso en el sistema

CEAL-SM

2023

768.505

Encuesta individual

Pesos IEP, umbrales P70/P85, correlación GHQ-12

ISTAS-21

2020

46.713

Encuesta individual

Validación histórica, análisis factorial

ISTAS-21

2021

87.951

Encuesta individual

Validación longitudinal lead time

ISTAS-21

2022

146.718

Encuesta individual

Validación longitudinal lead time

Licencias SUSESO

2015–2022

62 (agregado país)

Tasa mensual sectorial

Proxies p_base, estimación ROI

TOTAL

2020–2023

1.049.887

Combinado

Fundamento empírico del sistema

 

15.2 Derivación de los pesos IEP

Los pesos del IEP no son teóricos — son el resultado de un análisis de correlación entre cada dimensión CEAL-SM y el puntaje GHQ-12 sobre los 768.505 registros CEAL-SM 2023. La correlación global r=0.49 entre el índice resultante y GHQ-12 establece el anclaje empírico del constructo.

La jerarquía resultante es: VU_vulnerabilidad (0.700) como dimensión con mayor poder predictivo de deterioro en salud mental, seguida por RC_reconocimiento (0.418), CJ_confianza/justicia (0.403), TV_equilibrio (0.348), CT_carga (0.346), EM_emocionales (0.313), y QL_liderazgo (0.287). Las dimensiones RC, CJ y QL se invierten en el cálculo porque su relación con GHQ-12 es protectora — mayor puntuación en reconocimiento, justicia y calidad del liderazgo se asocia con menor deterioro.

Dim

Descripción

Peso

Tipo

Relación con GHQ-12

VU

Vulnerabilidad

0.700

Directa (percentil)

Mayor VU → mayor riesgo

RC

Reconocimiento

0.418

Invertida (4−dim)

Mayor RC → menor riesgo (protector)

CJ

Confianza/Justicia

0.403

Invertida (4−dim)

Mayor CJ → menor riesgo (protector)

TV

Equilibrio trabajo-vida

0.348

Directa

Mayor TV → mayor riesgo

CT

Carga de trabajo

0.346

Directa

Mayor CT → mayor riesgo

EM

Exigencias emocionales

0.313

Directa

Mayor EM → mayor riesgo

QL

Calidad del liderazgo

0.287

Invertida (4−dim)

Mayor QL → menor riesgo (protector)

SUMA_PESOS_IEP = 2.815. Correlación IEP ~ GHQ-12: r=0.49, N=768.505. Fuente: CEAL-SM 2023 (ml_istas_ceal.py).

 

15.3 Validación de la estructura factorial F1–F6

El análisis factorial sobre ISTAS-21 2022 con 6 componentes verifica la coherencia de la estructura factorial F1–F6 implementada en CARGAS_FACTORIALES del ABM. El mapeo ISTAS→CEAL-SM es conceptual y factorial, no metodológicamente equivalente: ISTAS tiene 19 dimensiones con escalas distintas a las 12 dimensiones CEAL-SM. La homologación es una aproximación rigurosa, no una equivalencia directa.

Factor

Nombre VoxMi

Dimensiones con mayor carga (ISTAS homologadas a CEAL-SM)

F1

Bienestar Relacional

CLARIDAD_ROL, ESTIMA, RELACION_SUPERIORES, CALIDAD_LIDERAZGO → RC, CJ, QL, VU

F2

Exigencias

EXIGENCIAS_CUANTITATIVAS, EXIGENCIAS_EMOCIONALES, ESCONDER_EMOCIONES → CT, EM, TV

F3

Compañerismo

RELACION_COMPAÑEROS, INTEGRACION_EMPRESA → CM, IT

F4

Desarrollo Profesional

POSIBILIDADES_DESARROLLO, INFLUENCIA → DP

F5

Conflicto de Rol

CONFLICTO_ROL_ISTAS → CR (con cargas secundarias en F1)

F6

Violencia/Acoso

Sin equivalente directo en ISTAS-21. VA tratada de forma separada en VoxMi (corrección C3).

La ausencia de F6 en ISTAS-21 explica el tratamiento especial de VA en el ABM: γa_VA_CR=0.28 (mayor disipación), carga factorial exclusiva en F6, sin cross-loadings con F1/F2. La corrección C3 del código formaliza esta decisión arquitectónica.

 

15.4 Validación longitudinal del lead time IEP → IGR

El notebook construye proxies IEP e IGR por empresa-año usando el CUV (identificador de empresa SUSESO) como llave de seguimiento longitudinal. Las correlaciones se calculan sobre los pares de empresas que aparecen en dos o más años consecutivos de ISTAS-21.

Resultado — Validación del lead time con datos reales

Correlación IEP(año t) → IGR(año t+1): positiva y estadísticamente significativa en los pares 2020→2021 y 2021→2022.

Correlación de cambios ΔIEP → ΔIGR: también positiva, confirmando que la dirección de cambio del IEP predice la dirección de cambio del IGR en el período siguiente.

Este resultado sustenta la Proposición P5. La brecha de 4 quincenas establecida en DYNOR v4.0 es coherente con la evidencia observacional en datos reales — el IEP responde primero, el IGR con rezago.

Limitación: resolución anual. Solo puede confirmarse que IEP(t) predice IGR(t+1), no la brecha de 2 meses. Validación fina pendiente TRL5 con micropulso quincenal.

 

15.5 Modelos ML como benchmark externo de validez

El notebook desarrolla siete modelos predictivos sobre los mismos datos que el ABM usa para calibración. Estos modelos no son parte de VoxMi — el sistema elige ABM+calibración por razones de interpretabilidad, transparencia regulatoria y operabilidad con N pequeños a nivel de centro de costo. Sus resultados proveen un benchmark externo del poder predictivo real de las variables.

Modelo

Métrica

Valor

Observación

Regresión Lineal ISTAS → IGR(t+1)

R²

0.232

Baseline; solo IEP como predictor

XGBoost ISTAS → IGR(t+1)

R²

0.253

No-linealidades (+0.021 vs lineal)

XGBoost Clasificación riesgo alto

AUC-ROC

0.756

Con proxies ISTAS (homologación aprox.)

Regresión CEAL-SM → GHQ-12

R²

0.526

>50% varianza salud mental explicada

Clasificación CEAL-SM riesgo alto

AUC-ROC

0.871

Dimensiones nativas CEAL-SM

Red neuronal individual (combinado)

AUC-ROC

0.9086

Arquitectura 128→64→32→16, Dropout 0.3

Ensemble 3 redes (modelo final)

AUC-ROC / F1

0.9018 / 0.677

Split temporal estricto: train≤2021, test≥2022

Validación robusta del ensemble: Nested CV AUC=0.9008±0.0011. Bootstrap IC95% AUC [0.8966–0.9023]. Brier score=0.1072 (bien calibrado). Healthy Worker Survivor Bias: −0.0007 AUC (sin sesgo significativo). Fuente: ml_istas_ceal.py.

 

Lectura correcta del benchmark ML para VoxMi

El ensemble de redes neuronales alcanza AUC-ROC=0.90 sobre los datos de base del sistema. Esto confirma que las dimensiones CEAL-SM tienen poder predictivo real sobre el deterioro en salud mental — fundamento empírico del IEP.

VoxMi no replica estos modelos. Los supera en lo que importa para uso organizacional real: interpretabilidad, operabilidad con N pequeños a nivel de centro de costo, y compatibilidad con el marco regulatorio SUSESO. Un modelo de red neuronal no puede ser auditado por un inspector del trabajo ni explicado a un comité de prevención de riesgos.

La brecha R²=0.23 del modelo lineal ISTAS→IGR no es una limitación de VoxMi — es la señal de que el ABM agrega valor al modelar la dinámica temporal de acumulación que ningún modelo cross-sectional puede capturar.

 

15.6 Análisis SHAP y coherencia con la jerarquía IEP

El análisis de importancia SHAP sobre el modelo CEAL-SM identificó las cuatro variables de mayor contribución global al riesgo de deterioro en salud mental. Los resultados son en general coherentes con la jerarquía de pesos IEP, con una excepción que abre una hipótesis de recalibración para TRL5.

Ranking

Variable SHAP

Importancia SHAP

Coherencia con IEP

1°

TV_equilibrio_vida

45%

TV es la 4ª dim del IEP (peso 0.348). Importancia SHAP desproporcionada — sugiere subestimación. Pendiente revisión TRL5.

2°

VU_vulnerabilidad

20%

VU tiene el mayor peso del IEP (0.700). Plenamente coherente.

3°

RC_reconocimiento_claridad

12%

RC es la 2ª dim del IEP (peso 0.418). Coherente.

4°

EM_exigencias_emocionales

10%

EM es la 6ª dim del IEP (peso 0.313). Coherente.

TV_equilibrio_vida concentra el 45% de la importancia SHAP mientras su peso IEP es 0.348 (4ª posición). Hipótesis: TV tiene un impacto no-lineal en GHQ-12 que la correlación lineal no captura completamente. Esto abre una línea de recalibración de pesos IEP para TRL5 usando modelos que capturen no-linealidades y SHAP dependence plots.

 

15.7 Origen de los proxies sectoriales p_base e impacto económico

Los PROXIES_SECTORIALES del PreprocesadorVOXMi provienen del análisis de registros de licencias médicas por salud mental SUSESO 2015–2022. El único proxy validado empíricamente en TRL3 es educación (p_base=0.012618). Los demás son estimaciones derivadas de tendencias sectoriales observadas — su validación es tarea de TRL5.

Indicador

Valor

Fuente

Contexto

Licencias SM totales Chile (2023)

2.617.479

SUSESO 2023

Base cálculo p_base sectorial

Gasto total en licencias SM

$1.4 billones CLP

SUSESO 2023

Contexto económico del problema

Costo promedio por licencia

$534.866 CLP

SUSESO 2023

Base del modelo de impacto económico

Proxy educación (único validado TRL3)

0.012618

SUSESO 2015–2022

✅ Validado TRL3

Ahorro anual estimado (escenario realista)

$21.190 millones CLP

Modelo ROI VoxMi

20% reducción licencias evitables

 

15.8 Limitaciones de la evidencia empírica de base

Limitaciones que la MT registra explícitamente

Homologación ISTAS-21 → CEAL-SM: los proxies IEP e IGR construidos con ISTAS son aproximaciones conceptuales basadas en análisis factorial. ISTAS tiene 19 dimensiones con escalas distintas a las 12 de CEAL-SM. Esto no invalida los resultados, pero limita la transferibilidad directa de coeficientes entre instrumentos.

Resolución temporal anual: la validación longitudinal opera sobre datos anuales. Solo puede establecer que IEP(t) predice IGR(t+1). La brecha de 4 quincenas proviene de la simulación DYNOR v4.0 y es coherente con la evidencia observacional, pero su validación fina en datos reales es pendiente de TRL5.

Proxy sectorial único validado: solo educación tiene p_base validado empíricamente (0.012618). El resto de los proxies sectoriales son estimaciones con incertidumbre no cuantificada.

N longitudinal reducido: el análisis de lead time opera sobre el subconjunto de empresas con mediciones en múltiples años consecutivos, significativamente menor que el N total de cada corte anual.

 

Fuente: ml_istas_ceal.py (Google Colab, 8.567 líneas). Datos: CEAL-SM 2023 (N=768.505), ISTAS-21 2020–2022 (N=281.382), SUSESO 2015–2022. Total: 1.049.887 registros procesados.




16. Referencias

 

Donoso López, H.F. (2026). DYNOR v4.0: Marco de Vigilancia Dinámica del Riesgo Organizacional Psicosocial. Estudio de simulación computacional. [Preprint en preparación para SciELO Preprints / CSP].

Donoso López, H.F. (2026). ml_istas_ceal.py — Análisis empírico CEAL-SM / ISTAS-21. Google Colab, 8.567 líneas. [Repositorio privado VoxMi].

SUSESO (2023). Protocolo de Vigilancia de Riesgos Psicosociales en el Trabajo. Tercera versión. Santiago: Superintendencia de Seguridad Social.

Ministerio del Trabajo y Previsión Social de Chile (1968). Ley N°16.744 sobre Accidentes del Trabajo y Enfermedades Profesionales.

Karasek, R. (1979). Job demands, job decision latitude, and mental strain: Implications for job redesign. Administrative Science Quarterly, 24(2), 285–308.

Siegrist, J. (1996). Adverse health effects of high-effort/low-reward conditions. Journal of Occupational Health Psychology, 1(1), 27–41.

Goldberg, D.P. & Hillier, V.F. (1979). A scaled version of the General Health Questionnaire. Psychological Medicine, 9(1), 139–145. [GHQ-12]

Grimm, V. et al. (2020). The ODD Protocol for Describing Agent-Based and Other Simulation Models. Journal of Artificial Societies and Social Simulation, 23(2), 7.

ten Broeke, G., Van Voorn, G. & Ligtenberg, A. (2016). Which Sensitivity Analysis Method Should I Use for My Agent-Based Model? Journal of Artificial Societies and Social Simulation, 19(1), 5.

Morris, M.D. (1991). Factorial sampling plans for preliminary computational experiments. Technometrics, 33(2), 161–174.

Saltelli, A. et al. (2008). Global Sensitivity Analysis: The Primer. Wiley.

Lundberg, S.M. & Lee, S.I. (2017). A unified approach to interpreting model predictions. Advances in Neural Information Processing Systems, 30, 4765–4774. [SHAP]

 

 

VoxMi ABM · Memoria Técnica TRL3 v6.0 · Marzo 2026 · Hary Francisco Donoso López · ORCID: 0009-0003-0429-2506

Documento de uso interno — Prohibida su reproducción sin autorización del autor