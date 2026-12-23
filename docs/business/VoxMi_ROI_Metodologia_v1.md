VoxMi



Sistema de Monitoreo Continuo de Riesgo Psicosocial



Metodología de Cálculo del Retorno sobre la Inversión (ROI)



Marco metodológico  ·  Modelo matemático  ·  Ejemplos numéricos



Documento de trabajo — Versión 1.0



Abril 2026



Confidencial — No reproducir sin autorización




1. Propósito del documento

Este documento establece el marco metodológico completo para el cálculo del Retorno sobre la Inversión (ROI) del sistema VoxMi. Su propósito es triple:

Proveer el fundamento técnico del instrumento de cálculo interactivo.

Sostener el argumento económico ante clientes (empresas y mutuales) e inversionistas.

Garantizar que cada supuesto sea trazable a una fuente citable o norma vigente, haciendo el cálculo auditable y no impugnable.



Principio rector: el ROI de VoxMi no es un ejercicio de marketing. Es una estimación de valor económico evitado y valor de información, fundada en evidencia empírica chilena y anclada en obligaciones legales vigentes. El modelo debe ser creíble antes que impresionante.



2. Marco conceptual

2.1 Definición operacional del ROI

El ROI de VoxMi mide la relación entre el valor económico generado por la detección anticipada de deterioro psicosocial y el costo de operación del sistema en el mismo período:



ROI = (V₂ + V₃ − P_voxmi) / P_voxmi  ×  100



  V₂       =  valor de cumplimiento normativo

  V₃       =  valor de información (detección anticipada)

  P_voxmi  =  precio/costo anual del sistema VoxMi



2.2 Escenarios comparados

El modelo compara dos escenarios. Sin esa comparación, el ROI carece de referencia económica.



Escenario de referencia (sin VoxMi)

Escenario VoxMi

El empleador aplica el CEAL-SM/SUSESO cada dos años (R.E. N°1.448 MINSAL 2022, Circular SUSESO N°3709) y gestiona reactivamente los eventos críticos visibles durante el ciclo bienal.

VoxMi detecta deterioro psicosocial concentrado desde el mes 3. El empleador dispone de información accionable 21 meses antes que en el escenario de referencia.



2.3 Cadena causal

El modelo descansa en la siguiente cadena empíricamente validada para población chilena (Alvarado et al., SUSESO/Mutual de Seguridad, 2023):



Riesgo psicosocial elevado (FRPSL)

        ↓

Deterioro no detectado (ventana bienal CEAL-SM: sensibilidad 0%)

        ↓

  Evento adverso → Ausentismo / licencia médica

                 → Presentismo (pérdida de productividad invisible)

                 → Rotación voluntaria

                 → Accidente / enfermedad profesional

                 → Contingencia normativa (Ley Karin / DT)

        ↓

Costo económico absorbido por el empleador y/o la mutual



El nodo crítico es 'deterioro no detectado'. DYNOR (Donoso, 2024) establece que el CEAL-SM/SUSESO tiene sensibilidad 0% para deterioro psicosocial concentrado intraciclo, mientras VoxMi alcanza sensibilidad 100% desde el mes 3. La ventana de detección anticipada efectiva es de hasta 21 meses por ciclo bienal.



3. Estructura del modelo ROI

3.1 Capa V₃ — Valor de información (capa principal)

V₃ captura el valor económico de disponer de información de deterioro 21 meses antes que el benchmark normativo. Es la capa principal porque su argumento es irrefutable: sin la señal de detección, la acción óptima es matemáticamente imposible.



V₃ = P_det × Σᵢ [ N × prev(i) × cu(i) × α(i) × e_min ]



  i ∈ {ausentismo, presentismo, rotación, accidente, contingencia}

  P_det   =  probabilidad de deterioro en el ciclo bienal

  N       =  dotación de trabajadores

  prev(i) =  prevalencia mensual del evento i

  cu(i)   =  costo unitario del evento i

  α(i)    =  fracción atribuible al riesgo psicosocial (FAP)

  e_min   =  efectividad mínima de intervención (supuesto conservador declarado)



