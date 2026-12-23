"""
Módulo Mutual - Nivel 3: Prevencionista (Operativo)
Pregunta: ¿Qué hago cuando llego a la empresa?
Frecuencia: Diaria
"""
from typing import List, Dict, Any, Optional
from .base import MutualBaseService


class PrevencionistaService(MutualBaseService):
    """Servicio para prevencionista - nivel operativo"""

    def ranking_cc(self, org_id: Optional[str] = None, top_n: int = 5) -> List[Dict]:
        """
        Ranking de Centros de Costo por riesgo.
        
        Factores:
        - IGR (40%)
        - IEP (35%)
        - p_evento (25%)
        """
        target_org = org_id or self.org_id
        if not target_org:
            return []

        engine = self._get_engine(target_org)
        agentes = engine.agentes

        if not agentes:
            return []

        # Agrupar por CC
        agentes_por_cc = {}
        for a in agentes:
            cc_id = getattr(a, 'centro_id', 'unknown')
            cc_nombre = getattr(a, 'centro_nombre', cc_id)
            if cc_id not in agentes_por_cc:
                agentes_por_cc[cc_id] = {
                    'nombre': cc_nombre,
                    'agentes': []
                }
            agentes_por_cc[cc_id]['agentes'].append(a)

        # Calcular métricas por CC
        rankings = []
        for cc_id, data in agentes_por_cc.items():
            cc_agentes = data['agentes']
            
            # Calcular IGR
            igr_cc = sum([getattr(a, 'igr', 0) for a in cc_agentes]) / len(cc_agentes)
            
            # Calcular IEP promedio del CC
            ieps = []
            for a in cc_agentes:
                if hasattr(a, 'dims_reales') and a.dims_reales:
                    try:
                        iep = self._calcular_iep(a.dims_reales)
                        ieps.append(iep)
                    except:
                        pass
            iep_cc = sum(ieps) / len(ieps) if ieps else 0.0
            
            p_evento_cc = self._calcular_p_evento(igr_cc)

            # Score de riesgo (0-1)
            igr_norm = min(1.0, igr_cc * 3)
            iep_norm = min(1.0, iep_cc / 4)
            p_evento_norm = min(1.0, p_evento_cc * 3)

            score = igr_norm * 0.40 + iep_norm * 0.35 + p_evento_norm * 0.25

            rankings.append({
                'centro_id': cc_id,
                'nombre': data['nombre'],
                'igr': round(igr_cc, 4),
                'iep': round(iep_cc, 4),
                'p_evento': round(p_evento_cc, 4),
                'score_riesgo': round(score, 3)
            })

        rankings.sort(key=lambda x: x['score_riesgo'], reverse=True)

        # Asignar prioridad
        for i, r in enumerate(rankings):
            r['prioridad'] = i + 1

        return rankings[:top_n]

    def briefing_pre_visita(self, cc_id: str, org_id: Optional[str] = None) -> Dict:
        """
        Briefing para visita preventiva.
        Obtiene dimensiones reales de los agentes del CC.
        """
        target_org = org_id or self.org_id
        if not target_org:
            return {'error': 'Organización no especificada'}

        engine = self._get_engine(target_org)
        agentes = engine.agentes

        agentes_cc = [a for a in agentes if getattr(a, 'centro_id', None) == cc_id]

        if not agentes_cc:
            return {'error': f'CC {cc_id} no encontrado'}

        # Calcular métricas del CC
        igr_cc = sum([getattr(a, 'igr', 0) for a in agentes_cc]) / len(agentes_cc)
        
        # Calcular IEP promedio del CC
        ieps = []
        for a in agentes_cc:
            if hasattr(a, 'dims_reales') and a.dims_reales:
                try:
                    iep = self._calcular_iep(a.dims_reales)
                    ieps.append(iep)
                except:
                    pass
        iep_cc = sum(ieps) / len(ieps) if ieps else 0.0

        # Dimensiones críticas del CC
        dims_acum = {}
        count = 0
        for a in agentes_cc:
            if hasattr(a, 'dims_reales') and a.dims_reales:
                count += 1
                for dim, valor in a.dims_reales.items():
                    if dim not in dims_acum:
                        dims_acum[dim] = 0.0
                    dims_acum[dim] += valor

        if count > 0:
            dims_promedio = {dim: round(total / count, 2) for dim, total in dims_acum.items()}
            dims_ordenadas = sorted(dims_promedio.items(), key=lambda x: x[1], reverse=True)
        else:
            dims_ordenadas = []

        # Identificar dimensiones con mayor riesgo (> 3.0)
        dims_criticas = [(dim, val) for dim, val in dims_ordenadas if val > 3.0]
        dims_alerta = [(dim, val) for dim, val in dims_ordenadas if 2.5 < val <= 3.0]

        return {
            'cc_id': cc_id,
            'igr': round(igr_cc, 4),
            'iep': round(iep_cc, 4),
            'n_agentes': len(agentes_cc),
            'dimensiones_criticas': dims_ordenadas[:5],
            'dimensiones_riesgo_alto': dims_criticas,
            'dimensiones_alerta': dims_alerta,
            'recomendacion': self._generar_recomendacion(dims_ordenadas[:3])
        }

    def _generar_recomendacion(self, dims_criticas: List) -> str:
        """Genera recomendación de intervención"""
        if not dims_criticas:
            return 'No se identifican dimensiones críticas'

        dims_map = {
            'CT': 'carga de trabajo',
            'EM': 'exigencias emocionales',
            'QL': 'calidad del liderazgo',
            'VU': 'vulnerabilidad',
            'RC': 'reconocimiento',
            'CJ': 'confianza y justicia',
            'TV': 'equilibrio trabajo-vida',
            'DP': 'doble presencia',
            'CR': 'conflicto de rol',
            'CM': 'compañerismo',
            'IT': 'inseguridad',
            'VA': 'violencia y acoso'
        }

        recomendaciones = []
        for dim, valor in dims_criticas:
            nombre = dims_map.get(dim, dim)
            if valor > 3.5:
                recomendaciones.append(f'⚠️ URGENTE: intervenir en {nombre} ({valor:.1f})')
            elif valor > 3.0:
                recomendaciones.append(f'🔴 ALTA: intervenir en {nombre} ({valor:.1f})')
            elif valor > 2.5:
                recomendaciones.append(f'🟡 MEDIA: monitorear {nombre} ({valor:.1f})')

        if not recomendaciones:
            return '✅ No se requieren intervenciones inmediatas'

        return ' | '.join(recomendaciones[:3])

    def _calcular_iep(self, dims_reales: Dict[str, float]) -> float:
        """Calcula el IEP a partir de dimensiones reales."""
        if not dims_reales:
            return 0.0

        valores = []
        for valor in dims_reales.values():
            try:
                if valor is None:
                    continue
                valores.append(float(valor))
            except (TypeError, ValueError):
                continue

        return sum(valores) / len(valores) if valores else 0.0

    def calcular_iei(
        self,
        antes: Dict[str, float],
        despues: Dict[str, float],
        proyectado: Dict[str, float]
    ) -> Dict:
        """
        Índice Efectividad Intervención (IEI)
        """
        delta_obs = antes.get('igr', 0) - despues.get('igr', 0)
        delta_proy = antes.get('igr', 0) - proyectado.get('igr', 0)

        if delta_proy <= 0:
            return {
                'iei': 0.0,
                'clasificacion': 'BAJO',
                'recomendacion': 'La intervención no tuvo efecto esperado',
                'delta_igr_observado': round(delta_obs, 4),
                'delta_igr_proyectado': round(delta_proy, 4)
            }

        iei = delta_obs / delta_proy

        if iei > 1.5:
            clasificacion = 'SUPERIOR'
            recomendacion = '✅ Superó ampliamente las expectativas'
        elif iei > 1.0:
            clasificacion = 'ESPERADO'
            recomendacion = '✅ Cumplió con lo esperado'
        elif iei > 0.5:
            clasificacion = 'BAJO'
            recomendacion = '⚠️ No cumplió las expectativas'
        else:
            clasificacion = 'MUY BAJO'
            recomendacion = '❌ Inefectiva, revisar estrategia'

        return {
            'iei': round(iei, 3),
            'clasificacion': clasificacion,
            'recomendacion': recomendacion,
            'delta_igr_observado': round(delta_obs, 4),
            'delta_igr_proyectado': round(delta_proy, 4)
        }

    def seguimiento_medidas(self, org_id: Optional[str] = None) -> Dict:
        """Seguimiento de medidas de intervención (simplificado)"""
        # En producción, vendría de la base de datos
        return {
            'medidas_en_curso': 0,
            'medidas_completadas': 0,
            'medidas_pendientes': 0,
            'iei_promedio': 0.0
        }

    def resumen_ejecutivo_cc(self, cc_id: str, org_id: Optional[str] = None) -> Dict:
        """
        Resumen ejecutivo para un CC específico.
        """
        briefing = self.briefing_pre_visita(cc_id, org_id)
        if 'error' in briefing:
            return briefing

        return {
            'cc_id': briefing['cc_id'],
            'igr': briefing['igr'],
            'iep': briefing['iep'],
            'n_agentes': briefing['n_agentes'],
            'riesgo_alto': len(briefing.get('dimensiones_riesgo_alto', [])),
            'alerta': len(briefing.get('dimensiones_alerta', [])),
            'recomendacion': briefing['recomendacion'],
            'dimensiones_criticas': briefing.get('dimensiones_criticas', [])[:3]
        }