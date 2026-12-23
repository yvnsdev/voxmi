VoxMi · Arquitectura de Ingesta Dual · Documento Interno v1.0	Confidencial



VoxMi Platform

Documento Interno de Diseño

Arquitectura de Ingesta Dual

Data Pasiva + Data Activa

Vinculación con Factores de Riesgo Psicosocial,

Implicaciones Matemáticas e Impacto en Micropulsos

Versión 1.0 · Mayo 2026

Confidencial — Uso interno exclusivo




1. Introducción y Propósito del Documento

1.1 Contexto: el problema de la vigilancia continua vs. medición puntual

VoxMi nació para resolver un problema estructural del sistema chileno de vigilancia de riesgos psicosociales: la norma CEAL-SM 2023 impone una medición bienal, lo que genera una ventana de 24 meses de ceguera organizacional entre aplicaciones. En ese intervalo, el deterioro psicosocial puede gestarse, concentrarse y manifestarse clínicamente sin que el sistema de gestión lo detecte.

La solución original de VoxMi —los micropulsos— resuelve parcialmente este problema: fragmenta la medición en unidades pequeñas y frecuentes, generando una serie temporal continua del estado psicosocial a nivel de centro de costo. Sin embargo, este modelo presenta una limitación inherente: depende enteramente de la disposición activa del trabajador a responder. Cuando la tasa de respuesta cae o los ciclos se espacian, la señal se interrumpe.

La ingesta de data pasiva representa el siguiente nivel evolutivo de la arquitectura: capturar señal psicosocial desde sistemas que ya existen en la organización y que registran comportamiento observable —ausentismo, rotación, denuncias, accidentes— sin requerir acción alguna del trabajador.

1.2 Limitación del modelo solo-activo

El modelo exclusivamente activo (solo micropulsos) enfrenta tres limitaciones operativas relevantes:

Dependencia de respuesta: si el trabajador no responde, no hay señal. En organizaciones con alta carga laboral o baja cultura de feedback, las tasas de respuesta pueden ser insuficientes para sostener el modelo estadístico.

Discontinuidad temporal: entre micropulsos no existe estimador del IEP. La serie temporal tiene huecos que reducen la capacidad de detección del patrón de concentración que es el core de DYNOR.

Sesgo de percepción: la data activa captura percepción subjetiva del trabajador. No siempre correlaciona con el comportamiento observable que los sistemas HR y Compliance registran objetivamente.



1.3 Objetivo del estudio y alcance

Este documento tiene tres objetivos:

Mapear exhaustivamente la data pasiva disponible en sistemas HR y Compliance, y establecer su vínculo con las dimensiones de riesgo psicosocial del modelo VoxMi.

Formalizar las implicaciones matemáticas de incorporar data pasiva al cálculo del IEP (Índice de Estado Psicosocial) y el IGR (Índice de Gestión de Riesgo).

Rediseñar la lógica de frecuencia y contenido de los micropulsos para que operen como instrumento de precisión calibrado por la señal pasiva, en lugar de como encuesta genérica periódica.



El alcance es conceptual-operativo: las fórmulas presentadas son operativas (implementables) pero los parámetros específicos requieren calibración empírica en organizaciones piloto. El documento no cubre la implementación técnica de conectores ni la arquitectura de datos de la plataforma.




2. Marco Conceptual VoxMi

2.1 Arquitectura actual del sistema

VoxMi opera sobre tres capas conceptuales:

Capa de medición: micropulsos periódicos aplicados a nivel de trabajador, organizados por centro de costo. Cada micropulso interroga un subconjunto de dimensiones del modelo CEAL-SM 2023.

Capa de indicadores: el IEP (Índice de Estado Psicosocial) agrega las respuestas de micropulso en un score continuo [0,100] por trabajador, ponderado por dimensión. El IGR (Índice de Gestión de Riesgo) agrega los IEP a nivel de centro de costo y organización, detectando la distribución del riesgo.

Capa de alerta: el motor de detección de DYNOR aplica EWMA y análisis de concentración sobre la serie temporal de IGR para identificar deterioro emergente con independencia del promedio organizacional.



El hallazgo central de DYNOR —validado en simulación con n=100 semillas— es que la métrica de promedio organizacional de CEAL-SM absorbe matemáticamente entre el 45% y 47% de la señal de deterioro cuando éste se concentra en un subconjunto de centros de costo (ratio de dilución: 1.90×). VoxMi detecta esta concentración desde el mes 3 del ciclo bienal con sensibilidad y especificidad del 100%.

2.2 El problema de la dilución de señal y su vínculo con la ingesta pasiva

La dilución de señal que DYNOR detecta en el plano perceptivo (micropulsos) tiene un correlato en el plano comportamental (data pasiva): el deterioro concentrado en un centro de costo específico produce patrones observables en HR y Compliance que también se diluyen al promediar la organización.

Por ejemplo: una jefatura con estilo de liderazgo dañino en el departamento A generará, en su centro de costo, una mayor tasa de ausentismo, más solicitudes de cambio de área y posiblemente activaciones del protocolo de acoso. A nivel organizacional, esas señales son invisibles en el promedio. VoxMi, operando a nivel de centro de costo, puede detectarlas.

Esto significa que la data pasiva no solo enriquece el modelo: actúa como un segundo canal de detección independiente del canal perceptivo, con la ventaja adicional de que no depende de la tasa de respuesta al micropulso.

2.3 Por qué la ingesta dual es una solución estructural

La integración de data pasiva y activa convierte a VoxMi en un sistema de vigilancia genuinamente continua: hay señal todos los días, con o sin micropulso. El micropulso pasa de ser la única fuente de verdad a ser el instrumento de confirmación y profundización de las alertas que la data pasiva levanta.

Esta arquitectura es, además, estratégicamente robusta: si una organización tiene baja tasa de respuesta al micropulso, la data pasiva sostiene la vigilancia. Si una organización tiene pocos incidentes de compliance, el micropulso aporta la señal perceptiva que la data pasiva no puede capturar. Los dos canales son complementarios y mutuamente validadores.




