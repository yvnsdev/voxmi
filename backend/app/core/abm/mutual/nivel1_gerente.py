"""
Modulo Mutual - Nivel 1: Gerente General (Estrategico)
Pregunta: Como esta mi cartera y cuanto cuesta?
Frecuencia: Mensual
"""
import sqlite3
from app.core.db import connect
from typing import List, Dict, Optional

from .base import MutualBaseService
from app.core.abm.roi_service import (
    ParametrosROI,
    calcular_salario_desde_masa_salarial,
    calcular_vdt2,
    obtener_ajustes_por_sector,
)
from app.core.abm.swarm.trabajador_adapter import DB_PATH


COSTO_PREVENCION_TRABAJADOR_ANUAL = 48_000
P_DETERIORO_MIN = 0.05
P_DETERIORO_MAX = 0.60


class GerenteGeneralService(MutualBaseService):
    """Servicio para Gerente General - nivel estrategico"""

    def score_cartera(self) -> Dict:
        """
        Score de cartera (promedio de todas las empresas).
        """
        empresas = self.listar_empresas()
        if not empresas:
            return {
                'score_promedio': 0,
                'score_maximo': 0,
                'score_minimo': 0,
                'n_empresas': 0
            }

        scores = []
        for e in empresas:
            estado = self.get_estado_empresa(e['id'])
            score = min(1.0, estado['igr'] * 2)
            scores.append(score)

        return {
            'score_promedio': round(sum(scores) / len(scores), 3),
            'score_maximo': round(max(scores), 3),
            'score_minimo': round(min(scores), 3),
            'n_empresas': len(empresas),
            'distribucion': self._distribucion_riesgo(scores)
        }

    def _distribucion_riesgo(self, scores: List[float]) -> Dict:
        """Distribucion de riesgo en cartera"""
        critico = sum(1 for s in scores if s > 0.75)
        alto = sum(1 for s in scores if 0.50 < s <= 0.75)
        medio = sum(1 for s in scores if 0.25 < s <= 0.50)
        bajo = sum(1 for s in scores if s <= 0.25)

        return {
            'critico': critico,
            'alto': alto,
            'medio': medio,
            'bajo': bajo
        }

    def ranking_empresas(self, top_n: int = 10) -> List[Dict]:
        """
        Ranking de empresas por riesgo.
        """
        empresas = self.listar_empresas()
        rankings = []

        for e in empresas:
            estado = self.get_estado_empresa(e['id'])
            rankings.append({
                'organizacion_id': e['id'],
                'nombre': e['razon_social'],
                'rubro': e.get('rubro', ''),
                'igr': estado['igr'],
                'iep': estado['iep'],
                'tendencia': estado['tendencia'],
                'p_evento': estado['p_evento'],
                'n_agentes': estado['n_agentes']
            })

        rankings.sort(key=lambda x: x['igr'], reverse=True)
        return rankings[:top_n]

    def proyeccion_siniestralidad(self) -> Dict:
        """
        Proyeccion de siniestralidad de cartera a 12 y 24 meses.
        """
        empresas = self.listar_empresas()
        total_12m = 0
        total_24m = 0
        detalles = []

        for e in empresas:
            estado = self.get_estado_empresa(e['id'])
            p_evento_12m = min(
                0.95,
                estado['p_evento'] * 1.2
                if estado['tendencia'] == 'creciente'
                else estado['p_evento'] * 0.9
            )
            p_evento_24m = min(
                0.95,
                estado['p_evento'] * 1.5
                if estado['tendencia'] == 'creciente'
                else estado['p_evento'] * 0.8
            )

            total_12m += p_evento_12m
            total_24m += p_evento_24m

            detalles.append({
                'nombre': e['razon_social'],
                'p_evento_actual': estado['p_evento'],
                'p_evento_12m': round(p_evento_12m, 4),
                'p_evento_24m': round(p_evento_24m, 4),
                'tendencia': estado['tendencia']
            })

        return {
            'total_12m': round(total_12m, 2),
            'total_24m': round(total_24m, 2),
            'incremento': round(((total_24m - total_12m) / total_12m) * 100, 1) if total_12m > 0 else 0,
            'n_empresas': len(empresas),
            'detalle': detalles
        }

    def mapa_estrategico(self) -> Dict:
        """
        Mapa estrategico de cartera (matriz riesgo vs exposicion).
        """
        empresas = self.listar_empresas()
        puntos = []

        for e in empresas:
            estado = self.get_estado_empresa(e['id'])
            puntos.append({
                'nombre': e['razon_social'][:20],
                'riesgo': round(min(1.0, estado['igr'] * 2), 3),
                'exposicion': round(min(1.0, estado['iep'] / 4), 3),
                'tendencia': estado['tendencia'],
                'n_agentes': estado['n_agentes']
            })

        cuadrantes = {
            'critico': [p for p in puntos if p['riesgo'] > 0.6 and p['exposicion'] > 0.6],
            'alerta': [p for p in puntos if p['riesgo'] > 0.6 and p['exposicion'] <= 0.6],
            'monitoreo': [p for p in puntos if p['riesgo'] <= 0.6 and p['exposicion'] > 0.6],
            'saludable': [p for p in puntos if p['riesgo'] <= 0.6 and p['exposicion'] <= 0.6]
        }

        return {
            'puntos': puntos,
            'cuadrantes': {
                k: len(v) for k, v in cuadrantes.items()
            },
            'recomendacion': self._recomendacion_estrategica(cuadrantes)
        }

    def _recomendacion_estrategica(self, cuadrantes: Dict) -> str:
        """Genera recomendacion estrategica"""
        if cuadrantes['critico']:
            return f"Intervencion URGENTE en {len(cuadrantes['critico'])} empresas criticas"
        elif cuadrantes['alerta']:
            return f"Priorizar visita en {len(cuadrantes['alerta'])} empresas en alerta"
        elif cuadrantes['monitoreo']:
            return f"Monitoreo intensivo en {len(cuadrantes['monitoreo'])} empresas con alta exposicion"
        else:
            return "Cartera saludable, mantener monitoreo preventivo"

    def roi_preventivo(self) -> Dict:
        """
        ROI preventivo de cartera.

        Estima ahorros anuales evitables usando el riesgo ABM de cada empresa
        como probabilidad de deterioro, y los mismos supuestos conservadores
        del ROI general: ausentismo, presentismo, rotacion y accidentes.
        """
        empresas = self.listar_empresas()
        params = ParametrosROI()
        costo_total = 0
        ahorro_total = 0
        componentes_total = {
            'ausentismo': 0.0,
            'presentismo': 0.0,
            'rotacion': 0.0,
            'accidentes': 0.0
        }
        detalle_empresas = []

        for e in empresas:
            estado = self.get_estado_empresa(e['id'])
            datos_org = self._obtener_datos_roi_empresa(e['id'])
            dotacion = datos_org['dotacion'] or estado['n_agentes']
            if dotacion <= 0:
                continue

            salario_mensual = 500_000
            if datos_org['masa_salarial_anual'] and datos_org['masa_salarial_anual'] > 0:
                salario_mensual = calcular_salario_desde_masa_salarial(
                    datos_org['masa_salarial_anual'],
                    dotacion
                )

            rubro = datos_org['rubro'] or e.get('rubro') or 'default'
            ajustes = obtener_ajustes_por_sector(rubro)
            p_deterioro = self._calcular_p_deterioro_mutual(estado)
            vdt2 = calcular_vdt2(salario_mensual)

            costo = dotacion * COSTO_PREVENCION_TRABAJADOR_ANUAL
            costo_total += costo

            ahorro_ausentismo = (
                dotacion
                * params.prev_ausentismo
                * params.dias_ausentismo
                * vdt2
                * 12
                * params.fap_ausentismo
                * params.e_min
                * p_deterioro
            )
            ahorro_presentismo = (
                dotacion
                * params.prev_presentismo
                * params.dias_presentismo
                * vdt2
                * 0.30
                * 12
                * params.fap_presentismo
                * params.e_min
                * p_deterioro
                * params.ponderador_presentismo
            )
            ahorro_rotacion = (
                dotacion
                * ajustes['tasa_rotacion']
                * salario_mensual
                * 12
                * params.costo_reemplazo_pct
                * params.fap_rotacion
                * params.e_min
                * p_deterioro
                * params.ponderador_rotacion
            )
            ahorro_accidentes = (
                dotacion
                * ajustes['tasa_accidentes']
                * params.costo_accidente
                * params.fap_accidentes
                * params.e_min
                * p_deterioro
                * params.ponderador_accidentes
            )

            ahorro = (
                ahorro_ausentismo
                + ahorro_presentismo
                + ahorro_rotacion
                + ahorro_accidentes
            )
            ahorro_total += ahorro
            componentes_total['ausentismo'] += ahorro_ausentismo
            componentes_total['presentismo'] += ahorro_presentismo
            componentes_total['rotacion'] += ahorro_rotacion
            componentes_total['accidentes'] += ahorro_accidentes

            detalle_empresas.append({
                'organizacion_id': e['id'],
                'nombre': e['razon_social'],
                'dotacion': dotacion,
                'igr': estado['igr'],
                'p_deterioro': round(p_deterioro, 4),
                'costo_preventivo': round(costo, 0),
                'ahorro_estimado': round(ahorro, 0),
                'roi': round(((ahorro - costo) / costo * 100), 1) if costo > 0 else 0
            })

        roi = ((ahorro_total - costo_total) / costo_total * 100) if costo_total > 0 else 0

        return {
            'roi': round(roi, 1),
            'costo_total': round(costo_total, 0),
            'ahorro_total': round(ahorro_total, 0),
            'costo_promedio': round(costo_total / len(empresas), 0) if empresas else 0,
            'n_empresas': len(empresas),
            'componentes_ahorro': {
                k: round(v, 0) for k, v in componentes_total.items()
            },
            'supuestos': {
                'costo_prevencion_trabajador_anual': COSTO_PREVENCION_TRABAJADOR_ANUAL,
                'efectividad_intervencion': params.e_min,
                'p_deterioro_min': P_DETERIORO_MIN,
                'p_deterioro_max': P_DETERIORO_MAX,
                'salario_default_mensual': 500_000
            },
            'detalle_empresas': detalle_empresas
        }

    def _calcular_p_deterioro_mutual(self, estado: Dict) -> float:
        """
        Traduce la senal ABM a probabilidad anual de deterioro.

        Combina p_evento y severidad IGR para evitar que el ROI quede
        artificialmente anclado a cero cuando hay riesgo acumulado.
        """
        p_evento = estado.get('p_evento', 0) or 0
        igr = estado.get('igr', 0) or 0
        p_deterioro = p_evento + (igr * 0.7)
        return min(P_DETERIORO_MAX, max(P_DETERIORO_MIN, p_deterioro))

    def _obtener_datos_roi_empresa(self, organizacion_id: str) -> Dict:
        """Obtiene datos economicos desde la misma DB usada por el swarm."""
        datos = {
            'dotacion': 0,
            'rubro': None,
            'masa_salarial_anual': None
        }

        conn = connect(DB_PATH)
        cursor = conn.cursor()
        try:
            cursor.execute("""
                SELECT rubro, dotacion_referencia
                FROM organizacion
                WHERE id = ?
            """, (organizacion_id,))
            row = cursor.fetchone()
            if row:
                datos['rubro'] = row[0]
                datos['dotacion'] = row[1] or 0

            try:
                cursor.execute("""
                    SELECT masa_salarial_anual
                    FROM datos_economicos_organizacion
                    WHERE organizacion_id = ?
                    ORDER BY fecha_actualizacion DESC
                    LIMIT 1
                """, (organizacion_id,))
                econ = cursor.fetchone()
                if econ:
                    datos['masa_salarial_anual'] = econ[0]
            except sqlite3.OperationalError:
                pass
        finally:
            conn.close()

        return datos
