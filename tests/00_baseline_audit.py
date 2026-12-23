"""
VoxMi ABM — Auditoría de Estado Actual (Baseline)
===================================================
Ejecutar ANTES de cualquier cambio para documentar el estado real del sistema.

Uso:
    cd backend
    python ../tests/00_baseline_audit.py

Genera un reporte que confirma exactamente qué está roto y qué funciona.
Este es el punto de partida verificable.
"""

import sys
import os
import importlib
import sqlite3
import hashlib
import traceback
from pathlib import Path
from datetime import datetime

# ─── configuración de paths ───────────────────────────────────────────────────
BACKEND_DIR = Path(__file__).parent.parent / "backend"
sys.path.insert(0, str(BACKEND_DIR))

RESULTS = []
PASS = 0
FAIL = 0
WARN = 0

def check(name, fn, expected_result="pass"):
    global PASS, FAIL, WARN
    try:
        result = fn()
        if result is True or result == "pass":
            status = "✅ PASS"
            PASS += 1
        elif result == "warn":
            status = "⚠️  WARN"
            WARN += 1
        else:
            status = f"❌ FAIL — {result}"
            FAIL += 1
        RESULTS.append((status, name))
        print(f"  {status} | {name}")
    except Exception as e:
        status = f"❌ ERROR — {type(e).__name__}: {str(e)[:80]}"
        FAIL += 1
        RESULTS.append((status, name))
        print(f"  {status} | {name}")


# ═══════════════════════════════════════════════════════════════════════════════
# BLOQUE 1 — SEGURIDAD (Sprint 1)
# ═══════════════════════════════════════════════════════════════════════════════
print("\n" + "═"*60)
print("BLOQUE 1 — SEGURIDAD")
print("═"*60)

def check_sha256():
    """Debe fallar: el sistema actual usa SHA-256 sin salt."""
    import hashlib as h
    # Simular lo que hace el código actual
    pwd = "testpass"
    hashed = h.sha256(pwd.encode()).hexdigest()
    # SHA-256 siempre produce el mismo hash para la misma entrada (sin salt)
    hashed2 = h.sha256(pwd.encode()).hexdigest()
    if hashed == hashed2:
        return "SHA-256 sin salt CONFIRMADO — mismo hash para misma password"
    return "pass"

def check_bcrypt_available():
    """passlib[bcrypt] debe estar instalado."""
    try:
        from passlib.context import CryptContext
        ctx = CryptContext(schemes=["bcrypt"], deprecated="auto")
        h = ctx.hash("test")
        return True if h.startswith("$2b$") else "bcrypt instalado pero hash incorrecto"
    except ImportError:
        return "passlib no instalado — pip install passlib[bcrypt]"

def check_logout_real():
    """Debe fallar: logout actual no hace nada."""
    import ast
    auth_file = BACKEND_DIR / "app/api/routes/auth.py"
    src = auth_file.read_text()
    # Buscar el endpoint logout
    if 'async def logout' in src:
        # Verificar si hay UPDATE en el cuerpo del logout
        lines = src.split('\n')
        in_logout = False
        logout_body = []
        for line in lines:
            if 'async def logout' in line:
                in_logout = True
            elif in_logout and line.startswith('async def '):
                break
            elif in_logout:
                logout_body.append(line)
        body = '\n'.join(logout_body)
        if 'refresh_token' in body and 'NULL' in body.upper():
            return True  # ya está corregido
        elif 'return success_response' in body and 'refresh_token' not in body:
            return "logout NO invalida refresh_token — solo retorna mensaje"
    return "warn"

def check_jwt_secret():
    """Debe detectar el secret inseguro por defecto."""
    try:
        from app.config import settings
        insecure = "voxmi-secret-key-change-in-production"
        if settings.JWT_SECRET_KEY == insecure:
            return "JWT_SECRET_KEY usa valor por defecto INSEGURO"
        elif len(settings.JWT_SECRET_KEY) < 32:
            return f"JWT_SECRET_KEY muy corta: {len(settings.JWT_SECRET_KEY)} chars (mínimo 32)"
        return True
    except Exception as e:
        return f"Error al leer config: {e}"