3. Taxonomía de Data Pasiva

3.1 Criterios de clasificación

Se propone clasificar la data pasiva según cuatro dimensiones:



Dimensión

Descripción

Relevancia para VoxMi

Temporalidad de señal

Leading (precede al deterioro) vs. Lagging (lo confirma)

Las señales leading son prioritarias para la detección temprana

Frecuencia de actualización

Continua (diaria/semanal) vs. Por evento vs. Periódica (mensual/anual)

Determina la cadencia de actualización del IEP Pasivo

Granularidad

Individual, por centro de costo, o solo organizacional

Solo es útil si existe al nivel de centro de costo o inferior

Objetividad

Comportamiento observable vs. Percepción reportada

La data pasiva es comportamental; el micropulso es perceptivo



3.2 Fuentes HR: catálogo de variables

Las siguientes variables son generadas por los sistemas de gestión de personas (Buk, WorkDay, SAP HCM, sistemas propios) en el curso normal de la operación de RRHH:



Variable

Dominio CEAL-SM proxy

Temporalidad

Tipo señal

Granularidad

Días de ausentismo (mensual)

Carga de trabajo / Organización del tiempo

Continua

Leading/Lagging

Individual

Tasa de ausentismo acumulado

Carga / Estado de salud proxy

Continua

Lagging

CC / Org

% Licencias psiquiátricas sobre total

Estado de salud mental proxy

Mensual

Lagging fuerte

CC / Org

Días promedio por episodio de licencia

Severidad del ausentismo

Mensual

Lagging

Individual / CC

Horas extra promedio por semana

Carga de trabajo

Continua

Leading

Individual / CC

Deuda de vacaciones (días acumulados)

Carga / Organización del tiempo

Continua

Leading

Individual / CC

Tardanzas (frecuencia mensual)

Compromiso / Condiciones laborales

Continua

Leading débil

Individual

Rotación de personal (egresos 12 meses)

Seguridad / Estabilidad laboral

Periódica

Lagging

CC / Org

Solicitudes de cambio de área

Relaciones / Liderazgo

Por evento

Leading

Individual / CC

Contratos no renovados

Seguridad / Estabilidad

Por evento

Lagging

CC

Tipo de contrato (plazo fijo vs indefinido)

Seguridad / Estabilidad laboral

Estructural

Moderador

Individual

Jornada / turno (nocturno, rotativo)

Organización del tiempo de trabajo

Estructural

Moderador

Individual

Modalidad (presencial / remoto / híbrido)

Autonomía / Condiciones de trabajo

Estructural

Moderador

Individual

Horas capacitación completadas (mes)

Desarrollo y capacitación

Mensual

Protector

Individual / CC

Brecha competencias (evaluación desempeño)

Desarrollo / Reconocimiento

Periódica

Leading

Individual

Ratio remuneración / mercado

Compensación / Reconocimiento

Periódica

Moderador

Individual / CC



3.3 Fuentes Compliance: catálogo de variables

Las variables de compliance provienen de sistemas de gestión de denuncias, canales de ética, registro de incidentes y plataformas de auditoría interna (sistemas propios, Vault, EthicsPoint, u otros):



Variable

Dominio CEAL-SM proxy

Temporalidad

Tipo señal

Intensidad

N° denuncias en canal de ética (mes)

Relaciones en el trabajo / Liderazgo

Por evento

Leading fuerte

Alta

Tipo de denuncia (acoso, discriminación, etc.)

Relaciones / Ambiente laboral

Por evento

Leading fuerte

Muy alta

Área / CC denunciado

Liderazgo / Relaciones (geolocaliza riesgo)

Por evento

Leading fuerte

Muy alta

Tasa de resolución de denuncias (%)

Confianza organizacional / Liderazgo

Periódica

Leading / Moderador

Media

Días promedio de resolución

Confianza / Gestión de la denuncia

Periódica

Moderador

Media

Reincidencia de denuncias (mismo CC)

Liderazgo crónico dañino

Por evento

Leading muy fuerte

Muy alta

Activaciones protocolo de acoso Ley Karin

Relaciones / Violencia laboral

Por evento

Alarma inmediata

Crítica

Medidas precautorias activas (Ley Karin)

Violencia / Relaciones

Continua

Alarma activa

Crítica

Investigaciones activas (Ley Karin)

Relaciones / Ambiente laboral

Continua

Alarma activa

Crítica

Accidentes laborales (mes)

Condiciones de trabajo / Seguridad física

Por evento

Lagging / Señal fuerte

Alta

Cuasi-accidentes reportados

Condiciones de trabajo

Por evento

Leading

Media

Sanciones disciplinarias activas

Relaciones / Ambiente laboral

Por evento

Leading / Lagging

Media

Cumplimiento RIOHS (%)

Normativa / Cultura organizacional

Periódica

Moderador estructural

Baja-media

Observaciones de auditoría pendientes

Normativa / Gestión

Periódica

Leading débil

Baja

Planes de acción vencidos

Gestión / Responsabilidad

Continua

Señal de gestión deficiente

Media

Participación en instancias de cumplimiento

Involucramiento / Cultura

Periódica

Protector / Moderador

Baja



3.4 Matriz de cobertura: variables pasivas × dimensiones CEAL-SM

La siguiente tabla resume la cobertura de datos pasivos sobre las 8 dimensiones principales del modelo CEAL-SM 2023, indicando qué tipo de fuente aporta señal para cada dimensión:



Dimensión CEAL-SM

Cobertura HR

Cobertura Compliance

Cobertura total

Señal dominante

Carga de trabajo

Alta (HE, ausentismo, vacaciones)

Baja

★★★★☆

HR — Leading

Organización del tiempo

Alta (jornada, turno, HE)

Nula

★★★★☆

HR — Estructural

Autonomía

Media (modalidad, tipo jornada)

Nula

★★★☆☆

HR — Estructural

Relaciones en el trabajo

Media (solicitudes cambio área)

Muy alta (denuncias, Karin)

★★★★★

Compliance — Leading fuerte

