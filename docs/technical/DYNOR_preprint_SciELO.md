1
PREPRINT — Versión 1.0  |  SciELO Preprints  |  Manuscrito en evaluación por pares  |  Licencia CC-BY 4.0
Brechas de observabilidad en la vigilancia del riesgo psicosocial laboral en
América Latina: fundamentos para una arquitectura dinámica con
evidencia desde Chile
Observability gaps in psychosocial risk surveillance in Latin America: foundations for a
dynamic architecture with evidence from Chile
Lacunas de observabilidade na vigilância do risco psicossocial laboral na América Latina:
fundamentos para uma arquitetura dinâmica com evidências do Chile
Hary Francisco Donoso López
Investigador Independiente, Santiago, Chile
Magíster en Política y Gobierno, FLACSO Chile
Profesor de Historia y Geografía
ORCID: https://orcid.org/0009-0003-0429-2506
haryfran1@gmail.com
Fecha de depósito: 23 de marzo de 2026

2
DYNOR: Brechas de observabilidad en la vigilancia del riesgo psicosocial laboral
Preprint SciELO | v1.0
Resumo
Os sistemas de avaliação periódica do risco psicossocial laboral compartilham uma limitação que não é
psicométrica, mas arquitetônica: a função de agregação que produz o indicador organizacional destrói de
forma irreversível a informação espacial sobre o estado das unidades que o compõem,
independentemente da qualidade do instrumento e de sua frequência de aplicação. Este trabalho
recategoriza essa limitação: sua origem é espacial, não temporal, e responde a uma condição de
inobservabilidade no sentido formal da teoria dos sistemas dinâmicos —a organização não é observável a
partir da média de suas partes. O ciclo preventivo padrão na América Latina contempla avaliação,
intervenção e acompanhamento, mas a etapa de acompanhamento —que exige informação contínua
sobre o estado de cada unidade organizacional— carece de suporte técnico. Esse espaço vazio é o que
este trabalho propõe ocupar mediante o DYNOR (Dynamic Organizational Risk Surveillance
Framework), arquitetura de vigilância dinâmica contínua com granularidade de unidade organizacional,
construída sobre o Índice de Exposição Psicossocial como sensor de estado. Um experimento de
simulação baseado em agentes, calibrado com dados do CEAL-SM 2023 (N=768.505 trabalhadores
chilenos), demonstra que a lacuna existe, é quantificável e assume formas distintas segundo a
heterogeneidade organizacional. O marco é diretamente relevante para os sistemas normativos do Chile,
Colômbia, México, Peru, Argentina, Uruguai e Brasil, onde a obrigação de gestão do risco psicossocial
existe ou está em processo de implantação, mas a arquitetura técnica para sua vigilância contínua
permanece ausente.
Palavras-chave: Vigilância em Saúde; Saúde do Trabalhador; Riscos Psicossociais; Simulação Baseada em
Agentes; Observabilidade.
Abstract
Periodic psychosocial risk assessment systems share a limitation that is architectural rather than
psychometric: the aggregation function that produces the organizational indicator irreversibly destroys
spatial information about the state of the internal units composing it, regardless of instrument quality or
measurement frequency. This paper recategorizes that limitation: its origin is spatial, not temporal, and
reflects a formal condition of unobservability in dynamical systems theory —the organization is not
observable from the average of its parts. Standard preventive cycles in Latin America include
assessment, intervention, and follow-up, but the follow-up step —which requires continuous information
on the state of each organizational unit— lacks technical support. This paper proposes to occupy that
vacant space through DYNOR (Dynamic Organizational Risk Surveillance Framework), a continuous
dynamic surveillance architecture with organizational unit granularity, built on the Psychosocial
Exposure Index as a state sensor. An agent-based simulation experiment calibrated with CEAL-SM 2023
data (N=768,505 Chilean workers) demonstrates that the gap exists, is quantifiable, and takes distinct
forms depending on organizational heterogeneity. The framework is directly relevant for normative
systems in Chile, Colombia, Mexico, Peru, Argentina, Uruguay, and Brazil, where psychosocial risk
management obligations exist or are being established but the technical architecture for continuous
surveillance remains absent.

3
DYNOR: Brechas de observabilidad en la vigilancia del riesgo psicosocial laboral
Preprint SciELO | v1.0
Keywords: Epidemiological Surveillance; Occupational Health; Psychosocial Risk; Agent-Based Simulation;
Observability.
Resumen
Los sistemas de evaluación periódica del riesgo psicosocial laboral comparten una limitación que no es
psicométrica sino arquitectónica: la función de agregación que produce el indicador organizacional
destruye de manera irreversible la información espacial sobre el estado de las unidades que lo componen,
con independencia de la calidad del instrumento y de su frecuencia de aplicación. Este trabajo
recategoriza esa limitación: su origen es espacial, no temporal, y responde a una condición de
inobservabilidad en el sentido formal de la teoría de sistemas dinámicos —la organización no es
observable desde el promedio de sus partes. El ciclo preventivo estándar en América Latina contempla
evaluación, intervención y seguimiento, pero el paso de seguimiento —que exige información continua
sobre el estado de cada unidad organizacional— carece de soporte técnico. Ese espacio vacío es el que
este trabajo propone ocupar mediante DYNOR (Dynamic Organizational Risk Surveillance Framework),
arquitectura de vigilancia dinámica continua con granularidad de unidad organizacional, construida sobre
el Índice de Exposición Psicosocial como sensor de estado. Un experimento de simulación basado en
agentes, calibrado con datos del CEAL-SM 2023 (N=768.505 trabajadores chilenos), demuestra que la
brecha existe, es cuantificable y adopta formas distintas según la heterogeneidad organizacional. El
marco es directamente relevante para los sistemas normativos de Chile, Colombia, México, Perú,
Argentina, Uruguay y Brasil, donde la obligación de gestión del riesgo psicosocial existe o está en
proceso de implantación pero la arquitectura técnica para su vigilancia continua permanece ausente.
Palabras clave: Vigilância em Saúde; Saúde do Trabalhador; Riscos Psicossociais; Simulação Baseada em
Agentes; Observabilidade.

4
DYNOR: Brechas de observabilidad en la vigilancia del riesgo psicosocial laboral
Preprint SciELO | v1.0
1. Introducción
 El trabajo ocupa la mayor parte de la vida adulta activa de las personas. Las condiciones en que
ese trabajo se realiza —la carga que soportan quienes lo ejecutan, el reconocimiento que reciben, la
calidad del liderazgo bajo el que operan, el margen de control que tienen sobre sus propias tareas—
son determinantes primarios de la salud de las personas y de la capacidad productiva de las
organizaciones. Cuando esas condiciones se deterioran, el daño se acumula silenciosamente en
unidades que componen la organización. El problema central no es que ese deterioro eventualmente
produzca consecuencias visibles —las produce—. El problema es que los sistemas disponibles para
gestionarlo no pueden observarlo mientras ocurre.
 La asociación entre condiciones psicosociales del trabajo y daño en la salud mental de los
trabajadores está establecida con consistencia en la literatura: la evidencia acumulada muestra que la
exposición a alta demanda, bajo control y escaso reconocimiento multiplica entre 1,5 y 2,7 veces el
riesgo de trastornos mentales comunes.1,2,3 En Chile, la aplicación masiva del instrumento
CEAL-SM en 2023 sobre 768.505 trabajadores confirma esa gradiente en la propia fuerza laboral: la
proporción de trabajadores con indicadores de malestar mental pasa del 2,7% en nivel de exposición
bajo al 29,4% en nivel alto —un factor multiplicativo de 10,9×.19 El problema no es la magnitud del
riesgo ni la calidad de su medición. El problema es que los sistemas disponibles para gestionarlo no
pueden observar cómo ese riesgo cambia en las unidades específicas donde se origina, mientras
ocurre.
1.1 El contexto normativo
 América Latina ha construido durante la última década un corpus normativo progresivo en
