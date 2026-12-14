from fastapi import APIRouter, Depends, HTTPException, Query, UploadFile, File
import os
import shutil
import tempfile
from sqlalchemy.orm import Session
from ..dependencies import get_current_user
from ..database import get_db
from ..response import SuccessResponse, MessageResponse
from ..pagination import paginar_lista
from . import service
from . import service_importar
from .schemas import (
    EdanUpdateV2, LocalidadEstadoUpdate,
    ResumenReporteResponse, ReporteGeografiaResponse, ReporteAgriculturaResponse,
    ReportePecuarioResponse, MisResumenResponse,
)
from .utils import require_rol, db_error
from ..auth.permisos import module_permiso

router = APIRouter(prefix="/edan", dependencies=[Depends(module_permiso("EDAN"))])

TAG_EDAN = "EDAN"
TAG_EDAN_LOCALIDADES = "EDAN_LOCALIDADES"

ROLES_EDAN_CREA = (1, 2, 3, 4, 5, 9)
ROLES_LOCALES = (6, 7)
ROLES_ASIGNA_ALCALDE = (6, 7)
PU_ALCALDE_ONLY_FIELDS = {"id_usuario_alcalde"}


def _filtros_dep_factory(forzar_scope: bool = True, geo_scope: bool = False):
    """Dependencia de filtros de EDAN. Con `forzar_scope=True` los roles
    6/7 ven SOLO sus EDAN (id_usuario_ugr propio); con `False` no aplican
    filtro de usuario. Con `geo_scope=True` se fuerza la geografía del rol
    (5/9 → departamento; 8 → municipio) sin tocar el filtro de usuario 6/7."""
    def _filtros_dep(
        q: str | None = Query(None),
        id_departamento: int | None = Query(None),
        id_provincia: int | None = Query(None),
        id_municipio: int | None = Query(None),
        id_tipo_evento: int | None = Query(None),
        id_estado: int | None = Query(None),
        estado: str | None = Query(None),
        id_usuario_ugr: int | None = Query(None),
        fecha_evento_desde: str | None = Query(None),
        fecha_evento_hasta: str | None = Query(None),
        fecha_creacion_desde: str | None = Query(None),
        fecha_creacion_hasta: str | None = Query(None),
        pendiente_eliminacion: bool | None = Query(None),
        pendiente_actualizacion: bool | None = Query(None),
        con_foto: bool | None = Query(None),
        sin_foto: bool | None = Query(None),
        imp_poblacion: bool | None = Query(None),
        imp_salud: bool | None = Query(None),
        imp_infraestructura: bool | None = Query(None),
        imp_servicios: bool | None = Query(None),
        imp_educacion: bool | None = Query(None),
        imp_vivienda: bool | None = Query(None),
        imp_agropecuario: bool | None = Query(None),
        imp_proteccion: bool | None = Query(None),
        imp_necesidades: bool | None = Query(None),
        tiene_agricultura: bool | None = Query(None),
        tiene_pecuario: bool | None = Query(None),
        user=Depends(get_current_user),
    ):
        f = service._filters_from_query(
            q=q, id_departamento=id_departamento, id_provincia=id_provincia,
            id_municipio=id_municipio, id_tipo_evento=id_tipo_evento,
            id_estado=id_estado, estado=estado, id_usuario_ugr=id_usuario_ugr,
            fecha_evento_desde=fecha_evento_desde, fecha_evento_hasta=fecha_evento_hasta,
            fecha_creacion_desde=fecha_creacion_desde, fecha_creacion_hasta=fecha_creacion_hasta,
            pendiente_eliminacion=pendiente_eliminacion, pendiente_actualizacion=pendiente_actualizacion,
            con_foto=con_foto, sin_foto=sin_foto,
            imp_poblacion=imp_poblacion, imp_salud=imp_salud,
            imp_infraestructura=imp_infraestructura, imp_servicios=imp_servicios,
            imp_educacion=imp_educacion, imp_vivienda=imp_vivienda,
            imp_agropecuario=imp_agropecuario, imp_proteccion=imp_proteccion,
            imp_necesidades=imp_necesidades,
            tiene_agricultura=tiene_agricultura, tiene_pecuario=tiene_pecuario,
        )
        if forzar_scope:
            f.update(service.scope_geografico(user))
            if user["id_rol"] in (6, 7) and f.get("id_usuario_ugr") is None:
                f["id_usuario_ugr"] = user["id_usuario"]
        elif geo_scope:
            f.update(service.scope_geografico(user))
        return f

    return _filtros_dep


