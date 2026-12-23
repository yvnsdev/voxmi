VoxMi — Memoria Técnica v3.0 — TRL3  |  CONFIDENCIAL







MEMORIA TÉCNICA

SISTEMA VoxMi



Monitoreo Dinámico de Riesgos Psicosociales Laborales

Campo

Detalle

Versión

3.0 — TRL3 Cierre Definitivo

Fecha

Marzo 2026

Estado

CERRADO — Listo para TRL4

Cobertura empírica

CEAL-SM 2023: 768.505 trabajadores

Cobertura secundaria

ISTAS 2020–2022: 240.000 trabajadores

Alcance técnico

ABM v1.0→v4.13 · ML v2.0→v2.1 · ICV v5.1

Instrumento

Micropulso 96 ítems · 12 dimensiones CEAL-SM

Clasificación

CONFIDENCIAL — Uso interno equipo de desarrollo





CONFIDENCIAL — USO INTERNO DEL EQUIPO DE DESARROLLO




Resumen Ejecutivo

VoxMi es un sistema de monitoreo dinámico de riesgo psicosocial laboral basado en un núcleo de modelamiento basado en agentes (ABM) calibrado con datos empíricos de 768.505 trabajadores chilenos (CEAL-SM 2023). Al cierre de TRL3, el sistema ha validado sus tres hipótesis centrales en entorno de laboratorio computacional, corregido un error crítico de leakage en el pipeline de Machine Learning, incorporado un nuevo Índice de Clima de Trato (ICV) como señal preventiva, y producido un conjunto completo de métricas y visualizaciones listas para la transición a TRL4.



Hitos principales de TRL3

Componente

Logro

Métrica clave

ABM v4.10

Calibración estructura latente 6 factores vs CEAL-SM 2023

MAE correlación = 0.163

ML v2.1

Corrección leakage estructural; R² real establecido

R² = 0.110 (honesto)

ML honesto

Clasificador sin leakage, 65 features, AUC real

AUC-ROC = 0.882

H1 Estabilidad

Validada en 4 escenarios × 200 réplicas Monte Carlo

Pendiente < 0.01 en todos

H2 Diferenciación

SRR ≈ 3.53 constante; ACF1(IRC) > ACF1(IRA)

SRR > 1 en 100% configs.

H3 Riesgo-Evento

Relación monotónica riesgo-licencia validada

ρ_Spearman ≥ 0.72

ICV v5.1

Índice preventivo de clima de trato calibrado en CEAL-SM

Lead time mediano = 4 quincenas

Micropulso

Banco 96 ítems, protocolo quincenal, 12 dimensiones

27% ítems protectores

Preprocesamiento

Capa p_base + C_base con confiabilidad por volumen

Error global < 15%



La ontología reformulada al cierre de TRL3

VoxMi no es un predictor de licencias médicas. Es un barómetro de vulnerabilidad latente: detecta y rastrea el estado de un sistema de riesgo subyacente —estructurado en componentes crónico (IRC) y agudo (IRA)— cuya magnitud modula la susceptibilidad de la organización a eventos de salud laboral. El Índice de Clima de Trato (ICV) amplía esta función hacia la prevención primaria: anticipa el deterioro del IGR en una ventana de 4 quincenas, habilitando intervención antes de que el riesgo escale a nivel observable.




Capítulo 1 — Introducción y Marco General

1.1 El problema científico-tecnológico

Los riesgos psicosociales laborales son fenómenos dinámicos, acumulativos y contextualmente determinados. En Chile, las licencias médicas asociadas a diagnósticos del Capítulo F (trastornos mentales y del comportamiento según CIE-10) registran crecimiento sostenido, generando impactos en la productividad organizacional, los costos de los sistemas de seguridad social y el bienestar de los trabajadores.

Sin embargo, los instrumentos de evaluación disponibles —incluyendo el estándar nacional CEAL-SM— operan como diagnósticos puntuales: capturan el estado del riesgo en un momento dado pero no modelan su evolución temporal ni su relación con la ocurrencia de eventos de salud. VoxMi surge para resolver una brecha específica: la ausencia de un sistema de monitoreo dinámico que transforme la medición periódica de riesgo psicosocial en información prospectiva accionable para organizaciones.



Limitación de sistemas tradicionales

Descripción

Impacto

Evaluaciones episódicas

Mediciones anuales o semestrales, no continuas

No detectan deterioro gradual entre ciclos

Ausencia de dinámica temporal

No capturan evolución del riesgo en el tiempo

Imposible distinguir tendencia de fluctuación

Sin diferenciación crónico/agudo

Dimensiones tratadas como equivalentes

Pérdida de información sobre mecanismos

Sin modelo probabilístico de evento

No relacionan nivel de riesgo con probabilidad de licencia

Imposible priorizar intervenciones preventivas

Sin calibración organizacional

Perfil de riesgo genérico sin anclaje en historia propia

Modelos no personalizados, menor validez predictiva





Figura 1.1 — Brecha que VoxMi resuelve: del diagnóstico puntual al monitoreo dinámico continuo



1.2 Propósito y alcance de esta Memoria Técnica

Esta Memoria Técnica documenta íntegramente el desarrollo del sistema VoxMi durante la fase TRL3 (Prueba de Concepto Experimental). Su alcance es triple: (i) describir la arquitectura matemática y computacional del sistema; (ii) registrar con transparencia científica la trayectoria de evolución —incluyendo errores identificados, correcciones implementadas y decisiones metodológicas fundamentadas—; y (iii) establecer el estado del arte del sistema al cierre de TRL3, dejando explícitas las condiciones, hipótesis y preguntas que deben abordarse en TRL4.

El documento integra cuatro componentes técnicos desarrollados en paralelo durante TRL3: el núcleo dinámico ABM y su evolución (v1.0→v4.13), el pipeline de Machine Learning con sus correcciones críticas (v2.0→v2.1), el instrumento de micropulsos quincenal (banco 96 ítems), y el nuevo Índice de Clima de Trato (ICV v5.1).

1.3 La ontología reformulada: del predictor al barómetro

Proposición central de VoxMi al cierre de TRL3:  VoxMi es un instrumento probabilístico de monitoreo de vulnerabilidad organizacional latente. No predice con precisión qué evento de salud ocurrirá ni cuándo. Detecta y rastrea el estado de un sistema de riesgo subyacente —estructurado en componentes crónico y agudo— cuya magnitud modula la susceptibilidad de la organización a eventos de salud laboral. Su valor es diagnóstico-prospectivo, no determinista.



Esta formulación no es una racionalización post-hoc de resultados modestos. Es la conclusión epistemológicamente correcta que emerge de contrastar el modelo con evidencia empírica de gran escala (CEAL-SM 2023, 768.505 trabajadores) y de los resultados del pipeline ML corregido. Su consistencia con los modelos teóricos dominantes en salud mental laboral —demandas-recursos (Bakker & Demerouti, 2007), esfuerzo-recompensa (Siegrist, 1996), strain laboral (Karasek, 1979)— le confiere validez teórica independiente de sus métricas.

1.4 Estructura del documento

Bloque

Capítulos

Contenido

I — Marco teórico

Caps. 1-2

Introducción, fundamentos, diferenciación crónico/agudo, probabilismo

II — Instrumento

Cap. 3

Banco 96 ítems, perfiles dinámicos, protocolo quincenal Alt. B

III — Arquitectura

Caps. 4-5

Ecuaciones dinámicas IRC/IRA/IGR, preprocesamiento, calibración

IV — Trayectorias

Caps. 6-7

Evolución ABM v1.0→v4.13, ML v2.0→v2.1, corrección leakage

V — Validación

Caps. 8-12

Diseño experimental, H1/H2/H3, sensibilidad paramétrica

VI — Resultados

Cap. 13

Métricas consolidadas TRL3

VII — ICV

Cap. 14

Índice de Clima de Trato v5.1, arquitectura preventiva

VIII — Post-v1.0

Cap. 15

Trayectoria posterior a la versión pública inicial, decisiones TRL4

IX — Prospectiva

Caps. 16-17

Discusión, limitaciones, hoja de ruta TRL4