def check_sqlite_wal():
    """Verificar si WAL mode está configurado."""
    db_path = BACKEND_DIR / "voxmi.db"
    if not db_path.exists():
        return "warn"  # BD no existe aún, es OK
    conn = sqlite3.connect(str(db_path))
    result = conn.execute("PRAGMA journal_mode").fetchone()
    conn.close()
    if result and result[0] == 'wal':
        return True
    return f"journal_mode es '{result[0] if result else 'unknown'}' — debe ser 'wal'"

def check_db_centralizado():
    """Verificar si existe db.py centralizado."""
    db_file = BACKEND_DIR / "app/core/db.py"
    if db_file.exists():
        src = db_file.read_text()
        if 'journal_mode=WAL' in src or 'journal_mode' in src:
            return True
        return "app/core/db.py existe pero no configura WAL"
    return "app/core/db.py NO existe — conexiones dispersas en 8+ módulos"

def check_imports_main():
    """Verificar imports duplicados en main.py."""
    main_file = BACKEND_DIR / "app/main.py"
    src = main_file.read_text()
    import_lines = [l for l in src.split('\n') if 'from app.api.routes import' in l]
    if len(import_lines) > 1:
        return f"{len(import_lines)} líneas de import duplicadas en main.py"
    return True

check("SHA-256 sin salt confirmado (debe reportar problema)", check_sha256)
check("bcrypt disponible en requirements", check_bcrypt_available)
check("logout real (invalida refresh_token)", check_logout_real)
check("JWT_SECRET_KEY segura", check_jwt_secret)
check("SQLite WAL mode activo", check_sqlite_wal)
check("db.py centralizado existe", check_db_centralizado)
check("imports limpios en main.py", check_imports_main)


# ═══════════════════════════════════════════════════════════════════════════════
# BLOQUE 2 — MÓDULOS Y CADENA MICROPULSOS (Sprint 2)
# ═══════════════════════════════════════════════════════════════════════════════
print("\n" + "═"*60)
print("BLOQUE 2 — MÓDULOS Y CADENA MICROPULSOS")
print("═"*60)

def check_alertas_service():
    """alertas_service.py debe existir con la función requerida."""
    alertas_file = BACKEND_DIR / "app/core/abm/alertas_service.py"
    if not alertas_file.exists():
        return "alertas_service.py NO EXISTE — causa ImportError en runtime"
    src = alertas_file.read_text()
    if 'generar_alertas_para_organizacion' in src:
        return True
    return "alertas_service.py existe pero falta generar_alertas_para_organizacion()"

def check_smtp_real():
    """enviar_micropulsos debe usar SMTP real, no solo logger."""
    micro_file = BACKEND_DIR / "app/core/abm/micropulso_service.py"
    src = micro_file.read_text()
    # Buscar el bloque de envío
    if 'logger.info(f"Enviando micropulso' in src:
        # Verificar si hay SMTP real también
        if 'smtplib' in src or 'email_service' in src or 'send_email' in src:
            return True
        return "enviar_micropulsos() usa solo logger.info — SMTP mock, emails NO se envían"
    return True  # ya corregido

def check_email_service():
    """email_service.py debe existir."""
    email_file = BACKEND_DIR / "app/core/email_service.py"
    if not email_file.exists():
        return "app/core/email_service.py NO existe"
    return True

def check_centro_costo_micropulso():
    """centro_costo_id no debe ser None en respuestas."""
    micro_file = BACKEND_DIR / "app/core/abm/micropulso_service.py"
    src = micro_file.read_text()
    # Buscar la línea problemática
    if 'trabajador_hash, None,' in src:
        return "centro_costo_id se persiste como None en respuesta_micropulso"
    return True

def check_scheduler():
    """APScheduler debe estar configurado en main.py."""
    main_file = BACKEND_DIR / "app/main.py"
    src = main_file.read_text()
    if 'scheduler' in src.lower() or 'apscheduler' in src.lower():
        return True
    return "APScheduler NO configurado en main.py — envío automático imposible"

def check_endpoint_datos_economicos():
    """Endpoint para datos económicos debe existir."""
    org_file = BACKEND_DIR / "app/api/routes/organizaciones.py"
    src = org_file.read_text()
    if 'datos-economicos' in src or 'datos_economicos' in src:
        return True
    return "Endpoint POST /datos-economicos NO existe — ROI usa $500.000 hardcoded"