Nota sobre e_min: VoxMi detecta pero no interviene — la intervención es responsabilidad del cliente. e_min no supone que VoxMi reduce directamente los eventos adversos. Supone que cualquier intervención organizacional estándar, dado que el empleador dispone de la señal, tiene una efectividad mínima del 20%. Sin la señal, la intervención óptima es imposible independientemente de la capacidad del empleador.



3.1.1 Presentismo — tratamiento diferenciado por interlocutor



Interlocutor

Naturaleza del costo

Argumento

Empresa cliente

Costo REVELADO

VoxMi hace visible la pérdida de productividad que hoy no puede gestionarse porque no es observable en ningún registro contable.

Mutual

Costo EVITADO potencial

Presentismo sostenido predice ausentismo futuro (Bergström et al., 2009). Reducir presentismo hoy reduce siniestralidad futura medible por la mutual.

Inversor

Evidencia de mercado no resuelto

Prevalencia del 55% mensual en Chile (Alvarado et al., 2023) define un mercado de valor enorme no abordado por instrumentos normativos actuales.



3.2 Capa V₂ — Valor de cumplimiento normativo (capa complementaria)

V₂ captura el diferencial entre cumplir las obligaciones normativas con VoxMi versus la vía estándar, más la exposición residual que la vía estándar deja abierta durante el ciclo bienal.



V₂ = C_cumplimiento_alt + E_residual − fracción_P_voxmi_compliance



  C_cumplimiento_alt  =  costo anual de aplicar el CEAL-SM bienal sin VoxMi

  E_residual          =  exposición normativa intraciclo no cubierta por CEAL-SM

  fracción_P_voxmi    =  porción del precio VoxMi atribuible a compliance



Marco normativo

Vínculo con el modelo ROI

Tipo de exposición

Ley 21.643 Karin (ago. 2024)

Obliga a protocolo activo de prevención. VoxMi genera el registro documental continuo que acredita gestión activa ante DT y en sede judicial.

Multa 1–60 UTM + daño moral

Protocolo MINSAL/SUSESO (R.E. N°1.448, 2022)

Obliga al CEAL-SM bienal en plataforma SUSESO. VoxMi es complemento continuo que cubre la ventana de invisibilidad intraciclo.

Infracción DT / incumplimiento

Ley 16.744 — Enf. Profesionales

Jurisprudencia creciente reconoce condiciones mentales como enfermedades profesionales cuando el empleador no acredita gestión preventiva continua.

Prestaciones + responsabilidad residual

DS 67 SUSESO — Cotización diferenciada

La tasa de cotización adicional se calcula sobre siniestralidad efectiva bienal. Reducir siniestralidad psicosocial puede reducir la tasa directamente.

Auditable en estados financieros



4. Parámetros del modelo

4.1 Parámetros empíricos con trazabilidad completa



Parámetro

Valor base

Rango

Fuente

Prevalencia ausentismo mensual — prev(A)

0.23

0.20–0.29

Alvarado et al., SUSESO/Mutual de Seguridad, 2023

Días de ausentismo por episodio

6.7 días

5.9–7.3

Alvarado et al., SUSESO/Mutual de Seguridad, 2023

Prevalencia presentismo mensual — prev(B)

0.55

0.47–0.62

Alvarado et al., SUSESO/Mutual de Seguridad, 2023

Días de presentismo por episodio

5.1 días

4.9–5.4

Alvarado et al., SUSESO/Mutual de Seguridad, 2023

OR riesgo→ausentismo (por punto ISTAS)

1.032

—

Alvarado et al., SUSESO/Mutual de Seguridad, 2023

OR riesgo→presentismo (por punto ISTAS)

1.062

—

Alvarado et al., SUSESO/Mutual de Seguridad, 2023

FAP ausentismo — α(A)

0.10

—

Fórmula de Levin aplicada a OR Alvarado et al. 2023 (diferencial 9 pts. ISTAS, tercil alto)

FAP presentismo — α(B)