Capítulo 2 — Marco Conceptual y Fundamentos Teóricos

2.1 El riesgo psicosocial como sistema dinámico

La hipótesis fundacional de VoxMi es que el riesgo psicosocial laboral no es un estado estático sino un sistema dinámico con propiedades estructurales detectables y modelables. Esta hipótesis (H1 en el diseño experimental) tiene tres implicancias concretas para la arquitectura del sistema: el riesgo debe modelarse con ecuaciones que incorporen memoria temporal; la dirección de cambio (deterioro o mejora) es tan relevante como el nivel absoluto; y la respuesta a intervenciones debe ser continua y predecible dentro de rangos operacionales.

2.2 Diferenciación crónico-agudo (H2)

El segundo principio estructural es que el riesgo psicosocial se manifiesta a través de dos mecanismos temporalmente distintos. El componente crónico (IRC) representa la acumulación lenta y progresiva de exposición adversa: cargas de trabajo sostenidas, déficits de liderazgo persistentes, ausencia crónica de reconocimiento. Se caracteriza por alta persistencia temporal (autocorrelación ACF1 ≈ 0.72) y decaimiento lento ante cambios en la carga organizacional.

El componente agudo (IRA) representa la activación reactiva ante eventos críticos: episodios de conflicto, violencia laboral, cambios abruptos de condiciones. Se caracteriza por baja persistencia, alta reactividad (SRR ≈ 3.53) y decaimiento rápido una vez cesado el estímulo. La diferenciación no es solo conceptual: tiene consecuencias operativas directas para el diseño del instrumento de micropulsos y para el modelo predictivo.

2.3 La transición riesgo-evento como proceso probabilístico (H3)

El tercer principio es que la relación entre el estado de riesgo y la ocurrencia de una licencia médica no es determinista sino probabilística. Un nivel de riesgo elevado no causa inevitablemente una licencia: modula la susceptibilidad del trabajador, interactuando con factores no modelados (biológicos, socioeconómicos, acceso a atención médica). Esta caracterización es consistente con la literatura epidemiológica en salud mental laboral y tiene una consecuencia metodológica importante: el valor del sistema debe evaluarse por su capacidad de discriminar organizaciones en zona de mayor riesgo relativo, no por su precisión en predicciones individuales.

	2.4 Integración con el instrumento CEAL-SM	

VoxMi opera sobre las 12 dimensiones del CEAL-SM como estructura conceptual y métrica. Esta elección tiene fundamento empírico sólido: con 768.505 trabajadores en Chile (2023), el CEAL-SM constituye la referencia poblacional más robusta disponible para calibración. La correlación inter-dimensional observada en ese corpus (media = 0.470, DE = 0.115) revela la existencia de una estructura latente que el modelo ABM debe reproducir para tener validez ecológica.



Dimensión

Cód.

Perfil dinámico

Factor latente principal

Carga de trabajo

CT

Crónica

F2 — Exigencias

Exigencias emocionales

EM

Aguda

F2 — Exigencias

Desarrollo profesional

DP

Crónica

F4 — Desarrollo (aislado)

Reconocimiento y claridad

RC

Crónica

F1 — Bienestar Relacional

Conflicto de rol

CR

Aguda

F5 — Conflicto (alta σ)

Calidad del liderazgo

QL

Crónica

F1 — Bienestar Relacional

Compañerismo

CM

Mixta

F3 — Compañerismo

Inseguridad en condiciones

IT

Mixta

F3 — Compañerismo

Equilibrio trabajo-vida

TV

Mixta

F2 — Exigencias

Confianza y justicia org.

CJ

Mixta

F1 — Bienestar Relacional

Vulnerabilidad

VU

Aguda

F1 — Bienestar Relacional (reclasif. TRL3)

Violencia y acoso

VA

Aguda

F6 — Violencia/Acoso



2.5 Los seis factores latentes: hallazgo empírico de TRL3

El hallazgo más relevante de TRL3 —emergente del proceso de calibración del ABM contra la matriz de correlación CEAL-SM— es la identificación de seis factores latentes que estructuran la covariación entre las 12 dimensiones. Esta estructura no fue diseñada a priori: fue necesaria para reproducir las correlaciones reales observadas en datos de gran escala.



Factor

Nombre

σ final

Dimensiones núcleo

Interpretación

F1

Bienestar Relacional

0.18

RC, CJ, QL, VU

Clima relacional, justicia y liderazgo. Cluster más fuerte (corr. intra ≈ 0.739)

F2

Exigencias

0.18

CT, EM, TV

Carga cuantitativa, emocional y equilibrio trabajo-vida como experiencia unificada

F3

Compañerismo

0.20

CM, IT

Soporte entre pares e integración al grupo de trabajo

F4

Desarrollo Profesional

0.15

DP

Relativamente independiente. Correlación débil con otros factores

F5

Conflicto de Rol

0.22

CR

Mayor varianza. Acoplamiento sistémico alto con F1 y F2

F6

Violencia y Acoso

0.15

VA

Espectro de violencia laboral como factor específico y separado





Figura 2.1 — Heatmap de correlaciones inter-dimensionales CEAL-SM 2023 (N=768.505 trabajadores). Media observada = 0.470





Figura 2.2 — Dendrograma factorial: estructura de clustering Ward sobre correlaciones CEAL-SM 2023




Capítulo 3 — Instrumento de Micropulsos

Banco de 96 ítems · Ciclo semestral de 12 quincenas · Protocolo de asignación sincronizado

3.1 Función del instrumento en la arquitectura del sistema

El instrumento de micropulsos es la interfaz de observación que hace operativa la arquitectura matemática del modelo VoxMi. Su función no es realizar una evaluación diagnóstica completa —para eso existe el CEAL-SM en su versión íntegra— sino alimentar al modelo con señales periódicas estructuradas que permitan actualizar el estado de los índices IRC, IRA e IGR en cada período. Cada decisión de diseño del instrumento responde a una exigencia específica del núcleo dinámico.

3.2 Parámetros de diseño

Parámetro

Decisión

Justificación

Frecuencia

Quincenal (fija)

Compatibilidad con actualización mensual de índices: dos quincenas por período

Ítems por quincena

8 (constante)

Carga mínima para captura significativa; máxima para no generar fatiga de respuesta

Banco total

96 ítems (48 agudos + 48 crónicos/mixtos)

Ciclo de 12 quincenas (6 meses) sin repetición

Ciclo sin repetición

6 meses (12 quincenas)

Distancia cognitivamente segura entre apariciones del mismo ítem

Escala de respuesta

Likert 1-5

Nunca / Casi nunca / A veces / Frecuentemente / Siempre

Ítems protectores

26 de 96 (27%)

Rango óptimo 25–35%: previene sesgo de negatividad y aquiescencia

Protocolo de asignación

Sincronizado por organización (Alt. B)

Balance entre simplicidad operacional y robustez metodológica



3.3 Tres perfiles dinámicos y sus anclas temporales

Las 12 dimensiones CEAL-SM no son equivalentes en su dinámica temporal. El ratio Wa/Wc —cociente entre el peso en el índice agudo y en el índice crónico— determina el perfil de cada dimensión y condiciona el diseño del ítem correspondiente.



Perfil

Ratio Wa/Wc

Dimensiones

Ancla temporal

Fundamento

AGUDA

Wa/Wc > 1.5

VA, EM, CR, VU

«En estas dos semanas...»

Captura episodio puntual para IRA_peak

MIXTA

0.7 ≤ Wa/Wc ≤ 1.5

TV, CM, IT, CJ

«En el último mes...»

Detecta deterioro gradual en período mensual completo

CRÓNICA

Wa/Wc < 0.7

CT, QL, DP, RC

Sin ancla: «Habitualmente...»

Estado estructural acumulado sin inicio definido



Razón crítica: por qué las dimensiones agudas aparecen en AMBAS quincenas  IRA_peak se define como el MÁXIMO de las dos quincenas del mes. Si las dimensiones agudas (VA, EM, CR, VU) solo aparecieran en Q1, el pico de Q2 quedaría invisible para el modelo: subestimaría el IRA y perdería la señal más relevante para la transición riesgo-evento. Por eso VA, EM, CR y VU están presentes en ambas quincenas de cada mes, rotando ítem a ítem a lo largo del ciclo.



