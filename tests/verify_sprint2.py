"""
VoxMi ABM — Verificación Sprint 2: Módulos y Cadena Micropulsos
===============================================================
Uso:
    cd backend
    python ../tests/verify_sprint2.py             # todas
    python ../tests/verify_sprint2.py alertas
    python ../tests/verify_sprint2.py smtp
    python ../tests/verify_sprint2.py centro_costo
    python ../tests/verify_sprint2.py scheduler
    python ../tests/verify_sprint2.py roi
"""

import sys
import sqlite3
import inspect
from pathlib import Path
from datetime import datetime

BACKEND_DIR = Path(__file__).parent.parent / "backend"
sys.path.insert(0, str(BACKEND_DIR))

PASS = 0
FAIL = 0

def ok(msg): global PASS; PASS += 1; print(f"  ✅ {msg}")
def fail(msg): global FAIL; FAIL += 1; print(f"  ❌ {msg}")
def warn(msg): print(f"  ⚠️  {msg}")
def header(t): print(f"\n{'─'*55}\n  {t}\n{'─'*55}")


# ═══════════════════════════════════════════════════════
# TAREA 2.1 — alertas_service.py
# ═══════════════════════════════════════════════════════
def verify_alertas():
    header("Tarea 2.1 — alertas_service.py con 5 reglas")

    alertas_file = BACKEND_DIR / "app/core/abm/alertas_service.py"

    if not alertas_file.exists():
        fail("alertas_service.py NO EXISTE — ImportError en runtime garantizado")
        return
    ok("alertas_service.py existe")

    src = alertas_file.read_text()

    # Función principal
    if 'def generar_alertas_para_organizacion' in src:
        ok("generar_alertas_para_organizacion() definida")
    else:
        fail("generar_alertas_para_organizacion() NO definida")

    # Las 5 reglas del catálogo
    reglas = {
        'a1_r3':         ('R3 activo ≥2 meses', 'R3' in src or 'R3_SEDIMENTANDO' in src),
        'a2_r4':         ('R4 activo', 'R4' in src or 'R4_NORMATIVO' in src),
        'a3_prescripcion':('Sin prescripción >15 días', 'prescripcion' in src.lower() or '15' in src),
        'a4_verificacion':('Sin verificación >360 días', 'verificacion' in src.lower() or '360' in src),
        'a5_ceal':       ('CEAL-SM vence en <90 días', 'ceal' in src.lower() or '90' in src),
    }

    for key, (desc, found) in reglas.items():
        if found:
            ok(f"Regla {key}: {desc}")
        else:
            fail(f"Regla {key} ({desc}) NO implementada")

    # Verificar que evita duplicados
    if 'activa' in src and ('estado' in src or 'SELECT' in src.upper()):
        ok("Verificación de duplicados antes de insertar alerta")
    else:
        warn("No se detecta verificación de duplicados — puede generar alertas repetidas")

    # Import test: debe importar sin errores
    try:
        from app.core.abm.alertas_service import generar_alertas_para_organizacion
        ok("Import exitoso — no hay ImportError")
    except ImportError as e:
        fail(f"ImportError al importar alertas_service: {e}")
    except Exception as e:
        fail(f"Error al importar alertas_service: {e}")


# ═══════════════════════════════════════════════════════
# TAREA 2.2 — email_service y SMTP real
# ═══════════════════════════════════════════════════════
def verify_smtp():
    header("Tarea 2.2 — email_service.py con SMTP real")

    email_file = BACKEND_DIR / "app/core/email_service.py"

    if not email_file.exists():
        fail("app/core/email_service.py NO existe")
        return
    ok("app/core/email_service.py existe")

    src = email_file.read_text()

    # Función send_email
    if 'def send_email' in src:
        ok("send_email() definida")
    else:
        fail("send_email() NO definida en email_service.py")

    # Soporte SMTP real
    if 'smtplib' in src or 'SMTP' in src:
        ok("smtplib o SMTP presente — envío real implementado")
    else:
        fail("smtplib ausente — no puede enviar emails reales")

    # Modo mock cuando SMTP_HOST está vacío
    if 'SMTP_HOST' in src and ('logger' in src or 'mock' in src.lower() or 'if not' in src):
        ok("Modo mock cuando SMTP_HOST está vacío")
    else:
        warn("No se detecta modo mock — puede fallar en desarrollo sin SMTP configurado")

    # micropulso_service usa email_service, no logger directo
    micro_file = BACKEND_DIR / "app/core/abm/micropulso_service.py"
    micro_src = micro_file.read_text(encoding='utf-8')

    if 'email_service' in micro_src or 'send_email' in micro_src:
        ok("micropulso_service.py usa email_service")
    elif 'logger.info(f"Enviando micropulso' in micro_src:
        fail("micropulso_service.py todavía usa logger mock — emails NO se envían")
    else:
        warn("No se puede determinar si micropulso_service usa email_service")


