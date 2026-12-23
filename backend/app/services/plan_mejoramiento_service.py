"""
Servicio para el Plan Plurianual de Mejoramiento (SUSESO)
Gestión de planes, medidas, dimensiones, grupos de discusión y difusión
"""
import uuid
import json
import sqlite3
from typing import Optional, List, Dict, Any
from datetime import datetime

from app.core.db import get_connection
from app.models.plan_mejoramiento import (
    PlanMejoramientoCreate,
    PlanMejoramientoUpdate,
    PlanMejoramientoResponse,
    DimensionRiesgoCreate,
    DimensionRiesgoResponse,
    MedidaCreate,
    MedidaUpdate,
    MedidaResponse,
    GrupoDiscusionCreate,
    GrupoDiscusionResponse,
    DifusionCreate,
    DifusionResponse,
    PlanCompletoResponse,
    EstadoPlan,
    EstadoMedida,
)


# ============================================================
# CONSTANTES DE PLAZOS SUSESO
# ============================================================

PLAZO_DIAS = {
    'mediano': 270,
    'largo': 360
}


# ============================================================
# PLAN DE MEJORAMIENTO - CRUD
# ============================================================

class PlanMejoramientoService:
    """Servicio para gestión del Plan Plurianual de Mejoramiento"""

    def __init__(self):
        pass

    def crear_plan(self, data: PlanMejoramientoCreate) -> PlanMejoramientoResponse:
        """Crea un nuevo plan de mejoramiento"""
        plan_id = str(uuid.uuid4())
        ahora = datetime.now().isoformat()

        conn = get_connection()
        conn.row_factory = sqlite3.Row
        cursor = conn.cursor()
        try:
            if data.fecha_inicio and not data.fecha_fin_esperada:
                from datetime import datetime, timedelta
                inicio = datetime.fromisoformat(data.fecha_inicio)
                data.fecha_fin_esperada = (inicio + timedelta(days=270)).isoformat()

            cursor.execute("""
                INSERT INTO plan_mejoramiento (
                    id, organizacion_id, centro_trabajo_id, ciclo_vigilancia_id,
                    nombre, descripcion, politica_vinculo, cda_integrantes,
                    diagnostico_resumen, fecha_diagnostico,
                    analisis_cualitativo, origen_riesgo, factores_protectores,
                    estado, fecha_inicio, fecha_fin_esperada, fecha_fin_real,
                    plan_difusion, fecha_difusion,
                    created_by, created_at, updated_at
                ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            """, (
                plan_id,
                data.organizacion_id,
                data.centro_trabajo_id,
                data.ciclo_vigilancia_id,
                data.nombre,
                data.descripcion,
                data.politica_vinculo,
                json.dumps(data.cda_integrantes) if data.cda_integrantes else None,
                data.diagnostico_resumen,
                data.fecha_diagnostico,
                data.analisis_cualitativo,
                data.origen_riesgo,
                json.dumps(data.factores_protectores) if data.factores_protectores else None,
                data.estado or EstadoPlan.BORRADOR,
                data.fecha_inicio,
                data.fecha_fin_esperada,
                data.fecha_fin_real,
                data.plan_difusion,
                data.fecha_difusion,
                data.created_by,
                ahora,
                ahora
            ))
            conn.commit()
            return self.obtener_plan(plan_id)
        finally:
            conn.close()

    def obtener_plan(self, plan_id: str) -> Optional[PlanMejoramientoResponse]:
        """Obtiene un plan por ID"""
        conn = get_connection()
        conn.row_factory = sqlite3.Row
        cursor = conn.cursor()
        try:
            cursor.execute("SELECT * FROM plan_mejoramiento WHERE id = ?", (plan_id,))
            row = cursor.fetchone()
            if not row:
                return None
            return self._row_to_plan_response(row)
        finally:
            conn.close()

    def obtener_plan_completo(self, plan_id: str) -> Optional[PlanCompletoResponse]:
        """Obtiene un plan completo con todas sus relaciones"""
        plan = self.obtener_plan(plan_id)
        if not plan:
            return None
        
        return PlanCompletoResponse(
            plan=plan,
            dimensiones=self.listar_dimensiones_riesgo(plan_id),
            medidas=self.listar_medidas(plan_id),
            grupos_discusion=self.listar_grupos_discusion(plan_id),
            difusiones=self.listar_difusiones(plan_id),
            simulaciones=[]
        )

    def listar_planes(
        self,
        organizacion_id: Optional[str] = None,
        estado: Optional[str] = None,
        limit: int = 100,
        offset: int = 0
    ) -> List[PlanMejoramientoResponse]:
        """Lista planes con filtros opcionales"""
        conn = get_connection()
        conn.row_factory = sqlite3.Row
        cursor = conn.cursor()
        try:
            query = "SELECT * FROM plan_mejoramiento WHERE 1=1"
            params = []

            if organizacion_id:
                query += " AND organizacion_id = ?"
                params.append(organizacion_id)

            if estado:
                query += " AND estado = ?"
                params.append(estado)

            query += " ORDER BY created_at DESC LIMIT ? OFFSET ?"
            params.extend([limit, offset])

            cursor.execute(query, params)
            rows = cursor.fetchall()
            return [self._row_to_plan_response(row) for row in rows]
        finally:
            conn.close()

    def actualizar_plan(self, plan_id: str, data: PlanMejoramientoUpdate) -> Optional[PlanMejoramientoResponse]:
        """Actualiza un plan existente"""
        conn = get_connection()
        conn.row_factory = sqlite3.Row
        cursor = conn.cursor()
        try:
            updates = []
            params = []

            field_map = {
                'nombre': data.nombre,
                'descripcion': data.descripcion,
                'estado': data.estado,
                'fecha_inicio': data.fecha_inicio,
                'fecha_fin_esperada': data.fecha_fin_esperada,
                'fecha_fin_real': data.fecha_fin_real,
                'politica_vinculo': data.politica_vinculo,
                'cda_integrantes': data.cda_integrantes,
                'diagnostico_resumen': data.diagnostico_resumen,
                'analisis_cualitativo': data.analisis_cualitativo,
                'origen_riesgo': data.origen_riesgo,
                'factores_protectores': data.factores_protectores,
                'plan_difusion': data.plan_difusion,
                'fecha_difusion': data.fecha_difusion,
                'cda_aprobacion_fecha': data.cda_aprobacion_fecha,
                'cda_aprobacion_acta_url': data.cda_aprobacion_acta_url,
                'cda_aprobacion_listado_url': data.cda_aprobacion_listado_url,
                'otf_aprobacion_fecha': data.otf_aprobacion_fecha,
                'otf_numero': data.otf_numero,
                'otf_resolucion_url': data.otf_resolucion_url,
                'resolucion_exenta_numero': data.resolucion_exenta_numero,
                'resolucion_exenta_fecha': data.resolucion_exenta_fecha,
                'resolucion_exenta_archivo_url': data.resolucion_exenta_archivo_url,
            }

            for field, value in field_map.items():
                if value is not None:
                    if isinstance(value, (dict, list)):
                        updates.append(f"{field} = ?")
                        params.append(json.dumps(value))
                    else:
                        updates.append(f"{field} = ?")
                        params.append(value)

            if not updates:
                return self.obtener_plan(plan_id)

            updates.append("updated_at = ?")
            params.append(datetime.now().isoformat())
            params.append(plan_id)

            query = f"UPDATE plan_mejoramiento SET {', '.join(updates)} WHERE id = ?"
            cursor.execute(query, params)
            conn.commit()
            return self.obtener_plan(plan_id)
        finally:
            conn.close()

    def cambiar_estado(self, plan_id: str, nuevo_estado: str) -> Optional[PlanMejoramientoResponse]:
        """Cambia el estado de un plan (flujo SUSESO)"""
        plan = self.obtener_plan(plan_id)
        if not plan:
            return None

        transiciones = {
            EstadoPlan.BORRADOR: [EstadoPlan.EN_REVISION_CDA],
            EstadoPlan.EN_REVISION_CDA: [EstadoPlan.PENDIENTE_OTF, EstadoPlan.BORRADOR],
            EstadoPlan.PENDIENTE_OTF: [EstadoPlan.OTF_APROBADO, EstadoPlan.EN_REVISION_CDA],
            EstadoPlan.OTF_APROBADO: [EstadoPlan.PENDIENTE_RESOLUCION],
            EstadoPlan.PENDIENTE_RESOLUCION: [EstadoPlan.APROBADO, EstadoPlan.OTF_APROBADO],
            EstadoPlan.APROBADO: [EstadoPlan.EN_CURSO],
            EstadoPlan.EN_CURSO: [EstadoPlan.COMPLETADO, EstadoPlan.CANCELADO],
            EstadoPlan.COMPLETADO: [],
            EstadoPlan.CANCELADO: []
        }

        if nuevo_estado not in transiciones.get(plan.estado, []):
            raise ValueError(f"Transición no permitida: {plan.estado} → {nuevo_estado}")

        return self.actualizar_plan(plan_id, PlanMejoramientoUpdate(estado=nuevo_estado))

    def eliminar_plan(self, plan_id: str) -> bool:
        """Elimina un plan (solo si está en borrador)"""
        plan = self.obtener_plan(plan_id)
        if not plan:
            return False

        if plan.estado not in [EstadoPlan.BORRADOR, EstadoPlan.CANCELADO]:
            raise ValueError(f"No se puede eliminar un plan en estado: {plan.estado}")

        conn = get_connection()
        conn.row_factory = sqlite3.Row
        cursor = conn.cursor()
        try:
            cursor.execute("DELETE FROM plan_mejoramiento WHERE id = ?", (plan_id,))
            conn.commit()
            return True
        finally:
            conn.close()

    # ============================================================
    # DIMENSIONES EN RIESGO
    # ============================================================

    def importar_dimensiones_ceal(self, plan_id: str) -> Dict[str, Any]:
        """Importa dimensiones CEAL-SM al plan de mejoramiento"""
        conn = get_connection()
        conn.row_factory = sqlite3.Row
        cursor = conn.cursor()
        try:
            plan = self.obtener_plan(plan_id)
            if not plan:
                raise ValueError(f"Plan {plan_id} no existe")
            
            org_id = plan.organizacion_id
            
            cursor.execute('''
                SELECT id FROM ceal_sm_aplicacion 
                WHERE organizacion_id = ?
                ORDER BY fecha_aplicacion DESC LIMIT 1
            ''', (org_id,))
            app = cursor.fetchone()
            if not app:
                raise ValueError("No hay aplicación CEAL-SM para esta organización")
            
            aplicacion_id = app['id']
            
            cursor.execute('''
                SELECT 
                    dimension,
                    pct_riesgo_bajo,
                    pct_riesgo_medio,
                    pct_riesgo_alto,
                    puntaje_asignado
                FROM ceal_sm_dimension_normativo
                WHERE aplicacion_id = ?
            ''', (aplicacion_id,))
            
            dimensiones = cursor.fetchall()
            if not dimensiones:
                raise ValueError("No hay dimensiones en la aplicación CEAL")
            
            NOMBRES_DIMENSIONES = {
                'CT': 'Carga de trabajo',
                'EM': 'Exigencias emocionales',
                'DP': 'Doble presencia',
                'RC': 'Reconocimiento',
                'CR': 'Conflicto de rol',
                'QL': 'Calidad del liderazgo',
                'CM': 'Compañerismo',
                'IT': 'Influencia en el trabajo',
                'TV': 'Equilibrio trabajo-vida',
                'CJ': 'Confianza y justicia',
                'VU': 'Vulnerabilidad',
                'VA': 'Violencia y acoso'
            }
            
            importadas = 0
            for dim in dimensiones:
                pct_alto = dim['pct_riesgo_alto'] or 0
                
                if pct_alto >= 50:
                    clasificacion = 'rojo'
                elif pct_alto >= 20:
                    clasificacion = 'amarillo'
                else:
                    clasificacion = 'verde'
                
                cursor.execute('''
                    SELECT id FROM plan_dimension_riesgo 
                    WHERE plan_id = ? AND dimension = ?
                ''', (plan_id, dim['dimension']))
                
                if not cursor.fetchone():
                    cursor.execute('''
                        INSERT INTO plan_dimension_riesgo (
                            id, plan_id, dimension, dimension_nombre,
                            pct_riesgo_bajo, pct_riesgo_medio, pct_riesgo_alto,
                            pct_riesgo_no_optimo, clasificacion,
                            created_at
                        ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                    ''', (
                        str(uuid.uuid4()),
                        plan_id,
                        dim['dimension'],
                        NOMBRES_DIMENSIONES.get(dim['dimension'], dim['dimension']),
                        dim['pct_riesgo_bajo'] or 0,
                        dim['pct_riesgo_medio'] or 0,
                        dim['pct_riesgo_alto'] or 0,
                        (dim['pct_riesgo_medio'] or 0) + (dim['pct_riesgo_alto'] or 0),
                        clasificacion,
                        datetime.now().isoformat()
                    ))
                    importadas += 1
            
            conn.commit()
            
            return {
                'importadas': importadas,
                'total': len(dimensiones),
                'aplicacion_id': aplicacion_id
            }
        finally:
            conn.close()

    def agregar_dimension_riesgo(self, data: DimensionRiesgoCreate) -> DimensionRiesgoResponse:
        """Agrega una dimensión en riesgo al plan"""
        dim_id = str(uuid.uuid4())

        conn = get_connection()
        conn.row_factory = sqlite3.Row
        cursor = conn.cursor()
        try:
            cursor.execute("""
                INSERT INTO plan_dimension_riesgo (
                    id, plan_id, dimension, dimension_nombre,
                    pct_riesgo_bajo, pct_riesgo_medio, pct_riesgo_alto,
                    pct_riesgo_no_optimo, preguntas_criticas, clasificacion,
                    created_at
                ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            """, (
                dim_id,
                data.plan_id,
                data.dimension,
                data.dimension_nombre,
                data.pct_riesgo_bajo,
                data.pct_riesgo_medio,
                data.pct_riesgo_alto,
                data.pct_riesgo_no_optimo,
                json.dumps(data.preguntas_criticas) if data.preguntas_criticas else None,
                data.clasificacion,
                datetime.now().isoformat()
            ))

            conn.commit()
            cursor.execute("SELECT * FROM plan_dimension_riesgo WHERE id = ?", (dim_id,))
            row = cursor.fetchone()
            return self._row_to_dimension_response(row)
        finally:
            conn.close()

    def listar_dimensiones_riesgo(self, plan_id: str) -> List[DimensionRiesgoResponse]:
        """Lista dimensiones en riesgo de un plan"""
        conn = get_connection()
        conn.row_factory = sqlite3.Row
        cursor = conn.cursor()
        try:
            cursor.execute("SELECT * FROM plan_dimension_riesgo WHERE plan_id = ?", (plan_id,))
            rows = cursor.fetchall()
            return [self._row_to_dimension_response(row) for row in rows]
        finally:
            conn.close()

    # ============================================================
    # MEDIDAS - VINCULACIÓN
    # ============================================================

    def vincular_medidas_existentes(self, plan_id: str) -> Dict[str, Any]:
        """
        Vincula medidas de intervención existentes al plan.
        Busca medidas en la tabla medida_intervencion de la organización.
        """
        conn = get_connection()
        conn.row_factory = sqlite3.Row
        cursor = conn.cursor()
        try:
            plan = self.obtener_plan(plan_id)
            if not plan:
                raise ValueError(f"Plan {plan_id} no existe")
            
            org_id = plan.organizacion_id
            
            cursor.execute('''
                SELECT id, dimension, descripcion, estado
                FROM medida_intervencion
                WHERE organizacion_id = ?
            ''', (org_id,))
            
            medidas = cursor.fetchall()
            if not medidas:
                return {'vinculadas': 0, 'total': 0, 'mensaje': 'No hay medidas de intervención registradas'}
            
            vinculadas = 0
            ya_existentes = 0
            
            for m in medidas:
                cursor.execute('''
                    SELECT id FROM plan_medidas 
                    WHERE plan_id = ? AND descripcion = ? AND dimension = ?
                ''', (plan_id, m['descripcion'], m['dimension']))
                
                if not cursor.fetchone():
                    estado_map = {
                        'verificada': 'completado',
                        'ejecucion': 'en_curso',
                        'propuesta': 'pendiente',
                        'pendiente': 'pendiente',
                        'en_curso': 'en_curso',
                        'completada': 'completado',
                        'cancelada': 'cancelado'
                    }
                    
                    estado_plan = estado_map.get(m['estado'], 'pendiente')
                    
                    if estado_plan == 'completado':
                        progreso = 100
                    elif estado_plan == 'en_curso':
                        progreso = 50
                    else:
                        progreso = 0
                    
                    cursor.execute('''
                        INSERT INTO plan_medidas (
                            id, plan_id, dimension, 
                            descripcion, estado, progreso,
                            tipo_medida, jerarquia,
                            plazo_tipo, plazo_dias,
                            created_at, updated_at
                        ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                    ''', (
                        str(uuid.uuid4()),
                        plan_id,
                        m['dimension'],
                        m['descripcion'],
                        estado_plan,
                        progreso,
                        'correctiva',
                        'primaria',
                        'mediano',
                        270,
                        datetime.now().isoformat(),
                        datetime.now().isoformat()
                    ))
                    vinculadas += 1
                else:
                    ya_existentes += 1
            
            conn.commit()
            
            return {
                'vinculadas': vinculadas,
                'ya_existentes': ya_existentes,
                'total': len(medidas),
                'mensaje': f'Se vincularon {vinculadas} medidas. {ya_existentes} ya existían en el plan.'
            }
        finally:
            conn.close()

    def agregar_medida(self, data: MedidaCreate) -> MedidaResponse:
        """Agrega una medida al plan"""
        medida_id = str(uuid.uuid4())
        ahora = datetime.now().isoformat()

        conn = get_connection()
        conn.row_factory = sqlite3.Row
        cursor = conn.cursor()
        try:
            if data.plazo_dias == 270 and data.plazo_tipo:
                data.plazo_dias = PLAZO_DIAS.get(data.plazo_tipo, 270)

            cursor.execute("""
                INSERT INTO plan_medidas (
                    id, plan_id, dimension_riesgo_id, dimension,
                    tipo_medida, jerarquia, es_prescripcion_oal,
                    descripcion, como_ejecutar, origen_riesgo,
                    plazo_tipo, plazo_dias, fecha_inicio, fecha_fin_esperada,
                    responsable_ejecucion_id, responsable_monitoreo_id,
                    responsable_ejecucion_nombre, responsable_monitoreo_nombre,
                    estado, progreso, impacto_esperado,
                    created_by, created_at, updated_at
                ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            """, (
                medida_id,
                data.plan_id,
                data.dimension_riesgo_id,
                data.dimension,
                data.tipo_medida,
                data.jerarquia,
                1 if data.es_prescripcion_oal else 0,
                data.descripcion,
                data.como_ejecutar,
                data.origen_riesgo,
                data.plazo_tipo,
                data.plazo_dias,
                data.fecha_inicio,
                data.fecha_fin_esperada,
                data.responsable_ejecucion_id,
                data.responsable_monitoreo_id,
                data.responsable_ejecucion_nombre,
                data.responsable_monitoreo_nombre,
                data.estado or EstadoMedida.PENDIENTE,
                data.progreso or 0.0,
                data.impacto_esperado,
                data.created_by,
                ahora,
                ahora
            ))

            conn.commit()
            cursor.execute("SELECT * FROM plan_medidas WHERE id = ?", (medida_id,))
            row = cursor.fetchone()
            return self._row_to_medida_response(row)
        finally:
            conn.close()

    def listar_medidas(self, plan_id: str) -> List[MedidaResponse]:
        """Lista medidas de un plan"""
        conn = get_connection()
        conn.row_factory = sqlite3.Row
        cursor = conn.cursor()
        try:
            cursor.execute("SELECT * FROM plan_medidas WHERE plan_id = ? ORDER BY created_at", (plan_id,))
            rows = cursor.fetchall()
            return [self._row_to_medida_response(row) for row in rows]
        finally:
            conn.close()

    def actualizar_medida(self, medida_id: str, data: MedidaUpdate) -> Optional[MedidaResponse]:
        """Actualiza una medida"""
        conn = get_connection()
        conn.row_factory = sqlite3.Row
        cursor = conn.cursor()
        try:
            updates = []
            params = []

            if data.descripcion is not None:
                updates.append("descripcion = ?")
                params.append(data.descripcion)

            if data.estado is not None:
                updates.append("estado = ?")
                params.append(data.estado)

            if data.progreso is not None:
                updates.append("progreso = ?")
                params.append(data.progreso)

            if data.fecha_fin_real is not None:
                updates.append("fecha_fin_real = ?")
                params.append(data.fecha_fin_real)

            if data.evidencia_url is not None:
                updates.append("evidencia_url = ?")
                params.append(data.evidencia_url)

            if not updates:
                return self._obtener_medida(medida_id)

            updates.append("updated_at = ?")
            params.append(datetime.now().isoformat())
            params.append(medida_id)

            query = f"UPDATE plan_medidas SET {', '.join(updates)} WHERE id = ?"
            cursor.execute(query, params)
            conn.commit()
            return self._obtener_medida(medida_id)
        finally:
            conn.close()

    def _obtener_medida(self, medida_id: str) -> Optional[MedidaResponse]:
        conn = get_connection()
        conn.row_factory = sqlite3.Row
        cursor = conn.cursor()
        try:
            cursor.execute("SELECT * FROM plan_medidas WHERE id = ?", (medida_id,))
            row = cursor.fetchone()
            if not row:
                return None
            return self._row_to_medida_response(row)
        finally:
            conn.close()

    # ============================================================
    # GRUPOS DE DISCUSIÓN
    # ============================================================

    def agregar_grupo_discusion(self, data: GrupoDiscusionCreate) -> GrupoDiscusionResponse:
        """Agrega un grupo de discusión al plan"""
        grupo_id = str(uuid.uuid4())

        conn = get_connection()
        conn.row_factory = sqlite3.Row
        cursor = conn.cursor()
        try:
            cursor.execute("""
                INSERT INTO plan_grupo_discusion (
                    id, plan_id, fecha, participantes, tema,
                    hallazgos, conclusiones, acta_url, created_at
                ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
            """, (
                grupo_id,
                data.plan_id,
                data.fecha,
                json.dumps(data.participantes) if data.participantes else None,
                data.tema,
                data.hallazgos,
                data.conclusiones,
                data.acta_url,
                datetime.now().isoformat()
            ))

            conn.commit()
            cursor.execute("SELECT * FROM plan_grupo_discusion WHERE id = ?", (grupo_id,))
            row = cursor.fetchone()
            return self._row_to_grupo_response(row)
        finally:
            conn.close()

    def listar_grupos_discusion(self, plan_id: str) -> List[GrupoDiscusionResponse]:
        """Lista grupos de discusión de un plan"""
        conn = get_connection()
        conn.row_factory = sqlite3.Row
        cursor = conn.cursor()
        try:
            cursor.execute("SELECT * FROM plan_grupo_discusion WHERE plan_id = ? ORDER BY fecha DESC", (plan_id,))
            rows = cursor.fetchall()
            return [self._row_to_grupo_response(row) for row in rows]
        finally:
            conn.close()

    # ============================================================
    # DIFUSIÓN
    # ============================================================

    def agregar_difusion(self, data: DifusionCreate) -> DifusionResponse:
        """Agrega un registro de difusión al plan"""
        difusion_id = str(uuid.uuid4())

        conn = get_connection()
        conn.row_factory = sqlite3.Row
        cursor = conn.cursor()
        try:
            cursor.execute("""
                INSERT INTO plan_difusion (
                    id, plan_id, fecha, medio, audiencia,
                    contenido, evidencia_url, created_at
                ) VALUES (?, ?, ?, ?, ?, ?, ?, ?)
            """, (
                difusion_id,
                data.plan_id,
                data.fecha,
                data.medio,
                data.audiencia,
                data.contenido,
                data.evidencia_url,
                datetime.now().isoformat()
            ))

            conn.commit()
            cursor.execute("SELECT * FROM plan_difusion WHERE id = ?", (difusion_id,))
            row = cursor.fetchone()
            return self._row_to_difusion_response(row)
        finally:
            conn.close()

    def listar_difusiones(self, plan_id: str) -> List[DifusionResponse]:
        """Lista difusiones de un plan"""
        conn = get_connection()
        conn.row_factory = sqlite3.Row
        cursor = conn.cursor()
        try:
            cursor.execute("SELECT * FROM plan_difusion WHERE plan_id = ? ORDER BY fecha DESC", (plan_id,))
            rows = cursor.fetchall()
            return [self._row_to_difusion_response(row) for row in rows]
        finally:
            conn.close()

    # ============================================================
    # MÉTODOS DE CONVERSIÓN (Row → Response)
    # ============================================================

    def _row_to_plan_response(self, row: sqlite3.Row) -> PlanMejoramientoResponse:
        return PlanMejoramientoResponse(
            id=row['id'],
            organizacion_id=row['organizacion_id'],
            centro_trabajo_id=row['centro_trabajo_id'],
            ciclo_vigilancia_id=row['ciclo_vigilancia_id'],
            nombre=row['nombre'],
            descripcion=row['descripcion'],
            politica_vinculo=row['politica_vinculo'],
            cda_integrantes=json.loads(row['cda_integrantes']) if row['cda_integrantes'] else None,
            diagnostico_resumen=row['diagnostico_resumen'],
            fecha_diagnostico=row['fecha_diagnostico'],
            analisis_cualitativo=row['analisis_cualitativo'],
            origen_riesgo=row['origen_riesgo'],
            factores_protectores=json.loads(row['factores_protectores']) if row['factores_protectores'] else None,
            estado=row['estado'],
            fecha_inicio=row['fecha_inicio'],
            fecha_fin_esperada=row['fecha_fin_esperada'],
            fecha_fin_real=row['fecha_fin_real'],
            plan_difusion=row['plan_difusion'],
            fecha_difusion=row['fecha_difusion'],
            cda_aprobacion_fecha=row['cda_aprobacion_fecha'],
            cda_aprobacion_acta_url=row['cda_aprobacion_acta_url'],
            cda_aprobacion_listado_url=row['cda_aprobacion_listado_url'],
            otf_aprobacion_fecha=row['otf_aprobacion_fecha'],
            otf_numero=row['otf_numero'],
            otf_resolucion_url=row['otf_resolucion_url'],
            resolucion_exenta_numero=row['resolucion_exenta_numero'],
            resolucion_exenta_fecha=row['resolucion_exenta_fecha'],
            resolucion_exenta_archivo_url=row['resolucion_exenta_archivo_url'],
            created_at=row['created_at'],
            updated_at=row['updated_at'],
            created_by=row['created_by'],
            updated_by=row['updated_by']
        )

    def _row_to_dimension_response(self, row: sqlite3.Row) -> DimensionRiesgoResponse:
        return DimensionRiesgoResponse(
            id=row['id'],
            plan_id=row['plan_id'],
            dimension=row['dimension'],
            dimension_nombre=row['dimension_nombre'],
            pct_riesgo_bajo=row['pct_riesgo_bajo'],
            pct_riesgo_medio=row['pct_riesgo_medio'],
            pct_riesgo_alto=row['pct_riesgo_alto'],
            pct_riesgo_no_optimo=row['pct_riesgo_no_optimo'],
            preguntas_criticas=json.loads(row['preguntas_criticas']) if row['preguntas_criticas'] else None,
            clasificacion=row['clasificacion'],
            created_at=row['created_at']
        )

    def _row_to_medida_response(self, row: sqlite3.Row) -> MedidaResponse:
        return MedidaResponse(
            id=row['id'],
            plan_id=row['plan_id'],
            dimension_riesgo_id=row['dimension_riesgo_id'],
            dimension=row['dimension'],
            tipo_medida=row['tipo_medida'],
            jerarquia=row['jerarquia'],
            es_prescripcion_oal=bool(row['es_prescripcion_oal']),
            descripcion=row['descripcion'],
            como_ejecutar=row['como_ejecutar'],
            origen_riesgo=row['origen_riesgo'],
            plazo_tipo=row['plazo_tipo'],
            plazo_dias=row['plazo_dias'],
            fecha_inicio=row['fecha_inicio'],
            fecha_fin_esperada=row['fecha_fin_esperada'],
            fecha_fin_real=row['fecha_fin_real'],
            responsable_ejecucion_id=row['responsable_ejecucion_id'],
            responsable_monitoreo_id=row['responsable_monitoreo_id'],
            responsable_ejecucion_nombre=row['responsable_ejecucion_nombre'],
            responsable_monitoreo_nombre=row['responsable_monitoreo_nombre'],
            estado=row['estado'],
            progreso=row['progreso'],
            impacto_esperado=row['impacto_esperado'],
            evidencia_url=row['evidencia_url'],
            created_at=row['created_at'],
            updated_at=row['updated_at'],
            created_by=row['created_by'],
            updated_by=row['updated_by']
        )

    def _row_to_grupo_response(self, row: sqlite3.Row) -> GrupoDiscusionResponse:
        return GrupoDiscusionResponse(
            id=row['id'],
            plan_id=row['plan_id'],
            fecha=row['fecha'],
            participantes=json.loads(row['participantes']) if row['participantes'] else None,
            tema=row['tema'],
            hallazgos=row['hallazgos'],
            conclusiones=row['conclusiones'],
            acta_url=row['acta_url'],
            created_at=row['created_at']
        )

    def _row_to_difusion_response(self, row: sqlite3.Row) -> DifusionResponse:
        return DifusionResponse(
            id=row['id'],
            plan_id=row['plan_id'],
            fecha=row['fecha'],
            medio=row['medio'],
            audiencia=row['audiencia'],
            contenido=row['contenido'],
            evidencia_url=row['evidencia_url'],
            created_at=row['created_at']
        )


# ============================================================
# FUNCIÓN DE FÁBRICA PARA USO EN RUTAS
# ============================================================

def get_plan_mejoramiento_service():
    """Fábrica para obtener instancia del servicio"""
    return PlanMejoramientoService()