from datetime import date
from typing import Literal, Optional
from uuid import UUID

from fastapi import APIRouter, Depends, File, Form, HTTPException, Query, Request, UploadFile
from sqlalchemy.orm import Session

from api.common.responses import success_response
from api.core.auth import get_current_user
from api.core.db import get_db

from .schemas import *
from .service import AlmacenesService

router = APIRouter(prefix="/almacenes", tags=["almacenes"])


# === ALMACENES CRUD ===
@router.get("")
def listar_almacenes(
    request: Request,
    limit: int = Query(100, ge=1, le=500),
    skip: int = Query(0, ge=0),
    todos: bool = Query(False),
    nivel: Optional[Literal["municipal", "departamental", "nacional"]] = Query(None),
    estado: Optional[Literal["ACTIVO", "INACTIVO", "MANTENIMIENTO"]] = Query(None),
    q: Optional[str] = Query(None),
    id_municipio: Optional[int] = Query(None),
    id_departamento: Optional[int] = Query(None),
    db: Session = Depends(get_db),
    user=Depends(get_current_user),
):
    svc = AlmacenesService(db)
    data, total = svc.listar_almacenes(user, limit=limit, skip=skip, todos=todos, nivel=nivel, estado=estado, q=q, id_municipio=id_municipio, id_departamento=id_departamento)
    return success_response(message="Almacenes listados", data=data, total=total)


@router.get("/entradas")
def listar_entradas(
    limit: int = Query(100, ge=1, le=500),
    skip: int = Query(0, ge=0),
    todos: bool = Query(False),
    id_almacen: Optional[int] = Query(None),
    tipo: Optional[str] = Query(None),
    estado: Optional[str] = Query(None),
    q: Optional[str] = Query(None),
    fecha_desde: Optional[date] = Query(None),
    fecha_hasta: Optional[date] = Query(None),
    db: Session = Depends(get_db),
    user=Depends(get_current_user),
):
    svc = AlmacenesService(db)
    data, total = svc.listar_entradas(id_almacen, user, limit=limit, skip=skip, todos=todos, tipo=tipo, estado=estado, q=q, fecha_desde=fecha_desde.isoformat() if fecha_desde else None, fecha_hasta=fecha_hasta.isoformat() if fecha_hasta else None)
    return success_response(message="Entradas listadas", data=data, total=total)


@router.get("/salidas")
def listar_salidas(
    limit: int = Query(100, ge=1, le=500),
    skip: int = Query(0, ge=0),
    todos: bool = Query(False),
    id_almacen: Optional[int] = Query(None),
    id_solicitud: Optional[int] = Query(None),
    id_evento_rida: Optional[int] = Query(None),
    id_departamento: Optional[int] = Query(None),
    id_municipio: Optional[int] = Query(None),
    tipo: Optional[Literal["AYUDA_HUMANITARIA", "INSUMOS_REHABILITACION", "EQUIPAMIENTO_UMEE"]] = Query(None),
    estado: Optional[str] = Query(None),
    estado_despacho: Optional[Literal["GENERADA", "EN_PREPARACION", "PREPARADA", "DESPACHADA"]] = Query(None),
    q: Optional[str] = Query(None),
    db: Session = Depends(get_db),
    user=Depends(get_current_user),
):
    svc = AlmacenesService(db)
    data, total = svc.listar_pecosas(
        user,
        id_solicitud=id_solicitud,
        id_almacen=id_almacen,
        id_evento_rida=id_evento_rida,
        id_departamento=id_departamento,
        id_municipio=id_municipio,
        tipo=tipo,
        estado=estado,
        estado_despacho=estado_despacho,
        q=q,
        limit=limit,
        skip=skip,
        todos=todos,
    )
    return success_response(message="PECOSAs listadas", data=data, total=total)


@router.get("/{id_almacen}")
def obtener_almacen(id_almacen: int, db: Session = Depends(get_db), user=Depends(get_current_user)):
    svc = AlmacenesService(db)
    data = svc.obtener_almacen(id_almacen)
    return success_response(data)


@router.post("")
def crear_almacen(body: AlmacenCreate, request: Request, db: Session = Depends(get_db), user=Depends(get_current_user)):
    svc = AlmacenesService(db)
    data = svc.crear_almacen(body.model_dump(), user)
    return success_response(data)


