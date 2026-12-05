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


def _svc(db: Session) -> AlmacenesService:
    return AlmacenesService(db)


def _http_error(e: Exception):
    msg = str(e) or "Error en almacenes"
    low = msg.lower()
    if low.startswith("conflicto:"):
        raise HTTPException(status_code=409, detail=msg.replace("CONFLICTO:", "", 1).replace("conflicto:", "", 1).strip())
    if "no encontr" in low or "no existe" in low:
        raise HTTPException(status_code=404, detail=msg)
    if "fuera de" in low or "solo lectura" in low or "no autorizado" in low or "solo videci" in low:
        raise HTTPException(status_code=403, detail=msg)
    if "ya fue despach" in low or "doble" in low or "estado actual" in low or ("cerrada" in low and "pecosa" in low) or "insuficiente" in low:
        raise HTTPException(status_code=409, detail=msg)
    if "no válido" in low or "no valido" in low or "obligatorio" in low or "excede" in low or "debe" in low or "ya existe" in low or "no coincide" in low or "falta" in low:
        raise HTTPException(status_code=400, detail=msg)
    raise HTTPException(status_code=500, detail=f"Error interno almacenes: {msg}")


# === ALMACENES CRUD ===
@router.get("", summary="Listar almacenes (más recientes primero)")
def listar_almacenes(
    request: Request,
    limit: int = Query(100, ge=1, le=500, description="Cantidad (más recientes primero)"),
    skip: int = Query(0, ge=0, description="Offset de paginación"),
    todos: bool = Query(False, description="Devolver todos sin paginar"),
    nivel: Optional[Literal["municipal", "departamental", "nacional"]] = Query(None, description="Filtrar por nivel"),
    estado: Optional[Literal["ACTIVO", "INACTIVO", "MANTENIMIENTO"]] = Query(None, description="Filtrar por estado"),
    q: Optional[str] = Query(None, description="Búsqueda por nombre/código/dirección"),
    id_municipio: Optional[int] = Query(None, description="Filtrar por municipio"),
    id_departamento: Optional[int] = Query(None, description="Filtrar por departamento"),
    id_responsable_operativo: Optional[int] = Query(None, description="Filtrar por responsable operativo"),
    order_by: Optional[Literal["reciente", "nombre_asc", "nombre_desc", "codigo_asc"]] = Query(None, description="Orden"),
    db: Session = Depends(get_db),
    user=Depends(get_current_user),
):
    try:
        data, total = _svc(db).listar_almacenes(user, limit=limit, skip=skip, todos=todos, nivel=nivel, estado=estado, q=q, id_municipio=id_municipio, id_departamento=id_departamento, id_responsable_operativo=id_responsable_operativo, order_by=order_by)
        return success_response(message="Almacenes listados", data=data, total=total)
    except Exception as e:
        _http_error(e)


@router.get("/entradas", summary="Listar entradas/NEA (más recientes primero)")
def listar_entradas(
    limit: int = Query(100, ge=1, le=500, description="Cantidad (más recientes primero)"),
    skip: int = Query(0, ge=0, description="Offset de paginación"),
    todos: bool = Query(False, description="Devolver todos sin paginar"),
    id_almacen: Optional[int] = Query(None, description="Filtrar por almacén"),
    tipo: Optional[str] = Query(None, description="Filtrar por tipo de entrada"),
    estado: Optional[str] = Query(None, description="Filtrar por estado"),
    id_evento_rida: Optional[int] = Query(None, description="Filtrar por evento RIDA"),
    id_proveedor: Optional[int] = Query(None, description="Filtrar por proveedor/donante"),
    donante_q: Optional[str] = Query(None, description="Búsqueda por nombre de donante"),
    q: Optional[str] = Query(None, description="Búsqueda por nro NEA/proveedor/observación"),
    fecha_desde: Optional[date] = Query(None, description="Fecha desde"),
    fecha_hasta: Optional[date] = Query(None, description="Fecha hasta"),
    order_by: Optional[Literal["reciente", "fecha_asc", "fecha_desc"]] = Query(None, description="Orden"),
    db: Session = Depends(get_db),
    user=Depends(get_current_user),
):
    try:
        data, total = _svc(db).listar_entradas(
            id_almacen, user, limit=limit, skip=skip, todos=todos, tipo=tipo, estado=estado,
            q=q, fecha_desde=fecha_desde.isoformat() if fecha_desde else None,
            fecha_hasta=fecha_hasta.isoformat() if fecha_hasta else None,
            id_evento_rida=id_evento_rida, id_proveedor=id_proveedor, donante_q=donante_q, order_by=order_by,
        )
        return success_response(message="Entradas listadas", data=data, total=total)
    except Exception as e:
        _http_error(e)


