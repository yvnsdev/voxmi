@"
# ESTRATEGIA DE DESPLIEGUE - VoxMi
## CI/CD, Infraestructura, Monitoreo y Seguridad

**Versión:** 1.0  
**Fecha:** Junio 2026  
**Estado:** ⚠️ En diseño - Complementa DOCKER_QUICKSTART.md

---

## 1. Visión General

### 1.1 Documentos Relacionados

| Documento | Propósito |
|-----------|-----------|
| `DOCKER_QUICKSTART.md` | Guía rápida para levantar con Docker |
| `ESTRATEGIA_DESPLIEGUE.md` (este) | Estrategia completa: CI/CD, monitoreo, seguridad |
| `API_REFERENCE.md` | Endpoints a monitorear |

### 1.2 Arquitectura Objetivo por Fase
┌─────────────────────────────────────────────────────────────────────────────┐
│ FASE 1: MVP (Actual) │
│ ┌─────────────┐ ┌─────────────┐ ┌─────────────┐ │
│ │ Docker │ │ Nginx │ │ SQLite │ │
│ │ Container │──│ (Proxy) │ │ (Archivo) │ │
│ └─────────────┘ └─────────────┘ └─────────────┘ │
├─────────────────────────────────────────────────────────────────────────────┤
│ FASE 2: Producción Básica (3-6 meses) │
│ ┌─────────────┐ ┌─────────────┐ ┌─────────────┐ ┌─────────────┐ │
│ │ Docker │ │ Nginx │ │ PostgreSQL │ │ Redis │ │
│ │ (Backend) │──│ (SSL) │ │ │ │ (Cache) │ │
│ └─────────────┘ └─────────────┘ └─────────────┘ └─────────────┘ │
├─────────────────────────────────────────────────────────────────────────────┤
│ FASE 3: Escala (6-12 meses) │
│ ┌─────────────┐ ┌─────────────┐ ┌─────────────┐ ┌─────────────┐ │
│ │ Kubernetes │ │ Prometheus │ │ Grafana │ │ ELK │ │
│ │ (k8s) │ │ (Métricas) │ │ (Dashboards)│ │ (Logs) │ │
│ └─────────────┘ └─────────────┘ └─────────────┘ └─────────────┘ │
└─────────────────────────────────────────────────────────────────────────────┘

text

---

## 2. CI/CD Pipeline

### 2.1 Flujo de Trabajo

