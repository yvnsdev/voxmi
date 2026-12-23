VOXMi — Especificación Técnica del Instrumento de Micropulsos	Versión 1.0 · Marzo 2026



ESPECIFICACIÓN TÉCNICA

Instrumento de Micropulsos — Sistema VoxMi

Diseño del banco de ítems, estructura de rotación y protocolo de asignación





Aspecto

Descripción

Documento

Especificación Técnica del Instrumento de Micropulsos

Sistema

VoxMi — Monitoreo Dinámico de Riesgo Psicosocial

Versión

1.0 — Marzo 2026

Clasificación

Uso interno — Equipo técnico

Estado

Diseño validado — Pendiente validación psicométrica empírica (TRL4)






1. Resumen del Instrumento



Parámetro

Decisión

Frecuencia de aplicación

Quincenal — fija durante todo el año laboral

Ítems por quincena

8 — constante, sin variación

Banco total de ítems

96 ítems (48 agudos + 48 crónicos/mixtos)

Ciclo sin repetición de ítems

6 meses (12 quincenas)

Reinicio del ciclo

Mes 7 del año laboral (~septiembre)

Protocolo de asignación

Sincronizado por organización (Alternativa B)

Escala de respuesta

Likert 1–5: Nunca / Casi nunca / A veces / Frecuentemente / Siempre

Ítems protectores (invertir)

26 de 96 (~27%) — distribuidos en todas las dimensiones

Balance protector/riesgo

26P / 70R — rango óptimo 25–35%



2. Fundamento del Diseño

2.1 Alineación con la dinámica del modelo

El diseño del instrumento se deriva directamente de la arquitectura matemática del modelo VoxMi. Las 12 dimensiones CEAL-SM no son equivalentes entre sí: tienen pesos diferenciados (Wc para IRC, Wa para IRA) y tasas de disipación distintas (γ_c = 0.12 para el crónico, γ_a = 0.20 para el agudo). El instrumento respeta esta asimetría.



Perfil dinámico

Dimensiones

Criterio de clasificación

Presencia en ciclo

AGUDA (Wa/Wc > 1.5)

VA, EM, CR, VU

Contribuyen >48% al IRA, <13% al IRC

Ambas quincenas del mes (Q1 y Q2)

MIXTA (Wa/Wc 0.7–1.5)

TV, CM, IT, CJ

Contribución balanceada a IRC e IRA

Una vez por mes, rotando

CRÓNICA (Wa/Wc < 0.7)

CT, QL, DP, RC

Contribuyen >48% al IRC, <22% al IRA

Una vez por mes, rotando



Razón clave: IRA_peak se define como el MÁXIMO de las dos quincenas del mes.

Si las dimensiones agudas aparecen solo en Q1, el pico de Q2 queda invisible para el modelo.

Por eso VA, EM, CR y VU deben estar presentes en AMBAS quincenas, siempre.



2.2 Tres regímenes de ancla temporal

El instrumento usa anclas temporales diferenciadas según el perfil de cada dimensión. No es una decisión estilística — es una consecuencia de lo que cada tipo de ítem debe capturar:



Régimen

Ancla

Dimensiones

Por qué

Agudo

"En estas dos semanas..." / "Esta quincena..."

VA, EM, CR, VU

Captura el episodio puntual para IRA_peak — sin ancla, el trabajador promedia mentalmente y el pico se diluye

Mixto F2

"En el último mes..."

TV02, CM02, IT02, CJ02

Detecta deterioro gradual en el período mensual — coincide con la frecuencia de aparición del ítem

Crónico

Sin ancla ("Habitualmente...", "Siento que...")

CT, QL, DP, RC + resto mixtas

Estado estructural acumulado sin inicio definido — forzar ventana temporal distorsionaría la medición



2.3 Balance protector / riesgo

El 27% del banco son ítems protectores — formulados en dirección positiva, requieren inversión de escala antes del cálculo. Este balance no es arbitrario:



Muy pocos protectores (<20%): sesgo de negatividad — el trabajador puede responder mecánicamente bajo en todo

Demasiados protectores (>35%): sesgo de aquiescencia — el trabajador responde mecánicamente alto en todo

