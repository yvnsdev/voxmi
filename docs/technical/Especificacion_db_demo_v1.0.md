# ESPECIFICACIÓN TÉCNICA — Base de Datos Demo VoxMi v1.0
<!-- Fecha: 2026-07-05 | Fuente empírica: CEAL-SM 2023 N=768.505 -->
<!-- Estado: APROBADO PARA IMPLEMENTACIÓN -->
<!-- Implementa: Claude Code (agente CTO) — próxima sesión -->

## Propósito

Reconstrucción completa de la base de datos demo para 11 organizaciones,
emulando fielmente la estructura de una base de datos CEAL-SM real.

### Problemas de la base anterior que motivan esta reconstrucción

- [EVIDENCIA DIRECTA] `*_puntaje` almacenaba suma de ítems sin normalizar — pipeline dividía por `/4.0` fijo, incorrecto para dimensiones con ≠4 ítems
- [EVIDENCIA DIRECTA] GHQ-12 individual ausente — personalización de pesos por correlación inactiva en todas las organizaciones
- [EVIDENCIA DIRECTA] `*_nivel` siempre NULL — clasificación semafórica nunca calculada
- [EVIDENCIA DIRECTA] Dotaciones cruzadas Empresa B/D — valores intercambiados
- [EVIDENCIA DIRECTA] Tasa de respuesta 100% artificial — no modela no-respuesta real
- [EVIDENCIA DIRECTA] 5 agentes con dims < 1.0 en DB — fuera del rango CEAL-SM [0,4]

---

## 1. Estructura de tablas — esquema objetivo

### 1.1 Tabla: `ceal_sm_respuesta`

Una fila por trabajador. Contiene ítems individuales CEAL-SM, GHQ-12 y puntajes calculados.

```
id                TEXT PK
aplicacion_id     FK → ceal_sm_aplicacion
trabajador_id     FK → trabajador
ciiu              TEXT — código sector CIIU del centro de costo

-- Ítems CEAL-SM (INTEGER, escala 0-4 salvo excepciones indicadas)
QD1, QD2, QD3                              -- CT
ED1, ED2, HE2                              -- EM
DP2, DP3, DP4                              -- DP
MW1, PR2, RE1, RE2, RE3, CL1, CL2, CL3    -- RC
CO2, CO3, IT1                              -- CR
QL3, QL4, SS1, SS2                         -- QL
SC1, SC2, SW1, SW3                         -- CM (escala 0-4, corregido de 0-5)
IW1, IW2, IW3                              -- IT
WF2, WF3, WF5                              -- TV
TE1, TM1, TM2, TM4, JU1, JU2, JU4         -- CJ
VU1, VU2, VU3, VU4, VU5, VU6              -- VU (escala 1-4)
CQ1, UT1, HSM1, SH1, PV1, AL, HO          -- VA (condicional)

-- Ítems GHQ-12 (INTEGER, escala 1-4)
GHQ1, GHQ2, GHQ3, GHQ4, GHQ5, GHQ6
GHQ7, GHQ8, GHQ9, GHQ10, GHQ11, GHQ12

-- Puntajes calculados (REAL = promedio de ítems de esa dimensión)
ct_puntaje, em_puntaje, dp_puntaje, rc_puntaje
cr_puntaje, ql_puntaje, cm_puntaje, it_puntaje
tv_puntaje, cj_puntaje, vu_puntaje, va_puntaje

-- Niveles semafóricos (TEXT = BAJO/MEDIO/ALTO según percentil nacional)
ct_nivel, em_nivel, dp_nivel, rc_nivel
cr_nivel, ql_nivel, cm_nivel, it_nivel
tv_nivel, cj_nivel, vu_nivel, va_nivel

-- Score GHQ-12
ghq12_score   INTEGER -- suma GHQ1..GHQ12, rango 12-48

created_at    TEXT
```

### 1.2 Tabla: `licencias_medicas`

Una fila por episodio de licencia. Vinculada al trabajador.

