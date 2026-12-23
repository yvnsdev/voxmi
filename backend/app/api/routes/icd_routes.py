# backend/app/api/routes/icd_routes.py

from fastapi import APIRouter, Depends, HTTPException
from app.api.dependencies import get_db, get_current_user, success_response, error_response
import sqlite3
import json
import uuid
from datetime import datetime

router = APIRouter(prefix="/icd", tags=["ICD"])

# Benchmark nacional (% p85 por dimensión) - CORREGIDO para dimensiones invertidas
BENCHMARK_NACIONAL = {
    'CT': 59.8, 'EM': 57.6, 'DP': 33.8, 'RC': 9.0,    # RC corregido: 91% -> 9%
    'CR': 53.8, 'QL': 28.8, 'CM': 38.0, 'IT': 56.6,    # QL corregido: 71.2% -> 28.8%
    'TV': 71.0, 'CJ': 27.4, 'VU': 68.2, 'VA': 33.0      # CJ corregido: 72.6% -> 27.4%
}

UMBRAL_CRITICO = 1.5
UMBRAL_MODERADO = 1.3
P90_VA_NACIONAL = 43.0


@router.post("/calcular/{aplicacion_id}")
async def calcular_icd(
    aplicacion_id: str,
    db: sqlite3.Connection = Depends(get_db),
    current_user: dict = Depends(get_current_user)
):
    """Calcula el ICD para una aplicación CEAL-SM específica"""
    cursor = db.cursor()
    
    # Obtener organización
    cursor.execute('SELECT organizacion_id FROM ceal_sm_aplicacion WHERE id = ?', (aplicacion_id,))
    row = cursor.fetchone()
    if not row:
        return error_response("NOT_FOUND", "Aplicación no encontrada")
    
    org_id = row[0]
    
    # Obtener unidades
    cursor.execute('SELECT id, nombre_unidad, dimensiones_json FROM ceal_sm_unidad_normativo WHERE aplicacion_id = ?', (aplicacion_id,))
    unidades = cursor.fetchall()
    
    if not unidades:
        return error_response("NOT_FOUND", "No hay unidades para esta aplicación")
    
    # Calcular pct_organizacion por dimensión (promedio de todas las unidades)
    dims_org = {}
    for unidad_id, nombre, dim_json in unidades:
        try:
            dims = json.loads(dim_json)
        except:
            continue
        for dimension, datos in dims.items():
            if isinstance(datos, dict):
                pct = datos.get('pct_alto', 0)
            else:
                pct = datos if isinstance(datos, (int, float)) else 0
            if dimension not in dims_org:
                dims_org[dimension] = []
            dims_org[dimension].append(pct)
    
    pct_org = {dim: sum(vals)/len(vals) for dim, vals in dims_org.items()}
    
    # Limpiar resultados anteriores
    cursor.execute('DELETE FROM icd_resultados WHERE aplicacion_id = ?', (aplicacion_id,))
    cursor.execute('DELETE FROM icd_alertas WHERE organizacion_id = ?', (org_id,))
    
    resultados = []
    alertas = []
    
    for unidad_id, nombre, dim_json in unidades:
        try:
            dims = json.loads(dim_json)
        except:
            continue
        
        for dimension, datos in dims.items():
            if isinstance(datos, dict):
                pct_unidad = datos.get('pct_alto', 0)
            else:
                pct_unidad = datos if isinstance(datos, (int, float)) else 0
            
            # Usar pct_organizacion como denominador (ICD correcto)
            pct_organizacion = pct_org.get(dimension, 1.0)
            pct_nacional = BENCHMARK_NACIONAL.get(dimension, 1)
            
            if pct_organizacion > 0:
                icd = pct_unidad / pct_organizacion
            else:
                icd = 1.0
            
            if icd > UMBRAL_MODERADO:
                clasif = 'CRITICA' if icd > UMBRAL_CRITICO else 'MODERADA'
            else:
                clasif = 'NORMAL'
            
            result_id = str(uuid.uuid4())
            cursor.execute('''
                INSERT INTO icd_resultados (id, organizacion_id, aplicacion_id, unidad_id, dimension, 
                pct_unidad, pct_nacional, pct_organizacion, icd_base, clasificacion, fecha_calculo)
                VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            ''', (result_id, org_id, aplicacion_id, unidad_id, dimension, 
                  pct_unidad, pct_nacional, pct_organizacion, icd, clasif, datetime.now().isoformat()))
            
            resultados.append({
                'unidad': nombre, 
                'dimension': dimension, 
                'icd': round(icd, 2), 
                'clasificacion': clasif
            })
            
            # Alerta por concentración crítica
            if icd > UMBRAL_CRITICO:
                alerta_id = str(uuid.uuid4())
                cursor.execute('''
                    INSERT INTO icd_alertas (id, organizacion_id, unidad_id, dimension, tipo_alerta, 
                    icd_valor, umbral, fecha_deteccion, estado)
                    VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
                ''', (alerta_id, org_id, unidad_id, dimension, 'CONCENTRACION_CRITICA', 
                      icd, UMBRAL_CRITICO, datetime.now().isoformat(), 'activa'))
                alertas.append({'unidad': nombre, 'dimension': dimension, 'icd': round(icd, 2)})
            
            # Doble gatillo para Ley Karin (VA)
            if dimension == 'VA' and (icd > UMBRAL_CRITICO or pct_unidad > P90_VA_NACIONAL):
                alerta_id = str(uuid.uuid4())
                cursor.execute('''
                    INSERT INTO icd_alertas (id, organizacion_id, unidad_id, dimension, tipo_alerta, 
                    icd_valor, umbral, fecha_deteccion, estado)
                    VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
                ''', (alerta_id, org_id, unidad_id, dimension, 'LEY_KARIN', 
                      icd, UMBRAL_CRITICO, datetime.now().isoformat(), 'activa'))
                alertas.append({'unidad': nombre, 'dimension': dimension, 'icd': round(icd, 2), 'tipo': 'LEY_KARIN'})
    
    db.commit()
    
    return success_response({
        'aplicacion_id': aplicacion_id,
        'organizacion_id': org_id,
        'total_resultados': len(resultados),
        'total_alertas': len(alertas),
        'alertas': alertas[:20]
    })