@router.put("/{id_almacen}")
def actualizar_almacen(id_almacen: int, body: AlmacenUpdate, db: Session = Depends(get_db), user=Depends(get_current_user)):
    svc = AlmacenesService(db)
    data = svc.actualizar_almacen(id_almacen, body.model_dump(exclude_unset=True), user)
    return success_response(data)


@router.delete("/{id_almacen}")
def eliminar_almacen(id_almacen: int, db: Session = Depends(get_db), user=Depends(get_current_user)):
    svc = AlmacenesService(db)
    ok = svc.eliminar_almacen(id_almacen)
    return success_response({"eliminado": ok})


# === SOLICITUDES DE SALIDA ===
@router.post("/{id_almacen}/solicitudes-salida")
def crear_solicitud_salida(id_almacen: int, body: AlmacenSolicitudCreate, db: Session = Depends(get_db), user=Depends(get_current_user)):
    svc = AlmacenesService(db)
    try:
        data = svc.crear_solicitud_salida(id_almacen, body.model_dump(), user)
        return success_response(data)
    except Exception as e:
        raise HTTPException(status_code=400, detail=str(e))


@router.get("/{id_almacen}/solicitudes-salida")
def listar_solicitudes_salida(id_almacen: int, limit: int = Query(100, ge=1, le=500), skip: int = Query(0, ge=0), todos: bool = Query(False), estado: Optional[str] = Query(None), db: Session = Depends(get_db), user=Depends(get_current_user)):
    svc = AlmacenesService(db)
    data, total = svc.listar_solicitudes_salida(id_almacen, limit=limit, skip=skip, todos=todos, estado=estado)
    return success_response(message="Solicitudes listadas", data=data, total=total)


@router.post("/{id_almacen}/solicitudes-salida/{id_solicitud_salida}/aprobar")
def aprobar_solicitud(id_almacen: int, id_solicitud_salida: int, body: AlmacenSolicitudAprobar, db: Session = Depends(get_db), user=Depends(get_current_user)):
    svc = AlmacenesService(db)
    try:
        data = svc.aprobar_solicitud_salida(id_solicitud_salida, body.model_dump(), user)
        return success_response(data)
    except Exception as e:
        raise HTTPException(status_code=403, detail=str(e))


@router.post("/{id_almacen}/solicitudes-salida/{id_solicitud_salida}/rechazar")
def rechazar_solicitud(id_almacen: int, id_solicitud_salida: int, body: AlmacenSolicitudRechazar, db: Session = Depends(get_db), user=Depends(get_current_user)):
    svc = AlmacenesService(db)
    try:
        data = svc.rechazar_solicitud_salida(id_solicitud_salida, body.model_dump(), user)
        return success_response(data)
    except Exception as e:
        raise HTTPException(status_code=403, detail=str(e))


# === COBERTURA ===
@router.get("/cobertura/necesidades-rida")
def cobertura_necesidades_rida(id_solicitud: int = Query(None), id_municipio: int = Query(None), id_departamento: int = Query(None), db: Session = Depends(get_db), user=Depends(get_current_user)):
    svc = AlmacenesService(db)
    data = svc.cobertura_necesidades_rida({"id_solicitud": id_solicitud, "id_municipio": id_municipio, "id_departamento": id_departamento})
    return success_response(data)


# === NEA ===
@router.post("/{id_almacen}/entradas")
def crear_nea(id_almacen: int, body: NEACreate, db: Session = Depends(get_db), user=Depends(get_current_user)):
    svc = AlmacenesService(db)
    try:
        data = svc.crear_nea(id_almacen, body.model_dump(), user)
        return success_response(data)
    except Exception as e:
        raise HTTPException(status_code=400, detail=str(e))


@router.get("/entradas/{id_entrada}")
def obtener_entrada(id_entrada: int, db: Session = Depends(get_db), user=Depends(get_current_user)):
    svc = AlmacenesService(db)
    try:
        data = svc.obtener_entrada(id_entrada, user)
        return success_response(data)
    except Exception as e:
        raise HTTPException(status_code=404, detail=str(e))