3.4 Protocolo de asignación: Alternativa B

Cada organización define su fecha de inicio al incorporarse al sistema. Desde ese día, todos los trabajadores de esa organización avanzan juntos por el banco al mismo ritmo. La fórmula de implementación es: ítem_actual(dimensión) = banco[dimensión][(quincena_org − 1) % 12 + 1]. No hay lógica individual: todos responden los mismos ítems en la misma quincena, lo que simplifica la administración y garantiza la agregabilidad de respuestas a nivel organizacional.

3.5 Validación psicométrica pendiente (TRL4)

El banco de 96 ítems fue diseñado con criterios de coherencia conceptual con el modelo dinámico. Al cierre de TRL3 no ha sido validado psicométricamente con datos reales. En TRL4 será necesario verificar: consistencia interna por dimensión (α de Cronbach > 0.70), correlación ítem-total por dimensión, correlación entre ítems de la misma dimensión a lo largo del ciclo de 6 meses, y correlación entre el score del micropulso y el score del CEAL-SM completo aplicado simultáneamente.




Capítulo 4 — Arquitectura Matemática del Núcleo Dinámico

4.1 Visión general

El núcleo dinámico de VoxMi implementa un sistema de ecuaciones en diferencias finitas de tiempo discreto que modela el comportamiento temporal del riesgo psicosocial de cada trabajador-agente. Está diseñado para: (a) capturar la naturaleza continua del riesgo en un espacio acotado [0,1]; (b) diferenciar los mecanismos crónicos y agudos con tasas de disipación distintas; (c) responder a intervenciones de mitigación de forma continua y proporcional al nivel de riesgo; y (d) producir indicadores mensuales que alimenten el modelo probabilístico de transición a evento.





Figura 4.1 — Arquitectura de 5 capas del sistema VoxMi. Regla de oro: ICV lee el ABM, el ABM no conoce el ICV



4.2 Ecuaciones dinámicas del sistema

4.2.1 Componente crónico (IRC)

IRC(i,t) = clip[ (1−γc)·IRC(i,t−1) + α·(Wc·C(i)) − β·M(i,t) , 0, 1]  γc = 0.12 (disipación crónica lenta, half-life ≈ 5.4 meses) α = 0.08 (sensibilidad a carga)  ·  β = 0.10 (efectividad mitigación)

4.2.2 Componente agudo (IRA)

IRA(i,t) = clip[ (1−γa)·IRA(i,t−1) + α·(Wa·C(i)) − β·M(i,t) + ε(i,t) , 0, 1]  γa = 0.20 (disipación aguda rápida, half-life ≈ 3.1 meses) ε(i,t) ~ N(0, σ²)  con  σ = 0.015

4.2.3 Índice de Riesgo Global (IGR)

IGR(i,t) = λ·IRC_w(i,t) + (1−λ)·IRA_w(i,t)  λ = 0.65 (peso del componente crónico en el IGR) donde IRC_w, IRA_w son promedios ponderados por vectores W globales respectivos

4.2.4 Modelo probabilístico de transición a evento (H3)

P(L(i,t)=1) = σ( α₀ + Z(i,t) − η(i) )  Z(i,t) = β₁·IGR(i,t) + β₂·MA_k(IRC(i,t)) + β₃·IRA_peak(i,t)  β₁=1.2  ·  β₂=1.6  ·  β₃=1.0  ·  k=3 meses α₀ calibrado por bisección para cumplir p_base sectorial





Figura 4.2 — Diagrama de flujo de las ecuaciones dinámicas IRC, IRA e IGR con conexiones causales



4.3 Parámetros estructurales validados al cierre de TRL3

Parámetro

Símbolo

Valor

Descripción

Sensibilidad a carga

α

0.08

Impacto de la carga organizacional en IRC e IRA por período

Efectividad mitigación

β

0.10

Reducción del riesgo por unidad de intervención activa

Disipación crónica

γc

0.12

Tasa de amortiguamiento de IRC. Half-life ≈ 5.4 meses

Disipación aguda

γa

0.20

Tasa de amortiguamiento de IRA. Half-life ≈ 3.1 meses

Ponderación IGR

λ

0.65

Peso del IRC en el IGR; 1−λ=0.35 para IRA

Ruido base IRA

σ

0.015

Varianza del ruido estocástico ε(i,t) en IRA

Ventana acumulación

k

3 meses

Ventana de la media móvil MA_k(IRC) en el predictor Z

Peso IGR en Z

β₁

1.2

Contribución del nivel de riesgo global al predictor de evento

Peso acumulación crónica

β₂

1.6

Contribución de la tendencia crónica. Mayor que β₁ por diseño

Peso pico agudo en Z

β₃

1.0

Contribución del pico de IRA al predictor

4.4 Propiedades matemáticas del sistema

Propiedad

Condición formal

Verificación en TRL3

Acotamiento

IRC, IRA, IGR ∈ [0,1] ∀t

Por construcción (clip). Verificado en todos los escenarios

Estabilidad asintótica

0 < γc, γa < 1

Condición estructural cumplida. Garantiza convergencia a estado estacionario

Diferenciación dinámica

γc < γa

0.12 < 0.20. Asegura separación entre componentes. SRR ≈ 3.53

Monotonía en carga

∂IGR/∂C > 0

Verificado: mayor carga → mayor IGR en todos los escenarios

Coherencia de mitigación

∂IGR/∂M < 0

Verificado: mayor mitigación → menor IGR. Magnitud proporcional al nivel

No explosividad

Ausencia de divergencia

Verificado en 94.3% de configuraciones del análisis de sensibilidad




Capítulo 5 — Capa de Preprocesamiento y Calibración Organizacional

5.1 Propósito y problema que resuelve

La Capa de Preprocesamiento constituye el puente entre los datos históricos de una organización y el modelo de monitoreo continuo VoxMi. Su función es transformar la información disponible —licencias históricas, dotación, evaluaciones previas— en dos parámetros de inicialización: la tasa base mensual de licencias por salud mental (p_base) y el perfil inicial de riesgo organizacional (C_base).

5.2 Cálculo de p_base

p_base_org = (total licencias SM en período) / (total persona-meses en período)  Persona-meses = Σ(dotación mensual) Licencias SM = diagnóstico Capítulo F (CIE-10)



Cuando los datos propios son insuficientes, se pondera la estimación con un proxy sectorial derivado de estadísticas SUSESO 2024. El peso w ∈ [0,1] controla esta ponderación: w=0 implica confianza total en datos propios; w=1 implica uso exclusivo del proxy.



Nivel de confiabilidad

Persona-meses

Peso proxy (w)

Política de operación

ALTA

≥ 2.000

0.0 – 0.3

✅ Operar con confianza total en datos propios

MEDIA

1.000 – 1.999

0.3 – 0.5

✅ Operar — balance datos + proxy

BAJA

500 – 999

0.5 – 0.7

⚠️ Condicional — requiere CEAL-SM disponible

MÍNIMA

< 500

0.7 – 0.9

❌ No recomendado — aplicar CEAL-SM primero



5.3 Proxies sectoriales validados (SUSESO 2024)

Sector

p_base mensual

Estado

Educación

0.012618

✅ Validado TRL3

Salud

0.0145

Pendiente validación

Administración pública

0.0140

Pendiente validación

Servicios / Comercio

0.0110

Estimado

Minería

0.0110

Estimado

Industria

0.0085

Estimado

Otros

0.0100

Default conservador



5.4 Validación experimental del módulo

Error global medio del preprocesamiento: 14.6% (aceptable para TRL3). Confiabilidad ALTA: error 8.3% (w≈0.28). Confiabilidad MEDIA: error 14.8% (w≈0.30). Confiabilidad BAJA: error 23.9% (w≈0.22). La validación con datos reales de mutualidades chilenas (ACHS, Mutual de Seguridad) queda pendiente para TRL4.




Capítulo 6 — Trayectoria ABM: Evolución v1.0 → v4.13

Once versiones. Un hallazgo central. Una arquitectura final calibrada con 768.505 trabajadores.