materia de riesgo psicosocial laboral. Chile, Colombia y México cuentan con sistemas de evaluación
obligatoria consolidados; Perú, Argentina y Uruguay se encuentran en distintas etapas de desarrollo
normativo; Brasil incorporó los factores de riesgo psicosocial en su Norma Regulamentadora NR-1,
con vigencia plena desde mayo de 2026.4,5,6,7,8,9 Sin embargo, el diagnóstico multilateral encargado
por la Alianza del Pacífico en 2022 documentó que en todos los países analizados la actividad en los
lugares de trabajo busca el cumplimiento normativo sin gestión proactiva del riesgo.10 El gran
desafío irresuelto es la intervención en origen —y ese desafío tiene una dimensión técnica precisa
aún no formalizada: la imposibilidad de intervenir antes de que el daño ocurra sin información
continua sobre el estado de exposición en las unidades donde el deterioro se origina.
1.2 El problema de observabilidad
 Los instrumentos que los marcos normativos utilizan —CEAL-SM, Batería MINTRA Colombia,
NOM-035 México, HSE Management Standards— comparten un diseño común: producen una

5
DYNOR: Brechas de observabilidad en la vigilancia del riesgo psicosocial laboral
Preprint SciELO | v1.0
fotografía periódica del nivel promedio de exposición de la organización.1,2,3 Ese diseño es
apropiado para responder la pregunta que les corresponde: ¿en qué nivel de riesgo se encuentra esta
organización respecto a la norma poblacional? Sin embargo, ese mismo diseño los hace
estructuralmente incapaces de responder una pregunta diferente: ¿está cambiando el estado de
exposición en alguna unidad organizacional, en qué dirección, desde cuándo?
 La distinción es análoga a la diferencia entre un instrumento que mide el nivel de un embalse y
uno que detecta movimiento sísmico. Ambos son necesarios. Ninguno reemplaza al otro. Cuando la
función de agregación suma las respuestas de todos los trabajadores en un promedio organizacional,
destruye n-1 dimensiones de información espacial sobre el estado del sistema.14,15 Esa pérdida es
matemáticamente irreversible: no puede recuperarse aumentando la precisión del instrumento ni su
frecuencia de aplicación. La brecha de observabilidad es espacial, no temporal.
 Esta limitación tiene una dimensión normativa concreta. El ciclo preventivo estándar en la región
comprende evaluación, planificación, intervención, seguimiento y re-evaluación.10 El paso de
seguimiento exige monitorear si las medidas aplicadas producen cambios en las condiciones de
trabajo —función que requiere información continua sobre el estado de exposición por unidad
organizacional. Los instrumentos actuales no fueron diseñados para proveerla. El espacio entre la
intervención y la re-evaluación existe normativamente, pero está técnicamente vacío.
1.3 Objetivo del estudio
 Este artículo propone un marco conceptual para la vigilancia dinámica del riesgo psicosocial
organizacional construido sobre tres elementos articulados: la formalización del problema de
observabilidad como categoría analítica, el Índice de Exposición Psicosocial (IEP) como sensor de
estado organizacional, y DYNOR (Dynamic Organizational Risk Surveillance Framework) como
arquitectura de vigilancia continua con granularidad de unidad organizacional. La contribución es
epistemológica: este trabajo recategoriza el problema del monitoreo psicosocial —determinado por
la arquitectura del observador, no por sus propiedades de medición— y lo formaliza como condición
de inobservabilidad en el sentido de la teoría de sistemas dinámicos. La evidencia se genera desde el
sistema normativo chileno con alcance conceptual para cualquier organización que opere bajo
sistemas con la misma arquitectura de observación.
2. Marco conceptual
2.1 Los modelos del estrés laboral y su límite compartido
 Los modelos teóricos del estrés laboral son, antes que herramientas de medición, teorías sobre
cómo las estructuras organizacionales producen condiciones que dañan a las personas. El modelo

6
DYNOR: Brechas de observabilidad en la vigilancia del riesgo psicosocial laboral
Preprint SciELO | v1.0
Demanda-Control16 identifica que el riesgo emerge cuando la organización impone alta demanda sin
otorgar al trabajador control suficiente sobre su propio trabajo. El modelo Esfuerzo-Recompensa17
nombra el desequilibrio entre lo que el trabajador entrega y lo que recibe. El modelo JD-R18 integra
ambas tradiciones y amplía el análisis a los recursos organizacionales que pueden moderar ese
desequilibrio. Estos tres modelos constituyen la base teórica del corpus normativo regional: el
CEAL-SM, la Batería MINTRA, la NOM-035 y la NR-1 operacionalizan, con distintas
formulaciones, las mismas dimensiones que estos modelos identificaron.
 Sin embargo, los tres comparten un límite que la normativa heredó: fueron concebidos para
diagnosticar el nivel de exposición de una organización en un momento dado, no para vigilar cómo
ese nivel cambia dentro de unidades específicas a lo largo del tiempo. Ese límite no es una
deficiencia psicométrica corregible —es una consecuencia de la pregunta que los modelos se
plantearon. El CEAL-SM es un instrumento científicamente validado en sus propiedades
métricas;19,20 su limitación no está en lo que mide sino en la escala a la que opera: el promedio
organizacional. La pregunta sobre qué ocurre en las unidades que componen ese promedio requiere
una categoría analítica distinta.
2.2 Fundamento formal: la inobservabilidad del promedio
 La teoría de la observabilidad de sistemas dinámicos provee esa categoría.22 Un sistema es
observable si su estado interno puede ser reconstruido a partir de las mediciones disponibles.
Cuando la función de agregación reduce el estado de N unidades organizacionales a un único
indicador promedio, destruye n-1 dimensiones de información espacial.14,15 Esa pérdida es
matemáticamente irreversible y no puede ser recuperada por ninguna transformación posterior del
dato agregado, independientemente de la calidad del instrumento que lo produjo. Las
organizaciones, modeladas como sistemas dinámicos con heterogeneidad espacial interna, son
inobservables desde su promedio cuando el deterioro se concentra en una minoría de sus unidades.
 Esta condición de inobservabilidad no es abstracta: tiene una manifestación operacional precisa
en el ciclo preventivo. El seguimiento —el paso que exige verificar si las medidas aplicadas
producen cambios en las condiciones de trabajo— requiere información sobre el estado de cada
unidad organizacional en el tiempo. Esa información no existe en ningún sistema normativo de la
región. El espacio técnicamente vacío que la literatura identifica entre la intervención y la
re-evaluación12 es la consecuencia directa de operar sin observabilidad en el sentido formal del
término.
2.3 El IEP como sensor de estado organizacional

7
DYNOR: Brechas de observabilidad en la vigilancia del riesgo psicosocial laboral
Preprint SciELO | v1.0
 El Índice de Exposición Psicosocial (IEP) es un sensor de estado organizacional diseñado para
operar en ese espacio vacío. Su función no es describir el nivel de riesgo respecto a una norma
poblacional —esa es la función del CEAL-SM y sus equivalentes—. La función del IEP es estimar
el estado de exposición psicosocial de una unidad organizacional a partir de las señales que ese
estado produce en la experiencia colectiva de sus miembros, y detectar si ese estado está cambiando.
 El IEP operacionaliza siete dimensiones psicosociales mediante combinación lineal ponderada.
Los pesos fueron derivados de la correlación empírica entre cada dimensión y el criterio de mayor
discriminación clínica en el CEAL-SM 2023 (N=768.505 trabajadores chilenos), siguiendo la
validación psicométrica del instrumento.19,20 La métrica de vigilancia no es el nivel absoluto del IEP
sino su variación respecto al baseline interno de la propia unidad —estimado en los primeros tres
meses del ciclo— lo que permite detectar deterioro sin confundir una unidad estructuralmente
expuesta con una que está deteriorándose. La validación concurrente muestra correlación
IEP-GHQ-12 r=0,492 en la distribución poblacional chilena —gradiente que confirma la capacidad
discriminante del índice.
2.4 DYNOR: arquitectura y taxonomía funcional
 DYNOR (Dynamic Organizational Risk Surveillance Framework) articula el IEP en una