Liderazgo / Jefatura

Baja (rotación por CC)

Muy alta (área denunciada, reincidencia)

★★★★☆

Compliance — Leading fuerte

Desarrollo y compensación

Alta (brecha, ratio salarial, cap.)

Nula

★★★★☆

HR — Periódica

Seguridad y estabilidad laboral

Alta (tipo contrato, rotación)

Baja (sanciones)

★★★★☆

HR — Estructural/Lagging

Condiciones de trabajo físico

Baja

Alta (accidentes, cuasi-accidentes)

★★★☆☆

Compliance — Lagging/Leading



Hallazgo crítico:  La dimensión Relaciones en el trabajo y Liderazgo —las más predictivas del deterioro psicosocial grave— tienen su mejor cobertura pasiva en Compliance, no en HR. Esto hace al módulo de compliance un componente no opcional en la arquitectura dual.



3.5 Vacíos de cobertura y estrategia de compensación

Tres dimensiones presentan vacíos de cobertura pasiva que no pueden ser cubiertos por HR ni Compliance:

Sentido del trabajo / Significado: no hay proxy comportamental disponible. Solo el micropulso puede medirla.

Doble presencia (conflicto trabajo-familia): no existe registro pasivo en ningún sistema organizacional estándar.

Estima / Reconocimiento (percepción subjetiva): aunque el ratio salarial aporta algo, la dimensión perceptiva no es cubierta por la data pasiva.



Estas dimensiones deben mantenerse como preguntas fijas en todos los ciclos de micropulso, independientemente de la señal pasiva, ya que no tienen sustituto en la ingesta dual.




4. Vinculación con Factores de Riesgo Psicosocial

4.1 Modelo de mapeo: variable pasiva → proxy de dimensión

El mapeo entre variable pasiva y dimensión CEAL-SM no es directo: una variable puede informar múltiples dimensiones, y una dimensión puede ser informada por múltiples variables. Se propone un modelo de mapeo con tres capas:

Señal primaria: la variable pasiva que tiene mayor validez de constructo para la dimensión. Se usa con peso pleno en el cálculo del proxy.

Señal secundaria: variables que aportan información parcial o contextual. Se usan con peso reducido.

Moderadores estructurales: variables que no miden la dimensión directamente pero afectan la interpretación del score (ej. tipo de contrato modera la lectura de ausentismo).



Fórmula general del proxy pasivo para la dimensión d:



proxy_d = Σ(w_di · x_di_norm) / Σ(w_di)



donde:

  x_di_norm  = variable i normalizada al intervalo [0, 1] para dimensión d

  w_di       = peso de la variable i en la dimensión d

  La suma corre sobre todas las variables con señal primaria o secundaria para d



Convención de dirección:

  proxy_d = 0  →  riesgo mínimo (condición óptima)

  proxy_d = 1  →  riesgo máximo (condición crítica)



4.2 Dirección e intensidad de la señal

Cada variable pasiva tiene una dirección de efecto sobre el riesgo. La normalización debe respetar esta dirección:



Variable

Dirección

Normalización

Horas extra / semana

↑ HE → ↑ riesgo

x_norm = min(HE / HE_max_ref, 1)

Deuda vacaciones (días)

↑ deuda → ↑ riesgo

x_norm = min(días / días_max_ref, 1)

Tasa ausentismo (%)

↑ ausent. → ↑ riesgo

x_norm = min(tasa / tasa_max_ref, 1)

% licencias psiquiátricas

↑ % → ↑ riesgo

x_norm = min(% / %_max_ref, 1)

N° denuncias canal ética

↑ denuncias → ↑ riesgo

x_norm = min(N / N_max_ref, 1)

Activaciones Ley Karin

Cualquier activación → riesgo alto

x_norm = min(activaciones × 0.5, 1)

Horas capacitación

↑ capacit. → ↓ riesgo (protector)

x_norm = 1 - min(horas / horas_ref, 1)

Tasa resolución denuncias

↑ resolución → ↓ riesgo

x_norm = 1 - tasa_resolución

Rotación 12 meses (%)

↑ rotación → ↑ riesgo

x_norm = min(rot / rot_max_ref, 1)

Modalidad remoto (%)

↑ remoto → ↓ riesgo carga (parcial)

x_norm = 1 - min(%remoto / 100, 1)



Nota sobre valores de referencia:  Los valores _max_ref deben calibrarse por sector (Educación, Salud, Industria, Servicios, Comercio) usando benchmarks normativos chilenos. En ausencia de datos propios, se propone usar como prior: HE_max_ref = 15 hrs/semana, tasa_max_ref = 15%, rot_max_ref = 30% anual.



4.3 Señales leading: compliance y carga laboral como detectores tempranos

Las señales leading son el núcleo de valor de la ingesta pasiva para VoxMi. Una señal leading precede al deterioro psicosocial subjetivo reportado en micropulsos en semanas o meses, abriendo una ventana de intervención preventiva.

Las señales leading más potentes identificadas son:

Activaciones protocolo Ley Karin (compliance): la activación indica que el daño relacional ya alcanzó un umbral formal. Es simultáneamente leading respecto al deterioro colectivo del centro de costo y lagging respecto al incidente individual. Tiempo de anticipación estimado al deterioro agregado: 4–8 semanas.

Reincidencia de denuncias en mismo CC (compliance): patrón que indica problema de liderazgo estructural no resuelto. Tiempo de anticipación al deterioro colectivo: 6–12 semanas.

Incremento sostenido de horas extra (HR): correlato comportamental de sobrecarga. Tiempo de anticipación al ausentismo psicosocial: 4–8 semanas.

Incremento de solicitudes de cambio de área desde un CC específico (HR): proxy de fuga de capital humano ante condiciones adversas. Tiempo de anticipación a la rotación: 2–6 semanas.

Deuda de vacaciones creciente (HR): señal de presión organizacional que impide el descanso. Correlaciona con carga de trabajo percibida con lag de 2–4 semanas.



4.4 Señales lagging: ausentismo y rotación como confirmadores

