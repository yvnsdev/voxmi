"""
Endpoint de diagnóstico por unidad de análisis.
Provee IEP/IGR por centro de costo para la Sección 2 del dashboard.
Incluye dimensiones para señales tempranas desde respuestas CEAL-SM.
"""

from fastapi import APIRouter, Depends
import sqlite3
from app.api.dependencies import get_db, get_current_user, success_response, error_response

router = APIRouter(prefix="/diagnostico", tags=["Diagnóstico por unidad"])


def _get_dimensiones_por_centro(db, organizacion_id, centro_id):
    """Retorna lista de dimensiones con pct_riesgo_alto para un centro específico"""
    cursor = db.cursor()
    
    # Obtener última aplicación CEAL-SM de la organización
    cursor.execute("""
        SELECT id FROM ceal_sm_aplicacion 
        WHERE organizacion_id = ? 
        ORDER BY fecha_aplicacion DESC LIMIT 1
    """, (organizacion_id,))
    
    app_row = cursor.fetchone()
    if not app_row:
        return []
    
    aplicacion_id = app_row[0]
    
    dimensiones = []
    dim_codes = ['CT', 'EM', 'DP', 'RC', 'CR', 'QL', 'CM', 'IT', 'TV', 'CJ', 'VU', 'VA']
    
    for dim in dim_codes:
        col_nivel = f"{dim.lower()}_nivel"
        cursor.execute(f"""
            SELECT 
                COUNT(*) as total,
                SUM(CASE WHEN r.{col_nivel} = 'alto' THEN 1 ELSE 0 END) as alto
            FROM ceal_sm_respuesta r
            JOIN trabajador t ON r.trabajador_id = t.id
            WHERE r.aplicacion_id = ? AND t.centro_costo_id = ?
        """, (aplicacion_id, centro_id))
        
        total, alto = cursor.fetchone()
        
        if total and total > 0:
            pct_alto = round((alto or 0) * 100.0 / total, 1)
            dimensiones.append({
                "codigo": dim,
                "pct_riesgo_alto": pct_alto,
                "promedio": None
            })
    
    return dimensiones