@router.get("/salidas", summary="Listar salidas/PECOSA (más recientes primero)")
def listar_salidas(
    limit: int = Query(100, ge=1, le=500, description="Cantidad (más recientes primero)"),
    skip: int = Query(0, ge=0, description="Offset de paginación"),
    todos: bool = Query(False, description="Devolver todos sin paginar"),
    id_almacen: Optional[int] = Query(None),
    id_solicitud: Optional[int] = Query(None),
    id_evento_rida: Optional[int] = Query(None),
    id_departamento: Optional[int] = Query(None),
    id_municipio: Optional[int] = Query(None),
    tipo: Optional[Literal["AYUDA_HUMANITARIA", "INSUMOS_REHABILITACION", "EQUIPAMIENTO_UMEE"]] = Query(None),
    estado: Optional[str] = Query(None),
    estado_despacho: Optional[Literal["GENERADA", "EN_PREPARACION", "PREPARADA", "DESPACHADA"]] = Query(None),
    q: Optional[str] = Query(None, description="Búsqueda por nro orden/receptor/motivo"),
    fecha_desde: Optional[date] = Query(None),
    fecha_hasta: Optional[date] = Query(None),
    order_by: Optional[Literal["reciente", "fecha_asc", "fecha_desc"]] = Query(None),
    db: Session = Depends(get_db),
    user=Depends(get_current_user),
):
    try:
        data, total = _svc(db).listar_pecosas(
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
            fecha_desde=fecha_desde.isoformat() if fecha_desde else None,
            fecha_hasta=fecha_hasta.isoformat() if fecha_hasta else None,
            order_by=order_by,
            limit=limit,
            skip=skip,
            todos=todos,
        )
        return success_response(message="PECOSAs listadas", data=data, total=total)
    except Exception as e:
        _http_error(e)


# === REPORTES ===
@router.get("/reportes/resumen", summary="Resumen/dashboard de almacenes")
def reportes_resumen(
    id_departamento: Optional[int] = Query(None),
    id_municipio: Optional[int] = Query(None),
    id_almacen: Optional[int] = Query(None),
    db: Session = Depends(get_db),
    user=Depends(get_current_user),
):
    try:
        data = _svc(db).reportes_resumen(user, id_departamento=id_departamento, id_municipio=id_municipio, id_almacen=id_almacen)
        return success_response(message="Resumen de almacenes", data=data)
    except Exception as e:
        _http_error(e)


@router.get("/reportes/stock-por-articulo", summary="Stock consolidado por artículo")
def reportes_stock_por_articulo(
    id_almacen: Optional[int] = Query(None),
    id_departamento: Optional[int] = Query(None),
    id_municipio: Optional[int] = Query(None),
    q: Optional[str] = Query(None),
    stock_bajo: Optional[bool] = Query(None),
    limit: int = Query(100, ge=1, le=500),
    skip: int = Query(0, ge=0),
    todos: bool = Query(False),
    db: Session = Depends(get_db),
    user=Depends(get_current_user),
):
    try:
        data, total = _svc(db).reportes_stock_por_articulo(user, id_almacen=id_almacen, id_departamento=id_departamento, id_municipio=id_municipio, q=q, stock_bajo=stock_bajo, limit=limit, skip=skip, todos=todos)
        return success_response(message="Stock por artículo", data=data, total=total)
    except Exception as e:
        _http_error(e)


