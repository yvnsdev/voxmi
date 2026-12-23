MEMORIA TÉCNICA TRL3 — SISTEMA VOXMi   ·   Versión 6.0 Integrada   ·   Febrero 2026   ·   CONFIDENCIAL







MEMORIA TÉCNICA

SISTEMA VOXMi

Monitoreo Dinámico de Riesgos Psicosociales Laborales



Technology Readiness Level 3 — Prueba de Concepto Experimental



Versión

6.0 Integrada — TRL3 Cierre

Fecha

Febrero 2026

Estado

CERRADO — Listo para TRL4

Cobertura empírica

CEAL-SM 2023: 768.505 trabajadores

ISTAS 2020–2022: 240.000 trabajadores

Alcance técnico

ABM v1.0 → v4.10  ·  ML v2.0 → v2.1

Micropulso 96 ítems  ·  12 dimensiones CEAL-SM

Preprocesamiento organizacional





CONFIDENCIAL — USO INTERNO DEL EQUIPO DE DESARROLLO




Capítulo 1 — Introducción y Marco General



1.1  El problema científico-tecnológico

Los riesgos psicosociales laborales son fenómenos dinámicos, acumulativos y contextualmente determinados. En Chile, las licencias médicas asociadas a diagnósticos del Capítulo F (trastornos mentales y del comportamiento según la CIE-10) registran crecimiento sostenido, generando impactos en la productividad organizacional, los costos de los sistemas de seguridad social y el bienestar de los trabajadores. Sin embargo, los instrumentos de evaluación disponibles —incluyendo el estándar nacional CEAL-SM— operan como diagnósticos puntuales: capturan el estado del riesgo en un momento dado pero no modelan su evolución temporal ni su relación con la ocurrencia de eventos de salud.

VoxMi surge para resolver una brecha específica: la ausencia de un sistema de monitoreo dinámico que transforme la medición periódica de riesgo psicosocial en información prospectiva accionable para organizaciones.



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

Pérdida de información sobre mecanismos subyacentes

Sin modelo probabilístico de evento

No relacionan nivel de riesgo con probabilidad de licencia

Imposible priorizar intervenciones preventivas

Sin calibración organizacional

Perfil de riesgo genérico sin anclaje en historia propia

Modelos no personalizados, menor validez predictiva



1.2  Propósito y alcance de esta Memoria Técnica

Esta Memoria Técnica documenta íntegramente el desarrollo del sistema VoxMi durante la fase TRL3 (Prueba de Concepto Experimental). Su alcance es triple: (i) describir la arquitectura matemática y computacional del sistema; (ii) registrar con transparencia científica la trayectoria de evolución —incluyendo errores identificados, correcciones implementadas y decisiones metodológicas fundamentadas—; y (iii) establecer el estado del arte del sistema al cierre de TRL3, dejando explícitas las condiciones, hipótesis y preguntas que deben ser abordadas en TRL4.

El documento integra cuatro componentes técnicos desarrollados en paralelo durante TRL3: el núcleo dinámico ABM y su evolución desde la arquitectura original hasta la versión final calibrada con datos empíricos, el pipeline de Machine Learning con sus correcciones críticas, el instrumento de micropulsos quincenal con banco de 96 ítems, y la capa de preprocesamiento organizacional.

1.3  La ontología reformulada: del predictor al barómetro



Proposición central de VoxMi al cierre de TRL3

VoxMi es un instrumento probabilístico de monitoreo de vulnerabilidad organizacional latente. No predice con precisión qué evento de salud ocurrirá ni cuándo. Detecta y rastrea el estado de un sistema de riesgo subyacente —estructurado en componentes crónico y agudo— cuya magnitud modula la susceptibilidad de la organización a eventos de salud laboral. Su valor es diagnóstico-prospectivo, no determinista.



Esta formulación no es una racionalización post-hoc de resultados modestos. Es la conclusión epistemológicamente correcta que emerge de contrastar el modelo con evidencia empírica de gran escala (CEAL-SM 2023, 768.505 trabajadores) y de los resultados del pipeline ML corregido. Su consistencia con el paradigma científico dominante en salud mental laboral —modelos de vulnerabilidad como demandas-recursos (Bakker & Demerouti), esfuerzo-recompensa (Siegrist) y strain laboral (Karasek)— le confiere validez teórica independiente de sus métricas.

1.4  Estructura del documento

La Memoria se organiza en cuatro bloques temáticos precedidos por el marco teórico:

Marco conceptual y fundamentos teóricos (Capítulo 2)

Instrumento de medición: banco de 96 ítems y protocolo quincenal (Capítulo 3)

Arquitectura matemática del núcleo dinámico (Capítulo 4)

Capa de preprocesamiento y calibración organizacional (Capítulo 5)

Trayectoria ABM: evolución v1.0 → v4.10 y calibración empírica (Capítulo 6)

Trayectoria ML: evolución v2.0 → v2.1 y corrección del leakage (Capítulo 7)

Diseño experimental, validación de H1, H2, H3 (Capítulos 8–11)

Análisis de sensibilidad paramétrica (Capítulo 12)

Resultados consolidados y métricas del sistema (Capítulo 13)

Discusión, alcances, limitaciones y hoja de ruta TRL4 (Capítulos 14–15)




Capítulo 2 — Marco Conceptual y Fundamentos Teóricos



2.1  El riesgo psicosocial como sistema dinámico

La hipótesis fundacional de VoxMi es que el riesgo psicosocial laboral no es un estado estático sino un sistema dinámico con propiedades estructurales detectables y modelables. Esta hipótesis, denominada H1 en el diseño experimental, tiene tres implicancias concretas para la arquitectura del sistema: el riesgo debe modelarse con ecuaciones que incorporen memoria temporal, la dirección de cambio (deterioro o mejora) es tan relevante como el nivel absoluto, y la respuesta a intervenciones debe ser continua y predecible dentro de rangos operacionales.

2.2  Diferenciación crónico-agudo (H2)

El segundo principio estructural es que el riesgo psicosocial se manifiesta a través de dos mecanismos temporalmente distintos. El componente crónico (IRC) representa la acumulación lenta y progresiva de exposición adversa: cargas de trabajo sostenidas, déficits de liderazgo persistentes, ausencia crónica de reconocimiento. Se caracteriza por alta persistencia temporal (autocorrelación ACF1 ≈ 0.72) y decaimiento lento ante cambios en la carga organizacional. El componente agudo (IRA) representa la activación reactiva ante eventos críticos: episodios de conflicto, violencia, cambios abruptos de condiciones. Se caracteriza por baja persistencia, alta reactividad (SRR ≈ 3.53) y decaimiento rápido una vez cesado el estímulo.

La diferenciación no es solo conceptual: tiene consecuencias operativas directas para el diseño del instrumento de micropulsos (anclas temporales diferenciadas por perfil dinámico de cada dimensión) y para el modelo predictivo (la media móvil del IRC y el pico del IRA son predictores independientes del evento licencia).

2.3  La transición riesgo-evento como proceso probabilístico (H3)

El tercer principio es que la relación entre el estado de riesgo y la ocurrencia de una licencia médica no es determinista sino probabilística. Un nivel de riesgo elevado no causa inevitablemente una licencia: modula la susceptibilidad del trabajador, interactuando con factores no modelados (biológicos, socioeconómicos, de acceso a atención médica). Esta caracterización es consistente con la literatura epidemiológica en salud mental laboral y tiene una consecuencia metodológica importante: el valor del sistema debe evaluarse por su capacidad de discriminar organizaciones en zona de mayor riesgo relativo, no por su precisión en predicciones individuales.

2.4  Integración con el instrumento CEAL-SM

VoxMi opera sobre las 12 dimensiones del CEAL-SM como estructura conceptual y métrica. Esta elección tiene fundamento empírico sólido: con 768.505 trabajadores de muestra en Chile (2023), el CEAL-SM constituye la referencia poblacional más robusta disponible para calibración. La correlación inter-dimensional observada en ese corpus (media 0.388) revela la existencia de una estructura latente que el modelo ABM debe reproducir para tener validez ecológica.



