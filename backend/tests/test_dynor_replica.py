# backend/tests/test_dynor_replica.py
"""
Test de replicación DYNOR con parámetros exactos del paper
"""

import sys
sys.path.insert(0, '.')

import numpy as np
import sqlite3
from app.core.abm.swarm.agent import Agente
from app.core.abm.swarm.engine import SimulationEngine
from app.core.abm.swarm.trabajador_adapter import TrabajadorAdapter

# ============================================================
# PARÁMETROS DYNOR
# ============================================================

GAMMA_C = 0.12
GAMMA_A = 0.20
ALPHA = 0.08
BETA = 0.10
FACTOR_DETERIORO_MAX = 0.60
N_MESES = 24
MES_INICIO_DYNOR = 9
MES_FIN_DYNOR = 21
DELTA_ALERTA = 0.05
N_CONSEC = 2

# Estructura OrgA del paper
CENTROS_DYNOR = [
    {'id': 'CC01', 'nombre': 'Centro A', 'carga_base': 0.45, 'dotacion': 15},
    {'id': 'CC02', 'nombre': 'Centro B', 'carga_base': 0.45, 'dotacion': 15},
    {'id': 'CC03', 'nombre': 'Centro C', 'carga_base': 0.75, 'dotacion': 50},
]

# Perfiles para cada centro
PERFILES_DYNOR = {
    'CC01': 'oficina',
    'CC02': 'callcenter',
    'CC03': 'terreno',
}

# Pesos DYNOR
PESOS_DYNOR = {
    "VU": 0.486, "RC": 0.418, "CJ": 0.403,
    "TV": 0.348, "CT": 0.346, "EM": 0.313, "QL": 0.287
}
SUMA_PESOS = sum(PESOS_DYNOR.values())


class AgenteDYNOR(Agente):
    """Agente con parámetros DYNOR"""
    
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.gamma_c = GAMMA_C
        self.gamma_a = GAMMA_A
        self.alpha = ALPHA
        self.beta = BETA
    
    def actualizar_rc(self, factor_deterioro: float):
        carga_cronica = self.carga_base + factor_deterioro * 0.40
        ruido = np.random.normal(0, 0.015)
        nuevo_rc = (1 - self.gamma_c) * self.rc + self.alpha * carga_cronica + self.beta * 0.02 + ruido
        self.rc = max(0.0, min(1.0, nuevo_rc))
    
    def actualizar_ra(self, factor_deterioro: float):
        carga_aguda = self.carga_base * 0.66 + factor_deterioro * 0.55
        ruido = np.random.normal(0, 0.025)
        nuevo_ra = (1 - self.gamma_a) * self.ra + self.alpha * carga_aguda + self.beta * 0.015 + ruido
        self.ra = max(0.0, min(1.0, nuevo_ra))
    
    def recalcular_iep(self, factor_deterioro: float = 0.0):
        # Perfil base (simplificado)
        base = self.perfil_base or {"VU": 1.7, "RC": 1.6, "CJ": 1.55, "TV": 1.75, "CT": 1.9, "EM": 1.65, "QL": 1.55}
        
        dimensiones = {}
        for dim, peso in PESOS_DYNOR.items():
            valor_base = base.get(dim, 1.8)
            
            if dim in ("CT", "CJ", "QL", "RC"):
                delta = self.rc * 2.0
            else:
                delta = self.rc * 1.2
            
            if dim in ("EM", "VU", "TV"):
                delta_a = self.ra * 2.5
            else:
                delta_a = self.ra * 0.8
            
            if dim in ("CT", "EM", "CJ", "VU"):
                delta_d = factor_deterioro * 1.2
            else:
                delta_d = factor_deterioro * 0.4
            
            valor = valor_base + delta + delta_a + delta_d
            dimensiones[dim] = max(1.0, min(5.0, valor))
        
        iep = sum(PESOS_DYNOR[d] * dimensiones[d] for d in PESOS_DYNOR) / SUMA_PESOS
        self.iep = max(1.0, min(5.0, iep))
        self.dimensiones = dimensiones