@router.get("/reportes/movimientos", summary="Serie de movimientos por día")
def reportes_movimientos(
    id_almacen: Optional[int] = Query(None),
    id_departamento: Optional[int] = Query(None),
    id_municipio: Optional[int] = Query(None),
    fecha_desde: Optional[date] = Query(None),
    fecha_hasta: Optional[date] = Query(None),
    db: Session = Depends(get_db),
    user=Depends(get_current_user),
):
    try:
        data = _svc(db).reportes_movimientos(user, id_almacen=id_almacen, id_departamento=id_departamento, id_municipio=id_municipio, fecha_desde=fecha_desde.isoformat() if fecha_desde else None, fecha_hasta=fecha_hasta.isoformat() if fecha_hasta else None)
        return success_response(message="Reporte de movimientos", data=data, total=len(data))
    except Exception as e:
        _http_error(e)


@router.get("/reportes/donaciones", summary="Reporte de donaciones por donante/evento/almacén/artículo")
def reportes_donaciones(
    id_departamento: Optional[int] = Query(None),
    id_municipio: Optional[int] = Query(None),
    id_almacen: Optional[int] = Query(None),
    id_evento_rida: Optional[int] = Query(None),
    id_proveedor: Optional[int] = Query(None),
    fecha_desde: Optional[date] = Query(None),
    fecha_hasta: Optional[date] = Query(None),
    q: Optional[str] = Query(None, description="Búsqueda por donante, NEA o artículo"),
    group_by: Literal["donante", "evento", "almacen", "articulo", "detalle"] = Query("donante"),
    limit: int = Query(100, ge=1, le=500),
    skip: int = Query(0, ge=0),
    todos: bool = Query(False),
    db: Session = Depends(get_db),
    user=Depends(get_current_user),
):
    try:
        data, total = _svc(db).reportes_donaciones(
            user, id_departamento=id_departamento, id_municipio=id_municipio, id_almacen=id_almacen,
            id_evento_rida=id_evento_rida, id_proveedor=id_proveedor,
            fecha_desde=fecha_desde.isoformat() if fecha_desde else None,
            fecha_hasta=fecha_hasta.isoformat() if fecha_hasta else None,
            q=q, group_by=group_by, limit=limit, skip=skip, todos=todos,
        )
        return success_response(message="Reporte de donaciones", data=data, total=total)
    except Exception as e:
        _http_error(e)


@router.get("/{id_almacen}", summary="Obtener almacén por ID")
def obtener_almacen(id_almacen: int, db: Session = Depends(get_db), user=Depends(get_current_user)):
    try:
        data = _svc(db)._get_almacen_or_404(id_almacen, user)
        return success_response(data)
    except Exception as e:
        _http_error(e)


@router.post("", summary="Crear almacén")
def crear_almacen(body: AlmacenCreate, request: Request, db: Session = Depends(get_db), user=Depends(get_current_user)):
    try:
        svc = _svc(db)
        if not svc._puede_escribir_almacenes(user):
            raise HTTPException(status_code=403, detail="No autorizado para crear almacenes")
        data = svc.crear_almacen(body.model_dump(), user)
        return success_response(data)
    except HTTPException:
        raise
    except Exception as e:
        _http_error(e)


@router.put("/{id_almacen}", summary="Actualizar almacén")
def actualizar_almacen(id_almacen: int, body: AlmacenUpdate, db: Session = Depends(get_db), user=Depends(get_current_user)):
    try:
        svc = _svc(db)
        if not svc._puede_escribir_almacenes(user):
            raise HTTPException(status_code=403, detail="No autorizado para modificar almacenes")
        svc._get_almacen_or_404(id_almacen, user, write=True)
        data = svc.actualizar_almacen(id_almacen, body.model_dump(exclude_unset=True), user)
        return success_response(data)
    except HTTPException:
        raise
    except Exception as e:
        _http_error(e)


@router.delete("/{id_almacen}", summary="Inactivar almacén")
def eliminar_almacen(id_almacen: int, db: Session = Depends(get_db), user=Depends(get_current_user)):
    try:
        ok = _svc(db).eliminar_almacen(id_almacen, user)
        return success_response({"eliminado": ok})
    except Exception as e:
        _http_error(e)