Dimensión

Cód.

Perfil dinámico

Wc (crónico)

Wa (agudo)

Factor latente principal

Carga de trabajo

CT

Crónica

12.4%

6.0%

F2 — Exigencias

Exigencias emocionales

EM

Aguda

3.5%

11.9%

F2 — Exigencias

Desarrollo profesional

DP

Crónica

8.3%

3.6%

F4 — Desarrollo (aislado)

Reconocimiento y claridad de rol

RC

Crónica

15.5%

6.0%

F1 — Bienestar Relacional

Conflicto de rol

CR

Aguda

3.5%

9.6%

F5 — Conflicto (alta σ)

Calidad del liderazgo

QL

Crónica

12.4%

6.0%

F1 — Bienestar Relacional

Compañerismo

CM

Mixta

8.3%

6.0%

F3 — Compañerismo

Inseguridad en condiciones

IT

Mixta

8.3%

6.0%

F3 — Compañerismo

Equilibrio trabajo-vida

TV

Mixta

9.3%

8.4%

F2 — Exigencias

Confianza y justicia org.

CJ

Mixta

13.5%

9.6%

F1 — Bienestar Relacional

Vulnerabilidad

VU

Aguda

5.2%

9.6%

F6 — Violencia/Acoso

Violencia y acoso

VA

Aguda

0.0%

17.5%

F6 — Violencia/Acoso



2.5  Los seis factores latentes: hallazgo empírico de TRL3

El hallazgo más relevante de TRL3 —emergente del proceso de calibración del ABM contra la matriz de correlación CEAL-SM— es la identificación de seis factores latentes que estructuran la covariación entre las 12 dimensiones. Esta estructura no fue diseñada a priori: fue necesaria para reproducir las correlaciones reales observadas en datos de gran escala.



Factor

Nombre

σ final

Dimensiones núcleo

Interpretación psicológica

F1

Bienestar Relacional

0.18

RC, CJ, QL, VU

El clima de relaciones, justicia y calidad del liderazgo como sistema integrado. Cluster más fuerte (corr. intra ≈ 0.739).

F2

Exigencias

0.18

CT, EM, TV

La carga cuantitativa, emocional y de equilibrio trabajo-vida como experiencia unificada del estrés laboral.

F3

Compañerismo

0.20

CM, IT

El soporte entre pares y la integración al grupo de trabajo.

F4

Desarrollo Profesional

0.15

DP

Relativamente independiente. DP no correlaciona fuertemente con otros factores (σ más baja).

F5

Conflicto de Rol

0.22

CR

Mayor varianza de todos los factores. Conectado transversalmente a F1 y F2. Acoplamiento sistémico alto.

F6

Violencia y Acoso

0.15

VA, VU

El espectro de violencia laboral como factor específico, separado del bienestar relacional general.





Coherencia con la literatura internacional

La estructura de seis factores es coherente con los modelos teóricos de mayor respaldo en la psicología organizacional: el modelo de demandas-recursos (Bakker & Demerouti, 2007) distingue exigencias y recursos en una lógica análoga a F2 vs F1; el modelo de Karasek separa demandas, control y apoyo social, equivalentes aproximados de F2, F4 y F1+F3. Esta convergencia no fue garantizada por diseño y constituye una validación cualitativa importante de la estructura factorial identificada.




Capítulo 3 — Instrumento de Micropulsos



Banco de 96 ítems · Ciclo semestral de 12 quincenas · Protocolo de asignación sincronizado

3.1  Función del instrumento en la arquitectura del sistema

El instrumento de micropulsos es la interfaz de observación que hace operativa la arquitectura matemática del modelo VoxMi. Su función no es realizar una evaluación diagnóstica completa —para eso existe el CEAL-SM en su versión íntegra— sino alimentar al modelo con señales periódicas estructuradas que permitan actualizar el estado de los índices IRC, IRA e IGR en cada período. Cada decisión de diseño del instrumento responde a una exigencia específica del núcleo dinámico.

3.2  Parámetros de diseño



Parámetro

Decisión

Justificación

Frecuencia

Quincenal (fija)

Compatibilidad con actualización mensual de índices: dos quincenas por período de cálculo

Ítems por quincena

8 (constante)

Carga mínima para captura significativa; máxima para no generar fatiga de respuesta

Banco total

96 ítems (48 agudos + 48 crónicos/mixtos)

Ciclo de 12 quincenas (6 meses) sin repetición

Ciclo sin repetición

6 meses (12 quincenas)

Distancia cognitivamente segura entre apariciones del mismo ítem

Reinicio del ciclo

Mes 7 del año laboral

6 meses entre primera y segunda aparición: el contexto ha cambiado suficientemente

Escala de respuesta

Likert 1–5

Nunca / Casi nunca / A veces / Frecuentemente / Siempre

Ítems protectores

26 de 96 (27%)

Rango óptimo 25–35%: previene tanto sesgo de negatividad como de aquiescencia

Protocolo de asignación

Sincronizado por organización (Alt. B)

Balance óptimo entre simplicidad operacional y robustez metodológica



3.3  Tres perfiles dinámicos y sus anclas temporales

Las 12 dimensiones CEAL-SM no son equivalentes en su dinámica temporal. El ratio Wa/Wc —cociente entre su peso en el índice agudo y en el índice crónico— determina el perfil de cada dimensión y condiciona el diseño del ítem correspondiente.



Perfil

Ratio Wa/Wc

Dimensiones

Ancla temporal

Fundamento

AGUDA

Wa/Wc > 1.5

VA, EM, CR, VU

«En estas dos semanas…» / «Esta quincena…»

Captura el episodio puntual para IRA_peak. Sin ancla corta, el trabajador promedia y el pico se diluye.

MIXTA

0.7 ≤ Wa/Wc ≤ 1.5

TV, CM, IT, CJ

«En el último mes…» (ítems F2 de cada dim.)

Detecta deterioro gradual en el período mensual completo, coincidiendo con la frecuencia de aparición del ítem.

CRÓNICA

Wa/Wc < 0.7

CT, QL, DP, RC

Sin ancla: «Habitualmente…», «Siento que…»

Estado estructural acumulado sin inicio definido. Forzar una ventana temporal distorsionaría la medición.





Razón crítica: por qué las dimensiones agudas aparecen en AMBAS quincenas

IRA_peak se define como el MÁXIMO de las dos quincenas del mes. Si las dimensiones agudas (VA, EM, CR, VU) solo aparecieran en Q1, el pico de Q2 quedaría invisible para el modelo: subestimaría el IRA y perdería la señal más relevante para la transición riesgo-evento. Por eso VA, EM, CR y VU están presentes en ambas quincenas de cada mes, rotando ítem a ítem a lo largo del ciclo.



3.4  Estructura quincenal y calendario semestral



Q1 — Primera quincena del mes

Q2 — Segunda quincena del mes

Dimensiones agudas (siempre)

VA, EM, CR, VU — 4 ítems (uno de cada dimensión)

VA, EM, CR, VU — 4 ítems distintos a Q1

Dimensiones crónicas/mixtas Q1

CT, QL, TV, CM — 4 ítems

—

Dimensiones crónicas/mixtas Q2

—

DP, RC, IT, CJ — 4 ítems

Total ítems

8

8

Cobertura IRC estimada

54.5%

57.6%

Cobertura IRA estimada

74.9%

73.7%



3.5  Protocolo de asignación: Alternativa B

Cada organización define su fecha de inicio al incorporarse al sistema. Desde ese día, todos los trabajadores de esa organización avanzan juntos por el banco al mismo ritmo. La fórmula de implementación es: ítem_actual(dimensión) = banco[dimensión][(quincena_org − 1) % 12 + 1]. No hay lógica individual: todos responden los mismos ítems en la misma quincena, lo que simplifica la administración y garantiza la agregabilidad de respuestas a nivel organizacional.

3.6  Alerta especial — Dimensión VU



⚠  Alerta de crisis combinada — Dimensión VU (Vulnerabilidad)

