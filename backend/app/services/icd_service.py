# backend/app/services/icd_service.py

import json
import uuid
from datetime import datetime
from sqlalchemy.orm import Session
from app.models import ICDResultado, ICDAlerta, CealUnidadNormativo, CealAplicacion


class ICDService:
    """Servicio para cálculo automático del Índice de Concentración Dimensional (ICD)
    
    El ICD compara el porcentaje de riesgo alto en una unidad con el porcentaje
    de riesgo alto en la ORGANIZACIÓN (no con benchmark nacional).
    
    ICD = pct_unidad / pct_organizacion
    """

    # Umbrales
    UMBRAL_CRITICO = 1.5
    UMBRAL_MODERADO = 1.3

    def __init__(self, db: Session):
        self.db = db

    def _calcular_pct_organizacion(self, aplicacion_id: str) -> dict:
        """
        Calcula el porcentaje de riesgo alto por dimensión a nivel organizacional.
        Promedia los porcentajes de todas las unidades de la aplicación.
        """
        unidades = self.db.query(CealUnidadNormativo).filter(
            CealUnidadNormativo.aplicacion_id == aplicacion_id
        ).all()

        if not unidades:
            return {}

        dims_acum = {}
        dims_count = {}

        for unidad in unidades:
            try:
                dims = json.loads(unidad.dimensiones_json)
            except:
                continue

            for dimension, datos in dims.items():
                if isinstance(datos, dict):
                    pct = datos.get('pct_alto', 0)
                else:
                    pct = datos if isinstance(datos, (int, float)) else 0

                if dimension not in dims_acum:
                    dims_acum[dimension] = 0.0
                    dims_count[dimension] = 0

                dims_acum[dimension] += pct
                dims_count[dimension] += 1

        pct_org = {}
        for dim, total in dims_acum.items():
            if dims_count.get(dim, 0) > 0:
                pct_org[dim] = total / dims_count[dim]
            else:
                pct_org[dim] = 0.0

        return pct_org

    def calcular_icd_para_aplicacion(self, aplicacion_id: str) -> dict:
        """
        Calcula ICD para todas las unidades de una aplicación CEAL-SM.
        Usa pct_organizacion como denominador (NO benchmark nacional).
        """
        # Obtener aplicación y organización
        app = self.db.query(CealAplicacion).filter(CealAplicacion.id == aplicacion_id).first()
        if not app:
            return {"error": "Aplicación no encontrada"}

        org_id = app.organizacion_id

        # Obtener unidades
        unidades = self.db.query(CealUnidadNormativo).filter(
            CealUnidadNormativo.aplicacion_id == aplicacion_id
        ).all()

        if not unidades:
            return {"error": "No hay unidades para esta aplicación"}

        # ============================================================
        # 1. Calcular pct_organizacion por dimensión (promedio de todas las unidades)
        # ============================================================
        pct_org = self._calcular_pct_organizacion(aplicacion_id)

        if not pct_org:
            return {"error": "No se pudieron calcular dimensiones organizacionales"}

        # ============================================================
        # 2. Calcular ICD para cada unidad y dimensión
        # ============================================================
        resultados = []
        alertas = []
        todos_resultados = []

        for unidad in unidades:
            try:
                dims = json.loads(unidad.dimensiones_json)
            except:
                continue

            for dimension, datos in dims.items():
                # Obtener pct_unidad
                if isinstance(datos, dict):
                    pct_unidad = datos.get('pct_alto', 0)
                else:
                    pct_unidad = datos if isinstance(datos, (int, float)) else 0

                # Obtener pct_organizacion (denominador)
                pct_organizacion = pct_org.get(dimension, 1.0)

                # Calcular ICD
                if pct_organizacion > 0:
                    icd = pct_unidad / pct_organizacion
                else:
                    icd = 1.0

                # Clasificar
                if icd > self.UMBRAL_MODERADO:
                    clasificacion = 'CRITICA' if icd > self.UMBRAL_CRITICO else 'MODERADA'
                else:
                    clasificacion = 'NORMAL'

                # Guardar resultado
                resultado = ICDResultado(
                    id=str(uuid.uuid4()),
                    organizacion_id=org_id,
                    aplicacion_id=aplicacion_id,
                    unidad_id=unidad.id,
                    dimension=dimension,
                    pct_unidad=pct_unidad,
                    pct_organizacion=pct_organizacion,
                    icd_base=round(icd, 4),
                    clasificacion=clasificacion,
                    fecha_calculo=datetime.now()
                )
                self.db.add(resultado)
                todos_resultados.append(resultado)

                resultados.append({
                    'unidad': unidad.nombre_unidad,
                    'unidad_id': unidad.id,
                    'dimension': dimension,
                    'pct_unidad': round(pct_unidad, 2),
                    'pct_organizacion': round(pct_organizacion, 2),
                    'icd': round(icd, 2),
                    'clasificacion': clasificacion
                })

                # Generar alerta si es crítica
                if icd > self.UMBRAL_CRITICO:
                    alerta = ICDAlerta(
                        id=str(uuid.uuid4()),
                        organizacion_id=org_id,
                        unidad_id=unidad.id,
                        dimension=dimension,
                        tipo_alerta='CONCENTRACION_CRITICA',
                        icd_valor=round(icd, 4),
                        umbral=self.UMBRAL_CRITICO,
                        fecha_deteccion=datetime.now(),
                        estado='activa'
                    )
                    self.db.add(alerta)
                    alertas.append({
                        'unidad': unidad.nombre_unidad,
                        'unidad_id': unidad.id,
                        'dimension': dimension,
                        'icd': round(icd, 2)
                    })

        self.db.commit()

        # Resumen
        criticas = len([r for r in resultados if r['clasificacion'] == 'CRITICA'])
        moderadas = len([r for r in resultados if r['clasificacion'] == 'MODERADA'])
        normales = len([r for r in resultados if r['clasificacion'] == 'NORMAL'])

        return {
            'aplicacion_id': aplicacion_id,
            'organizacion_id': org_id,
            'total_resultados': len(resultados),
            'criticas': criticas,
            'moderadas': moderadas,
            'normales': normales,
            'total_alertas': len(alertas),
            'resultados': resultados,
            'alertas': alertas
        }

    def get_alertas_activas(self, organizacion_id: str) -> list:
        """Obtiene alertas activas por organización"""
        alertas = self.db.query(ICDAlerta).filter(
            ICDAlerta.organizacion_id == organizacion_id,
            ICDAlerta.estado == 'activa'
        ).all()

        return [{
            'id': a.id,
            'unidad_id': a.unidad_id,
            'dimension': a.dimension,
            'icd_valor': a.icd_valor,
            'fecha_deteccion': a.fecha_deteccion.isoformat()
        } for a in alertas]

    def resolver_alerta(self, alerta_id: str) -> dict:
        """Marca una alerta como resuelta"""
        alerta = self.db.query(ICDAlerta).filter(ICDAlerta.id == alerta_id).first()
        if alerta:
            alerta.estado = 'resuelta'
            self.db.commit()
            return {'success': True, 'alerta_id': alerta_id}
        return {'success': False, 'error': 'Alerta no encontrada'}