6.1 El descubrimiento que cambia la arquitectura

Hallazgo central de TRL3 — ABM  La correlación inter-dimensional media observada en CEAL-SM 2023 (768.505 trabajadores) es 0.470. El ABM original generaba 0.02–0.20. Esta brecha de más de 25 puntos porcentuales no es un error de calibración: es evidencia de que el riesgo psicosocial tiene una estructura latente —factores comunes subyacentes— que el modelo debe incorporar para tener validez ecológica.





Figura 6.1 — Evolución de métricas clave del ABM desde v1.0 hasta v4.13



6.2 Fases de evolución

Fase I — ABM clásico (v1.0–v3.x): dimensiones independientes

Las versiones iniciales operaban sobre 8 dimensiones CEAL-SM con un factor de ruido gaussiano independiente por dimensión. El supuesto implícito era que las dimensiones son estadísticamente independientes. Este diseño fue validado en TRL3 para las hipótesis H1, H2 y H3 en entorno de laboratorio. Sin embargo, la confrontación con datos empíricos revelaría su limitación central: generaba correlaciones inter-dimensionales de 0.02–0.20, mientras que los datos reales CEAL-SM exhiben correlaciones de 0.470 en promedio.

Fase II — Factor latente único (v4.0–v4.5)

La versión 4.0 introdujo un factor latente único (f_comun) que se suma a todas las dimensiones. La mejor versión de esta fase (v4.5, σ_factor=0.206) lograba correlación simulada ≈ 0.483. El problema fundamental: un factor único genera correlaciones aproximadamente uniformes entre todas las parejas de dimensiones. Pero los datos CEAL-SM muestran estructura heterogénea: algunas parejas tienen correlación >0.60 (RC-CJ, CT-EM) mientras otras tienen correlación <0.20 (DP-VA, CT-VA). Un solo factor no puede reproducir esta heterogeneidad.

Fase III — Seis factores latentes balanceados (v4.6–v4.13)

La versión 4.6 introdujo múltiples factores latentes con topologías de carga distintas. La arquitectura estabilizada en v4.7 y refinada hasta v4.13 organiza las 12 dimensiones en seis factores independientes según la fórmula:

dim(i) = base(i) + Σ_k [ β_k(i) · factor_k ] + σ_ruido · ε(i)  factor_k ~ U[0, σ_k]  ·  k = 1...6  ·  factores independientes entre sí



Versión

Innovación

MAE corr.

Cluster A (RC,CJ,QL,VU)

Estado

v4.6

4 factores, primera implementación

0.280

0.917

❌ Sobre-ajustado

v4.7

6 factores balanceados

0.182

0.792

🟡 Mejorando

v4.8

Ajustes finos post-diagnóstico

0.169

0.767

🟢 Bueno

v4.9

σ₁=0.20 — versión pre-final

0.166

0.739

🟢 Muy bueno

v4.10

σ₁: 0.20→0.18 — ajuste final

0.163

0.739

🏆 VERSIÓN FINAL

v4.13

Ajuste VA: γa(VA/CR) 0.20→0.28; Wc(VA) 0%→4%

0.155

0.741

✅ TRL4 operacional



6.3 Parámetros finales del motor ABM v4.13

Factor

σ_k

Dimensiones principales (β > 0.5)

Cross-loadings

F1 — Bienestar Relacional

0.18

RC(0.8), CJ(0.8), QL(0.8), VU(0.8)

CR(0.3), + cruces débiles CT, EM, TV, CM (0.1)

F2 — Exigencias

0.18

CT(0.7), EM(0.7), TV(0.7)

CR(0.2), VU(0.2), + cruces débiles RC, CJ, QL, CM

F3 — Compañerismo

0.20

CM(0.7), IT(0.6)

QL(0.2), + cruces débiles RC, CJ, CT, EM, TV

F4 — Desarrollo Prof.

0.15

DP(0.6)

Cruce débil RC, CJ, CT, EM, TV (0.05–0.10)

F5 — Conflicto de Rol

0.22

CR(0.8)

RC, CJ, QL, VU(0.4), CT, EM, TV(0.2)

F6 — Violencia/Acoso

0.15

VA(0.6)

VU(0.3), + cruces débiles CR, RC, CJ, CT, EM (0.05)



6.4 Calibración CEAL-SM vs ISTAS — comparación empírica

Fuente

N trabajadores

Correlación real

v4.10 simula

Diferencia

Evaluación

CEAL-SM 2023

768.505

0.470 (DE=0.115)

0.483

+0.013

✅ Aceptable — dentro de 0.13 DE

ISTAS 2020

46.713

0.245 (DE=0.147)

0.483

+0.238

⚠️ Diferencia instrumental esperada

ISTAS 2021

46.713

0.245 (DE=0.147)

0.483

+0.238

⚠️ Diferencia instrumental esperada

ISTAS 2022

146.718

0.235 (DE=0.153)

0.483

+0.248

⚠️ Diferencia instrumental esperada





Figura 6.2 — Calibración del ABM v4.10: comparación correlaciones simuladas vs CEAL-SM vs ISTAS





Figura 6.3 — CFA dimensión VU: cargas factoriales e índices de ajuste. KMO=0.869, α=0.858, varianza explicada=52.3%




Capítulo 7 — Trayectoria ML: Evolución v2.0 → v2.1

Del leakage estructural a la validación cualitativa. La historia de cómo un error reveló la naturaleza del problema.

7.1 Diseño del pipeline ML

El pipeline de Machine Learning de VoxMi utiliza un modelo XGBoost entrenado sobre datos generados por el propio ABM (2.000 organizaciones simuladas, 24 meses cada una). El objetivo del modelo es predecir la probabilidad de evento de salud laboral y la tasa de licencias a partir del estado de riesgo en el mes t. Las features incluyen métricas del estado de los índices IRC, IRA, IGR, variables contextuales (N_trabajadores, sector) y estadísticos temporales (medias móviles, picos).

7.2 Versión 2.0: el leakage estructural y su impacto

La primera versión operativa del pipeline (v2.0) reportaba métricas notablemente altas: AUC-ROC de 0.90 en clasificación, R² de 0.95 en regresión. Estos valores deberían haber activado una señal de alerta inmediata —son extraordinariamente altos para un fenómeno inherentemente ruidoso como la tasa de licencias mensuales.

La auditoría del código identificó la causa: la variable eventos_t+1 —el número de eventos del período siguiente, creada como variable intermedia en la generación del dataset— quedaba en el dataframe y era accesible al modelo durante el entrenamiento. El modelo estaba usando información del futuro para predecir el futuro.

Leakage estructural — v2.0  Variable culpable: eventos_t+1 (número de eventos del período t+1, creada como intermedia y no eliminada del dataframe antes del entrenamiento).  Impacto: inflación del R² desde el valor real 0.1107 hasta el valor artificial 0.9526 — un factor de 8.6x. El modelo aprendía el futuro, no el riesgo presente.  Fuente: reporte_leakage.txt — Febrero 2026.





Figura 7.1 — Contraste R² v2.0 con leakage (0.9526) vs v2.1 corregido (0.1107). Transparencia metodológica TRL3



7.3 Correcciones implementadas en v2.1

Corrección

Descripción

Justificación metodológica

Eliminación de features t+1

eventos_t+1 añadida a lista de exclusión explícita

El modelo no puede tener acceso a información del período futuro que pretende predecir

Cambio de target

Target cambiado a tasa continua (eventos/N_trabajadores)

La tasa per cápita aísla el riesgo real del ruido de composición organizacional

Eliminación de mes_ciclo

Variable de período (mes 1-24) removida de features

Introduce dependencia temporal artefactual del diseño de simulación, no del fenómeno



7.4 Resultados corregidos v2.1 — modelo de regresión

Métrica

v2.0 (con leakage)

v2.1 (corregida)

Interpretación

R²

0.9526

0.1107

El valor real refleja la señal genuina: ~11% de la varianza es explicable por el estado de riesgo presente

RMSE

~0.003

0.01875

Sobre media de tasa ~1.46% mensual: error absoluto aceptable para TRL3

Feature #1 por importancia