27% (rango 25–35%): el trabajador debe leer cada ítem con atención — no hay respuesta mecánica que funcione



Las dimensiones agudas tienen muy pocos protectores (3 de 48) porque su lógica es episódica: la ausencia del episodio se expresa respondiendo 'Nunca', no requiere un ítem positivo adicional. Las crónicas tienen más (23 de 48) porque miden estados que pueden ser genuinamente positivos.






3. Estructura de Rotación Quincenal

3.1 Distribución por quincena

Cada mes se compone de dos quincenas con una distribución fija de dimensiones:





Q1 — Primera quincena del mes

Q2 — Segunda quincena del mes

Dimensiones agudas (siempre presentes)

VA, EM, CR, VU (4 ítems — uno de cada dim.)

VA, EM, CR, VU (4 ítems — uno de cada dim., diferente a Q1)

Dimensiones crónicas/mixtas (rotación mensual)

CT, QL, TV, CM (4 ítems)

DP, RC, IT, CJ (4 ítems)

Total ítems

8

8

Cobertura IRC

54.5%

57.6%

Cobertura IRA

74.9%

73.7%



La cobertura IRC y IRA por quincena es casi idéntica (diferencia < 3.1 puntos porcentuales).

Esto garantiza que ninguna quincena tiene sesgos sistemáticos en la estimación de los índices.



3.2 Calendario semestral completo

El ciclo completo cubre 6 meses (12 quincenas). Cada celda indica el número de ítem de esa dimensión en esa quincena:



Dim

Mes 1



Mes 2



Mes 3



Mes 4



Mes 5



Mes 6





Q1

Q2

Q1

Q2

Q1

Q2

Q1

Q2

Q1

Q2

Q1

Q2

VA

VA01

VA02

VA03

VA04

VA05

VA06

VA07

VA08

VA09

VA10

VA11

VA12

EM

EM01

EM02

EM03

EM04

EM05

EM06

EM07

EM08

EM09

EM10

EM11

EM12

CR

CR01

CR02

CR03

CR04

CR05

CR06

CR07

CR08

CR09

CR10

CR11

CR12

VU

VU01

VU02

VU03

VU04

VU05

VU06

VU07

VU08

VU09

VU10

VU11

VU12



CT

CT01

—

CT02

—

CT03

—

CT04

—

CT05

—

CT06

—

QL

QL01

—

QL02

—

QL03

—

QL04

—

QL05

—

QL06

—

TV

TV01

—

TV02

—

TV03

—

TV04

—

TV05

—

TV06

—

CM

CM01

—

CM02

—

CM03

—

CM04

—

CM05

—

CM06

—

DP

—

DP01

—

DP02

—

DP03

—

DP04

—

DP05

—

DP06

RC

—

RC01

—

RC02

—

RC03

—

RC04

—

RC05

—

RC06

IT

—

IT01

—

IT02

—

IT03

—

IT04

—

IT05

—

IT06

CJ

—

CJ01

—

CJ02

—

CJ03

—

CJ04

—

CJ05

—

CJ06



Leyenda de colores: naranja = dimensiones agudas (presentes en Q1 y Q2), azul = dimensiones crónicas, morado = dimensiones mixtas. Las celdas con — indican que esa dimensión no aparece en esa quincena.






4. Protocolo de Asignación de Ciclo

4.1 Decisión adoptada: Alternativa B — Sincronizado por organización

Cada organización define su fecha de inicio al incorporarse al sistema. Desde ese día, todos los trabajadores de esa organización avanzan juntos por el banco al mismo ritmo.



Aspecto

Descripción

Punto de entrada

Todos los trabajadores de la organización inician en Q1-Mes1 (VA01, EM01, CR01, VU01, CT01, QL01, TV01, CM01)

Progresión

Una quincena = un paso. Todos avanzan en paralelo.

Sincronización

El calendario quincenal de la organización determina qué ítems se aplican cada período

Diferencia entre orgs.

Organizaciones distintas pueden tener fechas de inicio distintas — sus ciclos corren en paralelo sin afectarse

Administración

Un solo calendario por organización. El encargado de RRHH gestiona una única versión del cuestionario por quincena



