INFORME EXPERIMENTAL: VALOR DIFERENCIAL DE VOXMI CON DATOS CEAL-SM
Versión: 6.0 Final
Fecha: Junio 2026
Estado: Completado — Experimento TRL4 con datos sintéticos
Propósito: Demostrar qué análisis adicional produce VoxMi sobre los resultados del cuestionario CEAL-SM, operando en el período entre aplicaciones plurianuales

1. POSICIONAMIENTO DE VOXMI RESPECTO AL CEAL-SM
1.1 El rol del CEAL-SM según su Manual
El Manual del Método Cuestionario CEAL-SM/SUSESO (Segunda versión, septiembre 2023, Superintendencia de Seguridad Social) establece que la aplicación del cuestionario es parte de un ciclo de siete etapas con periodicidad de hasta dos años. El ciclo completo incluye formación del Comité de Aplicación, aplicación del cuestionario, análisis de resultados, grupos de discusión, diseño de medidas de intervención, ejecución y monitoreo, y reevaluación.
El Manual señala explícitamente que "la aplicación del cuestionario y la medición de las dimensiones que de ahí resulte son solo una parte de todo el proceso de intervención en el lugar de trabajo."
El cuestionario entrega resultados a nivel de centro de trabajo y, cuando el Comité de Aplicación ha definido unidades de análisis, a nivel de cada unidad. Los resultados por unidad de análisis están disponibles en la plataforma CEAL-SM/SUSESO.
1.2 El espacio que VoxMi ocupa
VoxMi no reemplaza ni compite con el cuestionario CEAL-SM ni con el proceso metodológico que lo acompaña. Opera en el período que transcurre entre aplicaciones plurianuales — el intervalo de hasta dos años en que el centro de trabajo ejecuta las medidas de intervención definidas en la etapa 4 del ciclo, pero no dispone de nueva medición del instrumento.
La pregunta que VoxMi responde en ese intervalo es:

Dado el perfil de riesgo psicosocial medido por el CEAL-SM en t₀, ¿cómo evoluciona ese perfil por unidad de análisis a medida que transcurre el tiempo sin nueva medición?

1.3 Lo que el CEAL-SM entrega y lo que no entrega en t₀
El informe de resultados que entrega la plataforma CEAL-SM/SUSESO al término de la aplicación incluye:

Clasificación de riesgo por dimensión a nivel de centro de trabajo
Resultados por unidad de análisis cuando estas han sido definidas por el Comité de Aplicación
Comparación con el benchmark nacional

Lo que el informe no entrega, porque el instrumento no fue diseñado para ello:

Evolución del riesgo entre aplicaciones
Identificación de qué unidad de análisis concentra el riesgo de una dimensión específica en comparación con el promedio del centro de trabajo
Estimación de en qué dimensiones el riesgo está próximo a cruzar el umbral de intervención
Diferenciación entre un problema localizado en una unidad y un problema que afecta homogéneamente a todo el centro de trabajo

Esos cuatro análisis son el objeto del presente experimento.

2. FUNDAMENTO EN EL MANUAL CEAL-SM
2.1 Las unidades de análisis
El Manual establece en la Sección 3.2.1.1 que una tarea relevante del Comité de Aplicación es la definición de las unidades de análisis, descritas como "una agrupación de trabajadores/as con algunas características determinadas sobre la que se desea conocer el nivel de riesgo para luego intervenir."
El instrumento dispone de tres preguntas editables por el Comité de Aplicación para segmentar a los trabajadores:

TEA1: Unidad geográfica (sucursal, edificio, piso, etc.)
TEA2: Ocupación (CIUO-08)
TEA3: Departamento, unidad o sección

