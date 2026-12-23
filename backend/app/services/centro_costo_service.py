# backend/app/services/centro_costo_service.py

import uuid
from typing import List, Optional
from app.core.db import get_connection

class CentroCostoService:
    
    @staticmethod
    def listar(organizacion_id: str, page: int = 1, size: int = 50) -> dict:
        """Lista centros de costo de una organización con paginación."""
        conn = get_connection()
        cursor = conn.cursor()
        
        offset = (page - 1) * size
        
        cursor.execute("""
            SELECT id, organizacion_id, nombre, perfil_puesto, carga_base, dotacion, created_at, updated_at
            FROM centro_costo
            WHERE organizacion_id = ?
            ORDER BY nombre
            LIMIT ? OFFSET ?
        """, (organizacion_id, size, offset))
        
        centros = []
        for row in cursor.fetchall():
            centros.append({
                "id": row[0],
                "organizacion_id": row[1],
                "nombre": row[2],
                "perfil_puesto": row[3],
                "carga_base": row[4],
                "dotacion": row[5],
                "created_at": row[6],
                "updated_at": row[7]
            })
        
        cursor.execute("SELECT COUNT(*) FROM centro_costo WHERE organizacion_id = ?", (organizacion_id,))
        total = cursor.fetchone()[0]
        
        conn.close()
        
        return {
            "items": centros,
            "total": total,
            "page": page,
            "size": size
        }
    
    @staticmethod
    def obtener(id: str) -> Optional[dict]:
        """Obtiene un centro de costo por ID."""
        conn = get_connection()
        cursor = conn.cursor()
        
        cursor.execute("""
            SELECT id, organizacion_id, nombre, perfil_puesto, carga_base, dotacion, created_at, updated_at
            FROM centro_costo
            WHERE id = ?
        """, (id,))
        
        row = cursor.fetchone()
        conn.close()
        
        if not row:
            return None
        
        return {
            "id": row[0],
            "organizacion_id": row[1],
            "nombre": row[2],
            "perfil_puesto": row[3],
            "carga_base": row[4],
            "dotacion": row[5],
            "created_at": row[6],
            "updated_at": row[7]
        }
    
    @staticmethod
    def crear(organizacion_id: str, nombre: str, perfil_puesto: str = "oficina", carga_base: float = 0.5, dotacion: int = 0) -> dict:
        """Crea un nuevo centro de costo."""
        conn = get_connection()
        cursor = conn.cursor()
        
        centro_id = str(uuid.uuid4())
        codigo = nombre[:3].upper().replace(" ", "")
        from datetime import datetime
        ahora = datetime.now().isoformat()
        
        cursor.execute("""
            INSERT INTO centro_costo (id, organizacion_id, codigo, nombre, perfil_puesto, carga_base, dotacion, created_at, updated_at)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
        """, (centro_id, organizacion_id, codigo, nombre, perfil_puesto, carga_base, dotacion, ahora, ahora))
        
        conn.commit()
        conn.close()
        
        return CentroCostoService.obtener(centro_id)
    
    @staticmethod
    def actualizar(id: str, datos: dict) -> Optional[dict]:
        """Actualiza un centro de costo."""
        conn = get_connection()
        cursor = conn.cursor()
        
        from datetime import datetime
        ahora = datetime.now().isoformat()
        
        updates = []
        params = []
        
        if "nombre" in datos:
            updates.append("nombre = ?")
            params.append(datos["nombre"])
        if "perfil_puesto" in datos:
            updates.append("perfil_puesto = ?")
            params.append(datos["perfil_puesto"])
        if "carga_base" in datos:
            updates.append("carga_base = ?")
            params.append(datos["carga_base"])
        if "dotacion" in datos:
            updates.append("dotacion = ?")
            params.append(datos["dotacion"])
        
        if not updates:
            conn.close()
            return CentroCostoService.obtener(id)
        
        updates.append("updated_at = ?")
        params.append(ahora)
        params.append(id)
        
        cursor.execute(f"UPDATE centro_costo SET {', '.join(updates)} WHERE id = ?", params)
        conn.commit()
        conn.close()
        
        return CentroCostoService.obtener(id)
    
    @staticmethod
    def eliminar(id: str) -> bool:
        """Elimina un centro de costo."""
        conn = get_connection()
        cursor = conn.cursor()
        
        # Verificar si tiene trabajadores asociados
        cursor.execute("SELECT COUNT(*) FROM trabajador WHERE centro_costo_id = ?", (id,))
        count = cursor.fetchone()[0]
        if count > 0:
            conn.close()
            return False
        
        cursor.execute("DELETE FROM centro_costo WHERE id = ?", (id,))
        affected = cursor.rowcount
        conn.commit()
        conn.close()
        
        return affected > 0