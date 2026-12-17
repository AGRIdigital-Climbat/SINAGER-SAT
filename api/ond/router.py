from typing import Literal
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
    incluir_historico: bool = Query(False, description="Incluir histórico no aprobado (EDAN fuera de 3/5 o sin EDAN)"),
    db: Session = Depends(get_db),
):
    f = _common_filters(id_tipo_evento=id_tipo_evento, desde=desde, hasta=hasta,
                        id_departamento=id_departamento, id_municipio=id_municipio,
                        nivel=nivel, tipo=tipo)
    data, total = service.declaratorias(db, f, limit=limit, skip=skip, todos=todos,
                                        incluir_historico=incluir_historico)
    catalogo_tipos = service.declaratorias_catalogo_tipos(db, f, incluir_historico=incluir_historico)
    return {**SuccessResponse(message="Declaratorias listadas", data=data, total=total).model_dump(),
            "catalogo_tipos": catalogo_tipos}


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
    incluir_historico: bool = Query(False, description="Incluir histórico no aprobado (EDAN fuera de 3/5 o sin EDAN)"),
    db: Session = Depends(get_db),
):
    f = {"id_tipo_evento": id_tipo_evento, "trimestre": trimestre}
    data, total = service.proyeccion_riesgo(db, f, limit=limit, skip=skip, todos=todos,
                                            incluir_historico=incluir_historico)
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
    incluir_historico: bool = Query(False, description="Incluir histórico no aprobado (EDAN fuera de 3/5 o sin EDAN)"),
    db: Session = Depends(get_db),
):
    f = _common_filters(id_tipo_evento=id_tipo_evento, desde=desde, hasta=hasta)
    data, total = service.auditoria_inconsistentes(db, f, limit=limit, skip=skip, todos=todos,
                                                   incluir_historico=incluir_historico)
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
    incluir_historico: bool = Query(False, description="No aplica: el corte no tiene vínculo EDAN (se acepta por uniformidad)"),
    db: Session = Depends(get_db),
):
    f = _common_filters(id_tipo_evento=id_tipo_evento, desde=desde, hasta=hasta)
    data, total = service.cortes(db, f, limit=limit, skip=skip, todos=todos,
                                 incluir_historico=incluir_historico)
    return SuccessResponse(message="Cortes listados", data=data, total=total)


# === RIDA REPORTES ===

@router.get("/rida/kpi", tags=[TAG],
            summary="KPI consolidado RIDA (OND)")
def rida_kpi(
    desde: str | None = Query(None, description="Fecha desde (YYYY-MM-DD)"),
    hasta: str | None = Query(None, description="Fecha hasta (YYYY-MM-DD)"),
    id_departamento: int | None = Query(None, description="Filtrar por departamento"),
    id_municipio: int | None = Query(None, description="Filtrar por municipio"),
    id_tipo_evento: int | None = Query(None, description="Filtrar por tipo de evento"),
    id_modalidad: int | None = Query(None, description="Filtrar por modalidad RIDA"),
    motor: str | None = Query(None, description="AYUDA_HUMANITARIA | RESPUESTA_INMEDIATA | REHABILITACION_INSUMOS"),
    etapa: str | None = Query(None, description="Etapa RIDA"),
    incluir_historico: bool = Query(False, description="Incluir histórico no aprobado"),
    db: Session = Depends(get_db),
):
    f = _common_filters(id_tipo_evento=id_tipo_evento, desde=desde, hasta=hasta,
                        id_departamento=id_departamento, id_municipio=id_municipio)
    f["id_modalidad"] = id_modalidad
    f["motor"] = motor
    f["etapa"] = etapa
    data = service.rida_kpi(db, f, incluir_historico=incluir_historico)
    return SuccessResponse(message="KPI RIDA generado", data=data)


@router.get("/rida/solicitudes", tags=[TAG],
            summary="Reporte de solicitudes RIDA (OND)")