Las señales lagging confirman que el deterioro ya ocurrió y se manifestó conductualmente. Son útiles para VoxMi en tres funciones:

Validación: confirmar que una alerta leading era válida y se materializó en comportamiento observable.

Calibración del modelo: los eventos lagging son el ground truth para calibrar el peso de las señales leading.

Cuantificación del costo: ausentismo y rotación tienen costo económico directo medible, lo que permite conectar la alerta de VoxMi con el ROI de la intervención.



Las señales lagging principales son: tasa de ausentismo acumulado, porcentaje de licencias psiquiátricas, rotación de personal en 12 meses y contratos no renovados.

4.5 Conflictos de señal y criterios de resolución

Pueden producirse situaciones donde la data pasiva y el micropulso dan señales contradictorias. Se identifican dos patrones y sus criterios de resolución:



Patrón

Descripción

Interpretación posible

Criterio VoxMi

Pasivo alto / Activo bajo

Data pasiva indica riesgo elevado pero el micropulso reporta percepción positiva

Normalización del estrés, sesgo de deseabilidad social, o represalia temida ante respuesta negativa

Usar IEP Pasivo como estimador conservador. Activar micropulso profundo en esa dimensión.

Pasivo bajo / Activo alto

Data pasiva sin señal pero el micropulso reporta percepción negativa

El problema es perceptivo-subjetivo y aún no se ha manifestado conductualmente (etapa temprana)

Usar IEP Activo como estimador principal. El micropulso detecta antes que el comportamiento.



La divergencia pasivo/activo es en sí misma una señal diagnóstica relevante que debe ser registrada y reportada al panel de gestión como indicador de ambigüedad de la señal.




5. Implicaciones Matemáticas en VoxMi

5.1 Modelo de normalización de variables pasivas

Antes de incorporar cualquier variable pasiva al cálculo del IEP, debe normalizarse al intervalo [0, 1] donde 0 = sin riesgo y 1 = riesgo máximo. Se propone normalización min-max con umbral de saturación:



x_norm(x, x_ref_min, x_ref_max) =

  0                              si x ≤ x_ref_min   (zona segura)

  (x - x_ref_min)               

  ─────────────────              si x_ref_min < x < x_ref_max

  (x_ref_max - x_ref_min)       

  1                              si x ≥ x_ref_max   (saturación)



Para variables protectoras (ej. horas de capacitación):

  x_norm_prot = 1 - x_norm(x, x_ref_min, x_ref_max)



Los valores de referencia x_ref_min y x_ref_max son parámetros del modelo que deben establecerse por sector. La saturación en x_ref_max es importante para evitar que valores extremos (ej. una huelga con 80% de ausentismo) distorsionen el modelo.

5.2 IEP Pasivo: construcción del estimador de fondo

El IEP Pasivo es un score continuo de riesgo psicosocial construido exclusivamente desde datos pasivos, sin input del trabajador. Representa el estado estructural del ambiente de trabajo en un centro de costo.



IEP_pasivo(cc, t) = 100 · Σ_d [ w_d · proxy_d(cc, t) ] / Σ_d(w_d)



donde:

  cc      = centro de costo

  t       = período (día, semana)

  d       = dimensión CEAL-SM con cobertura pasiva

  w_d     = peso de la dimensión d en el modelo

  proxy_d = score pasivo de la dimensión d ∈ [0,1]



Escala: 0 = riesgo mínimo, 100 = riesgo máximo

(Invertida respecto a CEAL-SM que usa escala de bienestar)



El IEP Pasivo se puede calcular con la frecuencia de actualización de la fuente más lenta de sus variables. Si las variables HR se actualizan mensualmente, el IEP Pasivo tiene resolución mensual. Si alguna variable Compliance se actualiza por evento (ej. denuncia), puede recalcularse inmediatamente tras el evento.

Nota de diseño:  El IEP Pasivo no es comparable directamente con el score CEAL-SM ni con el IEP Activo en su escala absoluta. Su valor es relativo: lo que importa es su evolución en el tiempo y su comparación entre centros de costo, no su valor puntual.



5.3 IEP Híbrido: función de fusión activo-pasivo

El IEP Híbrido combina el IEP Activo (proveniente del micropulso) con el IEP Pasivo mediante un parámetro de ponderación α que expresa la confianza relativa en la señal activa:



IEP_híb(cc, t) = α(t) · IEP_activo(cc, t) + (1 - α(t)) · IEP_pasivo(cc, t)



donde:

  α(t) ∈ [0, 1] = peso de la señal activa en el período t



Determinación de α(t):

  α(t) = α_base · f_decay(Δt_ultimo_MP) · f_respuesta(tasa_respuesta)



  f_decay(Δt) = exp(-λ · Δt)    # decaimiento exponencial con el tiempo

                                  # desde el último micropulso

  f_respuesta(r) = r / r_minimo  # si tasa de respuesta < r_minimo,

                                  # se reduce la confianza en la señal activa



  α_base ∈ [0.6, 0.85]  # prior sector-dependiente

  λ ≈ 0.1 por semana    # α cae a ~0.5 a las 7 semanas sin micropulso



El comportamiento de α a lo largo del tiempo es el siguiente: inmediatamente después de un micropulso con buena tasa de respuesta, α se sitúa en α_base (ej. 0.75). A medida que pasan semanas sin micropulso, α decae exponencialmente hasta cero, momento en que el IEP Híbrido es idéntico al IEP Pasivo. Cuando se aplica el siguiente micropulso, α recupera su valor base.

Esta dinámica garantiza que el sistema siempre tiene un estimador del IEP, incluso cuando no hay micropulso reciente, y que el micropulso siempre tiene mayor peso que la data pasiva cuando está disponible y tiene buena calidad.

5.4 Dinámica de α: degradación temporal y recuperación



Semanas desde último micropulso

α(t) (λ=0.1, α_base=0.75)

Interpretación

0 (micropulso esta semana)

0.75

Señal activa dominante, pasivo como contexto

2 semanas

0.61

Señal activa aún relevante

4 semanas

0.50