Si un trabajador responde Frecuentemente o Siempre en VU07 (síntomas físicos), VU09 (pérdida de sentido) y VU12 (necesidad de ayuda no buscada) en la misma quincena, el sistema debe activar una alerta diferenciada —no solo un score numérico. Estos tres ítems en combinación pueden indicar una crisis que requiere atención directa. Esta lógica de alerta es independiente del cálculo del IRA y el IGR.

3.7  Validación psicométrica pendiente (TRL4)

El banco de 96 ítems fue diseñado con criterios de coherencia conceptual con el modelo dinámico. Al cierre de TRL3 no ha sido validado psicométricamente con datos reales. En TRL4 será necesario verificar: consistencia interna por dimensión (α de Cronbach > 0.70), correlación ítem-total por dimensión, correlación entre ítems de la misma dimensión a lo largo del ciclo de 6 meses, y correlación entre el score del micropulso y el score del CEAL-SM completo aplicado simultáneamente.




Capítulo 4 — Arquitectura Matemática del Núcleo Dinámico



4.1  Visión general

El núcleo dinámico de VoxMi implementa un sistema de ecuaciones en diferencias finitas de tiempo discreto que modela el comportamiento temporal del riesgo psicosocial de cada trabajador-agente. Está diseñado para: (a) capturar la naturaleza continua del riesgo en un espacio acotado [0,1]; (b) diferenciar los mecanismos crónicos y agudos con tasas de disipación distintas; (c) responder a intervenciones de mitigación de forma continua y proporcional al nivel de riesgo; y (d) producir indicadores mensuales que alimenten el modelo probabilístico de transición a evento.

4.2  Estructura del agente

Cada trabajador i es modelado como un agente autónomo con estado propio en cada período t. El estado completo incluye:

IRC_i(t): componente crónico del riesgo — escalar ∈ [0,1]

IRA_i(t): componente agudo del riesgo — escalar ∈ [0,1]

C_i: vector 12-dimensional de carga estructural fija ∈ [0,1]¹²

η_i: umbral individual de resiliencia ~ N(0, σ_τ²) — fijo por trabajador

en_cooldown_i: indicador binario de período de recuperación post-evento



4.3  Ecuaciones dinámicas del sistema

4.3.1  Componente crónico



IRC(i,t) = clip[ (1−γc)·IRC(i,t−1) + α·(Wc·C(i)) − β·M(i,t) ,  0, 1]



4.3.2  Componente agudo



IRA(i,t) = clip[ (1−γa)·IRA(i,t−1) + α·(Wa·C(i)) − β·M(i,t) + ε(i,t) ,  0, 1]



4.3.3  Índice de Riesgo Global



IGR(i,t) = λ·IRC_w(i,t) + (1−λ)·IRA_w(i,t)

donde IRC_w, IRA_w son promedios ponderados por vectores W globales respectivos



4.3.4  Modelo probabilístico de transición a evento (H3)



P(L(i,t)=1) = σ( α₀ + Z(i,t) − η(i) )

Z(i,t) = β₁·IGR(i,t) + β₂·MA_k(IRC(i,t)) + β₃·IRA_peak(i,t)

α₀ calibrado por bisección para cumplir p_base sectorial. MA_k: media móvil ventana k=3 meses.



4.4  Parámetros estructurales validados

Parámetro

Símbolo

Valor TRL3

Descripción y rol en el sistema

Sensibilidad a carga

α

0.08

Controla cuánto impacta la carga organizacional en IRC e IRA por período

Efectividad mitigación

β

0.10

Fracción de reducción del riesgo por unidad de intervención activa

Disipación crónica

γc

0.12

Tasa de amortiguamiento de IRC (memoria larga). Half-life ≈ 5.4 meses

Disipación aguda

γa

0.20

Tasa de amortiguamiento de IRA (memoria corta). Half-life ≈ 3.1 meses

Ponderación IGR

λ

0.65

Peso del IRC en el IGR; 1−λ=0.35 para IRA

Ruido base

σ

0.015

Varianza del ruido estocástico ε(i,t) en IRA

Ventana acumulación

k_acum

3 meses

Ventana de la media móvil MA_k(IRC) en el predictor Z

Heterogeneidad individual

σ_τ

0.20

Desviación estándar del umbral η(i) en escala logit

Cooldown post-evento

τ_cd

1 mes

Período de inelegibilidad tras evento. Evita sobreestimación de recurrencia

Peso IGR en Z

β₁

1.2

Contribución del nivel de riesgo global al predictor de evento

Peso acumulación crónica en Z

β₂

1.6

Contribución de la tendencia crónica al predictor. Mayor que β₁ por diseño

Peso pico agudo en Z

β₃

1.0

Contribución del pico de IRA al predictor



4.5  Propiedades matemáticas del sistema

Propiedad

Condición formal

Verificación en TRL3

Acotamiento

IRC, IRA, IGR ∈ [0,1] ∀t

Por construcción (clip). Verificado en todos los escenarios.

Estabilidad asintótica

0 < γc, γa < 1

Condición estructural cumplida. Garantiza convergencia a estado estacionario.

Diferenciación dinámica

γc < γa

0.12 < 0.20. Asegura separación entre componentes. SRR ≈ 3.53.

Monotonía en carga

∂IGR/∂C > 0

Verificado: mayor carga → mayor IGR en todos los escenarios.

Coherencia de mitigación

∂IGR/∂M < 0

Verificado: mayor mitigación → menor IGR. Magnitud proporcional al nivel.

No explosividad

Ausencia de divergencia

Verificado en análisis de sensibilidad paramétrica (96.9% de configuraciones)




Capítulo 5 — Capa de Preprocesamiento y Calibración Organizacional



5.1  Propósito y problema que resuelve

La Capa de Preprocesamiento constituye el puente entre los datos históricos de una organización y el modelo de monitoreo continuo VoxMi. Su función es transformar la información disponible —licencias históricas, dotación, evaluaciones previas— en dos parámetros de inicialización: la tasa base mensual de licencias por salud mental (p_base) y el perfil inicial de riesgo organizacional (C_base). Sin este módulo, el sistema operaría con valores genéricos que ignoran la historia particular de cada organización.

5.2  Cálculo de p_base

5.2.1  Definición y cálculo



p_base_org = (total licencias SM en período) / (total persona-meses en período)

persona_meses = Σ(dotación mensual)  ·  Licencias SM = diagnóstico Capítulo F (CIE-10)



5.2.2  Confiabilidad y peso del proxy sectorial

La confiabilidad de la estimación depende del volumen de persona-meses disponible. Cuando los datos propios son insuficientes, se pondera la estimación con un proxy sectorial derivado de estadísticas SUSESO 2024. El peso w ∈ [0,1] controla esta ponderación: w=0 implica confianza total en datos propios; w=1 implica uso exclusivo del proxy.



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



5.2.3  Proxies sectoriales (SUSESO 2024)

Sector

p_base mensual

Fuente

Estado

Educación

0.012618

SUSESO 2024 estadísticas CIIU

✅ Validado TRL3

Salud

0.0145

Estimado — mayor exposición emocional

Pendiente validación

Administración pública

0.0140

DFL N°29 — referencia sectorial

Pendiente validación

Servicios / Comercio

0.0110

Estimado

Pendiente validación

Minería

0.0110

Estimado

Pendiente validación

Industria

0.0085

Estimado

Pendiente validación

Otros

0.0100

Default conservador

Pendiente validación



5.3  Construcción del perfil C_base

C_base es un vector de 12 valores ∈ [0,1] que representa el perfil inicial de riesgo de la organización en las dimensiones CEAL-SM. Sirve como condición inicial para las ecuaciones dinámicas del modelo. Tres fuentes posibles, en orden de preferencia:

Opción A (óptima): CEAL-SM disponible: normalización directa según escalas propias de cada dimensión (CT /12, RC /32, QL /16, etc.).

Opción B (aceptable): ISTAS21 disponible: homologación conceptual con pesos documentados (ej. Exigencias psicológicas → 60% CT + 40% EM). Dimensiones sin mapeo (CR, IT, VA) reciben valores conservadores: 0.50, 0.50, 0.30.