def rida_solicitudes(
    desde: str | None = Query(None, description="Fecha desde (YYYY-MM-DD)"),
    hasta: str | None = Query(None, description="Fecha hasta (YYYY-MM-DD)"),
    id_departamento: int | None = Query(None, description="Filtrar por departamento"),
    id_municipio: int | None = Query(None, description="Filtrar por municipio"),
    id_tipo_evento: int | None = Query(None, description="Filtrar por tipo de evento"),
    id_modalidad: int | None = Query(None, description="Filtrar por modalidad RIDA"),
    motor: str | None = Query(None, description="AYUDA_HUMANITARIA | RESPUESTA_INMEDIATA | REHABILITACION_INSUMOS"),
    etapa: str | None = Query(None, description="Etapa RIDA"),
    limit: int = Query(100, ge=1, le=500, description="Cantidad (más recientes primero)"),
    skip: int = Query(0, ge=0, description="Saltar registros"),
    todos: bool = Query(False, description="Devolver todos sin paginar"),
    incluir_historico: bool = Query(False, description="Incluir histórico no aprobado"),
    db: Session = Depends(get_db),
):
    f = _common_filters(id_tipo_evento=id_tipo_evento, desde=desde, hasta=hasta,
                        id_departamento=id_departamento, id_municipio=id_municipio)
    f["id_modalidad"] = id_modalidad
    f["motor"] = motor
    f["etapa"] = etapa
    data, total = service.rida_solicitudes(db, f, limit=limit, skip=skip, todos=todos, incluir_historico=incluir_historico)
    return SuccessResponse(message="Solicitudes RIDA listadas", data=data, total=total)


@router.get("/rida/procesos", tags=[TAG],
            summary="Reporte de procesos RIDA por motor/etapa/estado (OND)")
def rida_procesos(
    desde: str | None = Query(None, description="Fecha desde (YYYY-MM-DD)"),
    hasta: str | None = Query(None, description="Fecha hasta (YYYY-MM-DD)"),
    id_departamento: int | None = Query(None, description="Filtrar por departamento"),
    id_municipio: int | None = Query(None, description="Filtrar por municipio"),
    id_tipo_evento: int | None = Query(None, description="Filtrar por tipo de evento"),
    id_modalidad: int | None = Query(None, description="Filtrar por modalidad RIDA"),
    motor: str | None = Query(None, description="AYUDA_HUMANITARIA | RESPUESTA_INMEDIATA | REHABILITACION_INSUMOS"),
    etapa: str | None = Query(None, description="Etapa RIDA"),
    incluir_historico: bool = Query(False, description="Incluir histórico no aprobado"),
    db: Session = Depends(get_db),
):
    f = _common_filters(id_tipo_evento=id_tipo_evento, desde=desde, hasta=hasta,
                        id_departamento=id_departamento, id_municipio=id_municipio)
    f["id_modalidad"] = id_modalidad
    f["motor"] = motor
    f["etapa"] = etapa
    data = service.rida_procesos(db, f, incluir_historico=incluir_historico)
    return SuccessResponse(message="Procesos RIDA resumidos", data=data)


@router.get("/rida/stock", tags=[TAG],
            summary="Stock RIDA por almacén/artículo/lote (OND)")
def rida_stock(
    id_almacen: int | None = Query(None, description="Filtrar por almacén"),
    id_articulo: int | None = Query(None, description="Filtrar por artículo"),
    id_departamento: int | None = Query(None, description="Filtrar por departamento"),
    id_municipio: int | None = Query(None, description="Filtrar por municipio"),
    limit: int = Query(100, ge=1, le=500, description="Cantidad (más recientes primero)"),
    skip: int = Query(0, ge=0, description="Saltar registros"),
    todos: bool = Query(False, description="Devolver todos sin paginar"),
    incluir_historico: bool = Query(False, description="No aplica: el stock no tiene vínculo EDAN (se acepta por uniformidad)"),
    db: Session = Depends(get_db),
):
    f = {"id_almacen": id_almacen, "id_articulo": id_articulo,
         "id_departamento": id_departamento, "id_municipio": id_municipio}
    data, total = service.rida_stock(db, f, limit=limit, skip=skip, todos=todos,
                                     incluir_historico=incluir_historico)
    return SuccessResponse(message="Stock RIDA listado", data=data, total=total)


@router.get("/rida/cobertura", tags=[TAG],
            summary="Cobertura RIDA: familias registradas vs atendidas (OND)")