arquitectura de vigilancia continua que opera en tres niveles con funciones distintas. En el nivel
micro, el estado de cada trabajador evoluciona mediante la interacción entre un componente de
riesgo crónico —con semivida de 5,8 meses, que captura la acumulación de estresores estructurales
persistentes— y un componente de riesgo agudo —con semivida de 3,5 meses, que responde a
eventos contingentes.21,22 En el nivel meso, el IEP del centro de costo es la métrica primaria de
vigilancia: detecta el deterioro donde se origina. En el nivel macro, el IEP organizacional no replica
el diagnóstico del CEAL-SM —ese es el rol de los sistemas de Cuadrante I— sino que provee el
contexto sistémico para interpretar los cambios detectados en las unidades: es la relación entre el
estado de la unidad más afectada y el estado del conjunto la que define la forma y la magnitud de la
brecha de observabilidad.
 DYNOR se inscribe en la tradición de la vigilancia epidemiológica25,26 y la extiende al dominio
psicosocial organizacional a través de una taxonomía construida sobre dos dimensiones
independientes: la frecuencia de medición y la granularidad de la unidad de análisis. La frecuencia
distingue entre sistemas de evaluación periódica y sistemas de vigilancia continua.25 La
granularidad distingue entre sistemas que operan sobre el promedio organizacional y sistemas que
operan sobre unidades organizacionales específicas.11,14 La Figura 1 ilustra esta taxonomía.

8
DYNOR: Brechas de observabilidad en la vigilancia del riesgo psicosocial laboral
Preprint SciELO | v1.0
 Esta taxonomía ubica los sistemas normativos existentes en cuatro cuadrantes con sustento
verificable. Los sistemas periódicos con agregación organizacional —CEAL-SM, Batería
MINTRA, NOM-035, NR-1— comparten ese diseño por construcción normativa.4,5,6,9,19 Los
sistemas de mayor frecuencia sobre el mismo promedio organizacional —la NOM-035 en su ciclo
anual y el protocolo SUSESO de seguimiento trimestral en organizaciones con riesgo alto— no
resuelven la brecha espacial porque no modifican la granularidad: más fotografías del mismo
promedio no reconstruyen el estado de las unidades.6,19,12 El análisis periódico por unidad —que el
Manual CEAL-SM permite a través de las unidades de análisis TEA pero no exige— existe
técnicamente pero no forma parte del protocolo estándar en ningún sistema de la región.10,19 El
cuarto cuadrante —vigilancia continua con granularidad de unidad— es el espacio que DYNOR
propone ocupar: el único que satisface simultáneamente los dos requisitos de observabilidad.15,22
Las cuatro categorías son complementarias entre sí; la evaluación diagnóstica periódica y la
vigilancia dinámica continua responden preguntas distintas que requieren arquitecturas distintas.

9
DYNOR: Brechas de observabilidad en la vigilancia del riesgo psicosocial laboral
Preprint SciELO | v1.0
Figura 1. Taxonomía de sistemas de vigilancia del riesgo psicosocial laboral: frecuencia de medición × granularidad de la
unidad de análisis. Los cuadrantes I y II operan sobre el promedio organizacional; el cuadrante III es periódico por unidad
(posible pero no normativo); el cuadrante IV —DYNOR— es el único que satisface los dos requisitos de observabilidad
(Kalman, 1960; 1963).
3. Métodos
3.1 Diseño del estudio
Figura 3. Ciclo bienal de 24 meses del Protocolo SUSESO/MINSAL y posición operativa de DYNOR. El CEAL-SM
opera en t=0 y t=24. DYNOR estima el baseline en los meses 1-3 y opera activamente en los meses 9-21, ocupando el
espacio técnicamente vacío del seguimiento normativo.
 Este es un simulation study con calibración empírica. La justificación metodológica es doble:
inducir deterioro psicosocial deliberado en trabajadores reales es éticamente inadmisible, y la
literatura establece la simulación calibrada como metodología estándar para evaluar sistemas de
vigilancia antes de su implementación en campo.27,28,29
 El experimento simula el ciclo bienal de 24 meses establecido por el Protocolo de Vigilancia de
Riesgos Psicosociales en el Trabajo (MINSAL, 2017).4 En ese ciclo, el CEAL-SM se aplica en el
mes 0 —estableciendo el diagnóstico inicial— y en el mes 24 —produciendo el diagnóstico de
cierre sobre el que el sistema normativo emite o no alerta—. Los meses intermedios constituyen el
espacio técnicamente vacío descrito en §1.2: normativamente existen como período de seguimiento,
pero ningún instrumento provee información sobre lo que ocurre en las unidades organizacionales
durante ese intervalo. DYNOR opera precisamente en ese espacio: los meses 1 a 3 estiman el
baseline interno de cada unidad, y el período operativo activo comprende los meses 9 a 21.
 El experimento adopta un diseño factorial completo: 2 tipos organizacionales × 5 patrones de
deterioro × 100 semillas Monte Carlo independientes = 1.000 simulaciones. El estudio formula
cuatro hipótesis confirmatorias declaradas a priori. H1: DYNOR produce tasas de detección

10
DYNOR: Brechas de observabilidad en la vigilancia del riesgo psicosocial laboral
Preprint SciELO | v1.0
diferenciales respecto al benchmark normativo bienal en escenarios de deterioro concentrado en una
minoría de unidades. H2: el efecto de dilución espacial es cuantificable mediante el Ratio de
Dilución Espacial (RDE = ΔIEP_max / ΔIEP_org) y proporcional al porcentaje de la fuerza laboral
en las unidades afectadas. H3: el deterioro distribuido uniformemente produce convergencia entre
sistemas —control positivo—. H4: DYNOR no genera señal sostenida en ausencia de deterioro
estructural real, con especificidad ≥ 95%. Dos hipótesis exploratorias se declaran a priori: H2e
(eventos que ocurren y se resuelven dentro del intervalo bienal sin dejar huella en t=24) y H4e
(deterioro que se desplaza entre unidades produciendo divergencia intra-organizacional).
3.2 Calibración del IEP
 El IEP operacionaliza siete dimensiones del CEAL-SM mediante combinación lineal ponderada.
Los pesos fueron derivados de la correlación empírica entre cada dimensión y el criterio de mayor
discriminación clínica en el CEAL-SM 2023 (N=768.505): la dimensión Violencia y Acoso, que en
la validación psicométrica del instrumento muestra la asociación más alta con malestar mental
(GHQ-12, η²=0,27; Pérez Franco et al., 2022).19,20 Pesos resultantes: VU=0,486; RC=0,418;
CJ=0,403; TV=0,348; CT=0,346; EM=0,313; QL=0,287. Los umbrales de clasificación se derivan
de la distribución individual CEAL-SM 2023: P70=2,371 (umbral de alerta) y P85=2,615 (umbral
crítico). La alerta DYNOR se confirma cuando ΔIEP_max ≥ 0,05 en al menos dos meses
consecutivos. La coherencia de la calibración se verificó en el Paso 0: el estado estacionario de
ambos tipos organizacionales corresponde al nivel CEAL-SM esperado por diseño (OrgA→Bajo;
OrgB→Medio).
3.3 Arquitectura del modelo (extracto protocolo ODD)
 El modelo sigue el protocolo ODD 202030 en tres niveles. El nivel micro describe la dinámica de
cada agente mediante dos componentes de estado con semividas distintas, derivadas de la literatura
sobre estrés crónico y respuesta aguda:21,22
RC(i,t+1) = clip[(1−γ_c)·RC(i,t) + α·C_c(i,t) − β·M(i,t) + ε_c, 0, 1]
RA(i,t+1) = clip[(1−γ_a)·RA(i,t) + α·C_a(i,t) − β·M(i,t) + ε_a, 0, 1]
 Parámetros calibrados: γ_c=0,12 (semivida ≈5,8 meses; Wheaton, 201021); γ_a=0,20 (semivida
≈3,5 meses; Lazarus & Folkman, 198433); α=0,08 (tasa de acumulación; Bakker & Demerouti,
200718); β=0,10 (sensibilidad a mitigación). Las perturbaciones estocásticas ε reproducen la
estructura de covarianza inter-dimensional del CEAL-SM 2023 mediante seis factores latentes
calibrados (MAE=0,155 contra la matriz empírica con correlación media r=0,470).
 El experimento utiliza dos tipos organizacionales que representan los extremos del espacio de
heterogeneidad relevante. OrgA: 80 trabajadores distribuidos en tres centros con distribución

