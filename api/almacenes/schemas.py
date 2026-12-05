from datetime import date, datetime
from typing import Literal, Optional
from uuid import UUID

from pydantic import BaseModel, Field


# === ALMACENES ===
class AlmacenBase(BaseModel):
    codigo: Optional[str] = None
    nombre: str
    descripcion: Optional[str] = None
    nivel: Literal["municipal", "departamental", "nacional"]
    id_municipio: Optional[int] = None
    id_departamento: Optional[int] = None
    direccion: Optional[str] = None
    lat: Optional[float] = None
    lon: Optional[float] = None
    capacidad_m2: Optional[float] = None
    estado: Literal["ACTIVO", "INACTIVO", "MANTENIMIENTO"] = "ACTIVO"
    id_responsable_operativo: Optional[int] = None


class AlmacenCreate(AlmacenBase):
    pass


class AlmacenUpdate(BaseModel):
    nombre: Optional[str] = None
    descripcion: Optional[str] = None
    nivel: Optional[Literal["municipal", "departamental", "nacional"]] = None
    id_municipio: Optional[int] = None
    id_departamento: Optional[int] = None
    direccion: Optional[str] = None
    lat: Optional[float] = None
    lon: Optional[float] = None
    capacidad_m2: Optional[float] = None
    estado: Optional[Literal["ACTIVO", "INACTIVO", "MANTENIMIENTO"]] = None
    id_responsable_operativo: Optional[int] = None


class AlmacenResponse(AlmacenBase):
    id_almacen: int
    creado_por: Optional[int] = None
    fecha_creacion: Optional[datetime] = None
    fecha_modificacion: Optional[datetime] = None

    class Config:
        from_attributes = True


# === SOLICITUDES DE SALIDA ===
class AlmacenSolicitudDetalleCreate(BaseModel):
    id_articulo: int
    cantidad_solicitada: float = Field(gt=0)
    observaciones: Optional[str] = None


class AlmacenSolicitudCreate(BaseModel):
    id_solicitud: Optional[int] = None
    tipo: Literal["DESPACHO", "MERMA", "VENCIMIENTO", "OTRO"] = "DESPACHO"
    motivo: str
    fecha_solicitud: Optional[datetime] = None
    id_municipio: Optional[int] = None
    id_departamento: Optional[int] = None
    observaciones: Optional[str] = None
    detalle: list[AlmacenSolicitudDetalleCreate]


class AlmacenSolicitudAprobar(BaseModel):
    motivo_justificacion: Optional[str] = None
    detalle_aprobado: Optional[list[dict]] = None


class AlmacenSolicitudRechazar(BaseModel):
    motivo_rechazo: str = Field(min_length=10)


# === NEA ===
class DonanteEntrada(BaseModel):
    id_proveedor: Optional[int] = None
    nombre: Optional[str] = Field(None, max_length=200)
    tipo_donante: Optional[Literal[
        "INSTITUCION", "ONG", "GOBIERNO", "EMPRESA", "OTRO",
        "ORGANISMO_INTERNACIONAL", "INSTITUCION_PUBLICA", "INSTITUCION_PRIVADA", "PERSONA"
    ]] = None
    sigla: Optional[str] = Field(None, max_length=50)
    nit: Optional[str] = Field(None, max_length=30)
    rubro: Optional[str] = Field(None, max_length=100)
    representante: Optional[str] = Field(None, max_length=150)
    telefono: Optional[str] = Field(None, max_length=20)
    email: Optional[str] = Field(None, max_length=150)
    direccion: Optional[str] = Field(None, max_length=250)
    pais: Optional[str] = Field(None, max_length=80)
    contacto: Optional[str] = Field(None, max_length=150)
    observaciones: Optional[str] = None


class NEADetalleCreate(BaseModel):
    id_articulo: int
    cantidad: float = Field(gt=0)
    unidad_de_medida: Optional[str] = Field(None, max_length=20, description="Debe coincidir con la unidad del artículo")
    lote: Optional[str] = None
    fecha_vencimiento: Optional[date] = None
    valor_unitario_bs: Optional[float] = 0
    valor_total_bs: Optional[float] = 0
    peso_unitario_kg: Optional[float] = Field(None, ge=0)
    volumen_unitario_m3: Optional[float] = Field(None, ge=0)
    observaciones: Optional[str] = None