def rida_cobertura(
    desde: str | None = Query(None, description="Fecha desde (YYYY-MM-DD)"),
    hasta: str | None = Query(None, description="Fecha hasta (YYYY-MM-DD)"),
    id_departamento: int | None = Query(None, description="Filtrar por departamento"),
    id_municipio: int | None = Query(None, description="Filtrar por municipio"),
    id_tipo_evento: int | None = Query(None, description="Filtrar por tipo de evento"),
    id_modalidad: int | None = Query(None, description="Filtrar por modalidad RIDA"),
    motor: str | None = Query(None, description="AYUDA_HUMANITARIA | RESPUESTA_INMEDIATA | REHABILITACION_INSUMOS"),
    etapa: str | None = Query(None, description="Etapa RIDA"),
    incluir_historico: bool = Query(False, description="Incluir histórico no aprobado"),
    db: Session = Depends(get_db),
):
    f = _common_filters(id_tipo_evento=id_tipo_evento, desde=desde, hasta=hasta,
                        id_departamento=id_departamento, id_municipio=id_municipio)
    f["id_modalidad"] = id_modalidad
    f["motor"] = motor
    f["etapa"] = etapa
    data = service.rida_cobertura(db, f, incluir_historico=incluir_historico)
    return SuccessResponse(message="Cobertura RIDA generada", data=data)


@router.get("/rida/trazabilidad", tags=[TAG],
            summary="Trazabilidad RIDA: familias registradas vs atendidas (OND)")
def rida_trazabilidad(
    desde: str | None = Query(None, description="Fecha desde (YYYY-MM-DD)"),
    hasta: str | None = Query(None, description="Fecha hasta (YYYY-MM-DD)"),
    id_departamento: int | None = Query(None, description="Filtrar por departamento"),
    id_municipio: int | None = Query(None, description="Filtrar por municipio"),
    id_tipo_evento: int | None = Query(None, description="Filtrar por tipo de evento"),
    id_modalidad: int | None = Query(None, description="Filtrar por modalidad RIDA"),
    motor: str | None = Query(None, description="AYUDA_HUMANITARIA | RESPUESTA_INMEDIATA | REHABILITACION_INSUMOS"),
    etapa: str | None = Query(None, description="Etapa RIDA"),
    incluir_historico: bool = Query(False, description="Incluir histórico no aprobado"),
    db: Session = Depends(get_db),
):
    f = _common_filters(id_tipo_evento=id_tipo_evento, desde=desde, hasta=hasta,
                        id_departamento=id_departamento, id_municipio=id_municipio)
    f["id_modalidad"] = id_modalidad
    f["motor"] = motor
    f["etapa"] = etapa
    data = service.rida_trazabilidad(db, f, incluir_historico=incluir_historico)
    return SuccessResponse(message="Trazabilidad RIDA generada", data=data)


@router.get("/rida/beneficiarios", tags=[TAG],
            summary="Beneficiarios RIDA por familia (OND)")
def rida_beneficiarios(
    desde: str | None = Query(None, description="Fecha desde (YYYY-MM-DD)"),
    hasta: str | None = Query(None, description="Fecha hasta (YYYY-MM-DD)"),
    id_departamento: int | None = Query(None, description="Filtrar por departamento"),
    id_municipio: int | None = Query(None, description="Filtrar por municipio"),
    id_tipo_evento: int | None = Query(None, description="Filtrar por tipo de evento"),
    id_modalidad: int | None = Query(None, description="Filtrar por modalidad RIDA"),
    motor: str | None = Query(None, description="AYUDA_HUMANITARIA | RESPUESTA_INMEDIATA | REHABILITACION_INSUMOS"),
    etapa: str | None = Query(None, description="Etapa RIDA"),
    limit: int = Query(100, ge=1, le=500, description="Cantidad (más recientes primero)"),
    skip: int = Query(0, ge=0, description="Saltar registros"),
    todos: bool = Query(False, description="Devolver todos sin paginar"),
    incluir_historico: bool = Query(False, description="Incluir histórico no aprobado"),
    db: Session = Depends(get_db),
):
    f = _common_filters(id_tipo_evento=id_tipo_evento, desde=desde, hasta=hasta,
                        id_departamento=id_departamento, id_municipio=id_municipio)
    f["id_modalidad"] = id_modalidad
    f["motor"] = motor
    f["etapa"] = etapa
    data = service.rida_beneficiarios(db, f, limit=limit, skip=skip, todos=todos, incluir_historico=incluir_historico)
    return SuccessResponse(message="Beneficiarios RIDA listados", data=data.get("items"), total=data.get("total"))


