from fastapi import HTTPException
from sqlalchemy import text
from sqlalchemy.orm import Session

from ..almacenes.service import AlmacenesService
from ..motor_aprobacion import service as motor_service
from ..rida.solicitudes.service import validar_scope_solicitud
from . import schemas


MODALIDAD_REHAB = 3


def _row(db: Session, query: str, params: dict | None = None):
    r = db.execute(text(query), params or {}).mappings().first()
    return dict(r) if r else None


def _rows(db: Session, query: str, params: dict | None = None):
    return [dict(r) for r in db.execute(text(query), params or {}).mappings().all()]


def obtener_expediente(db: Session, id_solicitud: int, user: dict) -> dict:
    sol = _row(db, """
        SELECT s.id_solicitud, s.id_evento_rida, s.id_modalidad, mo.codigo AS codigo_modalidad,
               mo.nombre AS nombre_modalidad, s.etapa, s.id_municipio, m.nombre AS nombre_municipio,
               s.id_departamento, d.nombre AS nombre_departamento, s.observaciones, s.fecha_inicio
        FROM rida.solicitud s
        JOIN rida.cat_modalidad mo ON mo.id_modalidad = s.id_modalidad
        LEFT JOIN shared.municipio m ON m.id = s.id_municipio
        LEFT JOIN shared.departamento d ON d.id = s.id_departamento
        WHERE s.id_solicitud = :id
    """, {"id": id_solicitud})
    if not sol or "REHABILITACION_INSUMOS" not in (sol.get("codigo_modalidad") or ""):
        raise HTTPException(status_code=404, detail="Expediente de rehabilitación e insumos no encontrado")
    validar_scope_solicitud(db, user, id_solicitud)

    pecosas, _total = AlmacenesService(db).listar_pecosas(
        user,
        id_solicitud=id_solicitud,
        tipo="INSUMOS_REHABILITACION",
        todos=True,
    )
    maquinaria = _rows(db, """
        SELECT em.*, i.codigo AS codigo_insumo, i.nombre AS nombre_insumo, e.nro_orden,
               u.nombre AS usuario_crea_nombre
        FROM rida.entrega_maquinaria em
        LEFT JOIN rida.cat_insumo_rehabilitacion i ON i.id_insumo = em.id_insumo_rehabilitacion
        LEFT JOIN rida.entrega e ON e.id_entrega = em.id_entrega
        LEFT JOIN usuarios.usuario u ON u.id_usuario = em.id_usuario_crea
        WHERE em.id_solicitud = :id
        ORDER BY em.id_entrega_maquinaria DESC
    """, {"id": id_solicitud})
    actas = _rows(db, """
        SELECT ae.*, d.nombre_original AS documento_nombre, d.path_archivo AS documento_path,
               e.nro_orden, m.nombre AS municipio_nombre
        FROM rida.acta_entrega ae
        JOIN rida.entrega e ON e.id_entrega = ae.id_entrega
        LEFT JOIN repositorio.documentos d ON d.id_documento = ae.id_documento
        LEFT JOIN shared.municipio m ON m.id = ae.id_municipio
        WHERE e.id_solicitud = :id
        ORDER BY ae.id_acta_entrega DESC
    """, {"id": id_solicitud})
    docs = _rows(db, """
        SELECT sd.*, r.nombre_paso AS requisito, r.instancia, r.es_documento, d.nombre_original, d.path_archivo
        FROM rida.solicitud_documento sd
        JOIN rida.cat_requisito r ON r.id_requisito = sd.id_requisito
        LEFT JOIN repositorio.documentos d ON d.id_documento = sd.id_documento
        WHERE sd.id_solicitud = :id
        ORDER BY r.instancia, r.orden, sd.id_solicitud_documento
    """, {"id": id_solicitud})

    workflow = motor_service.obtener_aprobacion(db, id_solicitud, "REHABILITACION_INSUMOS", user)
    despachadas = [p for p in pecosas if p.get("estado_despacho") == "DESPACHADA"]
    actas_municipio = [a for a in actas if a.get("tipo") == "ACTA_ENTREGA_MUNICIPIO"]
    descargos = [a for a in actas if a.get("tipo") == "ACTA_DESCARGO"]
    pendientes = []
    if not pecosas:
        pendientes.append("Falta crear PECOSA INSUMOS_REHABILITACION")
    elif not despachadas:
        pendientes.append("Falta despachar la PECOSA y descontar stock")
    if not actas_municipio:
        pendientes.append("Falta acta de entrega al municipio")
    if not descargos:
        pendientes.append("Falta acta/descargo VIDECI")

    return {
        "solicitud": sol,
        "workflow": workflow,
        "pecosas": pecosas,
        "maquinaria": maquinaria,
        "actas": actas,
        "documentos": docs,
        "pendientes": pendientes,
    }


def crear_pecosa_rehab(db: Session, id_solicitud: int, body: schemas.RehabPecosaCreate, user: dict) -> dict:
    validar_scope_solicitud(db, user, id_solicitud)
    if not body.id_almacen:
        raise HTTPException(status_code=422, detail="id_almacen es obligatorio para PECOSA de rehabilitación")
    payload = body.model_dump(exclude_none=True)
    payload.update({
        "id_solicitud": id_solicitud,
        "tipo": "INSUMOS_REHABILITACION",
        "despachar": bool(payload.get("despachar")),
    })
    try:
        return AlmacenesService(db).crear_pecosa(body.id_almacen, payload, user)
    except Exception as e:
        raise HTTPException(status_code=409, detail=str(e))


def registrar_maquinaria_rehab(db: Session, id_solicitud: int, body: schemas.RehabMaquinariaCreate, user: dict) -> dict:
    validar_scope_solicitud(db, user, id_solicitud)
    payload = body.model_dump()
    payload["id_solicitud"] = id_solicitud
    try:
        return AlmacenesService(db).registrar_maquinaria(payload, user)
    except Exception as e:
        raise HTTPException(status_code=422, detail=str(e))


def entregar_municipio_rehab(db: Session, id_solicitud: int, body: schemas.RehabEntregaMunicipioCreate, user: dict) -> dict:
    validar_scope_solicitud(db, user, id_solicitud)
    try:
        return AlmacenesService(db).crear_acta_entrega(
            body.id_entrega,
            body.model_dump(exclude={"id_entrega"}),
            user,
            "ACTA_ENTREGA_MUNICIPIO",
        )
    except Exception as e:
        raise HTTPException(status_code=422, detail=str(e))


def registrar_descargo_rehab(db: Session, id_solicitud: int, body: schemas.RehabDescargoCreate, user: dict) -> dict:
    validar_scope_solicitud(db, user, id_solicitud)
    try:
        return AlmacenesService(db).crear_acta_entrega(
            body.id_entrega,
            body.model_dump(exclude={"id_entrega"}),
            user,
            "ACTA_DESCARGO",
        )
    except Exception as e:
        raise HTTPException(status_code=422, detail=str(e))