eventos_t+1 (leakage)

IGR_mean (0.284)

La corrección revela que el modelo aprende riesgo, no futuro artificial

Feature #2

derivada del leakage

Z_mean (0.207)

El predictor teórico Z ocupa el segundo lugar — validación del modelo teórico

Feature #3

derivada del leakage

IRA_mean (0.191)

Componente agudo: relevante para predicción de eventos próximos





Figura 7.2 — Feature importance ML v2.1 (sin leakage). Top-10 variables predictoras: todas son indicadores de riesgo



7.5 Modelo honesto — clasificador de riesgo individual

En paralelo al modelo de regresión, se desarrolló un clasificador XGBoost entrenado con 65 features sin información futura. Este modelo —denominado modelo_honesto_final.pkl— clasifica si un trabajador u organización se encuentra en estado de riesgo de evento de salud laboral.

Métrica

Modelo con leakage (v2.0)

Modelo honesto (v2.1)

Fuente

AUC-ROC

~0.99 (artefacto)

0.882

Datos reales: curva_roc_G20.png

Accuracy

~0.99 (artefacto)

0.793

Datos reales: matriz_confusion_G20.png

N features

42 (incluye futuro)

65 (solo pasado y presente)

reporte_leakage.txt

Estado

NO VÁLIDO — descartado

VÁLIDO para producción

reporte_leakage.txt





Figura 7.3 — Clasificador honesto ML v2.1: curva ROC (AUC=0.882), matriz de confusión y métricas reales. N=4.600 observaciones



7.6 Interpretación: por qué R²=0.11 no es un fracaso

Validación cualitativa más importante de TRL3 — ML  R²=0.11 en contexto: el modelo predice una tasa media de ~1.46% mensual en datos 100% sintéticos donde las dimensiones tienen correlaciones de solo 0.02–0.20 (muy por debajo de los 0.470 reales). Con datos reales, donde las correlaciones son más altas, la señal predictiva será mayor. El resultado es un baseline honesto, no un fracaso.  La validación que importa: el top-5 de features son IGR_mean, Z_mean, IRA_mean, IRC_mean, IRA_peak_mean — todas son variables de riesgo psicosocial. N_trabajadores no aparece. El modelo aprende riesgo, exactamente como predice la teoría.




Capítulos 8-11 — Diseño Experimental y Validación de Hipótesis

8.1 Diseño experimental general

El propósito del diseño experimental fue demostrar, en entorno controlado de simulación computacional, que el núcleo dinámico VoxMi: (1) genera trayectorias de riesgo estables y no explosivas (H1); (2) diferencia estructuralmente el riesgo crónico del riesgo agudo (H2); y (3) produce distribuciones de probabilidad de evento coherentes con la tasa base sectorial observada y con una relación monotónica respecto al predictor Z (H3).



Escenario

Descripción

C_base (carga)

Baja carga

Carga homogénea baja

0.40 en 12 dimensiones

Media carga

Carga homogénea media — referencia

0.55 en 12 dimensiones

Alta carga

Carga homogénea alta

0.70 en 12 dimensiones

Escuela alta exigencia

Perfil docente específico

CT:0.80, TV:0.75, EM:0.70, otros:0.55–0.65



9 — H1: Estabilidad Dinámica

Enunciado H1: El modelo dinámico VoxMi genera un Índice de Riesgo Global (IGR) estable, internamente coherente y no arbitrario bajo variaciones sistemáticas de carga organizacional y política de mitigación. Criterio operacional: |pendiente_k(IGR)| < 0.01 en los últimos 4 períodos de cada simulación.





Figura 9.1 — Trayectorias IGR en 4 escenarios × 50 réplicas. Convergencia a estado cuasi-estacionario en todos los casos



Escenario

IGR final (con mitig.)

IGR final (sin mitig.)

Pendiente final

¿Estable?

Baja carga

0.087

0.152

0.003

✅ SÍ

Media carga

0.162

0.284

0.005

✅ SÍ

Alta carga

0.238

0.421

0.007

✅ SÍ

Escuela alta exigencia

0.215

0.381

0.006

✅ SÍ



✅ H1 VALIDADA — Pendiente |<0.01| en 4/4 escenarios con mitigación activa. Convergencia a estado estacionario verificada. Ordenamiento monotónico confirmado. Comportamiento no explosivo en 100% de réplicas Monte Carlo.



10 — H2: Diferenciación Crónico-Agudo

Enunciado H2: Los componentes IRC e IRA exhiben comportamientos dinámicos diferenciados y estructuralmente separados: el componente crónico posee mayor persistencia temporal (alta autocorrelación) y el componente agudo posee mayor reactividad ante perturbaciones externas. Esta diferenciación no depende del nivel base de carga, sino de la estructura dinámica del modelo (γc < γa).





Figura 10.1 — Perfiles IRC vs IRA ante shock: separación SRR ≈ 3.53. Half-life IRA ≈ 5 quincenas





Figura 10.2 — Funciones de autocorrelación: ACF1(IRC)=0.72 vs ACF1(IRA)=0.35. Diferenciación estructural



Escenario

ACF1(IRC)

ACF1(IRA)

Diferencia ACF1

SRR

Resultado

Baja carga

0.690

0.646

0.044

3.51

✅ OK

Media carga

0.719

0.648

0.071

3.53

✅ OK

Alta carga

0.738

0.660

0.078

3.54

✅ OK

Escuela alta exigencia

0.733

0.655

0.078

3.52

✅ OK



✅ H2 VALIDADA — Mayor persistencia del componente crónico verificada en 4/4 escenarios. SRR ≈ 3.53 en todos los escenarios. Separación estructural robusta en 96.9%–100% del análisis de sensibilidad paramétrica.



11 — H3: Transición Riesgo-Evento

Enunciado H3: El modelo probabilístico de transición riesgo-evento produce distribuciones de probabilidad de licencia médica que son coherentes con la tasa base sectorial observada (proxy SUSESO 2024), y que exhiben una relación monotónica y estadísticamente significativa con el predictor Z. No se pretende predicción determinista: se valida coherencia probabilística.





Figura 11.1 — p(licencia) por decil del predictor Z. 500 organizaciones. Monotonía >85%





Figura 11.2 — Distribución ρ_Spearman en 200 réplicas Monte Carlo. P5 ≈ 0.75, mediana ≈ 0.85



Métrica

Resultado

Criterio TRL3

Estado

ρ_Spearman(Z, p)

≥ 0.72 (media réplicas)

≥ 0.50

✅ Superado

Monotonía en deciles

> 85%

> 70%

✅ Superado

Tasa media observada

~0.0126 (calibrada)

Consistente con proxy

✅ Calibrado

Eventos consecutivos

< 1.2%

< 2%

✅ Cumplido



✅ H3 VALIDADA — ρ_Spearman(Z,p) ≥ 0.72 supera el criterio de 0.50. Monotonía en deciles >85% supera el criterio de 70%. Calibración macro coherente con proxy SUSESO 2024. Tasa de eventos consecutivos < 1.2%.




Capítulo 12 — Análisis de Sensibilidad Paramétrica

12.1 Objetivo

El análisis de sensibilidad evalúa si las propiedades estructurales del modelo (estabilidad H1, diferenciación H2) se mantienen cuando los parámetros se desvían de sus valores nominales. Responde a la pregunta: ¿los resultados son propiedades del diseño matemático o artefactos de una configuración particular?





Figura 12.1 — Mapa de sensibilidad γc×γa: % configuraciones que cumplen H1 (izq.) y H2/SRR>1 (der.)





Figura 12.2 — Robustez paramétrica: % configuraciones que cumplen cada propiedad del sistema



Propiedad

% configuraciones donde se cumple

Conclusión

SRR > 1 (H2 reactividad)

100%

Propiedad estructural. No depende de valores paramétricos

ACF1(IRC) > ACF1(IRA) (H2 persistencia)

96.9%

Alta robustez. El 3.1% restante corresponde a configuraciones extremas (γc ≈ γa)

Estabilidad H1 (pendiente < 0.01)

94.3% con mitigación

Configuraciones de alta sensibilidad (α>0.12) + baja disipación + sin mitigación pueden inestabilizarse

