# 🚀 VoxMi — Levantar con Docker (Demo-prod-swarn)

## Requisitos

| Herramienta | Versión mínima | Instalación |
|---|---|---|
| Docker | 24+ | https://docs.docker.com/get-docker/ |
| Docker Compose | v2 (incluido en Docker Desktop) | — |
| VSCode | 1.85+ | https://code.visualstudio.com/ |
| Extensión Remote - Containers | última | ID: `ms-vscode-remote.remote-containers` |

---

## Levantar en 3 pasos

```bash
# 1. Clonar y posicionarse en la rama correcta
git clone https://github.com/voxmitech-max/mvp.git
cd mvp
git checkout Demo-prod-swarn

# 2. Configurar variables de entorno
cp .env.example .env
# Edita .env con tu JWT_SECRET_KEY en producción

# 3. Construir y levantar
docker compose up --build
```

La app estará disponible en **http://localhost:8000**

- Frontend React: `http://localhost:8000`
- API REST: `http://localhost:8000/api/v1/`
- WebSocket Swarm: `ws://localhost:8000/ws/`
- Health check: `http://localhost:8000/health`

---

## Dimensionamiento del contenedor

| Componente | Tamaño aprox. |
|---|---|
| Imagen base Python 3.11-slim | ~120 MB |
| Stack ML (numpy, pandas, scipy, sklearn, xgboost, shap) | ~600 MB |
| FastAPI + uvicorn + gunicorn | ~30 MB |
| Frontend compilado | ~15 MB |
| Código de la aplicación | ~10 MB |
| **Imagen final (Docker image)** | **~750–900 MB** |
| RAM en ejecución (1 worker) | ~300–500 MB |

> **Recomendación para el servidor productivo:**
> - RAM mínima: 1 GB libre para el contenedor
> - CPU: 1 vCPU es suficiente para demo (los 4 workers del engine de simulación son threads internos)
> - Disco: 2 GB libres para imagen + datos

---

## Detener y limpiar

```bash
# Detener sin borrar datos
docker compose down

# Detener Y borrar volumen de BD (reset completo)
docker compose down -v
```

---

## Extensiones VSCode recomendadas

Al abrir el proyecto, VSCode sugerirá instalar automáticamente las extensiones de `.vscode/extensions.json`.

| Extensión | Para qué sirve |
|---|---|
| Docker | Ver contenedores, imágenes, logs desde VSCode |
| Remote - Containers | Abrir el proyecto directo dentro del contenedor |
| Python + Pylance | Autocompletado e IntelliSense para el backend |
| ESLint + Prettier | Linting y formato automático del frontend |
| Tailwind CSS IntelliSense | Autocompletado de clases Tailwind |
| GitLens + Git Graph | Historial visual de ramas y commits |
| REST Client | Probar endpoints API sin salir de VSCode |

---

## Mover a servidor productivo

```bash
# En el servidor (con Docker instalado):
git clone https://github.com/voxmitech-max/mvp.git
cd mvp
git checkout Demo-prod-swarn
cp .env.example .env
# Editar .env: JWT_SECRET_KEY con valor seguro, SERVER_IPV4 con IP del servidor
nano .env

docker compose up -d --build
# La app correrá en background. Ver logs con:
docker compose logs -f
```

---

## Migración Gunicorn → Granian (para colaboradores en otras ramas)

Si tu rama aún usa **Gunicorn + UvicornWorker**, aquí están los pasos exactos para migrar a **Granian**.
Esta migración aplica a cualquier rama que use FastAPI o Django con ASGI.

### ¿Por qué migrar?

| | Gunicorn + UvicornWorker | Granian |
|---|---|---|
| Arquitectura | Gunicorn (WSGI) → delega en subprocess Uvicorn | ASGI nativo en Rust |
| WebSocket | Funciona pero con overhead | Nativo, soporte HTTP/2 incluido |
| Workers | Múltiples procesos (problema con estado compartido) | 1 worker en Docker, escala en orquestador |
| Dependencias | `gunicorn` + `uvicorn[standard]` | Solo `granian` |
| Rendimiento | Línea base | ~30-40% mejor throughput en benchmarks |

### Paso 1 — `requirements.txt`

```diff
-uvicorn[standard]==0.30.0
+uvicorn[standard]==0.30.0   # mantener para dev local (uvicorn --reload)
+granian==2.7.4
```

> Conserva `uvicorn` para el modo de desarrollo local (`python -m uvicorn app.main:app --reload`).
> En el contenedor Docker, granian toma el control.

### Paso 2 — `backend/entrypoint.sh`

```diff
-exec gunicorn app.main:app \
-    --workers 4 \
-    --worker-class uvicorn.workers.UvicornWorker \
-    --bind 0.0.0.0:8000 \
-    --timeout 120 \
-    --access-logfile - \
-    --error-logfile -
+exec granian \
+    --interface asgi \
+    --host 0.0.0.0 \
+    --port 8000 \
+    --workers 1 \
+    --http auto \
+    --ws \
+    --access-log \
+    --log-level info \
+    app.main:app
```

> **Nota sobre `--workers 1`**: Si tu app tiene estado compartido en memoria (como el swarm engine),
> usa 1 worker en Docker y escala horizontalmente con múltiples contenedores.
> Si tu app es stateless, puedes subir a `--workers 2` o más.

### Paso 3 — `Dockerfile`

```diff
-RUN pip install --no-cache-dir -r requirements.txt && \
-    pip install --no-cache-dir gunicorn
+# granian ya viene en requirements.txt
+RUN pip install --no-cache-dir -r requirements.txt
```

### Paso 4 — Verificar que el health check sigue funcionando

Granian arranca más rápido que Gunicorn, por lo que puedes reducir el `start_period` del healthcheck
en `docker-compose.yml`:

```diff
-      start_period: 90s
+      start_period: 60s
```

### Verificación rápida local (sin Docker)

```bash
pip install granian==2.7.4
cd backend
granian --interface asgi --host 0.0.0.0 --port 8000 --ws app.main:app
# Abrir http://localhost:8000/health → debe responder {"status": "ok"}
```
