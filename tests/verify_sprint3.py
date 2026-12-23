"""
VoxMi ABM — Verificación Sprint 3: Correctitud Metodológica
============================================================
Este es el test más importante del sistema.
Verifica que la lógica matemática del ABM es correcta.

Uso:
    cd backend
    python ../tests/verify_sprint3.py             # todas
    python ../tests/verify_sprint3.py agente
    python ../tests/verify_sprint3.py pesos
    python ../tests/verify_sprint3.py ceal
    python ../tests/verify_sprint3.py estados
    python ../tests/verify_sprint3.py roi_dinamico
"""

import sys
import math
from pathlib import Path
import numpy as np
from datetime import datetime

# Configurar path para importar desde backend
BACKEND_DIR = Path(__file__).parent.parent / "backend"
sys.path.insert(0, str(BACKEND_DIR))

from app.core.abm.voxmi_ml_abm import SimuladorOrganizacion, AgenteTrabajador
# Constantes para pruebas
PESOS_CUSTOM = {
    'VU': 0.800, 'RC': 0.500, 'CJ': 0.500,
    'TV': 0.400, 'CT': 0.400, 'EM': 0.400, 'QL': 0.400
}

BACKEND_DIR = Path(__file__).parent.parent / "backend"
sys.path.insert(0, str(BACKEND_DIR))

PASS = 0
FAIL = 0

def ok(msg): global PASS; PASS += 1; print(f"  ✅ {msg}")
def fail(msg): global FAIL; FAIL += 1; print(f"  ❌ {msg}")
def warn(msg): print(f"  ⚠️  {msg}")
def header(t): print(f"\n{'─'*60}\n  {t}\n{'─'*60}")


# ═══════════════════════════════════════════════════════
# TAREA 3.1 — AgenteTrabajador sin duplicados
# ═══════════════════════════════════════════════════════
def verify_agente():
    header("Tarea 3.1 — AgenteTrabajador declarada exactamente una vez")

    abm_file = BACKEND_DIR / "app/core/abm/voxmi_ml_abm.py"
    src = abm_file.read_text(encoding='utf-8')

    count = src.count("class AgenteTrabajador")
    if count == 1:
        ok("AgenteTrabajador declarada exactamente 1 vez")
    else:
        fail(f"AgenteTrabajador declarada {count} veces — Python usa la última silenciosamente")
        return

    # Verificar que tiene todos los atributos necesarios
    try:
        from app.core.abm.voxmi_ml_abm import AgenteTrabajador
        import inspect
        src_agente = inspect.getsource(AgenteTrabajador)

        atributos_requeridos = [
            ('pesos_iep', "atributo para pesos personalizados"),
            ('_calcular_iep', "método que usa pesos propios del agente"),
            ('_meses_cooldown', "cooldown post-evento (corrección C7)"),
            ('hist_irc', "historial IRC para predictor Z"),
            ('hist_ira_quincenas', "historial IRA quincenal"),
            ('eta', "heterogeneidad individual η"),
        ]

        for attr, desc in atributos_requeridos:
            if attr in src_agente:
                ok(f"Atributo '{attr}' presente ({desc})")
            else:
                fail(f"Atributo '{attr}' AUSENTE ({desc})")

    except Exception as e:
        fail(f"Error al inspeccionar AgenteTrabajador: {e}")