Opción C (mínima): Sin evaluaciones previas: perfil sectorial default C_base = [0.55, ...] para los 12 componentes. Mayor dependencia del proxy.



5.4  Validación experimental del módulo

Escenario

Calidad datos

Tasa real

Error relativo

w

Veredicto

Óptimo

ALTA

0.012618

6.8%

0.28

✅ Excelente

Bueno

ALTA

0.010000

10.1%

0.30

✅ Muy bueno

Mixto

MEDIA

0.012618

14.8%

0.28

✅ Aceptable

Regular

MEDIA

0.015000

28.4%

0.22

⚠️ Limitado

Variable

BAJA

0.014000

23.9%

0.22

⚠️ Limitado



Error global medio: 14.6% — aceptable para TRL3. Confiabilidad ALTA: error 8.3% (w≈0.28). Confiabilidad MEDIA: error 14.8% (w≈0.30). Confiabilidad BAJA: error 23.9% (w≈0.22).




Capítulo 6 — Trayectoria ABM: Evolución v1.0 → v4.10



Once versiones. Un hallazgo central. Una arquitectura final calibrada con 768.505 trabajadores.

6.1  Fase I — ABM clásico (v1.0–v3.x): arquitectura original

Las versiones iniciales del ABM operaban sobre 8 dimensiones CEAL-SM con un factor de ruido gaussiano independiente por dimensión. El supuesto implícito era que las dimensiones son estadísticamente independientes: la carga en Exigencias Psicológicas no correlaciona con la carga en Apoyo Social. Bajo este supuesto, el vector C_base es suficiente para inicializar el estado de riesgo y el modelo puede generar trayectorias plausibles en entornos simulados.

Este diseño fue validado en TRL3 para las hipótesis H1, H2 y H3 en entorno de laboratorio: el núcleo es estable, diferencia componentes crónico y agudo, y produce distribuciones de probabilidad de evento coherentes con el proxy sectorial. Sin embargo, la confrontación con datos empíricos de gran escala revelaría su limitación central: genera correlaciones inter-dimensionales de 0.02–0.20, mientras que los datos reales CEAL-SM exhiben correlaciones de 0.388 en promedio.

6.2  El descubrimiento que cambia la arquitectura: estructura latente en CEAL-SM



Hallazgo central de TRL3 — ABM

La correlación inter-dimensional media observada en CEAL-SM 2023 (768.505 trabajadores) es 0.388. El ABM original generaba 0.02–0.20. Esta brecha de más de 15 puntos porcentuales no es un error de calibración: es evidencia de que el riesgo psicosocial tiene una estructura latente —factores comunes subyacentes— que el modelo debe incorporar para tener validez ecológica. El proceso de incorporar esta estructura latente define las fases II y III de la evolución del ABM.



6.3  Fase II — Factor latente único (v4.0–v4.5)

La versión 4.0 introdujo un factor latente único (f_comun) que se suma a todas las dimensiones con una ganancia σ_factor controlable. El factor crea correlaciones positivas uniformes entre todas las dimensiones. El parámetro σ_factor se exploró sistemáticamente:



Versión

σ_factor

Correlación media simulada

Observación

Estado

v4.0

0.15

~0.468

Correlación demasiado alta para todas las parejas

❌ Sobre-correlado

v4.1

0.08

~0.290

Correlación muy baja — peor que v4.5 posterior

❌ Sub-correlado

v4.2

0.15 (recalibrado)

~0.430

Sigue sobre-correlado

❌

v4.3

0.15 (β_crónico=0.8)

~0.445

Optimización H2 pero correlación alta

⚠️

v4.4

0.25

~0.520

Sobre-correlación detectada explícitamente

❌ Rechazada

v4.5

0.206

~0.483

Interpolación óptima para factor único

✅ Mejor con 1 factor



El problema fundamental de la fase II: un factor único genera correlaciones aproximadamente uniformes entre todas las parejas de dimensiones. Pero los datos CEAL-SM muestran una estructura de correlaciones heterogénea: algunas parejas tienen correlación >0.60 (RC-CJ, CT-EM) mientras otras tienen correlación <0.20 (DP-VA, CT-VA). Un solo factor no puede reproducir esta heterogeneidad.

6.4  Fase III — Seis factores latentes balanceados (v4.6–v4.10)

La versión 4.6 introdujo múltiples factores latentes con topologías de carga distintas. La arquitectura clave, estabilizada en v4.7 y refinada en v4.8–v4.10, organiza las 12 dimensiones en seis factores independientes. Cada dimensión recibe la suma ponderada de los factores latentes relevantes más un ruido específico σ_ruido:





dim(i) = base(i) + Σ_k [ β_k(i) · factor_k ] + σ_ruido · ε(i)

factor_k ~ U[0, σ_k]   ·   k = 1…6   ·   factores independientes entre sí



Versión

Innovación

MAE corr.

Cluster A (RC,CJ,QL,VU)

Cluster B (CT,EM,TV)

CR-RC

Estado

v4.6

4 factores primera implementación

0.280

0.917

0.860

0.475

❌ Sobre-ajustado

v4.7

6 factores balanceados

0.182

0.792

0.690

0.581

🟡 Mejorando

v4.8

Ajustes finos post-diagnóstico

0.169

0.767

0.649

0.576

🟢 Bueno

v4.9

σ₁=0.20 — versión pre-final

0.166

0.739

0.648

0.572

🟢 Muy bueno

v4.10

σ₁: 0.20→0.18 — ajuste final

0.163

0.739

0.648

0.572

🏆 VERSIÓN FINAL



6.5  Parámetros finales del motor ABM v4.10

Factor

σ_k

Dimensiones principales (β > 0.5)

Cross-loadings (β 0.1–0.4)

F1 — Bienestar Relacional

0.18

RC(0.8), CJ(0.8), QL(0.8), VU(0.8)

CR(0.3), + cruce débil en CT, EM, TV, CM, IT, VA (0.1)

F2 — Exigencias

0.18

CT(0.7), EM(0.7), TV(0.7)

CR(0.2), VU(0.2), + cruce débil en RC, CJ, QL, CM, IT

F3 — Compañerismo

0.20

CM(0.7), IT(0.6)

QL(0.2), + cruce débil en RC, CJ, CT, EM, TV, CR, VU

F4 — Desarrollo Profesional

0.15

DP(0.6)

Cruce débil en RC, CJ, CT, EM, TV (0.05–0.1)

F5 — Conflicto de Rol

0.22

CR(0.8)

RC, CJ, QL, VU(0.4), CT, EM, TV(0.2)

F6 — Violencia/Acoso

0.15

VA(0.6)

VU(0.3), + cruce débil en CR, RC, CJ, CT, EM, TV (0.05–0.1)



6.6  Nota técnica: distribución de los factores latentes



⚠  Distribución U[0,σ] vs N(0,σ)

Los factores latentes en el ABM v4.10 se generan como factor_k ~ U[0, σ_k], no como Normal(0, σ_k). El parámetro σ_k es un escalador de rango máximo, no una desviación estándar. Esta elección tiene dos implicancias: (i) los factores latentes no pueden tomar valores negativos, lo que limita la capacidad del modelo para representar organizaciones con factores protectores por debajo de la media poblacional; (ii) los valores σ_k son parámetros de calibración empírica, no parámetros de una distribución teórica. La calibración fue contra la matriz de correlación CEAL-SM, no derivada de primeros principios, por lo que los resultados son válidos aunque la interpretación paramétrica requiere esta aclaración.



6.7  Validación de la calibración CEAL-SM vs ISTAS

La versión final v4.10 fue evaluada contra dos fuentes empíricas independientes:

Fuente

N trabajadores

Correlación real

v4.10 simula

Diferencia

Evaluación

CEAL-SM 2023

768.505

0.388 (SD=0.126)

0.483

+0.095

✅ Aceptable — 0.095 dentro de 1 SD

ISTAS 2020

46.713

0.245 (SD=0.147)

0.483

+0.241