class NEACreate(BaseModel):
    tipo: Literal["CARGA_INICIAL", "DONACION", "COMPRA", "DEVOLUCION", "AJUSTE", "OTRO", "TRANSFERENCIA"]
    id_proveedor: Optional[int] = Field(None, description="Entidad/donante registrado en rida.proveedor")
    donante: Optional[DonanteEntrada] = Field(None, description="Datos de donante; si no existe id_proveedor se puede crear/buscar por nombre")
    proveedor_donante: Optional[str] = Field(None, description="Compatibilidad: nombre del donante")
    id_evento_rida: Optional[int] = Field(None, description="Evento RIDA asociado (recomendado/obligatorio para DONACION)")
    id_solicitud: Optional[int] = Field(None, description="Solicitud RIDA asociada")
    id_documento_soporte: Optional[int] = None
    fecha_entrada: date
    hora_entrada: Optional[str] = None
    observaciones: Optional[str] = None
    detalle: list[NEADetalleCreate]


TipoEntregaPECOSA = Literal["AYUDA_HUMANITARIA", "INSUMOS_REHABILITACION", "EQUIPAMIENTO_UMEE"]


# === PECOSA ===
class PECOSADetalleCreate(BaseModel):
    id_articulo: int
    cantidad: float = Field(gt=0)
    lote: Optional[str] = None
    fecha_vencimiento: Optional[date] = None


class PECOSACreate(BaseModel):
    id_solicitud: Optional[int] = None
    id_solicitud_salida: Optional[int] = None
    tipo: Optional[TipoEntregaPECOSA] = None
    fecha_salida: date
    nombre_quien_recibe: str
    motivo: Optional[str] = None
    observaciones: Optional[str] = None
    despachar: bool = False
    detalle: list[PECOSADetalleCreate]


# === ENTREGA A BENEFICIARIOS ===
MetodoVerificacionEntrega = Literal["CI_DIGITAL", "CI_FISICO", "FOTO_CI", "OTRO"]
FuenteEntrega = Literal["ONLINE", "OFFLINE"]


class EntregaBeneficiarioDetalleCreate(BaseModel):
    id_articulo: int
    cantidad: float = Field(gt=0)
    lote: Optional[str] = None
    fecha_vencimiento: Optional[date] = None


class EntregaBeneficiarioCreate(BaseModel):
    id_entrega: Optional[int] = None
    id_familia: int
    codigo_familia: Optional[str] = None
    ci_jefe_familia: str = Field(min_length=1, max_length=20)
    nombre_jefe_familia: str = Field(min_length=1, max_length=150)
    metodo_verificacion: MetodoVerificacionEntrega = "CI_FISICO"
    id_usuario_entrega: Optional[int] = None
    fecha_hora_entrega: Optional[datetime] = None
    id_acta_entrega: Optional[int] = None
    id_documento_lista_firmada: Optional[int] = None
    testigo_nombre: Optional[str] = None
    testigo_ci: Optional[str] = None
    parentesco: Optional[str] = None
    tipo_documento: str = "CI"
    observaciones: Optional[str] = None
    detalle: list[EntregaBeneficiarioDetalleCreate]
    local_uuid: Optional[UUID] = None
    fuente: FuenteEntrega = "ONLINE"
    hora_dispositivo: Optional[datetime] = None
    lat: Optional[float] = Field(None, ge=-90, le=90)
    lon: Optional[float] = Field(None, ge=-180, le=180)
    precision_m: Optional[float] = Field(None, ge=0, le=10000)
    dispositivo_id: Optional[str] = Field(None, max_length=100)


class EntregaSyncLoteCreate(BaseModel):
    dispositivo_id: Optional[str] = Field(None, max_length=100)
    entregas: list[EntregaBeneficiarioCreate]


# === ACTAS Y OPERACIÓN REHABILITACIÓN ===
class FirmaActa(BaseModel):
    nombre: Optional[str] = None
    ci: Optional[str] = None
    cargo: Optional[str] = None
    fecha: Optional[str] = None


class ActaEntregaBase(BaseModel):
    id_documento: Optional[int] = None
    firmas: Optional[list[FirmaActa]] = None
    observaciones: Optional[str] = None
    nombre_recibe: Optional[str] = None
    cargo_recibe: Optional[str] = None
    ci_recibe: Optional[str] = None
    lat: Optional[float] = Field(None, ge=-90, le=90)
    lon: Optional[float] = Field(None, ge=-180, le=180)
    hora_dispositivo: Optional[datetime] = None


class ActaEntregaMunicipioCreate(ActaEntregaBase):
    pass


class ActaDescargoCreate(ActaEntregaBase):
    pass


class DespacharPECOSARequest(BaseModel):
    transporte: Optional[str] = None
    placa: Optional[str] = None
    responsable: Optional[str] = None
    observaciones: Optional[str] = None


class MaquinariaRehabCreate(BaseModel):
    id_solicitud: int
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