0.19

—

Fórmula de Levin aplicada a OR Alvarado et al. 2023 (diferencial 9 pts. ISTAS, tercil alto)

P_deterioro global

0.22

0.20–0.42

Informe CEAL-SM/SUSESO 2023 (23.4%) y 2024 (20.9%), promedio ponderado

P_deterioro sectores críticos (Salud/Educ./Pública)

0.38

0.34–0.42

Informe CEAL-SM/SUSESO 2024: Salud 41.6%, Educación 34.4%, Adm. Pública 38.2%

Ventana detección anticipada VoxMi

21 meses

—

DYNOR v5, Donoso 2024 (sensibilidad 100% vs 0% CEAL-SM intraciclo)

Costo promedio accidente con días perdidos

$2.1M CLP

—

Instituto de Seguridad Laboral (ISL) Chile

Multa Ley Karin (rango)

1–60 UTM

$65K–$3.9M

Ley 21.643, vigente agosto 2024

C_cumplimiento_alt anual (empresa 100 trab.)

$624.500

—

Estimación desde protocolo CEAL-SM: comité de aplicación + asistencia técnica + plan de acción + disrupción dotación (88 preguntas × 100 trabajadores)



4.2 Supuestos declarados sin fuente empírica chilena directa

Los siguientes supuestos no tienen respaldo estadístico chileno disponible. Se declaran explícitamente, se justifican, y se someten a análisis de sensibilidad en los ejemplos numéricos.



Supuesto

Valor

Justificación metodológica

e_min — efectividad mínima intervención

0.20

Literatura EAP internacional reporta reducción 20–50% en ausentismo con intervención temprana. Se usa el límite inferior. Rango de sensibilidad: 0.20–0.50.

Fracción productividad perdida en presentismo

0.30

Estimación conservadora basada en literatura internacional. Stewart et al. (2003, JAMA) estima que en depresión el 80% del costo total corresponde a presentismo. Se usa 30% para malestar subclínico.

P_contingencia dado deterioro no gestionado

0.15

Estimación experta. Sin estadística chilena directa sobre tasa de eventos normativos en empresas con deterioro psicosocial no gestionado. Se usa 15% como supuesto conservador declarado.

Fracción rotación atribuible a clima

0.35

Literatura RRHH estima 30–50% de rotación voluntaria ligada a clima organizacional. Se usa 35% como valor conservador dentro del rango.



4.3 Valor día-trabajo (VDT₂) — fórmula base

Todos los costos de eventos que involucran pérdida de tiempo de trabajo se calculan sobre VDT₂:



VDT₂ = Salario_mensual_bruto × 1.24 / 22 días hábiles



  Factor 1.24 incluye: SIS (~1.5%) + seguro cesantía empleador (2.4%)

                        + cotización mutual (~0.9%) + otros directos (~0.1%)



  Ejemplo: salario bruto $800.000 CLP/mes

    VDT₂ = $800.000 × 1.24 / 22 = $45.090 CLP/día



  Ausentismo  → usa VDT₂ (costo de nómina pleno sin producción)

  Presentismo → usa VDT₂ × 0.30 (trabajador presente, productividad reducida)



5. Reglas de integridad metodológica

Estas reglas son restricciones del modelo, no recomendaciones. Su aplicación es lo que hace el cálculo auditable y defendible ante cualquier interlocutor técnico, legal o financiero.





Regla

Descripción

R1

Conservadurismo sistemático

Ante dos supuestos igualmente plausibles, se usa siempre el más conservador. El ROI debe ser creíble antes que impresionante.

R2

Atribución explícita declarada

No todo el ausentismo ni presentismo es atribuible al riesgo psicosocial. El modelo declara la FAP y su fundamento estadístico (fórmula de Levin, OR Alvarado et al. 2023).

R3

Separación estricta de perspectivas

Los costos del empleador y los costos de la mutual no se suman en un mismo modelo. Son perspectivas paralelas. Sumarlos genera doble contabilización del mismo evento adverso.

R4

