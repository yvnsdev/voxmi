# backend/app/models.py

import uuid
from datetime import datetime
from sqlalchemy import Column, String, Integer, Float, Boolean, DateTime, ForeignKey, JSON, Text
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import relationship

Base = declarative_base()


class Organizacion(Base):
    __tablename__ = "organizacion"

    id = Column(String(36), primary_key=True, default=lambda: str(uuid.uuid4()))
    rut = Column(String(12), nullable=False)
    razon_social = Column(String(200), nullable=False)
    rubro = Column(String(100))
    created_at = Column(DateTime, default=datetime.now)
    updated_at = Column(DateTime, default=datetime.now, onupdate=datetime.now)


class CentroCosto(Base):
    __tablename__ = "centro_costo"

    id = Column(String(36), primary_key=True, default=lambda: str(uuid.uuid4()))
    organizacion_id = Column(String(36), ForeignKey("organizacion.id"), nullable=False)
    codigo = Column(String(20), nullable=False)
    nombre = Column(String(100), nullable=False)
    perfil_puesto = Column(String(50))
    carga_base = Column(Float, default=0.0)
    dotacion = Column(Integer, default=0)
    created_at = Column(DateTime, default=datetime.now)
    updated_at = Column(DateTime, default=datetime.now, onupdate=datetime.now)

    organizacion = relationship("Organizacion", backref="centros_costo")


class CealAplicacion(Base):
    __tablename__ = "ceal_sm_aplicacion"

    id = Column(String(36), primary_key=True, default=lambda: str(uuid.uuid4()))
    organizacion_id = Column(String(36), ForeignKey("organizacion.id"), nullable=False)
    fecha_aplicacion = Column(DateTime, nullable=False)
    n_respuestas = Column(Integer, default=0)
    estado_riesgo_ct = Column(String(20))
    created_at = Column(DateTime, default=datetime.now)

    organizacion = relationship("Organizacion", backref="ceal_aplicaciones")


class CealUnidadNormativo(Base):
    __tablename__ = "ceal_sm_unidad_normativo"

    id = Column(String(36), primary_key=True, default=lambda: str(uuid.uuid4()))
    aplicacion_id = Column(String(36), ForeignKey("ceal_sm_aplicacion.id"), nullable=False)
    tipo_unidad = Column(String(50))
    nombre_unidad = Column(String(100))
    n_respuestas = Column(Integer)
    dimensiones_json = Column(Text)  # JSON con dimensiones
    created_at = Column(DateTime, default=datetime.now)

    aplicacion = relationship("CealAplicacion", backref="unidades")


# ==================== ICD (Índice de Concentración Dimensional) ====================

class ICDResultado(Base):
    """Resultados del cálculo de ICD por unidad y dimensión"""
    __tablename__ = "icd_resultados"

    id = Column(String(36), primary_key=True, default=lambda: str(uuid.uuid4()))
    organizacion_id = Column(String(36), ForeignKey("organizacion.id"), nullable=False)
    aplicacion_id = Column(String(36), ForeignKey("ceal_sm_aplicacion.id"), nullable=False)
    unidad_id = Column(String(36), ForeignKey("centro_costo.id"), nullable=False)
    dimension = Column(String(5), nullable=False)
    pct_unidad = Column(Float, nullable=False)
    pct_nacional = Column(Float, nullable=False)
    icd_base = Column(Float, nullable=False)
    clasificacion = Column(String(20), nullable=False)  # CRITICA, MODERADA, NORMAL
    fecha_calculo = Column(DateTime, default=datetime.now)

    # Relaciones
    organizacion = relationship("Organizacion", backref="icd_resultados")
    aplicacion = relationship("CealAplicacion", backref="icd_resultados")
    unidad = relationship("CentroCosto", backref="icd_resultados")


class ICDAlerta(Base):
    """Alertas generadas por ICD crítico"""
    __tablename__ = "icd_alertas"

    id = Column(String(36), primary_key=True, default=lambda: str(uuid.uuid4()))
    organizacion_id = Column(String(36), ForeignKey("organizacion.id"), nullable=False)
    unidad_id = Column(String(36), ForeignKey("centro_costo.id"), nullable=False)
    dimension = Column(String(5), nullable=False)
    tipo_alerta = Column(String(30), nullable=False)  # CONCENTRACION_CRITICA, LEY_KARIN
    icd_valor = Column(Float, nullable=False)
    umbral = Column(Float, nullable=False)
    fecha_deteccion = Column(DateTime, default=datetime.now)
    estado = Column(String(20), default="activa")  # activa, resuelta

    # Relaciones
    organizacion = relationship("Organizacion", backref="icd_alertas")
    unidad = relationship("CentroCosto", backref="icd_alertas")