# === SOLICITUDES DE SALIDA ===
@router.post("/{id_almacen}/solicitudes-salida", summary="Crear solicitud de salida")
def crear_solicitud_salida(id_almacen: int, body: AlmacenSolicitudCreate, db: Session = Depends(get_db), user=Depends(get_current_user)):
    try:
        svc = _svc(db)
        svc._get_almacen_or_404(id_almacen, user, write=True)
        if not svc._puede_escribir_almacenes(user):
            raise HTTPException(status_code=403, detail="No autorizado para crear solicitudes")
        data = svc.crear_solicitud_salida(id_almacen, body.model_dump(), user)
        return success_response(data)
    except HTTPException:
        raise
    except Exception as e:
        _http_error(e)


@router.get("/{id_almacen}/solicitudes-salida", summary="Listar solicitudes de salida por almacén")
def listar_solicitudes_salida(
    id_almacen: int,
    limit: int = Query(100, ge=1, le=500),
    skip: int = Query(0, ge=0),
    todos: bool = Query(False),
    estado: Optional[str] = Query(None),
    tipo: Optional[str] = Query(None),
    q: Optional[str] = Query(None),
    id_solicitud: Optional[int] = Query(None),
    fecha_desde: Optional[date] = Query(None),
    fecha_hasta: Optional[date] = Query(None),
    order_by: Optional[Literal["reciente", "fecha_asc", "fecha_desc"]] = Query(None),
    db: Session = Depends(get_db),
    user=Depends(get_current_user),
):
    try:
        data, total = _svc(db).listar_solicitudes_salida(id_almacen, user, limit=limit, skip=skip, todos=todos, estado=estado, tipo=tipo, q=q, id_solicitud=id_solicitud, fecha_desde=fecha_desde.isoformat() if fecha_desde else None, fecha_hasta=fecha_hasta.isoformat() if fecha_hasta else None, order_by=order_by)
        return success_response(message="Solicitudes listadas", data=data, total=total)
    except Exception as e:
        _http_error(e)


@router.post("/{id_almacen}/solicitudes-salida/{id_solicitud_salida}/aprobar", summary="Aprobar solicitud de salida")
def aprobar_solicitud(id_almacen: int, id_solicitud_salida: int, body: AlmacenSolicitudAprobar, db: Session = Depends(get_db), user=Depends(get_current_user)):
    try:
        svc = _svc(db)
        svc._get_almacen_or_404(id_almacen, user, write=True)
        data = svc.aprobar_solicitud_salida(id_solicitud_salida, body.model_dump(), user)
        return success_response(data)
    except Exception as e:
        _http_error(e)


@router.post("/{id_almacen}/solicitudes-salida/{id_solicitud_salida}/rechazar", summary="Rechazar solicitud de salida")
def rechazar_solicitud(id_almacen: int, id_solicitud_salida: int, body: AlmacenSolicitudRechazar, db: Session = Depends(get_db), user=Depends(get_current_user)):
    try:
        svc = _svc(db)
        svc._get_almacen_or_404(id_almacen, user, write=True)
        data = svc.rechazar_solicitud_salida(id_solicitud_salida, body.model_dump(), user)
        return success_response(data)
    except Exception as e:
        _http_error(e)


# === COBERTURA ===
@router.get("/cobertura/necesidades-rida", summary="Cobertura de necesidades RIDA vs stock")
def cobertura_necesidades_rida(
    id_evento_rida: int = Query(None),
    id_solicitud: int = Query(None),
    id_municipio: int = Query(None),
    id_departamento: int = Query(None),
    id_almacen: int = Query(None, description="Limitar stock a un almacén concreto"),
    desglosar_prioridad: bool = Query(False, description="Añadir línea por prioridad (1 alta/2 media/3 baja)"),
    db: Session = Depends(get_db),
    user=Depends(get_current_user),
):
    try:
        data = _svc(db).cobertura_necesidades_rida({"id_evento_rida": id_evento_rida, "id_solicitud": id_solicitud, "id_municipio": id_municipio, "id_departamento": id_departamento, "id_almacen": id_almacen, "desglosar_prioridad": desglosar_prioridad}, user)
        return success_response(data)
    except Exception as e:
        _http_error(e)


