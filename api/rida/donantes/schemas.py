from datetime import datetime
from typing import Literal

from pydantic import BaseModel, Field


class DonanteBase(BaseModel):
    nombre: str = Field(..., min_length=2, max_length=200)
    tipo_donante: Literal["INSTITUCION", "ONG", "GOBIERNO", "EMPRESA", "OTRO"] = "INSTITUCION"
    nit: str | None = Field(None, max_length=30)
    rubro: str | None = Field(None, max_length=100)
    representante: str | None = Field(None, max_length=150)
    telefono: str | None = Field(None, max_length=20)
    activo: bool = True


class DonanteCreate(DonanteBase):
    pass


class DonanteUpdate(BaseModel):
    nombre: str | None = Field(None, min_length=2, max_length=200)
    tipo_donante: Literal["INSTITUCION", "ONG", "GOBIERNO", "EMPRESA", "OTRO"] | None = None
    nit: str | None = Field(None, max_length=30)
    rubro: str | None = Field(None, max_length=100)
    representante: str | None = Field(None, max_length=150)
    telefono: str | None = Field(None, max_length=20)
    activo: bool | None = None


class DonanteResponse(DonanteBase):
    id_proveedor: int
    fecha_creacion: datetime | None = None