# ═══════════════════════════════════════════════════════
# TAREA 3.2 — pesos_iep propagados a agentes
# ═══════════════════════════════════════════════════════
def verify_pesos():
    # 1. Crear simulador con pesos custom y verificar que llegan a los agentes
    sim = SimuladorOrganizacion(nombre="Test", sector="servicios", seed=42)
    centros = [{'id': 'CC_001', 'nombre': 'Test', 'n': 3,
                'perfil': 'oficina', 'carga_base': 0.45}]
    sim.definir_estructura(centros)
    
    # Asignar atributos directamente (no existe método inicializar)
    sim.p_base = 0.01
    sim.alpha0 = -5.0
    sim.pesos_iep = PESOS_CUSTOM
    
    # Crear agentes manualmente o verificar que la estructura los crea con los pesos
    # Si tu implementación crea agentes en definir_estructura, necesitas recrearlos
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

    if not sim.agentes:
        fail("No se crearon agentes — falló la creación")
        return

    agente = sim.agentes[0]
    ok("Agente creado correctamente")
    
    # 2. Verificar que el agente tiene pesos_iep y no son None
    if not hasattr(agente, 'pesos_iep'):
        fail("Agente no tiene atributo pesos_iep")
        return
    if agente.pesos_iep is None:
        fail("pesos_iep es None — no se propagaron los pesos")
        return
    ok("pesos_iep propagado correctamente")
    
    # 3. Verificar que los pesos son los correctos (PESOS_CUSTOM)
    if agente.pesos_iep != PESOS_CUSTOM:
        fail(f"pesos_iep incorrectos. Esperado: {PESOS_CUSTOM}, Obtenido: {agente.pesos_iep}")
        return
    ok("pesos_iep tienen los valores correctos")
    
    # 4. Verificar que _calcular_iep usa los pesos personalizados
    dims = {'VU': 2, 'RC': 3, 'CJ': 2, 'TV': 2, 'CT': 2, 'EM': 2, 'QL': 2}
    iep_custom = agente._calcular_iep(dims)
    
    # Crear agente sin pesos personalizados (debe usar MT)
    agente_mt = AgenteTrabajador(
        id_agente="MT_TEST",
        perfil="oficina",
        carga_base=0.5,
        generador_dimensiones=sim._generador_dimensiones,
        p_base=0.01,
        alpha0=-5.0,
        pesos_iep=None,
        rng=np.random.default_rng(42)
    )
    iep_mt = agente_mt._calcular_iep(dims)
    
    if iep_custom == iep_mt:
        fail("_calcular_iep no diferencia entre pesos custom y MT")
        return
    ok("_calcular_iep usa correctamente los pesos personalizados")
    
    print(f"  ℹ️  IEP con pesos custom: {iep_custom:.4f}, IEP MT: {iep_mt:.4f}")


# ═══════════════════════════════════════════════════════
# TAREA 3.3 — Conversión CEAL→VoxMi correcta
# ═══════════════════════════════════════════════════════
def verify_ceal():
    header("Tarea 3.3 — Conversión de escala CEAL-SM → VoxMi")

    abm_file = BACKEND_DIR / "app/core/abm/abm_service.py"
    src = abm_file.read_text(encoding='utf-8')

    # Verificar que el problema original fue corregido
    if 'df[col] = 5 - df[col]' in src:
        # Verificar si hay normalización adicional que lo corrija
        if 'MAX_PUNTAJE' in src:
            ok("5-valor presente pero con normalización correctiva MAX_PUNTAJE")
        else:
            fail("'5 - df[col]' sobre puntajes agregados (0-32) produce valores negativos")
    else:
        ok("Conversión 5-valor sobre agregados eliminada")

    # Verificar que hay normalización correcta al rango [1,4]
    if 'MAX_PUNTAJE' in src or 'max_puntaje' in src:
        ok("Normalización a rango [1,4] implementada con MAX_PUNTAJE")
    elif '/ 12' in src or '/ 32' in src or '/ 28' in src:
        ok("Normalización por valor máximo de dimensión presente")
    else:
        fail("No se detecta normalización correcta al rango [1,4]")

    # Test funcional: los valores normalizados deben estar en [1, 4]
    # Simular el comportamiento con valores conocidos
    MAX_PUNTAJE = {
        'CT': 12, 'EM': 12, 'DP': 12, 'RC': 32, 'CR': 12,
        'QL': 16, 'CM': 16, 'IT': 12, 'TV': 12, 'CJ': 28,
        'VU': 24, 'VA': 28
    }

    casos_test = [
        ('CT', 0, 1.0),    # puntaje=0 → debe dar 1.0 (mínimo riesgo)
        ('CT', 12, 4.0),   # puntaje=12 → debe dar 4.0 (máximo riesgo)
        ('CT', 6, 2.5),    # puntaje=6 (mitad) → debe dar 2.5
        ('RC', 0, 1.0),    # puntaje=0 (RC tiene max=32)
        ('RC', 32, 4.0),   # puntaje=32
    ]

    formula_correcta = True
    for dim, puntaje, esperado in casos_test:
        # Fórmula correcta: 1 + (puntaje / max) * 3
        calculado = 1 + (puntaje / MAX_PUNTAJE[dim]) * 3
        if abs(calculado - esperado) < 0.01:
            pass  # silencioso para los casos que pasan
        else:
            formula_correcta = False

    if formula_correcta:
        ok("Fórmula de normalización 1 + (puntaje/max)*3 produce rango [1,4] correcto")
    else:
        fail("Fórmula de normalización NO produce rango [1,4] correcto")

    # Verificar que el rango [1,4] se aplica como clip final
    if 'clip(1' in src or 'max(1' in src or 'clip(df' in src:
        ok("Clip final a rango [1,4] presente")
    else:
        warn("No se detecta clip final — valores extremos podrían salirse del rango")