# === PECOSA ===
@router.post("/{id_almacen}/salidas")
def crear_pecosa(id_almacen: int, body: PECOSACreate, db: Session = Depends(get_db), user=Depends(get_current_user)):
    svc = AlmacenesService(db)
    try:
        data = svc.crear_pecosa(id_almacen, body.model_dump(), user)
        return success_response(data)
    except Exception as e:
        raise HTTPException(status_code=409, detail=str(e))


@router.get("/solicitudes/{id_solicitud}/pecosas")
def listar_pecosas_por_solicitud(
    id_solicitud: int,
    limit: int = Query(100, ge=1, le=500),
    skip: int = Query(0, ge=0),
    todos: bool = Query(False),
    tipo: Optional[Literal["AYUDA_HUMANITARIA", "INSUMOS_REHABILITACION", "EQUIPAMIENTO_UMEE"]] = Query(None),
    estado: Optional[str] = Query(None),
    estado_despacho: Optional[Literal["GENERADA", "EN_PREPARACION", "PREPARADA", "DESPACHADA"]] = Query(None),
    db: Session = Depends(get_db),
    user=Depends(get_current_user),
):
    svc = AlmacenesService(db)
    data, total = svc.listar_pecosas(user, id_solicitud=id_solicitud, tipo=tipo, estado=estado, estado_despacho=estado_despacho, limit=limit, skip=skip, todos=todos)
    return success_response(message="PECOSAs listadas", data=data, total=total)


@router.get("/salidas/{id_entrega}")
def obtener_pecosa(id_entrega: int, db: Session = Depends(get_db), user=Depends(get_current_user)):
    svc = AlmacenesService(db)
    try:
        data = svc.obtener_pecosa(id_entrega, user)
        return success_response(data)
    except Exception as e:
        raise HTTPException(status_code=404, detail=str(e))


@router.post("/salidas/{id_entrega}/despachar")
def despachar_pecosa(id_entrega: int, body: DespacharPECOSARequest | None = None, db: Session = Depends(get_db), user=Depends(get_current_user)):
    svc = AlmacenesService(db)
    try:
        data = svc.despachar_pecosa(id_entrega, body.model_dump() if body else {}, user)
        return success_response(data)
    except Exception as e:
        raise HTTPException(status_code=409, detail=str(e))


@router.post("/salidas/{id_entrega}/acta-municipio")
def acta_entrega_municipio(id_entrega: int, body: ActaEntregaMunicipioCreate, db: Session = Depends(get_db), user=Depends(get_current_user)):
    svc = AlmacenesService(db)
    try:
        data = svc.crear_acta_entrega(id_entrega, body.model_dump(), user, "ACTA_ENTREGA_MUNICIPIO")
        return success_response(data)
    except Exception as e:
        raise HTTPException(status_code=422, detail=str(e))


@router.post("/salidas/{id_entrega}/descargo")
def acta_descargo(id_entrega: int, body: ActaDescargoCreate, db: Session = Depends(get_db), user=Depends(get_current_user)):
    svc = AlmacenesService(db)
    try:
        data = svc.crear_acta_entrega(id_entrega, body.model_dump(), user, "ACTA_DESCARGO")
        return success_response(data)
    except Exception as e:
        raise HTTPException(status_code=422, detail=str(e))


@router.post("/solicitudes/{id_solicitud}/maquinaria")
def registrar_maquinaria_rehab(id_solicitud: int, body: MaquinariaRehabCreate, db: Session = Depends(get_db), user=Depends(get_current_user)):
    svc = AlmacenesService(db)
    try:
        payload = body.model_dump()
        payload["id_solicitud"] = id_solicitud
        data = svc.registrar_maquinaria(payload, user)
        return success_response(data)
    except Exception as e:
        raise HTTPException(status_code=422, detail=str(e))


@router.get("/{id_almacen}/salidas/{id_entrega}/pendiente-entregar")
def pendiente_entregar(id_almacen: int, id_entrega: int, db: Session = Depends(get_db), user=Depends(get_current_user)):
    svc = AlmacenesService(db)
    data = svc.pendiente_entregar(id_entrega)
    return success_response(data)


@router.post("/{id_almacen}/salidas/{id_entrega}/cerrar")
def cerrar_pecosa(id_almacen: int, id_entrega: int, db: Session = Depends(get_db), user=Depends(get_current_user)):
    svc = AlmacenesService(db)
    try:
        data = svc.cerrar_pecosa(id_entrega, user)
        return success_response(data)
    except Exception as e:
        raise HTTPException(status_code=403, detail=str(e))