Transparencia total de supuestos

Cada parámetro va acompañado de su fuente, rango de variación y el impacto en el ROI si varía ±20%. El instrumento de cálculo debe incluir análisis de sensibilidad visible.

R5

Actualización normativa anual

El componente de cumplimiento normativo se revisa cada año. Ley Karin (ago. 2024) tiene reglamento en desarrollo; DS 67 tiene tablas actualizables; jurisprudencia sobre enfermedades profesionales psicosociales está en evolución activa.

R6

Etiquetado obligatorio del presentismo

El presentismo se presenta siempre con etiqueta explícita: 'costo que VoxMi revela' (empleador) o 'costo que VoxMi ayuda a reducir' (mutual). Nunca como costo evitado directo para el empleador sin mediación del argumento informacional.








Sección 6



Ejemplos Numéricos



Tres escenarios ilustrativos con parámetros base



6. Ejemplos numéricos ilustrativos

Los siguientes ejemplos aplican el modelo con los parámetros base de la Sección 4. Son ilustrativos — no constituyen proyecciones garantizadas. El instrumento interactivo permite ajustar todos los parámetros según la realidad específica de cada organización.



6.1 Ejemplo A — Empresa mediana de servicios (100 trabajadores)



Parámetros de entrada: N = 100  ·  Salario bruto promedio = $800.000 CLP/mes  ·  Sector servicios  ·  Tasa rotación = 15%  ·  Accidentabilidad = 5%  ·  P_voxmi = $600.000 CLP/mes



Componente

Costo bruto anual

α(i)

e_min

P_det

V₃ parcial

Ausentismo: 100×0.23×6.7×$45.090×12

$8.330.000

0.10

0.20

0.22

$36.652

Presentismo: 100×0.55×5.1×$45.090×0.30×12

$4.540.000

0.19

0.20

0.22

$37.973

Rotación: 100×0.15×0.35×$800K×12×0.75

$37.800.000

0.35

0.20

0.22

$582.120

Accidente: 100×0.05×$2.100.000

$10.500.000

0.30

0.20

0.22

$138.600

Contingencia: 0.22×0.15×$3.000.000

$99.000

1.00

0.30

—

$29.700

V₃ TOTAL









$825.045

V₂ cumplimiento normativo









$723.500

VALOR TOTAL (V₂ + V₃)









$1.548.545

Costo VoxMi anual









$7.200.000



ROI Ejemplo A = ($1.548.545 − $7.200.000) / $7.200.000 × 100 = −78.5%



Punto de equilibrio: P_voxmi ≤ $129.000 CLP/mes  |  o  e_min = 0.50 + P_det = 0.38 → ROI positivo



Lectura metodológica: El ROI negativo con parámetros base conservadores es un resultado metodológicamente correcto e importante. El modelo no infla el ROI para que parezca atractivo — muestra bajo qué condiciones reales el producto se justifica económicamente. Con e_min = 0.35 (percentil 25 de literatura EAP) y P_det = 0.38 (sector salud/educación), el ROI se vuelve positivo. El argumento de venta debe ajustar el modelo a la realidad del cliente, no a los parámetros base genéricos.



6.2 Ejemplo B — Mutual de seguridad (200 empresas afiliadas)



Parámetros de entrada: 200 empresas × 100 trabajadores = 20.000 trabajadores  ·  Tasa licencias SM = 8%/año  ·  Costo licencia SM = $1.200.000 CLP  ·  P_voxmi por empresa = $300.000 CLP/mes



Ahorro en prestaciones (costo evitado):

  20.000 × 0.08 × $1.200.000 × α(A)=0.10 × e_min=0.20 × P_det=0.38

  = $145.920.000 CLP/año



Costo plataforma VoxMi:

  200 empresas × $300.000/mes × 12 = $720.000.000 CLP/año



ROI Mutual = ($145.920.000 − $720.000.000) / $720.000.000 × 100 = −79.7%

Punto de equilibrio: precio por empresa ≤ $60.800 CLP/mes