# === NEA ===
@router.post("/{id_almacen}/entradas", summary="Crear entrada/NEA")
def crear_nea(id_almacen: int, body: NEACreate, db: Session = Depends(get_db), user=Depends(get_current_user)):
    try:
        svc = _svc(db)
        svc._get_almacen_or_404(id_almacen, user, write=True)
        if not svc._puede_escribir_almacenes(user):
            raise HTTPException(status_code=403, detail="No autorizado para crear entradas")
        data = svc.crear_nea(id_almacen, body.model_dump(), user)
        return success_response(data)
    except HTTPException:
        raise
    except Exception as e:
        _http_error(e)


@router.get("/entradas/{id_entrada}", summary="Obtener entrada/NEA por ID")
def obtener_entrada(id_entrada: int, db: Session = Depends(get_db), user=Depends(get_current_user)):
    try:
        data = _svc(db).obtener_entrada(id_entrada, user)
        return success_response(data)
    except Exception as e:
        _http_error(e)


# === PECOSA ===
@router.post("/{id_almacen}/salidas", summary="Crear PECOSA/salida")
def crear_pecosa(id_almacen: int, body: PECOSACreate, db: Session = Depends(get_db), user=Depends(get_current_user)):
    try:
        svc = _svc(db)
        svc._get_almacen_or_404(id_almacen, user, write=True)
        if not svc._puede_escribir_almacenes(user):
            raise HTTPException(status_code=403, detail="No autorizado para crear salidas")
        data = svc.crear_pecosa(id_almacen, body.model_dump(), user)
        return success_response(data)
    except HTTPException:
        raise
    except Exception as e:
        _http_error(e)


@router.get("/solicitudes/{id_solicitud}/pecosas", summary="Listar PECOSAs por solicitud")
def listar_pecosas_por_solicitud(
    id_solicitud: int,
    limit: int = Query(100, ge=1, le=500),
    skip: int = Query(0, ge=0),
    todos: bool = Query(False),
    tipo: Optional[Literal["AYUDA_HUMANITARIA", "INSUMOS_REHABILITACION", "EQUIPAMIENTO_UMEE"]] = Query(None),
    estado: Optional[str] = Query(None),
    estado_despacho: Optional[Literal["GENERADA", "EN_PREPARACION", "PREPARADA", "DESPACHADA"]] = Query(None),
    q: Optional[str] = Query(None),
    fecha_desde: Optional[date] = Query(None),
    fecha_hasta: Optional[date] = Query(None),
    order_by: Optional[Literal["reciente", "fecha_asc", "fecha_desc"]] = Query(None),
    db: Session = Depends(get_db),
    user=Depends(get_current_user),
):
    try:
        data, total = _svc(db).listar_pecosas(user, id_solicitud=id_solicitud, tipo=tipo, estado=estado, estado_despacho=estado_despacho, q=q, fecha_desde=fecha_desde.isoformat() if fecha_desde else None, fecha_hasta=fecha_hasta.isoformat() if fecha_hasta else None, order_by=order_by, limit=limit, skip=skip, todos=todos)
        return success_response(message="PECOSAs listadas", data=data, total=total)
    except Exception as e:
        _http_error(e)


@router.get("/salidas/{id_entrega}", summary="Obtener PECOSA por ID")
def obtener_pecosa(id_entrega: int, db: Session = Depends(get_db), user=Depends(get_current_user)):
    try:
        data = _svc(db).obtener_pecosa(id_entrega, user)
        return success_response(data)
    except Exception as e:
        _http_error(e)


@router.post("/salidas/{id_entrega}/despachar", summary="Despachar PECOSA")
def despachar_pecosa(id_entrega: int, body: DespacharPECOSARequest | None = None, db: Session = Depends(get_db), user=Depends(get_current_user)):
    try:
        svc = _svc(db)
        if not svc._puede_escribir_almacenes(user):
            raise HTTPException(status_code=403, detail="No autorizado para despachar")
        data = svc.despachar_pecosa(id_entrega, body.model_dump() if body else {}, user)
        return success_response(data)
    except HTTPException:
        raise
    except Exception as e:
        _http_error(e)


