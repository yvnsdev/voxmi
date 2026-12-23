# backend/app/api/models/schemas.py

from pydantic import BaseModel, Field
from typing import Optional, List, Dict, Any
from datetime import datetime


# =====================================================
# RESPONSE BASE
# =====================================================

class ResponseBase(BaseModel):
    """Respuesta base de la API."""
    success: bool = True
    data: Optional[Any] = None
    meta: Optional[Dict[str, Any]] = None


class ErrorResponse(BaseModel):
    """Respuesta de error."""
    success: bool = False
    error: str
    detail: Optional[str] = None
    code: Optional[str] = None


# =====================================================
# AUTH
# =====================================================

class LoginRequest(BaseModel):
    """Request de login."""
    email: str
    password: str


class LoginResponse(BaseModel):
    """Response de login."""
    access_token: str
    refresh_token: str
    token_type: str = "bearer"
    expires_in: int
    user: Dict[str, Any]


class RefreshTokenRequest(BaseModel):
    """Request de refresh token."""
    refresh_token: str


# =====================================================
# ORGANIZACIONES
# =====================================================

class OrganizacionCreate(BaseModel):
    """Crear organización."""
    rut: str
    razon_social: str
    rubro: Optional[str] = None
    dotacion_referencia: Optional[int] = None
    entrega_licencias_sm: Optional[bool] = False


class OrganizacionUpdate(BaseModel):
    """Actualizar organización."""
    rut: Optional[str] = None
    razon_social: Optional[str] = None
    rubro: Optional[str] = None
    dotacion_referencia: Optional[int] = None
    entrega_licencias_sm: Optional[bool] = None


class OrganizacionResponse(BaseModel):
    """Respuesta de organización."""
    id: str
    rut: str
    razon_social: str
    rubro: Optional[str] = None
    dotacion_referencia: Optional[int] = None
    entrega_licencias_sm: bool
    created_at: str
    updated_at: str


# =====================================================
# TRABAJADORES (ABM)
# =====================================================

class TrabajadorCreate(BaseModel):
    """Crear trabajador."""
    organizacion_id: str
    centro_costo_id: str
    email: str
    activo: bool = True


class TrabajadorUpdate(BaseModel):
    """Actualizar trabajador."""
    centro_costo_id: Optional[str] = None
    email: Optional[str] = None
    activo: Optional[bool] = None


class TrabajadorResponse(BaseModel):
    """Respuesta de trabajador."""
    id: str
    organizacion_id: str
    centro_costo_id: str
    email: str
    activo: bool
    created_at: str
    updated_at: str


class TrabajadorListResponse(BaseModel):
    """Lista de trabajadores."""
    items: List[TrabajadorResponse]
    total: int
    page: int
    size: int


# =====================================================
# CENTROS DE COSTO (ABM)
# =====================================================

class CentroCostoCreate(BaseModel):
    """Crear centro de costo."""
    organizacion_id: str
    nombre: str
    perfil_puesto: Optional[str] = "oficina"
    carga_base: float = 0.5
    dotacion: int = 0


class CentroCostoUpdate(BaseModel):
    """Actualizar centro de costo."""
    nombre: Optional[str] = None
    perfil_puesto: Optional[str] = None
    carga_base: Optional[float] = None
    dotacion: Optional[int] = None


class CentroCostoResponse(BaseModel):
    """Respuesta de centro de costo."""
    id: str
    organizacion_id: str
    nombre: str
    perfil_puesto: str
    carga_base: float
    dotacion: int
    created_at: str
    updated_at: str


class CentroCostoListResponse(BaseModel):
    """Lista de centros de costo."""
    items: List[CentroCostoResponse]
    total: int
    page: int
    size: int


# =====================================================
# CEAL-SM
# =====================================================

class CargarCealRequest(BaseModel):
    """Cargar archivo CEAL-SM."""
    organizacion_id: str
    fecha_aplicacion: Optional[str] = None


class CargarCealResponse(BaseModel):
    """Respuesta de carga CEAL-SM."""
    aplicacion_id: str
    n_respuestas: int
    mensaje: str


class DimensionCEALResponse(BaseModel):
    """Dimensión CEAL-SM."""
    codigo: str
    nombre: str
    puntaje: float
    nivel: str  # bajo, medio, alto
    es_protector: bool


class ResultadosCEALResponse(BaseModel):
    """Respuesta de resultados CEAL-SM."""
    disponible: bool
    fecha_aplicacion: Optional[str] = None
    n_respuestas: Optional[int] = None
    dimensiones: Optional[List[DimensionCEALResponse]] = None
    riesgo_global: Optional[str] = None


# =====================================================
# SIMULACIÓN ABM
# =====================================================

class EjecutarSimulacionRequest(BaseModel):
    """Ejecutar simulación."""
    organizacion_id: str
    meses: int = 24
    seed: Optional[int] = None
    tag: Optional[str] = None
    mitigacion_estimada: Optional[float] = None


class SimulacionResponse(BaseModel):
    """Respuesta de simulación."""
    simulacion_id: str
    organizacion_id: str
    estado_final: str
    iep_promedio_final: float
    igr_promedio_final: float
    eventos_totales: int
    created_at: str