11
DYNOR: Brechas de observabilidad en la vigilancia del riesgo psicosocial laboral
Preprint SciELO | v1.0
sesgada [15, 15, 50], nivel inicial Bajo, sin sindicato. OrgB: 215 trabajadores en cinco centros [25,
25, 60, 55, 50], nivel inicial Medio, con sindicato. La distribución asimétrica garantiza dilución
estructural: en el patrón de deterioro concentrado, las unidades afectadas representan el 37,5%
(OrgA) y el 23,3% (OrgB) de la dotación.
3.4 Patrones de deterioro
 Los cinco patrones cubren el espacio de hipótesis. P1 (concentrado, confirmatorio — H1/H2):
deterioro crónico sostenido en la minoría de centros durante los meses 9-21. P2 (shock, exploratorio
— H2e): evento agudo intenso en meses 9-14 con recuperación parcial; permite examinar deterioro
que no persiste hasta el corte bienal. P3 (distribuido, confirmatorio — H3): deterioro simultáneo en
todos los centros; control positivo. P4 (migratorio, exploratorio — H4e): mejora en centros
intervenidos con deterioro emergente en otros; examina divergencia intra-organizacional. P5 (ruido,
confirmatorio — H4): fluctuación estocástica sin deterioro estructural inducido; establece la
especificidad del detector.
3.5 Benchmark normativo y análisis estadístico
 El benchmark reproduce la arquitectura del Protocolo SUSESO:31 aplicación en el mes 24 con
alerta si IEP_org ≥ P70=2,371. Opera completamente ciego entre t=0 y t=24. La separación perfecta
en los patrones P1 y P2 de OrgA hace inapropiado el ANOVA; se usa la prueba exacta de Fisher
para las tablas de contingencia 2×2 y la prueba binomial exacta para evaluar superioridad sobre el
detector aleatorio. Los intervalos de confianza para proporciones usan el método Wilson. El análisis
de sensibilidad paramétrica sigue el método de Morris32 con r=20 trayectorias, evaluando α, γ_c, el
umbral de alerta y la ventana de consecutividad como parámetros, y el mes de primera detección
DYNOR como variable objetivo. El código fuente y los datos del experimento están disponibles en
https://github.com/haryfran1-ops/DYNOR. El uso de herramientas de inteligencia artificial
generativa se declara en la sección Declaraciones.
4. Resultados
4.1 Plausibilidad del modelo
 La calibración del ABM produce un error absoluto medio de 0,155 contra la matriz de
correlaciones inter-dimensional del CEAL-SM 2023 (correlación media empírica r=0,470;
N=768.505). Las dimensiones relacionales —Reconocimiento, Confianza y Justicia,
Vulnerabilidad, Calidad de Liderazgo— presentan correlación media simulada vs. empírica de
0,741; las dimensiones de carga —Carga de Trabajo, Exigencias Emocionales, Equilibrio
Trabajo-Vida— de 0,612.

12
DYNOR: Brechas de observabilidad en la vigilancia del riesgo psicosocial laboral
Preprint SciELO | v1.0
 La coherencia de la calibración se verificó mediante validación cruzada (Paso 0): el estado
estacionario en condiciones nominales produce, para OrgA, un IEP organizacional de 1,947
—clasificado como Bajo, coherente con el nivel esperado por diseño—; y para OrgB, un IEP
organizacional de 2,381 —clasificado como Medio, coherente con el diseño—. Ambas validaciones
se aprobaron antes de ejecutar el experimento principal.
4.2 Detección diferencial: las dos formas de brecha
 Los diez escenarios construyen un argumento sobre la arquitectura del observador. El hallazgo
central no es que DYNOR detecta antes —eso sería consecuencia aritmética de cualquier sistema de
mayor frecuencia— sino que la brecha de detección persiste porque tiene origen espacial y adopta
dos formas distintas según el nivel de riesgo inicial de la organización.
 En OrgA (nivel inicial Bajo, ρ=37,5% de la dotación en las unidades afectadas), DYNOR detecta
el deterioro concentrado en el 100% de las simulaciones desde el mes 11 (IC Wilson 95%: [96,3%,
100%]), mientras el benchmark bienal llega al mes 24 sin emitir alerta en ninguna semilla (p exacta
de Fisher=1,10×10-59; RDE mediano=2,56×, IC [2,41, 2,74]). El deterioro era real, continuo y
medible; no era invisible por falta de datos sino porque el instrumento opera en la escala
organizacional. Esta es la brecha existencial: el sistema normativo no puede ver lo que ocurre.
 En OrgB (nivel inicial Medio, ρ=23,3%), el benchmark sí detecta —porque el nivel
organizacional ya supera el umbral P70— pero no puede localizar el origen ni cuantificar su
concentración. DYNOR detecta en el 100% de las simulaciones con un RDE mediano de 4,11× (IC
[3,83, 4,45]): la unidad más afectada se deteriora más de cuatro veces más rápido que el promedio.
Esta es la brecha de granularidad: el sistema normativo detecta que algo ocurre pero no puede
decir dónde ni cuánto.
 El patrón P3 —deterioro distribuido uniformemente en todas las unidades— produce
convergencia en ambos tipos: RDE≈1,0, ambos sistemas detectan en el 100% de las simulaciones.
Este control positivo confirma por inversión que la brecha es espacial: desaparece exactamente
cuando desaparece la heterogeneidad que la genera. La Tabla 1 y la Figura 2 resumen los resultados
de detección.
 Los patrones exploratorios muestran resultados coherentes con el marco teórico. En P2 (shock
con recuperación parcial): OrgA×P2 DYNOR=100%, CEAL=0%, RDE=2,21×; OrgB×P2
DYNOR=100%, CEAL=100%, RDE=3,47×. En P4 (migratorio): ambos tipos presentan
DYNOR=100% y CEAL=100%, con RDE de 1,24× y 2,35× respectivamente.
Tabla 1. Resultados comparativos DYNOR vs. benchmark normativo bienal (n=100 semillas por condición — patrones
confirmatorios)

13
DYNOR: Brechas de observabilidad en la vigilancia del riesgo psicosocial laboral
Preprint SciELO | v1.0
Tipo
Patrón
Hip.
Tipo brecha
DYNOR%
CEAL%
RDE mediano [IC 95%]
Ventana
p Fisher
OrgA
P1 — concentrado
H1/H2
Existencial
100%
0%
2,56× [2,40; 2,73]
13 m
1,10×10■■■
OrgA
P3 — distribuido
H3
Convergencia
100%
100%
1,04× [0,93; 1,18]
—
—
OrgA
P5 — ruido
H4
Control negativo
4%
0%
—
—
Espec. 96% a
OrgB
P1 — concentrado
H1/H2
Granularidad
100%
100%
4,11× [3,83; 4,45]
13 m
— b
OrgB
P3 — distribuido
H3
Convergencia
100%
100%
1,01× [0,92; 1,17]
—
—
OrgB
P5 — ruido
H4
Control negativo
5%
95% c
—
—
Espec. 95% a
OrgA: nivel inicial Bajo (IEP_org=1,95; 80 trab.; 3 centros de costo [15,15,50]). OrgB: nivel inicial Medio (IEP_org=2,38; 215
trab.; 5 centros [25,25,60,55,50]). RDE: Ratio de Dilución Espacial = ΔIEP_max / ΔIEP_org. Ventana: meses de anticipación de
DYNOR respecto al corte CEAL-SM t=24. IC 95% método Wilson.
a Especificidad formal: p binomial exacta < 10■²². b OrgB×P1: ambos detectan (brecha granularidad); estadística relevante es
RDE=4,11×. c OrgB×P5: CEAL=95% por nivel basal sobre P70; no es falsa alarma.
Figura 2. Trayectorias del IEP máximo (ΔIEP_max) y organizacional (ΔIEP_org) en los patrones confirmatorios a lo
largo del ciclo bienal. Panel superior: OrgA. Panel inferior: OrgB. Columnas: P1 (concentrado), P3 (distribuido), P5
(ruido). Línea continua: ΔIEP_max; línea discontinua: ΔIEP_org; línea punteada: umbral alerta DYNOR (0,05). Banda
gris: período operativo meses 9-21. n=100 semillas; mediana.
4.3 Cuantificación del efecto de dilución y predictor de la forma de brecha
 La forma que adoptará la brecha puede anticiparse antes de que el deterioro ocurra. La distancia