El Manual señala que "el riesgo puede ser muy diferente en lugares de trabajo distintos aún dentro de un mismo centro de trabajo (por ejemplo, en diferentes departamentos, servicios o jefaturas). Esto obliga a distinguir unidades que permita una intervención focalizada donde se concentre el mayor riesgo."
VoxMi utiliza esta misma segmentación — la que el propio Comité de Aplicación ya definió — como unidad de análisis para sus cálculos. No introduce una segmentación nueva ni ajena al proceso normativo.
2.2 Las 12 dimensiones
El cuestionario mide 12 dimensiones de riesgo psicosocial validadas en la población trabajadora chilena durante 2019–2020 con una muestra de 1.942 personas (FLACSO, 2020):
CódigoDimensiónCTCarga de trabajoEMExigencias emocionalesDPDesarrollo profesionalRCReconocimiento y claridad de rolCRConflicto de rolQLCalidad del liderazgoCMCompañerismoITInseguridad en las condiciones de trabajoTVEquilibrio trabajo y vida privadaCJConfianza y justicia organizacionalVUVulnerabilidadVAViolencia y acoso
2.3 La regla de anonimato
El Manual establece que las unidades de análisis no deberían tener menos de 26 personas, recomendando agrupar unidades menores. En este experimento se aplicó un mínimo de 10 personas por unidad como criterio operativo del protocolo TRL4. En el piloto TRL5 con empresas reales se aplicará el criterio normativo de N ≥ 26.
2.4 La periodicidad bienal
El Manual y el Protocolo MINSAL 2022 establecen una periodicidad de hasta dos años entre aplicaciones del cuestionario. Es en ese intervalo donde VoxMi opera, utilizando los datos de la aplicación más reciente como punto de partida.

3. CONFIGURACIÓN DEL EXPERIMENTO
3.1 Condición experimental
Se utilizó exclusivamente el vector de dimensiones psicosociales (Xd) del CEAL-SM en t₀ por unidad de análisis. No se utilizaron micropulsos ni encuestas de seguimiento. El experimento simula la situación de una empresa que solo dispone de los resultados de su última aplicación CEAL-SM.
3.2 Datos utilizados
Los datos son sintéticos, generados siguiendo la distribución sectorial del corpus de validación del instrumento CEAL-SM (N=1.942, FLACSO 2020). Los parámetros dinámicos del motor (γc=0.12, γa=0.20) están calibrados con el corpus nacional CEAL-SM 2023 (N=768.505). La comparación entre escenarios en este informe es conceptual, no cuantitativa directa, dado el origen sintético de los datos.
3.3 Empresas del experimento
EmpresaSectorUnidades de análisisDotación totalAServicios3150BSalud380CEducación3200DComercio245EIndustria3120

4. MÉTRICA PROPUESTA: ÍNDICE DE CONCENTRACIÓN DIMENSIONAL (ICD)
4.1 Definición
El ICD cuantifica en qué medida el riesgo de una dimensión específica se concentra en una unidad de análisis determinada, en comparación con el promedio del centro de trabajo:
ICD(unidad u, dimensión d) =
  % trabajadores en riesgo alto en u para d
  ÷
  % trabajadores en riesgo alto en el centro de trabajo para d
Esta operación utiliza exclusivamente los datos que la plataforma CEAL-SM/SUSESO ya produce — el porcentaje de trabajadores en riesgo por dimensión a nivel de unidad y a nivel de centro de trabajo. No introduce supuestos externos: hace visible la heterogeneidad que ya está en los datos del instrumento.
4.2 Qué responde el ICD
El ICD responde a la pregunta que el Manual ya plantea — identificar dónde se concentra el mayor riesgo para diseñar intervenciones focalizadas — añadiendo una magnitud cuantitativa a esa concentración.
Un ICD igual a 1.0 en todas las unidades para una dimensión indica que el riesgo está distribuido homogéneamente: todas las unidades tienen la misma proporción de trabajadores expuestos. Eso señala un problema sistémico del centro de trabajo que no se resuelve interviniendo una unidad específica.
Un ICD significativamente mayor que 1.0 en una unidad específica indica que esa unidad concentra el riesgo de esa dimensión de forma desproporcionada respecto al promedio. Eso señala un problema localizado que sí admite intervención focalizada.
4.3 Escala interpretativa provisional
Rango ICDClasificaciónAcción sugerida< 1.3×Sin concentración significativaAnálisis a nivel de centro de trabajo1.3× – 1.5×Concentración moderadaMonitoreo intensivo de la unidad> 1.5×Concentración críticaIntervención prioritaria en la unidad
Los umbrales son una propuesta inicial de este experimento TRL4. Su validación empírica — es decir, verificar si ICD > 1.5× corresponde a unidades con mayor incidencia de licencias médicas, denuncias o eventos de intervención — es un objetivo central del piloto TRL5.

