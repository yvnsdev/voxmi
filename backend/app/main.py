"""
Aplicación principal FastAPI para VoxMi
"""

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from fastapi.responses import FileResponse
import uvicorn
import os
import logging
from datetime import datetime
from apscheduler.schedulers.background import BackgroundScheduler
from apscheduler.triggers.cron import CronTrigger
import atexit

from app.config import settings
from app.api.routes import diagnostico
from app.api.routes import auth, organizaciones, ceal_sm, simulacion, micropulsos, gestion, alertas, reportes
from app.api.routes import feedback
from app.api.routes import trabajadores
from app.api.routes import centros_costo
from app.api.routes import icd_routes
from app.api.routes import plan_mejoramiento
from app.api.routes import mutual

from app.core.abm.swarm.stream.websocket_server import router as swarm_router

# ================================================================
# CONFIGURAR LOGGER
# ================================================================
logger = logging.getLogger(__name__)
logging.basicConfig(level=logging.INFO)

# ================================================================
# INICIALIZACIÓN DEL ENGINE ABM AL ARRANCAR
# ================================================================
print("[SERVER] 🚀 Iniciando servidor VoxMi...")

try:
    from app.core.abm.mutual.base import get_global_engine
    print("[SERVER] ⏳ Inicializando motor ABM (esto toma ~10 segundos)...")
    get_global_engine()
    print("[SERVER] ✅ Motor ABM inicializado correctamente")
except Exception as e:
    print(f"[SERVER] ❌ Error inicializando motor ABM: {e}")
    print("[SERVER] ⚠️ El motor ABM se inicializará en la primera petición")

# ================================================================
# FASTAPI APP
# ================================================================

app = FastAPI(
    title=settings.API_TITLE,
    description=settings.API_DESCRIPTION,
    version=settings.API_VERSION,
    docs_url="/docs",
    redoc_url="/redoc"
)

# ================================================================
# CONFIGURAR CORS
# ================================================================

app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:3000", "http://localhost:5173", "*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


# ================================================================
# B4.3 — Proyección asíncrona post-CEAL
# ================================================================

def job_proyeccion_post_ceal(organizacion_id: str):
    """
    Job asíncrono: calcula proyección tras cargar CEAL-SM.
    Ejecuta dos simulaciones con tag diferenciado.
    """
    logger.info(f"Iniciando proyección post-CEAL para org {organizacion_id}")

    from app.core.abm.abm_service import ejecutar_simulacion
    from app.core.db import get_connection

    conn = get_connection()
    try:
        cursor = conn.cursor()
        cursor.execute("""
            SELECT id FROM calibracion WHERE organizacion_id = ?
            ORDER BY fecha_calibracion DESC LIMIT 1
        """, (organizacion_id,))
        if not cursor.fetchone():
            logger.warning(f"Sin calibración para {organizacion_id}. Proyección diferida.")
            return

        # Escenario 1: Sin intervención
        ejecutar_simulacion(
            organizacion_id=organizacion_id,
            meses=6,
            seed=42,
            tag="proyeccion_sin_intervencion",
            verbose=False
        )

        # Escenario 2: Con intervención estimada (mitigación conservadora 30%)
        ejecutar_simulacion(
            organizacion_id=organizacion_id,
            meses=6,
            seed=42,
            tag="proyeccion_con_intervencion",
            mitigacion_estimada=0.30,
            verbose=False
        )
        logger.info(f"Proyección completada para org {organizacion_id}")

    except Exception as e:
        logger.error(f"Error en proyección post-CEAL para {organizacion_id}: {e}")
    finally:
        conn.close()


# ================================================================
# Job de envío de micropulsos
# ================================================================

def job_envio_micropulsos():
    """Job diario para enviar micropulsos programados."""
    from app.core.abm.micropulso_service import programar_micropulsos, enviar_micropulsos
    from app.core.db import get_connection
    
    logger.info("Ejecutando job programado de micropulsos")
    conn = get_connection()
    
    try:
        # Obtener configuraciones activas para hoy
        dia_actual = datetime.now().day
        cursor = conn.execute("""
            SELECT id, organizacion_id
            FROM config_micropulso
            WHERE activo = 1 AND dia_envio = ?
        """, (dia_actual,))
        configs = cursor.fetchall()
        
        for config in configs:
            # Programar micropulsos para esta organización
            programar_micropulsos(config["organizacion_id"])
        
        # Enviar micropulsos pendientes
        enviar_micropulsos()
        
    except Exception as e:
        logger.error(f"Error en job_envio_micropulsos: {e}")
    finally:
        conn.close()


# ================================================================
# Configurar scheduler principal
# ================================================================

scheduler = BackgroundScheduler()

# Job de micropulsos (diario a las 07:00)
scheduler.add_job(
    job_envio_micropulsos,
    trigger=CronTrigger(hour=7, minute=0),
    id="envio_micropulsos",
    max_instances=1,
    replace_existing=True
)

scheduler.start()

# Al cerrar la app, apagar scheduler
atexit.register(lambda: scheduler.shutdown())


# ================================================================
# Registrar rutas
# ================================================================

app.include_router(auth.router)
app.include_router(organizaciones.router)
app.include_router(ceal_sm.router)
app.include_router(simulacion.router)
app.include_router(micropulsos.router)
app.include_router(gestion.router)
app.include_router(alertas.router)
app.include_router(reportes.router)
app.include_router(diagnostico.router)
app.include_router(feedback.router)
# Incluir WebSocket del swarm
app.include_router(swarm_router, prefix="/ws")
app.include_router(trabajadores.router)
app.include_router(centros_costo.router)
app.include_router(icd_routes.router, prefix="/api/v1")
app.include_router(plan_mejoramiento.router, prefix="/api")
app.include_router(mutual.router, prefix="/api")


# ================================================================
# Rutas básicas de la API
# ================================================================

@app.api_route("/", methods=["GET", "HEAD"])
async def root():
    index = os.path.join(os.path.dirname(__file__), "..", "static", "index.html")
    if os.path.isfile(index):
        return FileResponse(index)
    return {
        "message": "VoxMi ABM API",
        "version": settings.API_VERSION,
        "docs": "/docs",
        "engine_initialized": True
    }

@app.get("/health")
async def health():
    return {
        "status": "ok",
        "engine": "initialized"
    }


# ================================================================
# Frontend React SPA — debe ir AL FINAL (catch-all)
# Solo activo en contenedor Docker donde existe /app/static
# ================================================================
STATIC_DIR = os.path.join(os.path.dirname(__file__), "..", "static")

if os.path.isdir(STATIC_DIR):
    # Servir assets JS/CSS/imágenes directamente
    app.mount("/assets", StaticFiles(directory=os.path.join(STATIC_DIR, "assets")), name="assets")

    # Catch-all: cualquier ruta desconocida devuelve index.html (React Router)
    @app.get("/{full_path:path}", include_in_schema=False)
    async def serve_spa(full_path: str):
        index = os.path.join(STATIC_DIR, "index.html")
        if os.path.isfile(index):
            return FileResponse(index)
        return {"error": "Frontend no disponible"}


if __name__ == "__main__":
    uvicorn.run(
        "app.main:app",
        host="0.0.0.0",
        port=8000,
        reload=True
    )