entre el IEP organizacional en t=0 y el umbral normativo P70 —denominada Δ_P70_t0— predice
determinísticamente la forma de la brecha: cuando Δ_P70_t0 es positivo (la organización parte bajo
el umbral), el deterioro concentrado produce brecha existencial; cuando es negativo (la organización

14
DYNOR: Brechas de observabilidad en la vigilancia del riesgo psicosocial laboral
Preprint SciELO | v1.0
ya supera el umbral), produce brecha de granularidad. Esta concordancia se verificó en el 100% de
las 100 semillas para ambos tipos organizacionales.
 El RDE cuantifica la magnitud. En OrgA×P1, ΔIEP_max alcanza 0,256 al mes 24 mientras
ΔIEP_org acumula 0,100 —el promedio absorbe el 61% de la señal del centro más afectado. En
OrgB×P1 la proporción de la fuerza laboral afectada es menor (23,3% frente a 37,5%), lo que
produce un RDE mayor: el deterioro está más concentrado en relación con la masa organizacional
que lo diluye. El mecanismo es estructural: el RDE es función exclusiva de la heterogeneidad
espacial, no de la magnitud del deterioro ni de la calidad del instrumento.
Figura 4. Boxplot del Ratio de Dilución Espacial (RDE) por tipo organizacional y patrón de deterioro (n=100 semillas).
OrgA: brecha existencial con RDE mediano 2,56× (P1). OrgB: brecha de granularidad con RDE mediano 4,11× (P1). El
patrón P3 (distribuido) produce convergencia en ambos tipos (RDE≈1,0). P5 (ruido): varianza alta — ausencia de señal
estructural.
4.4 Especificidad y control negativo
 El patrón P5 —fluctuación estocástica sin deterioro estructural inducido— establece la
especificidad del detector. DYNOR no emite alerta sostenida en el 96% de las simulaciones en
OrgA (p binomial exacta=3,22×10-24) y en el 95% en OrgB (p=6,26×10-23). En OrgB, el
benchmark emite alerta en el 95% de las simulaciones del patrón P5 —no porque detecte deterioro
sino porque el nivel organizacional basal de OrgB supera el umbral P70 por diseño. Esta asimetría
ilustra una propiedad adicional de DYNOR: al operar con variación relativa respecto al baseline
propio, no confunde el nivel estructural de riesgo con el deterioro dinámico.
4.5 Sensibilidad paramétrica y ventana de anticipación

15
DYNOR: Brechas de observabilidad en la vigilancia del riesgo psicosocial laboral
Preprint SciELO | v1.0
 El análisis de Morris32 identifica el umbral de alerta (Δexposición_alerta) como parámetro de
influencia alta sobre el mes de primera detección DYNOR (µ*=3,85), con influencia
aproximadamente seis veces mayor que el siguiente parámetro (N_consecutivos, µ*=0,667). El
parámetro α presenta influencia alta sobre el estado interno (µ*=8,57), mientras γ_c muestra
influencia baja sobre la detección (µ*=0,00). Esto es conceptualmente coherente: la detección opera
sobre la variación observada de la exposición, no sobre el estado interno de los componentes
dinámicos, lo que la hace robusta a la incertidumbre en los parámetros del ABM.
 La ventana de anticipación de DYNOR respecto al corte normativo bienal presenta una mediana
de 13 meses (IQR: [13, 13]) en los patrones P1 y P2, con varianza nula en las 100 semillas. El valor
de esos 13 meses no es administrativo sino clínico y económico. La evidencia acumulada establece
que la exposición sostenida a condiciones psicosociales adversas multiplica entre 1,5 y 2,7 veces el
riesgo de trastornos mentales comunes, con consecuencias que se despliegan en tres planos
simultáneos:1,2,3 el daño en la salud de los trabajadores de las unidades afectadas —malestar que
escala hacia sintomatología clínica y cronicidad—; la pérdida de capacidad productiva de esas
unidades —ausentismo, presentismo y deterioro de la calidad del trabajo—; y la transferencia de ese
costo al sistema de protección social, que lo financia cuando ya no es evitable. Sin observabilidad
dinámica, la organización no puede intervenir en el origen porque no sabe dónde está ese origen. El
deterioro avanza, cruza el umbral clínico en las personas, y llega al sistema de salud y al sistema de
seguridad social como un costo que la prevención habría podido evitar. La brecha de observabilidad
no es un problema técnico de medición —es el mecanismo estructural por el cual ese costo se paga
siempre tarde, y por el cual la intervención en origen que los sistemas normativos de la región
declaran como objetivo permanece técnicamente inaccesible sin observabilidad dinámica.
5. Discusión
5.1 Arquitectura del observador, no velocidad de medición
 El hallazgo central no es que DYNOR emite alertas antes que el benchmark —eso sería
consecuencia aritmética de cualquier sistema de mayor frecuencia—. El hallazgo es que la brecha
persiste independientemente de la frecuencia porque tiene origen espacial, y que adopta formas
distintas según la heterogeneidad de la organización. En OrgA, el sistema normativo no puede ver lo
que ocurre: la brecha es existencial. En OrgB, lo detecta pero no puede localizarlo ni cuantificar su
concentración: la brecha es de granularidad. Ambas formas tienen el mismo origen —la función de
agregación operando sobre un sistema con heterogeneidad espacial interna— pero consecuencias
prácticas distintas para la gestión.

16
DYNOR: Brechas de observabilidad en la vigilancia del riesgo psicosocial laboral
Preprint SciELO | v1.0
 El patrón P3 —deterioro distribuido uniformemente— lo confirma por inversión: cuando la
heterogeneidad desaparece, ambos sistemas convergen y el RDE colapsa a 1,0. La diferencia entre
DYNOR y el benchmark no está en cuándo mide sino en qué puede ver dada su arquitectura. Esta es
la contribución epistemológica del paper: el problema del monitoreo psicosocial organizacional no
es de precisión ni de frecuencia —es de observabilidad en el sentido formal del término.
 Un corolario de los resultados refuerza esta conclusión: la forma que adoptará la brecha puede
anticiparse antes de que el deterioro ocurra. El predictor Δ_P70_t0 clasifica determinísticamente la
forma de la brecha con concordancia del 100% en las 100 semillas. Esto implica que la
vulnerabilidad a cada tipo de brecha es una propiedad estructural de la organización, no un resultado
contingente del deterioro.
5.2 La taxonomía y sus implicancias
 Los resultados proveen evidencia empírica para la taxonomía propuesta en §2.4. El cuadrante de
mayor frecuencia con igual escala de agregación —NOM-035 anual, CEAL-SM bajo prescripción
trimestral— no resuelve la brecha espacial porque no modifica la granularidad: más fotografías del
mismo promedio no reconstruyen el estado de las unidades. Los resultados de OrgA×P1 ilustran
exactamente la condición que Nielsen y Randall12 identificaron: las intervenciones diseñadas sin
información sobre la unidad donde el deterioro ocurre operan sobre un diagnóstico que no puede
orientarlas.
 El cuadrante de análisis periódico por unidad —técnicamente posible según el Manual
CEAL-SM pero no normativo en ningún sistema de la región— habría reducido parcialmente la
brecha existencial, pero no la habría eliminado: sin continuidad temporal, el deterioro que ocurre y
se resuelve dentro del intervalo bienal permanece invisible. Solo la combinación de continuidad
temporal y granularidad de unidad —el cuarto cuadrante que DYNOR ocupa— satisface
simultáneamente los dos requisitos de observabilidad.
5.3 Alcance regional y oportunidad de gestión
 El marco conceptual es pertinente para cualquier sistema que opere bajo la arquitectura que este
trabajo examina. América Latina define ese espacio con precisión: siete países con obligaciones de
gestión del riesgo psicosocial activas o inminentes, todos con la misma limitación estructural.10 El
diagnóstico multilateral de la región nombró el problema —cumplimiento normativo sin gestión
proactiva— sin disponer de la categoría analítica que lo formalizara.10 La brecha de observabilidad
es esa categoría.
 La ventana de anticipación de 13 meses no es solo un resultado empírico: es la medida del
espacio de gestión que la observabilidad dinámica abre. En ese intervalo, la organización puede