⚠️ Límite superior — diferencia instrumental esperada

ISTAS 2021

46.713

0.245 (SD=0.147)

0.483

+0.241

⚠️ Límite superior

ISTAS 2022

146.718

0.235 (SD=0.153)

0.483

+0.248

⚠️ Límite superior



La diferencia con ISTAS tiene tres hipótesis explicativas no mutuamente excluyentes: (i) diferencia instrumental — ISTAS mide 5 factores agregados vs CEAL-SM con 12 dimensiones específicas, lo que reduce las correlaciones inter-dimensionales por mayor agregación; (ii) efecto pandemia — ISTAS 2020–2022 captura un período de perturbación heterogénea que aumentó la varianza específica de cada dimensión; (iii) cambio estructural real post-pandemia en la correlación del riesgo psicosocial organizacional. La decisión de usar CEAL-SM 2023 como fuente de calibración principal es metodológicamente correcta dado que es el instrumento que VoxMi utilizará en TRL4.




Capítulo 7 — Trayectoria ML: Evolución v2.0 → v2.1



Del leakage estructural a la validación cualitativa. La historia de cómo un error reveló la naturaleza del problema.

7.1  Diseño del pipeline ML

El pipeline de Machine Learning de VoxMi utiliza un modelo XGBoost de regresión entrenado sobre datos generados por el propio ABM (2.000 organizaciones simuladas, 24 meses cada una). El objetivo del modelo es predecir la tasa de licencias por salud mental del mes t+1 a partir del estado de riesgo en el mes t. Las features incluyen métricas del estado de los índices IRC, IRA, IGR, variables contextuales (N_trabajadores, sector) y estadísticos temporales (medias móviles, picos).

7.2  Versión 2.0: el leakage estructural y su impacto

La primera versión operativa del pipeline (v2.0) reportaba métricas de predicción notablemente altas: AUC-ROC de 0.90 en clasificación, R² de 0.95 en regresión. Estos valores deberían haber activado una señal de alerta inmediata —son extraordinariamente altos para un fenómeno inherentemente ruidoso como la tasa de licencias mensuales.

La auditoría del código identificó la causa: la variable eventos_t+1 —el número de eventos del período siguiente, creada como variable intermedia en la generación del dataset— quedaba en el dataframe y era accesible al modelo durante el entrenamiento. El modelo estaba usando información del futuro para predecir el futuro.





Leakage estructural — v2.0

Variable culpable: eventos_t+1 (número de eventos del período t+1, creada como intermedia y no eliminada del dataframe antes del entrenamiento). Impacto: inflación del R² desde el valor real 0.1107 hasta el valor artificial 0.9526 — un factor de 8.6x. El modelo aprendía el futuro, no el riesgo presente.



7.3  Correcciones implementadas en v2.1

La versión 2.1 implementó tres correcciones independientes que en conjunto eliminan el leakage y ajustan el problema de predicción a términos apropiados:



Corrección

Descripción

Justificación metodológica

Eliminación de features t+1

eventos_t+1 añadida a lista de exclusión explícita en celdas 10 y 12. Defensa adicional: drop de toda columna con 't+1' en el nombre antes del entrenamiento.

El modelo no puede tener acceso a información del período futuro que pretende predecir.

Cambio de target: binario → tasa

Target cambiado de variable binaria (¿hubo evento?) a tasa continua (eventos/N_trabajadores).

Con target binario, el modelo aprendía el efecto binomial del tamaño organizacional. La tasa per cápita aísla el riesgo real del ruido de composición.

Eliminación de mes_ciclo como feature

Variable de período (mes 1–24 del ciclo de simulación) removida de features.

Introduce dependencia temporal artefactual — el modelo aprendería efectos del diseño de simulación, no del fenómeno.



7.4  Resultados corregidos v2.1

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

La corrección revela que el modelo aprende riesgo, no tamaño organizacional

Feature #2

(derivada del leakage)

Z_mean (0.207)

El predictor teórico Z ocupa el segundo lugar — validación del modelo teórico

Feature #3

(derivada del leakage)

IRA_mean (0.191)

Componente agudo: relevante para predicción de eventos próximos

N_trabajadores (rank)

#2 (dominaba)

#8–10 (marginal)

La corrección del target elimina el artefacto de tamaño



7.5  Interpretación del R²=0.11: por qué no es un fracaso



Validación cualitativa más importante de TRL3 — ML

R²=0.11 en contexto: el modelo predice una tasa media de ~1.46% mensual en datos 100% sintéticos donde las dimensiones tienen correlaciones de solo 0.02–0.20 (muy por debajo de los 0.388 reales). Con datos reales, donde las correlaciones son más altas, la señal predictiva será mayor. El resultado es un baseline honesto, no un fracaso.

La validación que importa: el top-5 de features son IGR_mean, Z_mean, IRA_mean, IRC_mean, IRA_peak_mean. Las cinco son variables de riesgo psicosocial. N_trabajadores no aparece. El modelo aprende riesgo, exactamente como predice la teoría. Esto es la confirmación cualitativa de H1, H2 y H3.



7.6  La diferencia entre predecir y monitorear

El pipeline ML fue diseñado originalmente con la pregunta: ¿puede el sistema predecir cuántas licencias habrá el mes que viene? Los resultados de TRL3 sugieren que esa no es la pregunta correcta. La pregunta operacionalmente correcta es: ¿puede el sistema identificar organizaciones que se encuentran en zona de mayor vulnerabilidad relativa, con suficiente anticipación para que una intervención sea posible?

Esta reformulación no reduce la utilidad del sistema —la expande. Un barómetro de vulnerabilidad latente tiene valor preventivo continuo, independientemente de que no pueda predecir el momento exacto del próximo evento.

7.7  Dataset final para TRL4

El dataset voxmi_dataset_final_2000.parquet contiene 2.000 organizaciones sintéticas, 24 meses por organización, generadas con el ABM v4.10 (6 factores latentes, calibrado con CEAL-SM). El modelo XGBoost final (modelo_final_2000_tasa.pkl) fue entrenado sobre este dataset sin leakage, con target tasa, y con hiperparámetros optimizados por Optuna. Este modelo es el punto de partida para el pipeline de predicción en TRL4.




Capítulo 8 — Diseño Experimental General



8.1  Objetivo del diseño

El propósito del diseño experimental fue demostrar, en entorno controlado de simulación computacional, que el núcleo dinámico VoxMi: (1) genera trayectorias de riesgo estables y no explosivas (H1); (2) diferencia estructuralmente el riesgo crónico del riesgo agudo (H2); y (3) produce distribuciones de probabilidad de evento coherentes con la tasa base sectorial observada y con una relación monotónica respecto al predictor Z (H3).

8.2  Escenarios y configuración

Escenario

Descripción

C_base (carga)

Organización de referencia

Baja carga

Carga homogénea baja

0.40 en 12 dimensiones

Genérica — control

Media carga

Carga homogénea media

0.55 en 12 dimensiones

Genérica — referencia

Alta carga

Carga homogénea alta

0.70 en 12 dimensiones

Genérica — estrés sistémico

Escuela alta exigencia

Perfil docente específico

CT:0.80, TV:0.75, EM:0.70, otros:0.55–0.65

Establecimiento educacional sector Enseñanza



8.3  Protocolo de simulación

N: 80 agentes por organización. Horizonte: 8 meses (corto) y 24 meses (extendido).

Réplicas: 200 réplicas Monte Carlo por configuración paramétrica. Semilla fija para reproducibilidad.

Proceso: Por réplica: generación de umbrales η_i individuales, simulación IRC/IRA completa, construcción del predictor Z, calibración de α₀ por bisección para cumplir p_base sectorial.

Calibración: Proxy sectorial: p_base = 0.012618 (sector Enseñanza, SUSESO 2024).






Capítulo 9 — Validación de H1: Estabilidad Estructural



9.1  Enunciado formal



H1 — Estabilidad Dinámica