4.2 Fórmula de implementación

El ítem que corresponde a cada trabajador en cada quincena se determina con una sola operación:



ítem_actual(dimensión) = banco[dimensión][(quincena_org - 1) % 12 + 1]



Donde quincena_org avanza de 1 a 12 durante el primer semestre,

y reinicia desde 1 al inicio del segundo semestre (mes 7).



No hay lógica de asignación individual. Todos los trabajadores activos en la misma organización responden exactamente los mismos ítems en la misma quincena.



4.3 Alternativas evaluadas y razón de la decisión



Alt.

Descripción

Puntaje

Razón de descarte

A

Ciclo universal — todos sincronizan globalmente

9/18

Sesgo contextual: un evento nacional afecta a toda la cohorte en el mismo ítem

B

Sincronizado por organización ✅ ADOPTADA

13/18

Balance óptimo simplicidad / robustez para TRL4

C

Offset individual aleatorio (0/1/2 quincenas)

13/18

Mayor robustez anti-sesgo pero tres versiones simultáneas del cuestionario — complejidad operacional no justificada en TRL4

D

Dos subgrupos desfasados 3 meses intra-org

12/18

Segmentación artificial: en educación cualquier corte (básica/media, dpto.) introduce confusión entre perfil organizacional y posición en ciclo

E

Híbrido B+C (adoptable en TRL5)

17/18

Solución técnicamente superior pero prematura — se recomienda implementar en TRL5 cuando el sistema esté rodando






5. Banco de Ítems

El banco completo contiene 96 ítems organizados en 12 dimensiones. Los ítems marcados ← INVERTIR son protectores: una respuesta alta indica menor riesgo y debe invertirse antes del cálculo del score (score_invertido = 6 - score_original en escala 1–5).



5.1 Dimensiones Agudas

Presentes en Q1 y Q2 de cada mes. Ancla temporal: *"En estas dos semanas..."* (Q1) / *"Esta quincena..."* (Q2). Capturan episodios para IRA_peak.



VA — Violencia y Acoso  |  Wc=0.0%  Wa=17.5%  |  100% AGUDA

Código

Faceta

Ítem (escala Likert 1–5)

VA01

F1 — Verbal

"En estas dos semanas, recibí comentarios descalificadores o humillantes en mi lugar de trabajo."

VA02

F2 — Simbólica

"Esta quincena, sentí que fui ignorado o excluido deliberadamente por personas de mi trabajo."

VA03

F3 — Digital

"En estas dos semanas, recibí mensajes hostiles o me enteré de rumores difundidos por canales digitales."

VA04

F4 — Fuente pares

"Esta quincena, algún compañero de trabajo me trató de forma irrespetuosa o agresiva."

VA05

F5 — Fuente jefatura

"En estas dos semanas, alguien con autoridad sobre mí me habló o trató de forma intimidante."

VA06

F6 — Fuente externos

"Esta quincena, fui objeto de conductas hostiles por parte de estudiantes, apoderados u otras personas externas."

VA07

F7 — Frecuencia

"En estas dos semanas, situaciones de maltrato o falta de respeto se repitieron más de una vez."

VA08

F8 — Impacto emocional

"Esta quincena, lo que viví en el trabajo me afectó emocionalmente de una forma que me costó manejar."

VA09

F9 — Respuesta instit.

"En estas dos semanas, sentí que mi establecimiento me respaldaría si reportara una situación de maltrato."  ← INVERTIR

VA10

F10 — Silenciamiento

"Esta quincena, evité comentar o reportar algo que me ocurrió porque temí las consecuencias de hacerlo."

VA11

F11 — Anticipación

"En estas dos semanas, llegué al trabajo con tensión anticipando que podría ocurrir algo desagradable."

VA12

F12 — Testigo vicario

"Esta quincena, presencié situaciones en que un colega fue tratado de forma irrespetuosa o agresiva."



EM — Exigencias Emocionales  |  Wc=3.5%  Wa=11.9%  |  Ratio 3.46 — AGUDA

Código

Faceta

Ítem (escala Likert 1–5)

EM01

F1 — Contención

"En estas dos semanas, tuve que ocultar lo que sentía para poder hacer mi trabajo."