Señales activa y pasiva equilibradas

7 semanas

0.37

Señal pasiva comienza a dominar

12 semanas

0.22

IEP principalmente pasivo

20+ semanas (sin micropulso)

< 0.10

IEP casi enteramente pasivo



5.5 IGR Aumentado: penalización estructural

El IGR (Índice de Gestión de Riesgo) opera a nivel de organización o área agregada. La ingesta pasiva lo enriquece mediante dos componentes de penalización que reflejan riesgos estructurales que el micropulso no puede capturar con la misma sensibilidad:



IGR_aug(org, t) = IGR_base(org, t) + Δ_compliance(org, t) + Δ_hr_struct(org, t)



  IGR_base    = concentración de IEP_híb en centros de costo (motor DYNOR)



  Δ_compliance = β · score_comp(org, t)

  score_comp   = f(denuncias, activaciones_Karin, reincidencia, resolución)



  Δ_hr_struct  = γ · score_hr(org, t)

  score_hr     = f(ausentismo, rotación, %contratos_precarios, deuda_vacaciones)



  β ∈ [0, 0.20]  # penalización máxima compliance: +20 puntos sobre IGR_base

  γ ∈ [0, 0.15]  # penalización máxima HR estructural: +15 puntos



  Restricción: Δ_compliance ≥ 0, Δ_hr_struct ≥ 0

  (la data pasiva solo puede aumentar el IGR, nunca reducirlo)



La restricción de no-reducción es una decisión conservadora de diseño: si la data pasiva es favorable (bajo ausentismo, sin denuncias) pero el micropulso detecta deterioro, el IGR base se mantiene. La data pasiva favorable no puede "tapar" una señal activa de alerta.

5.6 Tabla de parámetros operativos y criterios de calibración

Parámetro

Descripción

Prior sugerido

Criterio de calibración

α_base

Peso máximo de señal activa en IEP Híbrido

0.75

Calibrar contra correlación entre IEP activo y CEAL-SM en piloto

λ

Tasa de decaimiento de α por semana sin micropulso

0.10

Basado en estabilidad esperada del estado psicosocial

β

Peso penalización compliance en IGR

0.15

Calibrar contra incidentes formales en organizaciones piloto

γ

Peso penalización HR estructural en IGR

0.10

Calibrar contra correlación ausentismo/CEAL-SM

w_d

Peso de cada dimensión en IEP Pasivo

Igual para todas (1/N)

Ajustar según carga factorial CEAL-SM 2023

x_ref_max

Umbral de saturación por variable

Ver sección 4.2

Calibrar con benchmarks sectoriales chilenos

r_minimo

Tasa mínima de respuesta para confiar en señal activa

0.40

Determinar empíricamente en piloto




6. Rediseño de la Frecuencia y Contenido de Micropulsos

6.1 Del micropulso uniforme al micropulso adaptativo

El modelo actual de micropulso distribuye preguntas uniformemente entre dimensiones del modelo CEAL-SM, con una frecuencia fija (semanal o quincenal). Este diseño ignora el estado de la señal pasiva: interroga con igual intensidad dimensiones en estado óptimo y dimensiones en alerta.

El micropulso adaptativo redefine cada ciclo la cartera de preguntas basándose en el estado de la señal pasiva de cada dimensión. El resultado es un instrumento más eficiente: menos preguntas totales, mayor profundidad en las dimensiones que importan, y menor fatiga de encuesta.

El principio de diseño es: la data pasiva determina dónde mirar; el micropulso confirma y profundiza lo que la data pasiva sugiere.

6.2 Función de trigger: activación dinámica por dimensión

Para cada dimensión d y centro de costo cc en el período t, se calcula un score de trigger que combina la señal pasiva con el tiempo transcurrido desde la última interrogación de esa dimensión:



trigger_score_d(cc, t) =

  w_pasivo · proxy_d(cc, t) + w_tiempo · f_tiempo(Δt_d(cc))



donde:

  proxy_d(cc, t)  = score pasivo de la dimensión [0,1]

  Δt_d(cc)        = semanas desde que la dimensión d fue interrogada en cc

  f_tiempo(Δt)    = 1 - exp(-μ · Δt)   # crece con el tiempo sin interrogar

  μ ≈ 0.15        # a las 4 semanas f_tiempo ≈ 0.45

  w_pasivo = 0.6, w_tiempo = 0.4



Reglas de activación:

  trigger_score_d > 0.70  →  PRIORITARIO: 3-4 preguntas, ciclo actual

  trigger_score_d ∈ [0.40, 0.70]  →  INCLUIR: 1-2 preguntas, ciclo actual

  trigger_score_d < 0.40  →  SILENCIAR: dimensión no incluida en este ciclo

                               IEP_híb usa IEP_pasivo para esta dimensión



  EXCEPCIÓN: dimensiones sin cobertura pasiva (sentido, doble presencia,

  estima) se incluyen en TODOS los ciclos con al menos 1 pregunta.



6.3 Modelo de frecuencia diferencial por centro de costo

La frecuencia del micropulso ya no es uniforme para toda la organización: cada centro de costo recibe micropulsos con una cadencia determinada por su nivel de alerta agregado:



Nivel de alerta CC

Condición

Frecuencia micropulso

N° preguntas por ciclo

Crítico

IGR_aug > 70 o cualquier alerta Karin activa

Semanal

6–8 preguntas (foco)

Elevado

IGR_aug ∈ [50, 70] o Δ_compliance > 0

Quincenal

4–6 preguntas

Moderado

IGR_aug ∈ [30, 50]

Mensual

3–4 preguntas

Normal

IGR_aug < 30

Cada 6 semanas

2–3 preguntas (mínimo vital)

Monitoreo pasivo

IGR_aug < 15 y cobertura pasiva completa

Cada 10 semanas

1–2 preguntas (centinela)



El nivel de alerta Crítico no es una punición sino una respuesta proporcionada: cuando un centro de costo tiene señal fuerte, VoxMi aumenta la resolución de la medición para entender mejor qué está ocurriendo y apoyar la intervención.