check("alertas_service.py existe con función requerida", check_alertas_service)
check("email_service.py centralizado", check_email_service)
check("SMTP real en enviar_micropulsos (no solo mock)", check_smtp_real)
check("centro_costo_id no es None en micropulsos", check_centro_costo_micropulso)
check("APScheduler configurado en main.py", check_scheduler)
check("Endpoint datos económicos existe", check_endpoint_datos_economicos)


# ═══════════════════════════════════════════════════════════════════════════════
# BLOQUE 3 — CORRECTITUD METODOLÓGICA (Sprint 3)
# ═══════════════════════════════════════════════════════════════════════════════
print("\n" + "═"*60)
print("BLOQUE 3 — CORRECTITUD METODOLÓGICA")
print("═"*60)

def check_agente_duplicado():
    """AgenteTrabajador NO debe estar declarada dos veces."""
    abm_file = BACKEND_DIR / "app/core/abm/voxmi_ml_abm.py"
    src = abm_file.read_text()
    count = src.count("class AgenteTrabajador")
    if count == 1:
        return True
    return f"AgenteTrabajador declarada {count} veces en voxmi_ml_abm.py"

def check_pesos_iep_propagados():
    """El bloque TODO/pass en inicializar() NO debe existir."""
    abm_file = BACKEND_DIR / "app/core/abm/voxmi_ml_abm.py"
    src = abm_file.read_text()
    # Buscar el bloque problemático
    if '# TODO' in src and 'pass' in src and 'pesos_iep is not None' in src:
        # Verificar que el pass viene justo después del if pesos_iep
        lines = src.split('\n')
        for i, line in enumerate(lines):
            if 'pesos_iep is not None' in line:
                # Mirar las siguientes líneas
                next_lines = '\n'.join(lines[i:i+5])
                if 'pass' in next_lines and 'self.pesos_iep' not in next_lines:
                    return "pesos_iep NO se propaga a agentes — bloque TODO/pass sin implementar"
    # Verificar que self.pesos_iep se asigna correctamente
    if 'self.pesos_iep = pesos_iep' in src:
        return True
    return "warn"

def check_conversion_ceal_voxmi():
    """La conversión 5-valor sobre puntajes agregados debe estar corregida."""
    abm_file = BACKEND_DIR / "app/core/abm/abm_service.py"
    src = abm_file.read_text()
    # Buscar el problema: aplicar 5-valor sobre puntajes que pueden ser 0-32
    if 'df[col] = 5 - df[col]' in src:
        # Verificar si hay comentario de corrección o normalización
        if 'MAX_PUNTAJE' in src or 'max_puntaje' in src:
            return True  # corregido con normalización
        return "Conversión 5-valor aplicada sobre puntajes agregados (rango 0-32) — produce valores negativos"
    return True

def check_suma_pesos_iep():
    """SUMA_PESOS_IEP debe ser exactamente 2.815."""
    try:
        from app.core.abm.voxmi_ml_abm import PESOS_IEP, SUMA_PESOS_IEP
        suma_calculada = sum(PESOS_IEP.values())
        diff = abs(suma_calculada - 2.815)
        if diff < 0.001:
            return True
        return f"SUMA_PESOS_IEP = {suma_calculada:.4f} ≠ 2.815 (diferencia: {diff:.6f})"
    except ImportError as e:
        return f"No se puede importar voxmi_ml_abm: {e}"

def check_iep_vu_discrimina():
    """IEP con VU=4 debe ser mayor que IEP con VU=1."""
    try:
        from app.core.abm.voxmi_ml_abm import calcular_iep, PESOS_IEP
        # Crear dims base con valor neutro (2.5)
        dims_base = {d: 2.5 for d in PESOS_IEP}
        dims_vu_alto = {**dims_base, 'VU': 4.0}
        dims_vu_bajo = {**dims_base, 'VU': 1.0}
        iep_alto = calcular_iep(dims_vu_alto)
        iep_bajo = calcular_iep(dims_vu_bajo)
        if iep_alto > iep_bajo:
            return True
        return f"IEP(VU=4)={iep_alto:.3f} NO > IEP(VU=1)={iep_bajo:.3f} — VU no discrimina correctamente"
    except Exception as e:
        return f"Error: {e}"

