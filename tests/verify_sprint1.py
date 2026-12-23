"""
VoxMi ABM — Verificación Sprint 1: Seguridad y Estabilidad
============================================================
Ejecutar DESPUÉS de completar cada tarea del Sprint 1.
Cada función de verificación es independiente.

Uso:
    cd backend
    python ../tests/verify_sprint1.py             # todas las tareas
    python ../tests/verify_sprint1.py bcrypt      # solo tarea específica
    python ../tests/verify_sprint1.py logout
    python ../tests/verify_sprint1.py jwt
    python ../tests/verify_sprint1.py db
    python ../tests/verify_sprint1.py imports
"""

import sys
import os
import sqlite3
import traceback
from pathlib import Path
from datetime import datetime

BACKEND_DIR = Path(__file__).parent.parent / "backend"
sys.path.insert(0, str(BACKEND_DIR))

PASS = 0
FAIL = 0

def ok(msg):
    global PASS
    PASS += 1
    print(f"  ✅ {msg}")

def fail(msg):
    global FAIL
    FAIL += 1
    print(f"  ❌ {msg}")

def header(title):
    print(f"\n{'─'*50}")
    print(f"  {title}")
    print(f"{'─'*50}")


# ═══════════════════════════════════════════════════════
# TAREA 1.1 — bcrypt
# ═══════════════════════════════════════════════════════
def verify_bcrypt():
    header("Tarea 1.1 — Reemplazo SHA-256 por bcrypt")

    # 1. passlib importable
    try:
        from passlib.context import CryptContext
        ok("passlib.context importable")
    except ImportError:
        fail("passlib no instalado — pip install passlib[bcrypt]")
        return

    # 2. hash_password produce formato $2b$
    try:
        from app.api.routes.auth import hash_password, verify_password
        h = hash_password("testpassword123")
        if h.startswith("$2b$"):
            ok(f"hash_password() produce formato bcrypt ($2b$...)")
        else:
            fail(f"hash_password() produce '{h[:20]}...' — NO es bcrypt")
            return
    except ImportError as e:
        fail(f"No se puede importar auth.py: {e}")
        return

    # 3. Misma password produce hash DIFERENTE cada vez (salt aleatorio)
    h1 = hash_password("mismapassword")
    h2 = hash_password("mismapassword")
    if h1 != h2:
        ok("Hashes son diferentes para la misma password (salt aleatorio ✓)")
    else:
        fail("Hashes SON IGUALES — SHA-256 sin salt sigue activo")

    # 4. verify_password funciona correctamente
    pwd = "contraseña_segura_456"
    hashed = hash_password(pwd)
    if verify_password(pwd, hashed):
        ok("verify_password(correcto) → True")
    else:
        fail("verify_password(correcto) → False — verificación rota")

    if not verify_password("password_incorrecta", hashed):
        ok("verify_password(incorrecto) → False")
    else:
        fail("verify_password(incorrecto) → True — verificación insegura")

    # 5. SHA-256 ya NO está en uso
    import inspect
    from app.api.routes import auth as auth_module
    src = inspect.getsource(auth_module)
    if 'sha256' in src.lower() and 'hashlib' in src:
        fail("hashlib.sha256 todavía presente en auth.py — revisar si sigue usándose")
    else:
        ok("hashlib.sha256 eliminado de auth.py")

    # 6. hashlib puede existir para otras cosas pero no para passwords
    if 'sha256(request.password' in src or 'sha256(password.encode' in src:
        fail("sha256 todavía se usa para hashear passwords en el código")
    else:
        ok("sha256 NO se usa para hashear passwords en el flujo de login")


