# backend/app/core/abm/swarm/engine.py

import random
import numpy as np
from typing import List, Dict, Any, Optional
from .trabajador_adapter import TrabajadorAdapter
from ..voxmi_ml_abm_v2 import (
    AgenteTrabajador,
    NucleoDinamico,
    GeneradorDimensiones,
    semaforo_individual,
    UMBRAL_IEP_VA,
    UMBRAL_IEP_AR,
)
from app.core.abm.constantes import (
    IGR_REFERENCIA, IGR_ALERTA, IGR_CRITICO
)
from app.core.abm.swarm.state import clasificar_estado
from app.core.abm.ml_inference import get_ml_parameters, get_pesos_iep
from app.core.abm.pesos_personalizacion import personalizar_pesos
from app.core.abm.interaccion import CoeficientesInteraccion, procesar_interacciones_cc


class SimulationEngine:
    """
    Motor de simulación basado en agentes (ABM) para VoxMi.
    """

    def __init__(self, adapter: TrabajadorAdapter = None):
        self.adapter = adapter or TrabajadorAdapter()
        self.organizacion_id = None
        self.agentes: List[AgenteTrabajador] = []
        self.agentes_by_id: Dict[str, Any] = {}
        self.mes_actual = 0
        self.nucleo: Optional[NucleoDinamico] = None
        self.seed: int = 101
        self._generador_dimensiones = GeneradorDimensiones(rng=np.random.default_rng(self.seed))

        self.p_base_default = 0.012618
        self.alpha0_default = -4.37
        self.iep_max_baseline = None
        self.iep_org_baseline = None
        self._consec_alerta = 0
        self._primera_alerta = None
        self.detecta = False
        self.rde_medio = 1.0
        self.p50_igr0 = 0.0
        self.p75_igr0 = 0.0
        self.p90_igr0 = 0.0
        self.eventos_totales: int = 0
        # Acumulado de licencias en toda la simulación
        # [EVIDENCIA DIRECTA] 2026-07-08
        self.n_agentes_r3_r4: int = 0
        self.n_agentes_alerta: int = 0

    def _init_nucleo(self):
        rng = np.random.default_rng(self.seed)
        self.nucleo = NucleoDinamico(rng=rng)
        print(f"[ENGINE] NucleoDinamico inicializado con seed={self.seed}")

    def inicializar(self, org_id: str = None, seed: int = 101,
                    p_base: Optional[float] = None,
                    alpha0: Optional[float] = None):
        self.seed = seed
        self._init_nucleo()

        if p_base is not None:
            self.p_base_default = p_base
        if alpha0 is not None:
            self.alpha0_default = alpha0

        if org_id:
            self.organizacion_id = org_id
        else:
            self.organizacion_id = self.adapter.obtener_organizacion_default()

        trabajadores_data = self.adapter.cargar_empresa(self.organizacion_id)
        self.agentes = []
        self._inicializar_agentes_trabajadores(trabajadores_data, p_base=self.p_base_default, alpha0=self.alpha0_default)

        # Índice para acceso O(1) por trabajador_id
        # Usado por actualizar_dims_desde_micropulso()
        self.agentes_by_id = {
            a.id: a for a in self.agentes
        }

        self._calcular_baseline()

        print(f"[ENGINE] Inicializado con {len(self.agentes)} agentes (AgenteTrabajador)")

    def _inicializar_agentes_trabajadores(self, trabajadores_data: List[Dict], p_base: float, alpha0: float):
        """Inicializa AgenteTrabajador con parámetros ML personalizados Y DIMENSIONES INDIVIDUALES."""
        
        # 1. Obtener dimensiones por centro (fallback)
        dims_por_centro = self.adapter.obtener_dimensiones_por_centro(self.organizacion_id)
        
        # 2. ============================================================
        #    NUEVO: Cargar dimensiones INDIVIDUALES por trabajador
        #    ============================================================
        dims_individuales = self.adapter.cargar_dimensiones_individuales(self.organizacion_id)
        print(f"[ENGINE] Dimensiones individuales cargadas: {len(dims_individuales)} trabajadores")
        # ============================================================
        
        # 3. Obtener ML Parameters
        try:
            ml_params = get_ml_parameters(organizacion_id=self.organizacion_id)
            # Acceso directo a los atributos del dataclass MLParameters
            pesos_iep_ml = ml_params.pesos_iep
            p_base_ml = ml_params.p_base
            alpha0_ml = ml_params.alpha0
            beta_ml = ml_params.beta
            print(f"[ENGINE] Parámetros ML cargados (versión {ml_params.version}, β={beta_ml:.3f})")
            print(f"[ENGINE] Calibración cargada: p_base={p_base_ml:.4f}, alpha0={alpha0_ml:.6f}")
        except Exception as e:
            print(f"[ENGINE] Error cargando ML parameters: {e}")
            pesos_iep_ml = get_pesos_iep()
            p_base_ml = p_base
            alpha0_ml = alpha0
            beta_ml = 0.0

        # Inicializar pesos_iep con el valor de ML o el valor por defecto
        pesos_iep = pesos_iep_ml

        # 4. Personalizar pesos si es necesario (usar pesos_iep_ml como base)
        try:
            # Cargar DataFrame CEAL-SM y dotación desde el adaptador
            df_ceal = self.adapter.cargar_ceal_sm_dataframe(self.organizacion_id)
            dotacion_total = self.adapter.obtener_dotacion_total(self.organizacion_id)

            if not df_ceal.empty and dotacion_total > 0:
                resultado_personalizacion = personalizar_pesos(
                    df_ceal=df_ceal,
                    pesos_base=pesos_iep_ml,
                    dotacion=dotacion_total
                )
                pesos_iep = resultado_personalizacion.pesos_finales
                print(f"[ENGINE] Pesos IEP personalizados aplicados (beta={resultado_personalizacion.beta:.2f}, nivel={resultado_personalizacion.nivel_confianza})")
            else:
                print("[ENGINE] No hay suficientes datos CEAL-SM o dotación para personalizar pesos. Usando pesos ML base.")
        except Exception as e:
            print(f"[ENGINE] Error personalizando pesos: {e}")

        # 5. Calcular dimensiones promedio por centro (fallback)
        dims_promedio = self._calcular_dims_promedio(dims_por_centro)

        # 6. Generador de dimensiones con seed
        generador = GeneradorDimensiones(rng=np.random.default_rng(self.seed))

        # 7. Inicializar agentes con MLParameters y dimensiones individuales
        agentes_con_dims_individuales = 0
        agentes_con_fallback = 0

        for idx, trabajador in enumerate(trabajadores_data):
            centro_id = trabajador.get("centro_id", "")
            perfil = trabajador.get("perfil", "oficina")
            carga_base = trabajador.get("carga_base", 0.5)
            trabajador_id = trabajador.get("trabajador_id", "")
            # ============================================================
            # NUEVO: Intentar usar dimensiones INDIVIDUALES
            # ============================================================
            dims_reales = dims_individuales.get(trabajador_id, None)

            if dims_reales is not None:
                agentes_con_dims_individuales += 1
                if agentes_con_dims_individuales <= 3:
                    print(f"[ENGINE] ✅ Trabajador {trabajador_id[:8]}... usando dimensiones individuales")
            else:
                # Fallback: usar dimensiones del centro
                dims_reales = dims_por_centro.get(centro_id, dims_promedio) if dims_por_centro else generador.generar(perfil)
                agentes_con_fallback += 1
                if agentes_con_fallback <= 3:
                    print(f"[ENGINE] ⚠️ Fallback: Trabajador {trabajador_id[:8] if trabajador_id else 'sin_id'}... usando dimensiones de centro")
            # ============================================================

            # Calcular eta_i (heterogeneidad individual)
            eta_i = float(self.nucleo.rng.normal(0.0, self.nucleo.sigma_tau))

            # Crear rng individual para el agente
            rng_agente = np.random.default_rng(self.seed + idx)

            # Crear agente con dimensiones individuales
            agente = AgenteTrabajador(
                id_agente=trabajador.get("id_agente", ""),
                perfil=perfil,
                carga_base=carga_base,
                generador_dimensiones=generador,
                p_base=p_base_ml,
                alpha0=alpha0_ml,
                centro_id=centro_id,
                centro_nombre=trabajador.get("centro_nombre", ""),
                pesos_iep=pesos_iep,
                dims_reales=dims_reales,  # <-- AHORA dimensiones INDIVIDUALES
                rng=rng_agente,
                eta_i=eta_i,
                ml_params=ml_params if 'ml_params' in locals() else None
            )
            self.agentes.append(agente)

        print(f"[ENGINE] Agentes inicializados: {len(self.agentes)}")
        print(f"[ENGINE]   - Con dimensiones individuales: {agentes_con_dims_individuales}")
        print(f"[ENGINE]   - Con fallback (dimensiones de centro): {agentes_con_fallback}")

    def _calcular_dims_promedio(self, dims_por_centro: Dict) -> Dict[str, float]:
        """Calcula dimensiones promedio de todos los centros."""
        if not dims_por_centro:
            return self._generar_dimensiones_defecto()

        dims_acum = {}
        count = 0
        for dims in dims_por_centro.values():
            count += 1
            for dim, valor in dims.items():
                dims_acum[dim] = dims_acum.get(dim, 0) + valor

        return {k: v / count for k, v in dims_acum.items()}

    def _generar_dimensiones_defecto(self) -> Dict[str, float]:
        """Genera dimensiones por defecto para todos los centros."""
        dims_defecto = {
            'CT': 2.5, 'EM': 2.5, 'DP': 2.5, 'RC': 2.5,
            'CR': 2.5, 'QL': 2.5, 'CM': 2.5, 'IT': 2.5,
            'TV': 2.5, 'CJ': 2.5, 'VU': 2.5, 'VA': 2.5
        }
        return dims_defecto

    def _calcular_baseline(self):
        if not self.agentes:
            self.iep_max_baseline = 0.0
            self.iep_org_baseline = 0.0
            return

        iep_max_values = []
        iep_org_values = []

        # Backup de estado
        agentes_backup = []
        for a in self.agentes:
            agentes_backup.append({
                'irc':                a.irc,
                'ira':                a.ira,
                'dims':               a.dims_reales.copy()
                                      if a.dims_reales else {},
                # Historiales — se contaminan en la simulación
                # de baseline y deben restaurarse
                # [EVIDENCIA DIRECTA] 2026-07-09
                'hist_irc':           list(getattr(
                                          a, 'hist_irc', [])),
                'hist_igr':           list(getattr(
                                          a, 'hist_igr', [])),
                'hist_iep':           list(getattr(
                                          a, 'hist_iep', [])),
                'hist_ira_quincenas': list(getattr(
                                          a, 'hist_ira_quincenas', [])),
                # Estado R1-R5 — también se contamina
                'estado_r5':          getattr(
                                          a, 'estado_r5', None),
                'tendencia':          getattr(
                                          a, 'tendencia', 'ESTABLE'),
                'delta_igr':          getattr(
                                          a, 'delta_igr', 0.0),
                'subtipo_r3':         getattr(
                                          a, 'subtipo_r3', None),
            })

        # Simular 3 meses sin mitigación
        for mes in range(1, 4):
            for agente in self.agentes:
                if self.nucleo is not None:
                    agente.actualizar(mes, mitigacion=0.0, incluir_va=True)

            ieps = []
            for a in self.agentes:
                if a.dims_reales:
                    try:
                        ieps.append(self._calcular_iep(a.dims_reales))
                    except:
                        ieps.append(0.0)
                else:
                    ieps.append(0.0)

            iep_max = max(ieps) if ieps else 0.0
            iep_org = sum(ieps) / len(ieps) if ieps else 0.0
            iep_max_values.append(iep_max)
            iep_org_values.append(iep_org)

        # Restaurar estado
        for i, a in enumerate(self.agentes):
            if i < len(agentes_backup):
                bk = agentes_backup[i]
                a.irc               = bk['irc']
                a.ira               = bk['ira']
                a.dims_reales       = bk['dims']
                # Restaurar historiales
                # [EVIDENCIA DIRECTA] 2026-07-09
                a.hist_irc          = bk['hist_irc']
                a.hist_igr          = bk['hist_igr']
                a.hist_iep          = bk['hist_iep']
                a.hist_ira_quincenas = bk['hist_ira_quincenas']
                # Restaurar estado R1-R5
                a.estado_r5         = bk['estado_r5']
                a.tendencia         = bk['tendencia']
                a.delta_igr         = bk['delta_igr']
                a.subtipo_r3        = bk['subtipo_r3']

        # Calcular percentiles IGR0 internos de la organización
        # [EVIDENCIA DIRECTA] 2026-07-05 — CEO aprobado
        # Usados para clasificación relativa R0-R3 en swarm
        # Se calculan sobre IGR0 POST-restore (estado real de agentes)
        igr0_valores = []
        for a in self.agentes:
            if self.nucleo is not None:
                igr_agente = self.nucleo.calcular_igr(a.irc, a.ira)
            else:
                igr_agente = 0.0
            igr0_valores.append(igr_agente)

        if len(igr0_valores) >= 4:
            igr0_arr = np.array(igr0_valores)
            self.p50_igr0 = float(np.percentile(igr0_arr, 50))
            self.p75_igr0 = float(np.percentile(igr0_arr, 75))
            self.p90_igr0 = float(np.percentile(igr0_arr, 90))
        else:
            # Fallback si hay muy pocos agentes
            self.p50_igr0 = 0.0
            self.p75_igr0 = 0.0
            self.p90_igr0 = 0.0

        self.iep_max_baseline = sum(iep_max_values) / len(iep_max_values) if iep_max_values else 0.0
        self.iep_org_baseline = sum(iep_org_values) / len(iep_org_values) if iep_org_values else 0.0

    def tick(self, factor_deterioro: float = 0.0, mitigacion: float = 0.0):
        self.mes_actual += 1

        # === INTERACCIONES ENTRE AGENTES ===
        # Agrupar por centro de costo
        agentes_por_cc = {}
        for agente in self.agentes:
            agentes_por_cc.setdefault(agente.centro_id, []).append(agente)

        # Calcular CT_CC_norm
        ct_values = [a.dims_reales.get('CT', 0) for a in self.agentes if a.dims_reales]
        ct_cc_norm = min(1.0, (sum(ct_values) / len(ct_values) / 4.0)) if ct_values else 0.5

        # Procesar interacciones
        coeficientes = CoeficientesInteraccion()
        for agentes_cc in agentes_por_cc.values():
            if len(agentes_cc) >= 2:
                procesar_interacciones_cc(agentes_cc, coeficientes, ct_cc_norm)
        # === FIN INTERACCIONES ===

        # Actualizar cada agente
        for agente in self.agentes:
            if self.nucleo:
                resultado = agente.actualizar(
                    self.mes_actual,
                    mitigacion=mitigacion)
                if resultado and resultado.get('licencia'):
                    self.eventos_totales += 1

                igr_tick = float(
                    0.65 * agente.irc + 0.35 * agente.ira)
                estado_r5, info_r5 = clasificar_estado(
                    iep=agente.iep,
                    igr=igr_tick,
                    estado_anterior=getattr(
                        agente, 'estado_r5', None),
                    hist_igr=getattr(
                        agente, 'hist_igr', []),
                    hist_iep=getattr(
                        agente, 'hist_iep', []),
                )
                agente.estado_r5  = estado_r5
                agente.tendencia  = info_r5['tendencia']
                agente.delta_igr  = info_r5['delta_igr']
                agente.subtipo_r3 = info_r5['subtipo_r3']

        self.n_agentes_r3_r4 = sum(
            1 for a in self.agentes
            if getattr(a, 'estado_r5', 'R1_NORMAL')
            in ['R3_SEDIMENTANDO', 'R4_NORMATIVO',
                'R4_NORMATIVO_CRITICO']
        )
        self.n_agentes_alerta = sum(
            1 for a in self.agentes
            if getattr(a, 'tendencia', 'ESTABLE')
            == 'ASCENDENTE'
        )

    def actualizar_dims_desde_micropulso(
        self,
        trabajador_id: str,
        dimension: str,
        valor_percibido: float,
        mes: int
    ) -> bool:
        """
        Actualiza dims_micropulso de un agente desde
        la respuesta real de un micropulso.

        La capa CEAL-SM (dims_reales) NO se modifica —
        trazabilidad garantizada.

        [EVIDENCIA DIRECTA] 2026-07-08 — Bloque B
        Protocolo ODD: capa separada micropulso vs CEAL-SM

        Returns: True si el agente fue encontrado y
                 actualizado, False si no existe.
        """
        agente = self.agentes_by_id.get(trabajador_id)
        if agente is None:
            return False

        # Normalizar valor a escala [0,4] CEAL-SM
        # El micropulso viene en escala 1-5 (Likert)
        # → convertir a escala CEAL-SM 0-4
        valor_normalizado = max(0.0, min(4.0,
            float(valor_percibido) - 1.0))

        if dimension not in agente.dims_micropulso:
            agente.dims_micropulso[dimension] = {}

        agente.dims_micropulso[dimension][mes] = \
            valor_normalizado

        return True

    def get_dims_micropulso_org(self) -> Dict[str, Any]:
        """
        Retorna resumen de micropulsos activos en la org.
        Para el dashboard de trayectoria.
        """
        resumen = {}
        for agente in self.agentes:
            if agente.dims_micropulso:
                resumen[agente.id] = {
                    'n_dims': len(agente.dims_micropulso),
                    'dims': list(agente.dims_micropulso.keys()),
                    'n_meses': {
                        d: len(v)
                        for d,v in agente.dims_micropulso.items()
                    }
                }
        return resumen

    def _detectar_dynor(self):
        """Detecta DYNOR (deterioro organizacional)."""
        if not (9 <= self.mes_actual <= 21):
            return
        if not self.agentes:
            return

        ieps = []
        for a in self.agentes:
            if a.dims_reales:
                try:
                    ieps.append(self._calcular_iep(a.dims_reales))
                except:
                    ieps.append(0.0)
            else:
                ieps.append(0.0)

        iep_max = max(ieps) if ieps else 0.0
        iep_org = sum(ieps) / len(ieps) if ieps else 0.0

        # Calcular RDE (Ratio de Dilución Espacial)
        if iep_org > 0:
            rde = iep_max / iep_org
            self.rde_medio = (self.rde_medio + rde) / 2

    def get_estado_actual(self) -> Dict[str, Any]:
        """
        Obtiene el estado actual de la simulación.
        Incluye clasificación de estados de agentes basada en IGR (dinámico).
        """
        if not self.agentes:
            return {
                "organizacion_id": self.organizacion_id,
                "mes_actual": self.mes_actual,
                "agentes": [],
                "iep_global": 0,
                "igr_global": 0
            }

        agentes_dict = []
        ieps = []
        igrs = []
        ircs = []
        iras = []

        for a in self.agentes:
            # Obtener IEP del agente directamente
            iep = getattr(a, 'iep', 0.0)
            ieps.append(iep)

            # Calcular IGR desde el núcleo
            if self.nucleo:
                igr = self.nucleo.calcular_igr(a.irc, a.ira)
            else:
                igr = 0.0
            igrs.append(igr)

            ircs.append(a.irc)
            iras.append(a.ira)

            # Calcular probabilidad de evento
            if self.nucleo:
                try:
                    p_evento = self.nucleo.calcular_probabilidad_evento(
                        igr,
                        a.hist_irc if hasattr(a, 'hist_irc') else [],
                        a.hist_ira_quincenas if hasattr(a, 'hist_ira_quincenas') else [],
                        self.nucleo.alpha0,
                        a.eta_i if hasattr(a, 'eta_i') else 0.0
                    )
                except Exception as e:
                    agente_id = getattr(a, 'id', getattr(a, 'id_agente', 'desconocido'))
                    print(f"Error al calcular p_evento para agente {agente_id}: {e}")
                    p_evento = 0.0
            else:
                p_evento = 0.0

            # ============================================================
            # CLASIFICACIÓN DE ESTADO DEL AGENTE BASADA EN IGR (DINÁMICO)
            # ============================================================
            # R0_ESTABLE: IGR bajo, sin riesgo
            # R1_ALERTA: IGR en zona de alerta
            # R2_CONTAGIO: IGR en zona de riesgo
            # R3_SEDIMENTANDO: IGR en zona crítica
            # ============================================================

            # CAPA 2 — estado relativo a la organización
            # [EVIDENCIA DIRECTA] 2026-07-05 — CEO aprobado
            # P50/P75/P90 calculados en _calcular_baseline()
            if igr > self.p90_igr0 and self.p90_igr0 > 0:
                estado_relativo = 'R3_CRITICO'
            elif igr > self.p75_igr0 and self.p75_igr0 > 0:
                estado_relativo = 'R2_ALERTA'
            elif igr > self.p50_igr0 and self.p50_igr0 > 0:
                estado_relativo = 'R1_VIGILANCIA'
            else:
                estado_relativo = 'R0_ESTABLE'

            # CAPA 1 — estado absoluto nacional §8.3 v1.2
            if igr >= IGR_CRITICO:
                estado_nacional = 'CRITICO'
            elif igr >= IGR_ALERTA:
                estado_nacional = 'ALERTA'
            elif igr >= IGR_REFERENCIA:
                estado_nacional = 'VIGILANCIA'
            else:
                estado_nacional = 'NORMAL'

            # CAPA 3 — R1-R5 con componente dinámico
            # Lee estado calculado en tick()
            # [EVIDENCIA DIRECTA] 2026-07-08
            estado_r5  = getattr(a, 'estado_r5',  'R1_NORMAL')
            tendencia  = getattr(a, 'tendencia',   'ESTABLE')
            delta_igr  = getattr(a, 'delta_igr',   0.0)
            subtipo_r3 = getattr(a, 'subtipo_r3',  None)

            agente_id = getattr(a, 'id', getattr(a, 'id_agente', 'desconocido'))

            agentes_dict.append({
                'id': agente_id,
                'centro_costo_id': a.centro_id,
                'perfil': a.perfil,
                'rc': round(a.irc, 6),
                'ra': round(a.ira, 6),
                'igr': round(igr, 6),
                'iep': round(iep, 4),
                'prob_evento': round(p_evento, 6),
                'estado': estado_relativo,           # R0-R3 relativo org
                'estado_nacional': estado_nacional,  # NORMAL/VIGILANCIA/ALERTA/CRÍTICO
                'igr0_p50_org': round(self.p50_igr0, 4),
                'igr0_p75_org': round(self.p75_igr0, 4),
                'igr0_p90_org': round(self.p90_igr0, 4),
                'estado_r5':   estado_r5,
                'tendencia':   tendencia,
                'delta_igr':   delta_igr,
                'subtipo_r3':  subtipo_r3,
            })

        # Calcular promedios globales
        iep_promedio = sum(ieps) / len(ieps) if ieps else 0.0
        igr_promedio = sum(igrs) / len(igrs) if igrs else 0.0
        rc_promedio = sum(ircs) / len(ircs) if ircs else 0.0
        ra_promedio = sum(iras) / len(iras) if iras else 0.0

        return {
            "organizacion_id": self.organizacion_id,
            "mes_actual": self.mes_actual,
            "agentes": agentes_dict,
            "iep_global": round(iep_promedio, 3),
            "igr_global": round(igr_promedio, 3),
            "rc_global": round(rc_promedio, 3),
            "ra_global": round(ra_promedio, 3),
            "total_agentes": len(agentes_dict)
        }

    def reset(self):
        """Reinicia la simulación."""
        self.mes_actual = 0
        self.rde_medio = 1.0
        self._consec_alerta = 0
        self._primera_alerta = None
        self.detecta = False

        trabajadores_data = self.adapter.cargar_empresa(self.organizacion_id)
        self._inicializar_agentes_trabajadores(trabajadores_data, p_base=self.p_base_default, alpha0=self.alpha0_default)
        self._calcular_baseline()

    def aplicar_factores(self, factores: dict):
        """Aplica factores de intervención a los agentes."""
        for agente in self.agentes:
            pass  # Implementar según necesidad