@router.post("/salidas/{id_entrega}/acta-municipio", summary="Registrar acta entrega municipio")
def acta_entrega_municipio(id_entrega: int, body: ActaEntregaMunicipioCreate, db: Session = Depends(get_db), user=Depends(get_current_user)):
    try:
        svc = _svc(db)
        if not svc._puede_escribir_almacenes(user):
            raise HTTPException(status_code=403, detail="No autorizado para registrar actas")
        data = svc.crear_acta_entrega(id_entrega, body.model_dump(), user, "ACTA_ENTREGA_MUNICIPIO")
        return success_response(data)
    except HTTPException:
        raise
    except Exception as e:
        _http_error(e)


@router.post("/salidas/{id_entrega}/descargo", summary="Registrar acta descargo")
def acta_descargo(id_entrega: int, body: ActaDescargoCreate, db: Session = Depends(get_db), user=Depends(get_current_user)):
    try:
        svc = _svc(db)
        if not svc._puede_escribir_almacenes(user):
            raise HTTPException(status_code=403, detail="No autorizado para registrar actas")
        data = svc.crear_acta_entrega(id_entrega, body.model_dump(), user, "ACTA_DESCARGO")
        return success_response(data)
    except HTTPException:
        raise
    except Exception as e:
        _http_error(e)


@router.get("/salidas/{id_entrega}/actas", summary="Listar actas de una PECOSA")
def listar_actas_pecosa(id_entrega: int, db: Session = Depends(get_db), user=Depends(get_current_user)):
    try:
        data = _svc(db).listar_actas_pecosa(id_entrega, user)
        return success_response(message="Actas listadas", data=data, total=len(data))
    except Exception as e:
        _http_error(e)


@router.post("/solicitudes/{id_solicitud}/maquinaria", summary="Registrar maquinaria rehabilitación")
def registrar_maquinaria_rehab(id_solicitud: int, body: MaquinariaRehabCreate, db: Session = Depends(get_db), user=Depends(get_current_user)):
    try:
        svc = _svc(db)
        if not svc._puede_escribir_almacenes(user):
            raise HTTPException(status_code=403, detail="No autorizado para registrar maquinaria")
        payload = body.model_dump()
        payload["id_solicitud"] = id_solicitud
        data = svc.registrar_maquinaria(payload, user)
        return success_response(data)
    except HTTPException:
        raise
    except Exception as e:
        _http_error(e)


@router.get("/{id_almacen}/salidas/{id_entrega}/pendiente-entregar")
def pendiente_entregar(id_almacen: int, id_entrega: int, db: Session = Depends(get_db), user=Depends(get_current_user)):
    svc = AlmacenesService(db)
    data = svc.pendiente_entregar(id_entrega)
    return success_response(data)


@router.post("/{id_almacen}/salidas/{id_entrega}/cerrar", summary="Cerrar PECOSA")
def cerrar_pecosa(id_almacen: int, id_entrega: int, db: Session = Depends(get_db), user=Depends(get_current_user)):
    try:
        svc = _svc(db)
        svc._get_almacen_or_404(id_almacen, user, write=True)
        data = svc.cerrar_pecosa(id_entrega, user)
        return success_response(data)
    except Exception as e:
        _http_error(e)


# === ENTREGA A BENEFICIARIOS ===
@router.get("/salidas/{id_entrega}/entregas-beneficiario", summary="Listar entregas a beneficiarios por PECOSA")
def listar_entregas_beneficiario(
    id_entrega: int,
    limit: int = Query(100, ge=1, le=500),
    skip: int = Query(0, ge=0),
    todos: bool = Query(False),
    q: Optional[str] = Query(None, description="Filtrar por CI, nombre, código o local_uuid"),
    evidencia: Optional[Literal["completa", "incompleta"]] = Query(None, description="Filtrar por cumplimiento de evidencia"),
    id_familia: Optional[int] = Query(None),
    fecha_desde: Optional[date] = Query(None),
    fecha_hasta: Optional[date] = Query(None),
    order_by: Optional[Literal["reciente", "fecha_asc", "fecha_desc"]] = Query(None),
    db: Session = Depends(get_db),
    user=Depends(get_current_user),
):
    try:
        data, total = _svc(db).listar_entregas_beneficiario(id_entrega, user, limit=limit, skip=skip, todos=todos, q=q, evidencia=evidencia, id_familia=id_familia, fecha_desde=fecha_desde.isoformat() if fecha_desde else None, fecha_hasta=fecha_hasta.isoformat() if fecha_hasta else None, order_by=order_by)
        return success_response(message="Entregas a beneficiarios listadas", data=data, total=total)
    except Exception as e:
        _http_error(e)


