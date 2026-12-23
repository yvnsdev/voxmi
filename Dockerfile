# ============================================================
# Stage 1: Compilar el frontend React/Vite
# ============================================================
FROM node:22-alpine AS frontend-builder

WORKDIR /frontend

# Copiar dependencias primero (cache layer)
COPY frontend/package*.json ./
RUN npm ci --prefer-offline

# Copiar código fuente
COPY frontend/ ./

# Compilar apuntando al mismo origen (FastAPI sirve todo desde :8000)
# WebSocket swarm también usa :8000 bajo /ws/
ENV VITE_API_URL=""
RUN npm run build

# ============================================================
# Stage 2: Backend Python + estáticos compilados
# ============================================================
FROM python:3.11-slim

WORKDIR /app

# Instalar dependencias de sistema
RUN apt-get update && apt-get install -y \
    curl libgomp1 \
    && rm -rf /var/lib/apt/lists/*

# Copiar requirements
COPY backend/requirements.txt .

# Instalar dependencias Python
# Nota: numpy/pandas/scipy/scikit-learn/xgboost/shap + granian suman ~750-950 MB en imagen final
# granian ya viene en requirements.txt — no se necesita gunicorn
RUN pip install --no-cache-dir -r requirements.txt

# Copiar código backend
COPY backend/app ./app
COPY backend/init_db.py .
COPY backend/bootstrap_admin.py .
COPY backend/init_demo_data.py .
COPY backend/entrypoint.sh .

# Copiar frontend compilado desde Stage 1
COPY --from=frontend-builder /frontend/dist ./static

# Crear directorio de datos y permisos del entrypoint
RUN mkdir -p /app/data && chmod +x /app/entrypoint.sh

# Crear usuario no-root
RUN useradd -m -u 1000 voxmi && chown -R voxmi:voxmi /app
USER voxmi

# Puerto único: FastAPI sirve REST + WebSocket swarm (/ws/) + frontend estático
# Granian maneja HTTP/1.1, HTTP/2 y WebSocket en el mismo puerto
EXPOSE 8000

# Health check
HEALTHCHECK --interval=30s --timeout=10s --start-period=90s --retries=3 \
    CMD curl -f "http://localhost:${PORT:-8000}/health" || exit 1

# Entrypoint: inicializa BD + datos demo + arranca gunicorn con soporte async (WebSocket)
ENTRYPOINT ["/app/entrypoint.sh"]
