"""
Modelos Pydantic para el Plan Plurianual de Mejoramiento (SUSESO)
"""
from typing import Optional, List, Dict, Any
from pydantic import BaseModel


# ============================================================
# ENUMS
# ============================================================

class EstadoPlan:
    BORRADOR = "borrador"
    EN_REVISION_CDA = "en_revision_cda"
    PENDIENTE_OTF = "pendiente_otf"
    OTF_APROBADO = "otf_aprobado"
    PENDIENTE_RESOLUCION = "pendiente_resolucion"
    APROBADO = "aprobado"
    EN_CURSO = "en_curso"
    COMPLETADO = "completado"
    CANCELADO = "cancelado"


class EstadoMedida:
    PENDIENTE = "pendiente"
    EN_CURSO = "en_curso"
    COMPLETADO = "completado"
    BLOQUEADO = "bloqueado"
    CANCELADO = "cancelado"


class TipoMedida:
    CORRECTIVA = "correctiva"
    PREVENTIVA = "preventiva"


class JerarquiaIntervencion:
    PRIMARIA = "primaria"
    SECUNDARIA = "secundaria"
    TERCIARIA = "terciaria"


class PlazoMedida:
    MEDIANO = "mediano"
    LARGO = "largo"


class OrigenRiesgo:
    ORGANIZACION = "organizacion"
    LIDERAZGO = "liderazgo"
    PROCESOS = "procesos"
    HERRAMIENTAS = "herramientas"
    OTROS = "otros"


# ============================================================
# PLAN DE MEJORAMIENTO
# ============================================================

class PlanMejoramientoBase(BaseModel):
    organizacion_id: str
    centro_trabajo_id: Optional[str] = None
    ciclo_vigilancia_id: str
    nombre: str
    descripcion: Optional[str] = None
    politica_vinculo: Optional[str] = None
    cda_integrantes: Optional[Dict[str, Any]] = None
    diagnostico_resumen: Optional[str] = None
    fecha_diagnostico: Optional[str] = None
    analisis_cualitativo: Optional[str] = None
    origen_riesgo: Optional[str] = None
    factores_protectores: Optional[Dict[str, Any]] = None
    estado: str = "borrador"
    fecha_inicio: Optional[str] = None
    fecha_fin_esperada: Optional[str] = None
    fecha_fin_real: Optional[str] = None
    plan_difusion: Optional[str] = None
    fecha_difusion: Optional[str] = None
    cda_aprobacion_fecha: Optional[str] = None
    cda_aprobacion_acta_url: Optional[str] = None
    cda_aprobacion_listado_url: Optional[str] = None
    otf_aprobacion_fecha: Optional[str] = None
    otf_numero: Optional[str] = None
    otf_resolucion_url: Optional[str] = None
    resolucion_exenta_numero: Optional[str] = None
    resolucion_exenta_fecha: Optional[str] = None
    resolucion_exenta_archivo_url: Optional[str] = None


class PlanMejoramientoCreate(PlanMejoramientoBase):
    created_by: Optional[str] = None


class PlanMejoramientoUpdate(BaseModel):
    nombre: Optional[str] = None
    descripcion: Optional[str] = None
    estado: Optional[str] = None
    fecha_inicio: Optional[str] = None
    fecha_fin_esperada: Optional[str] = None
    fecha_fin_real: Optional[str] = None
    politica_vinculo: Optional[str] = None
    cda_integrantes: Optional[Dict[str, Any]] = None
    diagnostico_resumen: Optional[str] = None
    analisis_cualitativo: Optional[str] = None
    origen_riesgo: Optional[str] = None
    factores_protectores: Optional[Dict[str, Any]] = None
    plan_difusion: Optional[str] = None
    fecha_difusion: Optional[str] = None
    cda_aprobacion_fecha: Optional[str] = None
    cda_aprobacion_acta_url: Optional[str] = None
    cda_aprobacion_listado_url: Optional[str] = None
    otf_aprobacion_fecha: Optional[str] = None
    otf_numero: Optional[str] = None
    otf_resolucion_url: Optional[str] = None
    resolucion_exenta_numero: Optional[str] = None
    resolucion_exenta_fecha: Optional[str] = None
    resolucion_exenta_archivo_url: Optional[str] = None