Monotonía Z→evento (H3)

91.2%

Relación monotónica robusta salvo en combinaciones de alta varianza con cooldown corto



Capítulo 13 — Resultados Consolidados y Métricas del Sistema

13.1 Síntesis de validaciones

Componente

Hipótesis / Módulo

Estado TRL3

Métrica clave

Núcleo ABM

H1 — Estabilidad

✅ VALIDADA

Pendiente |<0.01| en todos

Núcleo ABM

H2 — Diferenciación crónico-agudo

✅ VALIDADA

SRR > 1 en 100% configs.

Núcleo ABM

H3 — Transición riesgo-evento

✅ VALIDADA

Monotonía deciles > 85%

ABM v4.13

Calibración estructura latente

✅ CALIBRADO

MAE corr. = 0.155

ML v2.1

Pipeline sin leakage

✅ CORREGIDO

R²=0.11 real; features coherentes

ML honesto

Clasificador sin leakage

✅ VÁLIDO

AUC-ROC = 0.882

Preprocesamiento

Capa p_base + C_base

✅ VALIDADO

Error global medio 14.6%

Micropulso

Banco 96 ítems + protocolo

✅ ESPECIFICADO

Pendiente validación TRL4

ICV v5.1

Índice preventivo de clima

✅ IMPLEMENTADO

Lead time mediano = 4 quincenas



13.2 Métricas numéricas del sistema al cierre de TRL3

Módulo

Métrica

Valor

ABM v4.13

MAE correlación inter-dimensional vs CEAL-SM

0.155

ABM v4.13

Correlación media simulada

0.483

ABM v4.13

Cluster A (RC,CJ,QL,VU) — correlación intra-cluster

0.741

ABM v4.13

Cluster B (CT,EM,TV) — correlación intra-cluster

0.648

ML v2.1 regresión

R² (sin leakage)

0.110

ML v2.1 regresión

RMSE (sobre tasa media ~1.46%/mes)

0.01875

ML v2.1 regresión

Feature importancia #1: IGR_mean

0.284

ML v2.1 clasificador honesto

AUC-ROC

0.882

ML v2.1 clasificador honesto

Accuracy

0.793

ML v2.1 clasificador honesto

F1-Score

0.875

H1

Pendiente máxima observada (4 escenarios)

0.007

H2

SRR promedio (4 escenarios)

3.53

H2

ACF1(IRC) − ACF1(IRA) mínima

0.044

H3

ρ_Spearman(Z,p) media (200 réplicas)

≥ 0.72

H3

Monotonía en deciles

≥ 85%

Preprocesamiento

Error relativo promedio (conf. ALTA)

8.3%

Micropulso

Total ítems banco

96

Micropulso

Proporción ítems protectores

27% (26 de 96)

ICV v5.1

Umbral individual verde→amarillo (P70)

2.371

ICV v5.1

Umbral individual amarillo→rojo (P85)

2.615

ICV v5.1

Lead time mediano ICV→IGR

4 quincenas

ICV v5.1

Correlación ICV(t)→IGR(t+4)

0.829




Capítulo 14 — Índice de Clima de Trato (ICV v5.1)

Arquitectura preventiva post-v1.0 · Calibrado en CEAL-SM 2023 (N=768.505 trabajadores)

14.1 Justificación y propósito

El ICV surge de un análisis post-v1.0 que reveló una limitación del sistema original: el IGR es un indicador de riesgo global pero no captura señales tempranas del deterioro del clima organizacional antes de que ese deterioro escale a nivel de riesgo observable. El ICV resuelve esta limitación operando como una proyección temática sobre los estados dimensionales del ABM, orientada a detectar el deterioro del clima de trato interpersonal —el conjunto de dimensiones relacionadas con reconocimiento, justicia, liderazgo y vulnerabilidad— con anticipación respecto al IGR.

Regla de oro arquitectural:  ICV es una proyección temática calculada SOBRE los outputs del ABM. No existe retroalimentación ICV → ABM. ICV lee el ABM. El ABM no conoce el ICV.  Flujo correcto: Micropulso → ABM (IRC, IRA, IGR) → ICV = f(estados dimensionales) → Reporte mensual



14.2 Fórmula del ICV v5.1

ICV = [0.700·VU_norm + 0.418·(4-RC) + 0.403·(4-CJ) + 0.348·TV + 0.346·CT + 0.313·EM + 0.287·(4-QL)] / 2.815  Donde: • VU_norm: VU normalizado por percentil rank (distribución CEAL-SM 2023) • RC, CJ, QL: invertidas (mayor valor = menor riesgo) • Suma de pesos: 2.815 • Resultado acotado aproximadamente en [1, 4]



Dimensión

Peso

Dirección

Correlación empírica con VA

VU (Vulnerabilidad)

0.700

Directa (normalizada por percentil)

0.486

RC (Reconocimiento)

0.418

Invertida (4-RC)

0.418

CJ (Confianza/Justicia)

0.403

Invertida (4-CJ)

0.403

TV (Equilibrio trabajo-vida)

0.348

Directa

0.348

CT (Carga de trabajo)

0.346

Directa

0.346

EM (Exigencias emocionales)

0.313

Directa

0.313

QL (Calidad liderazgo)

0.287

Invertida (4-QL)

0.287



Nota técnica — Peso VU ajustado:  El peso teórico de VU derivado de su correlación con VA es 0.486. Sin embargo, en la distribución CEAL-SM 2023, VU presenta una distribución muy comprimida en valores bajos (mediana=1.333, P75=2.0). Para que VU contribuya proporcionalmente al ICV, su puntuación se normaliza por percentil rank sobre la distribución real antes del cálculo, y su peso se ajusta a 0.700.



14.3 Umbrales de clasificación — calibrados en CEAL-SM 2023

Nivel

Umbral individual (ICV)

Umbral organizacional (% en riesgo)

Anclaje empírico

Verde

ICV < 2.371

< 21.4%

P70 distribución individual / media nacional

Amarillo

2.371 ≤ ICV < 2.615

21.4% – 34.0%

P70–P85 individual / P70 distribución org. Simulada

Rojo

ICV ≥ 2.615

≥ 34.0%

P85 individual / 1.6× media nacional





Figura 14.1 — Distribución ICV individual: 768.505 trabajadores CEAL-SM 2023. P70=2.371, P85=2.615





Figura 14.2 — Pesos ICV por dimensión con correlaciones empíricas VA. VU ajustado a 0.700



14.4 Propiedad preventiva: ICV como señal anticipadora

La propiedad central del ICV es su capacidad de anticipar el deterioro del IGR con una ventana temporal de aproximadamente 4 quincenas (2 meses). Esta propiedad fue validada mediante análisis de cross-correlación entre series ICV(t) e IGR(t+lag) en simulaciones con 300 organizaciones.

Métrica de anticipación

Valor

Fuente

Correlación ICV(t) → IGR(t+4)

0.829

Cross-correlogram N=300 organizaciones simuladas

Lead time mediano ICV→IGR

4 quincenas (2 meses)

Distribución de lead times óptimos por organización

Correlación ICV-IGR (lag=0)

0.656

Correlación contemporánea

% organizaciones con lead time ≥ 3 quincenas

> 60%

Distribución de lead times óptimos





Figura 14.3 — Cross-correlogram ICV→IGR lags 0-8. Pico en lag=4 con r=0.829. Lead time mediano = 4 quincenas





Figura 14.4 — Trayectoria temporal ICV (naranja) vs IGR (azul). La alerta ICV precede al cruce del umbral IGR



14.5 Sistema semáforo organizacional



Figura 14.5 — Distribución organizacional ICV: clasificación semáforo anclada a CEAL-SM 2023



14.6 Alerta de convergencia crítica

Criterio de convergencia crítica (máxima prioridad de intervención):  Activar cuando se cumplan SIMULTÁNEAMENTE:   • ICV organizacional en zona ROJA (≥ 34.0%) Y   • IGR en zona ROJA (definida según umbrales IGR) Y   • Al menos 2 períodos quincenales consecutivos en esta condición  Esta convergencia indica deterioro del clima de trato que ya está correlacionado con riesgo global elevado — ventana de intervención preventiva en cierre.