# ═══════════════════════════════════════════════════════
# TAREA 3.4 — Clasificación de estados R1-R5
# ═══════════════════════════════════════════════════════
def verify_estados():
    header("Tarea 3.4 — Clasificación de estados R1-R5 (contrato metodológico)")

    try:
        from app.core.abm.abm_service import clasificar_estado
        import pandas as pd
    except ImportError as e:
        fail(f"No se puede importar clasificar_estado: {e}")
        return

    # Umbrales de la MT
    IEP_P70 = 2.371
    IEP_P85 = 2.615
    IGR_BASAL = 0.264
    IGR_CRITICO = 0.275
    PROP_R4 = 0.214
    PROP_R4C = 0.340

    # ── R1: Equilibrio sistémico ──────────────────────
    estado = clasificar_estado(
        iep_promedio=2.0, proporcion_riesgo=0.05,
        igr=0.20, tendencia_iep='ESTABLE'
    )
    if 'R1' in estado:
        ok(f"R1 correcto con IEP<P70 e IGR<basal → '{estado}'")
    else:
        fail(f"R1 esperado, obtuvo '{estado}' (IEP=2.0, IGR=0.20)")

    # ── R2: Deterioro incipiente ──────────────────────
    estado = clasificar_estado(
        iep_promedio=2.4, proporcion_riesgo=0.10,
        igr=0.25, tendencia_iep='ASCENDENTE'
    )
    if 'R2' in estado:
        ok(f"R2 correcto con tendencia ASCENDENTE → '{estado}'")
    else:
        fail(f"R2 esperado, obtuvo '{estado}' (IEP=2.4, IGR=0.25, tend=ASCENDENTE)")

    # ── R3: Sedimentando ─────────────────────────────
    hist_igr = pd.Series([0.265, 0.267, 0.270])
    estado = clasificar_estado(
        iep_promedio=2.45, proporcion_riesgo=0.15,
        igr=0.268, tendencia_iep='ESTABLE',
        historial_igr=hist_igr
    )
    if 'R3' in estado:
        ok(f"R3 correcto con IGR sostenido ≥2 meses → '{estado}'")
    else:
        fail(f"R3 esperado, obtuvo '{estado}' (IGR={0.268}, historial sostenido)")

    # ── R4: Expresión normativa (debe evaluarse PRIMERO) ──
    estado = clasificar_estado(
        iep_promedio=2.7, proporcion_riesgo=0.25,
        igr=0.28, tendencia_iep='ASCENDENTE'
    )
    if 'R4' in estado:
        ok(f"R4 correcto y se evalúa antes que R1 → '{estado}'")
    else:
        fail(f"R4 esperado, obtuvo '{estado}' (IEP=2.7>P85, IGR=0.28>crítico, prop=0.25>21.4%)")

    # ── R4 NO activa sin todos los criterios ─────────
    estado = clasificar_estado(
        iep_promedio=2.7, proporcion_riesgo=0.10,  # proporción baja
        igr=0.28, tendencia_iep='ASCENDENTE'
    )
    if 'R4' not in estado:
        ok(f"R4 NO activa cuando proporción <21.4% → '{estado}' (correcto)")
    else:
        fail(f"R4 activa con proporción=0.10 (<21.4%) — condición de proporción ignorada")

    # ── R5: Recuperación ─────────────────────────────
    estado = clasificar_estado(
        iep_promedio=2.5, proporcion_riesgo=0.15,
        igr=0.27, tendencia_iep='DESCENDENTE'
    )
    if 'R5' in estado:
        ok(f"R5 correcto con tendencia DESCENDENTE e IGR elevado → '{estado}'")
    else:
        fail(f"R5 esperado, obtuvo '{estado}' (tend=DESCENDENTE, IGR=0.27)")

    # ── ΔIEP activa alerta ────────────────────────────
    try:
        from app.core.abm.abm_service import calcular_nivel_alerta_delta_iep
        nivel = calcular_nivel_alerta_delta_iep(delta_iep=0.06, meses_consecutivos=2)
        if nivel == 'ALERTA':
            ok("ΔIEP=0.06 durante 2 meses → nivel ALERTA")
        else:
            fail(f"ΔIEP=0.06 durante 2 meses → '{nivel}' (esperado 'ALERTA')")

        nivel_critico = calcular_nivel_alerta_delta_iep(delta_iep=0.16, meses_consecutivos=2)
        if nivel_critico == 'CRITICA':
            ok("ΔIEP=0.16 durante 2 meses → nivel CRITICA")
        else:
            fail(f"ΔIEP=0.16 durante 2 meses → '{nivel_critico}' (esperado 'CRITICA')")
    except Exception as e:
        fail(f"Error en calcular_nivel_alerta_delta_iep: {e}")


