from datetime import date, datetime
from typing import Literal

from pydantic import BaseModel, Field


class ApoyoExternoBase(BaseModel):
    id_proveedor: int | None = None
    donante_nombre: str | None = Field(None, max_length=200)
    id_evento_rida: int | None = None
    id_solicitud: int | None = None
    id_almacen_entrada: int | None = None
    id_departamento: int | None = None
    id_municipio: int | None = None
    id_edan_localidad: int | None = None
    id_familia: int | None = None
    id_integrante: int | None = None
    id_articulo: int | None = None
    cantidad: float = Field(0, ge=0)
    unidad: str | None = Field(None, max_length=30)
    peso_kg: float | None = Field(None, ge=0)
    volumen_m3: float | None = Field(None, ge=0)
    valor_bs: float | None = Field(None, ge=0)
    fecha_apoyo: date
    id_documento: int | None = None
    observaciones: str | None = None


class ApoyoExternoCreate(ApoyoExternoBase):
    pass


class ApoyoExternoUpdate(BaseModel):
    id_proveedor: int | None = None
    donante_nombre: str | None = Field(None, max_length=200)
    id_evento_rida: int | None = None
    id_solicitud: int | None = None
    id_almacen_entrada: int | None = None
    id_departamento: int | None = None
    id_municipio: int | None = None
    id_edan_localidad: int | None = None
    id_familia: int | None = None
    id_integrante: int | None = None
    id_articulo: int | None = None
    cantidad: float | None = Field(None, ge=0)
    unidad: str | None = Field(None, max_length=30)
    peso_kg: float | None = Field(None, ge=0)
    volumen_m3: float | None = Field(None, ge=0)
    valor_bs: float | None = Field(None, ge=0)
    fecha_apoyo: date | None = None
    id_documento: int | None = None
    observaciones: str | None = None


class ApoyoExternoResponse(ApoyoExternoBase):
    id_apoyo_externo: int
    donante: str | None = None
    fecha_creacion: datetime | None = None
    fecha_modificacion: datetime | None = None