```yaml
# .github/workflows/deploy.yml
name: Deploy VoxMi

on:
  push:
    branches: [main, Demo-prod-swarn]
  pull_request:
    branches: [main]

jobs:
  test:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v3
      - name: Setup Python
        uses: actions/setup-python@v4
        with:
          python-version: '3.12'
      - name: Run tests
        run: |
          cd backend
          pip install -r requirements.txt
          pytest --cov=app

  build:
    needs: test
    runs-on: ubuntu-latest
    if: github.ref == 'refs/heads/main'
    steps:
      - uses: actions/checkout@v3
      - name: Build Docker images
        run: |
          docker build -t voxmi/backend:latest ./backend
          docker build -t voxmi/frontend:latest ./frontend

  deploy:
    needs: build
    runs-on: ubuntu-latest
    if: github.ref == 'refs/heads/main'
    steps:
      - name: Deploy to server
        uses: appleboy/ssh-action@v0.1.5
        with:
          host: ${{ secrets.SERVER_HOST }}
          username: ${{ secrets.SERVER_USER }}
          key: ${{ secrets.SSH_KEY }}
          script: |
            cd /opt/voxmi
            docker compose pull
            docker compose up -d
2.2 Estrategia de Ramas
Rama	Propósito	Protección
main	Producción estable	Requiere PR + tests
frontend-dev	Frontend estable	Requiere PR
Demo-prod-swarn	Demo en producción	Libre
sprint/*	Desarrollo activo	Libre
3. Configuración por Entorno
3.1 Variables de Entorno
bash
# .env.production
DATABASE_URL=postgresql://user:pass@db:5432/voxmi
SECRET_KEY=${VOXMI_SECRET_KEY}
JWT_SECRET=${VOXMI_JWT_SECRET}
ACCESS_TOKEN_EXPIRE_MINUTES=480
LOG_LEVEL=WARNING
CORS_ORIGINS=["https://app.voxmi.cl"]
RATE_LIMIT_REQUESTS=100
RATE_LIMIT_PERIOD=60
3.2 Entornos
Entorno	URL	DB	Log Level	Características
Desarrollo	localhost:3000	SQLite	DEBUG	Todas
Staging	staging.voxmi.cl	PostgreSQL	INFO	Validación
Producción	app.voxmi.cl	PostgreSQL	WARNING	Estable + monitoreo
4. Monitoreo y Observabilidad
4.1 Health Checks
python
# backend/app/api/routes/health.py
@router.get("/health")
async def liveness():
    """Liveness probe - K8s/Docker"""
    return {"status": "alive", "timestamp": datetime.now().isoformat()}

@router.get("/ready")
async def readiness(db: Session = Depends(get_db)):
    """Readiness probe - verifica dependencias"""
    try:
        db.execute("SELECT 1")
        return {"status": "ready"}
    except:
        raise HTTPException(503, "Database unavailable")
4.2 Logging Estructurado
python
# backend/app/core/logging.py
import logging
import json
from datetime import datetime

class JSONFormatter(logging.Formatter):
    def format(self, record):
        return json.dumps({
            "timestamp": datetime.now().isoformat(),
            "level": record.levelname,
            "message": record.getMessage(),
            "module": record.module,
            "correlation_id": getattr(record, 'correlation_id', None)
        })

# Configuración
logger = logging.getLogger("voxmi")
handler = logging.FileHandler("logs/voxmi.log")
handler.setFormatter(JSONFormatter())
logger.addHandler(handler)
4.3 Métricas Clave
Métrica	Descripción	Umbral Alerta
api_latency_p95	Latencia P95 de API	> 2s por 5 min
error_rate_5min	Tasa de error 5 minutos	> 5%
websocket_connections	Conexiones activas	> 200
db_connection_pool	Pool de conexiones DB	< 10% disponible
simulation_duration	Duración simulación	> 30 min
4.4 Dashboard Sugerido (Grafana)
Panel	Métricas	Actualización
API Health	Latencia, errores, requests	10s
Simulaciones	Activas, duración, éxito	30s
WebSocket	Conexiones, mensajes/seg	10s
Base Datos	Queries, pool, tamaño	1min
5. Seguridad
5.1 Checklist (MVP → Producción)
Aspecto	MVP	Producción	Acción
Autenticación JWT	✅	✅	-
CORS configurado	✅	✅	-
Rate limiting	❌	✅	Agregar middleware
HTTPS	❌	✅	Certificado SSL
Headers seguridad	❌	✅	HSTS, CSP, X-Frame
Secrets	⚠️ .env	✅	Vault / Secrets Manager
SQL Injection	✅	✅	-
Input validation	⚠️	✅	Completar
5.2 Middleware de Seguridad
python
# backend/app/middleware/security.py
from fastapi.middleware.trustedhost import TrustedHostMiddleware
from slowapi import Limiter, _rate_limit_exceeded_handler
from slowapi.util import get_remote_address

limiter = Limiter(key_func=get_remote_address)

@app.middleware("http")
async def add_security_headers(request: Request, call_next):
    response = await call_next(request)
    response.headers["X-Content-Type-Options"] = "nosniff"
    response.headers["X-Frame-Options"] = "DENY"
    response.headers["X-XSS-Protection"] = "1; mode=block"
    response.headers["Strict-Transport-Security"] = "max-age=31536000"
    return response

@router.get("/api/endpoint")
@limiter.limit("100/minute")
async def endpoint(request: Request):
    pass
6. Respaldo y Recuperación
6.1 Estrategia de Backups
Componente	Frecuencia	Retención	Método
PostgreSQL	Diaria	30 días	pg_dump
SQLite	Diaria	30 días	Copia de archivo
Configuraciones	Por cambio	Indefinido	Git
Logs	Semanal	90 días	Rotación
6.2 Script de Backup (PostgreSQL)
bash
#!/bin/bash
# backup.sh
BACKUP_DIR="/backups/voxmi"
DATE=$(date +%Y%m%d_%H%M%S)

# Backup DB
pg_dump -U voxmi_user voxmi_db > $BACKUP_DIR/voxmi_$DATE.sql

# Comprimir
gzip $BACKUP_DIR/voxmi_$DATE.sql

# Limpiar backups antiguos (>30 días)
find $BACKUP_DIR -name "*.sql.gz" -mtime +30 -delete
6.3 Recuperación ante Desastres
Escenario	RTO	RPO	Procedimiento
Caída servidor	4h	1h	Restaurar backup + última copia
Corrupción DB	2h	1h	Restaurar último backup válido
Error despliegue	30min	0	Rollback versión anterior
7. Escalado
7.1 Estrategia de Escalado
Componente	Horizontal	Vertical	Cuando
Backend	✅ Múltiples réplicas	✅ Más recursos	> 1000 req/s
Base Datos	✅ Read replicas	✅ Más RAM/CPU	> 500 conexiones
WebSocket	⚠️ Stateful	✅ Más recursos	> 200 conexiones
Frontend	✅ CDN	-	> 10000 usuarios
7.2 Límites Recomendados
Recurso	MVP	Producción	Escala
CPU	1 core	2 cores	4+ cores
RAM	2 GB	4 GB	8+ GB
Disco	10 GB	50 GB	200+ GB
Conexiones DB	10	50	200+
8. Monitoreo de Costos (Referencial)
Recurso	MVP	Producción Básica	Escala
Servidor	$20-40/mes	$60-100/mes	$200-500/mes
Base Datos	$0 (SQLite)	$30-50/mes	$100-300/mes
CDN	$0	$20-50/mes	$50-200/mes
Monitoreo	$0	$10-20/mes	$50-100/mes
Total	$20-40/mes	$120-220/mes	$400-1100/mes
9. Lista de Verificación para Producción
Antes del despliegue
Autenticación JWT implementada

CORS configurado

Rate limiting activo

HTTPS configurado

Headers de seguridad aplicados

Secrets en variables de entorno

Logs estructurados

Health checks implementados

Backups configurados

Documentación actualizada

Post-despliegue
Health check responde 200

Endpoints críticos funcionan

WebSocket conecta

Logs se generan correctamente

Métricas básicas accesibles

Flujo login/registro probado

10. Referencias
DOCKER_QUICKSTART.md - Guía rápida de Docker

API_REFERENCE.md - Endpoints a monitorear

MODELO_DATOS_ERD.md - Estructura de base de datos

FEEDBACK_LOOP_ML.md - Monitoreo de drift del modelo

Fin del documento
"@ | Out-File -FilePath "C:\Users\Usuario.vscode\mvp\docs\technical\ESTRATEGIA_DESPLIEGUE.md" -Encoding utf8