@router.get("/rida/apoyos", tags=[TAG],
            summary="Cantidad de apoyos RIDA por familia/persona/comunidad/municipio/departamento (OND)")
def rida_apoyos(
    desde: str | None = Query(None, description="Fecha desde (YYYY-MM-DD)"),
    hasta: str | None = Query(None, description="Fecha hasta (YYYY-MM-DD)"),
    id_departamento: int | None = Query(None, description="Filtrar por departamento"),
    id_municipio: int | None = Query(None, description="Filtrar por municipio"),
    id_tipo_evento: int | None = Query(None, description="Filtrar por tipo de evento"),
    id_modalidad: int | None = Query(None, description="Filtrar por modalidad RIDA"),
    motor: str | None = Query(None, description="AYUDA_HUMANITARIA | RESPUESTA_INMEDIATA | REHABILITACION_INSUMOS"),
    etapa: str | None = Query(None, description="Etapa RIDA"),
    agrupar_por: str = Query("familia", description="familia | persona | comunidad | municipio | departamento"),
    limit: int = Query(100, ge=1, le=500, description="Cantidad (más recientes primero)"),
    skip: int = Query(0, ge=0, description="Saltar registros"),
    todos: bool = Query(False, description="Devolver todos sin paginar"),
    incluir_historico: bool = Query(False, description="Incluir histórico no aprobado"),
    db: Session = Depends(get_db),
):
    f = _common_filters(id_tipo_evento=id_tipo_evento, desde=desde, hasta=hasta,
                        id_departamento=id_departamento, id_municipio=id_municipio)
    f["id_modalidad"] = id_modalidad
    f["motor"] = motor
    f["etapa"] = etapa
    data = service.rida_apoyos(db, f, agrupar_por=agrupar_por, limit=limit, skip=skip, todos=todos,
                               incluir_historico=incluir_historico)
    return SuccessResponse(message="Apoyos RIDA resumidos", data=data.get("items"), total=data.get("total"))


@router.get("/rida/donantes", tags=[TAG],
            summary="Reporte OND de donantes RIDA")
def ond_rida_donantes(
    desde: str | None = Query(None, description="Fecha desde (YYYY-MM-DD)"),
    hasta: str | None = Query(None, description="Fecha hasta (YYYY-MM-DD)"),
    id_departamento: int | None = Query(None, description="Filtrar por departamento"),
    id_municipio: int | None = Query(None, description="Filtrar por municipio"),
    id_tipo_evento: int | None = Query(None, description="Filtrar por tipo de evento"),
    motor: str | None = Query(None, description="AYUDA_HUMANITARIA | RESPUESTA_INMEDIATA | REHABILITACION_INSUMOS"),
    etapa: str | None = Query(None, description="Etapa RIDA"),
    incluir_historico: bool = Query(False, description="Incluir histórico no aprobado"),
    db: Session = Depends(get_db),
):
    f = _common_filters(id_tipo_evento=id_tipo_evento, desde=desde, hasta=hasta,
                        id_departamento=id_departamento, id_municipio=id_municipio)
    f["motor"] = motor
    f["etapa"] = etapa
    data = service.ond_rida_donantes(db, f, incluir_historico=incluir_historico)
    return SuccessResponse(message="Donantes RIDA reportados", data=data)


@router.get("/rida/apoyos-externos", tags=[TAG],
            summary="Reporte OND de apoyos externos RIDA")
def ond_rida_apoyos_externos(
    id_proveedor: int | None = Query(None, description="Filtrar por donante"),
    id_evento_rida: int | None = Query(None, description="Filtrar por evento RIDA"),
    id_solicitud: int | None = Query(None, description="Filtrar por solicitud RIDA"),
    id_departamento: int | None = Query(None, description="Filtrar por departamento"),
    id_municipio: int | None = Query(None, description="Filtrar por municipio"),
    id_familia: int | None = Query(None, description="Filtrar por familia"),
    id_articulo: int | None = Query(None, description="Filtrar por artículo"),
    desde: str | None = Query(None, description="Fecha desde (YYYY-MM-DD)"),
    hasta: str | None = Query(None, description="Fecha hasta (YYYY-MM-DD)"),
    limit: int = Query(100, ge=1, le=500, description="Cantidad (más recientes primero)"),
    skip: int = Query(0, ge=0, description="Saltar registros"),
    todos: bool = Query(False, description="Devolver todos sin paginar"),
    incluir_historico: bool = Query(False, description="Incluir histórico no aprobado (EDAN fuera de 3/5 o sin EDAN)"),
    db: Session = Depends(get_db),
):
    f = {
        "id_proveedor": id_proveedor, "id_evento_rida": id_evento_rida, "id_solicitud": id_solicitud,
        "id_departamento": id_departamento, "id_municipio": id_municipio, "id_familia": id_familia,
        "id_articulo": id_articulo, "desde": desde, "hasta": hasta,
    }
    data, total = service.ond_rida_apoyos_externos(db, f, limit=limit, skip=skip, todos=todos,
                                                   incluir_historico=incluir_historico)
    return SuccessResponse(message="Apoyos externos RIDA reportados", data=data, total=total)