@router.post("/salidas/{id_entrega}/entregar-beneficiario", summary="Registrar entrega a beneficiario")
def entregar_beneficiario(id_entrega: int, body: EntregaBeneficiarioCreate, db: Session = Depends(get_db), user=Depends(get_current_user)):
    try:
        svc = _svc(db)
        if not svc._puede_escribir_almacenes(user):
            raise HTTPException(status_code=403, detail="No autorizado para registrar entrega a beneficiario")
        data = svc.entregar_beneficiario(id_entrega, body.model_dump(), user)
        return success_response(data)
    except HTTPException:
        raise
    except Exception as e:
        _http_error(e)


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


@router.post("/entregas/sync/push", summary="Sincronizar entregas offline")
def sincronizar_entregas_lote(body: EntregaSyncLoteCreate, db: Session = Depends(get_db), user=Depends(get_current_user)):
    try:
        svc = _svc(db)
        if not svc._puede_escribir_almacenes(user):
            raise HTTPException(status_code=403, detail="No autorizado para sincronizar entregas")
        data = svc.sincronizar_entregas_lote(body.model_dump(), user)
        return success_response(message="Sync de entregas procesado", data=data)
    except HTTPException:
        raise
    except Exception as e:
        _http_error(e)


@router.get("/entregas/sync/pull", summary="Listar PECOSAs para sincronización offline")
def pull_entregas_sync(
    limit: int = Query(200, ge=1, le=1000),
    skip: int = Query(0, ge=0),
    todos: bool = Query(False),
    id_entrega: Optional[int] = Query(None),
    id_almacen: Optional[int] = Query(None),
    estado_despacho: Optional[str] = Query(None),
    fecha_desde: Optional[date] = Query(None),
    fecha_hasta: Optional[date] = Query(None),
    dispositivo_id: Optional[str] = Query(None),
    db: Session = Depends(get_db),
    user=Depends(get_current_user),
):
    try:
        data, total = _svc(db).pull_entregas_sync(user, id_entrega=id_entrega, dispositivo_id=dispositivo_id, id_almacen=id_almacen, estado_despacho=estado_despacho, fecha_desde=fecha_desde.isoformat() if fecha_desde else None, fecha_hasta=fecha_hasta.isoformat() if fecha_hasta else None, limit=limit, skip=skip, todos=todos)
        return success_response(message="PECOSAs para sincronizar", data=data, total=total)
    except Exception as e:
        _http_error(e)


# === STOCK Y KARDEX ===
@router.get("/{id_almacen}/stock", summary="Listar stock por almacén")
def stock_almacen(
    id_almacen: int,
    limit: int = Query(100, ge=1, le=500, description="Cantidad"),
    skip: int = Query(0, ge=0, description="Offset"),
    todos: bool = Query(False, description="Devolver todos sin paginar"),
    q: Optional[str] = Query(None, description="Búsqueda por artículo/lote/id_articulo"),
    id_articulo: Optional[int] = Query(None),
    lote: Optional[str] = Query(None),
    fecha_vencimiento_desde: Optional[date] = Query(None),
    fecha_vencimiento_hasta: Optional[date] = Query(None),
    stock_bajo: Optional[bool] = Query(None, description="Solo items con stock <= stock_minimo"),
    con_stock: Optional[bool] = Query(None, description="true: disponible>0, false: disponible<=0"),
    order_by: Optional[Literal["articulo_asc", "articulo_desc", "cantidad_desc", "cantidad_asc", "vencimiento_asc", "vencimiento_desc", "reciente"]] = Query(None),
    db: Session = Depends(get_db),
    user=Depends(get_current_user),
):
    try:
        data, total = _svc(db).listar_stock(
            id_almacen, user, limit=limit, skip=skip, todos=todos, q=q, id_articulo=id_articulo, lote=lote,
            fecha_vencimiento_desde=fecha_vencimiento_desde.isoformat() if fecha_vencimiento_desde else None,
            fecha_vencimiento_hasta=fecha_vencimiento_hasta.isoformat() if fecha_vencimiento_hasta else None,
            stock_bajo=stock_bajo, con_stock=con_stock, order_by=order_by,
        )
        return success_response(message="Stock listado", data=data, total=total)
    except Exception as e:
        _http_error(e)