@router.get("/alertas/{organizacion_id}")
async def get_alertas(
    organizacion_id: str,
    db: sqlite3.Connection = Depends(get_db),
    current_user: dict = Depends(get_current_user)
):
    """Obtiene todas las alertas activas por organización"""
    cursor = db.cursor()
    cursor.execute('''
        SELECT a.id, a.unidad_id, a.dimension, a.icd_valor, a.tipo_alerta, a.fecha_deteccion, 
               c.nombre as unidad_nombre
        FROM icd_alertas a
        JOIN centro_costo c ON a.unidad_id = c.id
        WHERE a.organizacion_id = ? AND a.estado = 'activa'
        ORDER BY a.fecha_deteccion DESC
    ''', (organizacion_id,))
    
    alertas = []
    for row in cursor.fetchall():
        alertas.append({
            'id': row[0],
            'unidad_id': row[1],
            'unidad_nombre': row[6],
            'dimension': row[2],
            'icd_valor': row[3],
            'tipo_alerta': row[4],
            'fecha_deteccion': row[5]
        })
    
    return success_response({'alertas': alertas, 'total': len(alertas)})


@router.post("/alertas/resolver/{alerta_id}")
async def resolver_alerta(
    alerta_id: str,
    db: sqlite3.Connection = Depends(get_db),
    current_user: dict = Depends(get_current_user)
):
    """Marca una alerta como resuelta"""
    cursor = db.cursor()
    cursor.execute('UPDATE icd_alertas SET estado = "resuelta" WHERE id = ?', (alerta_id,))
    db.commit()
    
    return success_response({'message': 'Alerta resuelta'})


@router.get("/resumen/{organizacion_id}")
async def get_resumen_icd(
    organizacion_id: str,
    db: sqlite3.Connection = Depends(get_db),
    current_user: dict = Depends(get_current_user)
):
    """Obtiene resumen de ICD por organización"""
    cursor = db.cursor()
    
    # Verificar permisos
    if current_user['rol'] not in ['super_admin_oal', 'admin_empresa']:
        if current_user.get('organizacion_id') != organizacion_id:
            return error_response("FORBIDDEN", "No tiene permisos para esta organización")
    
    # Obtener resultados ICD usando el nombre de la unidad para la relación
    cursor.execute('''
        SELECT r.id, u.nombre_unidad, r.dimension, r.icd_base, r.clasificacion,
               r.pct_unidad, r.pct_organizacion
        FROM icd_resultados r
        JOIN ceal_sm_unidad_normativo u ON r.unidad_id = u.id
        WHERE r.organizacion_id = ?
        ORDER BY r.icd_base DESC
    ''', (organizacion_id,))
    
    rows = cursor.fetchall()
    
    resultados = []
    criticos = 0
    moderados = 0
    
    for row in rows:
        resultados.append({
            'id': row[0],
            'unidad_nombre': row[1],
            'dimension': row[2],
            'icd': round(row[3], 2),
            'clasificacion': row[4],
            'pct_unidad': row[5],
            'pct_organizacion': row[6]
        })
        if row[4] == 'CRITICA':
            criticos += 1
        elif row[4] == 'MODERADA':
            moderados += 1
    
    return success_response({
        'total_registros': len(resultados),
        'criticos': criticos,
        'moderados': moderados,
        'detalle': resultados
    })