def check_iep_rc_invertida():
    """RC es dimensión protectora — IEP con RC=4 debe ser MENOR que RC=1."""
    try:
        from app.core.abm.voxmi_ml_abm import calcular_iep, PESOS_IEP
        dims_base = {d: 2.5 for d in PESOS_IEP}
        dims_rc_alto = {**dims_base, 'RC': 4.0}
        dims_rc_bajo = {**dims_base, 'RC': 1.0}
        iep_rc_alto = calcular_iep(dims_rc_alto)
        iep_rc_bajo = calcular_iep(dims_rc_bajo)
        if iep_rc_bajo > iep_rc_alto:
            return True
        return f"RC no se invierte: IEP(RC=1)={iep_rc_bajo:.3f} debería ser > IEP(RC=4)={iep_rc_alto:.3f}"
    except Exception as e:
        return f"Error: {e}"

def check_p_deterioro_dinamico():
    """P_deterioro debe leer CEAL-SM real, no ser constante."""
    roi_file = BACKEND_DIR / "app/core/abm/roi_service.py"
    src = roi_file.read_text()
    # Buscar si la función consulta la BD
    if 'calcular_p_deterioro' in src:
        lines = src.split('\n')
        in_fn = False
        fn_body = []
        for line in lines:
            if 'def calcular_p_deterioro' in line:
                in_fn = True
            elif in_fn and line.startswith('def '):
                break
            elif in_fn:
                fn_body.append(line)
        body = '\n'.join(fn_body)
        if 'SELECT' in body or 'ceal_sm_aplicacion' in body or 'estado_riesgo_ct' in body:
            return True
        elif 'P_DETERIORO_GLOBAL' in body or 'P_DETERIORO_CRITICO' in body:
            return "P_deterioro es constante sectorial — no lee estado CEAL-SM real de la organización"
    return "warn"

check("AgenteTrabajador declarada exactamente 1 vez", check_agente_duplicado)
check("pesos_iep se propaga a AgenteTrabajador (no TODO/pass)", check_pesos_iep_propagados)
check("Conversión CEAL→VoxMi correcta (no 5-valor sobre agregados)", check_conversion_ceal_voxmi)
check("SUMA_PESOS_IEP = 2.815 ± 0.001", check_suma_pesos_iep)
check("IEP: VU=4 produce mayor riesgo que VU=1", check_iep_vu_discrimina)
check("IEP: RC es dimensión invertida (RC=4 → menor riesgo)", check_iep_rc_invertida)
check("P_deterioro dinámico desde CEAL-SM real", check_p_deterioro_dinamico)


# ═══════════════════════════════════════════════════════════════════════════════
# BLOQUE 4 — SCHEMA Y CALIDAD (Sprint 4)
# ═══════════════════════════════════════════════════════════════════════════════
print("\n" + "═"*60)
print("BLOQUE 4 — SCHEMA Y CALIDAD")
print("═"*60)

def check_schema_unico():
    """schema_voxmi.sql debe estar deprecado (en archive)."""
    schema_file = BACKEND_DIR / "app/sql/schema_voxmi.sql"
    archive_file = BACKEND_DIR.parent / "docs/archive/schema_voxmi_legacy.sql"
    if archive_file.exists():
        return True
    if schema_file.exists():
        return "schema_voxmi.sql activo — dos fuentes de verdad para el DDL"
    return True  # no existe, OK

def check_ddl_hora_envio():
    """hora_envio debe existir en la tabla config_micropulso del DDL."""
    init_file = BACKEND_DIR / "init_db.py"
    src = init_file.read_text()
    # Buscar la definición de config_micropulso
    if 'config_micropulso' in src and 'hora_envio' in src:
        return True
    return "columna hora_envio ausente en DDL de config_micropulso"

def check_ddl_evidencia():
    """evidencia debe existir en hito_normativo del DDL."""
    init_file = BACKEND_DIR / "init_db.py"
    src = init_file.read_text()
    if 'hito_normativo' in src and 'evidencia' in src:
        return True
    return "columna evidencia ausente en DDL de hito_normativo"

def check_tabla_prediction_abm():
    """prediction_abm debe existir en el DDL."""
    init_file = BACKEND_DIR / "init_db.py"
    src = init_file.read_text()
    if 'prediction_abm' in src:
        return True
    return "tabla prediction_abm NO existe en DDL — prerequisito de Sprint 5"

