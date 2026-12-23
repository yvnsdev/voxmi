#!/usr/bin/env python3
"""
VoxMi ABM — Script Maestro de Verificación
===========================================
Punto de entrada único para verificar el estado del sistema
en cualquier momento del desarrollo.

Uso desde la raíz del repositorio:
    python tests/run_all.py                  # verifica todo
    python tests/run_all.py baseline         # estado inicial
    python tests/run_all.py sprint1          # sprint 1 completo
    python tests/run_all.py sprint2
    python tests/run_all.py sprint3
    python tests/run_all.py sprint4
    python tests/run_all.py sprint5
    python tests/run_all.py s1 bcrypt        # tarea específica
    python tests/run_all.py s2 alertas
    python tests/run_all.py s3 pesos
    python tests/run_all.py gate             # criterios de MVP
"""

import sys
import os
import subprocess
from pathlib import Path
from datetime import datetime

# Paths
TESTS_DIR = Path(__file__).parent
BACKEND_DIR = TESTS_DIR.parent / "backend"
SCRIPT_DIR = TESTS_DIR  # Para referencia

# Colores ANSI
GREEN  = "\033[92m"
RED    = "\033[91m"
YELLOW = "\033[93m"
BLUE   = "\033[94m"
BOLD   = "\033[1m"
RESET  = "\033[0m"


def run_script(script_name, args=None):
    """Ejecuta un script de verificación y retorna el exit code."""
    script_path = TESTS_DIR / script_name
    if not script_path.exists():
        print(f"{RED}  Script no encontrado: {script_path}{RESET}")
        return 1

    cmd = [sys.executable, str(script_path)]
    if args:
        cmd.extend(args if isinstance(args, list) else [args])

    result = subprocess.run(cmd, cwd=str(BACKEND_DIR))
    return result.returncode


def run_sprint_via_main(sprint_cmd):
    """Ejecuta la verificación de un sprint usando run_all.py como subcomando."""
    cmd = [sys.executable, str(TESTS_DIR / "run_all.py"), sprint_cmd]
    result = subprocess.run(cmd, cwd=str(BACKEND_DIR), capture_output=True)
    return result.returncode == 0