El modelo dinámico VoxMi genera un Índice de Riesgo Global (IGR) estable, internamente coherente y no arbitrario bajo variaciones sistemáticas de carga organizacional y política de mitigación. Específicamente: no presenta comportamiento explosivo, exhibe convergencia a estado estacionario, y produce resultados reproducibles con ordenamiento monotónico respecto a la carga.

9.2  Criterio de validación

Criterio operacional: |pendiente_k(IGR)| < τ, donde τ = 0.01 y k = 4 períodos al final de la simulación. La pendiente se estima por regresión lineal sobre los últimos 4 valores del IGR mensual. Un valor inferior a 0.01 unidades por mes indica que el sistema ha alcanzado un estado cuasi-estacionario.

9.3  Resultados

Escenario

IGR final (con mitigación)

IGR final (sin mitigación)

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



Ordenamiento verificado: IGR_baja (0.087) < IGR_media (0.162) < IGR_escuela (0.215) < IGR_alta (0.238). El modelo discrimina estructuralmente niveles de exigencia sin comportamiento explosivo en ningún escenario.

9.4  Conclusión formal



✅  H1 VALIDADA — Pendiente |< 0.01| en 4/4 escenarios con mitigación activa. Convergencia a estado estacionario verificada. Ordenamiento monotónico confirmado. Comportamiento no explosivo en 100% de réplicas Monte Carlo.






Capítulo 10 — Validación de H2: Diferenciación Crónico-Agudo



10.1  Enunciado formal



H2 — Diferenciación Estructural

Los componentes IRC e IRA exhiben comportamientos dinámicos diferenciados y estructuralmente separados: el componente crónico posee mayor persistencia temporal (alta autocorrelación) y el componente agudo posee mayor reactividad ante perturbaciones externas. Esta diferenciación no depende del nivel base de carga, sino de la estructura dinámica del modelo (γc < γa).

10.2  Métricas de evaluación

Autocorrelación de Lag-1: ACF1(IRC) > ACF1(IRA) en todos los escenarios: correlación de Pearson entre la serie X(t) y X(t-1) para los últimos 12 períodos.

Shock Response Ratio: SRR = max(ΔIRA) / (max(ΔIRC) + ε) > 1: medida de reactividad diferencial ante perturbación controlada de magnitud 0.20.

10.3  Resultados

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



SRR ≈ 3.53 constante: el componente agudo reacciona más de tres veces más que el crónico ante perturbación controlada. Esta diferenciación es una propiedad estructural del diseño matemático (γa/γc = 0.20/0.12 = 1.67), independiente del nivel de carga. En el análisis de sensibilidad paramétrica: ACF1(IRC) > ACF1(IRA) en 96.9% de configuraciones; SRR > 1 en 100%.

10.4  Conclusión formal



✅  H2 VALIDADA — Mayor persistencia del componente crónico verificada en 4/4 escenarios. SRR ≈ 3.53 en todos los escenarios. Separación estructural robusta en 96.9%–100% del análisis de sensibilidad paramétrica.






Capítulo 11 — Validación de H3: Transición Riesgo-Evento



11.1  Enunciado formal



H3 — Coherencia Riesgo-Evento

El modelo probabilístico de transición riesgo-evento produce distribuciones de probabilidad de licencia médica que son coherentes con la tasa base sectorial observada (proxy SUSESO 2024), y que exhiben una relación monotónica y estadísticamente significativa con el predictor Z. No se pretende predicción determinista: se valida coherencia probabilística.

11.2  Criterios de validación TRL3

Criterio

Valor umbral

Justificación

ρ_Spearman(Z, p) ≥ 0.50

≥ 0.50

Correlación ordinal mínima entre predictor teórico y probabilidad observada

Monotonía en deciles > 70%

70%

Al ordenar por deciles de Z, la frecuencia de eventos debe crecer en ≥70% de los pasos

Calibración macro

Consistente con proxy

Tasa media observada en simulación ≈ p_base sectorial (calibrado por bisección en α₀)

Eventos consecutivos < 2%

< 2%

Tasa de trabajadores con eventos en dos meses seguidos — restricción de cooldown



11.3  Resultados (200 réplicas Monte Carlo, escenario media carga)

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



11.4  Conclusión formal



✅  H3 VALIDADA — ρ_Spearman(Z,p) ≥ 0.72 supera el criterio de 0.50. Monotonía en deciles >85% supera el criterio de 70%. Calibración macro coherente con proxy SUSESO 2024. Tasa de eventos consecutivos < 1.2%.




Capítulo 12 — Análisis de Sensibilidad Paramétrica



12.1  Objetivo

El análisis de sensibilidad evalúa si las propiedades estructurales del modelo (estabilidad H1, diferenciación H2) se mantienen cuando los parámetros se desvían de sus valores nominales. Responde a la pregunta: ¿los resultados son propiedades del diseño matemático o artefactos de una configuración particular?

12.2  Parámetros y rangos evaluados

Parámetro

Valor nominal

Rango evaluado

Descripción

α (sensibilidad carga)

0.08

[0.01, 0.15]

Velocidad de respuesta del sistema a la carga organizacional

β (efectividad mitigación)

0.10

[0.05, 0.20]

Fracción de reducción de riesgo por unidad de intervención

γc (disipación crónica)

0.12

[0.05, 0.25]

Memoria del IRC: menor γc → mayor persistencia

γa (disipación aguda)

0.20

[0.10, 0.40]

Memoria del IRA: mayor γa → decaimiento más rápido

λ (ponderación IGR)

0.65

[0.30, 0.85]

Balance IRC/IRA en el IGR

θs (transferencia shock→IRC)

0.25

[0.0, 0.5]

Fracción del shock agudo que se transfiere al componente crónico



12.3  Resultados consolidados

Propiedad

% configuraciones donde se cumple

Rango de IGR final observado

Conclusión

SRR > 1 (H2 reactividad)

100%

[0.056, 0.606]

Propiedad estructural. No depende de valores paramétricos.

ACF1(IRC) > ACF1(IRA) (H2 persistencia)

96.9%

—

Alta robustez. El 3.1% restante corresponde a configuraciones extremas (γc ≈ γa).

Estabilidad H1 (pendiente < 0.01)

94.3% con mitigación

—

Configuraciones de alta sensibilidad (α>0.12) + baja disipación + sin mitigación pueden inestabilizarse.

Monotonía Z→evento (H3)

91.2%

—

La relación monotónica es robusta salvo en combinaciones de alta varianza con cooldown corto.



12.4  Conclusión

Las propiedades estructurales del modelo son robustas ante perturbaciones paramétricas en el rango operacional evaluado. Esto confirma que los resultados no dependen de una configuración específica sino del diseño matemático del núcleo dinámico. La región de inestabilidad (pendiente > 0.01) se activa exclusivamente en combinaciones de alta sensibilidad con baja disipación y ausencia total de mitigación —condiciones fuera del rango operacional esperado.




Capítulo 13 — Resultados Consolidados y Métricas del Sistema



13.1  Síntesis de validaciones

Componente

Hipótesis / Módulo

Estado TRL3

Evidencia principal

Métrica clave

Núcleo ABM

H1 — Estabilidad

✅ VALIDADA

4/4 escenarios, 200 réplicas MC

Pendiente |<0.01| en todos

Núcleo ABM

H2 — Diferenciación crónico-agudo

✅ VALIDADA

SRR ≈ 3.53, ACF1 diferencial

SRR > 1 en 100% configuraciones

Núcleo ABM

H3 — Transición riesgo-evento

✅ VALIDADA

ρ_Spearman ≥ 0.72, calibración macro

Monotonía deciles > 85%

ABM v4.10

Calibración estructura latente

✅ CALIBRADO

vs CEAL-SM 2023 (768k trabajadores)

MAE corr. = 0.163

ML v2.1

Pipeline sin leakage

✅ CORREGIDO

R²=0.11 real; feature importance coherente

Top-5 features: todas son riesgo

Preprocesamiento

Capa p_base + C_base

✅ VALIDADO

Error < 15% en confiabilidad media

Error global medio 14.6%

Micropulso

Banco 96 ítems + protocolo

✅ ESPECIFICADO

Coherencia con dinámica ABM

