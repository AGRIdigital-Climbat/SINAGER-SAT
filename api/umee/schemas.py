from datetime import date, datetime
from pydantic import BaseModel, Field


class CatUnidadMilitarResponse(BaseModel):
    id_unidad_militar: int
    codigo: str
    nombre: str
    comando: str | None = None
    activo: bool | None = True


class ChecklistItemResponse(BaseModel):
    id_requisito: int
    id_modalidad: int
    orden: int
    nombre_paso: str
    id_tipo_documento: int | None = None
    instancia: int
    es_documento: bool | None = True
    es_hito_aprobacion: bool | None = False
    activo: bool | None = True
    completado: bool = False
    id_solicitud_documento: int | None = None
    id_documento: int | None = None
    fecha_subida: datetime | None = None
    valido: bool | None = None
    observaciones_doc: str | None = None


class ExpedienteUmeeCreate(BaseModel):
    id_evento_rida: int = Field(..., description="ID del evento RIDA (padre) desde el cual se crea el expediente UMEE")
    observaciones: str | None = Field(None, description="Observaciones iniciales del expediente")


class ExpedienteUmeeEnviarRequest(BaseModel):
    observaciones: str | None = Field(None, description="Observaciones del envío a aprobación")


class ExpedienteUmeeResponse(BaseModel):
    id_solicitud: int
    id_evento_rida: int
    id_modalidad: int
    nombre_modalidad: str | None = None
    etapa: str | None = None
    codigo_edan: str | None = None
    evento_codigo: str | None = None
    id_municipio: int | None = None
    nombre_municipio: str | None = None
    id_departamento: int | None = None
    nombre_departamento: str | None = None
    fecha_inicio: datetime | None = None
    fecha_cierre: datetime | None = None
    observaciones: str | None = None
    id_usuario_crea: int | None = None


class ExpedienteUmeeDetalleResponse(ExpedienteUmeeResponse):
    checklist: list[ChecklistItemResponse] = []


class DocumentoUmeeResponse(BaseModel):
    id_solicitud_documento: int
    id_solicitud: int
    id_requisito: int
    id_documento: int
    orden: int | None = None
    nombre_paso: str | None = None
    instancia: int | None = None
    es_documento: bool | None = None
    es_hito_aprobacion: bool | None = None
    id_tipo_documento: int | None = None
    id_usuario_subio: int | None = None
    fecha_subida: datetime | None = None
    valido: bool | None = None
    observaciones: str | None = None
    nombre_original: str | None = None
    nombre_documento: str | None = None
    path_archivo: str | None = None
    tamano_bytes: int | None = None
    fecha_documento: date | None = None
    tiene_firma_digital: bool | None = None


class DocumentoUmeeUpdate(BaseModel):
    valido: bool | None = Field(None, description="Marcar documento como válido o no válido")
    observaciones: str | None = Field(None, description="Observaciones del documento")


# ============================================================================
#  Fase 3: Datos operativos UMEE (comando incidente y requerimientos)
# ============================================================================

class ComandoIncidenteCreate(BaseModel):
    codigo: str | None = Field(None, max_length=20, description="Codigo unico; si se omite se autogenera")
    fecha_conformacion: datetime | None = Field(None, description="Fecha/hora de conformacion del comando")
    responsable: str | None = Field(None, max_length=150, description="Responsable del comando")
    estado: str | None = Field(None, max_length=20, description="Estado del registro (dato operativo)")


class ComandoIncidenteUpdate(BaseModel):
    codigo: str | None = Field(None, max_length=20)
    fecha_conformacion: datetime | None = None
    responsable: str | None = Field(None, max_length=150)
    estado: str | None = Field(None, max_length=20)


class ComandoIncidenteResponse(BaseModel):
    id_comando: int
    id_solicitud: int | None = None
    codigo: str | None = None
    fecha_conformacion: datetime | None = None
    responsable: str | None = None
    estado: str | None = None


class RequerimientoUmeeCreate(BaseModel):
    id_comando: int | None = Field(None, description="Comando de incidente asociado (opcional)")
    informe_necesidades: str | None = Field(None, description="Detalle/informe de necesidades")
    prioridad: int | None = Field(3, ge=1, le=3, description="Prioridad 1-3 (1=alta)")
    fecha: date | None = Field(None, description="Fecha del requerimiento")
    estado: str | None = Field(None, max_length=20, description="Estado del registro (dato operativo)")


class RequerimientoUmeeUpdate(BaseModel):
    id_comando: int | None = None
    informe_necesidades: str | None = None
    prioridad: int | None = Field(None, ge=1, le=3)
    fecha: date | None = None
    estado: str | None = Field(None, max_length=20)


class RequerimientoUmeeResponse(BaseModel):
    id_requerimiento: int
    id_comando: int | None = None
    id_solicitud: int
    informe_necesidades: str | None = None
    prioridad: int | None = None
    fecha: date | None = None
    estado: str | None = None