@router.get("/rida/evidencias", tags=[TAG],
            summary="Reporte OND de entregas por familia y evidencia obligatoria (RIDA)")
def ond_rida_evidencias(
    desde: str | None = Query(None, description="Fecha desde (YYYY-MM-DD)"),
    hasta: str | None = Query(None, description="Fecha hasta (YYYY-MM-DD)"),
    id_departamento: int | None = Query(None, description="Filtrar por departamento"),
    id_municipio: int | None = Query(None, description="Filtrar por municipio"),
    id_solicitud: int | None = Query(None, description="Filtrar por solicitud RIDA"),
    id_evento_rida: int | None = Query(None, description="Filtrar por evento RIDA"),
    tipo_entrega: str | None = Query(None, description="AYUDA_HUMANITARIA | INSUMOS_REHABILITACION | EQUIPAMIENTO_UMEE"),
    fuente: str | None = Query(None, description="ONLINE | OFFLINE"),
    dispositivo_id: str | None = Query(None, description="Filtrar por dispositivo"),
    evidencia: str | None = Query(None, description="completa | faltante"),
    limit: int = Query(100, ge=1, le=500, description="Cantidad (más recientes primero)"),
    skip: int = Query(0, ge=0, description="Saltar registros"),
    todos: bool = Query(False, description="Devolver todos sin paginar"),
    incluir_historico: bool = Query(False, description="Incluir histórico no aprobado (EDAN fuera de 3/5 o sin EDAN)"),
    db: Session = Depends(get_db),
):
    f = {
        "desde": desde, "hasta": hasta, "id_departamento": id_departamento, "id_municipio": id_municipio,
        "id_solicitud": id_solicitud, "id_evento_rida": id_evento_rida, "tipo_entrega": tipo_entrega,
        "fuente": fuente, "dispositivo_id": dispositivo_id,
    }
    data, total = service.rida_evidencias(db, f, evidencia=evidencia, limit=limit, skip=skip, todos=todos,
                                          incluir_historico=incluir_historico)
    return SuccessResponse(message="Evidencias RIDA listadas", data=data, total=total)


@router.get("/rida/offline-sync", tags=[TAG],
            summary="Reporte OND de sincronización offline de evidencias RIDA")
def ond_rida_offline_sync(
    desde: str | None = Query(None, description="Fecha desde (YYYY-MM-DD)"),
    hasta: str | None = Query(None, description="Fecha hasta (YYYY-MM-DD)"),
    id_departamento: int | None = Query(None, description="Filtrar por departamento"),
    id_municipio: int | None = Query(None, description="Filtrar por municipio"),
    id_entrega: int | None = Query(None, description="Filtrar por PECOSA/entrega"),
    sync_status: str | None = Query(None, description="PENDIENTE | SUBIENDO | SINCRONIZADO | ERROR"),
    fuente: str | None = Query(None, description="ONLINE | OFFLINE"),
    dispositivo_id: str | None = Query(None, description="Filtrar por dispositivo"),
    limit: int = Query(100, ge=1, le=500, description="Cantidad (más recientes primero)"),
    skip: int = Query(0, ge=0, description="Saltar registros"),
    todos: bool = Query(False, description="Devolver todos sin paginar"),
    incluir_historico: bool = Query(False, description="Incluir histórico no aprobado (EDAN fuera de 3/5 o sin EDAN)"),
    db: Session = Depends(get_db),
):
    f = {
        "desde": desde, "hasta": hasta, "id_departamento": id_departamento, "id_municipio": id_municipio,
        "id_entrega": id_entrega, "sync_status": sync_status, "fuente": fuente, "dispositivo_id": dispositivo_id,
    }
    data, total = service.rida_offline_sync(db, f, limit=limit, skip=skip, todos=todos,
                                           incluir_historico=incluir_historico)
    return SuccessResponse(message="Sync offline RIDA listado", data=data, total=total)


