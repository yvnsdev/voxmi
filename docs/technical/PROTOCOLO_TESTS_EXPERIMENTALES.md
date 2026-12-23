PROTOCOLO DE TESTS EXPERIMENTALES - VALIDACIÓN ICD

**Versión:** 1.0
**Fecha:** Junio 2026
**Propósito:** Especificar los tests experimentales a ejecutar sobre CEAL-SM 2023 y licencias para validar el Índice de Concentración Dimensional (ICD)

---

## 1. CONTEXTO

Este documento define los tests experimentales para validar empíricamente el **Índice de Concentración Dimensional (ICD)** utilizando:

- **CEAL-SM 2023:** 768,505 registros (corpus nacional)
- **Licencias médicas Isapres 2020-2023:** 7,152,849 registros (solicitadas específicamente por salud mental, F00-F99)

El ICD se define como:
ICD(u, d) = (Puntaje promedio en dimensión d en la unidad u) / (Puntaje promedio nacional en dimensión d)

text

---

## 2. TEST 1: CURVAS ROC PARA VALIDAR UMBRALES ICD

### 2.1 Objetivo
Determinar empíricamente el umbral óptimo de ICD por dimensión que maximiza sensibilidad y especificidad para predecir licencias por salud mental.

### 2.2 Método
- **Variable dependiente:** Tiene licencia SM en el período (sí/no, por sector)
- **Variables independientes:** ICD por dimensión (CT, EM, DP, RC, CR, QL, CM, IT, TV, CJ, VU, VA)
- **Métrica:** Área bajo la curva (AUC), sensibilidad, especificidad
- **Umbral óptimo:** Índice de Youden (sensibilidad + especificidad - 1)

### 2.3 Output esperado
- Tabla de AUC por dimensión
- Tabla de umbrales óptimos por dimensión
- Matriz de confusión para el umbral propuesto (1.5x)
- Curvas ROC exportadas

### 2.4 Código base