_filtros_dep = _filtros_dep_factory(forzar_scope=True)
_filtros_dep_abierto = _filtros_dep_factory(forzar_scope=False)
_filtros_dep_reporte = _filtros_dep_factory(forzar_scope=False, geo_scope=True)


# ----------------------------------------------------------------------------
#  REPORTES (solo totales/agregados) — antes de /{id} para no capturar rutas
#  Filtros con geo-scope: 5/9 → departamento, 8 → municipio; 1-4 y 6/7 sin
#  restricción. Filtrar ademas por geografía con ?id_departamento=,
#  ?id_provincia=, ?id_municipio=.
# ----------------------------------------------------------------------------

@router.get("/reportes/mis-reportes", tags=[TAG_EDAN],
            summary="Listar mis EDAN (cabecera + localidades)",
            description="Lista los EDAN del usuario con su estructura completa (cabecera + localidades). "
                        "Scope: rol 6/7 ve lo propio; otro rol usa `?id_usuario=`.")
def reportes_mis_reportes_edan(
    id_usuario: int | None = Query(None),
    skip: int = Query(0, ge=0),
    limit: int = Query(50, ge=1, le=1000),
    todos: bool = Query(False, description="true = devolver todos sin LIMIT/OFFSET"),
    db: Session = Depends(get_db),
    _user=Depends(get_current_user),
):
    sc = service.scope_mis_edan_v2(_user, id_usuario)
    data, total = service.get_mis_edans(db, uid=sc["id_usuario"], id_departamento=sc["id_departamento"],
                                        id_municipio=sc["id_municipio"], skip=skip, limit=limit,
                                        todos=todos)
    return SuccessResponse(message="Reportes EDAN del usuario listados correctamente", data=data, total=total)


@router.get("/reportes/resumen", tags=[TAG_EDAN],
            response_model=ResumenReporteResponse,
            summary="Reporte resumen de localidades (totales agregados con filtros)",
            description="Totales agregados sobre TODAS las localidades (huérfanas + consolidadas) con "
                        "filtros (geografía, tipo_evento, estado de localidad, fechas, flags): "
                        "`totales`, `por_estado[]`, `por_tipo_evento[]`. Scope: 5/9 → departamento; 8 → municipio.")
def reportes_resumen_edan(
    f: dict = Depends(_filtros_dep_reporte),
    db: Session = Depends(get_db),
):
    data = service.reporte_resumen(db, f) or {}
    return ResumenReporteResponse(message="Resumen de localidades generado correctamente", data=data)


@router.get("/reportes/geografico", tags=[TAG_EDAN],
            response_model=ReporteGeografiaResponse,
            summary="Reporte geográfico de localidades (agrupado por d/p/m)",
            description="Localidades agrupadas por departamento/provincia/municipio con totales "
                        "acumulados, desglose de huérfanas/consolidadas. Scope: 5/9 → departamento; 8 → municipio.")
def reportes_geografico_edan(
    f: dict = Depends(_filtros_dep_reporte),
    limit: int | None = Query(None, ge=1, description="Registros por página. Sin valor: sin límite"),
    skip: int = Query(0, ge=0, description="Registros a saltar"),
    todos: bool = Query(False, description="true = devolver todos sin LIMIT/OFFSET"),
    db: Session = Depends(get_db),
):
    data = service.reporte_geografico(db, f) or []
    total = len(data)
    data = paginar_lista(data, limit, skip, todos)
    return ReporteGeografiaResponse(message="Reporte geográfico generado correctamente",
                                    data=data, total=total)


