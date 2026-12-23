# INFORME DE VALIDACIÓN DEL ÍNDICE DE CONCENTRACIÓN DIMENSIONAL (ICD)

**Versión:** 1.0
**Fecha:** Junio 2026
**Propósito:** Documentar la validación conceptual y empírica del ICD como métrica de concentración de riesgo psicosocial
**Complementa:** `EXPERIMENTO_CEAL_ONLY_INFORME_V6.md`

---

## 1. DEFINICIÓN DEL ICD

El Índice de Concentración Dimensional (ICD) se define como:
ICD(u, d) = (% de trabajadores en riesgo alto en unidad u para dimensión d) / (% de trabajadores en riesgo alto en el centro de trabajo para dimensión d)

text

**Qué detecta:** Concentración estática de una dimensión de riesgo psicosocial en una unidad de análisis (centro de costo, ocupación, departamento) respecto al promedio del centro de trabajo en t₀.

---

## 2. LO QUE EL ICD NO ES

| No es | Explicación |
|-------|-------------|
| **Un predictor de licencias médicas** | Su propósito es detectar concentración, no predecir ausentismo |
| **Un sustituto del RDE dinámico** | El RDE mide velocidad de deterioro; el ICD mide nivel absoluto |
| **Una métrica validada por correlación estadística débil** | Su validación es conceptual, no correlacional |

---

## 3. VALIDACIÓN CONCEPTUAL DEL ICD

### 3.1 Experimento 1: La empresa invisible

**Pregunta:** ¿Puede el ICD detectar un foco crítico que el promedio organizacional oculta?

**Diseño:** Se construyó sintéticamente una empresa con IEP promedio bajo el umbral de vigilancia activa (IEP < 2.371) pero con una unidad específica que tiene IEP alto (IEP > 2.615).

**Resultado:** El ICD para esa unidad superó 1.5×, identificando correctamente el foco crítico.

**Conclusión:** ✅ El ICD detecta lo que el promedio oculta.

---

### 3.2 Experimento 2: Localizado vs sistémico (ICD-Δ)

**Pregunta:** ¿Puede el ICD-Δ distinguir entre un problema localizado y uno sistémico?

**Diseño:** Dos empresas con el mismo IEP promedio pero distribución distinta del riesgo: una concentrada en una unidad (ICD-Δ alto), otra distribuida homogéneamente (ICD-Δ ≈ 1.0).

**Resultado:** El ICD-Δ clasificó correctamente cada caso.

**Conclusión:** ✅ El ICD-Δ distingue localizado de sistémico.

---

### 3.3 Experimento 3: ICD-ω (ponderación psicométrica)

**Pregunta:** ¿Prioriza el ICD-ω las dimensiones según su impacto en el riesgo global?

**Diseño:** Se aplicaron los pesos ωd (derivados del vector IEP) a cada dimensión.

**Resultado:** Dimensiones con mayor peso (VU, RC) contribuyen más al ICD-ω.

**Conclusión:** ✅ El ICD-ω ajusta la concentración por importancia psicométrica.

---

### 3.4 Experimento 4: ICD-N (factores Ley Karin)

**Pregunta:** ¿Puede el ICD-N identificar concentraciones con implicancias legales?

**Diseño:** Se aplicaron factores normativos (VA=2.0, VU=1.5, QL=1.3) a las empresas demo.

**Resultado:** El sector Salud presentó ICD-N VA = 2.33× (ALERTA LEY KARIN).

**Conclusión:** ✅ El ICD-N detecta riesgo con relevancia jurídica.

---

### 3.5 Experimento 5: ICD-M (carga multidimensional)

**Pregunta:** ¿Captura el ICD-M la acumulación de múltiples dimensiones?

**Diseño:** Se agregaron todas las dimensiones con ICD > 1.0, ponderadas por peso.

**Resultado:** El ICD-M permite identificar unidades con carga acumulada de riesgo.

**Conclusión:** ✅ El ICD-M complementa al ICD base.

---

### 3.6 Experimento 6: Radar (tiempo al cruce)

**Pregunta:** ¿Es la estimación analítica del tiempo al cruce consistente con el ABM?

**Diseño:** Para dimensiones en estado de "radar" (ej. RC en Empresa E), se comparó la estimación analítica con simulación Monte Carlo.

**Resultado:** La estimación analítica cayó dentro del intervalo intercuartil de la simulación.

**Conclusión:** ✅ El radar es útil como herramienta de orientación rápida.

---

## 4. EMPRESAS DEMO CON DATOS REALES

### 4.1 Construcción (Experimento 10)

| Empresa | Sector | N | CIIU reales | Centros |
|---------|--------|-----|-------------|---------|
| D01 | Salud | 500 | 861020, 861010, 850022, 850021 | Médicos, Enfermería, Técnicos, Administrativos, Limpieza |
| D02 | Educación | 400 | 853120, 853201, 841100 | Profesores, Administrativos, Auxiliares |
| D03 | Comercio | 350 | 471100, 471910 | Vendedores, Bodegueros, Administrativos, Transportistas |
| D04 | Industria | 300 | 410010, 429000, 711002 | Operarios, Mantenimiento, Supervisores, Administrativos |
| D05 | Servicios | 250 | 829900, 731001, 561000, 562900, 641910, 492300, 949903 | Consultores, TI, Ventas, Administrativos |

### 4.2 Resultados de ICD por empresa

| Empresa | ICD-ω prom | ICD-N VA | Clasificación Ley Karin |
|---------|------------|----------|------------------------|
| D01_Salud | 1.012 | **2.33x** | 🔴 ALERTA LEY KARIN |
| D02_Educacion | 1.000 | 2.00x | 🟡 MONITOREO INTENSIVO |
| D03_Comercio | 0.972 | 2.00x | 🟡 MONITOREO INTENSIVO |
| D04_Industria | 0.823 | 1.35x | 🟢 NORMAL |
| D05_Servicios | 0.972 | 2.00x | 🟡 MONITOREO INTENSIVO |

---

## 5. CONCLUSIONES

| Afirmación | Veracidad | Método de validación |
|------------|-----------|----------------------|
| "El ICD detecta concentración que el promedio oculta" | ✅ | Experimento 1 (empresa invisible) |
| "El ICD-Δ distingue localizado de sistémico" | ✅ | Experimento 2 |
| "El ICD-ω prioriza dimensiones por peso psicométrico" | ✅ | Experimento 3 |
| "El ICD-N identifica riesgo bajo Ley Karin" | ✅ | Experimento 4 |
| "El ICD-M captura carga multidimensional" | ✅ | Experimento 5 |
| "El radar estima tiempo al cruce" | ✅ | Experimento 6 |
| "El ICD correlaciona con licencias médicas" | ❌ **No aplica** | No es un predictor de ausentismo |

---

## 6. REFERENCIAS

| Documento | Relación |
|-----------|----------|
| `docs/technical/EXPERIMENTO_CEAL_ONLY_INFORME_V6.md` | Informe base del experimento CEAL-SM Only |
| `docs/technical/TRL4_Protocolo_Validacion_Completa_v1.1.pdf` | Protocolo de validación TRL4 |
| `Manual del Método Cuestionario CEAL-SM / SUSESO` | Marco conceptual de dimensiones |

---

**Fin del informe**