class PlanMejoramientoResponse(PlanMejoramientoBase):
    id: str
    created_at: str
    updated_at: str
    created_by: Optional[str] = None
    updated_by: Optional[str] = None


# ============================================================
# DIMENSIÓN EN RIESGO
# ============================================================

class DimensionRiesgoBase(BaseModel):
    plan_id: str
    dimension: str
    dimension_nombre: Optional[str] = None
    pct_riesgo_bajo: float = 0.0
    pct_riesgo_medio: float = 0.0
    pct_riesgo_alto: float = 0.0
    pct_riesgo_no_optimo: float = 0.0
    preguntas_criticas: Optional[List[Dict[str, Any]]] = None
    clasificacion: str


class DimensionRiesgoCreate(DimensionRiesgoBase):
    pass


class DimensionRiesgoResponse(DimensionRiesgoBase):
    id: str
    created_at: str


# ============================================================
# MEDIDAS
# ============================================================

class MedidaBase(BaseModel):
    plan_id: str
    dimension_riesgo_id: Optional[str] = None
    dimension: str
    tipo_medida: str
    jerarquia: str
    es_prescripcion_oal: bool = False
    descripcion: str
    como_ejecutar: Optional[str] = None
    origen_riesgo: Optional[str] = None
    plazo_tipo: str
    plazo_dias: int = 270
    fecha_inicio: Optional[str] = None
    fecha_fin_esperada: Optional[str] = None
    fecha_fin_real: Optional[str] = None
    responsable_ejecucion_id: Optional[str] = None
    responsable_monitoreo_id: Optional[str] = None
    responsable_ejecucion_nombre: Optional[str] = None
    responsable_monitoreo_nombre: Optional[str] = None
    estado: str = "pendiente"
    progreso: float = 0.0
    impacto_esperado: Optional[float] = None
    evidencia_url: Optional[str] = None


class MedidaCreate(MedidaBase):
    created_by: Optional[str] = None


class MedidaUpdate(BaseModel):
    descripcion: Optional[str] = None
    estado: Optional[str] = None
    progreso: Optional[float] = None
    fecha_fin_real: Optional[str] = None
    evidencia_url: Optional[str] = None


class MedidaResponse(MedidaBase):
    id: str
    created_at: str
    updated_at: str
    created_by: Optional[str] = None
    updated_by: Optional[str] = None


# ============================================================
# GRUPOS DE DISCUSIÓN
# ============================================================

class GrupoDiscusionBase(BaseModel):
    plan_id: str
    fecha: str
    participantes: Optional[List[Dict[str, Any]]] = None
    tema: Optional[str] = None
    hallazgos: Optional[str] = None
    conclusiones: Optional[str] = None
    acta_url: Optional[str] = None


class GrupoDiscusionCreate(GrupoDiscusionBase):
    pass


class GrupoDiscusionResponse(GrupoDiscusionBase):
    id: str
    created_at: str


# ============================================================
# DIFUSIÓN
# ============================================================

class DifusionBase(BaseModel):
    plan_id: str
    fecha: str
    medio: Optional[str] = None
    audiencia: Optional[str] = None
    contenido: Optional[str] = None
    evidencia_url: Optional[str] = None


class DifusionCreate(DifusionBase):
    pass


class DifusionResponse(DifusionBase):
    id: str
    created_at: str


# ============================================================
# SIMULACIONES
# ============================================================

class SimulacionBase(BaseModel):
    plan_id: str
    escenario: str
    parametros: Optional[Dict[str, Any]] = None
    resultados: Optional[Dict[str, Any]] = None


class SimulacionCreate(SimulacionBase):
    pass


class SimulacionResponse(SimulacionBase):
    id: str
    created_at: str


# ============================================================
# PLAN COMPLETO
# ============================================================

class PlanCompletoResponse(BaseModel):
    plan: PlanMejoramientoResponse
    dimensiones: List[DimensionRiesgoResponse] = []
    medidas: List[MedidaResponse] = []
    grupos_discusion: List[GrupoDiscusionResponse] = []
    difusiones: List[DifusionResponse] = []
    simulaciones: List[SimulacionResponse] = []