# === ENTREGA A BENEFICIARIOS ===
@router.get("/salidas/{id_entrega}/entregas-beneficiario")
def listar_entregas_beneficiario(
    id_entrega: int,
    limit: int = Query(100, ge=1, le=500),
    skip: int = Query(0, ge=0),
    todos: bool = Query(False),
    q: Optional[str] = Query(None, description="Filtrar por CI, nombre, código o local_uuid"),
    evidencia: Optional[Literal["completa", "incompleta"]] = Query(None, description="Filtrar por cumplimiento de evidencia"),
    db: Session = Depends(get_db),
    user=Depends(get_current_user),
):
    svc = AlmacenesService(db)
    data, total = svc.listar_entregas_beneficiario(id_entrega, user, limit=limit, skip=skip, todos=todos, q=q, evidencia=evidencia)
    return success_response(message="Entregas listadas", data=data, total=total)


@router.post("/salidas/{id_entrega}/entregar-beneficiario")
def entregar_beneficiario(id_entrega: int, body: EntregaBeneficiarioCreate, db: Session = Depends(get_db), user=Depends(get_current_user)):
    svc = AlmacenesService(db)
    try:
        data = svc.entregar_beneficiario(id_entrega, body.model_dump(), user)
        return success_response(data)
    except Exception as e:
        msg = str(e)
        status = 422 if any(x in msg.lower() for x in ("no coincide", "no existe", "no pertenece", "no válido")) else 409
        raise HTTPException(status_code=status, detail=msg)


@router.post("/entregas/{id_entrega_beneficiario}/evidencia", status_code=201)
def subir_evidencia_entrega(
    id_entrega_beneficiario: int,
    archivo: UploadFile = File(...),
    tipo_evidencia: Literal["FOTO_ENTREGA", "FOTO_IDENTIFICACION", "FOTO_BENEFICIARIO", "FIRMA_DIGITAL", "FIRMA_PUNTO_DIGITAL", "OTRO"] = Form(...),
    local_uuid_evidencia: Optional[UUID] = Form(None),
    lat: Optional[float] = Form(None),
    lon: Optional[float] = Form(None),
    precision_m: Optional[float] = Form(None),
    hora_dispositivo: Optional[str] = Form(None),
    fecha_captura: Optional[str] = Form(None),
    dispositivo_id: Optional[str] = Form(None),
    observaciones: Optional[str] = Form(None),
    es_principal: bool = Form(True),
    db: Session = Depends(get_db),
    user=Depends(get_current_user),
):
    svc = AlmacenesService(db)
    contents = archivo.file.read()
    try:
        data = svc.subir_evidencia(
            data={
                "id_entrega_beneficiario": id_entrega_beneficiario,
                "tipo_evidencia": tipo_evidencia,
                "local_uuid_evidencia": local_uuid_evidencia,
                "archivo_nombre": archivo.filename,
                "archivo_tipo_mime": archivo.content_type,
                "lat": lat,
                "lon": lon,
                "precision_m": precision_m,
                "hora_dispositivo": hora_dispositivo,
                "fecha_captura": fecha_captura,
                "dispositivo_id": dispositivo_id,
                "observaciones": observaciones,
                "es_principal": es_principal,
                "fuente": "ONLINE",
            },
            contents=contents,
            usuario=user,
        )
        return success_response(data)
    except Exception as e:
        raise HTTPException(status_code=422, detail=str(e))


