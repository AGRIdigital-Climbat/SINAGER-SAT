from datetime import datetime
from pydantic import BaseModel, Field


class NivelWorkflowResponse(BaseModel):
    nivel: str
    orden: int
    estado: str = "pendiente"
    observacion: str | None = None
    por: int | None = None
    fecha: datetime | None = None
    roles: list[int] = []
    alcance: str = "nacional"
    puede_aprobar: bool = False
    puede_devolver: bool = False
    es_mio: bool = False


class WorkflowAprobacionResponse(BaseModel):
    id_solicitud: int
    motor: str
    etapa: str
    cadena: list[str] = []
    estado_global: str | None = None
    aprobaciones: dict[str, NivelWorkflowResponse] = {}


class AprobacionWorkflowRequest(BaseModel):
    aprobado: bool
    observacion: str | None = None
