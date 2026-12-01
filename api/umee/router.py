from datetime import date, datetime
from pathlib import Path

from fastapi import APIRouter, Depends, File, Form, HTTPException, Query, UploadFile
from fastapi.responses import FileResponse
from sqlalchemy.orm import Session

from ..config import settings
from ..database import get_db
from ..dependencies import get_current_user
from ..response import DataItemResponse, DataListResponse, SuccessResponse
from ..auth.permisos import module_permiso
from ..edan.utils import db_error
from ..upload import save_documento_pdf
from . import service
from .schemas import (
    CatUnidadMilitarResponse,
    ChecklistItemResponse,
    ComandoIncidenteCreate,
    ComandoIncidenteResponse,
    ComandoIncidenteUpdate,
    DocumentoUmeeResponse,
    DocumentoUmeeUpdate,
    ExpedienteUmeeCreate,
    ExpedienteUmeeDetalleResponse,
    ExpedienteUmeeEnviarRequest,
    ExpedienteUmeeResponse,
    RequerimientoUmeeCreate,
    RequerimientoUmeeResponse,
    RequerimientoUmeeUpdate,
    SolicitudSalidaUmeeCreate,
    SolicitudSalidaUmeeResponse,
    EntregaUmeeCreate,
    EntregaUmeeUpdate,
    EntregaUmeeResponse,
    EntregaDetalleCreate,
)

router = APIRouter(
    prefix="/rida/umee",
    dependencies=[Depends(module_permiso("RIDA"))],
)

TAG_UMEE = "RIDA > UMEE"
ROLES_ESCRITURA = (1, 2, 5, 6, 7, 8, 9)


@router.get(
    "/cat-unidades-militares",
    tags=[TAG_UMEE],
    response_model=DataListResponse[CatUnidadMilitarResponse],
    summary="Listar unidades militares (catalogo completo)",
    description="Catalogo rida.cat_unidad_militar activo, devuelto completo (sin paginacion).",
)
def listar_cat_unidades_militares(db: Session = Depends(get_db)):
    data = service.listar_cat_unidades_militares(db)
    return DataListResponse(
        message="Unidades militares listadas correctamente",
        data=data,
        total=len(data),
    )


@router.get(
    "/expedientes",
    tags=[TAG_UMEE],
    response_model=DataListResponse[ExpedienteUmeeResponse],
    summary="Listar expedientes UMEE (los mas recientes primero)",
    description=(
        "Lista expedientes UMEE (modalidad Respuesta Rapida UMEE) sin motor de "
        "aprobaciones ni estados de negocio.\n\n"
        "- `limit`: cantidad a devolver; siempre los mas recientes primero.\n"
        "- `skip`: offset de paginacion (solo junto a `limit`).\n"
        "- `todos=true`: ignora `limit`/`skip` y devuelve el conjunto completo.\n"
        "- Filtros: `id_evento_rida`, `id_departamento`, `id_municipio`, "
        "`fecha_desde`, `fecha_hasta`, `q` (codigo EDAN, municipio u observaciones).\n\n"
        "El acceso se restringe por scope geografico segun rol del usuario."
    ),
)
def listar_expedientes(
    id_evento_rida: int | None = Query(None, description="Filtrar por evento RIDA"),
    id_departamento: int | None = Query(None, description="Filtrar por departamento"),
    id_municipio: int | None = Query(None, description="Filtrar por municipio"),
    fecha_desde: date | None = Query(None, description="Fecha inicio desde (YYYY-MM-DD)"),
    fecha_hasta: date | None = Query(None, description="Fecha inicio hasta (YYYY-MM-DD)"),
    q: str | None = Query(None, description="Buscar por codigo EDAN, municipio u observaciones"),
    limit: int = Query(50, ge=1, le=500, description="Cantidad a devolver (los mas recientes primero)"),
    skip: int = Query(0, ge=0, description="Saltar registros (paginacion, solo con limit)"),
    todos: bool = Query(False, description="Devolver todos sin paginar"),
    db: Session = Depends(get_db),
    _user=Depends(get_current_user),
):
    try:
        filtros = {
            "id_evento_rida": id_evento_rida,
            "id_departamento": id_departamento,
            "id_municipio": id_municipio,
            "fecha_desde": fecha_desde,
            "fecha_hasta": fecha_hasta,
            "q": q,
        }
        data, total = service.listar_expedientes(
            db, filtros, limit=limit, skip=skip, todos=todos, user=_user,
        )
        return DataListResponse(
            message="Expedientes UMEE listados correctamente",
            data=data,
            total=total,
        )
    except Exception as e:
        raise db_error(e)


