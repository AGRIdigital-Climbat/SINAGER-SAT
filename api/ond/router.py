from fastapi import APIRouter, Depends, Query
from sqlalchemy.orm import Session

from ..database import get_db
from ..response import SuccessResponse, DataListResponse
from . import service

router = APIRouter(prefix="/ond", tags=["OND > Reportes"])

TAG = "OND > Reportes"


def _common_filters(
    id_tipo_evento=None, desde=None, hasta=None, id_departamento=None,
    id_municipio=None, procedencia=None, nivel=None, tipo=None,
):
    return {
        "id_tipo_evento": id_tipo_evento,
        "desde": desde, "hasta": hasta,
        "id_departamento": id_departamento, "id_municipio": id_municipio,
        "procedencia": procedencia, "nivel": nivel, "tipo": tipo,
    }


@router.get("/afectacion/indicadores", tags=[TAG],
            summary="Indicadores nacionales de afectación (OND)")
def afectacion_indicadores(
    id_tipo_evento: int | None = Query(None, description="Filtrar por tipo de evento"),
    desde: str | None = Query(None, description="Fecha desde (YYYY-MM-DD)"),
    hasta: str | None = Query(None, description="Fecha hasta (YYYY-MM-DD)"),
    id_departamento: int | None = Query(None, description="Filtrar por departamento"),
    id_municipio: int | None = Query(None, description="Filtrar por municipio"),
    procedencia: str | None = Query(None, description="sistema | excel_legacy | api_import"),
    incluir_historico: bool = Query(False, description="Incluir histórico no aprobado (huérfanas/pendientes)"),
    db: Session = Depends(get_db),
):
    f = _common_filters(id_tipo_evento=id_tipo_evento, desde=desde, hasta=hasta,
                        id_departamento=id_departamento, id_municipio=id_municipio,
                        procedencia=procedencia)
    data = service.indicadores(db, f, incluir_historico=incluir_historico)
    return SuccessResponse(message="Indicadores de afectación generados", data=data)


@router.get("/afectacion/por-departamento", tags=[TAG],
            summary="Afectación desagregada por departamento (OND)")
def afectacion_por_departamento(
    id_tipo_evento: int | None = Query(None, description="Filtrar por tipo de evento"),
    desde: str | None = Query(None, description="Fecha desde (YYYY-MM-DD)"),
    hasta: str | None = Query(None, description="Fecha hasta (YYYY-MM-DD)"),
    id_departamento: int | None = Query(None, description="Filtrar por departamento"),
    id_municipio: int | None = Query(None, description="Filtrar por municipio"),
    procedencia: str | None = Query(None, description="sistema | excel_legacy | api_import"),
    limit: int = Query(100, ge=1, le=500, description="Cantidad (más recientes primero)"),
    skip: int = Query(0, ge=0, description="Saltar registros"),
    todos: bool = Query(False, description="Devolver todos sin paginar"),
    incluir_historico: bool = Query(False, description="Incluir histórico no aprobado (huérfanas/pendientes)"),
    db: Session = Depends(get_db),
):
    f = _common_filters(id_tipo_evento=id_tipo_evento, desde=desde, hasta=hasta,
                        id_departamento=id_departamento, id_municipio=id_municipio,
                        procedencia=procedencia)
    data, total = service.por_departamento(db, f, limit=limit, skip=skip, todos=todos, incluir_historico=incluir_historico)
    return SuccessResponse(message="Afectación por departamento generada", data=data, total=total)


@router.get("/afectacion/por-municipio", tags=[TAG],
            summary="Detalle de afectación por municipio (OND)")
def afectacion_por_municipio(
    id_tipo_evento: int | None = Query(None, description="Filtrar por tipo de evento"),
    desde: str | None = Query(None, description="Fecha desde (YYYY-MM-DD)"),
    hasta: str | None = Query(None, description="Fecha hasta (YYYY-MM-DD)"),
    id_departamento: int | None = Query(None, description="Filtrar por departamento"),
    id_municipio: int | None = Query(None, description="Filtrar por municipio"),
    procedencia: str | None = Query(None, description="sistema | excel_legacy | api_import"),
    limit: int = Query(100, ge=1, le=500, description="Cantidad (más recientes primero)"),
    skip: int = Query(0, ge=0, description="Saltar registros"),
    todos: bool = Query(False, description="Devolver todos sin paginar"),
    incluir_historico: bool = Query(False, description="Incluir histórico no aprobado (huérfanas/pendientes)"),
    db: Session = Depends(get_db),
):
    f = _common_filters(id_tipo_evento=id_tipo_evento, desde=desde, hasta=hasta,
                        id_departamento=id_departamento, id_municipio=id_municipio,
                        procedencia=procedencia)
    data, total = service.por_municipio(db, f, limit=limit, skip=skip, todos=todos, incluir_historico=incluir_historico)
    return SuccessResponse(message="Afectación por municipio generada", data=data, total=total)


@router.get("/afectacion/por-evento", tags=[TAG],
            summary="Afectación desagregada por evento (OND)")