EM02

F2 — Sufrimiento ajeno

"Esta quincena, estuve en contacto con el dolor, la angustia o situaciones difíciles de otras personas."

EM03

F3 — Desborde

"En estas dos semanas, viví momentos en que mis emociones me superaron y me costó seguir funcionando."

EM04

F4 — Contagio

"Esta quincena, el estado emocional de quienes atiendo se me 'pegó' y afectó mi propio ánimo."

EM05

F5 — Empatía instrum.

"En estas dos semanas, debí mostrarme cercano o empático aunque por dentro me sentía agotado o distante."

EM06

F6 — Acumulación

"Esta quincena, no tuve espacio ni tiempo para procesar lo que fui acumulando emocionalmente en el trabajo."

EM07

F7 — Conflictos interp.

"En estas dos semanas, tuve tensiones no resueltas con alguna persona de mi trabajo que aún me pesan."

EM08

F8 — Impacto extralaboral

"Esta quincena, me encontré pensando en situaciones del trabajo en momentos en que quería descansar."

EM09

F9 — Recuperación

"En estas dos semanas, logré desconectarme emocionalmente del trabajo al terminar la jornada."  ← INVERTIR

EM10

F10 — Episodio crítico

"Esta quincena, enfrenté alguna situación que me exigió un esfuerzo emocional fuera de lo habitual."

EM11

F11 — Reconocimiento

"En estas dos semanas, sentí que el esfuerzo emocional que pongo en mi trabajo es reconocido."  ← INVERTIR

EM12

F12 — Agotamiento

"Esta quincena, terminé sintiéndome emocionalmente vaciado o sin energía para dar más."



CR — Conflicto de Rol  |  Wc=3.5%  Wa=9.6%  |  Ratio 2.77 — AGUDA

Código

Faceta

Ítem (escala Likert 1–5)

CR01

F1 — Instrucciones contradictorias

"En estas dos semanas, recibí instrucciones o demandas que se contradecían entre sí."

CR02

F2 — Conflicto de valores

"Esta quincena, me pidieron hacer algo que fue en contra de lo que considero correcto o ético."

CR03

F3 — Demandas incompatibles

"En estas dos semanas, tuve tareas que se superponían y que era imposible hacer bien al mismo tiempo."

CR04

F4 — Múltiples superiores

"Esta quincena, recibí exigencias distintas o contradictorias de personas distintas con autoridad sobre mí."

CR05

F5 — Interferencia trabajo-vida

"En estas dos semanas, el trabajo interfirió con mis responsabilidades o tiempos fuera del trabajo."

CR06

F6 — Ambigüedad prioridades

"Esta quincena, no tuve claro qué era lo más importante cuando todo parecía urgente al mismo tiempo."

CR07

F7 — Expectativas no comunicadas

"En estas dos semanas, fui evaluado o cuestionado por algo que nadie me había dicho que se esperaba de mí."

CR08

F8 — Conflicto con equipo

"Esta quincena, hubo desacuerdos con mi equipo sobre cómo se debían hacer las cosas."

CR09

F9 — Presión a bajar estándares

"En estas dos semanas, sentí presión para hacer las cosas de una forma que considero incorrecta o insuficiente."

CR10

F10 — Cambios abruptos

"Esta quincena, cambiaron de manera repentina lo que se esperaba de mí o las tareas que debía realizar."

CR11

F11 — Sobrecarga de roles

"En estas dos semanas, debí asumir funciones o tareas que no son parte de mi rol habitual."

CR12

F12 — Rendición múltiple

"Esta quincena, debí responder ante varias personas con criterios o expectativas distintas sobre mi trabajo."



VU — Vulnerabilidad  |  Wc=5.2%  Wa=9.6%  |  Ratio 1.85 — AGUDA

Código

Faceta

Ítem (escala Likert 1–5)

VU01

F1 — Indefensión

"En estas dos semanas, sentí que no había nada que yo pudiera hacer para mejorar mi situación en el trabajo."

VU02

F2 — Pérdida recursos

"Esta quincena, noté que ya no cuento con la misma energía o capacidad que tenía antes para enfrentar el trabajo."

VU03

F3 — Aislamiento

