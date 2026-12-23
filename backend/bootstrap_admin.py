"""Create the initial OAL account once, using environment secrets."""
import os
from datetime import datetime, timezone
from passlib.hash import bcrypt
from app.core.db import get_connection


def main():
    email = os.environ.get("VOXMI_ADMIN_EMAIL", "").strip().lower()
    password = os.environ.get("VOXMI_ADMIN_PASSWORD", "")
    if not email or not password:
        return
    now = datetime.now(timezone.utc).isoformat()
    with get_connection() as conn:
        conn.execute("""
            INSERT INTO oal (id, nombre, rut, tipo, created_at)
            VALUES (?, ?, ?, ?, ?) ON CONFLICT (id) DO NOTHING
        """, ("voxmi-oal", "VoxMi", "VOXMI-DEMO", "mutual", now))
        conn.execute("""
            INSERT INTO usuario (id, email, nombre, password_hash, rol_id, oal_id, activo, created_at, updated_at)
            VALUES (?, ?, ?, ?, ?, ?, 1, ?, ?) ON CONFLICT (email) DO NOTHING
        """, ("voxmi-admin", email, "Administrador VoxMi", bcrypt.hash(password), "rol_oal", "voxmi-oal", now, now))


if __name__ == "__main__":
    main()
