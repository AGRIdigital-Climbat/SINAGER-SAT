from datetime import date, datetime
from typing import Literal, Optional
from uuid import UUID

from pydantic import BaseModel, Field


class FirmaActa(BaseModel):
    nombre: Optional[str] = None
    ci: Optional[str] = None
    cargo: Optional[str] = None
    fecha: Optional[str] = None


class RehabActaBase(BaseModel):
    id_entrega: int
    id_documento: Optional[int] = None
    firmas: Optional[list[FirmaActa]] = None
    observaciones: Optional[str] = None
    nombre_recibe: Optional[str] = None
    cargo_recibe: Optional[str] = None
    ci_recibe: Optional[str] = None
    lat: Optional[float] = Field(None, ge=-90, le=90)
    lon: Optional[float] = Field(None, ge=-180, le=180)
    hora_dispositivo: Optional[datetime] = None


class RehabPecosaDetalle(BaseModel):
    id_articulo: int
    cantidad: float = Field(gt=0)
    lote: Optional[str] = None
    fecha_vencimiento: Optional[date] = None


class RehabPecosaCreate(BaseModel):
    id_almacen: int
    id_solicitud_salida: Optional[int] = None
    fecha_salida: date
    nombre_quien_recibe: str
    motivo: Optional[str] = None
    observaciones: Optional[str] = None
    despachar: bool = False
    detalle: list[RehabPecosaDetalle]


class RehabMaquinariaCreate(BaseModel):
    id_entrega: Optional[int] = None
    id_insumo_rehabilitacion: Optional[int] = None
    tipo_maquinaria: Optional[str] = Field(None, max_length=80)
    placa: Optional[str] = Field(None, max_length=30)
    operador_nombre: Optional[str] = Field(None, max_length=150)
    operador_ci: Optional[str] = Field(None, max_length=20)
    cantidad_horas: float = Field(ge=0)
    cantidad_dias: Optional[float] = Field(None, ge=0)
    fecha_desde: Optional[datetime] = None
    fecha_hasta: Optional[datetime] = None
    lat: Optional[float] = Field(None, ge=-90, le=90)
    lon: Optional[float] = Field(None, ge=-180, le=180)
    fuente: Literal["ONLINE", "OFFLINE"] = "ONLINE"
    dispositivo_id: Optional[str] = Field(None, max_length=100)
    local_uuid: Optional[UUID] = None
    observaciones: Optional[str] = None


class RehabEntregaMunicipioCreate(RehabActaBase):
    pass


class RehabDescargoCreate(RehabActaBase):
    pass