"En estas dos semanas, sentí que no tenía con quién contar si algo salía mal en el trabajo."

VU04

F4 — Miedo consecuencias

"Esta quincena, actué con miedo a perder el trabajo, ser sancionado o perjudicado de alguna manera."

VU05

F5 — Autoeficacia

"En estas dos semanas, dudé de mi capacidad para cumplir con lo que se espera de mí en el trabajo."

VU06

F6 — Hipervigilancia

"Esta quincena, estuve constantemente atento a posibles problemas o amenazas en el trabajo."

VU07

F7 — Síntomas físicos

"En estas dos semanas, noté señales físicas de tensión como dificultad para dormir, tensión muscular o fatiga."

VU08

F8 — Concentración

"Esta quincena, me costó concentrarme en el trabajo por preocupaciones o agotamiento."

VU09

F9 — Desapego

"En estas dos semanas, sentí que mi trabajo había perdido sentido o que ya no me importaba como antes."

VU10

F10 — Umbral reducido

"Esta quincena, me encontré reaccionando de forma más intensa de lo habitual ante situaciones cotidianas."

VU11

F11 — Dependencia

"En estas dos semanas, mi estado de ánimo dependió completamente de lo que pasó en el trabajo ese día."

VU12

F12 — Necesidad ayuda

"Esta quincena, reconocí que necesito apoyo pero no supe cómo pedirlo o a quién acudir."






5.2 Dimensiones Crónicas

Presentes una vez por mes (Q1 para CT, QL, TV, CM — Q2 para DP, RC, IT, CJ). Sin ancla temporal explícita. Capturan estado estructural acumulado para IRC.



CT — Carga de Trabajo  |  Wc=12.4%  Wa=6.0%  |  CRÓNICA

Código

Faceta

Ítem (escala Likert 1–5)

CT01

F1 — Volumen

"Mi carga de trabajo es excesiva para el tiempo disponible."

CT02

F2 — Control

"Puedo decidir el ritmo al que realizo mis tareas."  ← INVERTIR

CT03

F3 — Consistencia

"Habitualmente salgo del trabajo con tareas pendientes que no pude terminar."

CT04

F4 — Desempeño

"La cantidad de trabajo me impide hacer bien cada tarea."

CT05

F5 — Bienestar

"La carga de trabajo me genera un desgaste que se acumula semana a semana."

CT06

F6 — Perspectiva

"Veo posibilidades reales de que mi carga de trabajo mejore en los próximos meses."  ← INVERTIR



QL — Calidad del Liderazgo  |  Wc=12.4%  Wa=6.0%  |  CRÓNICA

Código

Faceta

Ítem (escala Likert 1–5)

QL01

F1 — Claridad

"Mi jefatura directa me da instrucciones claras sobre lo que se espera de mí."  ← INVERTIR

QL02

F2 — Apoyo

"Cuando enfrento problemas en el trabajo, mi jefatura me respalda."  ← INVERTIR

QL03

F3 — Trato consistente

"Mi jefatura trata a los miembros del equipo de manera inconsistente o arbitraria."

QL04

F4 — Reconocimiento

"Mi jefatura reconoce cuando hago un buen trabajo."  ← INVERTIR

QL05

F5 — Clima

"La forma en que mi jefatura conduce el equipo genera tensión en el ambiente de trabajo."

QL06

F6 — Confianza

"Las decisiones de mi jefatura me generan dudas sobre si realmente considera el bienestar del equipo."



DP — Desarrollo Profesional  |  Wc=8.3%  Wa=3.6%  |  CRÓNICA

Código

Faceta

Ítem (escala Likert 1–5)

DP01

F1 — Oportunidades

"En este trabajo tengo oportunidades reales de aprender y crecer profesionalmente."  ← INVERTIR

DP02

F2 — Uso capacidades

"Siento que mis conocimientos y habilidades están siendo subutilizados en mi rol."

DP03

F3 — Trayectoria

"Mi trayectoria y experiencia son valoradas en esta organización."  ← INVERTIR

DP04

F4 — Perspectiva

"Veo un futuro profesional con posibilidades en esta organización."  ← INVERTIR

DP05

F5 — Estancamiento