@router.post(
    "/expedientes",
    tags=[TAG_UMEE],
    status_code=201,
    response_model=DataItemResponse[ExpedienteUmeeResponse],
    summary="Crear expediente UMEE",
    description=(
        "Crea un expediente UMEE (modalidad RESPUESTA_RAPIDA_UMEE) vinculado a un "
        "evento RIDA. Autocompleta geografia, usuario y fecha de inicio. "
        "No inicia motor de aprobaciones ni aplica transiciones de estado."
    ),
)
def crear_expediente(
    body: ExpedienteUmeeCreate,
    db: Session = Depends(get_db),
    _user=Depends(get_current_user),
):
    if _user.get("id_rol") not in ROLES_ESCRITURA:
        raise HTTPException(status_code=403, detail="No tiene permisos para crear expedientes UMEE")
    try:
        # Validar acceso al evento/geo del usuario segun alcance
        geo = service.get_evento_geo(db, body.id_evento_rida)
        if not geo:
            raise HTTPException(status_code=404, detail=f"Evento RIDA {body.id_evento_rida} no encontrado")
        from ..edan.service import _validar_geo
        _validar_geo(db, _user, geo.get("id_departamento"), geo.get("id_municipio"))

        id_solicitud = service.crear_expediente(
            db, body.id_evento_rida, _user["id_usuario"], body.observaciones,
        )
        data = service.obtener_expediente(db, id_solicitud)
        return SuccessResponse(
            status_code=201,
            message="Expediente UMEE creado correctamente",
            data=data,
        )
    except HTTPException:
        raise
    except Exception as e:
        raise db_error(e)


@router.get(
    "/expedientes/{id_solicitud}",
    tags=[TAG_UMEE],
    response_model=DataItemResponse[ExpedienteUmeeDetalleResponse],
    summary="Obtener detalle de expediente UMEE",
    description=(
        "Detalle del expediente UMEE con su checklist de requisitos documentales "
        "(25 pasos de la modalidad). No incluye datos de motor de aprobaciones."
    ),
)
def obtener_expediente(
    id_solicitud: int,
    db: Session = Depends(get_db),
    _user=Depends(get_current_user),
):
    service.validar_scope_expediente(db, _user, id_solicitud)
    data = service.obtener_expediente(db, id_solicitud)
    if not data:
        raise HTTPException(status_code=404, detail="Expediente UMEE no encontrado")
    data["checklist"] = service.get_checklist(db, id_solicitud)
    return DataItemResponse(
        message="Expediente UMEE obtenido correctamente",
        data=data,
    )


@router.get(
    "/expedientes/{id_solicitud}/checklist",
    tags=[TAG_UMEE],
    response_model=DataListResponse[ChecklistItemResponse],
    summary="Checklist de requisitos del expediente UMEE",
    description=(
        "Requisitos documentales de la modalidad UMEE con estado de completitud "
        "(documento valido cargado por requisito). Catalogo de pasos fijo, devuelto completo."
    ),
)
def obtener_checklist(
    id_solicitud: int,
    db: Session = Depends(get_db),
    _user=Depends(get_current_user),
):
    service.validar_scope_expediente(db, _user, id_solicitud)
    data = service.get_checklist(db, id_solicitud)
    return DataListResponse(
        message="Checklist UMEE obtenido correctamente",
        data=data,
        total=len(data),
    )


# ---------------------------------------------------------------------------
#  Fase 2: Gestión documental del expediente (sin motor/estados)
# ---------------------------------------------------------------------------