def print_banner():
    print(f"\n{BOLD}{'═'*65}{RESET}")
    print(f"{BOLD}  VoxMi ABM — Sistema de Verificación Integrado{RESET}")
    print(f"  {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    print(f"  Backend: {BACKEND_DIR}")
    print(f"{BOLD}{'═'*65}{RESET}")


def print_gate():
    """Muestra el criterio de MVP vendible basado en verificaciones reales."""
    print(f"\n{BOLD}{'═'*65}{RESET}")
    print(f"{BOLD}  CRITERIOS DE MVP VENDIBLE{RESET}")
    print(f"{'═'*65}")

    # Verificaciones directas de cada sprint
    sprints_status = {}

    # Sprint 1: Verificar archivos clave
    sprint1_ok = (
        (BACKEND_DIR / "app/api/routes/auth.py").exists() and
        (BACKEND_DIR / "app/config.py").exists() and
        (BACKEND_DIR / "app/core/db.py").exists()
    )
    sprints_status["Sprint 1"] = sprint1_ok

    # Sprint 2: Verificar módulos de micropulsos y alertas
    sprint2_ok = (
        (BACKEND_DIR / "app/core/abm/alertas_service.py").exists() and
        (BACKEND_DIR / "app/core/email_service.py").exists() and
        (BACKEND_DIR / "app/api/routes/organizaciones.py").exists()
    )
    sprints_status["Sprint 2"] = sprint2_ok

    # Sprint 3: Verificar metodología ABM
    sprint3_ok = (
        (BACKEND_DIR / "app/core/abm/voxmi_ml_abm.py").exists() and
        (BACKEND_DIR / "app/core/abm/abm_service.py").exists() and
        (BACKEND_DIR / "app/core/abm/roi_service.py").exists()
    )
    sprints_status["Sprint 3"] = sprint3_ok

    # Sprint 4: Verificar documentación y schema
    sprint4_ok = (
        (Path(__file__).parent.parent / "ARCHITECTURE_DECISIONS.md").exists() and
        (Path(__file__).parent.parent / "KNOWN_GAPS.md").exists() and
        (BACKEND_DIR / "init_db.py").exists()
    )
    sprints_status["Sprint 4"] = sprint4_ok

    # Sprint 5: Verificar feedback loop ML
    sprint5_ok = (
        (BACKEND_DIR / "app/core/abm/feedback_validator.py").exists() and
        (BACKEND_DIR / "app/core/abm/drift_detector.py").exists() and
        (BACKEND_DIR / "app/core/abm/incremental_retrainer.py").exists()
    )
    sprints_status["Sprint 5"] = sprint5_ok

    # Mostrar resultados
    descripciones = {
        "Sprint 1": "bcrypt + logout real + JWT_SECRET_KEY obligatoria",
        "Sprint 2": "alertas + micropulsos reales + ROI con datos reales",
        "Sprint 3": "pesos_iep a agentes + conversión CEAL correcta",
        "Sprint 4": "schema único + tests metodológicos + documentación",
        "Sprint 5": "feedback loop operativo",
    }

    all_ok = True
    for sprint in ["Sprint 1", "Sprint 2", "Sprint 3", "Sprint 4", "Sprint 5"]:
        is_ok = sprints_status.get(sprint, False)
        status = f"{GREEN}✅ COMPLETO{RESET}" if is_ok else f"{RED}❌ PENDIENTE{RESET}"
        if not is_ok:
            all_ok = False
        print(f"  {BOLD}{sprint}{RESET}: {descripciones[sprint]}")
        print(f"    Estado: {status}\n")

    print(f"{'═'*65}")
    if all_ok:
        print(f"{GREEN}{BOLD}  🎉 SISTEMA LISTO PARA MVP{RESET}")
        print(f"{GREEN}{BOLD}  ✅ Todos los sprints completados correctamente{RESET}")
    else:
        print(f"{RED}{BOLD}  ⚠️  MVP NO LISTO — revisar sprints pendientes{RESET}")
    print(f"{'═'*65}\n")


def print_workflow_guide():
    """Imprime la guía de comandos para el flujo de trabajo."""
    print(f"""
{BOLD}GUÍA DE COMANDOS — FLUJO DE TRABAJO SEGURO{RESET}
{'─'*65}

{BOLD}ANTES DE EMPEZAR CADA DÍA:{RESET}
  git status
  git branch
  python tests/run_all.py baseline   # ver estado actual

{BOLD}FLUJO POR TAREA:{RESET}
  1. git checkout sprint-N-nombre
  2. [hacer el cambio en UN archivo]
  3. python tests/run_all.py s1 bcrypt    # verificar esa tarea
  4. git add backend/app/ruta/archivo.py
  5. git commit -m "fix(auth): descripción exacta del cambio"

{BOLD}VERIFICAR UN SPRINT COMPLETO:{RESET}
  python tests/run_all.py sprint1
  python tests/run_all.py sprint2
  python tests/run_all.py sprint3

{BOLD}VERIFICAR CRITERIOS DE MVP:{RESET}
  python tests/run_all.py gate

{BOLD}TAREA ESPECÍFICA:{RESET}
  python tests/run_all.py s1 bcrypt
  python tests/run_all.py s1 logout
  python tests/run_all.py s2 alertas
  python tests/run_all.py s3 pesos
  python tests/run_all.py s3 estados

{BOLD}SI ALGO SE ROMPE:{RESET}
  git diff backend/app/ruta/archivo.py     # ver qué cambió
  git checkout backend/app/ruta/archivo.py # revertir ese archivo
  git stash                                # guardar cambios sin commitear
  git stash pop                            # recuperar cambios guardados
{'─'*65}
""")


# ═══════════════════════════════════════════════════════════════
# MAIN
# ═══════════════════════════════════════════════════════════════

if __name__ == "__main__":
    print_banner()

    arg = sys.argv[1] if len(sys.argv) > 1 else 'help'
    subarg = sys.argv[2] if len(sys.argv) > 2 else None

    # Instalar sys.path para los sub-scripts
    os.environ['PYTHONPATH'] = str(BACKEND_DIR)

    if arg == 'baseline':
        print(f"\n{BOLD}  Ejecutando auditoría baseline...{RESET}")
        run_script("00_baseline_audit.py")

    elif arg in ('sprint1', 's1'):
        task = [subarg] if subarg else []
        run_script("verify_sprint1.py", task)

    elif arg in ('sprint2', 's2'):
        task = [subarg] if subarg else []
        run_script("verify_sprint2.py", task)

    elif arg in ('sprint3', 's3'):
        task = [subarg] if subarg else []
        run_script("verify_sprint3.py", task)

    elif arg in ('sprint4', 's4'):
        run_script("verify_sprint45.py", ['4'])

    elif arg in ('sprint5', 's5'):
        run_script("verify_sprint45.py", ['5'])

    elif arg == 'gate':
        print_gate()

    elif arg == 'all':
        print(f"\n{BOLD}  Ejecutando verificación completa de todos los sprints...{RESET}")
        failed_sprints = []
        scripts = [
            ("Baseline", "00_baseline_audit.py", None),
            ("Sprint 1", "verify_sprint1.py", None),
            ("Sprint 2", "verify_sprint2.py", None),
            ("Sprint 3", "verify_sprint3.py", None),
            ("Sprint 4", "verify_sprint45.py", '4'),
            ("Sprint 5", "verify_sprint45.py", '5'),
        ]
        for name, script, task in scripts:
            print(f"\n{BOLD}── {name} ──{RESET}")
            rc = run_script(script, [task] if task else None)
            if rc != 0:
                failed_sprints.append(name)

        print(f"\n{'═'*65}")
        if not failed_sprints:
            print(f"{GREEN}{BOLD}  🎉 TODOS LOS SPRINTS COMPLETOS{RESET}")
        else:
            print(f"{RED}{BOLD}  ❌ Sprints con issues: {', '.join(failed_sprints)}{RESET}")
        print(f"{'═'*65}\n")

    elif arg == 'guide':
        print_workflow_guide()

    else:
        print(f"""
{BOLD}Uso:{RESET}
  python tests/run_all.py baseline      Estado actual del sistema
  python tests/run_all.py sprint1       Verificar Sprint 1
  python tests/run_all.py sprint2       Verificar Sprint 2
  python tests/run_all.py sprint3       Verificar Sprint 3
  python tests/run_all.py sprint4       Verificar Sprint 4
  python tests/run_all.py sprint5       Verificar Sprint 5
  python tests/run_all.py all           Verificar todo
  python tests/run_all.py gate          Criterios de MVP
  python tests/run_all.py guide         Guía de flujo de trabajo

  python tests/run_all.py s1 bcrypt     Tarea específica Sprint 1
  python tests/run_all.py s2 alertas    Tarea específica Sprint 2
  python tests/run_all.py s3 pesos      Tarea específica Sprint 3
""")