@router.get("/{id_almacen}/kardex", summary="Listar kardex por almacén (más reciente primero)")
def kardex_almacen(
    id_almacen: int,
    limit: int = Query(100, ge=1, le=500, description="Cantidad (más recientes primero)"),
    skip: int = Query(0, ge=0, description="Offset de paginación"),
    todos: bool = Query(False, description="Devolver todos sin paginar"),
    id_articulo: Optional[int] = Query(None, description="Filtrar por artículo"),
    tipo_movimiento: Optional[str] = Query(None, description="ENTRADA|SALIDA|AJUSTE"),
    referencia_tipo: Optional[str] = Query(None, description="NEA|PECOSA|CONTEO|ANULACION|OTRO"),
    referencia_id: Optional[int] = Query(None),
    fecha_desde: Optional[str] = Query(None, description="Fecha/hora desde (inclusive, ISO)"),
    fecha_hasta: Optional[str] = Query(None, description="Fecha/hasta (inclusive por día si YYYY-MM-DD)"),
    q: Optional[str] = Query(None, description="Búsqueda por artículo, nro documento, lote, observación, id"),
    lote: Optional[str] = Query(None),
    nro_documento: Optional[str] = Query(None),
    nro_orden: Optional[str] = Query(None, description="Alias de nro_documento"),
    id_usuario: Optional[int] = Query(None, description="Usuario que registró movimiento"),
    cantidad_min: Optional[float] = Query(None, ge=0),
    cantidad_max: Optional[float] = Query(None, ge=0),
    order_by: Optional[Literal["fecha_desc", "fecha_asc", "articulo_asc", "articulo_desc", "cantidad_desc", "cantidad_asc"]] = Query(None),
    incluir_saldo: bool = Query(False, description="Incluir saldo_resultante acumulado por artículo"),
    db: Session = Depends(get_db),
    user=Depends(get_current_user),
):
    try:
        tm = tipo_movimiento.upper().strip() if isinstance(tipo_movimiento, str) and tipo_movimiento.strip() else None
        rt = referencia_tipo.upper().strip() if isinstance(referencia_tipo, str) and referencia_tipo.strip() else None
        if tm and tm not in {"ENTRADA", "SALIDA", "AJUSTE"}:
            raise HTTPException(status_code=422, detail="tipo_movimiento debe ser ENTRADA, SALIDA o AJUSTE")
        if rt and rt not in {"NEA", "PECOSA", "CONTEO", "ANULACION", "OTRO"}:
            raise HTTPException(status_code=422, detail="referencia_tipo inválido")
        data, total = _svc(db).listar_kardex(
            id_almacen, user, limit=limit, skip=skip, todos=todos, id_articulo=id_articulo,
            tipo_movimiento=tm, referencia_tipo=rt, referencia_id=referencia_id,
            fecha_desde=fecha_desde, fecha_hasta=fecha_hasta,
            q=q, lote=lote, nro_documento=nro_documento, nro_orden=nro_orden, id_usuario=id_usuario,
            cantidad_min=cantidad_min, cantidad_max=cantidad_max, order_by=order_by, incluir_saldo=incluir_saldo,
        )
        return success_response(message="Kardex listado", data=data, total=total)
    except HTTPException:
        raise
    except Exception as e:
        _http_error(e)
