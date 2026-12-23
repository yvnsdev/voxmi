"""
Módulo Mutual - Nivel 2: Jefe de Área (Táctico)
Pregunta: ¿Dónde focalizo los recursos?
Frecuencia: Semanal
"""
from typing import List, Dict, Optional
from .base import MutualBaseService
from .nivel3_prevencionista import PrevencionistaService


class JefeAreaService(MutualBaseService):
    """Servicio para Jefe de Área - nivel táctico"""

    def __init__(self, seed: int = 42):
        super().__init__(seed=seed)
        self.prevencionista = PrevencionistaService(seed=seed)

    def ranking_empresas(self, top_n: int = 10) -> List[Dict]:
        """
        Ranking de empresas por riesgo.
        
        Retorna top N empresas con mayor IGR.
        """
        empresas = self.listar_empresas()
        rankings = []

        for e in empresas:
            org_id = e['id']
            estado = self.get_estado_empresa(org_id)
            rankings.append({
                'organizacion_id': org_id,
                'nombre': e['razon_social'],
                'rubro': e.get('rubro', ''),
                'igr': estado['igr'],
                'iep': estado['iep'],
                'tendencia': estado['tendencia'],
                'n_agentes': estado['n_agentes']
            })

        rankings.sort(key=lambda x: x['igr'], reverse=True)
        return rankings[:top_n]

    def comparativa_sectorial(self, sector: Optional[str] = None) -> Dict:
        """
        Comparativa de empresas del mismo sector.
        """
        empresas = self.listar_empresas()
        sector_empresas = []

        for e in empresas:
            if sector and e.get('rubro') != sector:
                continue
            org_id = e['id']
            estado = self.get_estado_empresa(org_id)
            sector_empresas.append({
                'nombre': e['razon_social'],
                'igr': estado['igr'],
                'iep': estado['iep']
            })

        if not sector_empresas:
            return {
                'sector': sector or 'Todos',
                'n_empresas': 0,
                'igr_promedio': 0,
                'iep_promedio': 0,
                'ranking': []
            }

        igr_prom = sum([e['igr'] for e in sector_empresas]) / len(sector_empresas)
        iep_prom = sum([e['iep'] for e in sector_empresas]) / len(sector_empresas)

        sector_empresas.sort(key=lambda x: x['igr'], reverse=True)

        return {
            'sector': sector or 'Todos',
            'n_empresas': len(sector_empresas),
            'igr_promedio': round(igr_prom, 4),
            'iep_promedio': round(iep_prom, 4),
            'ranking': sector_empresas
        }

    def alertas_regulatorias(self) -> List[Dict]:
        """
        Alertas regulatorias de empresas.
        
        Score regulatorio > 0.75 → CRÍTICO
        Score regulatorio > 0.50 → ALTO
        """
        alertas = []
        empresas = self.listar_empresas()

        for e in empresas:
            org_id = e['id']
            estado = self.get_estado_empresa(org_id)
            score = min(1.0, estado['igr'] * 2)

            if score > 0.75:
                nivel = 'CRITICO'
            elif score > 0.50:
                nivel = 'ALTO'
            else:
                continue

            alertas.append({
                'organizacion_id': org_id,
                'nombre': e['razon_social'],
                'score': round(score, 2),
                'nivel': nivel,
                'igr': estado['igr'],
                'accion_sugerida': 'Visita prioritaria' if nivel == 'CRITICO' else 'Monitoreo intensivo'
            })

        alertas.sort(key=lambda x: x['score'], reverse=True)
        return alertas

    def asignacion_recursos(self) -> Dict:
        """
        Recomendación de asignación de recursos.
        """
        empresas = self.ranking_empresas(top_n=20)
        criticas = [e for e in empresas if e['igr'] > 0.25]
        altas = [e for e in empresas if 0.15 < e['igr'] <= 0.25]
        medias = [e for e in empresas if 0.10 < e['igr'] <= 0.15]

        return {
            'visitas_prioritarias': len(criticas),
            'visitas_regulares': len(altas),
            'monitoreo_remoto': len(medias),
            'total_empresas': len(empresas),
            'recomendacion': 'Priorizar ' + ', '.join([e['nombre'][:20] for e in criticas[:3]]) if criticas else 'Sin prioridades críticas'
        }