@router.post(
    "/expedientes/{id_solicitud}/enviar",
    tags=[TAG_UMEE],
    status_code=201,
    response_model=DataItemResponse[dict],
    summary="Enviar expediente UMEE a aprobación e iniciar motor",
    description=(
        "Puente operativo UMEE: valida checklist de instancia 1, pasa el expediente "
        "`BORRADOR → ENVIADA` e inicia el motor `RESPUESTA_INMEDIATA`. Idempotente si "
        "ya está en workflow."
    ),
)
def enviar_expediente(
    id_solicitud: int,
    body: ExpedienteUmeeEnviarRequest | None = None,
    db: Session = Depends(get_db),
    _user=Depends(get_current_user),
):
    if _user.get("id_rol") not in ROLES_ESCRITURA:
        raise HTTPException(status_code=403, detail="No tiene permisos para enviar expedientes UMEE")
    try:
        data = service.enviar_expediente(db, id_solicitud, _user["id_usuario"], _user, (body or ExpedienteUmeeEnviarRequest()).observaciones)
        return DataItemResponse(message="Expediente UMEE enviado a aprobación", data=data)
    except HTTPException:
        raise
    except Exception as e:
        raise db_error(e)

@router.post(
    "/expedientes/{id_solicitud}/documentos",
    tags=[TAG_UMEE],
    status_code=201,
    summary="Subir documento de requisito UMEE",
    description=(
        "Sube un PDF como documento de un requisito del checklist UMEE. "
        "Valida que el requisito pertenezca a la modalidad y sea de tipo documento. "
        "Si ya existe un documento válido para el requisito, se marca como no válido "
        "(nueva versión, historial conservado). No condiciona por etapa ni aprobaciones."
    ),
)
async def subir_documento(
    id_solicitud: int,
    file: UploadFile = File(..., description="Archivo PDF (max 50MB)"),
    id_requisito: int = Form(..., description="ID del requisito (cat_requisito) de modalidad UMEE"),
    fecha_documento: date = Form(..., description="Fecha del documento (YYYY-MM-DD)"),
    nombre_documento: str = Form(..., description="Nombre descriptivo del documento"),
    observaciones: str | None = Form(None, description="Observaciones (opcional)"),
    db: Session = Depends(get_db),
    _user=Depends(get_current_user),
):
    if _user.get("id_rol") not in ROLES_ESCRITURA:
        raise HTTPException(status_code=403, detail="No tiene permisos para subir documentos UMEE")
    service.validar_scope_expediente(db, _user, id_solicitud)

    ctx = service._get_expediente_ctx(db, id_solicitud)

    subfolder = f"rida/umee/{id_solicitud}"
    try:
        path_archivo, tamano, hash_sha, _contents = await save_documento_pdf(
            file, db, _user["id_usuario"], subfolder, ctx.get("id_municipio"),
        )
    except HTTPException:
        raise
    except Exception as e:
        raise db_error(e)

    try:
        id_sd = service.subir_documento(
            db,
            id_solicitud=id_solicitud,
            id_requisito=id_requisito,
            id_usuario=_user["id_usuario"],
            path_archivo=path_archivo,
            tamano=tamano,
            hash_sha=hash_sha,
            nombre_original=file.filename or "documento.pdf",
            fecha_documento=fecha_documento,
            nombre_documento=nombre_documento,
            observaciones=observaciones,
        )
    except HTTPException:
        raise
    except Exception as e:
        raise db_error(e)

    data = service.obtener_documento(db, id_solicitud, id_sd)
    return DataItemResponse(
        status_code=201,
        message="Documento subido correctamente",
        data=data,
    )


@router.get(
    "/expedientes/{id_solicitud}/documentos",
    tags=[TAG_UMEE],
    response_model=DataListResponse[DocumentoUmeeResponse],
    summary="Listar documentos del expediente UMEE (los mas recientes primero)",
    description=(
        "Lista documentos vinculados al expediente (todas las versiones).\n\n"
        "- `limit`: cantidad a devolver; siempre los mas recientes primero.\n"
        "- `skip`: offset de paginacion (solo junto a `limit`).\n"
        "- `todos=true`: ignora `limit`/`skip` y devuelve el conjunto completo."
    ),
)
def listar_documentos(
    id_solicitud: int,
    limit: int = Query(50, ge=1, le=500, description="Cantidad a devolver (los mas recientes primero)"),
    skip: int = Query(0, ge=0, description="Saltar registros (paginacion, solo con limit)"),
    todos: bool = Query(False, description="Devolver todos sin paginar"),
    db: Session = Depends(get_db),
    _user=Depends(get_current_user),
):
    service.validar_scope_expediente(db, _user, id_solicitud)
    data, total = service.listar_documentos(db, id_solicitud, limit=limit, skip=skip, todos=todos)
    return DataListResponse(message="Documentos listados correctamente", data=data, total=total)


