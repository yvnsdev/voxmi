# VoxMi ABM — Sistema de Verificación

> Colocar esta carpeta `tests/` en la raíz del repositorio, al mismo nivel que `backend/`.

## Estructura esperada del repo

```
voxmi-mvp/
├── backend/
│   ├── app/
│   ├── init_db.py
│   └── requirements.txt
├── tests/                          ← esta carpeta
│   ├── 00_baseline_audit.py        estado inicial del sistema
│   ├── verify_sprint1.py           seguridad y estabilidad
│   ├── verify_sprint2.py           módulos y micropulsos
│   ├── verify_sprint3.py           correctitud metodológica (crítico)
│   ├── verify_sprint45.py          schema, calidad y feedback ML
│   └── run_all.py                  orquestador maestro
├── ARCHITECTURE_DECISIONS.md       (crear en Sprint 4)
├── KNOWN_GAPS.md                   (crear en Sprint 4)
└── VOXMI_PLAN_TRABAJO.md
```

## Comandos más usados

```bash
# Desde la raíz del repositorio

# Ver estado actual (ANTES de empezar)
python tests/run_all.py baseline

# Verificar tarea específica (DESPUÉS de completarla)
python tests/run_all.py s1 bcrypt
python tests/run_all.py s1 logout
python tests/run_all.py s1 jwt
python tests/run_all.py s1 db
python tests/run_all.py s1 imports

python tests/run_all.py s2 alertas
python tests/run_all.py s2 smtp
python tests/run_all.py s2 centro_costo
python tests/run_all.py s2 scheduler
python tests/run_all.py s2 roi

python tests/run_all.py s3 agente
python tests/run_all.py s3 pesos
python tests/run_all.py s3 ceal
python tests/run_all.py s3 estados
python tests/run_all.py s3 pesos_iep
python tests/run_all.py s3 roi_dinamico

# Verificar sprint completo (al terminar)
python tests/run_all.py sprint1
python tests/run_all.py sprint2
python tests/run_all.py sprint3

# Criterios de MVP vendible
python tests/run_all.py gate

# Ver guía de flujo de trabajo
python tests/run_all.py guide
```

## Resultado esperado por sprint

| Sprint | ✅ PASS esperados | Condición de avance |
|--------|-------------------|---------------------|
| Baseline | 0–5 (sistema actual) | Solo diagnóstico |
| Sprint 1 | 15/15 | Seguridad garantizada |
| Sprint 2 | 18/18 | Propuesta de valor demostrable |
| Sprint 3 | 20/20 | Metodología matemáticamente correcta |
| Sprint 4 | 15/15 | Base arquitectónica sólida |
| Sprint 5 | 12/12 | MVP con aprendizaje continuo |

## Regla de oro

> **Si el test de Sprint 3 falla, el sistema produce resultados incorrectos**  
> aunque no dé errores en runtime. Es el test más importante.

El Sprint 3 verifica que:
- Los pesos IEP personalizados llegan a los agentes (no el TODO/pass)
- La conversión CEAL-SM → VoxMi produce valores en [1, 4]
- RC, CJ y QL son dimensiones invertidas correctamente
- Los estados R1-R5 se clasifican con la precedencia correcta
- ΔIEP activa alertas con los umbrales de la MT TRL3 v6.0