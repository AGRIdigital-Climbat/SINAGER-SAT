from datetime import datetime

from pydantic import BaseModel, Field


class ProcesoNivelResponse(BaseModel):
    nivel: str
    orden: int
    estado: str
    observacion: str | None = None
    por: int | None = None
    fecha: datetime | None = None
    roles: list[int] = []
    alcance: str | None = None
    puede_aprobar: bool = False
    puede_devolver: bool = False
    es_mio: bool = False


class ProcesoBandejaResponse(BaseModel):
    id_solicitud: int
    id_evento_rida: int | None = None
    codigo_rida: str | None = None
    motor: str | None = None
    nombre_motor: str | None = None
    id_modalidad: int | None = None
    nombre_modalidad: str | None = None
    etapa: str | None = None
    estado_global: str | None = None
    categoria: str | None = None
    accion: str | None = None
    faltante: str | None = None
    nivel_actual: str | None = None
    roles_responsables: list[int] = []
    asignado_id: int | None = None
    asignado_nombre: str | None = None
    dias_en_estado: int | None = None
    fecha_ultimo_evento: datetime | None = None
    documentos_total: int = 0
    documentos_validos: int = 0
    ultimo_documento: datetime | None = None
    tiene_motor: bool = False
    motor_iniciado: bool = False
    puede_iniciar: bool = False
    id_municipio: int | None = None
    nombre_municipio: str | None = None
    id_departamento: int | None = None
    nombre_departamento: str | None = None
    observaciones: str | None = None
    fecha_inicio: datetime | None = None


class ProcesoEventoResponse(BaseModel):
    id_bitacora: int
    fecha: datetime | None = None
    motor: str | None = None
    nivel: str | None = None
    accion: str | None = None
    tipo_evento: str | None = None
    estado_resultante: str | None = None
    observaciones: str | None = None
    id_usuario: int | None = None
    usuario_nombre: str | None = None
    usuario_rol_nombre: str | None = None
    metadata: dict | None = None


class ProcesoSeguimientoResponse(BaseModel):
    id_solicitud: int
    codigo_rida: str | None = None
    motor: str | None = None
    nombre_motor: str | None = None
    id_modalidad: int | None = None
    nombre_modalidad: str | None = None
    etapa: str | None = None
    estado_global: str | None = None
    categoria: str | None = None
    accion: str | None = None
    faltante: str | None = None
    nivel_actual: str | None = None
    roles_responsables: list[int] = []
    asignado_id: int | None = None
    asignado_nombre: str | None = None
    dias_en_estado: int | None = None
    documentos_total: int = 0
    documentos_validos: int = 0
    documentos: list[dict] = Field(default_factory=list)
    niveles: list[ProcesoNivelResponse] = Field(default_factory=list)
    timeline: list[ProcesoEventoResponse] = Field(default_factory=list)
    proximo_paso: str | None = None