@router.get(
    "/expedientes/{id_solicitud}/documentos/{id_solicitud_documento}",
    tags=[TAG_UMEE],
    response_model=DataItemResponse[DocumentoUmeeResponse],
    summary="Obtener documento del expediente UMEE",
    description="Detalle de un documento vinculado al expediente (metadata y estado de validez).",
)
def obtener_documento(
    id_solicitud: int,
    id_solicitud_documento: int,
    db: Session = Depends(get_db),
    _user=Depends(get_current_user),
):
    service.validar_scope_expediente(db, _user, id_solicitud)
    data = service.obtener_documento(db, id_solicitud, id_solicitud_documento)
    if not data:
        raise HTTPException(status_code=404, detail="Documento no encontrado")
    return DataItemResponse(message="Documento obtenido correctamente", data=data)


@router.get(
    "/expedientes/{id_solicitud}/documentos/{id_solicitud_documento}/descargar",
    tags=[TAG_UMEE],
    summary="Descargar PDF del documento UMEE",
    description="Descarga el archivo PDF fisico del documento vinculado al expediente.",
)
def descargar_documento(
    id_solicitud: int,
    id_solicitud_documento: int,
    db: Session = Depends(get_db),
    _user=Depends(get_current_user),
):
    service.validar_scope_expediente(db, _user, id_solicitud)
    doc = service.obtener_documento(db, id_solicitud, id_solicitud_documento)
    if not doc:
        raise HTTPException(status_code=404, detail="Documento no encontrado")

    clean = (doc.get("path_archivo") or "").lstrip("/")
    if clean.startswith("uploads/"):
        clean = clean[len("uploads/"):]
    filepath = Path(settings.UPLOAD_DIR) / clean
    if not filepath.exists() or not filepath.is_file():
        raise HTTPException(status_code=404, detail="Archivo no encontrado en servidor")

    return FileResponse(
        path=str(filepath),
        media_type="application/pdf",
        filename=doc.get("nombre_original") or "documento.pdf",
    )


@router.put(
    "/expedientes/{id_solicitud}/documentos/{id_solicitud_documento}",
    tags=[TAG_UMEE],
    response_model=DataItemResponse[DocumentoUmeeResponse],
    summary="Actualizar validez/observaciones de documento UMEE",
    description=(
        "Actualiza el estado de validez y/u observaciones del documento vinculado "
        "(trazabilidad). No condiciona por etapa ni aprobaciones."
    ),
)
def actualizar_documento(
    id_solicitud: int,
    id_solicitud_documento: int,
    body: DocumentoUmeeUpdate,
    db: Session = Depends(get_db),
    _user=Depends(get_current_user),
):
    if _user.get("id_rol") not in ROLES_ESCRITURA:
        raise HTTPException(status_code=403, detail="No tiene permisos para actualizar documentos UMEE")
    service.validar_scope_expediente(db, _user, id_solicitud)
    existing = service.obtener_documento(db, id_solicitud, id_solicitud_documento)
    if not existing:
        raise HTTPException(status_code=404, detail="Documento no encontrado")
    data = service.actualizar_documento(db, id_solicitud, id_solicitud_documento, body.model_dump())
    return DataItemResponse(message="Documento actualizado correctamente", data=data)


# ---------------------------------------------------------------------------
#  Fase 3: Datos operativos UMEE - Comando de incidente y Requerimientos
#  (sin motor de aprobaciones ni estados)
# ---------------------------------------------------------------------------

@router.get(
    "/expedientes/{id_solicitud}/comandos",
    tags=[TAG_UMEE],
    response_model=DataListResponse[ComandoIncidenteResponse],
    summary="Listar comandos de incidente del expediente UMEE (los mas recientes primero)",
    description=(
        "Listado dinámico de comandos de incidente vinculados al expediente.\n\n"
        "- `limit`: cantidad a devolver; siempre los mas recientes primero.\n"
        "- `skip`: offset de paginación (solo junto a `limit`).\n"
        "- `todos=true`: ignora `limit`/`skip` y devuelve el conjunto completo."
    ),
)
def listar_comandos(
    id_solicitud: int,
    limit: int = Query(50, ge=1, le=500, description="Cantidad a devolver (los mas recientes primero)"),
    skip: int = Query(0, ge=0, description="Saltar registros (paginacion, solo con limit)"),
    todos: bool = Query(False, description="Devolver todos sin paginar"),
    db: Session = Depends(get_db),
    _user=Depends(get_current_user),
):
    service.validar_scope_expediente(db, _user, id_solicitud)
    data, total = service.listar_comandos(db, id_solicitud, limit=limit, skip=skip, todos=todos)
    return DataListResponse(message="Comandos de incidente listados correctamente", data=data, total=total)


