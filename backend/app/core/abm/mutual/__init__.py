# backend/app/core/abm/mutual/__init__.py
"""
Módulo Mutual - Tres niveles de usuario

Nivel 1: Gerente General (Estratégico)
Nivel 2: Jefe de Área (Táctico)
Nivel 3: Prevencionista (Operativo)
"""
from .nivel1_gerente import GerenteGeneralService
from .nivel2_jefe import JefeAreaService
from .nivel3_prevencionista import PrevencionistaService
from .base import MutualBaseService

__all__ = [
    'GerenteGeneralService',
    'JefeAreaService',
    'PrevencionistaService',
    'MutualBaseService'
]