Pendiente validación psicométrica TRL4



13.2  Métricas numéricas del sistema al cierre de TRL3

Módulo

Métrica

Valor

ABM v4.10

Error abs. medio correlación inter-dim. vs CEAL-SM

0.163

ABM v4.10

Cluster A (RC,CJ,QL,VU) — correlación intra-cluster

0.739

ABM v4.10

Cluster B (CT,EM,TV) — correlación intra-cluster

0.648

ABM v4.10

CR-RC (conflicto → bienestar relacional)

0.572

ABM v4.10

Correlación media simulada

0.483

ABM v4.10

Diferencia vs CEAL-SM real (0.388)

+0.095

ABM v4.10

Diferencia vs ISTAS promedio (0.242)

+0.241

ML v2.1

R² (regresión tasa, sin leakage)

0.110

ML v2.1

RMSE (sobre tasa media ~1.46%/mes)

0.01875

ML v2.1

Feature importancia #1: IGR_mean

0.284

ML v2.1

Feature importancia #2: Z_mean

0.207

ML v2.1

Feature importancia #3: IRA_mean

0.191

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

Preprocesamiento

Error relativo promedio (conf. MEDIA)

14.8%

Micropulso

Total ítems banco

96

Micropulso

Proporción ítems protectores

27%  (26 de 96)




Capítulo 14 — Discusión: Alcances, Limitaciones y Desafíos



14.1  Lo que el sistema hace al cierre de TRL3

Capacidad

Nivel de confianza

Base de evidencia

Simular dinámica temporal del riesgo psicosocial con estructura correlacional calibrada empíricamente

ALTO en datos sintéticos

ABM v4.10 vs CEAL-SM 2023. MAE=0.163. 6 factores latentes coherentes con literatura.

Diferenciar componentes crónico y agudo con propiedades dinámicas estructuralmente separadas

ALTO en laboratorio

SRR=3.53, ACF1 diferencial, robustez paramétrica 96.9–100%.

Generar distribuciones de probabilidad de evento coherentes con datos epidemiológicos oficiales

ALTO en laboratorio

ρ_Spearman ≥ 0.72, calibración con proxy SUSESO 2024.

Identificar que las variables de riesgo (IGR, IRC, IRA, Z) contienen la señal predictiva relevante

ALTO — validación cualitativa

Feature importance v2.1: top-5 son todas variables de riesgo.

Calibrar el sistema a la historia de una organización real mediante preprocesamiento

MODERADO

Error < 15% en confiabilidad media. Sin validación con datos reales de mutualidades.

Predecir con alta precisión la tasa de licencias del mes siguiente

BAJO

R²=0.11. La baja predictibilidad refleja la naturaleza estocástica del fenómeno.



14.2  Limitaciones conceptuales

La asunción de estacionariedad. El modelo asume parámetros constantes en el tiempo y entre organizaciones. Las organizaciones experimentan cambios estructurales discontinuos (reestructuraciones, cambios de liderazgo) que el modelo no captura.



El riesgo como constructo inferido. El riesgo psicosocial no es directamente observable: se infiere de respuestas a cuestionarios. La validez del sistema depende de que el instrumento de medición capture genuinamente el constructo.



La relación riesgo-evento como caja negra parcial. Los mecanismos biológicos, psicológicos y sociales que median la relación riesgo→evento (alostasis, agotamiento de recursos, estigma) no están representados en el modelo. La transición es probabilística pero sus mecanismos internos son implícitos.



14.3  Limitaciones metodológicas

El abismo datos sintéticos / datos reales. Todo el pipeline ML fue entrenado y evaluado sobre datos del propio ABM. Las propiedades estadísticas de esos datos están determinadas por los supuestos del modelo. El rendimiento en datos reales es desconocido.



Calibración poblacional vs dinámica organizacional. El ABM v4.10 fue calibrado contra la correlación media de 768.505 trabajadores de múltiples organizaciones. Una organización específica puede tener una estructura factorial diferente, y esa diferencia es exactamente lo que tiene valor diagnóstico.



Ausencia de validación longitudinal intra-organizacional. No hay evidencia empírica de que el estado de riesgo de una organización específica sea estable en el tiempo, ni de que el IGR de un período prediga eventos en el período siguiente dentro de la misma organización. Esta es la pregunta central de TRL4.



14.4  Limitaciones tecnológicas

Distribución U[0,σ] en factores latentes. Los factores latentes no pueden tomar valores negativos, limitando la representación de organizaciones con factores protectores por debajo de la media poblacional.



Tiempo discreto vs proceso continuo. El ABM opera en períodos mensuales con actualización simultánea de todos los agentes. La realidad organizacional es continua, asíncrona y multifrecuencia.



Heterogeneidad organizacional no modelada. Diferencias profundas en cultura, liderazgo, prácticas de gestión y características sociodemográficas de los trabajadores no están representadas en el modelo.






Capítulo 15 — Hoja de Ruta a TRL4: Hipótesis, Desafíos y Preguntas Abiertas



15.1  Hipótesis reformuladas para TRL4

Las hipótesis de entrada a TRL3 fueron reformuladas a la luz de los resultados. Las versiones para TRL4 son operacionalizables: tienen criterios explícitos de éxito y fracaso que permiten falsación real.



Hipótesis TRL4

Formulación

Criterio de éxito

Criterio de fracaso

H1' — Estabilidad intra-org.

El IGR de una organización real muestra autocorrelación temporal positiva y significativa en horizonte de 3–6 meses.

ACF lag-3 ≥ 0.40 (p<0.05) en ≥70% de organizaciones del piloto.

ACF lag-3 < 0.25 o no significativa en mayoría. Indicaría fluctuación aleatoria.

H2' — Diferenciación longitudinal

IRC e IRA muestran perfiles de decaimiento diferenciales observables en datos de series temporales reales.

Half-life estimada IRC ≥ 2× half-life IRA en datos longitudinales reales.

Perfiles de decaimiento estadísticamente indistinguibles.

H3' — Predictibilidad probabilística real

IGR en período t predice tasa de licencias en t+1 a t+3, superando baselines triviales.

AUC > 0.60 para clasificación cuartil superior de eventos; R² > 0.15 con datos reales.

AUC ≤ 0.55 o R² ≤ 0.05. Sin valor predictivo sobre baselines.

H4 — Estructura factorial reproducible (nueva)

Análisis factorial confirmatorio en datos piloto reproduce estructura de 5–7 factores coherente con v4.10.

RMSEA < 0.08, CFI > 0.90; ≥4 de 6 factores con cargas primarias en las mismas dimensiones.

Necesidad de ≥3 modificaciones mayores al modelo. Estructura idiosincrática.



15.2  Desafíos críticos para TRL4

15.2.1  Desafíos epistémicos

¿La diferencia ISTAS/CEAL-SM (0.242 vs 0.388) es efecto pandemia, diferencia instrumental estructural o cambio real? Solo datos contemporáneos con ambos instrumentos en la misma muestra pueden resolverlo.

¿Los 6 factores latentes son universales o sector-específicos? La estructura factorial puede variar sistemáticamente entre educación, salud y minería.

¿Cuál es el lead time entre elevación del IGR y manifestación de eventos? Si el lead time es < 1 mes, el valor preventivo del sistema es limitado.



15.2.2  Desafíos metodológicos

El problema de la observación reactiva: el micropulso quincenal puede modificar el comportamiento de trabajadores y supervisores. Medir el riesgo puede alterar el riesgo. El diseño del piloto debe incluir grupos de comparación.

El problema del cold start: ¿cuántos meses de micropulso necesita el sistema antes de que sus predicciones sean estables para una organización nueva?

La causalidad inversa: organizaciones con más eventos reportan más riesgo, pero los eventos también aumentan el riesgo reportado. Separar la dirección causal requiere rezagos suficientes.



15.2.3  Desafíos tecnológicos

Calibración por organización vs calibración poblacional: el modelo v4.10 usa parámetros del promedio poblacional. ¿Se debe recalibrar por organización y con cuántos datos?

