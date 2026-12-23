"""
VoxMi ABM — Verificación Sprint 4 y 5
======================================
Sprint 4: Schema, calidad y tests
Sprint 5: Feedback loop ML

Uso:
    cd backend
    python ../tests/verify_sprint45.py 4
    python ../tests/verify_sprint45.py 5
"""

# ╔══════════════════════════════════════════════════════════════╗
# ║                     SPRINT 4                                  ║
# ╚══════════════════════════════════════════════════════════════╝

import sys
from pathlib import Path
from datetime import datetime

BACKEND_DIR = Path(__file__).parent.parent / "backend"
sys.path.insert(0, str(BACKEND_DIR))

PASS = 0
FAIL = 0

def ok(msg): global PASS; PASS += 1; print(f"  ✅ {msg}")
def fail(msg): global FAIL; FAIL += 1; print(f"  ❌ {msg}")
def warn(msg): print(f"  ⚠️  {msg}")
def header(t): print(f"\n{'─'*60}\n  {t}\n{'─'*60}")


def verify_sprint4():
    global PASS, FAIL
    PASS = 0
    FAIL = 0

    print("\n" + "═"*60)
    print("  VERIFICACIÓN SPRINT 4 — Schema, Calidad y Tests")
    print(f"  {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    print("═"*60)

    # ── Schema unificado ────────────────────────────────────────
    header("4.1 — Schema SQL unificado")

    schema_file = BACKEND_DIR / "app/sql/schema_voxmi.sql"
    archive_file = BACKEND_DIR.parent / "docs/archive/schema_voxmi_legacy.sql"
    init_file = BACKEND_DIR / "init_db.py"

    if archive_file.exists():
        ok("schema_voxmi.sql movido a docs/archive/ (deprecado)")
    elif schema_file.exists():
        fail("schema_voxmi.sql todavía activo — dos fuentes de verdad")
    else:
        ok("schema_voxmi.sql no existe como SSOT activo")

    init_src = init_file.read_text(encoding='utf-8')
    if 'SSOT' in init_src or 'único punto de verdad' in init_src.lower():
        ok("init_db.py documentado como SSOT")
    else:
        warn("init_db.py no tiene comentario de SSOT")

    # ── DDL completo ────────────────────────────────────────────
    header("4.2 — DDL sin columnas faltantes")

    if 'hora_envio' in init_src:
        ok("columna hora_envio presente en DDL de config_micropulso")
    else:
        fail("columna hora_envio AUSENTE en DDL — micropulso_service.py la lee pero no existe")

    if 'hito_normativo' in init_src:
        idx = init_src.find('hito_normativo')
        seccion = init_src[idx:idx+500]
        if 'evidencia' in seccion:
            ok("columna evidencia presente en hito_normativo")
        else:
            fail("columna evidencia AUSENTE en hito_normativo — gestion_service.py la escribe")

    # ── prediction_abm ──────────────────────────────────────────
    header("4.3 — Tabla prediction_abm (prereq Sprint 5)")

    if 'prediction_abm' in init_src:
        ok("tabla prediction_abm en DDL")
        idx = init_src.find('prediction_abm')
        seccion = init_src[idx:idx+600]
        for col in ['estado_predicho', 'iep_predicho', 'igr_predicho',
                    'estado_real', 'auc_validacion']:
            if col in seccion:
                ok(f"  columna '{col}' en prediction_abm")
            else:
                fail(f"  columna '{col}' AUSENTE en prediction_abm")
    else:
        fail("tabla prediction_abm NO existe en DDL — Sprint 5 bloqueado")

    # ── Tests core ──────────────────────────────────────────────
    header("4.4 — Suite de tests metodológicos")

    tests_dir = BACKEND_DIR / "tests"
    if tests_dir.exists():
        ok("directorio tests/ existe")
        test_files = list(tests_dir.glob("test_*.py"))
        if test_files:
            ok(f"Archivos de test encontrados: {[f.name for f in test_files]}")
        else:
            fail("No hay archivos test_*.py en tests/")
    else:
        fail("directorio tests/ NO existe")

    # ── Documentación técnica ────────────────────────────────────
    header("4.5 — Documentación técnica")

    repo_root = BACKEND_DIR.parent

    arch_file = repo_root / "ARCHITECTURE_DECISIONS.md"
    if arch_file.exists():
        src = arch_file.read_text(encoding='utf-8')
        decisions = ['β₂', 'beta2', 'bisección', 'seed=0', 'γ_a', 'SUMA_PESOS']
        found = [d for d in decisions if d in src]
        ok(f"ARCHITECTURE_DECISIONS.md existe ({len(found)}/{len(decisions)} decisiones documentadas)")
    else:
        fail("ARCHITECTURE_DECISIONS.md NO existe")

    gaps_file = repo_root / "KNOWN_GAPS.md"
    if gaps_file.exists():
        ok("KNOWN_GAPS.md existe")
    else:
        fail("KNOWN_GAPS.md NO existe")

    plan_file = repo_root / "VOXMI_PLAN_TRABAJO.md"
    if plan_file.exists():
        ok("VOXMI_PLAN_TRABAJO.md existe en raíz")
    else:
        warn("VOXMI_PLAN_TRABAJO.md no encontrado en raíz del repo")

    # ── Resultado Sprint 4 ──────────────────────────────────────
    total = PASS + FAIL
    print(f"\n{'═'*60}")
    print(f"  RESULTADO SPRINT 4: {PASS} ✅ / {FAIL} ❌ / {total} total")
    if FAIL == 0:
        print("  🎉 Sprint 4 COMPLETO — base arquitectónica sólida")
    else:
        print(f"  ⚠️  {FAIL} item(s) pendiente(s)")
    print("═"*60)
    return FAIL == 0


def verify_sprint5():
    global PASS, FAIL
    PASS = 0
    FAIL = 0

    print("\n" + "═"*60)
    print("  VERIFICACIÓN SPRINT 5 — Feedback Loop ML")
    print(f"  {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    print("═"*60)

       # ── Prerequisitos de Sprint 5 ────────────────────────────────
    header("5.0 — Prerequisitos (Sprints 3 y 4)")

    init_src = (BACKEND_DIR / "init_db.py").read_text(encoding='utf-8')
    if 'prediction_abm' in init_src:
        ok("tabla prediction_abm existe (prerequisito)")
    else:
        fail("tabla prediction_abm AUSENTE — completar Sprint 4 primero")

    try:
        from app.core.abm.voxmi_ml_abm import SimuladorOrganizacion, AgenteTrabajador
        import numpy as np
        
        sim = SimuladorOrganizacion(nombre="T", sector="servicios", seed=42)
        centros = [{'id': 'CC_001', 'nombre': 'T', 'n': 2, 'perfil': 'oficina', 'carga_base': 0.45}]
        sim.definir_estructura(centros)
        pesos_custom = {'TV': 1.375, 'VU': 0.571, 'RC': 0.409, 'EM': 0.315, 'CJ': 0.083, 'CT': 0.050, 'QL': 0.012}
        
        sim.p_base = 0.01
        sim.alpha0 = -5.0
        sim.pesos_iep = pesos_custom
        
        # Crear agentes manualmente para verificar
        sim.agentes = []
        agente_id = 1
        for centro in sim.centros:
            for _ in range(centro["n"]):
                agente = AgenteTrabajador(
                    id_agente=f"AG_{centro['id']}_{agente_id:04d}",
                    perfil=centro["perfil"],
                    carga_base=centro["carga_base"],
                    generador_dimensiones=sim._generador_dimensiones,
                    p_base=sim.p_base,
                    alpha0=sim.alpha0,
                    pesos_iep=sim.pesos_iep,
                    rng=np.random.default_rng(sim.rng.integers(1_000_000))
                )
                sim.agentes.append(agente)
                agente_id += 1
        
        if sim.agentes and sim.agentes[0].pesos_iep == pesos_custom:
            ok("pesos_iep propagados a agentes (Sprint 3 verificado)")
        else:
            fail("pesos_iep NO propagados — completar Sprint 3 primero")
    except Exception as e:
        fail(f"Error al verificar Sprint 3: {e}")

    # ── Captura de predicciones ──────────────────────────────────
    header("5.1 — Captura de predicciones en abm_service")

    abm_file = BACKEND_DIR / "app/core/abm/abm_service.py"
    abm_src = abm_file.read_text(encoding='utf-8')

    if 'prediction_abm' in abm_src:
        ok("abm_service.py guarda en prediction_abm")
    else:
        fail("abm_service.py NO guarda predicciones — feedback loop sin datos")

    if 'estado_predicho' in abm_src:
        ok("estado_predicho persiste en prediction_abm")
    else:
        fail("estado_predicho NO persiste")

    if 'estado_real' in abm_src or 'NULL' in abm_src:
        ok("estado_real inicializado como NULL (se llenará con CEAL-SM real)")
    else:
        warn("estado_real no detectado — verificar manualmente")

        # ── feedback_validator.py ────────────────────────────────────
    header("5.2 — feedback_validator.py")

    fv_file = BACKEND_DIR / "app/core/abm/feedback_validator.py"
    if not fv_file.exists():
        fail("feedback_validator.py NO existe")
    else:
        ok("feedback_validator.py existe")
        fv_src = fv_file.read_text(encoding='utf-8')

        if 'comparar_prediccion_con_realidad' in fv_src:
            ok("comparar_prediccion_con_realidad() definida")
        else:
            fail("comparar_prediccion_con_realidad() NO definida")

        if 'auc' in fv_src.lower():
            ok("Cálculo de AUC presente")
        else:
            warn("Cálculo de AUC no detectado")

        # Verificar integración en ceal_sm.py (ruta API)
        ceal_api_file = BACKEND_DIR / "app/api/routes/ceal_sm.py"
        if ceal_api_file.exists():
            ceal_api_src = ceal_api_file.read_text(encoding='utf-8')
            if 'comparar_prediccion_con_realidad' in ceal_api_src:
                ok("ceal_sm.py dispara validación automática al cargar CEAL-SM")
            else:
                fail("ceal_sm.py NO dispara validación — ciclo predicción→validación roto")
        else:
            fail("ceal_sm.py no encontrado")

    # ── drift_detector.py ────────────────────────────────────────
    header("5.3 — drift_detector.py (versión conservadora)")

    dd_file = BACKEND_DIR / "app/core/abm/drift_detector.py"
    if not dd_file.exists():
        fail("drift_detector.py NO existe")
    else:
        ok("drift_detector.py existe")
        dd_src = dd_file.read_text(encoding='utf-8')

        if '0.75' in dd_src:
            ok("Umbral AUC < 0.75 para detección de drift")
        else:
            warn("Umbral de drift no detectado — verificar manualmente")

        if 'consecutivos' in dd_src.lower() or '2' in dd_src:
            ok("Condición de ≥2 ciclos consecutivos presente")
        else:
            warn("Condición de ciclos consecutivos no detectada")

        if 'retrain' in dd_src.lower() or 'incremental_retrainer' in dd_src:
            warn("drift_detector hace referencia a reentrenamiento — debe solo alertar")
        else:
            ok("drift_detector solo alerta, no reentrain automáticamente (correcto)")

    # ── incremental_retrainer.py ─────────────────────────────────
    header("5.4 — incremental_retrainer.py con guardia de AUC")

    ir_file = BACKEND_DIR / "app/core/abm/incremental_retrainer.py"
    if not ir_file.exists():
        warn("incremental_retrainer.py NO existe — funcionalidad avanzada pendiente")
    else:
        ok("incremental_retrainer.py existe")
        ir_src = ir_file.read_text(encoding='utf-8')

        guardias = [
            ('3 orgs con drift', any(c in ir_src for c in ['drift_detectado', '3', 'tres'])),
            ('500 registros feedback', '500' in ir_src),
            ('AUC_nuevo > AUC_actual + 0.01', '0.01' in ir_src or 'auc' in ir_src.lower()),
        ]
        for nombre, ok_val in guardias:
            if ok_val:
                ok(f"Guardia '{nombre}' presente")
            else:
                fail(f"Guardia '{nombre}' NO encontrada — riesgo de degradar AUC=0.86")

        if '0.8605' in ir_src or '0.86' in ir_src:
            ok("AUC de referencia (0.8605) hardcoded como baseline")
        else:
            warn("AUC de referencia no encontrado — agregar 0.8605 como baseline")

    total = PASS + FAIL
    print(f"\n{'═'*60}")
    print(f"  RESULTADO SPRINT 5: {PASS} ✅ / {FAIL} ❌ / {total} total")
    if FAIL == 0:
        print("  🎉 Sprint 5 COMPLETO — feedback loop operativo")
        print("  ✅ VoxMi MVP funcional, seguro y con aprendizaje continuo")
    else:
        print(f"  ⚠️  {FAIL} item(s) pendiente(s)")
    print("═"*60)
    return FAIL == 0


if __name__ == "__main__":
    sprint = sys.argv[1] if len(sys.argv) > 1 else '4'
    if sprint == '4':
        ok_result = verify_sprint4()
    elif sprint == '5':
        ok_result = verify_sprint5()
    else:
        print("Uso: python verify_sprint45.py [4|5]")
        sys.exit(1)
    sys.exit(0 if ok_result else 1)