```python
# scripts/test_roc_icd.py
import sqlite3
import pandas as pd
import numpy as np
from sklearn.metrics import roc_curve, auc, confusion_matrix
import matplotlib.pyplot as plt

def calcular_icd_por_sector():
    """Calcula ICD promedio por sector y dimensión"""
    pass

def calcular_roc():
    """Calcula curva ROC para cada dimensión"""
    pass

def umbral_optimo(fpr, tpr, thresholds):
    """Calcula umbral óptimo usando índice de Youden"""
    youden = tpr - fpr
    idx = np.argmax(youden)
    return thresholds[idx]
3. TEST 2: REGRESIÓN LOGÍSTICA PARA PREDICCIÓN DE LICENCIAS
3.1 Objetivo
Construir modelo predictivo de licencias SM a nivel de sector usando ICD por dimensión.

3.2 Método
División datos: 80% entrenamiento, 20% test

Modelo: Regresión logística multivariada

Métricas: Accuracy, Precision, Recall, F1, AUC

3.3 Output esperado
Coeficientes del modelo por dimensión

Importancia relativa de cada dimensión

Métricas de desempeño en test

3.4 Código base
python
# scripts/test_regresion_logistica.py
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import classification_report, roc_auc_score

def entrenar_modelo(X_train, y_train):
    modelo = LogisticRegression(max_iter=1000)
    modelo.fit(X_train, y_train)
    return modelo

def importancia_variables(modelo, feature_names):
    coef = pd.DataFrame({
        'variable': feature_names,
        'coeficiente': modelo.coef_[0],
        'odds_ratio': np.exp(modelo.coef_[0])
    })
    return coef.sort_values('coeficiente', ascending=False)
4. TEST 3: ANÁLISIS DE SUPERVIVENCIA
4.1 Objetivo
Modelar el tiempo que tarda una unidad de análisis en alcanzar el evento (primera licencia SM).

4.2 Método
Modelo: Kaplan-Meier por sector

Regresión de Cox: Hazard Ratio por ICD

Censura: Unidades sin licencia en el período

4.3 Output esperado
Curvas de supervivencia por sector

Hazard Ratio por dimensión

Tiempo medio hasta evento

4.4 Código base
python
# scripts/test_supervivencia.py
from lifelines import KaplanMeierFitter, CoxPHFitter

def kaplan_meier_por_sector(df, sector):
    kmf = KaplanMeierFitter()
    kmf.fit(df['tiempo'], df['evento'])
    return kmf

def cox_regresion(df, covariables):
    cph = CoxPHFitter()
    cph.fit(df, duration_col='tiempo', event_col='evento', formula=covariables)
    return cph
5. TEST 4: CLUSTERING POR PERFIL DE RIESGO
5.1 Objetivo
Identificar perfiles de organizaciones según su patrón de ICD por dimensión.

5.2 Método
Algoritmo: K-means clustering

Número de clusters: Método del codo y silhouette score

Validación: Comparar tasa de licencias entre clusters

5.3 Output esperado
Número óptimo de clusters

Centroides de cada cluster (perfil ICD)

Distribución de sectores por cluster

Tasa de licencias por cluster

5.4 Código base
python
# scripts/test_clustering.py
from sklearn.cluster import KMeans
from sklearn.metrics import silhouette_score
import matplotlib.pyplot as plt

def metodo_codo(df, max_k=10):
    inercias = []
    for k in range(1, max_k+1):
        kmeans = KMeans(n_clusters=k, random_state=42)
        kmeans.fit(df)
        inercias.append(kmeans.inertia_)
    return inercias

def silhouette_optimo(df, max_k=10):
    scores = []
    for k in range(2, max_k+1):
        kmeans = KMeans(n_clusters=k, random_state=42)
        labels = kmeans.fit_predict(df)
        scores.append(silhouette_score(df, labels))
    return scores
6. TEST 5: ÁRBOLES DE DECISIÓN
6.1 Objetivo
Generar reglas simples y accionables para priorizar intervenciones.

6.2 Método
Algoritmo: DecisionTreeClassifier con profundidad limitada (3-4)

Variables: ICD por dimensión, sector

Output: Reglas en formato if-then-else

6.3 Output esperado
Reglas de decisión en lenguaje natural

Árbol visualizado

Precisión de cada regla

6.4 Código base
python
# scripts/test_arboles.py
from sklearn.tree import DecisionTreeClassifier, export_text, plot_tree

def generar_reglas(X, y, feature_names):
    clf = DecisionTreeClassifier(max_depth=3, random_state=42)
    clf.fit(X, y)
    reglas = export_text(clf, feature_names=feature_names)
    return reglas, clf
7. TEST 6: VALIDACIÓN CRUZADA TEMPORAL
7.1 Objetivo
Validar que el modelo predictivo funciona en diferentes períodos.

7.2 Método
Escenario 1: Entrenar 2020-2021, test 2022-2023

Escenario 2: Entrenar 2020-2022, test 2023

Métrica: Comparar AUC entre escenarios

7.3 Output esperado
AUC por período de entrenamiento

Estabilidad de coeficientes

Detección de cambios estructurales

7.4 Código base
python
# scripts/test_validacion_temporal.py
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import roc_auc_score

def validacion_temporal(X_train, y_train, X_test, y_test):
    modelo = LogisticRegression(max_iter=1000)
    modelo.fit(X_train, y_train)
    y_pred_proba = modelo.predict_proba(X_test)[:, 1]
    auc_score = roc_auc_score(y_test, y_pred_proba)
    return auc_score, modelo
8. ESTRUCTURA DE DATOS REQUERIDA
8.1 Tabla ceal_sm_2023
Columna	Tipo	Descripción
ciiu_ct	str	Clasificador de actividad económica
ciiu_ct_texto	str	Descripción del sector
QD1-QD3	int	Preguntas de carga de trabajo (CT)
ED1-ED2, HE2	int	Preguntas de exigencias emocionales (EM)
DP2-DP4	int	Preguntas de desarrollo profesional (DP)
...	...	...
8.2 Tabla licencias_enriquecida
Columna	Tipo	Descripción
sector	str	Sector económico
anio	int	Año de la licencia
dias_licencia	int	Días de duración
es_salud_mental	int	1 si es salud mental
9. EJECUCIÓN DE TESTS
9.1 Orden recomendado
Orden	Test	Prioridad	Dependencia
1	Curvas ROC	🔴 Alta	Ninguna
2	Regresión logística	🔴 Alta	Test 1
3	Árboles de decisión	🟠 Media	Test 2
4	Clustering	🟠 Media	Ninguna
5	Supervivencia	🟡 Baja	Test 2
6	Validación temporal	🟡 Baja	Test 2
9.2 Comandos de ejecución
bash
cd C:\Users\Usuario\.vscode\mvp\backend

# Crear directorio de scripts
mkdir scripts 2>nul

# Test 1: Curvas ROC
python scripts/test_roc_icd.py

# Test 2: Regresión logística
python scripts/test_regresion_logistica.py

# Test 3: Árboles de decisión
python scripts/test_arboles.py

# Test 4: Clustering
python scripts/test_clustering.py
10. CRITERIOS DE ACEPTACIÓN
Test	Criterio	Umbral
ROC	AUC por dimensión	> 0.70
Regresión logística	Accuracy	> 0.75
Regresión logística	AUC	> 0.80
Árboles	Profundidad	<= 4
Clustering	Silhouette score	> 0.50
Supervivencia	Log-rank p-value	< 0.05
Validación temporal	Diferencia AUC	< 0.10
11. OUTPUTS ESPERADOS
Test	Archivo de salida	Formato
ROC	outputs/roc_auc.csv	CSV
ROC	outputs/curvas_roc.png	PNG
Regresión	outputs/modelo_coef.csv	CSV
Regresión	outputs/metricas_clasificacion.txt	TXT
Árboles	outputs/reglas_intervencion.txt	TXT
Clustering	outputs/clusters.csv	CSV
Supervivencia	outputs/supervivencia.png	PNG
12. REFERENCIAS
Documento	Relación
CEAL-SM 2023 (N=768,505)	Datos de entrada
Licencias Isapres 2020-2023	Ground truth
Manual del Método CEAL-SM / SUSESO	Definición de dimensiones
docs/technical/EXPERIMENTO_CEAL_ONLY_INFORME_V5.md	Diseño experimental
Fin del documento