def check_tests_existen():
    """Suite de tests core debe existir."""
    tests_dir = BACKEND_DIR / "tests"
    if not tests_dir.exists():
        return "directorio tests/ NO existe"
    test_files = list(tests_dir.glob("test_*.py"))
    if len(test_files) == 0:
        return "directorio tests/ existe pero no tiene archivos test_*.py"
    return True

def check_arch_decisions():
    """ARCHITECTURE_DECISIONS.md debe existir en raíz del repo."""
    repo_root = BACKEND_DIR.parent
    arch_file = repo_root / "ARCHITECTURE_DECISIONS.md"
    if arch_file.exists():
        return True
    return "ARCHITECTURE_DECISIONS.md NO existe en raíz del repositorio"

def check_known_gaps():
    """KNOWN_GAPS.md debe existir."""
    repo_root = BACKEND_DIR.parent
    gaps_file = repo_root / "KNOWN_GAPS.md"
    if gaps_file.exists():
        return True
    return "KNOWN_GAPS.md NO existe en raíz del repositorio"

check("schema_voxmi.sql deprecado (en archive)", check_schema_unico)
check("DDL incluye hora_envio en config_micropulso", check_ddl_hora_envio)
check("DDL incluye evidencia en hito_normativo", check_ddl_evidencia)
check("Tabla prediction_abm en DDL", check_tabla_prediction_abm)
check("Suite de tests existe (tests/test_*.py)", check_tests_existen)
check("ARCHITECTURE_DECISIONS.md en raíz", check_arch_decisions)
check("KNOWN_GAPS.md en raíz", check_known_gaps)


# ═══════════════════════════════════════════════════════════════════════════════
# BLOQUE 5 — FEEDBACK LOOP (Sprint 5)
# ═══════════════════════════════════════════════════════════════════════════════
print("\n" + "═"*60)
print("BLOQUE 5 — FEEDBACK LOOP")
print("═"*60)

def check_predicciones_guardadas():
    """abm_service debe guardar predicciones en prediction_abm."""
    abm_file = BACKEND_DIR / "app/core/abm/abm_service.py"
    src = abm_file.read_text()
    if 'prediction_abm' in src:
        return True
    return "abm_service.py NO guarda predicciones en prediction_abm"

def check_feedback_validator():
    """feedback_validator.py debe existir."""
    fv_file = BACKEND_DIR / "app/core/abm/feedback_validator.py"
    if not fv_file.exists():
        return "feedback_validator.py NO existe"
    src = fv_file.read_text()
    if 'comparar_prediccion_con_realidad' in src:
        return True
    return "feedback_validator.py existe pero falta comparar_prediccion_con_realidad()"

def check_drift_detector():
    """drift_detector.py debe existir."""
    dd_file = BACKEND_DIR / "app/core/abm/drift_detector.py"
    if not dd_file.exists():
        return "drift_detector.py NO existe"
    return True

check("predicciones guardadas en abm_service", check_predicciones_guardadas)
check("feedback_validator.py existe con función requerida", check_feedback_validator)
check("drift_detector.py existe", check_drift_detector)


# ═══════════════════════════════════════════════════════════════════════════════
# RESUMEN FINAL
# ═══════════════════════════════════════════════════════════════════════════════
total = PASS + FAIL + WARN
print("\n" + "═"*60)
print("RESUMEN DE AUDITORÍA BASELINE")
print("═"*60)
print(f"  ✅ PASS : {PASS:2d} / {total}")
print(f"  ⚠️  WARN : {WARN:2d} / {total}  (funciona pero requiere atención)")
print(f"  ❌ FAIL : {FAIL:2d} / {total}  (debe corregirse)")
print(f"\n  Estado del sistema: ", end="")
if FAIL == 0:
    print("✅ LISTO PARA PRODUCCIÓN")
elif FAIL <= 3:
    print("🟡 REQUIERE CORRECCIONES MENORES")
elif FAIL <= 9:
    print("🟠 REQUIERE CORRECCIONES IMPORTANTES (MVP no vendible aún)")
else:
    print("🔴 SISTEMA CON BRECHAS CRÍTICAS MÚLTIPLES")

print(f"\n  Generado: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
print("  Guardar este output como baseline antes de iniciar Sprint 1")
print("═"*60)