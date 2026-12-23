# backend/app/services/trabajador_service.py

import uuid
from typing import List, Optional
from app.core.db import get_connection

class TrabajadorService:
    
    @staticmethod
    def listar(organizacion_id: str, page: int = 1, size: int = 50) -> dict:
        """Lista trabajadores de una organización con paginación."""
        conn = get_connection()
        cursor = conn.cursor()
        
        offset = (page - 1) * size
        
        cursor.execute("""
            SELECT id, organizacion_id, centro_costo_id, email, activo, created_at, updated_at
            FROM trabajador
            WHERE organizacion_id = ?
            ORDER BY created_at DESC
            LIMIT ? OFFSET ?
        """, (organizacion_id, size, offset))
        
        trabajadores = []
        for row in cursor.fetchall():
            trabajadores.append({
                "id": row[0],
                "organizacion_id": row[1],
                "centro_costo_id": row[2],
                "email": row[3],
                "activo": bool(row[4]),
                "created_at": row[5],
                "updated_at": row[6]
            })
        
        cursor.execute("SELECT COUNT(*) FROM trabajador WHERE organizacion_id = ?", (organizacion_id,))
        total = cursor.fetchone()[0]
        
        conn.close()
        
        return {
            "items": trabajadores,
            "total": total,
            "page": page,
            "size": size
        }
    
    @staticmethod
    def obtener(id: str) -> Optional[dict]:
        """Obtiene un trabajador por ID."""
        conn = get_connection()
        cursor = conn.cursor()
        
        cursor.execute("""
            SELECT id, organizacion_id, centro_costo_id, email, activo, created_at, updated_at
            FROM trabajador
            WHERE id = ?
        """, (id,))
        
        row = cursor.fetchone()
        conn.close()
        
        if not row:
            return None
        
        return {
            "id": row[0],
            "organizacion_id": row[1],
            "centro_costo_id": row[2],
            "email": row[3],
            "activo": bool(row[4]),
            "created_at": row[5],
            "updated_at": row[6]
        }
    
    @staticmethod
    def crear(organizacion_id: str, centro_costo_id: str, email: str, activo: bool = True) -> dict:
        """Crea un nuevo trabajador."""
        conn = get_connection()
        cursor = conn.cursor()
        
        trabajador_id = str(uuid.uuid4())
        from datetime import datetime
        ahora = datetime.now().isoformat()
        
        cursor.execute("""
            INSERT INTO trabajador (id, organizacion_id, centro_costo_id, email, activo, created_at, updated_at)
            VALUES (?, ?, ?, ?, ?, ?, ?)
        """, (trabajador_id, organizacion_id, centro_costo_id, email, 1 if activo else 0, ahora, ahora))
        
        conn.commit()
        conn.close()
        
        return TrabajadorService.obtener(trabajador_id)
    
    @staticmethod
    def actualizar(id: str, datos: dict) -> Optional[dict]:
        """Actualiza un trabajador."""
        conn = get_connection()
        cursor = conn.cursor()
        
        from datetime import datetime
        ahora = datetime.now().isoformat()
        
        updates = []
        params = []
        
        if "centro_costo_id" in datos:
            updates.append("centro_costo_id = ?")
            params.append(datos["centro_costo_id"])
        if "email" in datos:
            updates.append("email = ?")
            params.append(datos["email"])
        if "activo" in datos:
            updates.append("activo = ?")
            params.append(1 if datos["activo"] else 0)
        
        if not updates:
            conn.close()
            return TrabajadorService.obtener(id)
        
        updates.append("updated_at = ?")
        params.append(ahora)
        params.append(id)
        
        cursor.execute(f"UPDATE trabajador SET {', '.join(updates)} WHERE id = ?", params)
        conn.commit()
        conn.close()
        
        return TrabajadorService.obtener(id)
    
    @staticmethod
    def eliminar(id: str) -> bool:
        """Elimina un trabajador."""
        conn = get_connection()
        cursor = conn.cursor()
        
        cursor.execute("DELETE FROM trabajador WHERE id = ?", (id,))
        affected = cursor.rowcount
        conn.commit()
        conn.close()
        
        return affected > 0