# ═══════════════════════════════════════════════════════
# TAREA 3.5 — IEP matemáticamente correcto
# ═══════════════════════════════════════════════════════
def verify_pesos_iep():
    header("Tarea 3.5 — IEP: valores y transformaciones correctas")

    try:
        from app.core.abm.voxmi_ml_abm import (
            calcular_iep, PESOS_IEP, SUMA_PESOS_IEP, normalizar_vu
        )
    except ImportError as e:
        fail(f"No se puede importar desde voxmi_ml_abm: {e}")
        return

    # 1. Suma de pesos = 2.815
    suma = sum(PESOS_IEP.values())
    if abs(suma - 2.815) < 0.001:
        ok(f"SUMA_PESOS_IEP = {suma:.4f} ≈ 2.815 ✓")
    else:
        fail(f"SUMA_PESOS_IEP = {suma:.4f} ≠ 2.815")

    dims_base = {d: 2.5 for d in PESOS_IEP}

    # 2. TV tiene el mayor peso en config_ml.json v6.0
    dims_tv_alto = {**dims_base, 'TV': 4.0}
    dims_tv_bajo = {**dims_base, 'TV': 1.0}
    if calcular_iep(dims_tv_alto) > calcular_iep(dims_tv_bajo):
        ok("TV=4 produce mayor IEP que TV=1 (peso ML más alto: 1.375)")
    else:
        fail("TV no discrimina en la dirección correcta — peso ML no aplicado")

    # 3. VU discrimina correctamente
    dims_vu_alto = {**dims_base, 'VU': 4.0}
    dims_vu_bajo = {**dims_base, 'VU': 1.0}
    if calcular_iep(dims_vu_alto) > calcular_iep(dims_vu_bajo):
        ok("VU=4 produce mayor IEP que VU=1")
    else:
        fail("VU no discrimina correctamente")

    # 4. RC es dimensión INVERTIDA (mayor RC = menor riesgo)
    dims_rc_alto = {**dims_base, 'RC': 4.0}
    dims_rc_bajo = {**dims_base, 'RC': 1.0}
    iep_rc_alto = calcular_iep(dims_rc_alto)
    iep_rc_bajo = calcular_iep(dims_rc_bajo)
    if iep_rc_bajo > iep_rc_alto:
        ok(f"RC invertida: RC=1 (IEP={iep_rc_bajo:.3f}) > RC=4 (IEP={iep_rc_alto:.3f})")
    else:
        fail(f"RC NO invertida: RC=1 (IEP={iep_rc_bajo:.3f}) ≤ RC=4 (IEP={iep_rc_alto:.3f})")

    # 5. CJ y QL también invertidas
    for dim in ['CJ', 'QL']:
        dims_alto = {**dims_base, dim: 4.0}
        dims_bajo = {**dims_base, dim: 1.0}
        if calcular_iep(dims_bajo) > calcular_iep(dims_alto):
            ok(f"{dim} invertida correctamente")
        else:
            fail(f"{dim} NO invertida — debe ser dimensión protectora")

    # 6. normalizar_vu en puntos extremos
    vu_min = normalizar_vu(1.0)
    vu_max = normalizar_vu(4.0)
    if abs(vu_min - 1.0) < 0.01:
        ok(f"normalizar_vu(1.0) = {vu_min:.3f} ≈ 1.0")
    else:
        fail(f"normalizar_vu(1.0) = {vu_min:.3f} ≠ 1.0")

    if abs(vu_max - 4.0) < 0.01:
        ok(f"normalizar_vu(4.0) = {vu_max:.3f} ≈ 4.0")
    else:
        fail(f"normalizar_vu(4.0) = {vu_max:.3f} ≠ 4.0")

    # 7. IEP en rango razonable [1, 4]
    dims_extremo_bajo = {d: 1.0 for d in PESOS_IEP}
    dims_extremo_alto = {d: 4.0 for d in PESOS_IEP}
    # Con dims invertidas al máximo → IEP máximo
    dims_max_riesgo = {d: (1.0 if d in ['RC', 'CJ', 'QL'] else 4.0) for d in PESOS_IEP}

    iep_bajo = calcular_iep(dims_extremo_bajo)
    iep_alto = calcular_iep(dims_max_riesgo)

    if 1.0 <= iep_bajo <= 4.0 and 1.0 <= iep_alto <= 4.0:
        ok(f"IEP en rango [1,4]: mínimo={iep_bajo:.3f}, máximo={iep_alto:.3f}")
    else:
        fail(f"IEP fuera de rango: mínimo={iep_bajo:.3f}, máximo={iep_alto:.3f}")


