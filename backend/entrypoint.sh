#!/bin/sh
# entrypoint.sh — Arranque del contenedor VoxMi Demo-prod-swarn
# Inicializa BD + datos demo + arranca gunicorn con soporte WebSocket (UvicornWorker)
set -e

DB_PATH="${VOXMI_DB_PATH:-/app/data/voxmi.db}"
DEMO_SEED_FLAG="/app/data/.demo_seeded"

echo "========================================"
echo " VoxMi — Demo-prod-swarn"
echo " Swarm ABM + WebSocket + Frontend"
echo " BD: $DB_PATH"
echo "========================================"

# 1. Crear estructura de la BD si no existe
if [ -n "${DATABASE_URL:-}" ]; then
    echo "Using Supabase PostgreSQL schema"
    if [ -z "${SUPABASE_URL:-}" ]; then python bootstrap_admin.py; fi
else
if [ ! -f "$DB_PATH" ]; then
    echo "[1/3] Creando esquema de BD..."
    python init_db.py
else
    echo "[1/3] BD existente detectada — omitiendo creación de esquema."
fi

# 2. Sembrar datos demo si nunca se hizo (evita re-ejecutar en reinicios)
if [ ! -f "$DEMO_SEED_FLAG" ]; then
    echo "[2/3] Sembrando datos demo (primera vez)..."
    python init_demo_data.py && touch "$DEMO_SEED_FLAG"
    echo "      Datos demo cargados correctamente."
else
    echo "[2/3] Datos demo ya presentes — omitiendo siembra."
fi

fi

# 3. Arrancar servidor
# Granian: servidor ASGI nativo en Rust
# - workers=1: swarm engine usa singleton con estado compartido (ver DOCKER_QUICKSTART.md)
# - interface=asgi: FastAPI es ASGI nativo
# - ws=true: habilita WebSocket para /ws/ (swarm stream)
# - http=auto: negocia HTTP/1.1 y HTTP/2 automáticamente
# - access-log: equivalente al access-logfile de gunicorn
echo "[3/3] Iniciando Granian (ASGI/Rust, WebSocket habilitado)..."
exec granian \
    --interface asgi \
    --host 0.0.0.0 \
    --port "${PORT:-8000}" \
    --workers 1 \
    --http auto \
    --ws \
    --access-log \
    --log-level info \
    app.main:app