5. RESULTADOS POR EMPRESA
5.1 Empresa A — Servicios
UnidadDimensiónICDClasificaciónOficina CentralDP1.32×🟡 Concentración moderadaComercialCM1.33×🟡 Concentración moderada
Hallazgo: No se detectan focos críticos (ICD < 1.5×). Las dimensiones de desarrollo profesional y compañerismo muestran concentración moderada en unidades específicas. El IGR calculado a partir del perfil CEAL-SM sitúa a esta empresa en zona crítica (IGR_t₀ = 0.3007 > IGR_CRÍTICO = 0.275), lo que indica que el nivel de riesgo global ya es elevado aunque sin concentración intra-organizacional pronunciada.
5.2 Empresa B — Salud
UnidadDimensiónICDClasificaciónHospital Central—< 1.3×🟢 Sin concentración significativaUrgencias—< 1.3×🟢 Sin concentración significativa
Hallazgo: No se detectan focos críticos. El riesgo está distribuido de forma relativamente homogénea entre unidades. IGR_t₀ = 0.3040, también en zona crítica. La ausencia de concentración intra-organizacional indica que una intervención focalizada por unidad no es el enfoque adecuado — el problema es de nivel general del centro de trabajo.
5.3 Empresa C — Educación — El hallazgo más relevante del experimento
Análisis CEAL-SM estándarAnálisis VoxMi — ICDClasificación: BAJO RIESGOICD ≈ 1.0× en todas las unidadesIEP promedio = 1.38 (bajo percentil 70 nacional)Dimensiones afectadas: DP, RC, QL, CM, CJConclusión SUSESO: Sin intervención prioritariaProblema sistémico en dimensiones relacionales
Hallazgo: Esta empresa está clasificada como bajo riesgo por el cuestionario CEAL-SM en términos de su IEP promedio. Sin embargo, el análisis dimensional por unidad revela que las dimensiones de desarrollo profesional, reconocimiento y claridad de rol, calidad del liderazgo, compañerismo, y confianza y justicia organizacional presentan niveles de riesgo elevados que se distribuyen homogéneamente en todas las unidades (ICD ≈ 1.0×).
Esto no es una contradicción con el CEAL-SM — es información adicional que el instrumento habilita pero que el informe estándar no agrega. El IEP promedio bajo refleja que otras dimensiones (como CT, EM o VA) están en niveles adecuados, lo que arrastra el promedio hacia abajo. Las dimensiones relacionales, no obstante, están en riesgo generalizado.
Implicancia para la intervención: El patrón ICD ≈ 1.0× en todas las unidades para estas dimensiones indica que no existe un foco localizado — el deterioro relacional es transversal a la organización. Una intervención sobre una unidad específica no resolvería el problema. Se requiere una intervención de tipo cultural y organizacional que el Comité de Aplicación debería considerar en el diseño de medidas de la etapa 4 del ciclo CEAL-SM.
Por qué este caso es el más relevante: Una empresa clasificada como bajo riesgo que tiene deterioro relacional sistémico invisible al promedio representa exactamente el tipo de situación que la periodicidad bienal del instrumento no puede resolver por sí sola. VoxMi, operando sobre los mismos datos, hace visible ese patrón en el período inter-aplicación.
5.4 Empresa D — Comercio
UnidadDimensiónICDClasificaciónSala de VentasEM — Exigencias emocionales1.68×🔴 Concentración críticaBodegaCT — Carga de trabajo1.62×🔴 Concentración crítica
Nota: Empresa D tiene 2 unidades de análisis con dotación promedio aproximada de 22 personas por unidad, por debajo del criterio normativo N ≥ 26 del Manual. En TRL5 con datos reales, esta empresa requeriría agrupación de unidades o aplicación del criterio de N ≥ 26 antes de reportar resultados por unidad. Los resultados aquí son válidos para el experimento TRL4 con datos sintéticos.
Hallazgo: Se detectan focos críticos localizados. La unidad Sala de Ventas concentra exigencias emocionales (EM) de forma significativamente mayor que el promedio del centro de trabajo. La unidad Bodega concentra carga de trabajo (CT). Ambas dimensiones tienen correspondencia directa con factores de riesgo reconocidos en la literatura de salud ocupacional: EM está asociada a burnout y CT a ausentismo.
5.5 Empresa E — Industria
UnidadDimensiones críticas (sobre umbral)ICDDimensiones en radarPlantaCT, EM, CR, CM, IT, TV, VU1.18–1.44×RC (5.3 m), CJ (7.7 m), VA (9.6 m)MantenimientoCT, IT1.01–1.44×—Oficina TécnicaIT, CT1.05–1.22×—
Hallazgo: Planta es la unidad con mayor número de dimensiones sobre umbral (7 de 12). La concentración es moderada (ICD 1.18–1.44×), lo que indica que el riesgo se extiende a otras unidades aunque Planta es el foco principal. El análisis de radar (ver Sección 6) identifica las dimensiones que aún no han cruzado el umbral en Planta pero están en trayectoria de deterioro.

