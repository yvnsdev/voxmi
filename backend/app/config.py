"""
Configuración centralizada de la aplicación VoxMi
"""

import os
# from dotenv import load_dotenv

# load_dotenv()


class Settings:
    """Configuración de la aplicación."""
    
    # Base de datos
    DB_PATH: str = os.getenv("VOXMI_DB_PATH", "voxmi.db")
    DATABASE_URL: str = os.getenv("VOXMI_DB_PATH", "voxmi.db")
    
    SUPABASE_URL: str = os.getenv("SUPABASE_URL", "").rstrip("/")
    SUPABASE_PUBLISHABLE_KEY: str = os.getenv("SUPABASE_PUBLISHABLE_KEY", "")

    # JWT
    JWT_SECRET_KEY: str = os.getenv("JWT_SECRET_KEY", "voxmi-secret-key-change-in-production")
    JWT_ALGORITHM: str = "HS256"
    JWT_ACCESS_TOKEN_EXPIRE_HOURS: int = 8
    JWT_REFRESH_TOKEN_EXPIRE_DAYS: int = 7
    
    # API
    API_VERSION: str = "v1"
    API_TITLE: str = "VoxMi ABM API"
    API_DESCRIPTION: str = "API para el sistema de monitoreo continuo de riesgos psicosociales"
    
    # CORS
    CORS_ORIGINS: list = ["*"]
    
    # Micropulsos
    BASE_URL: str = os.getenv("VOXMI_BASE_URL", "http://localhost:8000")
    EMAIL_FROM: str = os.getenv("VOXMI_EMAIL_FROM", "micropulsos@voxmi.com")
    
    # Envío de correos (opcional)
    SMTP_HOST: str = os.getenv("SMTP_HOST", "")
    SMTP_PORT: int = int(os.getenv("SMTP_PORT", "587"))
    SMTP_USER: str = os.getenv("SMTP_USER", "")
    SMTP_PASSWORD: str = os.getenv("SMTP_PASSWORD", "")


settings = Settings()

# Validación después de crear la instancia (comentada para desarrollo)
# if settings.JWT_SECRET_KEY == "voxmi-secret-key-change-in-production":
#     raise ValueError("JWT_SECRET_KEY debe configurarse como variable de entorno")


# =====================================================
# B5.2 — Validación JWT en producción
# =====================================================

import os

ENVIRONMENT = os.getenv("ENVIRONMENT", "development")

if ENVIRONMENT == "production" and not settings.SUPABASE_URL:
    if settings.JWT_SECRET_KEY == "voxmi-secret-key-change-in-production":
        raise ValueError(
            "JWT_SECRET_KEY debe configurarse como variable de entorno segura. "
            "Genere una clave con: openssl rand -hex 32"
        )