# ═══════════════════════════════════════════════════════
# TAREA 1.2 — logout real
# ═══════════════════════════════════════════════════════
def verify_logout():
    header("Tarea 1.2 — Logout real que invalida refresh_token")

    # 1. El endpoint tiene get_current_user como dependencia
    import inspect
    try:
        from app.api.routes import auth as auth_module
        src = inspect.getsource(auth_module)
    except Exception as e:
        fail(f"No se puede leer auth.py: {e}")
        return

    # Buscar la función logout y su firma
    lines = src.split('\n')
    logout_lines = []
    in_logout = False
    for line in lines:
        if 'async def logout' in line:
            in_logout = True
        elif in_logout and line.strip().startswith('async def ') and 'logout' not in line:
            break
        if in_logout:
            logout_lines.append(line)

    logout_src = '\n'.join(logout_lines)

    if 'get_current_user' in logout_src:
        ok("logout() recibe get_current_user como dependencia")
    else:
        fail("logout() NO tiene get_current_user — no sabe qué usuario desloguear")

    # 2. El cuerpo actualiza refresh_token en BD
    if 'refresh_token' in logout_src and ('NULL' in logout_src or 'None' in logout_src):
        ok("logout() actualiza refresh_token a NULL en BD")
    else:
        fail("logout() NO actualiza refresh_token en BD — tokens siguen válidos post-logout")

    # 3. Hay una operación de UPDATE o equivalente
    if 'UPDATE' in logout_src.upper() or 'cursor.execute' in logout_src:
        ok("logout() ejecuta operación de base de datos")
    else:
        fail("logout() no tiene operación de BD — solo retorna mensaje")

    # 4. Test de integración básico (requiere BD)
    db_path = BACKEND_DIR / "voxmi.db"
    if db_path.exists():
        conn = sqlite3.connect(str(db_path))
        conn.row_factory = sqlite3.Row
        # Verificar que la tabla usuario tiene columna refresh_token
        try:
            cursor = conn.cursor()
            cursor.execute("PRAGMA table_info(usuario)")
            cols = [row['name'] for row in cursor.fetchall()]
            if 'refresh_token' in cols:
                ok("Tabla usuario tiene columna refresh_token")
            else:
                fail("Tabla usuario NO tiene columna refresh_token")
            conn.close()
        except Exception as e:
            fail(f"Error al verificar BD: {e}")
            if conn:
                conn.close()
    else:
        print("  ⚠️  BD no existe aún — test de integración con BD omitido")


# ═══════════════════════════════════════════════════════
# TAREA 1.3 — JWT_SECRET_KEY segura
# ═══════════════════════════════════════════════════════
def verify_jwt():
    header("Tarea 1.3 — JWT_SECRET_KEY obligatoria y segura")

    # 1. config.py levanta error si el valor es inseguro
    import inspect
    try:
        import app.config as config_module
        src = inspect.getsource(config_module)
    except Exception as e:
        fail(f"No se puede leer config.py: {e}")
        return

    insecure_default = "voxmi-secret-key-change-in-production"

    if 'ValueError' in src and ('JWT_SECRET_KEY' in src or 'secret' in src.lower()):
        ok("config.py levanta ValueError si JWT_SECRET_KEY es insegura")
    else:
        fail("config.py NO levanta ValueError — acepta secret inseguro silenciosamente")

    # 2. El valor actual NO es el default inseguro
    try:
        from app.config import settings
        if settings.JWT_SECRET_KEY == insecure_default:
            fail(f"JWT_SECRET_KEY usa el valor inseguro por defecto")
        elif len(settings.JWT_SECRET_KEY) < 32:
            fail(f"JWT_SECRET_KEY muy corta: {len(settings.JWT_SECRET_KEY)} chars (mínimo 32)")
        else:
            ok(f"JWT_SECRET_KEY configurada y segura ({len(settings.JWT_SECRET_KEY)} chars)")
    except ValueError as e:
        # Esto es CORRECTO si no hay variable de entorno configurada
        ok(f"config.py lanza ValueError correctamente cuando no hay JWT_SECRET_KEY en entorno")
    except Exception as e:
        fail(f"Error inesperado al leer settings: {e}")

    # 3. Verificar que hay documentación del .env
    env_example = BACKEND_DIR.parent / ".env.example"
    env_file = BACKEND_DIR / ".env.example"
    if env_example.exists() or env_file.exists():
        ok(".env.example existe — variables de entorno documentadas")
    else:
        print("  ⚠️  .env.example no existe — considerar crear para documentar variables requeridas")

    # 4. .env no está en el repositorio (seguridad)
    gitignore = BACKEND_DIR.parent / ".gitignore"
    if gitignore.exists():
        content = gitignore.read_text()
        if '.env' in content:
            ok(".env está en .gitignore — no se subirá al repositorio")
        else:
            fail(".env NO está en .gitignore — riesgo de exponer credenciales")
    else:
        fail(".gitignore no existe — crear e incluir .env")