def crear_agentes_dynor():
    """Crea agentes según estructura DYNOR"""
    agentes = []
    agente_id = 0
    
    perfiles_base = {
        "oficina": {"VU": 1.45, "RC": 1.65, "CJ": 1.70, "TV": 1.50, "CT": 1.55, "EM": 1.40, "QL": 1.70},
        "callcenter": {"VU": 1.65, "RC": 1.55, "CJ": 1.50, "TV": 1.80, "CT": 1.85, "EM": 2.00, "QL": 1.50},
        "terreno": {"VU": 1.70, "RC": 1.60, "CJ": 1.55, "TV": 1.75, "CT": 1.90, "EM": 1.65, "QL": 1.55},
    }
    
    for centro in CENTROS_DYNOR:
        perfil = PERFILES_DYNOR[centro['id']]
        perfil_base = perfiles_base[perfil]
        
        for i in range(centro['dotacion']):
            agente = AgenteDYNOR(
                id=f"{centro['id']}_{i}",
                organizacion_id="dynor_test",
                centro_costo_id=centro['id'],
                perfil=perfil,
                perfil_base=perfil_base,
                carga_base=centro['carga_base'],
                rc=0.15 if centro['carga_base'] <= 0.5 else 0.35,
                ra=0.06 if centro['carga_base'] <= 0.5 else 0.14,
                igr=0.3,
                iep=2.5,
                estado="R1_NORMAL"
            )
            agente.recalcular_iep(0.0)
            agentes.append(agente)
            agente_id += 1
    
    return agentes


def calcular_baseline(agentes):
    """Calcula baseline DYNOR (meses 1-3 sin deterioro)"""
    # Copiar estado inicial
    estados = [(a.rc, a.ra, a.iep) for a in agentes]
    
    iep_max_vals = []
    iep_org_vals = []
    
    for mes in range(1, 4):
        for a in agentes:
            a.actualizar_rc(0.0)
            a.actualizar_ra(0.0)
            a.recalcular_iep(0.0)
        
        iep_max = max(a.iep for a in agentes)
        iep_org = sum(a.iep for a in agentes) / len(agentes)
        iep_max_vals.append(iep_max)
        iep_org_vals.append(iep_org)
    
    # Restaurar estado
    for i, a in enumerate(agentes):
        a.rc, a.ra, a.iep = estados[i]
    
    return np.mean(iep_max_vals), np.mean(iep_org_vals)


def simular_con_deterioro(seed):
    """Simula un escenario completo"""
    np.random.seed(seed)
    
    agentes = crear_agentes_dynor()
    iep_max_base, iep_org_base = calcular_baseline(agentes)
    
    consec = 0
    primera_alerta = None
    rde_vals = []
    
    for mes in range(1, N_MESES + 1):
        # Calcular factor de deterioro (progresivo desde mes 9)
        if mes >= MES_INICIO_DYNOR:
            factor = min(FACTOR_DETERIORO_MAX, (mes - 8) * 0.1)
        else:
            factor = 0.0
        
        # Actualizar agentes
        for a in agentes:
            a.actualizar_rc(factor)
            a.actualizar_ra(factor)
            a.recalcular_iep(factor)
        
        # Calcular métricas
        iep_max = max(a.iep for a in agentes)
        iep_org = sum(a.iep for a in agentes) / len(agentes)
        
        delta_max = iep_max - iep_max_base
        delta_org = iep_org - iep_org_base
        
        # Detector DYNOR
        if MES_INICIO_DYNOR <= mes <= MES_FIN_DYNOR:
            if delta_max >= DELTA_ALERTA:
                consec += 1
            else:
                consec = 0
            
            if consec >= N_CONSEC and primera_alerta is None:
                primera_alerta = mes
            
            if delta_org > 0:
                rde_vals.append(delta_max / delta_org)
    
    rde_medio = np.mean(rde_vals) if rde_vals else 1.0
    
    return {
        'seed': seed,
        'detecta': primera_alerta is not None,
        'mes_alerta': primera_alerta,
        'rde_medio': rde_medio
    }


# Ejecutar experimento
print('='*60)
print('REPLICACIÓN DYNOR CON PARÁMETROS EXACTOS')
print(f'Estructura: [15,15,50] | N_SEEDS=30')
print('='*60)

N_SEEDS = 30
resultados = []

for seed in range(N_SEEDS):
    res = simular_con_deterioro(seed)
    resultados.append(res)
    if (seed + 1) % 10 == 0:
        print(f'  Seed {seed+1}/{N_SEEDS}: RDE={res["rde_medio"]:.3f}')

rde_vals = [r['rde_medio'] for r in resultados]
deteccion = sum(1 for r in resultados if r['detecta'])

print(f'\nRESULTADOS:')
print(f'  RDE medio: {np.mean(rde_vals):.3f} +/- {np.std(rde_vals):.3f}')
print(f'  IC95%: [{np.mean(rde_vals)-1.96*np.std(rde_vals)/np.sqrt(N_SEEDS):.3f}, {np.mean(rde_vals)+1.96*np.std(rde_vals)/np.sqrt(N_SEEDS):.3f}]')
print(f'  Tasa detección: {deteccion/N_SEEDS*100:.0f}%')
print(f'  Paper reporta: RDE=2.56 [2.40-2.73], detección 100%')