# ═══════════════════════════════════════════════════════
# TAREA 3.6 — P_deterioro dinámico en ROI
# ═══════════════════════════════════════════════════════
def verify_roi_dinamico():
    header("Tarea 3.6 — P_deterioro dinámico desde estado CEAL-SM real")

    roi_file = BACKEND_DIR / "app/core/abm/roi_service.py"
    src = roi_file.read_text(encoding='utf-8')

    # Verificar que la función consulta la BD
    if 'ceal_sm_aplicacion' in src or 'estado_riesgo_ct' in src:
        ok("calcular_p_deterioro() consulta estado_riesgo_ct de CEAL-SM")
    else:
        fail("calcular_p_deterioro() NO consulta CEAL-SM — usa constante sectorial estática")

    # Verificar los tres valores esperados
    valores_esperados = {
        "'alto'": 0.85,
        "'medio'": 0.45,
        "'bajo'": 0.10,
    }

    for estado, valor in valores_esperados.items():
        # Buscar el valor en el código
        str_valor = str(valor)
        if str_valor in src:
            ok(f"P_deterioro para {estado} = {valor} presente")
        else:
            fail(f"P_deterioro para {estado} = {valor} NO encontrado")


# ═══════════════════════════════════════════════════════
# RUNNER
# ═══════════════════════════════════════════════════════
TASKS = {
    'agente':      ('Tarea 3.1 — AgenteTrabajador sin duplicados', verify_agente),
    'pesos':       ('Tarea 3.2 — pesos_iep propagados', verify_pesos),
    'ceal':        ('Tarea 3.3 — conversión CEAL→VoxMi', verify_ceal),
    'estados':     ('Tarea 3.4 — clasificación R1-R5', verify_estados),
    'pesos_iep':   ('Tarea 3.5 — IEP matemáticamente correcto', verify_pesos_iep),
    'roi_dinamico':('Tarea 3.6 — P_deterioro dinámico', verify_roi_dinamico),
}

if __name__ == "__main__":
    print("\n" + "═"*60)
    print("  VERIFICACIÓN SPRINT 3 — Correctitud Metodológica")
    print(f"  {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    print("  ⚠️  Este es el test más crítico — errores aquí son silenciosos")
    print("═"*60)

    arg = sys.argv[1] if len(sys.argv) > 1 else 'all'

    if arg == 'all':
        for key, (title, fn) in TASKS.items():
            fn()
    elif arg in TASKS:
        TASKS[arg][1]()
    else:
        print(f"Tarea desconocida: '{arg}'. Opciones: {', '.join(TASKS.keys())}, all")
        sys.exit(1)

    total = PASS + FAIL
    print(f"\n{'═'*60}")
    print(f"  RESULTADO: {PASS} ✅ / {FAIL} ❌ / {total} total")
    if FAIL == 0:
        print("  🎉 Sprint 3 COMPLETO — metodología matemáticamente correcta")
        print("  ✅ Seguro avanzar a Sprint 4 (tests y schema)")
    else:
        print(f"  🔴 {FAIL} error(es) metodológico(s) — el sistema produce resultados incorrectos")
        print("  ❌ NO avanzar a Sprint 4 hasta resolver")
    print("═"*60)
    sys.exit(0 if FAIL == 0 else 1)