@router.get("/reportes/agricultura", tags=[TAG_EDAN],
            response_model=ReporteAgriculturaResponse,
            summary="Reporte de daños a agricultura (agregado)",
            description="Hectáreas afectadas/perdidas por cultivo, sobre TODAS las localidades. "
                        "Scope: 5/9 → departamento; 8 → municipio.")
def reportes_agricultura_edan(
    f: dict = Depends(_filtros_dep_reporte),
    limit: int | None = Query(None, ge=1, description="Registros por página. Sin valor: sin límite"),
    skip: int = Query(0, ge=0, description="Registros a saltar"),
    todos: bool = Query(False, description="true = devolver todos sin LIMIT/OFFSET"),
    db: Session = Depends(get_db),
):
    data = service.reporte_agricultura(db, f) or []
    total = len(data)
    data = paginar_lista(data, limit, skip, todos)
    return ReporteAgriculturaResponse(message="Reporte de agricultura generado correctamente",
                                      data=data, total=total)


@router.get("/reportes/pecuario", tags=[TAG_EDAN],
            response_model=ReportePecuarioResponse,
            summary="Reporte de daños pecuarios (agregado)",
            description="Animales afectados/muertos por especie, sobre TODAS las localidades. "
                        "Scope: 5/9 → departamento; 8 → municipio.")
def reportes_pecuario_edan(
    f: dict = Depends(_filtros_dep_reporte),
    limit: int | None = Query(None, ge=1, description="Registros por página. Sin valor: sin límite"),
    skip: int = Query(0, ge=0, description="Registros a saltar"),
    todos: bool = Query(False, description="true = devolver todos sin LIMIT/OFFSET"),
    db: Session = Depends(get_db),
):
    data = service.reporte_pecuario(db, f) or []
    total = len(data)
    data = paginar_lista(data, limit, skip, todos)
    return ReportePecuarioResponse(message="Reporte de pecuario generado correctamente",
                                   data=data, total=total)


@router.get("/mis-resumen", tags=[TAG_EDAN], response_model=MisResumenResponse,
            summary="Resumen de mis EDAN (totales + por estado_edan)",
            description="Totales agregados de los EDAN del usuario (grupos consolidados) y desglose "
                        "`por_estado[]` con `id_estado` + `nombre` + `cantidad` para refrescar badges, "
                        "según `estado_edan`. Scope: rol 6/7 ve lo propio; otro rol usa `?id_usuario=`.")
def mis_resumen_edan(
    id_usuario: int | None = Query(None),
    db: Session = Depends(get_db),
    _user=Depends(get_current_user),
):
    sc = service.scope_mis_edan_v2(_user, id_usuario)
    data = service.get_mis_resumen_edan(db, uid=sc["id_usuario"], id_departamento=sc["id_departamento"],
                                        id_municipio=sc["id_municipio"])
    return MisResumenResponse(message="Resumen de mis EDAN generado correctamente", data=data or {})


@router.get("/mis-estados", tags=[TAG_EDAN],
            summary="Listado ligero de mis EDAN (solo estado, sin localidades)",
            description="Lista ligera para refrescar badges de `id_estado` (estado_edan): "
                        "cabecera + estado + tipo_evento, SIN localidades anidadas.")
def mis_estados_edan(
    id_usuario: int | None = Query(None),
    skip: int = Query(0, ge=0),
    limit: int = Query(200, ge=1, le=1000),
    todos: bool = Query(False, description="true = devolver todos sin LIMIT/OFFSET"),
    db: Session = Depends(get_db),
    _user=Depends(get_current_user),
):
    sc = service.scope_mis_edan_v2(_user, id_usuario)
    data, total = service.list_mis_edans_estados(db, uid=sc["id_usuario"],
                                                 id_departamento=sc["id_departamento"],
                                                 id_municipio=sc["id_municipio"],
                                                 skip=skip, limit=limit, todos=todos)
    return SuccessResponse(message="Estados de mis EDAN listados correctamente", data=data, total=total)


@router.get("/mis-reportes", tags=[TAG_EDAN],
            summary="Listar mis EDAN (cabecera + localidades)",
            description="Lista los EDAN del usuario con su estructura completa (cabecera + localidades). "
                        "Ruta a nivel raíz para no ser capturada por `GET /{id}`. "
                        "Scope: rol 6/7 ve lo propio; otro rol usa `?id_usuario=`.")