```
id                  TEXT PK
trabajador_id       FK → trabajador
organizacion_id     TEXT
anio                INTEGER
mes                 INTEGER  -- 1-12
dias_licencia       INTEGER
es_salud_mental     BOOLEAN  -- TRUE si diagnóstico CIE-10 F00-F99
codigo_diagnostico  TEXT     -- código CIE-10
created_at          TEXT
```

### 1.3 Tabla: `organizacion` — correcciones requeridas

```sql
-- Corregir dotaciones cruzadas B/D
UPDATE organizacion SET dotacion_referencia = 45
  WHERE razon_social LIKE '%Empresa B%';
UPDATE organizacion SET dotacion_referencia = 80
  WHERE razon_social LIKE '%Empresa D%';

-- Poblar dotaciones NULL con N trabajadores reales
UPDATE organizacion SET dotacion_referencia = 400
  WHERE razon_social LIKE '%Colegio San Carlos%';
UPDATE organizacion SET dotacion_referencia = 250
  WHERE razon_social LIKE '%Consultora Pro%';
UPDATE organizacion SET dotacion_referencia = 500
  WHERE razon_social LIKE '%Hospital Metropolitano%';
UPDATE organizacion SET dotacion_referencia = 300
  WHERE razon_social LIKE '%Metalurgica%';
UPDATE organizacion SET dotacion_referencia = 350
  WHERE razon_social LIKE '%Retail Express%';
```

### 1.4 Campo `personas_meses`

```
personas_meses = dotacion_referencia × meses_en_ciclo
Para ciclo biennial CEAL-SM: meses_en_ciclo = 24
```

Agregar a tabla `calibracion` o `organizacion` si no existe.

---

## 2. Escalas de ítems — fuente CEAL-SM 2023

**Todos los ítems confirmados con N=768.505 [EVIDENCIA DIRECTA]**

| Dim | Ítems | Escala | N ítems | Normalización | Descripción |
|---|---|---|---|---|---|
| CT | QD1, QD2, QD3 | 0–4 | 3 | Promedio/4 | Carga de Trabajo |
| EM | ED1, ED2, HE2 | 0–4 | 3 | Promedio/4 | Exigencias Emocionales |
| DP | DP2, DP3, DP4 | 0–4 | 3 | Promedio/4 | Doble Presencia |
| RC | MW1, PR2, RE1, RE2, RE3, CL1, CL2, CL3 | 0–4 | 8 | Promedio/4 | Reconocimiento |
| CR | CO2, CO3, IT1 | 0–4 | 3 | Promedio/4 | Calidad de Rol |
| QL | QL3, QL4, SS1, SS2 | 0–4 | 4 | Promedio/4 | Calidad de Liderazgo |
| CM | SC1, SC2, SW1, SW3 | 0–4 * | 4 | Promedio/4 | Compañerismo |
| IT | IW1, IW2, IW3 | 0–4 | 3 | Promedio/4 | Inseguridad Trabajo |
| TV | WF2, WF3, WF5 | 0–4 | 3 | Promedio/4 | Tiempo de Trabajo |
| CJ | TE1, TM1, TM2, TM4, JU1, JU2, JU4 | 0–4 | 7 | Promedio/4 | Justicia |
| VU | VU1–VU6 | 1–4 † | 6 | Promedio/4 | Violencia/Acoso (condicional) |
| VA | CQ1, UT1, HSM1, SH1, PV1, AL, HO | 0–4 | 7 | Promedio/4 | Violencia Ajena (condicional) |

`*` CM: base CEAL-SM 2023 tiene escala 0–5. Los datos demo deben generarse en 0–4 (el pipeline ya corrige el valor=5).

`†` VU: escala 1–4. El cero no es válido para esta dimensión.

**GHQ-12: escala 1–4 por ítem, score total 12–48, media nacional=21.23 [EVIDENCIA DIRECTA]**

---

## 3. Distribuciones dimensionales — ancla empírica CEAL-SM 2023