@router.post("/evidencias/offline", status_code=201)
def subir_evidencia_offline(
    local_uuid_evidencia: UUID = Form(...),
    archivo: UploadFile = File(...),
    tipo_evidencia: Literal["FOTO_ENTREGA", "FOTO_IDENTIFICACION", "FOTO_BENEFICIARIO", "FIRMA_DIGITAL", "FIRMA_PUNTO_DIGITAL", "OTRO"] = Form(...),
    local_uuid_entrega: Optional[UUID] = Form(None),
    id_entrega: Optional[int] = Form(None),
    id_entrega_beneficiario: Optional[int] = Form(None),
    lat: Optional[float] = Form(None),
    lon: Optional[float] = Form(None),
    precision_m: Optional[float] = Form(None),
    hora_dispositivo: Optional[str] = Form(None),
    fecha_captura: Optional[str] = Form(None),
    dispositivo_id: Optional[str] = Form(None),
    ruta_local: Optional[str] = Form(None),
    observaciones: Optional[str] = Form(None),
    es_principal: bool = Form(True),
    db: Session = Depends(get_db),
    user=Depends(get_current_user),
):
    svc = AlmacenesService(db)
    contents = archivo.file.read()
    try:
        data = svc.subir_evidencia(
            data={
                "id_entrega_beneficiario": id_entrega_beneficiario,
                "local_uuid_entrega": local_uuid_entrega,
                "id_entrega": id_entrega,
                "tipo_evidencia": tipo_evidencia,
                "local_uuid_evidencia": local_uuid_evidencia,
                "archivo_nombre": archivo.filename,
                "archivo_tipo_mime": archivo.content_type,
                "ruta_local": ruta_local,
                "lat": lat,
                "lon": lon,
                "precision_m": precision_m,
                "hora_dispositivo": hora_dispositivo,
                "fecha_captura": fecha_captura,
                "dispositivo_id": dispositivo_id,
                "observaciones": observaciones,
                "es_principal": es_principal,
                "fuente": "OFFLINE",
            },
            contents=contents,
            usuario=user,
        )
        return success_response(data)
    except Exception as e:
        raise HTTPException(status_code=422, detail=str(e))


@router.post("/entregas/sync/push")
def sincronizar_entregas_lote(body: EntregaSyncLoteCreate, db: Session = Depends(get_db), user=Depends(get_current_user)):
    svc = AlmacenesService(db)
    try:
        data = svc.sincronizar_entregas_lote(body.model_dump(), user)
        return success_response(message="Sync de entregas procesado", data=data)
    except Exception as e:
        raise HTTPException(status_code=409, detail=str(e))


@router.get("/entregas/sync/pull")
def pull_entregas_sync(
    limit: int = Query(200, ge=1, le=1000),
    skip: int = Query(0, ge=0),
    todos: bool = Query(False),
    id_entrega: Optional[int] = Query(None),
    dispositivo_id: Optional[str] = Query(None),
    db: Session = Depends(get_db),
    user=Depends(get_current_user),
):
    svc = AlmacenesService(db)
    data, total = svc.pull_entregas_sync(user, id_entrega=id_entrega, dispositivo_id=dispositivo_id, limit=limit, skip=skip, todos=todos)
    return success_response(message="PECOSAs para sincronizar", data=data, total=total)


# === STOCK Y KARDEX ===
@router.get("/{id_almacen}/stock")
def stock_almacen(id_almacen: int, limit: int = Query(100, ge=1, le=500), skip: int = Query(0, ge=0), todos: bool = Query(False), q: Optional[str] = Query(None), id_articulo: Optional[int] = Query(None), db: Session = Depends(get_db), user=Depends(get_current_user)):
    svc = AlmacenesService(db)
    data, total = svc.listar_stock(id_almacen, limit=limit, skip=skip, todos=todos, q=q, id_articulo=id_articulo)
    return success_response(message="Stock listado", data=data, total=total)


@router.get("/{id_almacen}/kardex")
def kardex_almacen(id_almacen: int, limit: int = Query(100, ge=1, le=500), skip: int = Query(0, ge=0), todos: bool = Query(False), id_articulo: Optional[int] = Query(None), tipo_movimiento: Optional[Literal["ENTRADA", "SALIDA", "AJUSTE"]] = Query(None), referencia_tipo: Optional[Literal["NEA", "PECOSA", "CONTEO", "ANULACION", "OTRO"]] = Query(None), fecha_desde: Optional[date] = Query(None), fecha_hasta: Optional[date] = Query(None), db: Session = Depends(get_db), user=Depends(get_current_user)):
    svc = AlmacenesService(db)
    data, total = svc.listar_kardex(id_almacen, limit=limit, skip=skip, todos=todos, id_articulo=id_articulo, tipo_movimiento=tipo_movimiento, referencia_tipo=referencia_tipo, fecha_desde=fecha_desde.isoformat() if fecha_desde else None, fecha_hasta=fecha_hasta.isoformat() if fecha_hasta else None)
    return success_response(message="Kardex listado", data=data, total=total)