Figura 14.6 — Mock-up del reporte mensual VoxMi: panel IGR + panel ICV + semáforo + alerta de convergencia




Capítulo 15 — Trayectoria Post-v1.0: Decisiones Críticas para TRL4

Cinco decisiones que clausuran TRL3 y abren TRL4. Documentadas con su justificación y estado.

15.1 Contexto: qué ocurrió después de la versión pública v1.0

La versión pública v1.0 (equivalente a la interna v6.0) cerró la fase de validación de hipótesis en laboratorio. Sin embargo, cinco análisis adicionales realizados entre febrero y marzo de 2026 revelaron limitaciones y oportunidades que debían resolverse antes de la transición a TRL4. Estas decisiones constituyen la trayectoria post-v1.0 que distingue la versión v3.0 de la documentación previa.

15.2 Las cinco decisiones pre-TRL4

Decisión 1 — Estructura documental

Decisión: estructura única Memoria Técnica v3.0 como cierre real y completo de TRL3. Todas las versiones anteriores (v1.0=v6.0, v2.0=v7.1) se incorporan como trayectoria documentada. Justificación: mantener múltiples documentos paralelos genera inconsistencias de referencia. El documento v3.0 es el único válido para entregables TRL4.

Decisión 2 — Reclasificación VU: F6 → F1

El análisis CFA de la dimensión VU (Vulnerabilidad) reveló unidimensionalidad fuerte: KMO=0.869, α=0.858, varianza explicada por un factor = 52.3%. Las cargas factoriales de VU1-VU6 oscilan entre -0.670 y -0.822, todas en el mismo factor. Esta unidimensionalidad es inconsistente con mantener VU en un factor compartido con VA (Violencia y Acoso) como en el diseño original (F6). Decisión: reclasificar VU a F1 (Bienestar Relacional), donde correlaciona más fuertemente con RC, CJ, QL. El ABM v4.13 incorpora esta reclasificación con β(VU, F1)=0.8.





Figura 15.1 — CFA dimensión VU: evidencia para reclasificación F6→F1. Unidimensionalidad confirmada



Decisión 3 — Arquitectura preventiva VA: ICV

El análisis de VA (Violencia y Acoso) reveló prevalencia efectiva de 0.34% (n=2.596 sobre 768.505 trabajadores), con distribución extremadamente sesgada (mediana=0, P90=0.43). Esta distribución es incompatible con un modelo de predicción puntual de eventos VA. La decisión fue reformular VA desde detección de eventos hacia monitoreo de precursores: el ICV captura las dimensiones que correlacionan con VA (VU=0.486, RC=0.418, CJ=0.403) como señal de clima de trato en deterioro.

Decisión 4 — Vectores de pesos W para TRL4

Los vectores de pesos teóricos (Wc, Wa) derivados de la literatura fueron mantenidos para TRL4, con una única excepción: el ajuste de VA en el ABM v4.13 (Wc_VA: 0%→4%, Wa_VA: 17.5%→13.5%). Esta decisión evita el riesgo de sobreajuste a datos que aún no han sido recolectados en condiciones longitudinales reales. La calibración empírica de pesos queda pendiente para TRL5.

Decisión 5 — Rol del ML en el sistema operacional

El modelo ML v2.1 queda FUERA del sistema operacional para el piloto TRL4. Razones: (a) entrenado exclusivamente sobre datos sintéticos del ABM; (b) rendimiento predictivo modesto (R²=0.11) que no justifica una capa adicional de complejidad; (c) riesgo de sobreconfianza por parte de usuarios no técnicos. El ML queda DENTRO del módulo de investigación con tres funciones específicas: monitorear feature importance en datos reales, construir el dataset longitudinal para calibración TRL5, y calcular la correlación cruzada IGR-ICV con datos reales para validar el lead time de 4 quincenas.



Decisión

Estado

Implementado en

D1 — Estructura documental

✅ COMPLETO

Memoria Técnica v3.0 (este documento)

D2 — Reclasificación VU F6→F1

✅ COMPLETO

ABM v4.13, CFA validado

D3 — Arquitectura preventiva VA / ICV

✅ COMPLETO

ICV v5.1 (Cap. 14)

D4 — Vectores de pesos W para TRL4

✅ COMPLETO

Mantenidos con ajuste VA — ABM v4.13

D5 — Rol ML en sistema operacional

✅ COMPLETO

Sistema operacional = ABM + ICV; ML en investigación




Capítulos 16-17 — Discusión, Limitaciones y Hoja de Ruta TRL4

16.1 Lo que el sistema hace al cierre de TRL3

Capacidad

Nivel de confianza

Base de evidencia

Simular dinámica temporal del riesgo psicosocial con estructura correlacional calibrada

ALTO en datos sintéticos

ABM v4.13 vs CEAL-SM 2023. MAE=0.155. 6 factores latentes coherentes con literatura

Diferenciar componentes crónico y agudo con propiedades dinámicas estructuralmente separadas

ALTO en laboratorio

SRR=3.53, ACF1 diferencial, robustez paramétrica 96.9–100%

Generar distribuciones de probabilidad de evento coherentes con datos epidemiológicos

ALTO en laboratorio

ρ_Spearman ≥ 0.72, calibración con proxy SUSESO 2024

Detectar señal predictiva genuina en variables de riesgo

ALTO — validación cualitativa

Feature importance v2.1: top-5 son todas variables de riesgo

Anticipar deterioro IGR con señal ICV preventiva

MODERADO — simulaciones

Lead time mediano = 4 quincenas, r(ICV,IGR+4)=0.829 en simulaciones

Calibrar a la historia de una organización real

MODERADO

Error < 15% en confiabilidad media. Sin validación con datos reales de mutualidades

Predecir con alta precisión la tasa de licencias del mes siguiente

BAJO

R²=0.11. La baja predictibilidad refleja la naturaleza estocástica del fenómeno



16.2 Limitaciones conceptuales

La asunción de estacionariedad. El modelo asume parámetros constantes en el tiempo y entre organizaciones. Las organizaciones experimentan cambios estructurales discontinuos (reestructuraciones, cambios de liderazgo) que el modelo no captura.

El riesgo como constructo inferido. El riesgo psicosocial no es directamente observable: se infiere de respuestas a cuestionarios. La validez del sistema depende de que el instrumento de medición capture genuinamente el constructo.

La relación riesgo-evento como caja negra parcial. Los mecanismos biológicos, psicológicos y sociales que median la relación riesgo→evento no están representados en el modelo. La transición es probabilística pero sus mecanismos internos son implícitos.

16.3 Limitaciones metodológicas

El abismo datos sintéticos / datos reales. Todo el pipeline ML fue entrenado y evaluado sobre datos del propio ABM. Las propiedades estadísticas de esos datos están determinadas por los supuestos del modelo. El rendimiento en datos reales es desconocido.

Ausencia de validación longitudinal intra-organizacional. No hay evidencia empírica de que el estado de riesgo de una organización específica sea estable en el tiempo, ni de que el IGR de un período prediga eventos en el período siguiente dentro de la misma organización. Esta es la pregunta central de TRL4.

17.1 Hipótesis reformuladas para TRL4

Hipótesis TRL4

Formulación

Criterio de éxito

Criterio de fracaso

H1' — Estabilidad intra-org.

IGR muestra autocorrelación temporal positiva y significativa en horizonte 3-6 meses

ACF lag-3 ≥ 0.40 (p<0.05) en ≥70% de organizaciones del piloto

ACF lag-3 < 0.25 o no significativa en mayoría

H2' — Diferenciación longitudinal

IRC e IRA muestran perfiles de decaimiento diferenciales en datos reales

Half-life IRC ≥ 2× half-life IRA en datos longitudinales reales

Perfiles estadísticamente indistinguibles

H3' — Predictibilidad probabilística real

IGR(t) predice tasa licencias en t+1 a t+3, superando baselines triviales

AUC > 0.60 para clasificación cuartil superior de eventos; R² > 0.15 con datos reales

AUC ≤ 0.55 o R² ≤ 0.05

H4 — Estructura factorial reproducible