"Siento que llevo tiempo haciendo siempre lo mismo sin posibilidad de avanzar."

DP06

F6 — Alineación vocacional

"Lo que hago en el día a día se aleja de lo que originalmente me motivó a elegir esta profesión."



RC — Reconocimiento y Claridad de Rol  |  Wc=15.5%  Wa=6.0%  |  CRÓNICA

Código

Faceta

Ítem (escala Likert 1–5)

RC01

F1 — Claridad funciones

"Tengo claridad sobre cuáles son mis funciones y responsabilidades en el trabajo."  ← INVERTIR

RC02

F2 — Reconocimiento

"El esfuerzo que pongo en mi trabajo es reconocido por quienes importan."  ← INVERTIR

RC03

F3 — Ambigüedad

"Con frecuencia no sé exactamente qué se espera de mí en mi trabajo."

RC04

F4 — Invisibilidad

"Siento que lo que hago pasa desapercibido aunque lo haga bien."

RC05

F5 — Criterios eval.

"Conozco los criterios con los que se evalúa mi desempeño."  ← INVERTIR

RC06

F6 — Desmotivación

"La falta de reconocimiento me ha quitado motivación para esforzarme."






5.3 Dimensiones Mixtas

Presentes una vez por mes. Los ítems F2 usan ancla *"En el último mes..."* para detectar deterioro reciente. Los demás ítems sin ancla.



TV — Equilibrio Trabajo–Vida  |  Wc=9.3%  Wa=8.4%  |  MIXTA

Código

Faceta

Ítem (escala Likert 1–5)

TV01

F1 — Estado equilibrio

"Logro mantener un equilibrio razonable entre mi vida laboral y personal."  ← INVERTIR

TV02

F2 — Deterioro

"En el último mes, el trabajo ha invadido cada vez más mi tiempo personal."

TV03

F3 — Recuperación

"Tengo tiempo suficiente fuera del trabajo para descansar y recuperarme."  ← INVERTIR

TV04

F4 — Relaciones pers.

"Las exigencias del trabajo han afectado mis relaciones familiares o personales."

TV05

F5 — Disponibilidad

"Se espera que esté disponible para el trabajo fuera de mi horario laboral."

TV06

F6 — Perspectiva

"Creo que podré recuperar un mejor equilibrio entre trabajo y vida personal."  ← INVERTIR



CM — Compañerismo  |  Wc=8.3%  Wa=6.0%  |  MIXTA

Código

Faceta

Ítem (escala Likert 1–5)

CM01

F1 — Colaboración

"En mi equipo hay un ambiente de apoyo y colaboración genuina."  ← INVERTIR

CM02

F2 — Deterioro clima

"En el último mes, el ambiente entre colegas se ha vuelto más tenso o distante."

CM03

F3 — Confianza pares

"Confío en mis compañeros de trabajo cuando necesito su apoyo."  ← INVERTIR

CM04

F4 — Rivalidad

"Siento que hay competencia o rivalidad que afecta negativamente el trabajo en equipo."

CM05

F5 — Soledad

"Me siento solo o aislado en mi trabajo, aunque esté rodeado de personas."

CM06

F6 — Perspectiva

"Creo que las relaciones con mis colegas pueden mejorar con el tiempo."  ← INVERTIR



IT — Inseguridad en Condiciones  |  Wc=8.3%  Wa=6.0%  |  MIXTA

Código

Faceta

Ítem (escala Likert 1–5)

IT01

F1 — Estabilidad

"Me siento seguro respecto a la continuidad de mi trabajo."  ← INVERTIR

IT02

F2 — Incertidumbre

"En el último mes, ha habido incertidumbre sobre cambios en mis condiciones de trabajo."

IT03

F3 — Información

"Recibo información oportuna sobre cambios que pueden afectar mi trabajo."  ← INVERTIR

IT04

F4 — Impacto

"La incertidumbre sobre mi situación laboral me genera preocupación constante."

IT05

F5 — Condiciones mat.

"Las condiciones físicas y materiales de mi lugar de trabajo son adecuadas."  ← INVERTIR

IT06

F6 — Desamparo instit.