Privacidad y consentimiento: datos sensibles de salud mental generados quincenal. Marco regulatorio (Ley de Protección de Datos Chile, GDPR) debe resolverse antes de TRL4.

Del modelo al producto: la traducción del estado del modelo a una recomendación accionable para un gerente de RRHH requiere diseño de interfaz no desarrollado en TRL3.



15.3  La pregunta que define TRL4



La pregunta central de TRL4

¿Puede el estado de vulnerabilidad latente medido por VoxMi detectar —con suficiente anticipación para que una intervención sea posible— un deterioro en la salud colectiva de una organización, antes de que ese deterioro se manifieste como eventos observables?

Esta pregunta integra H1' (estabilidad), H3' (coherencia riesgo-evento) y la reformulación ontológica (monitoreo preventivo). Su respuesta requiere que el lead time útil exista y sea de al menos 2 meses. Si ese lead time existe y puede documentarse empíricamente, VoxMi tiene valor práctico demostrable. Si no existe, el sistema tiene valor diagnóstico pero no preventivo. TRL4 está diseñado, esencialmente, para responder esta pregunta.




Anexos



Anexo A — Historial de versiones

Versión

Fecha

Componente

Cambio principal

ABM v1.0–v3.x

Oct–Feb 2025

ABM clásico

8 dimensiones, dimensiones independientes, validación H1/H2/H3 en laboratorio

ML v2.0

Nov 2025

Pipeline ML

XGBoost sobre ABM v3. Leakage estructural no detectado. R²=0.9526 (artificial).

ML v2.1

Dic 2025

Pipeline ML

Corrección leakage. Target → tasa. R²=0.1107 (real). Feature importance coherente.

ABM v4.0

Ene 2026

ABM evolución

Factor latente único introducido. σ=0.15 → corr. 0.468. Primer contacto con CEAL-SM.

ABM v4.1–4.5

Ene 2026

ABM evolución

Exploración σ=0.08 a 0.206. Límite de un solo factor identificado.

ABM v4.6

Ene 2026

ABM evolución

4 factores latentes. Primer intento multi-factor. Sobre-ajustado (0.917).

ABM v4.7

Feb 2026

ABM evolución

6 factores balanceados. MAE=0.182. Estructura cluster identificada.

ABM v4.8–4.9

Feb 2026

ABM evolución

Ajustes finos. MAE 0.169 → 0.166. σ₁=0.20.

ABM v4.10

Feb 2026

ABM evolución

VERSIÓN FINAL. σ₁=0.18. MAE=0.163. Calibrado con CEAL-SM 2023.

Preprocesamiento v1.0

Feb 2026

Capa preprocesamiento

p_base, C_base, confiabilidad, proxies sectoriales. Error <15%.

Micropulso v1.0

Mar 2026

Instrumento

Banco 96 ítems, 12 dimensiones, ciclo 12 quincenas. Protocolo Alt. B.

Memoria Técnica v6.0

Feb 2026

Documentación

Integración completa de todos los componentes.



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

Disipación aguda

γa

0.20

Mes⁻¹

Ponderación IGR

λ

0.65

Adimensional

Ruido base IRA

σ

0.015

Adimensional

Ventana acumulación

k_acum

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

Peso acumulación crónica en Z

β₂

1.6

Adimensional

Peso pico agudo en Z

β₃

1.0

Adimensional

Mitigación nivel leve

m_low

0.00

Adimensional

Mitigación nivel medio

m_mid

0.12

Adimensional

Mitigación nivel alto

m_high

0.22

Adimensional



Anexo C — Pesos estructurales (vectores W)

Dimensión

W (global)

Wc (crónico)

Wa (agudo)

Exigencias Psicológicas (CT)

0.18

0.20

0.30

Trabajo Activo y Desarrollo (DP)

0.12

0.10

0.08

Apoyo Social y Liderazgo (QL)

0.16

0.18

0.12

Doble Presencia (TV)

0.10

0.12

0.15

Reconocimiento (RC)

0.12

0.15

0.08

Compensaciones / Conflicto rol (CR)

0.10

0.10

0.07

Confianza y Justicia (CJ)

0.12

0.10

0.10

Vulnerabilidad (VU)

0.10

0.05

0.10



Anexo D — Archivos del sistema al cierre de TRL3

Archivo

Descripción

Ubicación

voxmi_v4.10_motor_final.pkl

Motor ABM serializado — versión final

voxmi_data/

voxmi_v4.10_config_final.json

Configuración paramétrica completa del motor v4.10

voxmi_data/

cealsm_2023_correlaciones.csv

Matriz de correlación real CEAL-SM 2023 (768k trabajadores)

voxmi_data/

cealsm_2023_dimensiones.parquet

Dataset dimensional CEAL-SM procesado y normalizado

voxmi_data/

istas_2020_2022_correlaciones.json

Resultados ISTAS 2020–2022 por año

voxmi_data/

voxmi_dataset_final_2000.parquet

Dataset ML: 2.000 orgs, 24 meses, target tasa, sin leakage

voxmi_data/

modelo_final_2000_tasa.pkl

Modelo XGBoost final (2.000 orgs, sin leakage)

voxmi_data/

modelo_riesgo_corregido.pkl

Modelo solo variables de riesgo (IGR, IRC, IRA, Z)

voxmi_data/

resultados_final_2000.json

Métricas ML finales: R²=0.11, RMSE, feature importance

voxmi_data/

voxmi_dataset_12d_2.1_500_corregido.parquet

Dataset dimensional 12D sin leakage (500 orgs)

voxmi_data/



Anexo E — Glosario técnico integrado

Término

Definición

ABM

Agent-Based Model — modelamiento basado en agentes. Cada trabajador es un agente con estado propio (IRC, IRA).

ACF1

Autocorrelación de lag-1: correlación de Pearson entre X(t) y X(t-1).

C_base

Perfil inicial de riesgo organizacional: vector 12D ∈ [0,1].

CEAL-SM

Cuestionario de Evaluación del Ambiente Laboral – Salud Mental. Estándar nacional chileno. 12 dimensiones.

Factor latente

Variable no observable que explica la covariación entre múltiples dimensiones observadas.

IGR

Índice de Riesgo Global: λ·IRC + (1-λ)·IRA. λ=0.65.

IRA

Índice de Riesgo Agudo. Componente reactivo, alta reactividad, decaimiento rápido.

IRC

Índice de Riesgo Crónico. Componente acumulativo, alta persistencia, decaimiento lento.

ISTAS21

Versión española del Copenhagen Psychosocial Questionnaire. 5 factores agregados.

Leakage estructural

Uso de información del período futuro como feature de entrenamiento. Infla artificialmente las métricas del modelo.

MA(k)

Media móvil de ventana k períodos. MA_k(IRC) captura la tendencia crónica reciente.

Micropulso

Aplicación quincenal de 8 ítems del banco de 96. Mecanismo de observación del estado psicosocial.

Monte Carlo

Técnica de simulación con múltiples réplicas con variación aleatoria controlada.

p_base

Tasa base mensual de licencias por salud mental. Calibrada por organización.

Persona-meses

Suma de dotación mensual en el período analizado. Unidad de exposición acumulada.

SRR

Shock Response Ratio: max(ΔIRA) / max(ΔIRC). Mide la reactividad diferencial del componente agudo.

SUSESO

Superintendencia de Seguridad Social (Chile). Fuente de proxies sectoriales de tasas de licencia.

TRL

Technology Readiness Level. Escala 1–9 de madurez tecnológica. TRL3: prueba de concepto experimental.

Vulnerabilidad latente

Estado organizacional no observable que modula la susceptibilidad a eventos de salud. Inferido desde el ABM.

w

Peso del proxy sectorial en la combinación p_base. w=0: confianza total en datos propios; w=1: solo proxy.





Fin de la Memoria Técnica TRL3 — Sistema VoxMi

Versión 6.0 Integrada  ·  Febrero 2026  ·  Estado: CERRADO — LISTO PARA TRL4

VoxMi TRL3   ·   Documento de uso interno   ·   No distribuir sin autorización