17
DYNOR: Brechas de observabilidad en la vigilancia del riesgo psicosocial laboral
Preprint SciELO | v1.0
intervenir sobre las condiciones del trabajo en las unidades afectadas —antes de que el deterioro
cruce el umbral clínico en las personas, antes de que se transfiera como costo al sistema de salud y
al sistema de protección social—. Esa capacidad de intervención en origen es exactamente lo que el
diagnóstico multilateral declaró como el gran desafío irresuelto de la región.10 Brasil representa el
caso de urgencia más inmediata: la NR-1 actualizada exige monitoreo continuo de la eficacia de las
medidas de control con vigencia plena desde mayo de 20269 —función que ningún sistema
normativo actual puede proveer técnicamente.
5.4 El CEAL-SM: instrumento válido, limitación arquitectónica
 Una precisión necesaria para evitar una lectura incorrecta de este trabajo: los resultados no
cuestionan la calidad psicométrica del CEAL-SM ni de sus equivalentes regionales. El CEAL-SM
tiene validación rigurosa —CFI=0,993, RMSEA=0,028, N=1.942, sin funcionamiento diferencial
por sexo ni ocupación20— y sus dimensiones discriminan de manera significativa el estado de salud
mental de los trabajadores en toda su distribución. La limitación que este trabajo formaliza no está
en lo que el instrumento mide sino en la escala a la que opera: el promedio organizacional. Esa
escala es apropiada para su función diagnóstica normativa —determinar el nivel de riesgo de la
organización respecto a una norma poblacional—. Lo que no puede producir es información sobre la
dinámica interna de las unidades que componen ese promedio, independientemente de con qué
precisión mida el estado agregado. El instrumento y la arquitectura de vigilancia son decisiones
independientes; mejorar uno no resuelve las limitaciones de la otra.
5.5 Limitaciones y agenda de investigación
 Los resultados deben interpretarse dentro de los límites del diseño de simulación calibrado. La
primera limitación es la ausencia de validación longitudinal: los parámetros α y γ_c fueron
derivados de datos transversales del CEAL-SM 2023 y requieren verificación con datos de
seguimiento. La segunda es que el experimento utiliza tipos organizacionales discretos —dos puntos
en el espacio continuo de heterogeneidad—; la generalización requiere variación paramétrica que
cubra ese espacio de manera sistemática. La tercera concierne al ciclo de inicialización: en
implementación real, los resultados del CEAL-SM t=0 desagregados por unidad alimentarían la
capa de inicialización del sistema, incorporando la heterogeneidad diagnóstica real de cada
organización.
 La cuarta limitación es ética y constituye la condición de legitimidad del sistema: la captura de
información continua sobre la experiencia de trabajo de personas en contextos marcados por
asimetría de poder requiere un marco de gobernanza que resuelva el consentimiento informado, el
acceso diferenciado a los resultados y los mecanismos de auditoría independiente. La agenda de

18
DYNOR: Brechas de observabilidad en la vigilancia del riesgo psicosocial laboral
Preprint SciELO | v1.0
investigación tiene tres prioridades: validación longitudinal del IEP con seguimiento de 12 a 24
meses en organizaciones reales; replicación con múltiples configuraciones organizacionales; y
diseño del marco de gobernanza ética como condición previa a cualquier implementación.
6. Conclusiones
 Los instrumentos de evaluación periódica del riesgo psicosocial organizacional comparten una
arquitectura que los hace estructuralmente incapaces de detectar deterioro concentrado en unidades
específicas. Esta incapacidad no es un defecto corregible —es la consecuencia inevitable de operar
con el promedio organizacional como unidad de análisis en sistemas con heterogeneidad espacial
interna. El experimento demuestra que esa brecha toma dos formas según el punto de partida de la
organización: cuando el nivel inicial está por debajo del umbral normativo, el deterioro concentrado
es completamente invisible para el benchmark bienal —brecha existencial, RDE=2,56×—; cuando
ya supera ese umbral, el benchmark detecta que algo ocurre pero no puede localizar ni cuantificar su
concentración —brecha de granularidad, RDE=4,11×—. En ambos casos, el efecto de dilución
opera con la misma inevitabilidad matemática. El deterioro distribuido uniformemente, en cambio,
produce convergencia —lo que confirma por inversión que la brecha es espacial y desaparece
exactamente cuando desaparece la heterogeneidad que la genera. Un hallazgo adicional refuerza la
naturaleza estructural del problema: la forma de la brecha puede anticiparse desde el estado
organizacional inicial, antes de que el deterioro ocurra.
 La respuesta no es un instrumento más preciso ni más frecuente —es una recategorización del
problema. El monitoreo del riesgo psicosocial requiere dos arquitecturas complementarias: la
evaluación diagnóstica periódica, que determina el nivel de riesgo organizacional respecto a una
norma poblacional, y la vigilancia dinámica continua con granularidad de unidad, que detecta cómo
ese nivel cambia en las unidades específicas mientras ocurre. La primera función es irreemplazable
para la regulación; la segunda es la que hace posible la intervención en origen. Los instrumentos
existentes cubren legítimamente el primer territorio. DYNOR propone ocupar el segundo —el
espacio que ninguno cubría.
 La contribución es epistemológica: el problema del monitoreo psicosocial organizacional ha sido
abordado como problema de velocidad o de precisión cuando es un problema de observabilidad
—determinado por la arquitectura del observador, no por sus propiedades de medición. Formular el
problema correctamente es el primer paso para resolverlo. Resolverlo significa algo concreto:
trabajadores cuyo deterioro puede ser visto antes de que produzca daño en su salud y en su
capacidad de trabajo; organizaciones que pueden intervenir sobre las condiciones del trabajo antes
de que el costo se transfiera al sistema de salud y al sistema de protección social; y empleadores que

19
DYNOR: Brechas de observabilidad en la vigilancia del riesgo psicosocial laboral
Preprint SciELO | v1.0
pueden ejercer una responsabilidad preventiva que hoy es declarada normativamente pero
técnicamente inaccesible. Eso es exactamente lo que el diagnóstico multilateral de la región declaró
como el gran desafío irresuelto10 —y lo que DYNOR propone resolver.
Referencias
1. Leka S, Griffiths A, Cox T. Work organization and stress. Geneva: WHO; 2003.
2. Eurofound; ILO. Working conditions in a global perspective. Luxembourg: EU Publications;
2019.
3. Stansfeld S, Candy B. Psychosocial work environment and mental health. Scand J Work Environ
Health. 2006;32(6):443-62.
4. Ministerio de Salud de Chile. Resolución N°1433: Protocolo de Vigilancia de Riesgos
Psicosociales. Santiago: MINSAL; 2017.
5. Ministerio de Trabajo de Colombia. Resolución 2646 de 2008. Bogotá: MINTRABAJO; 2008.
6. STPS México. NOM-035-STPS-2018: Factores de riesgo psicosocial en el trabajo. Ciudad de
México: STPS; 2018.
7. MTPE Perú. Ley N°29783 de Seguridad y Salud en el Trabajo. Lima: MTPE; 2012.
8. SRT Argentina. Resolución SRT N°1552/2012. Buenos Aires: SRT; 2012.
9. MTE Brasil. Portaria N°1.419/2024: Inclusão de fatores de risco psicossociais na NR-1. Brasília:
MTE; 2024.
10. OIT; Alianza del Pacífico. Diagnóstico de la gestión de riesgos psicosociales: Chile, Colombia,
México, Perú, Argentina y Uruguay. Santiago: OIT/APIMS; 2022.
11. James LR, Demaree RG, Wolf G. Estimating within-group interrater reliability. J Appl Psychol.
1984;69(1):85-98.
12. Nielsen K, Randall R. Opening the black box: evaluating organizational-level interventions. Eur
J Work Organ Psychol. 2013;22(5):601-17.
13. Dollard MF, Bakker AB. Psychosocial safety climate as a precursor. J Occup Organ Psychol.
2010;83(3):579-98.
14. Chan D. Functional relations among constructs at different levels of analysis. J Appl Psychol.
1998;83(2):234-46.
15. Kalman RE. On the general theory of control systems. IFAC Proc Vol. 1960;1(1):491-502.
16. Karasek RA. Job demands, job decision latitude, and mental strain. Adm Sci Q.
1979;24(2):285-308.