@router.post(
    "/expedientes/{id_solicitud}/comandos",
    tags=[TAG_UMEE],
    status_code=201,
    response_model=DataItemResponse[ComandoIncidenteResponse],
    summary="Crear comando de incidente",
    description="Registra un comando de incidente para el expediente UMEE (dato operativo, sin aprobaciones).",
)
def crear_comando(
    id_solicitud: int,
    body: ComandoIncidenteCreate,
    db: Session = Depends(get_db),
    _user=Depends(get_current_user),
):
    if _user.get("id_rol") not in ROLES_ESCRITURA:
        raise HTTPException(status_code=403, detail="No tiene permisos para registrar comandos UMEE")
    service.validar_scope_expediente(db, _user, id_solicitud)
    try:
        id_comando = service.crear_comando(db, id_solicitud, body.model_dump())
        data = service.obtener_comando(db, id_solicitud, id_comando)
        return SuccessResponse(status_code=201, message="Comando de incidente creado correctamente", data=data)
    except HTTPException:
        raise
    except Exception as e:
        raise db_error(e)


@router.get(
    "/expedientes/{id_solicitud}/comandos/{id_comando}",
    tags=[TAG_UMEE],
    response_model=DataItemResponse[ComandoIncidenteResponse],
    summary="Obtener comando de incidente",
)
def obtener_comando(
    id_solicitud: int,
    id_comando: int,
    db: Session = Depends(get_db),
    _user=Depends(get_current_user),
):
    service.validar_scope_expediente(db, _user, id_solicitud)
    data = service.obtener_comando(db, id_solicitud, id_comando)
    if not data:
        raise HTTPException(status_code=404, detail="Comando de incidente no encontrado")
    return DataItemResponse(message="Comando de incidente obtenido correctamente", data=data)


@router.put(
    "/expedientes/{id_solicitud}/comandos/{id_comando}",
    tags=[TAG_UMEE],
    response_model=DataItemResponse[ComandoIncidenteResponse],
    summary="Actualizar comando de incidente",
    description="Actualiza datos del comando de incidente (dato operativo, sin aprobaciones).",
)
def actualizar_comando(
    id_solicitud: int,
    id_comando: int,
    body: ComandoIncidenteUpdate,
    db: Session = Depends(get_db),
    _user=Depends(get_current_user),
):
    if _user.get("id_rol") not in ROLES_ESCRITURA:
        raise HTTPException(status_code=403, detail="No tiene permisos para actualizar comandos UMEE")
    service.validar_scope_expediente(db, _user, id_solicitud)
    try:
        data = service.actualizar_comando(db, id_solicitud, id_comando, body.model_dump())
        if not data:
            raise HTTPException(status_code=404, detail="Comando de incidente no encontrado")
        return DataItemResponse(message="Comando de incidente actualizado correctamente", data=data)
    except HTTPException:
        raise
    except Exception as e:
        raise db_error(e)


@router.get(
    "/expedientes/{id_solicitud}/requerimientos",
    tags=[TAG_UMEE],
    response_model=DataListResponse[RequerimientoUmeeResponse],
    summary="Listar requerimientos UMEE del expediente (los mas recientes primero)",
    description=(
        "Listado dinámico de requerimientos/informes de necesidades vinculados al expediente.\n\n"
        "- `limit`: cantidad a devolver; siempre los mas recientes primero.\n"
        "- `skip`: offset de paginación (solo junto a `limit`).\n"
        "- `todos=true`: ignora `limit`/`skip` y devuelve el conjunto completo."
    ),
)
def listar_requerimientos(
    id_solicitud: int,
    limit: int = Query(50, ge=1, le=500, description="Cantidad a devolver (los mas recientes primero)"),
    skip: int = Query(0, ge=0, description="Saltar registros (paginacion, solo con limit)"),
    todos: bool = Query(False, description="Devolver todos sin paginar"),
    db: Session = Depends(get_db),
    _user=Depends(get_current_user),
):
    service.validar_scope_expediente(db, _user, id_solicitud)
    data, total = service.listar_requerimientos(db, id_solicitud, limit=limit, skip=skip, todos=todos)
    return DataListResponse(message="Requerimientos UMEE listados correctamente", data=data, total=total)