# ============================================================================
#  Fase 4-5: Suministros, logistica, entregas y distribucion (registro, sin aprobaciones)
# ============================================================================

class SolicitudSalidaDetalleCreate(BaseModel):
    id_articulo: int = Field(..., description="Articulo solicitado")
    cantidad_solicitada: float = Field(..., gt=0, description="Cantidad solicitada")
    observaciones: str | None = Field(None, max_length=250)


class SolicitudSalidaUmeeCreate(BaseModel):
    id_almacen: int | None = Field(None, description="Almacen origen (rida.almacen)")
    tipo: str = Field("DESPACHO", description="DESPACHO|MERMA|VENCIMIENTO|OTRO")
    motivo: str = Field(..., description="Motivo de la solicitud")
    id_municipio: int | None = None
    id_departamento: int | None = None
    observaciones: str | None = None
    detalle: list[SolicitudSalidaDetalleCreate] = Field(default_factory=list)


class SolicitudSalidaDetalleResponse(BaseModel):
    id_detalle_sol_salida: int
    id_solicitud_salida: int
    id_articulo: int
    cantidad_solicitada: float | None = None
    cantidad_atendida: float | None = None
    observaciones: str | None = None


class SolicitudSalidaUmeeResponse(BaseModel):
    id_solicitud_salida: int
    nro_solicitud: str | None = None
    id_solicitud: int | None = None
    id_almacen: int | None = None
    id_municipio: int | None = None
    id_departamento: int | None = None
    tipo: str | None = None
    motivo: str | None = None
    id_usuario_solicita: int | None = None
    fecha_solicitud: datetime | None = None
    estado: str | None = None
    observaciones: str | None = None
    detalle: list[SolicitudSalidaDetalleResponse] = []


class EntregaDetalleCreate(BaseModel):
    id_articulo: int
    cantidad: float = Field(..., gt=0)
    peso_kg: float | None = None
    valor_bs: float | None = None
    lote: str | None = None
    fecha_vencimiento: date | None = None
    cantidad_despachada: float | None = None
    cantidad_entregada_acumulada: float | None = Field(0, description="Acumulado entregado/recibido (registro)")


class EntregaUmeeCreate(BaseModel):
    id_almacen: int | None = Field(None, description="Almacen (rida.cat_almacen)")
    tipo: str = Field("EQUIPAMIENTO_UMEE", description="Tipo de entrega (EQUIPAMIENTO_UMEE recomendado)")
    id_unidad_militar: int | None = Field(None, description="Unidad militar receptora (rida.cat_unidad_militar)")
    responsable: str | None = None
    transporte: str | None = None
    placa: str | None = None
    fecha_salida: datetime | None = None
    fecha_despacho: datetime | None = None
    fecha_entrega: datetime | None = None
    estado: str | None = Field("REGISTRADA", description="Estado operativo de registro (sin aprobacion)")
    estado_despacho: str | None = Field("GENERADA", description="GENERADA|EN_PREPARACION|PREPARADA|DESPACHADA")
    estado_nuevo: str | None = Field(None, description="BORRADOR|DESPACHADA|ENTREGADA_PARCIAL|ENTREGADA_TOTAL|CERRADA|ANULADA")
    nro_orden: str | None = Field(None, description="Si se omite se autogenera")
    observaciones: str | None = None
    observaciones_acta: str | None = None
    detalle: list[EntregaDetalleCreate] = Field(default_factory=list)


class EntregaUmeeUpdate(BaseModel):
    id_almacen: int | None = None
    tipo: str | None = None
    id_unidad_militar: int | None = None
    responsable: str | None = None
    transporte: str | None = None
    placa: str | None = None
    fecha_salida: datetime | None = None
    fecha_despacho: datetime | None = None
    fecha_entrega: datetime | None = None
    estado: str | None = None
    estado_despacho: str | None = None
    estado_nuevo: str | None = None
    nro_orden: str | None = None
    observaciones: str | None = None
    observaciones_acta: str | None = None


class EntregaDetalleResponse(BaseModel):
    id_detalle: int
    id_entrega: int
    id_articulo: int
    cantidad: float | None = None
    peso_kg: float | None = None
    valor_bs: float | None = None
    lote: str | None = None
    fecha_vencimiento: date | None = None
    cantidad_despachada: float | None = None
    cantidad_entregada_acumulada: float | None = None


class EntregaUmeeResponse(BaseModel):
    id_entrega: int
    id_solicitud: int
    id_almacen: int | None = None
    tipo: str | None = None
    id_unidad_militar: int | None = None
    responsable: str | None = None
    transporte: str | None = None
    placa: str | None = None
    fecha_salida: datetime | None = None
    fecha_despacho: datetime | None = None
    fecha_entrega: datetime | None = None
    estado: str | None = None
    estado_despacho: str | None = None
    estado_nuevo: str | None = None
    nro_orden: str | None = None
    observaciones: str | None = None
    observaciones_acta: str | None = None
    detalle: list[EntregaDetalleResponse] = []