20
DYNOR: Brechas de observabilidad en la vigilancia del riesgo psicosocial laboral
Preprint SciELO | v1.0
17. Siegrist J. Adverse health effects of high-effort/low-reward conditions. J Occup Health Psychol.
1996;1(1):27-41.
18. Bakker AB, Demerouti E. The Job Demands-Resources model: state of the art. J Manag
Psychol. 2007;22(3):309-28.
19. Superintendencia de Seguridad Social. Manual CEAL-SM/SUSESO 2023. Santiago: SUSESO;
2023.
20. Pérez Franco JM, Candia Tapia M, Cea Araya K. New CEAL-SM/SUSESO Work Environment
Assessment Questionnaire. Rev Chil Salud Pública. 2022;22(2).
21. Wheaton B. Chronic stress and mental health. En: Advances in the conceptualization of the
stress process. New York: Springer; 2010. p. 3-74.
22. Kalman RE. Mathematical description of linear dynamical systems. J Soc Ind Appl Math Ser A
Control. 1963;1(2):152-92.
23. Stacey RD. Complex responsive processes in organizations. London: Routledge; 2001.
24. Holland JH. Complexity: a very short introduction. Oxford: Oxford University Press; 2014.
25. Thacker SB, Berkelman RL. Public health surveillance in the United States. Epidemiol Rev.
1988;10:164-90.
26. Brownson RC, Baker EA, Leet TL, Gillespie KN. Evidence-based public health. 2nd ed. New
York: Oxford University Press; 2011.
27. Grimm V, et al. The ODD protocol: a review and first update. Ecol Model.
2010;221(23):2760-8.
28. Bonabeau E. Agent-based modeling: methods and techniques. Proc Natl Acad Sci USA. 2002;99
Suppl 3:7280-7.
29. Epstein JM. Why model? J Artif Soc Soc Simul. 2008;11(4):12.
30. Grimm V, Railsback SF. Individual-based modeling and ecology. Princeton: Princeton
University Press; 2005.
31. SUSESO. Circular N°3549: Manual del método CEAL-SM SUSESO. Santiago: SUSESO;
2020.
32. Morris MD. Factorial sampling plans for preliminary computational experiments.
Technometrics. 1991;33(2):161-74.
33. Lazarus RS, Folkman S. Stress, appraisal, and coping. New York: Springer; 1984.
Declaraciones

21
DYNOR: Brechas de observabilidad en la vigilancia del riesgo psicosocial laboral
Preprint SciELO | v1.0
Conflicto de intereses: El autor declara no tener conflicto de intereses.
Financiamiento: Investigación independiente sin financiamiento externo.
Disponibilidad de datos: El código de simulación y los datos del experimento están disponibles en
el repositorio público: https://github.com/haryfran1-ops/DYNOR
Colaboradores: H.F. Donoso López fue el único autor y fue responsable de la concepción del
estudio, el desarrollo del modelo, el análisis de los datos, la redacción y la aprobación final del
manuscrito. Herramientas de inteligencia artificial generativa (Claude, Anthropic) fueron utilizadas
como apoyo a la estructuración, revisión y refinamiento del texto escrito. El autor es íntegramente
responsable del contenido intelectual y la integridad científica del trabajo.
Nota de preprint: Este documento es un preprint no revisado por pares. No debe utilizarse para
tomar decisiones clínicas o de política sin la debida consideración. El manuscrito está en proceso de
evaluación por pares.

22
DYNOR: Brechas de observabilidad en la vigilancia del riesgo psicosocial laboral
Preprint SciELO | v1.0
Apéndice A. Protocolo ODD completo — DYNOR v5.0
El presente apéndice desarrolla el protocolo ODD 2020 (Grimm et al., 2020) completo para el
modelo de simulación basado en agentes que sustenta el experimento reportado en este preprint. El
código fuente está disponible en https://github.com/haryfran1-ops/DYNOR
A.1 Propósito
El modelo demuestra la existencia de brechas de observabilidad estructurales en la vigilancia bienal
periódica agregada del riesgo psicosocial en organizaciones con deterioro espacialmente
heterogéneo. Evalúa si DYNOR (monitoreo continuo por unidad organizacional) produce
información sobre el estado de las unidades que la arquitectura periódica agregada (CEAL-SM
bienal) no puede producir, y cómo esa capacidad varía según la heterogeneidad organizacional.
A.2 Entidades, variables de estado y escalas
Nivel micro — Agente (trabajador):
 rc: riesgo crónico acumulado ∈ [0,1] — memoria larga del deterioro estructural
 ra: riesgo agudo reactivo ∈ [0,1] — respuesta a eventos puntuales
 iep: exposición psicosocial actual (función de rc, ra y 7 dimensiones CEAL-SM)
 centro: identificador del centro de costo al que pertenece el agente
Nivel meso — Centro de costo:
 IEP_centro(t): media de iep de los agentes del centro en t
 Factor de deterioro: intensidad del deterioro inducido por el patrón en t
Nivel macro — Organización:
 IEP_org(t): media de iep de todos los agentes — escala del benchmark normativo
 IEP_max(t): IEP del centro más afectado — escala de DYNOR
 ΔIEP_max(t): variación respecto al baseline interno — métrica principal de vigilancia
Escala temporal: mensual, 24 períodos por simulación.
A.3 Descripción del proceso y programación
Por período t (mes):
1. Calcular factor de deterioro del patrón para cada centro
2. Para cada agente (orden secuencial aleatorio):

23
DYNOR: Brechas de observabilidad en la vigilancia del riesgo psicosocial laboral
Preprint SciELO | v1.0
a. Actualizar RC con ecuación dinámica crónica
b. Actualizar RA con ecuación dinámica aguda
c. Calcular IEP(t) sobre 7 dimensiones CEAL-SM
3. Agregar IEP por centro → IEP_max(t)
4. Agregar IEP organizacional → IEP_org(t)
5. Si mes ∈ [9,21]: DetectorDYNOR.evaluar() → nivel + métricas
6. Si mes = 24: evaluar_ceal(IEP_org_t24) → nivel CEAL-SM t=24
A.4 Conceptos de diseño
El modelo implementa la diferenciación crónico/agudo documentada en la literatura de estrés
laboral. El riesgo psicosocial es modelado como un sistema dinámico con memoria temporal, no
como un estado estático. La brecha de observabilidad emerge de la interacción entre la distribución
asimétrica de trabajadores entre centros, la función de agregación organizacional del benchmark
normativo, y la dinámica de acumulación del deterioro en el tiempo —no es diseñada, es una
consecuencia estructural. Los agentes no tienen objetivos ni aprendizaje. La interacción es indirecta:
los patrones actúan sobre centros completos, afectando a todos sus agentes simultáneamente.
A.5 Inicialización
Los agentes se inicializan con:
RC(i,0) = irc_baseline + N(0, 0.02) [clipeado en [0,1]]
RA(i,0) = ira_baseline + N(0, 0.01) [clipeado en [0,1]]
Donde irc_baseline e ira_baseline son parámetros del tipo organizacional, calibrados para producir
un estado estacionario coherente con el nivel CEAL-SM esperado. OrgA: irc_baseline=0,15; OrgB:
irc_baseline=0,35. La validación cruzada (Paso 0) verifica esta coherencia antes de ejecutar el
experimento principal.
A.6 Entrada de datos
El modelo no ingesta datos externos durante la simulación. Los parámetros de calibración fueron
derivados de dos fuentes: el CEAL-SM 2023 (SUSESO, N=768.505 trabajadores) para los pesos del
IEP, los umbrales P70/P85 y la estructura de covarianza inter-dimensional; y la literatura pública
para los parámetros dinámicos (γ_c, γ_a, α, β).
A.7 Submodelos — ecuaciones completas
Submodelo 1 — Actualización riesgo crónico (RC):

