📊  VOXMi ML v2.0 - Informe Detallado
Fecha de generación: 2026-03-02 03:50:54
Versión: 2.0
🎯  Resumen Ejecutivo
Este informe consolida los resultados de los 4 ejercicios de Machine Learning implementados en
VOXMi v2.0, diseñados para calibrar, segmentar, detectar cambios y priorizar unidades de análisis
en el contexto del piloto TRL4.
📈  Ejercicio #1: Calibración Bayesiana
Configuración
Parámetro Valor
Organización ORG_001
Sector educacion
Prior p_base 0.0151
Fuente prior CEAL-SM 2023
Confianza prior media
📊  Evolución de p_base
Período p_base Eventos IC 95% Confianza
1 meses 0.0101 0 [0.0038, 0.0164] baja
2 meses 0.5151 2 [0.5100, 0.5203] baja
3 meses 0.4181 2 [0.4137, 0.4226] baja
4 meses 0.3535 2 [0.3495, 0.3575] baja
5 meses 0.3073 2 [0.3037, 0.3109] baja
6 meses 0.3977 3 [0.3943, 0.4010] media
7 meses 0.4680 4 [0.4648, 0.4711] media
8 meses 0.6242 6 [0.6212, 0.6272] media
9 meses 0.5702 6 [0.5674, 0.5730] media
10 meses 0.5252 6 [0.5225, 0.5279] media
11 meses 0.4871 6 [0.4846, 0.4897] media
12 meses 0.4545 6 [0.4520, 0.4570] alta
📊  Umbrales Dinámicos
Fecha Verde/Amarillo Amarillo/Rojo N muestras
2026-03-02 2.204 2.226 6
2026-03-02 2.206 2.237 7
2026-03-02 2.212 2.248 8
2026-03-02 2.221 2.262 9
2026-03-02 2.223 2.269 10
2026-03-02 2.229 2.272 11
2026-03-02 2.234 2.280 12
🗂  Ejercicio #2: Segmentación de Organizaciones
Métricas de Calidad
0.237
Silhouette Score
4
N° Clusters
1132
Inercia
📋  Perfiles de Clusters
Cluster N° orgs % Descripción
Cluster 0 77 38.5% Perfil promedio
Cluster 1 51 25.5% CT=3.0, EM=3.0, DP=3.0, RC=3.0, CR=2.9
Cluster 2 15 7.5% CT=1.7
Cluster 3 57 28.5% CR=2.0
🔄  Ejercicio #3: Detección de Drift
Configuración
Parámetro Valor
Ventana base 6 meses
Ventana reciente 3 meses
Umbral KS 0.3
Persistencia 2 períodos
📊  Resultados por Tipo de Serie
Tipo de Serie Estado Final KS-stat p-valor Pendiente
Estable AJUSTE 0.667 0.333 -0.004
Drift Gradual AJUSTE 0.667 0.333 0.075
Cambio Abrupto CAMBIO 1.000 0.024 -0.006
🏆  Ejercicio #4: Ranking de Prioridad
Método: score_compuesto
0.33
Precision@3
1/3
Aciertos
📋  Top 3 Unidades Priorizadas
# Unidad Score ICV Tendencia
1 UNIDAD_007 1.479 3.18 +0.03
2 UNIDAD_003 1.387 3.16 +0.22
3 UNIDAD_004 1.216 2.66 +0.11
⏱  Validación Temporal (split train/test)
Métrica Valor
Meses entrenamiento 6
Meses prueba 6
Umbral V/A (train) 2.318
Umbral A/R (train) 2.357
Estado en test ROJO
✅  Conclusiones
Hallazgos Principales
📈  Calibración: p_base converge a 0.4545 después de 12 iteraciones.
🗂  Segmentación: Se identificaron 4 arquetipos organizacionales (Silhouette=0.237).
🔄  Drift: Detección correcta en series estables (0/9).
🏆  Ranking: Precision@3 = 0.33.
Recomendaciones para TRL4
1. Usar calibración bayesiana con prior desde CEAL-SM
2. Implementar umbrales dinámicos con EWMA (λ=0.7, cap 10%)
3. Monitorear drift con ventana de 6+3 meses
4. Priorizar unidades con score compuesto (ICV + tendencia + volatilidad)
5. Re-evaluar segmentación cada 6 meses con datos reales
VOXMi ML v2.0 - Informe generado automáticamente el 2026-03-02 03:50:54
Superintendencia de Seguridad Social - Chile