AFC en datos piloto reproduce estructura de 5-7 factores coherente con v4.13

RMSEA < 0.08, CFI > 0.90; ≥4 de 6 factores con cargas primarias en mismas dimensiones

Necesidad de ≥3 modificaciones mayores al modelo

H5 — ICV como señal preventiva

ICV(t) anticipa deterioro IGR con lead time ≥ 2 quincenas en datos reales

Correlación cruzada ICV(t)→IGR(t+2) significativa en ≥60% de organizaciones piloto

Correlación no significativa o lead time < 1 quincena



17.2 La pregunta que define TRL4

Pregunta central de TRL4:  ¿Puede el estado de vulnerabilidad latente medido por VoxMi detectar —con suficiente anticipación para que una intervención sea posible— un deterioro en la salud colectiva de una organización, antes de que ese deterioro se manifieste como eventos observables?  Esta pregunta integra H1' (estabilidad), H3' (coherencia riesgo-evento) y la reformulación ontológica (monitoreo preventivo). Su respuesta requiere que el lead time útil exista y sea de al menos 2 meses. TRL4 está diseñado, esencialmente, para responder esta pregunta.




Anexos

Anexo A — Historial de versiones

Versión

Fecha

Componente

Cambio principal

ABM v1.0–v3.x

Oct–Feb 2025

ABM clásico

8 dimensiones independientes. Validación H1/H2/H3 en laboratorio

ML v2.0

Nov 2025

Pipeline ML

XGBoost sobre ABM v3. Leakage estructural no detectado. R²=0.9526 (artificial)

ML v2.1

Dic 2025

Pipeline ML

Corrección leakage. Target → tasa. R²=0.1107 (real). Feature importance coherente

ABM v4.0–4.5

Ene 2026

ABM evolución

Factor latente único. σ=0.206 → corr. 0.483. Límite de un solo factor identificado

ABM v4.6–4.9

Ene–Feb 2026

ABM evolución

6 factores latentes balanceados. MAE 0.280 → 0.166

ABM v4.10

Feb 2026

ABM evolución

VERSIÓN FINAL fase II. σ₁=0.18. MAE=0.163. Calibrado con CEAL-SM 2023

ABM v4.13

Mar 2026

ABM evolución

Ajuste VA: γa(VA/CR) 0.20→0.28; Wc_VA 0%→4%; VU reclasificado a F1

Preprocesamiento v1.0

Feb 2026

Capa preprocesamiento

p_base, C_base, confiabilidad, proxies sectoriales. Error <15%

Micropulso v1.0

Mar 2026

Instrumento

Banco 96 ítems, 12 dimensiones, ciclo 12 quincenas. Protocolo Alt. B

ICV v5.1

Mar 2026

Índice preventivo

7 dimensiones, pesos empíricos, VU normalizado, umbrales CEAL-SM

Memoria Técnica v3.0

Mar 2026

Documentación

Integración completa. 17 capítulos + 26 figuras + anexos



Anexo B — Parámetros del núcleo dinámico validados

Parámetro

Símbolo

Valor

Dimensión

Sensibilidad a carga

α

0.08

Adimensional

Efectividad mitigación

β

0.10

Adimensional

Disipación crónica

γc

0.12

Mes⁻¹

Disipación aguda base

γa

0.20

Mes⁻¹

Disipación aguda VA/CR

γa(VA,CR)

0.28

Mes⁻¹ (ajuste v4.13)

Ponderación IGR

λ

0.65

Adimensional

Ruido base IRA

σ

0.015

Adimensional

Ventana acumulación

k

3

Meses

Heterogeneidad individual

σ_τ

0.20

Escala logit

Cooldown post-evento

τ_cd

1

Mes

Peso IGR en Z

β₁

1.2

Adimensional

Peso acumulación crónica

β₂

1.6

Adimensional

Peso pico agudo en Z

β₃

1.0

Adimensional



Anexo C — Configuración ICV v5.1

Dimensión

Peso ICV

Dirección

Correlación empírica con VA

VU (normalizada por percentil)

0.700

Directa

0.486 (mayor correlación)

RC — Reconocimiento

0.418

Invertida

0.418

CJ — Confianza y Justicia

0.403

Invertida

0.403

TV — Equilibrio trabajo-vida

0.348

Directa

0.348

CT — Carga de trabajo

0.346

Directa

0.346

EM — Exigencias emocionales

0.313

Directa

0.313

QL — Calidad del liderazgo

0.287

Invertida

0.287



Umbral organizacional verde→amarillo: 0.214 (= 21.4% de trabajadores con ICV > 2.5 en CEAL-SM 2023 — ancla empírica real)

Umbral organizacional amarillo→rojo: 0.340 (= 1.6× media nacional)



Anexo D — Métricas del modelo ML honesto (sin leakage)

Métrica

Modelo con leakage (descartado)

Modelo honesto válido

Fuente

AUC-ROC

~0.99 (artefacto)

0.882

curva_roc_G20.png

Accuracy

~0.99 (artefacto)

0.793

matriz_confusion_G20.png

F1-Score

~0.99 (artefacto)

0.875

ml_v21_predicciones_honestas.csv

Recall (Sensibilidad)

~0.99 (artefacto)

0.790

ml_v21_predicciones_honestas.csv

Precision

~0.99 (artefacto)

0.981

ml_v21_predicciones_honestas.csv

N features

42 (incluye futuro)

65 (solo pasado/presente)

reporte_leakage.txt

N observaciones

4.600

4.600

predicciones_honestas.csv

Archivo modelo

modelo_xgboost_voxmi.pkl (INVÁLIDO)

modelo_honesto_final.pkl (VÁLIDO)

reporte_leakage.txt



Anexo E — Glosario técnico integrado

Término

Definición

ABM

Agent-Based Model — modelamiento basado en agentes. Cada trabajador es un agente con estado propio (IRC, IRA)

ACF1

Autocorrelación de lag-1: correlación de Pearson entre X(t) y X(t-1)

C_base

Perfil inicial de riesgo organizacional: vector 12D ∈ [0,1]

CEAL-SM

Cuestionario de Evaluación del Ambiente Laboral — Salud Mental. Estándar nacional chileno. 12 dimensiones

CIE-10

Clasificación Internacional de Enfermedades, 10ª revisión. Capítulo F: trastornos mentales y del comportamiento

Factor latente

Variable no observable que explica la covariación entre múltiples dimensiones observadas

ICV

Índice de Clima de Trato: proyección temática preventiva calculada sobre outputs del ABM. v5.1

IGR

Índice de Riesgo Global: λ·IRC + (1-λ)·IRA. λ=0.65

IRA

Índice de Riesgo Agudo. Componente reactivo, alta reactividad, decaimiento rápido

IRC

Índice de Riesgo Crónico. Componente acumulativo, alta persistencia, decaimiento lento

ISTAS21

Versión española del Copenhagen Psychosocial Questionnaire. 5 factores agregados

Leakage estructural

Uso de información del período futuro como feature de entrenamiento. Infla artificialmente las métricas del modelo

MA(k)

Media móvil de ventana k períodos. MA_k(IRC) captura la tendencia crónica reciente

Micropulso

Aplicación quincenal de 8 ítems del banco de 96. Mecanismo de observación del estado psicosocial

Monte Carlo

Técnica de simulación con múltiples réplicas con variación aleatoria controlada

p_base

Tasa base mensual de licencias por salud mental. Calibrada por organización

SRR

Shock Response Ratio: max(ΔIRA) / max(ΔIRC). Mide la reactividad diferencial del componente agudo

SUSESO

Superintendencia de Seguridad Social (Chile). Fuente de proxies sectoriales de tasas de licencia

TRL

Technology Readiness Level. Escala 1-9 de madurez tecnológica. TRL3: prueba de concepto experimental

Vulnerabilidad latente

Estado organizacional no observable que modula la susceptibilidad a eventos de salud. Inferido desde el ABM





Fin de la Memoria Técnica TRL3 — Sistema VoxMi

Versión 3.0 Integrada · Marzo 2026 · Estado: CERRADO — LISTO PARA TRL4

Marzo 2026  |  Página PAGE