24
DYNOR: Brechas de observabilidad en la vigilancia del riesgo psicosocial laboral
Preprint SciELO | v1.0
RC(i,t+1) = clip[(1−γ_c)·RC(i,t) + α·C_c(i,t) − β·M(i,t) + ε_c, 0, 1]
γ_c = 0,12 (semivida ≈5,8 meses; Wheaton, 2010)
α = 0,08 (tasa de acumulación de riesgo; Bakker & Demerouti, 2007)
β = 0,10 (sensibilidad a mitigación organizacional)
C_c = carga_basal + factor_deterioro × 0,40
ε_c = perturbación 6 factores latentes (F1-F6, σ_k calibrados)
Submodelo 2 — Actualización riesgo agudo (RA):
RA(i,t+1) = clip[(1−γ_a)·RA(i,t) + α·C_a(i,t) − β·M(i,t) + ε_a, 0, 1]
γ_a = 0,20 (semivida ≈3,5 meses; Lazarus & Folkman, 1984)
C_a = carga_basal × 0,667 (cociente de calibración)
ε_a = perturbación estocástica (σ=0,015)
Submodelo 3 — Cálculo IEP:
IEP(i,t) = Σ[w_d × dim_d(RC, RA)] / Σ[w_d]
Pesos (derivados de r(dimensión, VA) en CEAL-SM 2023):
VU=0,486 RC=0,418 CJ=0,403 TV=0,348 CT=0,346 EM=0,313 QL=0,287
Submodelo 4 — Detección DYNOR:
ΔIEP_max(t) = IEP_max(t) − IEP_max_baseline [baseline: meses 1-3]
nivel_inst: ≥0,15 → "crítico"; ≥0,05 → "alerta"; <0,05 → "normal"
nivel_confirmado: requiere N_consec=2 meses consecutivos en
alerta/crítico
Primera alerta: primer mes en que nivel_confirmado ≠ "normal"
Submodelo 5 — Benchmark normativo CEAL-SM:
detecta_ceal = (IEP_org_t24 ≥ P70=2,371)
nivel: ≥P85=2,615 → "Alto"; ≥P70=2,371 → "Medio"; <P70 → "Bajo"
Submodelo 6 — Análisis de sensibilidad Morris:
4 parámetros: γ_c, α, Δexposición_alerta, N_consecutivos
r=20 trayectorias; perturbación ±50% del valor nominal
Variable objetivo: mes de primera detección DYNOR (OrgA × P1)
Tabla A1. Parámetros completos del modelo:
Parámetro
Valor
Descripción
Fuente
γ_c
0,12
Tasa disipación riesgo crónico (semivida 5,8m)
Wheaton (2010)
γ_a
0,20
Tasa disipación riesgo agudo (semivida 3,5m)
Lazarus & Folkman (1984)
α
0,08
Tasa de acumulación de carga psicosocial
Bakker & Demerouti (2007)
β
0,10
Sensibilidad a mitigación organizacional
Calibrado

25
DYNOR: Brechas de observabilidad en la vigilancia del riesgo psicosocial laboral
Preprint SciELO | v1.0
P70
2,371
Umbral de alerta IEP (percentil 70 CEAL-SM 2023)
SUSESO (2023)
P85
2,615
Umbral crítico IEP (percentil 85 CEAL-SM 2023)
SUSESO (2023)
ΔIEP_alerta
0,05
Umbral de alerta DYNOR (variación relativa)
Calibrado
N_consec
2
Meses consecutivos para confirmar alerta
Calibrado
MAE
0,155
Error absoluto medio calibración matriz covarianza
CEAL-SM 2023
r_media
0,470
Correlación inter-dimensional media (empírica)
CEAL-SM 2023
Apéndice B. Resultados completos — 10 condiciones experimentales
La Tabla B1 presenta los resultados de las 1.000 simulaciones (2 tipos × 5 patrones × 100 semillas).
Los patrones P1, P3 y P5 son confirmatorios (hipótesis declaradas a priori); los patrones P2 y P4 son
exploratorios (generadores de hipótesis para estudios futuros).
Tipo
Patrón
Hip.
Tipo brecha
DYNOR%
CEAL%
RDE med.
IC[P25;P75]
Ventana
OrgA
P1_conc
H1/H2
Existencial
100%
0%
2.56×
[2.40;2.73]
13m
OrgA
P2_shock
H2e (expl.)
Shock/recuperación
100%
0%
2.21×
[1.97;2.80]
10m
OrgA
P3_dist
H3
Convergencia
100%
100%
1.04×
[0.93;1.18]
13m
OrgA
P4_migr
H4e (expl.)
Migratorio
100%
100%
1.24×
[1.01;1.81]
10m
OrgA
P5_ruido
H4
Control negativo
4%
0%
1.53×
[0.73;2.37]
8m
OrgB
P1_conc
H1/H2
Granularidad
100%
100%
4.11×
[3.83;4.45]
13m
OrgB
P2_shock
H2e (expl.)
Shock/recuperación
100%
100%
3.47×
[2.91;4.05]
10m
OrgB
P3_dist
H3
Convergencia
100%
100%
1.01×
[0.92;1.17]
13m
OrgB
P4_migr
H4e (expl.)
Migratorio
100%
100%
2.35×
[1.82;2.90]
10m
OrgB
P5_ruido
H4
Control negativo
5%
95%
1.60×
[0.06;2.86]
5m
Los patrones en texto gris son exploratorios (H2e y H4e). RDE: Ratio de Dilución Espacial = ΔIEP_max / ΔIEP_org. IC:
intervalo intercuartílico [P25; P75]. Ventana: meses de anticipación DYNOR respecto al corte CEAL-SM t=24.
B.1 Descripción de los patrones exploratorios
P2 — Shock con recuperación parcial (H2e): Se induce una perturbación aguda intensa en los
meses 9-14 en la minoría de centros, seguida de recuperación parcial (retorno al 50% del estado
basal). Este patrón representa eventos organizacionales disruptivos que no persisten hasta el corte
bienal —reorganizaciones, eventos críticos de liderazgo, cargas excepcionales de duración limitada.
El hallazgo central es que OrgA×P2 produce DYNOR=100%, CEAL=0%, RDE=2,21× — el
benchmark llega al mes 24 sin huella del evento porque la recuperación parcial devuelve el
promedio a zona verde antes del corte. Este es el mecanismo de invisibilidad temporal: el sistema
normativo no puede ver lo que ocurrió y ya pasó. En OrgB×P2, el nivel organizacional basal

26
DYNOR: Brechas de observabilidad en la vigilancia del riesgo psicosocial laboral
Preprint SciELO | v1.0
mantiene la señal: DYNOR=100%, CEAL=100%, RDE=3,47×. La ventana de anticipación es de 10
meses, con mayor variabilidad (IQR más amplio) que P1, coherente con la naturaleza transitoria del
deterioro.
P4 — Migratorio (H4e): Se simula una mejora en los centros que fueron objeto de intervención
(deterioro revertido) con deterioro emergente simultáneo en otros centros hasta entonces no
afectados. Este patrón representa dinámicas organizacionales donde la carga se desplaza entre
unidades —reasignaciones de personal, transferencias de responsabilidades, intervenciones focales
sin reducción del deterioro total. Ambos tipos muestran DYNOR=100% y CEAL=100%, pero con
RDE de 1,24× (OrgA) y 2,35× (OrgB). El RDE moderado de OrgA refleja la menor heterogeneidad
del deterioro desplazado respecto al concentrado. Este patrón genera la hipótesis exploratoria H4e:
la vigilancia dinámica continua puede distinguir mejora real de desplazamiento de carga —función
que el corte bienal no puede realizar por diseño.
Apéndice C. Disponibilidad de datos y código
Todos los materiales necesarios para la replicación del experimento están disponibles públicamente
en:
https://github.com/haryfran1-ops/DYNOR
Estructura del repositorio:
 dynor_core/: módulos principales (parametros.py, iep.py, detector.py)
 abm/: modelo basado en agentes (agente.py, organizacion.py)
 experimento/: script principal dynor_v5.py (1.187 líneas)
 datos/: CSVs de resultados (robustez, estadística, trayectorias, Morris)
 docs/: ODD completo, figuras del paper
Reproducibilidad: La ejecución completa (1.000 simulaciones + Morris) requiere
aproximadamente 90-120 segundos en hardware estándar. Dependencias: Python 3.10+, NumPy,
Pandas, SciPy, Matplotlib. Todas las semillas Monte Carlo están documentadas en el CSV de
robustez.