@router.post(
    "/expedientes/{id_solicitud}/requerimientos",
    tags=[TAG_UMEE],
    status_code=201,
    response_model=DataItemResponse[RequerimientoUmeeResponse],
    summary="Crear requerimiento UMEE",
    description="Registra un requerimiento/informe de necesidades para el expediente UMEE (dato operativo, sin aprobaciones).",
)
def crear_requerimiento(
    id_solicitud: int,
    body: RequerimientoUmeeCreate,
    db: Session = Depends(get_db),
    _user=Depends(get_current_user),
):
    if _user.get("id_rol") not in ROLES_ESCRITURA:
        raise HTTPException(status_code=403, detail="No tiene permisos para registrar requerimientos UMEE")
    service.validar_scope_expediente(db, _user, id_solicitud)
    try:
        id_req = service.crear_requerimiento(db, id_solicitud, body.model_dump())
        data = service.obtener_requerimiento(db, id_solicitud, id_req)
        return SuccessResponse(status_code=201, message="Requerimiento UMEE creado correctamente", data=data)
    except HTTPException:
        raise
    except Exception as e:
        raise db_error(e)


@router.get(
    "/expedientes/{id_solicitud}/requerimientos/{id_requerimiento}",
    tags=[TAG_UMEE],
    response_model=DataItemResponse[RequerimientoUmeeResponse],
    summary="Obtener requerimiento UMEE",
)
def obtener_requerimiento(
    id_solicitud: int,
    id_requerimiento: int,
    db: Session = Depends(get_db),
    _user=Depends(get_current_user),
):
    service.validar_scope_expediente(db, _user, id_solicitud)
    data = service.obtener_requerimiento(db, id_solicitud, id_requerimiento)
    if not data:
        raise HTTPException(status_code=404, detail="Requerimiento UMEE no encontrado")
    return DataItemResponse(message="Requerimiento UMEE obtenido correctamente", data=data)


@router.put(
    "/expedientes/{id_solicitud}/requerimientos/{id_requerimiento}",
    tags=[TAG_UMEE],
    response_model=DataItemResponse[RequerimientoUmeeResponse],
    summary="Actualizar requerimiento UMEE",
    description="Actualiza datos del requerimiento (dato operativo, sin aprobaciones).",
)
def actualizar_requerimiento(
    id_solicitud: int,
    id_requerimiento: int,
    body: RequerimientoUmeeUpdate,
    db: Session = Depends(get_db),
    _user=Depends(get_current_user),
):
    if _user.get("id_rol") not in ROLES_ESCRITURA:
        raise HTTPException(status_code=403, detail="No tiene permisos para actualizar requerimientos UMEE")
    service.validar_scope_expediente(db, _user, id_solicitud)
    try:
        data = service.actualizar_requerimiento(db, id_solicitud, id_requerimiento, body.model_dump())
        if not data:
            raise HTTPException(status_code=404, detail="Requerimiento UMEE no encontrado")
        return DataItemResponse(message="Requerimiento UMEE actualizado correctamente", data=data)
    except HTTPException:
        raise
    except Exception as e:
        raise db_error(e)


# ============================================================================
#  Fase 4 - Suministros, almacen y logistica (registro, sin aprobaciones)
# ============================================================================