def mis_reportes_edan(
    id_usuario: int | None = Query(None),
    skip: int = Query(0, ge=0),
    limit: int = Query(50, ge=1, le=1000),
    todos: bool = Query(False, description="true = devolver todos sin LIMIT/OFFSET"),
    db: Session = Depends(get_db),
    _user=Depends(get_current_user),
):
    sc = service.scope_mis_edan_v2(_user, id_usuario)
    data, total = service.get_mis_edans(db, uid=sc["id_usuario"], id_departamento=sc["id_departamento"],
                                        id_municipio=sc["id_municipio"], skip=skip, limit=limit,
                                        todos=todos)
    return SuccessResponse(message="Reportes EDAN del usuario listados correctamente", data=data, total=total)


@router.put("/{id}", tags=[TAG_EDAN],
            summary="Actualizar un EDAN",
            description="Actualiza las columnas reales de `edan.edan`. PUT parcial: basta enviar\n"
                        "solo los campos a cambiar. `id_usuario_alcalde` (int) asigna el alcalde;\n"
                        "los datos de contacto del responsable se leen por JOIN con `usuarios.usuario`.\n\n"
                        "**Roles 6 y 7 (UGR Municipio / Responsable Local):** solo pueden enviar\n"
                        "`id_usuario_alcalde`; cualquier otro campo devuelve 403. Roles 1-5 y 9\n"
                        "pueden editar todas las columnas.")
def actualizar_edan(id: int, data: EdanUpdateV2, db: Session = Depends(get_db), _user=Depends(get_current_user)):
    rol = _user.get("id_rol")
    if rol not in ROLES_EDAN_CREA and rol not in ROLES_ASIGNA_ALCALDE:
        raise HTTPException(
            status_code=403,
            detail=f"Rol {rol} no autorizado para actualizar EDAN. Roles permitidos: "
                   f"{ROLES_EDAN_CREA} o {ROLES_ASIGNA_ALCALDE} (solo id_usuario_alcalde)",
        )
    payload = data.model_dump(exclude_unset=True)
    if rol not in ROLES_EDAN_CREA:
        no_permitidos = set(payload) - PU_ALCALDE_ONLY_FIELDS
        if no_permitidos:
            raise HTTPException(
                status_code=403,
                detail=f"Rol {rol} solo puede modificar id_usuario_alcalde. "
                       f"Campos no permitidos: {', '.join(sorted(no_permitidos))}",
            )
    try:
        result = service.update_edan(db, id, payload)
    except HTTPException:
        raise
    except Exception as e:
        raise db_error(e)
    if not result:
        raise HTTPException(status_code=404, detail="EDAN no encontrado")
    return SuccessResponse(message="EDAN actualizado correctamente", data=result)


@router.delete("/{id}", tags=[TAG_EDAN], dependencies=[Depends(require_rol(*ROLES_EDAN_CREA))],
               summary="Eliminar un EDAN (lógico o permanente)")
def eliminar_edan(id: int, permanente: bool = Query(False), db: Session = Depends(get_db), _user=Depends(get_current_user)):
    if permanente:
        if not service.delete_edan(db, id):
            raise HTTPException(status_code=404, detail="EDAN no encontrado")
        return MessageResponse(message="EDAN eliminado permanentemente")
    result = service.soft_delete_edan(db, id)
    if not result:
        raise HTTPException(status_code=404, detail="EDAN no encontrado")
    return SuccessResponse(message="EDAN marcado para eliminación", data=result)


# OJO: PUT /{id}/deshacer y POST /consolidar se eliminaron de este router
# (API vieja): ahora viven en router_v2_nuevas como PUT /{ref}/deshacer y
# POST /consolidar con contrato uuid (§20.17) y deben ganar en enrutado
# (main.V2_ROUTERS: edan_cabecera ANTES que edan_nuevas; aquí sólo quedan
# las rutas no capturadas: /reportes/*, /mis-*, PUT|DELETE /{id},
# POST /consolidar/auto, PUT /localidades/*).