def afectacion_por_evento(
    id_tipo_evento: int | None = Query(None, description="Filtrar por tipo de evento"),
    desde: str | None = Query(None, description="Fecha desde (YYYY-MM-DD)"),
    hasta: str | None = Query(None, description="Fecha hasta (YYYY-MM-DD)"),
    id_departamento: int | None = Query(None, description="Filtrar por departamento"),
    id_municipio: int | None = Query(None, description="Filtrar por municipio"),
    procedencia: str | None = Query(None, description="sistema | excel_legacy | api_import"),
    limit: int = Query(100, ge=1, le=500, description="Cantidad (más recientes primero)"),
    skip: int = Query(0, ge=0, description="Saltar registros"),
    todos: bool = Query(False, description="Devolver todos sin paginar"),
    incluir_historico: bool = Query(False, description="Incluir histórico no aprobado (huérfanas/pendientes)"),
    db: Session = Depends(get_db),
):
    f = _common_filters(id_tipo_evento=id_tipo_evento, desde=desde, hasta=hasta,
                        id_departamento=id_departamento, id_municipio=id_municipio,
                        procedencia=procedencia)
    data, total = service.por_evento(db, f, limit=limit, skip=skip, todos=todos, incluir_historico=incluir_historico)
    return SuccessResponse(message="Afectación por evento generada", data=data, total=total)


@router.get("/declaratorias", tags=[TAG],
            summary="Declaratorias (OND)")
def declaratorias(
    id_tipo_evento: int | None = Query(None, description="Filtrar por tipo de evento"),
    desde: str | None = Query(None, description="Fecha desde (YYYY-MM-DD)"),
    hasta: str | None = Query(None, description="Fecha hasta (YYYY-MM-DD)"),
    nivel: str | None = Query(None, description="departamental | municipal"),
    tipo: str | None = Query(None, description="emergencia | desastre"),
    id_departamento: int | None = Query(None, description="Filtrar por departamento"),
    id_municipio: int | None = Query(None, description="Filtrar por municipio"),
    limit: int = Query(100, ge=1, le=500, description="Cantidad (más recientes primero)"),
    skip: int = Query(0, ge=0, description="Saltar registros"),
    todos: bool = Query(False, description="Devolver todos sin paginar"),
    db: Session = Depends(get_db),
):
    f = _common_filters(id_tipo_evento=id_tipo_evento, desde=desde, hasta=hasta,
                        id_departamento=id_departamento, id_municipio=id_municipio,
                        nivel=nivel, tipo=tipo)
    data, total = service.declaratorias(db, f, limit=limit, skip=skip, todos=todos)
    return SuccessResponse(message="Declaratorias listadas", data=data, total=total)


@router.get("/atenciones/resumen", tags=[TAG],
            summary="Atenciones del periodo por dirección (OND)")
def atenciones_resumen(
    desde: str | None = Query(None, description="Fecha desde (YYYY-MM-DD)"),
    hasta: str | None = Query(None, description="Fecha hasta (YYYY-MM-DD)"),
    id_departamento: int | None = Query(None, description="Filtrar por departamento"),
    id_tipo_evento: int | None = Query(None, description="Filtrar por tipo de evento"),
    incluir_historico: bool = Query(False, description="Incluir histórico no aprobado (huérfanas/pendientes)"),
    db: Session = Depends(get_db),
):
    f = _common_filters(id_tipo_evento=id_tipo_evento, desde=desde, hasta=hasta,
                        id_departamento=id_departamento)
    data = service.atenciones_resumen(db, f, incluir_historico=incluir_historico)
    return SuccessResponse(message="Atenciones resumidas", data=data)


@router.get("/atenciones/entregas", tags=[TAG],
            summary="Registro de entregas (OND)")
def atenciones_entregas(
    desde: str | None = Query(None, description="Fecha desde (YYYY-MM-DD)"),
    hasta: str | None = Query(None, description="Fecha hasta (YYYY-MM-DD)"),
    id_departamento: int | None = Query(None, description="Filtrar por departamento"),
    id_municipio: int | None = Query(None, description="Filtrar por municipio"),
    id_tipo_evento: int | None = Query(None, description="Filtrar por tipo de evento"),
    limit: int = Query(100, ge=1, le=500, description="Cantidad (más recientes primero)"),
    skip: int = Query(0, ge=0, description="Saltar registros"),
    todos: bool = Query(False, description="Devolver todos sin paginar"),
    incluir_historico: bool = Query(False, description="Incluir histórico no aprobado (huérfanas/pendientes)"),
    db: Session = Depends(get_db),
):
    f = _common_filters(id_tipo_evento=id_tipo_evento, desde=desde, hasta=hasta,
                        id_departamento=id_departamento, id_municipio=id_municipio)
    data, total = service.atenciones_entregas(db, f, limit=limit, skip=skip, todos=todos, incluir_historico=incluir_historico)
    return SuccessResponse(message="Entregas listadas", data=data, total=total)


@router.get("/atenciones/solicitudes-pendientes", tags=[TAG],
            summary="Solicitudes de asistencia pendientes (OND)")