@router.get(
    "/expedientes/{id_solicitud}/disponibilidad",
    tags=[TAG_UMEE],
    response_model=DataListResponse,
    summary="Disponibilidad de stock (registro informativo)",
    description="Consulta stock disponible en rida.almacen_stock (filtros id_almacen/id_articulo/q).",
)
def listar_disponibilidad(
    id_solicitud: int,
    id_almacen: int | None = Query(None),
    id_articulo: int | None = Query(None),
    q: str | None = Query(None),
    limit: int = Query(50, ge=1),
    skip: int = Query(0, ge=0),
    todos: bool = Query(False),
    db: Session = Depends(get_db),
    _user=Depends(get_current_user),
):
    service.validar_scope_expediente(db, _user, id_solicitud)
    items, total = service.listar_disponibilidad(db, id_almacen=id_almacen, id_articulo=id_articulo, q=q, limit=limit, skip=skip, todos=todos)
    return DataListResponse(message="Disponibilidad listada correctamente", data=items, total=total)


@router.get(
    "/expedientes/{id_solicitud}/solicitudes-salida",
    tags=[TAG_UMEE],
    response_model=DataListResponse,
    summary="Listar solicitudes de salida (logistica)",
    description="Solicitudes de salida de almacen vinculadas al expediente (registro, sin autorizaciones).",
)
def listar_solicitudes_salida(
    id_solicitud: int,
    limit: int = Query(50, ge=1),
    skip: int = Query(0, ge=0),
    todos: bool = Query(False),
    db: Session = Depends(get_db),
    _user=Depends(get_current_user),
):
    service.validar_scope_expediente(db, _user, id_solicitud)
    items, total = service.listar_solicitudes_salida(db, id_solicitud, limit=limit, skip=skip, todos=todos)
    return DataListResponse(message="Solicitudes de salida listadas correctamente", data=items, total=total)


@router.post(
    "/expedientes/{id_solicitud}/solicitudes-salida",
    tags=[TAG_UMEE],
    response_model=DataItemResponse[SolicitudSalidaUmeeResponse],
    summary="Crear solicitud de salida (logistica)",
    description="Registra solicitud de salida para el expediente (sin aprobaciones/visaciones).",
    status_code=201,
)
def crear_solicitud_salida(
    id_solicitud: int,
    body: SolicitudSalidaUmeeCreate,
    db: Session = Depends(get_db),
    _user=Depends(get_current_user),
):
    if _user.get("id_rol") not in ROLES_ESCRITURA:
        raise HTTPException(status_code=403, detail="No tiene permisos para registrar solicitudes de salida")
    service.validar_scope_expediente(db, _user, id_solicitud)
    try:
        new_id = service.crear_solicitud_salida(db, id_solicitud, body.model_dump(), _user.get("id_usuario"))
        data = service.obtener_solicitud_salida(db, id_solicitud, new_id)
        return DataItemResponse(message="Solicitud de salida creada correctamente", data=data)
    except HTTPException:
        raise
    except Exception as e:
        raise db_error(e)


@router.get(
    "/expedientes/{id_solicitud}/solicitudes-salida/{id_solicitud_salida}",
    tags=[TAG_UMEE],
    response_model=DataItemResponse[SolicitudSalidaUmeeResponse],
    summary="Detalle de solicitud de salida",
)
def obtener_solicitud_salida(
    id_solicitud: int,
    id_solicitud_salida: int,
    db: Session = Depends(get_db),
    _user=Depends(get_current_user),
):
    service.validar_scope_expediente(db, _user, id_solicitud)
    data = service.obtener_solicitud_salida(db, id_solicitud, id_solicitud_salida)
    if not data:
        raise HTTPException(status_code=404, detail="Solicitud de salida no encontrada")
    return DataItemResponse(message="Solicitud de salida obtenida correctamente", data=data)


# ============================================================================
#  Fase 4/5 - Entregas y distribucion a unidades (registro, sin aprobaciones)
# ============================================================================

@router.get(
    "/expedientes/{id_solicitud}/entregas",
    tags=[TAG_UMEE],
    response_model=DataListResponse,
    summary="Listar entregas del expediente",
    description="Entregas/despachos registrados (rida.entrega), con detalle y unidad militar receptora.",
)
def listar_entregas(
    id_solicitud: int,
    limit: int = Query(50, ge=1),
    skip: int = Query(0, ge=0),
    todos: bool = Query(False),
    db: Session = Depends(get_db),
    _user=Depends(get_current_user),
):
    service.validar_scope_expediente(db, _user, id_solicitud)
    items, total = service.listar_entregas(db, id_solicitud, limit=limit, skip=skip, todos=todos)
    return DataListResponse(message="Entregas listadas correctamente", data=items, total=total)