"Siento que si ocurrieran cambios que me afectaran, la organización no actuaría para protegerme."



CJ — Confianza y Justicia Org.  |  Wc=13.5%  Wa=9.6%  |  MIXTA

Código

Faceta

Ítem (escala Likert 1–5)

CJ01

F1 — Justicia

"Las decisiones que afectan a los trabajadores se toman de manera justa."  ← INVERTIR

CJ02

F2 — Deterioro conf.

"En el último mes, ha disminuido mi confianza en que la organización actúa con integridad."

CJ03

F3 — Transparencia

"La organización comunica con transparencia las decisiones que nos afectan."  ← INVERTIR

CJ04

F4 — Favoritismos

"Siento que hay favoritismos o tratos desiguales entre trabajadores."

CJ05

F5 — Compromiso

"La forma en que se toman las decisiones en esta organización ha afectado mi compromiso con ella."

CJ06

F6 — Expectativa

"Creo que esta organización tiene voluntad de mejorar sus prácticas de gestión."  ← INVERTIR






6. Reglas de Redacción del Banco

Estas reglas deben respetarse al expandir el banco o generar variantes para futuros ciclos:



Regla

Aplicación

Justificación

Ancla temporal diferenciada

Agudas: ventana quincenal explícita. Mixtas F2: 'En el último mes'. Crónicas: sin ancla.

Cada régimen captura la dinámica correcta según γ_c y γ_a del modelo

Primera persona desde la experiencia

Todos los ítems en 'yo' — 'tuve', 'sentí', 'noté', 'debí'

Reduce ambigüedad y aumenta especificidad de la respuesta

Una oración simple, sin subordinadas encadenadas

Máximo 25 palabras por ítem

Lectura rápida — el trabajador no debe releer para entender

Sin jerga técnica ni términos del modelo

Nunca usar IRC, IRA, IGR, CEAL-SM, psicosocial en el texto del ítem

El instrumento debe ser comprensible sin formación previa

Faceta única por ítem

Cada ítem mide exactamente una faceta de la dimensión

Evita ítems dobles que mezclan dos preguntas en una

Máximo 3 ítems protectores por dimensión (6 ítems)

CT: 2P. Resto: 2–3P.

Ratio protector/riesgo por dimensión en rango 33–50%

Distancia semántica mínima entre ítems del mismo banco

Ningún par de ítems de la misma dimensión debe sonar como paráfrasis del otro

La rotación solo cumple su propósito si los ítems son percibidos como distintos



7. Notas de Implementación

7.1 Inversión de escala

Los 26 ítems protectores deben invertirse antes de calcular cualquier score. La inversión es: score_final = 6 - score_original (para escala 1–5). Esta operación debe ocurrir en el backend — el trabajador nunca debe ver ni notar la inversión.



7.2 Alerta especial para VU

Si un trabajador responde Frecuentemente o Siempre en VU07 (síntomas físicos),

VU09 (pérdida de sentido) y VU12 (necesidad de ayuda no buscada) en la misma quincena,

el sistema debe activar una alerta diferenciada — no solo un score numérico.

Estos tres ítems en combinación pueden indicar crisis que requiere atención directa.



7.3 Reinicio del ciclo en el segundo semestre

Al iniciar el mes 7 del año laboral, el ciclo reinicia desde Q1-Mes1. La distancia mínima entre la primera aparición de un ítem (Q1-Mes1 del semestre 1) y su repetición (Q1-Mes1 del semestre 2) es de 6 meses. Esta distancia es cognitivamente segura: el trabajador no recordará el ítem como repetición y el contexto organizacional habrá cambiado lo suficiente para que la respuesta sea genuina.



7.4 Validación psicométrica pendiente (TRL4)

Este banco fue diseñado con criterios conceptuales y de coherencia con el modelo dinámico.

No ha sido validado psicométricamente con datos reales.

En la fase TRL4 se deberá verificar: consistencia interna por dimensión (α de Cronbach > 0.70),

correlación ítem-total, correlación entre ítems de la misma dimensión a lo largo del ciclo,

y correlación entre el score del micropulso y el score del CEAL-SM completo.



	Confidencial · Sistema VoxMi · Equipo técnico interno	Pág. 13