6. RADAR DE PRÓXIMAS DIMENSIONES EN RIESGO
Para dimensiones que en t₀ no han superado el umbral crítico pero presentan niveles de riesgo en ascenso, VoxMi estima el tiempo estimado al cruce del umbral. Este cálculo es analítico — se basa en la tasa de deterioro mensual estimada por dimensión, derivada de los parámetros de calibración del ABM (γc=0.12). No proviene de simulación estocástica. En TRL5 este cálculo será reemplazado por simulación Monte Carlo con el motor ABM completo.
EmpresaUnidadDimensión% actualUmbralTiempo estimado al cruceAcciónEPlantaRC63.6%70%5.3 mesesPlanificar intervenciónEPlantaCJ52.3%60%7.7 mesesMonitoreo intensivoEPlantaVA42.8%60%9.6 mesesMonitoreo intensivo
Valor del radar en el contexto inter-aplicación: En el período entre dos aplicaciones del CEAL-SM, el Comité de Aplicación está ejecutando medidas de intervención sobre las dimensiones identificadas como críticas en t₀. El radar identifica qué dimensiones que hoy no son críticas pueden serlo antes de la próxima reevaluación bienal, permitiendo anticipar y priorizar recursos de intervención.

7. SÍNTESIS DE HALLAZGOS
7.1 Lo que este experimento demostró
CapacidadEvidenciaEstadoIdentificar concentración dimensional por unidad de análisisICD calculado en las 5 empresas✅ Demostrado en datos sintéticosDistinguir problema localizado de problema sistémicoEmpresa C (sistémico) vs Empresa D (localizado)✅ Observado — requiere confirmación en TRL5Estimar tiempo al cruce de umbral por dimensiónRC en Empresa E: 5.3 meses✅ Capacidad implementada — precisión pendiente de calibraciónOperar con solo los datos del CEAL-SM como inputCondición experimental verificada✅ Demostrado
7.2 Lo que este experimento no demostró
AfirmaciónRazónPrecisión de los tiempos estimados en empresas realesTasas de deterioro requieren calibración empírica con datos realesCorrespondencia entre ICD > 1.5× y eventos reales (licencias, denuncias)Pendiente de correlación en TRL5Generalización de la escala interpretativa del ICD a cualquier sectorPendiente de validación con diversidad sectorial real
7.3 Lo que VoxMi agrega sobre el informe CEAL-SM estándar
El cuestionario CEAL-SM, aplicado según su metodología, entrega resultados por dimensión a nivel de centro de trabajo y por unidad de análisis cuando el Comité de Aplicación las ha definido. Lo que VoxMi agrega, utilizando esos mismos datos como input, es:
Primero, la cuantificación de cuánto más concentrado está el riesgo de una dimensión específica en una unidad particular respecto al promedio del centro de trabajo — el ICD. Eso transforma el resultado cualitativo de "esta unidad tiene riesgo alto en EM" en "esta unidad tiene 1.68 veces más trabajadores expuestos a EM que el promedio del centro de trabajo".
Segundo, la distinción operativa entre un problema localizado (ICD > 1.5× en una o pocas unidades) y un problema sistémico (ICD ≈ 1.0× en todas las unidades), que tiene implicancias directas sobre el tipo de medida de intervención que el Comité de Aplicación debe diseñar.
Tercero, la identificación de qué dimensiones actualmente bajo umbral están en trayectoria de deterioro y cuánto tiempo hay para actuar antes de que crucen ese umbral, en el período que transcurre hasta la próxima aplicación del cuestionario.