@router.post(
    "/expedientes/{id_solicitud}/entregas",
    tags=[TAG_UMEE],
    response_model=DataItemResponse[EntregaUmeeResponse],
    summary="Crear entrega/despacho (registro)",
    description="Registra entrega a unidad militar (id_unidad_militar), transporte/responsable/fechas y detalle. Sin aprobaciones.",
    status_code=201,
)
def crear_entrega(
    id_solicitud: int,
    body: EntregaUmeeCreate,
    db: Session = Depends(get_db),
    _user=Depends(get_current_user),
):
    if _user.get("id_rol") not in ROLES_ESCRITURA:
        raise HTTPException(status_code=403, detail="No tiene permisos para registrar entregas UMEE")
    service.validar_scope_expediente(db, _user, id_solicitud)
    try:
        new_id = service.crear_entrega(db, id_solicitud, body.model_dump(), _user.get("id_usuario"))
        data = service.obtener_entrega(db, id_solicitud, new_id)
        return DataItemResponse(message="Entrega registrada correctamente", data=data)
    except HTTPException:
        raise
    except Exception as e:
        raise db_error(e)


@router.get(
    "/expedientes/{id_solicitud}/entregas/{id_entrega}",
    tags=[TAG_UMEE],
    response_model=DataItemResponse[EntregaUmeeResponse],
    summary="Detalle de entrega",
)
def obtener_entrega(
    id_solicitud: int,
    id_entrega: int,
    db: Session = Depends(get_db),
    _user=Depends(get_current_user),
):
    service.validar_scope_expediente(db, _user, id_solicitud)
    data = service.obtener_entrega(db, id_solicitud, id_entrega)
    if not data:
        raise HTTPException(status_code=404, detail="Entrega no encontrada")
    return DataItemResponse(message="Entrega obtenida correctamente", data=data)


@router.put(
    "/expedientes/{id_solicitud}/entregas/{id_entrega}",
    tags=[TAG_UMEE],
    response_model=DataItemResponse[EntregaUmeeResponse],
    summary="Actualizar entrega (registro operativo)",
    description="Actualiza estado operativo/despacho, unidad receptora, transporte, fechas y observaciones/acta (sin aprobaciones).",
)
def actualizar_entrega(
    id_solicitud: int,
    id_entrega: int,
    body: EntregaUmeeUpdate,
    db: Session = Depends(get_db),
    _user=Depends(get_current_user),
):
    if _user.get("id_rol") not in ROLES_ESCRITURA:
        raise HTTPException(status_code=403, detail="No tiene permisos para actualizar entregas UMEE")
    service.validar_scope_expediente(db, _user, id_solicitud)
    try:
        data = service.actualizar_entrega(db, id_solicitud, id_entrega, body.model_dump(), _user.get("id_usuario"))
        if not data:
            raise HTTPException(status_code=404, detail="Entrega no encontrada")
        return DataItemResponse(message="Entrega actualizada correctamente", data=data)
    except HTTPException:
        raise
    except Exception as e:
        raise db_error(e)


@router.put(
    "/expedientes/{id_solicitud}/entregas/{id_entrega}/detalle/{id_detalle}",
    tags=[TAG_UMEE],
    response_model=DataItemResponse[EntregaUmeeResponse],
    summary="Actualizar detalle de entrega (registro cantidades)",
    description="Actualiza cantidades despachadas/entregadas acumuladas y datos de línea para registro de distribución/descargo operativo.",
)
def actualizar_entrega_detalle(
    id_solicitud: int,
    id_entrega: int,
    id_detalle: int,
    body: EntregaDetalleCreate,
    db: Session = Depends(get_db),
    _user=Depends(get_current_user),
):
    if _user.get("id_rol") not in ROLES_ESCRITURA:
        raise HTTPException(status_code=403, detail="No tiene permisos para actualizar detalle de entrega")
    service.validar_scope_expediente(db, _user, id_solicitud)
    try:
        data = service.actualizar_entrega_detalle(db, id_solicitud, id_entrega, id_detalle, body.model_dump())
        if not data:
            raise HTTPException(status_code=404, detail="Entrega o detalle no encontrado")
        return DataItemResponse(message="Detalle de entrega actualizado correctamente", data=data)
    except HTTPException:
        raise
    except Exception as e:
        raise db_error(e)