**Fuente: CEAL-SM 2023, N=768.505 [EVIDENCIA DIRECTA]**

| Dim | Media | Std | P10 | P50 | P90 |
|---|---|---|---|---|---|
| CT | 1.260 | 0.970 | 0.000 | 1.000 | 2.667 |
| EM | 1.336 | 1.131 | 0.000 | 1.000 | 3.000 |
| DP | 0.959 | 0.951 | 0.000 | 0.667 | 2.333 |
| RC | 0.712 | 0.696 | 0.000 | 0.500 | 1.625 |
| CR | 1.291 | 0.996 | 0.000 | 1.333 | 2.667 |
| QL | 0.782 | 0.915 | 0.000 | 0.333 | 2.000 |
| CM | 0.782 | 0.872 | 0.000 | 0.500 | 2.000 |
| IT | 1.086 | 1.132 | 0.000 | 0.667 | 2.667 |
| TV | 1.322 | 1.161 | 0.000 | 1.000 | 3.000 |
| CJ | 1.148 | 0.876 | 0.000 | 1.000 | 2.286 |
| VU | 1.595 | 0.640 | 1.000 | 1.333 | 2.500 |
| VA | 0.135 | 0.294 | 0.000 | 0.000 | 0.429 |

### Correlaciones dimensión × GHQ-12 [EVIDENCIA DIRECTA]

| Dim | Correlación | Nivel |
|---|---|---|
| TV | 0.5959 | Alta — precursora primaria |
| RC | 0.5849 | Alta — precursora primaria |
| VU | 0.5506 | Alta — precursora primaria |
| CJ | 0.5394 | Alta |
| EM | 0.5374 | Alta |
| CT | 0.4654 | Moderada |
| CR | 0.4681 | Moderada |
| QL | 0.4111 | Moderada |
| DP | 0.4053 | Moderada |
| VA | 0.3889 | Moderada |
| CM | 0.3780 | Moderada |
| IT | 0.3646 | Moderada |

---

## 4. Perfiles de riesgo por organización

| Organización | N trab. | CIIU | Percentil | IGR0 real |
|---|---|---|---|---|
| Empresa A – Ciclo Activo | 150 | CIIUSII_829900 | P60 | 0.0624 |
| Empresa B – Diagnóstico | 45 | CIIUSII_829900 | P75 | 0.1123 |
| Empresa C – Comité Activo | 200 | CIIUSII_829900 | P50 | 0.0432 |
| Empresa D – Inicio Proceso | 80 | CIIUSII_829900 | P85 | 0.1668 |
| Empresa E – Nuevo Ciclo | 120 | CIIUSII_829900 | P30 | 0.0138 |
| Empresa F – DYNOR | 80 | CIIUSII_829900 | P40 | 0.0287 |
| Colegio San Carlos | 400 | CIIUSII_850022 | P50 | 0.0728 |
| Consultora Pro | 250 | CIIUSII_702000 | P25 | 0.0096 |
| Hospital Metropolitano | 500 | CIIUSII_861020 | P70 | 0.1364 |
| Metalúrgica del Sur | 300 | CIIUSII_241000 | P60 | 0.0650 |
| Retail Express | 350 | CIIUSII_471100 | P55 | 0.0789 |

[EVIDENCIA DIRECTA] IGR0_real derivado de muestras estratificadas por percentil CIIU desde CEAL-SM 2023 (N=768.505). Los valores anteriores (0.22-0.42) eran proyecciones del IGR dinámico, no del IGR estático de equilibrio — distinción resuelta en sesión 2026-07-05.

---

## 5. Licencias de salud mental — especificación de poblamiento

- **Período:** 12 meses (meses 1–12 del ciclo CEAL-SM)
- **Distribución mensual:** uniforme con variación ±30%, picos en meses 3, 6, 9
- **Días por licencia:** distribución lognormal, media=7 días, std=5 días, max=60 días
- **Códigos CIE-10:** F32 (40%), F41 (30%), F43 (20%), F33 (10%)
- **Correlación con GHQ-12:** trabajadores con licencia SM deben tener ghq12_score > P75 nacional (score > 24)

