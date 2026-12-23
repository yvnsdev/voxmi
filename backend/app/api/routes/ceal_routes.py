# backend/app/api/routes/ceal_routes.py

from fastapi import APIRouter, Depends, HTTPException, UploadFile, File
from app.api.dependencies import get_db, get_current_user, success_response, error_response
from app.services.icd_service import ICDService
import sqlite3
import pandas as pd
import json
import uuid
from datetime import datetime

router = APIRouter(prefix="/ceal", tags=["CEAL-SM"])


@router.post("/cargar")
async def cargar_ceal(
    file: UploadFile = File(...),
    db: sqlite3.Connection = Depends(get_db),
    current_user: dict = Depends(get_current_user)
):
    """
    Carga un archivo CEAL-SM y automáticamente calcula el ICD
    """
    cursor = db.cursor()
    
    # 1. Validar archivo
    if not file.filename.endswith(('.xlsx', '.xls', '.csv')):
        return error_response("INVALID_FILE", "Solo se permiten archivos Excel o CSV")
    
    # 2. Leer archivo
    if file.filename.endswith('.csv'):
        df = pd.read_csv(file.file)
    else:
        df = pd.read_excel(file.file)
    
    # 3. Crear aplicación
    aplicacion_id = str(uuid.uuid4())
    org_id = current_user.get('organizacion_id')
    
    cursor.execute('''
        INSERT INTO ceal_sm_aplicacion (id, organizacion_id, fecha_aplicacion, n_respuestas, created_at)
        VALUES (?, ?, ?, ?, ?)
    ''', (aplicacion_id, org_id, datetime.now().isoformat(), len(df), datetime.now().isoformat()))
    
    # 4. Procesar unidades (centros de costo)
    # (Aquí iría la lógica de agregación por unidad)
    
    db.commit()
    
    # 5. AUTOMÁTICO: Calcular ICD después de cargar
    icd_service = ICDService(db)
    resultado = icd_service.calcular_icd_para_aplicacion(aplicacion_id)
    
    return success_response({
        "aplicacion_id": aplicacion_id,
        "total_registros": len(df),
        "icd_calculado": True,
        "total_resultados_icd": resultado['total_resultados'],
        "alertas_generadas": resultado['total_alertas']
    })