@router.get("/rida/rehabilitacion", tags=[TAG],
            summary="Reporte OND de rehabilitación e insumos (PECOSA + entregas)")
def ond_rida_rehabilitacion(
    desde: str | None = Query(None, description="Fecha desde (YYYY-MM-DD)"),
    hasta: str | None = Query(None, description="Fecha hasta (YYYY-MM-DD)"),
    id_departamento: int | None = Query(None, description="Filtrar por departamento"),
    id_municipio: int | None = Query(None, description="Filtrar por municipio"),
    id_solicitud: int | None = Query(None, description="Filtrar por solicitud RIDA"),
    id_evento_rida: int | None = Query(None, description="Filtrar por evento RIDA"),
    id_modalidad: int | None = Query(None, description="Filtrar por modalidad"),
    etapa: str | None = Query(None, description="Filtrar por etapa"),
    limit: int = Query(100, ge=1, le=500, description="Cantidad (más recientes primero)"),
    skip: int = Query(0, ge=0, description="Saltar registros"),
    todos: bool = Query(False, description="Devolver todos sin paginar"),
    incluir_historico: bool = Query(False, description="Incluir histórico no aprobado (EDAN fuera de 3/5 o sin EDAN)"),
    db: Session = Depends(get_db),
):
    f = {
        "desde": desde, "hasta": hasta, "id_departamento": id_departamento, "id_municipio": id_municipio,
        "id_solicitud": id_solicitud, "id_evento_rida": id_evento_rida, "id_modalidad": id_modalidad,
        "etapa": etapa,
    }
    data, total = service.rida_rehabilitacion(db, f, limit=limit, skip=skip, todos=todos,
                                              incluir_historico=incluir_historico)
    return SuccessResponse(message="Rehabilitación e insumos reportada", data=data, total=total)


@router.get("/rida/operacion", tags=[TAG],
            summary="Resumen operativo RIDA por municipio y motor")
def ond_rida_operacion(
    desde: str | None = Query(None, description="Fecha desde (YYYY-MM-DD)"),
    hasta: str | None = Query(None, description="Fecha hasta (YYYY-MM-DD)"),
    id_departamento: int | None = Query(None, description="Filtrar por departamento"),
    id_municipio: int | None = Query(None, description="Filtrar por municipio"),
    id_tipo_evento: int | None = Query(None, description="Filtrar por tipo de evento"),
    motor: str | None = Query(None, description="AYUDA_HUMANITARIA | RESPUESTA_INMEDIATA | REHABILITACION_INSUMOS"),
    limit: int = Query(100, ge=1, le=500, description="Cantidad (más relevantes primero)"),
    skip: int = Query(0, ge=0, description="Saltar registros"),
    todos: bool = Query(False, description="Devolver todos sin paginar"),
    incluir_historico: bool = Query(False, description="Incluir histórico no aprobado (EDAN fuera de 3/5 o sin EDAN)"),
    db: Session = Depends(get_db),
):
    f = _common_filters(id_tipo_evento=id_tipo_evento, desde=desde, hasta=hasta,
                        id_departamento=id_departamento, id_municipio=id_municipio)
    data, total = service.rida_operacion(db, f, motor=motor, limit=limit, skip=skip, todos=todos,
                                         incluir_historico=incluir_historico)
    return SuccessResponse(message="Operación RIDA resumida", data=data, total=total)


@router.get("/rida/maquinaria", tags=[TAG],
            summary="Control de maquinaria por expediente/rehabilitación")