---

## 6. Personas-meses

```python
personas_meses = N_trabajadores × 24  # ciclo biennial CEAL-SM

# Impacto en personalización de pesos:
# tasa_respuesta = N_respuestas / dotacion_referencia
# tasa >= 0.80 → beta=0.00 (100% datos locales)
# tasa  < 0.30 → beta=0.90 (90% ML global)
```

**Tasa de respuesta objetivo:** 70–85% para N<200, 60–75% para N≥200.
No usar tasa 100% — artificial y estadísticamente irreal.

---

## 7. Instrucciones de implementación

### 7.1 Orden de ejecución obligatorio

```
Paso 1: Corregir dotaciones cruzadas Empresa B/D
Paso 2: Poblar personas_meses
Paso 3: Vaciar ceal_sm_respuesta y repoblar con ítems individuales
Paso 4: Calcular *_puntaje y *_nivel para cada fila
Paso 5: Vaciar y repoblar licencias_medicas
Paso 6: Verificar TrabajadorAdapter.cargar_dimensiones_individuales()
Paso 7: Verificar IRC0/IRA0 > 0 para todos los agentes
Paso 8: Verificar personalizar_pesos() sin error (GHQ12 disponible)
```

### 7.2 Semilla de aleatoriedad

```python
seed = hash(org_id) % 2**32  # reproducible por organización
```

### 7.3 Validaciones post-generación obligatorias

- N_respuestas por organización = N_trabajadores × tasa_objetivo (±5%)
- Todos los ítems CEAL en rango válido (0–4, VU: 1–4)
- GHQ1..GHQ12 en rango [1,4]
- ghq12_score en rango [12,48]
- IGR0 calculado dentro de ±0.03 del target por organización
- % licencias SM dentro de ±1% del target
- Ningún `*_nivel` NULL
- personas_meses > 0 para todas las organizaciones

---

## 8. Corrección normalización — trabajador_adapter.py

**Bug crítico a corregir en la misma sesión:**

La función `cargar_dimensiones_individuales()` divide por `/4.0` fijo.
Verificar si `*_puntaje` es promedio (ya en [0,4]) o suma antes de aplicar corrección.

```python
# Si *_puntaje es promedio de ítems (rango [0,4]):
dim_norm = puntaje / 4.0  # correcto para todas las dims

# Caso especial VU (rango [1,4]):
vu_norm = max(0.0, (vu_puntaje - 1.0) / 3.0)  # o clip post-normalización
```

Documentar cuál es el caso con [EVIDENCIA DIRECTA] después de verificar la nueva DB.

---

## 9. Criterio de éxito

La implementación está completa cuando:

- [ ] `app.main` levanta sin errores con los nuevos datos
- [ ] `SimulationEngine` inicializa 150/150 agentes (Empresa A) con IRC0/IRA0 > 0
- [ ] `personalizar_pesos()` ejecuta sin error para todas las organizaciones
- [ ] `get_estado_actual()` retorna `estado_relativo` y `estado_nacional` para todos los agentes
- [ ] IGR0 de las 11 organizaciones dentro del rango empírico real [0.009, 0.167] derivado de CEAL-SM 2023. Ver tabla §4 para valores por organización.
- [ ] Reporte final: tabla IGR0_real vs IGR0_target por organización

---

## Referencias

- CEAL-SM 2023: N=768.505 trabajadores, archivo `T-06653-2025 base_cealsm_2023_col_seleccionadas.xlsx`
- Manual Técnico §8.3 v1.2: umbrales IGR_REFERENCIA=0.3299, IGR_ALERTA=0.4270, IGR_CRITICO=0.4736
- Protocolo ODD 2020 (Grimm et al.): toda decisión con ancla empírica documentada
- Auditoría sesión 2026-07-05: ver memoria del proyecto `.claude/projects/`