class DashboardResponse(BaseModel):
    """Respuesta del dashboard."""
    organizacion_id: str
    iep_global: float
    igr_global: float
    estado_global: str
    unidades_en_alerta: int
    tendencia: str
    evolucion: List[Dict[str, Any]]


class ProyeccionEscenarioResponse(BaseModel):
    """Escenario de proyección."""
    descripcion: str
    iep_proyectado: float
    igr_proyectado: float
    estado_proyectado: str
    confianza: float


class ProyeccionRiesgoResponse(BaseModel):
    """Respuesta de proyección de riesgo."""
    disponible: bool
    escenario_base: Optional[ProyeccionEscenarioResponse] = None
    escenario_intervencion: Optional[ProyeccionEscenarioResponse] = None
    recomendacion: Optional[str] = None


# =====================================================
# MICROPULSOS
# =====================================================

class ConfigMicropulsoRequest(BaseModel):
    """Configuración de micropulsos."""
    frecuencia: str  # semanal, quincenal, mensual
    dia_envio: int
    hora_envio: str
    dimensiones_priorizadas: List[str]
    activo: bool = True


class ResponderMicropulsoRequest(BaseModel):
    """Respuesta a micropulso."""
    token: str
    respuestas: Dict[str, int]  # dimensión -> puntaje


# =====================================================
# GESTIÓN
# =====================================================

class ComiteRequest(BaseModel):
    """Registrar comité."""
    organizacion_id: str
    centro_trabajo: Optional[str] = None
    miembros: List[Dict[str, str]]


class ActaRequest(BaseModel):
    """Registrar acta."""
    comite_id: str
    tipo: str  # ordinaria, extraordinaria
    numero_acta: int
    fecha_reunion: str
    temas_tratados: str
    acuerdos: str
    proxima_reunion: Optional[str] = None


class MedidaRequest(BaseModel):
    """Prescribir medida (OAL)."""
    organizacion_id: str
    dimension: str
    descripcion: str
    plazo_corto: Optional[int] = 180
    plazo_mediano: Optional[int] = 270
    plazo_largo: Optional[int] = 360


class ObservacionComiteRequest(BaseModel):
    """Observación del comité."""
    tipo: str  # consulta, observacion, solicitud_reunion
    texto: str


class EtapaCicloResponse(BaseModel):
    """Etapa del ciclo de vigilancia."""
    numero: int
    nombre: str
    estado: str
    fecha_inicio: Optional[str] = None
    fecha_termino: Optional[str] = None


class EstadoCicloResponse(BaseModel):
    """Estado del ciclo de vigilancia."""
    disponible: bool
    ciclo_activo: Optional[Dict[str, Any]] = None
    etapas: Optional[List[EtapaCicloResponse]] = None


class LineaTiempoItemResponse(BaseModel):
    """Item de línea de tiempo."""
    fecha: str
    tipo: str  # encuesta, medida, evento
    titulo: str
    descripcion: str


class ExpedienteResponse(BaseModel):
    """Expediente de cumplimiento."""
    organizacion: Dict[str, Any]
    periodo: Dict[str, Any]
    medidas: List[Dict[str, Any]]
    hitos: List[Dict[str, Any]]


# =====================================================
# ALERTAS
# =====================================================

class AlertaResponse(BaseModel):
    """Respuesta de alerta."""
    id: str
    organizacion_id: str
    tipo_alerta_id: str
    fecha_generacion: str
    fecha_resolucion: Optional[str] = None
    estado: str
    detalle_json: Optional[Dict[str, Any]] = None


# =====================================================
# REPORTES
# =====================================================

class ReporteNormativoResponse(BaseModel):
    """Reporte normativo."""
    organizacion_id: str
    periodo: str
    iep_global: float
    igr_global: float
    estado_global: str
    recomendaciones: List[str]
    url_pdf: Optional[str] = None


# =====================================================
# USUARIO Y PERMISOS
# =====================================================

class PerfilEmpresaResponse(BaseModel):
    """Perfil de empresa."""
    perfil: str  # A, B, C, D, E
    label: str
    descripcion: str
    primer_paso: str


class PermisosResponse(BaseModel):
    """Permisos del usuario."""
    puede_ver_proyeccion: bool = False
    puede_prescribir_medidas: bool = False
    puede_exportar_expediente: bool = False
    puede_cargar_ceal: bool = False


class MeConfigResponse(BaseModel):
    """Configuración del usuario autenticado."""
    usuario: Dict[str, Any]
    contexto: Dict[str, Any]
    permisos: PermisosResponse
    perfil_empresa: Optional[PerfilEmpresaResponse] = None
    resumen_portfolio: Optional[List[Dict[str, Any]]] = None


# =====================================================
# DASHBOARD COMITÉ
# =====================================================

class DashboardComiteResponse(BaseModel):
    """Dashboard del comité paritario."""
    organizacion_nombre: str
    estado_simple: str  # "sin_riesgo", "alerta", "critico"
    ultima_reunion: Optional[str] = None
    medidas_en_curso: int
    medidas_verificadas: int
    observaciones_pendientes: int