8. LIMITACIONES Y PLAN DE VALIDACIÓN TRL5
LimitaciónImpacto en los resultados actualesAcción en TRL5Datos sintéticosGeneralización limitadaReplicar con datos reales de empresas pilotoTasas de deterioro estimadasEl radar es orientativo, no precisoCalibrar con datos históricos de la mutualEscala ICD sin validación empíricaLos umbrales 1.3× y 1.5× son provisionalesCorrelacionar con eventos reales (licencias CIE-10 F, denuncias)N < 26 en algunas unidadesCompromete anonimato en casos realesAplicar criterio normativo N ≥ 26 del ManualCálculo analítico del radarLinealidad no garantizada en datos realesReemplazar por simulación Monte Carlo ABM

9. PRÓXIMO PASO: PILOTO TRL5
Este experimento demuestra que el concepto funciona con datos sintéticos calibrados con la distribución nacional. El piloto con Mutual de Seguridad en empresas afiliadas permite:
Primero, verificar si la distinción localizado/sistémico que el ICD detecta en datos sintéticos se replica en organizaciones reales con historia de intervención conocida.
Segundo, calibrar los umbrales de la escala interpretativa del ICD correlacionándolos con eventos observables — licencias médicas con diagnóstico CIE-10 F, denuncias bajo Ley 21.643, y accidentabilidad registrada por la mutual.
Tercero, validar las tasas de deterioro del radar sustituyendo el cálculo analítico por simulación Monte Carlo con el ABM calibrado con datos reales longitudinales.
Con el CEAL-SM que una empresa ya aplicó, VoxMi puede mostrarle hoy qué unidad de análisis concentra el riesgo de qué dimensión, si ese riesgo es localizado o sistémico, y cuánto tiempo proyectamos que tiene antes de que las dimensiones aún no críticas crucen el umbral. El piloto verifica si esas proyecciones corresponden a lo que ocurre realmente.

10. REFERENCIAS
DocumentoUso en este informeManual del Método Cuestionario CEAL-SM/SUSESO, Segunda versión septiembre 2023. Superintendencia de Seguridad Social, Intendencia de Seguridad y Salud en el TrabajoFundamentación de unidades de análisis, dimensiones, periodicidad y criterio de anonimatoProtocolo de Vigilancia de Riesgos Psicosociales en el Trabajo, MINSAL 2022Periodicidad bienal y obligatoriedad de aplicaciónFLACSO (2020). Estudio de validación del cuestionario CEAL-SM/SUSESO. N=1.942 trabajadores en 5 ciudades chilenasCorpus de validación del instrumento utilizado para generación de datos sintéticosCorpus CEAL-SM 2023, N=768.505 trabajadores (SUSESO)Calibración de parámetros dinámicos del ABM (γc=0.12)VoxMi TRL4 Protocolo de Validación v1.1, Mayo 2026Parámetros canónicos y resultados de referencia

Fin del informe — Versión 6.0 Final