6.4 Impacto en fatiga de encuesta

La fatiga de encuesta es el principal factor que amenaza las tasas de respuesta en sistemas de micropulso a largo plazo. El modelo adaptativo reduce la carga de manera significativa:



Indicador

Modelo uniforme (actual)

Modelo adaptativo (propuesto)

Variación

Preguntas promedio por ciclo (toda org.)

5–6 preguntas

2–4 preguntas

↓ ~40%

Frecuencia promedio (toda org.)

Semanal o quincenal

Variable (3–10 semanas)

↓ ~35% ciclos/año

Preguntas en CC sin señal de alerta

5–6 preguntas

1–2 preguntas centinela

↓ ~65%

Preguntas en CC en alerta crítica

5–6 preguntas

6–8 preguntas foco

↑ profundidad

Continuidad del IEP (sin micropulso)

Interrumpida

Sostenida por IEP Pasivo

✓ continua



6.5 El micropulso silencioso: cuando la data pasiva es suficiente

Para centros de costo en nivel "Monitoreo pasivo" (IGR_aug < 15, cobertura pasiva completa), se introduce el concepto de micropulso silencioso: un ciclo donde el IEP Híbrido se calcula enteramente desde la data pasiva, sin enviar preguntas al trabajador.

Condiciones para activar el micropulso silencioso:

IGR_aug < 15 en las últimas 4 semanas (tendencia estable).

Cobertura pasiva ≥ 7 de 8 dimensiones CEAL-SM.

Última respuesta activa no hace más de 10 semanas.

Sin alertas de compliance activas en el período.



En estos ciclos silenciosos, el IEP Híbrido usa α = 0.20 (señal pasiva dominante al 80%) y el micropulso enviado al trabajador consta de solo 1–2 preguntas de las dimensiones sin cobertura pasiva. Desde la perspectiva del trabajador, la carga es mínima; desde la perspectiva del sistema, la cobertura es total.

6.6 Continuidad de la serie temporal del IEP y efecto en detección DYNOR

La continuidad de la serie temporal del IEP es crítica para el motor DYNOR. El algoritmo EWMA que detecta el patrón de concentración necesita una serie temporal densa para estimar con precisión la tendencia y la volatilidad del estado psicosocial por centro de costo.

Con el modelo solo-activo, la serie temporal tiene una observación cada 1–6 semanas según la cadencia del micropulso. Con la ingesta dual, la serie temporal tiene una observación semanal basada en el IEP Pasivo, más observaciones adicionales cada vez que hay micropulso.

Esto tiene dos efectos sobre la capacidad de detección de DYNOR:

Latencia de detección reducida: con más puntos en la serie temporal, el EWMA converge más rápido hacia el estado real. El tiempo de detección desde el inicio del deterioro se reduce de 6–8 semanas (modelo solo-activo) a un estimado de 3–4 semanas.

Reducción de falsos positivos: una serie temporal más densa distingue mejor entre fluctuaciones aleatorias y tendencias reales, reduciendo el ruido del detector.




7. Modos Operativos del Sistema

7.1 Modo A — Solo pasivo (onboarding sin micropulso)

El Modo A está diseñado para el onboarding de nuevas organizaciones que aún no han implementado el ciclo de micropulsos. Permite generar valor inmediato desde el primer día de conexión, usando la data histórica disponible en los sistemas HR y Compliance.

Características del Modo A:

IEP = IEP_pasivo (α = 0 por definición)

IGR = IGR_base calculado sobre distribución de IEP_pasivo entre centros de costo

Δ_compliance y Δ_hr_struct disponibles de inmediato

Dashboard operativo desde día 1 con histórico de hasta 24 meses si los datos están disponibles

Micropulso no enviado → sin carga para el trabajador



Limitaciones del Modo A: no captura percepción subjetiva. Las dimensiones sin cobertura pasiva (sentido, doble presencia, estima) son invisibles. El IGR es un estimador estructural, no perceptivo. Se recomienda transición a Modo C en un plazo máximo de 3 meses.

7.2 Modo B — Solo activo (modelo clásico)

El Modo B es el modelo original de VoxMi: micropulsos periódicos sin integración de data pasiva. α = 1 en todo momento, IEP = IEP_activo.

Limitaciones conocidas del Modo B:

Sin estimador de fondo: el IEP se interrumpe entre micropulsos.

Sin alerta de compliance: las activaciones Ley Karin y denuncias no ingresan al modelo.

IGR sin penalización estructural.

Mayor carga de micropulso para el trabajador (sin calibración por señal pasiva).



El Modo B es la referencia para medir el valor incremental de la ingesta dual. Se recomienda mantenerlo disponible como opción para organizaciones que por restricciones legales o contractuales no puedan compartir data pasiva.

7.3 Modo C — Dual completo (target state)

El Modo C es la arquitectura objetivo. Integra HR + Compliance + Micropulso Adaptativo para una vigilancia genuinamente continua, eficiente y de alta resolución.

Características del Modo C:

IEP = IEP_híb con α dinámico según decaimiento temporal y tasa de respuesta.

IGR = IGR_aug con penalizaciones compliance y HR.

Micropulso adaptativo: frecuencia y contenido calibrados por señal pasiva.

Micropulso silencioso disponible para CC en nivel normal-bajo.

Divergencia activo/pasivo registrada como indicador diagnóstico.

Serie temporal densa del IEP (resolución semanal mínima).



7.4 Transición entre modos y criterios de activación

Transición

Condición de activación

Acción requerida

A → C

Organización conecta sistemas HR/Compliance Y activa ciclo de micropulsos

Activar motor de fusión. Calcular α_0 = α_base.

B → C

Organización conecta sistemas HR/Compliance

Incorporar IEP_pasivo al cálculo. Activar micropulso adaptativo.

C → B

Organización desconecta sistemas HR/Compliance

Degradar a Modo B. Alertar sobre pérdida de cobertura.

C → silencioso

IGR_aug < 15 por 4 semanas + cobertura pasiva ≥ 7/8 dims.