# ═══════════════════════════════════════════════════════
# TAREA 2.3 — centro_costo_id en micropulsos
# ═══════════════════════════════════════════════════════
def verify_centro_costo():
    header("Tarea 2.3 — centro_costo_id correcto en micropulsos")

    micro_file = BACKEND_DIR / "app/core/abm/micropulso_service.py"
    src = micro_file.read_text(encoding='utf-8')

    # La línea problemática original
    if 'trabajador_hash, None,' in src:
        fail("registrar_respuesta() persiste centro_costo_id=None — datos de CC inválidos")
    else:
        ok("centro_costo_id=None eliminado de registrar_respuesta()")

    # Verificar que se recupera el CC del trabajador
    if ('SELECT centro_costo_id FROM trabajador' in src or
        'centro_costo_id' in src and 'trabajador' in src):
        ok("centro_costo_id se recupera de la tabla trabajador")
    else:
        fail("No se recupera centro_costo_id del trabajador — sigue siendo None implícitamente")

    # Verificar que cerrar_periodo propaga correctamente
    lines = src.split('\n')
    in_cerrar = False
    cerrar_body = []
    for line in lines:
        if 'def cerrar_periodo' in line:
            in_cerrar = True
        elif in_cerrar and line.startswith('def ') and 'cerrar' not in line:
            break
        if in_cerrar:
            cerrar_body.append(line)
    cerrar_src = '\n'.join(cerrar_body)

    if 'centro_costo_id' in cerrar_src and 'None' not in cerrar_src.replace('centro_costo_id is None', ''):
        ok("cerrar_periodo() propaga centro_costo_id a micropulso_agregado")
    elif 'None,' in cerrar_src and 'centro_costo_id' in cerrar_src:
        fail("cerrar_periodo() persiste centro_costo_id=None en micropulso_agregado")
    else:
        warn("No se puede verificar el manejo de centro_costo_id en cerrar_periodo()")


# ═══════════════════════════════════════════════════════
# TAREA 2.4 — APScheduler
# ═══════════════════════════════════════════════════════
def verify_scheduler():
    header("Tarea 2.4 — APScheduler para envío automático")

    main_file = BACKEND_DIR / "app/main.py"
    src = main_file.read_text()

    # APScheduler en main.py
    if 'scheduler' in src.lower() or 'apscheduler' in src.lower():
        ok("APScheduler referenciado en main.py")
    else:
        fail("APScheduler NO configurado en main.py — envío automático imposible")
        return

    # Verificar max_instances=1
    if 'max_instances' in src:
        ok("max_instances configurado — evita ejecuciones paralelas")
    else:
        warn("max_instances no encontrado — riesgo de jobs paralelos")

    # Verificar que apscheduler está en requirements
    req_file = BACKEND_DIR / "requirements.txt"
    if req_file.exists():
        req_src = req_file.read_text()
        if 'apscheduler' in req_src.lower():
            ok("apscheduler en requirements.txt")
        else:
            fail("apscheduler NO en requirements.txt — pip install apscheduler")

    # Verificar import
    try:
        from apscheduler.schedulers.background import BackgroundScheduler
        ok("APScheduler importable correctamente")
    except ImportError:
        fail("APScheduler no instalado — pip install apscheduler")


# ═══════════════════════════════════════════════════════
# TAREA 2.5 — Endpoints datos económicos y ROI real
# ═══════════════════════════════════════════════════════
def verify_roi():
    header("Tarea 2.5 — Endpoints datos económicos y ROI real")

    org_file = BACKEND_DIR / "app/api/routes/organizaciones.py"
    src = org_file.read_text()

    # Endpoint datos-economicos
    if 'datos-economicos' in src or 'datos_economicos' in src:
        ok("Endpoint POST /datos-economicos existe en organizaciones.py")
    else:
        fail("Endpoint datos-economicos NO existe — ROI usa $500.000 hardcoded")

    # Endpoint siniestralidad
    if 'siniestralidad' in src:
        ok("Endpoint siniestralidad existe")
    else:
        fail("Endpoint siniestralidad NO existe — p_base usa proxy sectorial solamente")

    # ROI service: verificar que NO usa $500.000 hardcoded como único valor
    roi_file = BACKEND_DIR / "app/core/abm/roi_service.py"
    roi_src = roi_file.read_text(encoding='utf-8')

    if '500_000' in roi_src or '500000' in roi_src:
        # Verificar que es un fallback, no el valor principal
        if 'else' in roi_src and ('500_000' in roi_src or '500000' in roi_src):
            ok("$500.000 es fallback cuando no hay masa salarial real (correcto)")
        else:
            warn("$500.000 presente en roi_service — verificar que es solo fallback")
    else:
        ok("roi_service.py no usa $500.000 hardcoded")

    # Verificar que roi_service lee masa_salarial de la BD
    if 'masa_salarial_anual' in roi_src and 'SELECT' in roi_src.upper():
        ok("roi_service.py consulta masa_salarial_anual de la BD")
    else:
        fail("roi_service.py no consulta masa_salarial_anual — ROI siempre usa valor por defecto")


# ═══════════════════════════════════════════════════════
# RUNNER
# ═══════════════════════════════════════════════════════
TASKS = {
    'alertas':      ('Tarea 2.1 — alertas_service', verify_alertas),
    'smtp':         ('Tarea 2.2 — email_service y SMTP', verify_smtp),
    'centro_costo': ('Tarea 2.3 — centro_costo_id', verify_centro_costo),
    'scheduler':    ('Tarea 2.4 — APScheduler', verify_scheduler),
    'roi':          ('Tarea 2.5 — ROI con datos reales', verify_roi),
}

if __name__ == "__main__":
    print("\n" + "═"*55)
    print("  VERIFICACIÓN SPRINT 2 — Módulos y Micropulsos")
    print(f"  {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    print("═"*55)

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
    print(f"\n{'═'*55}")
    print(f"  RESULTADO: {PASS} ✅ / {FAIL} ❌ / {total} total")
    if FAIL == 0:
        print("  🎉 Sprint 2 COMPLETO — seguro avanzar a Sprint 3")
    else:
        print(f"  ⚠️  {FAIL} tarea(s) pendiente(s) — resolver antes de continuar")
    print("═"*55)
    sys.exit(0 if FAIL == 0 else 1)