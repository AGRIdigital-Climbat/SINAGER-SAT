from datetime import datetime
from typing import Literal

from pydantic import BaseModel, Field

TipoDonante = Literal[
    "INSTITUCION", "ONG", "GOBIERNO", "EMPRESA", "OTRO",
    "ORGANISMO_INTERNACIONAL", "INSTITUCION_PUBLICA", "INSTITUCION_PRIVADA", "PERSONA"
]


class DonanteBase(BaseModel):
    nombre: str = Field(..., min_length=2, max_length=200)
    tipo_donante: TipoDonante = "INSTITUCION"
    nit: str | None = Field(None, max_length=30)
    rubro: str | None = Field(None, max_length=100)
    representante: str | None = Field(None, max_length=150)
    telefono: str | None = Field(None, max_length=20)
    email: str | None = Field(None, max_length=150)
    direccion: str | None = Field(None, max_length=250)
    pais: str | None = Field(None, max_length=80)
    sigla: str | None = Field(None, max_length=50)
    contacto: str | None = Field(None, max_length=150)
    observaciones: str | None = None
    activo: bool = True


class DonanteCreate(DonanteBase):
    pass


class DonanteUpdate(BaseModel):
    nombre: str | None = Field(None, min_length=2, max_length=200)
    tipo_donante: TipoDonante | None = None
    nit: str | None = Field(None, max_length=30)
    rubro: str | None = Field(None, max_length=100)
    representante: str | None = Field(None, max_length=150)
    telefono: str | None = Field(None, max_length=20)
    email: str | None = Field(None, max_length=150)
    direccion: str | None = Field(None, max_length=250)
    pais: str | None = Field(None, max_length=80)
    sigla: str | None = Field(None, max_length=50)
    contacto: str | None = Field(None, max_length=150)
    observaciones: str | None = None
    activo: bool | None = None


class DonanteResponse(DonanteBase):
    id_proveedor: int
    fecha_creacion: datetime | None = None
    fecha_modificacion: datetime | None = None