Reducir micropulso a mínimo. Aumentar peso IEP_pasivo.

Silencioso → C

IGR_aug supera 15 O alerta compliance activa

Reactivar micropulso adaptativo inmediatamente.




8. Consideraciones de Implementación

8.1 Protocolos de ingesta de data pasiva

Se proponen tres modalidades de conexión, en orden de preferencia técnica:

API REST (preferida): conexión directa al sistema HR o Compliance mediante endpoints autenticados. Permite actualización en tiempo real o near-real-time. Requiere acuerdo técnico con el proveedor del sistema.

SFTP / carga de archivos planos: el sistema HR exporta un archivo CSV o XLSX con cadencia definida (diaria, semanal, mensual) que VoxMi procesa automáticamente. Menor complejidad de integración, mayor latencia de datos.

Entrada manual asistida: un administrador de la organización sube manualmente los datos periódicamente. Viable para organizaciones pequeñas o sin sistemas digitalizados. Alta latencia, requiere proceso operativo de parte del cliente.



Para compliance, la modalidad webhook es especialmente relevante: cuando ocurre un evento (nueva denuncia, activación Ley Karin), el sistema Compliance notifica a VoxMi en tiempo real, permitiendo recalcular el IEP_pasivo y los Δ correspondientes inmediatamente.

8.2 Compatibilidad con sistemas HR chilenos

Sistema

Tipo

Modalidad recomendada

Prioridad

Buk

HR SaaS nativo Chile

API REST (documentada públicamente)

Alta — mercado masivo PyME y empresa mediana

WorkDay

HR Enterprise global

API REST (Workday Studio)

Alta — grandes empresas y corporaciones

SAP HCM / SuccessFactors

HR Enterprise global

API REST (OData)

Alta — sector industrial y corporativo

Softland RRHH

HR nacional Chile

SFTP / CSV

Media — sector retail y manufactura nacional

Sistemas propios

Custom

SFTP / API custom

Caso a caso — requiere análisis específico



8.3 Privacidad, anonimización y trazabilidad

La ingesta de data pasiva introduce nuevas consideraciones de privacidad que deben ser resueltas antes del lanzamiento:

Datos individuales vs. agregados: variables como horas extra, ausentismo o tardanzas son datos individuales identificables. VoxMi debe definir si los procesa a nivel individual (mayor precisión, mayor riesgo de privacidad) o los agrega directamente al nivel de centro de costo antes de ingresar al modelo (menor precisión, menor riesgo).

Base legal de tratamiento: bajo la Ley 19.628 y la nueva Ley 21.719 de Protección de Datos Personales, el tratamiento de datos de salud y laborales requiere base legal explícita. Se recomienda que el tratamiento de data pasiva opere bajo contrato de encargo de tratamiento (DPA) entre VoxMi y la organización cliente.

Retención y eliminación: definir período máximo de retención de datos pasivos (propuesta: 36 meses rolling) y protocolo de eliminación certificada al término del contrato.

Anonimización para DYNOR: si los datos pasivos se utilizan para entrenar o calibrar el modelo DYNOR (framework científico), deben pasar por un proceso de anonimización k-anonymity antes de salir del entorno VoxMi.



Alerta crítica:  El manejo de datos de denuncias Ley Karin requiere especial cuidado. Estos datos tienen protección legal específica y deben tratarse con el mayor nivel de seguridad. Se recomienda un análisis legal específico antes de incorporarlos al modelo de datos de VoxMi.



8.4 Posición TRL del componente y hoja de ruta

Componente

TRL actual

TRL objetivo 12 meses

Hito clave

Taxonomía de data pasiva (este documento)

TRL 2

TRL 3

Validación conceptual con 2 organizaciones piloto

Normalización y proxy_d

TRL 2

TRL 3-4

Implementación en Python + dataset sintético

IEP Pasivo

TRL 2

TRL 4

Implementación y prueba con data histórica real

IEP Híbrido (función de fusión)

TRL 2

TRL 4

Calibración de α con correlación contra CEAL-SM

IGR Aumentado

TRL 2

TRL 3

Diseño formal y simulación

Micropulso Adaptativo

TRL 2

TRL 4

Motor de trigger implementado y testeado

Conector HR (Buk API)

TRL 1

TRL 3

Acuerdo técnico con Buk + prototipo de conexión




9. Pendientes de Decisión y Próximos Pasos

9.1 Decisiones técnicas abiertas

#

Decisión

Opciones

Urgencia

T1

Nivel de granularidad de los datos pasivos HR

Individual vs. pre-agregado por CC

Alta — afecta arquitectura de datos

T2

Modelo de normalización de variables por sector

Referencias ACHS/ISL vs. literatura internacional vs. auto-calibrado

Alta — afecta calibración del modelo

T3

Protocolo de recálculo del IEP_pasivo tras evento Compliance

En tiempo real vs. batch nocturno

Media — trade-off latencia / costo computacional

T4

Valor de λ (tasa de decaimiento de α)

Empírico (piloto) vs. teórico (literatura)

Media — calibrar en piloto

T5

Umbral de trigger (0.40 y 0.70)

Fijo vs. adaptativo por sector

Media — calibrar en piloto

T6

Tratamiento de variables estructurales como moderadores vs. señal directa

Incorporar como covariables en el modelo vs. peso directo

Baja — refinamiento posterior



9.2 Decisiones de producto abiertas

#

Decisión

Implicación

P1

¿El IEP Pasivo es visible para el cliente en el dashboard?

Si es visible, requiere explicación y encuadre cuidadoso para no generar confusión con el IEP Activo

P2

¿Cómo se comunica "riesgo desde compliance" en el dashboard?

Lenguaje que no implique responsabilidad legal de VoxMi por los incidentes

P3

¿Se ofrece Modo A (solo pasivo) como producto independiente?

Podría acelerar onboarding pero requiere propuesta de valor diferenciada

P4

¿La divergencia activo/pasivo se expone al cliente?

Señal diagnóstica valiosa pero requiere capacidad interpretativa del cliente

P5

¿Se segmenta el pricing por modo operativo (A/B/C)?