# ═══════════════════════════════════════════════════════
# TAREA 1.4 — db.py centralizado con WAL mode
# ═══════════════════════════════════════════════════════
def verify_db():
    header("Tarea 1.4 — db.py centralizado con WAL mode")

    # 1. El archivo existe
    db_file = BACKEND_DIR / "app/core/db.py"
    if not db_file.exists():
        fail("app/core/db.py NO existe")
        return
    ok("app/core/db.py existe")

    # 2. Contiene get_connection()
    src = db_file.read_text()
    if 'def get_connection' in src:
        ok("get_connection() definida en db.py")
    else:
        fail("get_connection() NO definida en db.py")
        return

    # 3. Configura WAL mode
    if 'journal_mode' in src and 'WAL' in src.upper():
        ok("WAL mode configurado en get_connection()")
    else:
        fail("WAL mode NO configurado en get_connection()")

    # 4. Configura row_factory
    if 'row_factory' in src and 'sqlite3.Row' in src:
        ok("row_factory = sqlite3.Row configurado")
    else:
        fail("row_factory no configurado — fetchone() retorna tuples en vez de dicts")

    # 5. get_connection() realmente funciona
    try:
        from app.core.db import get_connection
        conn = get_connection()
        result = conn.execute("PRAGMA journal_mode").fetchone()
        mode = result[0] if result else "unknown"
        if mode == 'wal':
            ok(f"get_connection() funciona y WAL mode activo: journal_mode='{mode}'")
        else:
            fail(f"get_connection() funciona pero journal_mode='{mode}' (debe ser 'wal')")
        conn.close()
    except Exception as e:
        fail(f"get_connection() lanza error: {e}")

    # 6. Los módulos core usan db.py (no sqlite3.connect() directo)
    modules_to_check = [
        "app/core/abm/abm_service.py",
        "app/core/abm/gestion_service.py",
        "app/core/abm/micropulso_service.py",
        "app/core/abm/roi_service.py",
    ]
    modules_using_direct = []
    for mod_path in modules_to_check:
        mod_file = BACKEND_DIR / mod_path
        if mod_file.exists():
            mod_src = mod_file.read_text()
            # Detectar sqlite3.connect() que no sea en db.py
            if 'sqlite3.connect(' in mod_src:
                modules_using_direct.append(mod_path)

    if not modules_using_direct:
        ok("Todos los módulos core usan db.py (no sqlite3.connect() directo)")
    else:
        fail(f"Módulos con sqlite3.connect() directo: {', '.join(modules_using_direct)}")


# ═══════════════════════════════════════════════════════
# TAREA 1.5 — imports limpios en main.py
# ═══════════════════════════════════════════════════════
def verify_imports():
    header("Tarea 1.5 — Imports consolidados en main.py")

    main_file = BACKEND_DIR / "app/main.py"
    src = main_file.read_text()
    import_lines = [l.strip() for l in src.split('\n')
                    if 'from app.api.routes import' in l]

    if len(import_lines) == 1:
        ok(f"Una sola línea de import: '{import_lines[0]}'")
        # Verificar que incluye todos los routers
        required = ['auth', 'organizaciones', 'ceal_sm', 'simulacion',
                    'micropulsos', 'gestion', 'alertas', 'reportes']
        missing = [r for r in required if r not in import_lines[0]]
        if not missing:
            ok("Todos los routers incluidos en el import")
        else:
            fail(f"Routers faltantes en el import: {missing}")
    elif len(import_lines) == 0:
        fail("No se encontraron imports de routers en main.py")
    else:
        fail(f"{len(import_lines)} líneas de import duplicadas:\n" +
             '\n'.join(f"    {l}" for l in import_lines))

    # Verificar que todos los routers están registrados con include_router
    required_includes = ['auth.router', 'organizaciones.router', 'ceal_sm.router',
                         'simulacion.router', 'micropulsos.router', 'gestion.router',
                         'alertas.router', 'reportes.router']
    missing_includes = [r for r in required_includes if r not in src]
    if not missing_includes:
        ok("Todos los routers registrados con app.include_router()")
    else:
        fail(f"Routers sin include_router: {missing_includes}")


# ═══════════════════════════════════════════════════════
# RUNNER
# ═══════════════════════════════════════════════════════
TASKS = {
    'bcrypt': ('Tarea 1.1 — bcrypt', verify_bcrypt),
    'logout': ('Tarea 1.2 — logout real', verify_logout),
    'jwt':    ('Tarea 1.3 — JWT_SECRET_KEY', verify_jwt),
    'db':     ('Tarea 1.4 — db.py centralizado', verify_db),
    'imports':('Tarea 1.5 — imports limpios', verify_imports),
}

if __name__ == "__main__":
    print("\n" + "═"*50)
    print("  VERIFICACIÓN SPRINT 1 — Seguridad y Estabilidad")
    print(f"  {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    print("═"*50)

    arg = sys.argv[1] if len(sys.argv) > 1 else 'all'

    if arg == 'all':
        for key, (title, fn) in TASKS.items():
            fn()
    elif arg in TASKS:
        TASKS[arg][1]()
    else:
        print(f"Tarea desconocida: {arg}")
        print(f"Opciones: {', '.join(TASKS.keys())}, all")
        sys.exit(1)

    total = PASS + FAIL
    print(f"\n{'═'*50}")
    print(f"  RESULTADO: {PASS} ✅ PASS / {FAIL} ❌ FAIL / {total} total")
    if FAIL == 0:
        print("  🎉 Sprint 1 COMPLETO — seguro avanzar a Sprint 2")
    else:
        print(f"  ⚠️  {FAIL} tarea(s) pendiente(s) — NO avanzar hasta resolver")
    print("═"*50)

    sys.exit(0 if FAIL == 0 else 1)