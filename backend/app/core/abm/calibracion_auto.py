# backend/app/core/abm/calibracion_auto.py
"""
Calibrador Automático VoxMi
============================
Implementa calibración según Memoria Técnica Capítulo 5.

Correcciones Sprint 11:
- p_obs calculado desde licencias SM, no desde respuestas CEAL (MT 5.1)
- Proxy sectorial: p_base_mensual directo sin multiplicidad (MT 4.4)
- Pesos IEP: escala proporcional basada en tasa de respuesta CEAL
- w para p_base: basado en persona-meses (MT 5.1)
"""

import numpy as np
from typing import Dict, Optional
import uuid
from datetime import datetime
import logging

logger = logging.getLogger(__name__)


class CalibradorAutomatico:
    """
    Implementa calibración automática según Memoria Técnica Capítulo 5.
    
    Dos procesos independientes:
    1. Pesos IEP: activación por tasa de respuesta CEAL (≥50% mínimo)
    2. p_base: combinación de licencias SM + proxy sectorial (MT 5.1)
    """
    
    ALPHA_MIN = -20.0
    ALPHA_MAX = 5.0
    MAX_ITERACIONES = 50
    PRECISION = 0.001
    
    def __init__(self, db):
        self.db = db
    
    # =========================================================================
    # MÉTODO PRINCIPAL
    # =========================================================================
    
    def calibrar_organizacion(
        self, 
        org_id: str, 
        forzar_recalibracion: bool = False
    ) -> Dict:
        """Calibración completa de una organización."""
        
        if not forzar_recalibracion:
            calibracion_existente = self._obtener_calibracion_valida(org_id)
            if calibracion_existente:
                logger.info(f"Usando calibración existente para org {org_id}")
                return calibracion_existente
        
        # 1. Obtener datos de la organización
        cursor = self.db.cursor()
        cursor.execute("""
            SELECT id, razon_social, rubro, dotacion_referencia
            FROM organizacion
            WHERE id = ?
        """, (org_id,))
        
        org = cursor.fetchone()
        if not org:
            raise ValueError(f"Organización {org_id} no encontrada")
        
        org_dict = {
            'id': org[0],
            'razon_social': org[1],
            'rubro': org[2],
            'dotacion_referencia': org[3]
        }
        
        dotacion = org_dict['dotacion_referencia']
        
        # 2. Obtener proxy sectorial (MT 4.4)
        p_proxy = self._obtener_proxy_sectorial(org_dict['rubro'])
        
        # 3. Determinar tasa de respuesta CEAL
        n_personas = self._obtener_n_personas_ceal(org_id)
        tasa_ceal = n_personas / dotacion if dotacion > 0 else 0.0
        
        # 4. Calcular peso de datos locales para IEP
        peso_locales = self._calcular_peso_locales(n_personas, dotacion)
        
        # 5. Calcular p_base (MT 5.1)
        p_obs = self._calcular_p_obs(org_id)
        persona_meses = dotacion * 12
        
        if p_obs is not None:
            w = self._calcular_w(persona_meses)
            p_base = (1 - w) * p_obs + w * p_proxy
            fuente_p_obs = 'licencias_sm'
            nivel_confiabilidad = self._determinar_confiabilidad_por_pm(persona_meses)
        else:
            p_base = p_proxy
            w = 1.0
            fuente_p_obs = 'proxy_sectorial'
            nivel_confiabilidad = "MÍNIMA"
        
        # 6. Bisección para alpha0
        eventos_esperados = p_proxy * persona_meses
        
        alpha0 = self._biseccion_alpha0(
            p_base=p_base,
            persona_meses=persona_meses,
            eventos_esperados=eventos_esperados,
            dotacion_referencia=dotacion
        )
        
        # 7. Guardar calibración
        calibracion_data = {
            'organizacion_id': org_id,
            'p_base': p_base,
            'alpha0': alpha0,
            'nivel_confiabilidad': nivel_confiabilidad,
            'peso_w': w,
            'peso_locales_iep': peso_locales,
            'tasa_ceal': tasa_ceal,
            'persona_meses': persona_meses,
            'licencias_ajustadas': int(eventos_esperados),
            'p_obs': p_obs if p_obs else 0.0,
            'proxy_utilizado': p_proxy,
            'fuente_proxy': 'referencia_proxy_sectorial',
            'fuente_p_obs': fuente_p_obs
        }
        
        self._guardar_calibracion(org_id, calibracion_data)
        
        logger.info(f"Calibración OK para {org_id}: p_base={p_base:.4f}, alpha0={alpha0:.4f}, "
                     f"peso_locales={peso_locales:.0%}, conf={nivel_confiabilidad}")
        return calibracion_data
    
    # =========================================================================
    # PROXY SECTORIAL (MT 4.4)
    # =========================================================================
    
    def _obtener_proxy_sectorial(self, rubro: str) -> float:
        """
        Obtiene p_base_mensual directo del sector.
        MT 4.4: sin multiplicidad ni factor_riesgo adicional.
        """
        cursor = self.db.cursor()
        cursor.execute("""
            SELECT p_base_mensual
            FROM referencia_proxy_sectorial
            WHERE sector_id = ?
        """, (rubro,))
        
        proxy_ref = cursor.fetchone()
        
        if not proxy_ref or not proxy_ref[0]:
            logger.warning(f"No se encontró proxy para rubro '{rubro}', usando default")
            return 0.010
        
        p_proxy = proxy_ref[0]
        logger.debug(f"p_proxy={p_proxy:.6f} (rubro={rubro})")
        return p_proxy
    
    # =========================================================================
    # PESOS IEP: ACTIVACIÓN POR TASA DE RESPUESTA CEAL
    # =========================================================================
    
    def _obtener_n_personas_ceal(self, org_id: str) -> int:
        """Obtiene número de personas que respondieron CEAL-SM"""
        cursor = self.db.cursor()
        cursor.execute("""
            SELECT COALESCE(SUM(n_respuestas), 0)
            FROM ceal_sm_aplicacion
            WHERE organizacion_id = ?
        """, (org_id,))
        result = cursor.fetchone()
        return result[0] if result else 0
    
    def _calcular_peso_locales(self, n_personas: int, dotacion: int) -> float:
        """
        Calcula el peso de los datos locales para IEP.
        
        Escala proporcional basada en tasa de respuesta:
        - ≥80%: 100% datos locales
        - 70-79%: 75% datos locales
        - 60-69%: 50% datos locales
        - 50-59%: 25% datos locales
        - <50%: 0% datos locales
        
        Fundamento estadístico:
        Error muestral ≤5.8% con tasa ≥80% (95% confianza, p=0.5)
        Error >8.5% con tasa <50%
        """
        if dotacion <= 0 or n_personas <= 0:
            return 0.0
        
        tasa = n_personas / dotacion
        
        if tasa >= 0.80:
            peso = 1.0
        elif tasa >= 0.70:
            peso = 0.75
        elif tasa >= 0.60:
            peso = 0.50
        elif tasa >= 0.50:
            peso = 0.25
        else:
            peso = 0.0
        
        logger.debug(f"Peso locales IEP: {peso:.2f} (tasa={tasa:.1%}, n={n_personas}, N={dotacion})")
        return peso
    
    # =========================================================================
    # P_BASE: LICENCIAS SM + PROXY (MT 5.1)
    # =========================================================================
    
    def _calcular_p_obs(self, org_id: str) -> Optional[float]:
        """
        Calcula p_obs a partir de licencias médicas.
        MT 5.1: p_obs = licencias_sm / persona_meses
        
        Retorna None si no hay datos de licencias.
        """
        cursor = self.db.cursor()
        
        # Obtener días perdidos por siniestralidad (proxy de licencias)
        cursor.execute("""
            SELECT COALESCE(SUM(dias_perdidos), 0)
            FROM datos_siniestralidad_empresa
            WHERE organizacion_id = ?
        """, (org_id,))
        
        result = cursor.fetchone()
        dias_perdidos = result[0] if result else 0
        
        if dias_perdidos == 0:
            logger.debug(f"Sin datos de licencias para org {org_id}")
            return None
        
        # Obtener dotación para persona-meses
        cursor.execute("SELECT dotacion_referencia FROM organizacion WHERE id = ?", (org_id,))
        org = cursor.fetchone()
        dotacion = org[0] if org else 1
        
        persona_meses = dotacion * 12
        p_obs = dias_perdidos / persona_meses if persona_meses > 0 else None
        
        if p_obs is not None:
            p_obs = max(0.001, min(0.050, p_obs))
        
        logger.debug(f"p_obs={p_obs:.4f} (dias_perdidos={dias_perdidos}, pm={persona_meses})" if p_obs else "p_obs=None")
        return p_obs
    
    def _calcular_w(self, persona_meses: int) -> float:
        """
        Calcula w para p_base según MT 5.1.
        w = peso del proxy sectorial.
        """
        if persona_meses >= 2000:
            return 0.15
        elif persona_meses >= 1000:
            return 0.40
        elif persona_meses >= 500:
            return 0.60
        else:
            return 0.80
    
    def _determinar_confiabilidad_por_pm(self, persona_meses: int) -> str:
        """Nivel de confiabilidad según persona-meses (MT 5.1)"""
        if persona_meses >= 2000:
            return "ALTA"
        elif persona_meses >= 1000:
            return "MEDIA"
        elif persona_meses >= 500:
            return "BAJA"
        else:
            return "MÍNIMA"
    
    # =========================================================================
    # BISECCIÓN ALPHA0
    # =========================================================================
    
    def _biseccion_alpha0(
        self, 
        p_base: float, 
        persona_meses: int, 
        eventos_esperados: float,
        dotacion_referencia: int
    ) -> float:
        """Bisección para encontrar alpha0"""
        a = self.ALPHA_MIN
        b = self.ALPHA_MAX
        alpha_optimo = 0.0
        
        logger.info(f"Bisección: p_base={p_base:.4f}, eventos_esp={eventos_esperados:.1f}")
        
        for iteracion in range(self.MAX_ITERACIONES):
            c = (a + b) / 2
            eventos_sim_c = self._simular_eventos(p_base, c, dotacion_referencia, persona_meses)
            error = abs(eventos_sim_c - eventos_esperados) / max(eventos_esperados, 1)
            
            if error < self.PRECISION:
                alpha_optimo = c
                break
            
            if eventos_sim_c > eventos_esperados:
                b = c
            else:
                a = c
        
        if alpha_optimo == 0.0:
            alpha_optimo = (a + b) / 2
        
        logger.info(f"Alpha0={alpha_optimo:.4f}")
        return alpha_optimo
    
    def _simular_eventos(
        self, 
        p_base: float, 
        alpha0: float, 
        dotacion_referencia: int, 
        persona_meses: int
    ) -> float:
        """Simula eventos con modelo simplificado"""
        p_efectiva = p_base * np.exp(alpha0)
        p_efectiva = max(0.001, min(0.05, p_efectiva))
        eventos = p_efectiva * persona_meses
        
        if dotacion_referencia > 100:
            eventos *= 0.95
        
        return eventos
    
    # =========================================================================
    # PERSISTENCIA
    # =========================================================================
    
    def _obtener_calibracion_valida(self, org_id: str) -> Optional[Dict]:
        """Obtiene calibración existente"""
        cursor = self.db.cursor()
        cursor.execute("""
            SELECT organizacion_id, p_base, alpha0, nivel_confiabilidad,
                   peso_w, persona_meses, licencias_ajustadas, p_obs,
                   proxy_utilizado, fuente_proxy, fecha_calibracion
            FROM calibracion
            WHERE organizacion_id = ?
            ORDER BY fecha_calibracion DESC
            LIMIT 1
        """, (org_id,))
        
        row = cursor.fetchone()
        
        if row:
            return {
                'organizacion_id': row[0],
                'p_base': row[1],
                'alpha0': row[2],
                'nivel_confiabilidad': row[3],
                'peso_w': row[4],
                'persona_meses': row[5],
                'licencias_ajustadas': row[6],
                'p_obs': row[7],
                'proxy_utilizado': row[8],
                'fuente_proxy': row[9],
                'fecha_calibracion': row[10]
            }
        
        return None
    
    def _guardar_calibracion(self, org_id: str, datos: Dict) -> None:
        """Guarda calibración en BD"""
        cursor = self.db.cursor()
        
        cursor.execute("DELETE FROM calibracion WHERE organizacion_id = ?", (org_id,))
        
        nuevo_id = str(uuid.uuid4())
        ahora = datetime.utcnow().isoformat()
        
        cursor.execute("""
            INSERT INTO calibracion (
                id, organizacion_id, p_base, alpha0, nivel_confiabilidad,
                peso_w, persona_meses, licencias_ajustadas, p_obs,
                fuente_p_obs, proxy_utilizado, fuente_proxy, fecha_calibracion, created_at
            ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
        """, (
            nuevo_id, org_id, datos['p_base'], datos['alpha0'],
            datos['nivel_confiabilidad'], datos['peso_w'], datos['persona_meses'],
            datos['licencias_ajustadas'], datos['p_obs'], datos['fuente_p_obs'],
            datos['proxy_utilizado'], datos['fuente_proxy'], ahora, ahora
        ))
        
        self.db.commit()
        logger.info(f"Calibración guardada para org {org_id}")