Modo C tiene mayor valor y mayor costo de integración



9.3 Experimentos de calibración propuestos

Para transitar de TRL 2 a TRL 4 en los componentes clave, se proponen los siguientes experimentos:

Experimento E1 — Correlación proxy vs. CEAL-SM: en 2–3 organizaciones piloto con data histórica de CEAL-SM, calcular el IEP_pasivo retrospectivo y medir su correlación con el score CEAL-SM real. Objetivo: ρ > 0.60 como criterio de aceptación del modelo de proxy.

Experimento E2 — Calibración de parámetros de normalización: recopilar benchmarks sectoriales de ausentismo, rotación y horas extra desde fuentes ACHS, ISL y Dirección del Trabajo. Construir las distribuciones de referencia por sector para los cinco sectores del modelo VoxMi.

Experimento E3 — Validación del motor de trigger: en una organización piloto con ciclo activo de micropulsos, aplicar el motor de trigger durante 8 semanas y medir: (a) reducción de preguntas enviadas, (b) mantenimiento de la cobertura dimensional, (c) cambio en tasa de respuesta.

Experimento E4 — Calibración de λ: medir la estabilidad temporal del IEP Activo en organizaciones sin intervención, para estimar la velocidad de degradación de la señal activa y calibrar λ empíricamente.




Anexos

Anexo A. Glosario de Variables Pasivas

Variable

Definición operacional

Unidad

Horas extra / semana

Promedio de horas trabajadas sobre la jornada contractual por semana, en el mes de referencia

Horas/semana

Tasa de ausentismo

Días de ausencia justificada e injustificada / días hábiles × 100, en el mes de referencia

%

% licencias psiquiátricas

Licencias médicas con código CIE-10 F (trastornos mentales) / total licencias × 100

%

Deuda de vacaciones

Días de vacaciones legales acumuladas no tomadas al cierre del mes de referencia

Días

Rotación 12 meses

N° de egresos voluntarios e involuntarios en los últimos 12 meses / dotación promedio × 100

%

Solicitudes cambio área

N° de solicitudes formales de traslado o cambio de unidad en el mes de referencia

N° eventos

N° denuncias canal ética

N° de denuncias ingresadas al canal formal de denuncias o ética en el mes de referencia

N° eventos

Activaciones Ley Karin

N° de investigaciones formales iniciadas bajo la Ley 21.643 (Ley Karin) en el período

N° eventos

Tasa resolución denuncias

N° denuncias resueltas / N° denuncias recibidas × 100, en el trimestre de referencia

%

Reincidencia por CC

N° de CC con más de 1 denuncia en los últimos 6 meses / total CC × 100

%



Anexo B. Tablas de Parámetros Completas

Parámetros del modelo de IEP Híbrido (priors para calibración):



Parámetro

Prior

Rango aceptable

Sector Educación

Sector Salud

Sector Industria

α_base

0.75

[0.60, 0.90]

0.75

0.70

0.80

λ

0.10

[0.05, 0.20]

0.10

0.10

0.10

β (compliance)

0.15

[0.05, 0.20]

0.15

0.18

0.12

γ (HR struct)

0.10

[0.03, 0.15]

0.08

0.12

0.10

r_mínimo respuesta

0.40

[0.30, 0.55]

0.40

0.35

0.45

μ (f_tiempo)

0.15

[0.10, 0.25]

0.15

0.15

0.15



Anexo C. Pseudocódigo del Motor de Trigger de Micropulsos

# Motor de trigger adaptativo — pseudocódigo Python



def calcular_micropulso_ciclo(cc, t, datos_pasivos, historial_MP):

    preguntas_seleccionadas = []

    

    # Dimensiones sin cobertura pasiva: SIEMPRE incluir

    dims_sin_cobertura = ["sentido_trabajo", "doble_presencia", "estima"]

    for d in dims_sin_cobertura:

        preguntas_seleccionadas += seleccionar_pregunta(d, n=1)

    

    # Dimensiones con cobertura pasiva: activación por trigger

    dims_con_cobertura = obtener_dims_con_proxy(cc)

    for d in dims_con_cobertura:

        proxy = calcular_proxy_d(d, cc, t, datos_pasivos)

        delta_t = semanas_desde_ultimo_MP(d, cc, historial_MP)

        f_tiempo = 1 - exp(-0.15 * delta_t)

        trigger = 0.6 * proxy + 0.4 * f_tiempo

        

        if trigger > 0.70:

            # PRIORITARIO: 3-4 preguntas en profundidad

            preguntas_seleccionadas += seleccionar_preguntas(d, n=randint(3,4))

        elif trigger > 0.40:

            # INCLUIR: 1-2 preguntas

            preguntas_seleccionadas += seleccionar_preguntas(d, n=randint(1,2))

        else:

            # SILENCIAR: no incluir, usar IEP_pasivo para esta dimensión

            pass

    

    # Verificar límite de preguntas por ciclo

    nivel_alerta = obtener_nivel_alerta(cc)

    n_max = {"critico": 8, "elevado": 6, "moderado": 4,

             "normal": 3, "silencioso": 2}[nivel_alerta]

    

    return priorizar_preguntas(preguntas_seleccionadas, n_max)



# Cálculo del IEP Híbrido

def calcular_iep_hibrido(cc, t, alpha_base, lambda_decay, historial_MP, datos_pasivos):

    delta_t = semanas_desde_ultimo_MP_cualquier_dim(cc, historial_MP)

    tasa_resp = obtener_tasa_respuesta_reciente(cc, historial_MP)

    

    f_decay = exp(-lambda_decay * delta_t)

    f_resp  = min(tasa_resp / 0.40, 1.0)

    alpha_t = alpha_base * f_decay * f_resp

    

    iep_activo = calcular_iep_activo(cc, t, historial_MP)

    iep_pasivo = calcular_iep_pasivo(cc, t, datos_pasivos)

    

    return alpha_t * iep_activo + (1 - alpha_t) * iep_pasivo





— fin del documento —

	Mayo 2026	Página