def solicitudes_pendientes(
    hasta: str | None = Query(None, description="Fecha hasta (YYYY-MM-DD)"),
    id_departamento: int | None = Query(None, description="Filtrar por departamento"),
    incluir_historico: bool = Query(False, description="Incluir histórico no aprobado (huérfanas/pendientes)"),
    limit: int = Query(100, ge=1, le=500, description="Cantidad (más recientes primero)"),
    skip: int = Query(0, ge=0, description="Saltar registros"),
    todos: bool = Query(False, description="Devolver todos sin paginar"),
    db: Session = Depends(get_db),
):
    f = {"hasta": hasta, "id_departamento": id_departamento}
    data = service.solicitudes_pendientes(db, f, limit=limit, skip=skip, todos=todos, incluir_historico=incluir_historico)
    return SuccessResponse(message="Solicitudes pendientes", data=data)


@router.get("/atenciones/trazabilidad", tags=[TAG],
            summary="Trazabilidad familias damnificadas registradas vs atendidas (OND)")
def trazabilidad(
    id_tipo_evento: int | None = Query(None, description="Filtrar por tipo de evento"),
    desde: str | None = Query(None, description="Fecha desde (YYYY-MM-DD)"),
    hasta: str | None = Query(None, description="Fecha hasta (YYYY-MM-DD)"),
    incluir_historico: bool = Query(False, description="Incluir histórico no aprobado (huérfanas/pendientes)"),
    db: Session = Depends(get_db),
):
    f = _common_filters(id_tipo_evento=id_tipo_evento, desde=desde, hasta=hasta)
    data = service.trazabilidad(db, f, incluir_historico=incluir_historico)
    return SuccessResponse(message="Trazabilidad generada", data=data)


@router.get("/situacion-nacional", tags=[TAG],
            summary="Situación nacional consolidada (OND)")
def situacion_nacional(
    fecha_corte: str | None = Query(None, description="Fecha de corte (YYYY-MM-DD)"),
    incluir_historico: bool = Query(False, description="Incluir histórico no aprobado (huérfanas/pendientes)"),
    db: Session = Depends(get_db),
):
    data = service.situacion_nacional(db, {"fecha_corte": fecha_corte}, incluir_historico=incluir_historico)
    return SuccessResponse(message="Situación nacional generada", data=data)


@router.get("/proyeccion-riesgo", tags=[TAG],
            summary="Proyección de riesgo a 3 meses (OND)")
def proyeccion_riesgo(
    id_tipo_evento: int | None = Query(None, description="Filtrar por tipo de evento"),
    trimestre: str | None = Query(None, description="Trimestre (ej: 2026-Q1)"),
    limit: int = Query(100, ge=1, le=500, description="Cantidad (más recientes primero)"),
    skip: int = Query(0, ge=0, description="Saltar registros"),
    todos: bool = Query(False, description="Devolver todos sin paginar"),
    db: Session = Depends(get_db),
):
    f = {"id_tipo_evento": id_tipo_evento, "trimestre": trimestre}
    data, total = service.proyeccion_riesgo(db, f, limit=limit, skip=skip, todos=todos)
    return SuccessResponse(message="Proyección de riesgo generada", data=data, total=total)


@router.get("/auditoria/inconsistentes", tags=[TAG],
            summary="Registros inconsistentes (OND)")
def auditoria_inconsistentes(
    id_tipo_evento: int | None = Query(None, description="Filtrar por tipo de evento"),
    desde: str | None = Query(None, description="Fecha desde (YYYY-MM-DD)"),
    hasta: str | None = Query(None, description="Fecha hasta (YYYY-MM-DD)"),
    limit: int = Query(100, ge=1, le=500, description="Cantidad (más recientes primero)"),
    skip: int = Query(0, ge=0, description="Saltar registros"),
    todos: bool = Query(False, description="Devolver todos sin paginar"),
    db: Session = Depends(get_db),
):
    f = _common_filters(id_tipo_evento=id_tipo_evento, desde=desde, hasta=hasta)
    data, total = service.auditoria_inconsistentes(db, f, limit=limit, skip=skip, todos=todos)
    return SuccessResponse(message="Auditoría de inconsistentes", data=data, total=total)


@router.get("/cortes", tags=[TAG],
            summary="Historial de cortes publicados (OND)")
def cortes(
    id_tipo_evento: int | None = Query(None, description="Filtrar por tipo de evento"),
    desde: str | None = Query(None, description="Fecha desde (YYYY-MM-DD)"),
    hasta: str | None = Query(None, description="Fecha hasta (YYYY-MM-DD)"),
    limit: int = Query(100, ge=1, le=500, description="Cantidad (más recientes primero)"),
    skip: int = Query(0, ge=0, description="Saltar registros"),
    todos: bool = Query(False, description="Devolver todos sin paginar"),
    db: Session = Depends(get_db),
):
    f = _common_filters(id_tipo_evento=id_tipo_evento, desde=desde, hasta=hasta)
    data, total = service.cortes(db, f, limit=limit, skip=skip, todos=todos)
    return SuccessResponse(message="Cortes listados", data=data, total=total)