@router.post("/consolidar/auto", tags=[TAG_EDAN_LOCALIDADES], dependencies=[Depends(require_rol(*ROLES_LOCALES))],
             summary="Consolidación automática de localidades")
def consolidar_auto_endpoint(id_municipio: int = Query(...), id_tipo_evento: int = Query(...),
                             db: Session = Depends(get_db), _user=Depends(get_current_user)):
    try:
        result = service.consolidar_auto(db, id_municipio, id_tipo_evento, _user["id_usuario"])
    except HTTPException:
        raise
    except Exception as e:
        raise db_error(e)
    return SuccessResponse(message="EDAN consolidado automáticamente", data=result)


@router.put("/localidades/{id_localidad}/desconsolidar", tags=[TAG_EDAN_LOCALIDADES],
            dependencies=[Depends(require_rol(*ROLES_LOCALES))], summary="Desconsolidar una localidad")
def desconsolidar_endpoint(id_localidad: int, db: Session = Depends(get_db), _user=Depends(get_current_user)):
    try:
        result = service.desconsolidar(db, id_localidad)
    except HTTPException:
        raise
    except Exception as e:
        raise db_error(e)
    return SuccessResponse(message="Localidad desconsolidada correctamente", data=result)


@router.put("/localidades/{id_localidad}/estado", tags=[TAG_EDAN_LOCALIDADES],
            dependencies=[Depends(require_rol(1, 6, 7))], summary="Cambiar estado de localidad (por id_edan_localidad)",
            description="Cuerpo: `{\"id_edan_localidad_estado\": int, \"observacion_estado\": str|null}`.\n"
                        "`observacion_estado` = motivo del cambio; OBLIGATORIA si el destino es 'Rechazado UGR'\n"
                        "(422 si falta); si no se envía en otros cambios se conserva la anterior.\n\n"
                        "**Roles permitidos:** 1 (superadmin, solo sus propias localidades), 6 (UGR municipio), 7 (Responsable local).")
def cambiar_estado_localidad_endpoint(id_localidad: int, data: LocalidadEstadoUpdate,
                                       db: Session = Depends(get_db), _user=Depends(get_current_user)):
    try:
        result = service.cambiar_estado_localidad(db, id_localidad, data.id_edan_localidad_estado,
                                                  data.observacion_estado, _user=_user)
    except HTTPException:
        raise
    except Exception as e:
        raise db_error(e)
    if not result:
        raise HTTPException(status_code=404, detail="Localidad no encontrada")
    return SuccessResponse(message="Estado de localidad actualizado correctamente", data=result)



@router.post("/importar-excel", tags=[TAG_EDAN],
            summary="Importar histórico legacy desde Excel (BD GENERAL)",
            description="Recibe un .xlsx con hoja 'BD GENERAL' (o 'BDedan') y carga cada fila "
                        "compatible como un EDAN consolidado + una localidad. "
                        "modo=simular solo cuenta; modo=importar escribe en BD.")
async def importar_excel_endpoint(
    archivo: UploadFile = File(..., description="Archivo .xlsx con la hoja 'BD GENERAL'"),
    modo: str = Query("simular", description="simular | importar"),
    db: Session = Depends(get_db),
    user=Depends(get_current_user),
):
    if not archivo.filename or not archivo.filename.lower().endswith(".xlsx"):
        raise HTTPException(status_code=400, detail="El archivo debe ser .xlsx")
    if modo not in ("simular", "importar"):
        raise HTTPException(status_code=400, detail="modo debe ser 'simular' o 'importar'")

    fd, ruta = tempfile.mkstemp(suffix=".xlsx")
    os.close(fd)
    try:
        with open(ruta, "wb") as f:
            shutil.copyfileobj(archivo.file, f)
        res = service_importar.importar_excel(
            db, ruta, solo_compatibles=True, modo=modo, id_usuario=user["id_usuario"])
    finally:
        try:
            os.remove(ruta)
        except OSError:
            pass
    return SuccessResponse(message="Importación procesada", data=res)