def ond_rida_maquinaria(
    desde: str | None = Query(None, description="Fecha desde (YYYY-MM-DD)"),
    hasta: str | None = Query(None, description="Fecha hasta (YYYY-MM-DD)"),
    id_departamento: int | None = Query(None, description="Filtrar por departamento"),
    id_municipio: int | None = Query(None, description="Filtrar por municipio"),
    id_evento_rida: int | None = Query(None, description="Filtrar por evento RIDA"),
    id_solicitud: int | None = Query(None, description="Filtrar por solicitud RIDA"),
    limit: int = Query(100, ge=1, le=500, description="Cantidad (más recientes primero)"),
    skip: int = Query(0, ge=0, description="Saltar registros"),
    todos: bool = Query(False, description="Devolver todos sin paginar"),
    incluir_historico: bool = Query(False, description="Incluir histórico no aprobado (EDAN fuera de 3/5 o sin EDAN)"),
    db: Session = Depends(get_db),
):
    f = {
        "desde": desde, "hasta": hasta, "id_departamento": id_departamento, "id_municipio": id_municipio,
        "id_evento_rida": id_evento_rida, "id_solicitud": id_solicitud,
    }
    data, total = service.rida_maquinaria(db, f, limit=limit, skip=skip, todos=todos,
                                          incluir_historico=incluir_historico)
    return SuccessResponse(message="Maquinaria RIDA listada", data=data, total=total)


@router.get("/edanes", tags=[TAG],
            summary="EDANs completos (detallado) para OND (drill-down)")
def ond_edanes(
    id_tipo_evento: int | None = Query(None, description="Filtrar por tipo de evento"),
    desde: str | None = Query(None, description="Fecha desde (YYYY-MM-DD)"),
    hasta: str | None = Query(None, description="Fecha hasta (YYYY-MM-DD)"),
    id_departamento: int | None = Query(None, description="Filtrar por departamento"),
    id_municipio: int | None = Query(None, description="Filtrar por municipio"),
    procedencia: str | None = Query(None, description="sistema | excel_legacy | api_import"),
    incluir_historico: bool = Query(False, description="Incluir histórico no aprobado (huérfanas/pendientes)"),
    skip: int = Query(0, ge=0, description="EDAN a saltar (paginación)"),
    limit: int = Query(50, ge=1, le=500, description="Cantidad (los más recientes primero)"),
    todos: bool = Query(False, description="Devolver todos sin paginar"),
    modo: Literal["detallado", "compacto"] = Query(
        "detallado", description="detallado = localidades con las 14 secciones; "
                                 "compacto = sólo secciones con datos + sumatorias"),
    db: Session = Depends(get_db),
):
    """Drill-down OND: devuelve los EDANs completos (cabecera + localidades)
    reutilizando el listado detallado de EDAN, con los mismos filtros OND.
    Público (sin token), igual que el resto de OND."""
    from ..edan import service_v2_edan_nuevas as svc_edan

    f = {
        "id_tipo_evento": id_tipo_evento,
        "id_departamento": id_departamento,
        "id_municipio": id_municipio,
        "procedencia": procedencia,
        "fecha_evento_desde": desde,
        "fecha_evento_hasta": hasta,
    }
    if not incluir_historico:
        f["id_estados"] = [3, 5]
    user = {"id_usuario": None, "id_rol": 1,
            "id_departamento": None, "id_municipio": None}
    data, total = svc_edan.listar_edans_nuevo(
        db, user, f, skip, limit, todos, modo=modo)
    return SuccessResponse(message="EDANs OND listados", data=data, total=total)


@router.get("/edanes/detallado", tags=[TAG],
            summary="Alias: EDANs completos en modo DETALLADO para OND")
def ond_edanes_detallado(
    id_tipo_evento: int | None = Query(None),
    desde: str | None = Query(None),
    hasta: str | None = Query(None),
    id_departamento: int | None = Query(None),
    id_municipio: int | None = Query(None),
    procedencia: str | None = Query(None),
    incluir_historico: bool = Query(False),
    skip: int = Query(0, ge=0),
    limit: int = Query(50, ge=1, le=500),
    todos: bool = Query(False),
    db: Session = Depends(get_db),
):
    from ..edan import service_v2_edan_nuevas as svc_edan
    f = {
        "id_tipo_evento": id_tipo_evento,
        "id_departamento": id_departamento,
        "id_municipio": id_municipio,
        "procedencia": procedencia,
        "fecha_evento_desde": desde,
        "fecha_evento_hasta": hasta,
    }
    if not incluir_historico:
        f["id_estados"] = [3, 5]
    user = {"id_usuario": None, "id_rol": 1,
            "id_departamento": None, "id_municipio": None}
    data, total = svc_edan.listar_edans_nuevo(
        db, user, f, skip, limit, todos, modo="detallado")
    return SuccessResponse(message="EDANs OND listados", data=data, total=total)