@router.get("/unidades/{organizacion_id}")
async def diagnostico_por_unidad(
    organizacion_id: str,
    db: sqlite3.Connection = Depends(get_db),
    current_user: dict = Depends(get_current_user)
):
    """
    Retorna IEP e IGR por centro de costo para la tabla comparativa.
    Incluye dimensiones para señales tempranas desde respuestas CEAL-SM.
    
    Args:
        organizacion_id: UUID de la organización
    
    Returns:
        Lista de unidades con:
        - nombre, dotacion
        - exposicion (IEP), presion (IGR)
        - estado, tendencia, delta_iep
        - dimensiones: lista con codigo y pct_riesgo_alto para señales tempranas
    """
    # Verificar permisos
    if current_user['rol'] != 'super_admin_oal':
        if current_user.get('organizacion_id') != organizacion_id:
            return error_response("FORBIDDEN", "No tiene permisos para esta organización")
    
    cursor = db.cursor()
    
    # Obtener la última simulación de la organización
    cursor.execute("""
        SELECT id FROM simulacion
        WHERE organizacion_id = ?
        ORDER BY fecha_ejecucion DESC
        LIMIT 1
    """, (organizacion_id,))
    
    sim_row = cursor.fetchone()
    if not sim_row:
        return success_response({
            "unidades": [],
            "mensaje": "No hay simulaciones disponibles. Ejecute una simulación primero."
        })
    
    simulacion_id = sim_row[0]
    
    # Obtener centros de costo de la organización
    cursor.execute("""
        SELECT id, nombre, dotacion
        FROM centro_costo
        WHERE organizacion_id = ?
        ORDER BY nombre
    """, (organizacion_id,))
    
    centros = cursor.fetchall()
    
    # Si no hay centros de costo, devolver vacío
    if not centros:
        return success_response({
            "unidades": [],
            "mensaje": "No hay unidades de análisis definidas para esta organización."
        })
    
    # Obtener evolución del último mes para cada centro
    unidades = []
    
    for centro in centros:
        centro_id = centro[0]
        nombre = centro[1]
        dotacion = centro[2] or 0
        
        # Obtener IEP e IGR del último mes PARA ESTE CENTRO
        cursor.execute("""
            SELECT iep_promedio, igr_promedio, delta_iep, estado, tipo_presion
            FROM evolucion_mensual
            WHERE simulacion_id = ? AND centro_costo_id = ? AND mes = (
                SELECT MAX(mes) FROM evolucion_mensual WHERE simulacion_id = ? AND centro_costo_id = ?
            )
        """, (simulacion_id, centro_id, simulacion_id, centro_id))
        
        evolucion = cursor.fetchone()
        
        if not evolucion:
            continue
        
        iep_promedio = round(evolucion[0], 2)
        igr_promedio = round(evolucion[1], 4)
        delta_iep = round(evolucion[2], 4)
        estado_codigo = evolucion[3]
        tipo_presion = evolucion[4] or "ESTABLE"
        
        # Determinar tendencia
        cursor.execute("""
            SELECT iep_promedio
            FROM evolucion_mensual
            WHERE simulacion_id = ?
            ORDER BY mes DESC
            LIMIT 2
        """, (simulacion_id,))
        
        ultimos = cursor.fetchall()
        if len(ultimos) >= 2:
            if ultimos[0][0] > ultimos[1][0]:
                tendencia = "ASCENDENTE"
            elif ultimos[0][0] < ultimos[1][0]:
                tendencia = "DESCENDENTE"
            else:
                tendencia = "ESTABLE"
        else:
            tendencia = "ESTABLE"
        
        # Traducir estado a lenguaje simple
        estado_simple = _traducir_estado(estado_codigo)
        
        # Determinar si requiere acción
        requiere_accion = estado_codigo in [
            "R2_INICIPIENTE", "R3_SEDIMENTANDO",
            "R4_NORMATIVO", "R4_NORMATIVO_CRITICO"
        ]
        
        accion = _obtener_accion(estado_codigo)
        
        # Obtener dimensiones para señales tempranas
        dimensiones = _get_dimensiones_por_centro(db, organizacion_id, centro_id)
        
        unidades.append({
            "centro_id": centro_id,
            "nombre": nombre,
            "dotacion": dotacion,
            "exposicion": iep_promedio,
            "presion": igr_promedio,
            "delta": delta_iep,
            "estado_codigo": estado_codigo,
            "estado": estado_simple,
            "tendencia": tendencia,
            "tipo_presion": tipo_presion,
            "requiere_accion": requiere_accion,
            "accion": accion,
            "dimensiones": dimensiones
        })
    
    # Ordenar: críticos primero, luego por IEP descendente
    orden_estado = {
        "R4_NORMATIVO_CRITICO": 0,
        "R4_NORMATIVO": 1,
        "R3_SEDIMENTANDO": 2,
        "R2_INICIPIENTE": 3,
        "R5_RECUPERACION": 4,
        "R1_NORMAL": 5,
        "ESTADO_NO_CLASIFICADO": 6
    }
    
    unidades.sort(key=lambda u: (
        orden_estado.get(u["estado_codigo"], 99),
        -u["exposicion"]
    ))
    
    # Calcular resumen
    total_unidades = len(unidades)
    unidades_criticas = sum(1 for unidad in unidades if unidad["estado_codigo"] in [
        "R4_NORMATIVO", "R4_NORMATIVO_CRITICO"
    ])
    unidades_en_alerta = sum(1 for unidad in unidades if unidad["estado_codigo"] in [
        "R2_INICIPIENTE", "R3_SEDIMENTANDO"
    ])
    
    return success_response({
        "organizacion_id": organizacion_id,
        "simulacion_id": simulacion_id,
        "total_unidades": total_unidades,
        "unidades_criticas": unidades_criticas,
        "unidades_en_alerta": unidades_en_alerta,
        "unidades": unidades
    })


def _traducir_estado(estado_codigo: str) -> str:
    """Traduce código R1-R5 a lenguaje simple."""
    traducciones = {
        "R1_NORMAL": "Sin riesgo significativo",
        "R2_INICIPIENTE": "Señal de alerta temprana",
        "R3_SEDIMENTANDO": "Riesgo activo",
        "R4_NORMATIVO": "Riesgo crítico",
        "R4_NORMATIVO_CRITICO": "Riesgo crítico urgente",
        "R5_RECUPERACION": "En recuperación",
        "ESTADO_NO_CLASIFICADO": "Sin información suficiente"
    }
    return traducciones.get(estado_codigo, estado_codigo)


def _obtener_accion(estado_codigo: str) -> str:
    """Obtiene la acción sugerida según el estado."""
    acciones = {
        "R2_INICIPIENTE": "Revisar las áreas con señal de alerta",
        "R3_SEDIMENTANDO": "Implementar las medidas prescritas",
        "R4_NORMATIVO": "Acción normativa obligatoria — contactar a la OAL",
        "R4_NORMATIVO_CRITICO": "Acción normativa urgente — contactar a la OAL hoy",
        "R5_RECUPERACION": "Continuar y verificar las medidas en curso"
    }
    return acciones.get(estado_codigo, None)