Ratio ahorro/costo actual: 0.20× (por cada $1 invertido, $0.20 en prestaciones evitadas)



Lectura estratégica: El argumento económico por reducción de licencias no justifica el precio actual a escala de 200 empresas medianas. Sin embargo, el punto de equilibrio ($60.800/empresa/mes) es alcanzable si VoxMi se ofrece como servicio subsidiado incluido en la cotización para afiliados de mayor riesgo. Adicionalmente, la mutual captura valor por retención de cartera, reducción de accidentabilidad, y posicionamiento diferenciador — componentes no incluidos en este cálculo conservador.



6.3 Ejemplo C — Perspectiva inversor (proyección 3 años)



Parámetros de entrada: Año 1: 20 clientes  ·  Año 3: 120 clientes  ·  Ticket promedio: $600.000 CLP/mes  ·  Churn: 3%/mes  ·  OPEX mensual: $4.000.000 CLP



Métrica

Año 1

Año 2

Año 3

Clientes activos

20

70

120

MRR (ingresos recurrentes mensuales)

$12.000.000

$42.000.000

$72.000.000

ARR (ingresos recurrentes anuales)

$144.000.000

$504.000.000

$864.000.000

OPEX anual

$48.000.000

$48.000.000

$48.000.000

Margen operacional

−$48M*

+$456M

+$816M

LTV por cliente (ticket / churn mensual)

$20.000.000

$20.000.000

$20.000.000



*Año 1: margen negativo esperado por fase de adquisición. El modelo SaaS B2B requiere inversión inicial antes de alcanzar masa crítica de clientes.



Argumento diferenciador para el inversor: VoxMi opera en un nicho regulatorio con demanda parcialmente forzada. La Ley Karin (2024) y el Protocolo MINSAL/SUSESO crean obligaciones que las ~18.000 empresas chilenas con 50+ trabajadores deben cumplir (INE 2023). Una penetración del 0.7% equivale a 126 clientes — el escenario Año 3 del modelo. El diferenciador competitivo es DYNOR: único sistema con validación científica publicada de sensibilidad 100% vs 0% del benchmark normativo vigente.






Nota estratégica — VoxMi como complemento del CEAL-SM/SUSESO

Esta nota es de naturaleza estratégica y no forma parte del modelo metodológico. Se incluye separada del cuerpo del documento para mantener la integridad del marco técnico.



Un posible malentendido en la propuesta de valor de VoxMi es que el sistema compite con el CEAL-SM/SUSESO o busca reemplazarlo. Esto es incorrecto y debe aclararse desde el primer contacto comercial.



El CEAL-SM/SUSESO es obligatorio por protocolo, opera en plataforma SUSESO, y genera el resultado normativo bienal que la R.E. N°1.448 exige. No es reemplazable por ningún sistema privado. VoxMi no lo reemplaza ni lo compite.



VoxMi opera en la ventana de invisibilidad estructural que el propio diseño del CEAL-SM genera: los 21 meses entre aplicaciones bienales donde el instrumento normativo tiene sensibilidad 0% para deterioro concentrado. VoxMi cubre esa ventana con sensibilidad 100% desde el mes 3.



CEAL-SM/SUSESO (obligatorio)

VoxMi (complementario)

Medición bienal obligatoria por protocolo

Monitoreo continuo mensual

Datos en plataforma SUSESO (regulador)

Datos propios de la organización

Diagnóstico organizacional normativo

Señal de alerta temprana operacional

Resultado: semáforo de riesgo bienal

Resultado: índice dinámico mensual accionable

Sensibilidad intraciclo: 0%

Sensibilidad desde mes 3: 100%

Cobertura: 27% del universo obligado (SUSESO 2023)

Cubre también el 73% que aún no ha medido



El empleador aplica el CEAL-SM porque debe hacerlo. Contrata VoxMi porque quiere gestionar, no solo medir. Son instrumentos complementarios con propósitos distintos en momentos distintos del ciclo organizacional.



VoxMi — Metodología ROI v1.0  ·  Confidencial  ·  Pág. 7