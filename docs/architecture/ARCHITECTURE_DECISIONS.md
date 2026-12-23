# ARCHITECTURE DECISIONS - VoxMi ABM

Este documento registra las decisiones arquitectónicas y metodológicas que no pueden inferirse directamente del código.

---

## 1. Predictor Z - Pesos β₁ y β₂

**Decisión:** `β₂ = 1.6` > `β₁ = 1.2`

**Fundamento:** El predictor Z combina historia crónica (IRC) con historia reciente (IRA). El mayor peso en β₂ refleja que la historia crónica tiene más inercia y es más predictiva de eventos futuros que la historia reciente. Basado en calibración con datos CEAL-SM 2023 (N=768.505).

**Ubicación en código:** `voxmi_ml_abm.py` → `NucleoDinamico.calcular_probabilidad_evento()`

---

## 2. Bisección - Intervalo de búsqueda [-20, 5]

**Decisión:** Intervalo de bisección para α₀ = `[-20, 5]`

**Fundamento:** El rango cubre todos los casos observados en la calibración:
- α₀ negativo (hasta -20): Organizaciones con muy bajo riesgo basal
- α₀ positivo (hasta +5): Organizaciones con alto riesgo basal
El límite superior +5 es un bound conservador que evita sobreajuste en organizaciones pequeñas.

**Ubicación en código:** `preprocesamiento.py` → `calibrar_alpha0()`

---

## 3. Baseline - Seed fija en 0

**Decisión:** Baseline se calcula con `seed = 0`

**Fundamento:** La Proposición P8 (ΔIEP) requiere un baseline determinístico y reproducible. La semilla 0 garantiza que la simulación base sea idéntica en cada ejecución, permitiendo medir ΔIEP sin ruido estocástico.

**Ubicación en código:** `simulacion.py` → `calcular_baseline()`

---

## 4. Ley Karin - Factor γ_a para VA y CR

**Decisión:** `γ_a_VA_CR = 0.28` vs `γ_a = 0.20`

**Fundamento:** Las dimensiones VA (Violencia Acoso) y CR (Carga Relacional) tienen un carácter agudo extremo según la Ley Karin 21.643. El factor elevado (0.28 vs 0.20) refleja el mayor impacto de estos eventos en la dinámica de riesgo. Basado en literatura y validación con datos post-Ley Karin.

**Ubicación en código:** `voxmi_ml_abm.py` → `NucleoDinamico.actualizar_ira()`

---

## 5. Suma de Pesos IEP = 2.815

**Decisión:** `SUMA_PESOS_IEP = 2.815` (no 1.0)

**Fundamento:** Los pesos IEP no están normalizados a 1.0 porque representan la contribución relativa de cada dimensión en la escala original de CEAL-SM. La suma 2.815 emerge de la calibración con datos nacionales (N=768.505) y mantiene la escala del IEP en rango [1,4]. Una normalización a 1.0 comprimiría el rango y perdería capacidad discriminativa.

**Ubicación en código:** `voxmi_ml_abm.py` → `PESOS_IEP`, `SUMA_PESOS_IEP`

---

## 6. Normalización CEAL-SM → VoxMi

**Decisión:** Normalización `1 + (puntaje_bruto / max_puntaje) * 3` en lugar de `5 - valor`

**Fundamento:** Los puntajes dimensionales en BD están en rangos variables (CT: 0-12, RC: 0-32, etc.), no en escala [0-4]. La fórmula `5 - valor` produciría valores negativos. La normalización correcta mantiene el rango [1,4].

**Ubicación en código:** `abm_service.py` → `_obtener_df_ceal_organizacion()`

---

## 7. Orden de precedencia de estados R1-R5

**Decisión:** R5 se evalúa antes que R3

**Fundamento:** Una organización en recuperación (IEP descendente) puede tener IGR elevado por inercia. Evaluar R3 antes que R5 produciría un diagnóstico erróneo (sedimentación cuando en realidad hay mejora). R5 debe primar sobre R3.

**Ubicación en código:** `abm_service.py` → `clasificar_estado()`

---

## Referencias

- Memoria Técnica MT TRL3 v6.0, Capítulos 3, 4, 5, 11
- Manual CEAL-SM SUSESO, Tabla 2
- Ley Karin 21.643 (Violencia y Acoso Laboral)
- CEAL-SM 2023, N=768.505