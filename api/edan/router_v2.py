from typing import Literal
from datetime import date

from fastapi import APIRouter, Body, Depends, HTTPException, Query
from sqlalchemy.orm import Session

from ..auth.permisos import module_permiso
from ..dependencies import get_current_user
from ..database import get_db
from ..response import SuccessResponse, MessageResponse
from . import service
from .schemas import (
    LocalidadCabeceraCreate, LocalidadEstadoUpdateV2, LocalidadCreate,
    LocalidadDocumentoCreate, LocalidadDocumentoResponse,
    ImpactoPoblacion, EstablecimientoSalud, DanoVial, DanoInfraPublica,
    ServicioBasicoDetalle, UnidadEducativa, DanoVivienda, DanoAgricultura,
    DanoPecuario, InfraProductiva, GrupoVulnerable,
)
from .utils import require_rol, db_error

# ============================================================================
#  V2 — SYNC INCREMENTAL POR SECCIONES
#  Ruta de escritura por segmentos: cabecera primero, luego cada sección
#  como recurso independiente (UPSERT por id_seccion). NO destructivo:
#  lo que no viene, no se toca. Montado en /api/v2/edan (v1 queda intacto).
#
#  Los tags usan ">" para que swagger-ui-plugin-hierarchical-tags anide
#  cada sección como TERCER NIVEL dentro de EDAN_LOCALIDADES en /docs.
# ============================================================================

router = APIRouter(prefix="/edan", dependencies=[Depends(module_permiso("EDAN"))])

TAG_EDAN_LOCALIDADES = "EDAN_LOCALIDADES"
TAG_CABECERA = "EDAN_LOCALIDADES > Cabecera"
TAG_IMPACTO_POBLACION = "EDAN_LOCALIDADES > Impacto Poblacion"
TAG_PRIMERA_RESPUESTA = "EDAN_LOCALIDADES > Primera Respuesta"
TAG_SALUD_ESTABLECIMIENTOS = "EDAN_LOCALIDADES > Salud Establecimientos"
TAG_NECESIDAD_SALUD = "EDAN_LOCALIDADES > Necesidad Salud"
TAG_DANOS_VIALES = "EDAN_LOCALIDADES > Danos Viales"
TAG_DANOS_INFRA_PUBLICA = "EDAN_LOCALIDADES > Danos Infra Publica"
TAG_SERVICIOS_BASICOS = "EDAN_LOCALIDADES > Servicios Basicos"
TAG_UNIDADES_EDUCATIVAS = "EDAN_LOCALIDADES > Unidades Educativas"
TAG_DANOS_VIVIENDA = "EDAN_LOCALIDADES > Danos Vivienda"
TAG_DANOS_AGRICULTURA = "EDAN_LOCALIDADES > Danos Agricultura"
TAG_DANOS_PECUARIOS = "EDAN_LOCALIDADES > Danos Pecuario"
TAG_INFRA_PRODUCTIVA = "EDAN_LOCALIDADES > Infra Productiva"
TAG_PROTECCION = "EDAN_LOCALIDADES > Proteccion"
TAG_NECESIDAD_HUMANITARIA = "EDAN_LOCALIDADES > Necesidades Humanitarias"
TAG_DOCUMENTO = "EDAN_LOCALIDADES > edan_local_completo"
TAG_BUSCAR = "EDAN_LOCALIDADES > Buscar"

ROLES_LOCALES = (6, 7)  # UGR municipio + Responsable local

PATH_TO_SCHEMA = {
    "impacto-poblacion": ImpactoPoblacion,
    "salud-establecimientos": EstablecimientoSalud,
    "danos-viales": DanoVial,
    "danos-infra-publica": DanoInfraPublica,
    "servicios-basicos": ServicioBasicoDetalle,
    "unidades-educativas": UnidadEducativa,
    "danos-vivienda": DanoVivienda,
    "danos-agricultura": DanoAgricultura,
    "danos-pecuarios": DanoPecuario,
    "infra-productiva": InfraProductiva,
    "proteccion": GrupoVulnerable,
}


# ----------------------------------------------------------------------------
#  0) LISTADO / RESUMEN / ESTADOS LIGEROS (para la web)
#  Refresco de lista: mis-estados (ligero, sin secciones) + mis-resumen.
#  Carga completa de UN ítem: GET /localidades/{id_localidad} (todas las secciones).
# ----------------------------------------------------------------------------

@router.get("/localidades/mis-reportes", tags=[TAG_EDAN_LOCALIDADES, TAG_CABECERA],
            summary="Listar mis localidades (completo o comprimido, todas las secciones)",
            description="Devuelve TODAS las localidades del usuario autenticado.\n\n"
                        "- `modo=completo` (default): estructura completa anidada (las 14 secciones, "
                        "tengan datos o no).\n"
                        "- `modo=comprimido`: cabecera + los 22 flags `imp_*` + SOLO las secciones que "
                        "tienen datos (payload mínimo; los flags indican qué secciones habilitar).\n\n"
                        "**Roles con scope propio:** 6 (UGR municipio), 7 (Responsable local) — solo ven las propias.\n"
                        "Otros roles (1-5, 8, 9) pueden consultar por `id_usuario`.")
def mis_reportes_localidades(
    id_usuario: int | None = Query(None),
    skip: int = Query(0, ge=0),
    limit: int = Query(50, ge=1, le=1000),
    todos: bool = Query(False, description="true = devolver todos sin LIMIT/OFFSET"),
    solo_huerfanas: bool | None = Query(None, description="True=huérfanas, False=consolidadas, None=todas"),
    id_departamento: int | None = Query(None, description="Filtrar por departamento (FK shared.departamento)"),
    id_municipio: int | None = Query(None, description="Filtrar por municipio (FK shared.municipio)"),
    modo: Literal["completo", "comprimido"] = Query("completo",
                                                    description="completo=todas las secciones, comprimido=solo las que tienen datos"),
    db: Session = Depends(get_db),
    _user=Depends(get_current_user),
):
    sc = service.scope_mis_localidades_v2(_user, id_usuario, geo=(id_departamento, id_municipio))
    data, total = service.get_mis_localidades(db, uid=sc["id_usuario"], skip=skip, limit=limit,
                                              todos=todos,
                                              solo_huerfanas=solo_huerfanas,
                                              solo_con_datos=(modo == "comprimido"),
                                              id_departamento=sc["id_departamento"],
                                              id_municipio=sc["id_municipio"])
    return SuccessResponse(message="Mis localidades listadas correctamente", data=data, total=total)


@router.get("/localidades/filtrar", tags=[TAG_EDAN_LOCALIDADES, TAG_BUSCAR],
            summary="Filtrar localidades (comprimido) con filtros de cabecera",
            description="Devuelve TODAS las localidades (de cualquier usuario) en formato **documento v2 "
                        "COMPRIMIDO**: cabecera + los 22 flags `imp_*` + SOLO las secciones que tienen datos "
                        "(las vacías se omiten).\n\n"
                        "Todos los filtros son **opcionales** y combinables (AND):\n"
                        "- `fecha_llenado_desde` / `fecha_llenado_hasta`: rango de fecha de llenado de la cabecera.\n"
                        "- `fecha_evento_desde` / `fecha_evento_hasta`: rango de fecha del evento.\n"
                        "- `id_tipo_evento`, `id_tipo_localidad`, `id_departamento`, `id_provincia`, `id_municipio`, "
                        "`id_estado`: filtros por FK.\n"
                        "- `solo_huerfanas`: `true`=huérfanas (`id_edan IS NULL`), `false`=consolidadas, `null`=todas.\n"
                        "- `id_usuario`: si se envía, limita a las localidades de ese usuario.\n\n"
                        "**Alcance por rol**: 5/9→su departamento, 8→su municipio, 6/7→TODO su municipio "
                        "(el `id_municipio` del query se ignora a favor del del token); 1-4 nacional.\n\n"
                        "Si se omite `id_departamento` y `id_municipio`, trae localidades de todo el país.")
def filtrar_localidades(
    skip: int = Query(0, ge=0),
    limit: int = Query(50, ge=1, le=1000),
    todos: bool = Query(False, description="true = devolver todos sin LIMIT/OFFSET"),
    fecha_llenado_desde: date | None = Query(None, description="Filtrar por rango: fecha de llenado del reporte (inclusive)"),
    fecha_llenado_hasta: date | None = Query(None, description="Filtrar por rango: fecha de llenado del reporte (inclusive)"),
    fecha_evento_desde: date | None = Query(None, description="Filtrar por rango: fecha del evento (inclusive)"),
    fecha_evento_hasta: date | None = Query(None, description="Filtrar por rango: fecha del evento (inclusive)"),
    id_tipo_evento: int | None = Query(None, description="Filtrar por tipo de evento (FK edan.tipo_evento)"),
    id_tipo_localidad: int | None = Query(None, description="Filtrar por tipo de localidad (FK edan.tipo_localidad)"),
    id_departamento: int | None = Query(None, description="Filtrar por departamento (FK shared.departamento)"),
    id_provincia: int | None = Query(None, description="Filtrar por provincia (FK shared.provincia)"),
    id_municipio: int | None = Query(None, description="Filtrar por municipio (FK shared.municipio)"),
    id_estado: int | None = Query(None, description="Filtrar por estado de localidad (FK edan.edan_localidades_estado)"),
    solo_huerfanas: bool | None = Query(None, description="true=huérfanas (id_edan NULL), false=consolidadas, null=todas"),
    id_usuario: int | None = Query(None, description="Filtrar por usuario específico (opcional)"),
    db: Session = Depends(get_db),
    _user=Depends(get_current_user),
):
    scope = service.scope_geografico(_user)
    if "id_departamento" in scope:
        id_departamento = scope["id_departamento"]
    if "id_municipio" in scope:
        id_municipio = scope["id_municipio"]
    # Rol 6/7 (roles propios): alcance de TODO su municipio. El id_municipio
    # del query se ignora a favor del forzado del token (ver service.scope_*).
    if _user.get("id_rol") in service.ROLES_PROPIOS:
        mun = _user.get("id_municipio")
        if mun is None:
            raise HTTPException(status_code=403,
                                detail="El usuario no tiene municipio asignado")
        id_departamento = None
        id_municipio = mun
    data, total = service.filtrar_localidades_documento(
        db, skip=skip, limit=limit, todos=todos,
        fecha_llenado_desde=fecha_llenado_desde,
        fecha_llenado_hasta=fecha_llenado_hasta,
        fecha_evento_desde=fecha_evento_desde,
        fecha_evento_hasta=fecha_evento_hasta,
        id_tipo_evento=id_tipo_evento,
        id_tipo_localidad=id_tipo_localidad,
        id_departamento=id_departamento,
        id_provincia=id_provincia,
        id_municipio=id_municipio,
        id_estado=id_estado,
        solo_huerfanas=solo_huerfanas,
        id_usuario=id_usuario,
    )
    return SuccessResponse(message="Localidades filtradas correctamente", data=data, total=total)


@router.get("/localidades/mis-resumen", tags=[TAG_EDAN_LOCALIDADES, TAG_CABECERA],
            summary="Resumen de mis localidades (totales + por estado)",
            description="Totales agregados de las localidades del usuario y desglose `por_estado[]` "
                        "con `id_edan_localidad_estado` + `nombre` + `cantidad` para refrescar badges.")
def mis_resumen_localidades(
    id_usuario: int | None = Query(None),
    db: Session = Depends(get_db),
    _user=Depends(get_current_user),
):
    sc = service.scope_mis_localidades_v2(_user, id_usuario)
    return SuccessResponse(message="Resumen de mis localidades generado correctamente",
                           data=service.get_mis_localidades_resumen(
                               db, uid=sc["id_usuario"],
                               id_departamento=sc["id_departamento"], id_municipio=sc["id_municipio"]) or {})


@router.get("/localidades/mis-estados", tags=[TAG_EDAN_LOCALIDADES, TAG_CABECERA],
            summary="Listado ligero de mis localidades (solo estado, sin secciones)",
            description="Lista ligera para refrescar badges de `id_edan_localidad_estado`: "
                        "cabecera + estado + flags de sync, SIN secciones (payload mínimo).")
def mis_estados_localidades(
    id_usuario: int | None = Query(None),
    skip: int = Query(0, ge=0),
    limit: int = Query(200, ge=1, le=1000),
    todos: bool = Query(False, description="true = devolver todos sin LIMIT/OFFSET"),
    db: Session = Depends(get_db),
    _user=Depends(get_current_user),
):
    sc = service.scope_mis_localidades_v2(_user, id_usuario)
    data, total = service.list_mis_localidades_estados(
        db, uid=sc["id_usuario"], id_departamento=sc["id_departamento"],
        id_municipio=sc["id_municipio"], skip=skip, limit=limit, todos=todos)
    return SuccessResponse(message="Estados de mis localidades listados correctamente", data=data, total=total)


@router.get("/localidades/{id_localidad}", tags=[TAG_EDAN_LOCALIDADES, TAG_CABECERA],
            summary="Obtener UNA localidad completa (todas las secciones)",
            description="Devuelve una sola localidad con TODAS sus secciones anidadas (`_build_localidad`).\n\n"
                        "- `modo=completo` (default): las 14 secciones.\n"
                        "- `modo=comprimido`: cabecera + los 22 flags `imp_*` + SOLO las secciones con datos.\n\n"
                        "**Modo offline:** `id_localidad` puede ser `id_local` (UUID) o `id_edan_localidad` (int).\n"
                        "**Uso web:** al hacer clic en un ítem de la lista, esta API carga todo el contenido.")
def obtener_localidad_completa(id_localidad: str,
                               modo: Literal["completo", "comprimido"] = Query("completo",
                                                                                description="completo=todas las secciones, comprimido=solo las que tienen datos"),
                               db: Session = Depends(get_db),
                               _user=Depends(get_current_user)):
    id_edan = service._resolve_localidad_id(db, id_localidad)
    service.validar_scope_localidad(db, _user, id_edan)
    result = service._build_localidad(db, id_edan, solo_con_datos=(modo == "comprimido"))
    if not result:
        raise HTTPException(status_code=404, detail=f"Localidad {id_localidad} no encontrada")
    return SuccessResponse(message="Localidad obtenida correctamente", data=result)


# ----------------------------------------------------------------------------
#  LOCALIDAD COMPLETA / TODO-EN-UNO (grupo exclusivo v2) — sync simétrico, SIEMPRE compacto.
#  GET  /documento          → descarga la localidad completa (solo secciones true + fechas).
#  POST /documento          → crea la localidad a partir del JSON (id_local key).
#  PUT  /documento          → actualiza una localidad existente desde el JSON.
#  SIEMPRE COMPACTO: la salida muestra solo las secciones con imp_*=true o con datos;
#  la entrada recibe las true. No existe modo completo/extendido.
#  Cada sección lleva su fecha_modificacion (LWW); el JSON trae la top-level.
# ----------------------------------------------------------------------------

@router.get("/localidades/{id_localidad}/documento",
            tags=[TAG_EDAN_LOCALIDADES, TAG_DOCUMENTO],
            response_model=SuccessResponse,
            responses={200: {"model": LocalidadDocumentoResponse}},
            summary="Obtener localidad completa (todo en uno, siempre compacto)",
            description="Devuelve la localidad como un JSON simétrico ready-to-send para "
                        "POST/PUT /documento. Include cabecera + 23 flags `imp_*` + SOLO las "
                        "secciones con datos (11 array + 3 objeto), cada una con su "
                        "`fecha_modificacion` (LWW por fila) y la `fecha_modificacion` top-level.\n\n"
                        "**SIEMPRE COMPACTO:** la salida muestra solo las secciones con `imp_*=true` "
                        "o con datos; las `false`/vacías se omiten. `id_localidad` acepta `id_local` (UUID) "
                        "o `id_edan_localidad` (int).")
def obtener_documento(id_localidad: str, db: Session = Depends(get_db), _user=Depends(get_current_user)):
    id_edan = service._resolve_localidad_id(db, id_localidad)
    service.validar_scope_localidad(db, _user, id_edan)
    result = service.serialize_document(db, id_edan)
    if not result:
        raise HTTPException(status_code=404, detail=f"Localidad {id_localidad} no encontrada")
    return SuccessResponse(message="Localidad completa obtenida correctamente", data=result)


@router.post("/localidades/documento", status_code=201,
             tags=[TAG_EDAN_LOCALIDADES, TAG_DOCUMENTO],
             dependencies=[Depends(require_rol(1, 6, 7))],
             response_model=SuccessResponse,
             responses={201: {"model": LocalidadDocumentoResponse}},
             summary="Crear localidad completa (todo en uno, siempre compacto)",
             description="Crea la localidad (cabecera + flags + secciones) desde un solo JSON. "
                         "`id_local` (UUID offline) es la clave de dedupe: si ya existe, actualiza; "
                         "si no, crea. Solo se procesan las secciones enviadas (flag `imp_*`=true).\n\n"
                         "**SIEMPRE COMPACTO:** se envía lo `true`; las secciones no enviadas (false) "
                         "no se recrean ni se tocan. **Fotos:** no van inline; subir binarios primero con "
                         "`/localidades/foto/subir` y enviar el `path` devuelto en `fotografia`.\n\n"
                         "**Forma fija:** las 11 secciones 1:N aceptan objeto único o array (se normalizan "
                         "a array); las 3 secciones 1:1 (primera-respuesta, necesidad-salud, "
                         "necesidad-humanitaria) reciben UN solo objeto (array de >1 → 400).")
def crear_documento(data: LocalidadDocumentoCreate, db: Session = Depends(get_db), _user=Depends(get_current_user)):
    try:
        result = service.apply_document(db, None, data.model_dump(), id_usuario=_user["id_usuario"])
    except HTTPException:
        raise
    except ValueError as e:
        db.rollback()
        raise HTTPException(status_code=400, detail=str(e))
    except Exception as e:
        db.rollback()
        raise db_error(e)
    return SuccessResponse(message="Localidad creada correctamente", data=result)


@router.put("/localidades/{id_localidad}/documento",
            tags=[TAG_EDAN_LOCALIDADES, TAG_DOCUMENTO],
            dependencies=[Depends(require_rol(*ROLES_LOCALES))],
            response_model=SuccessResponse,
            responses={200: {"model": LocalidadDocumentoResponse}},
            summary="Actualizar localidad completa (todo en uno, siempre compacto)",
            description="Aplica el JSON sobre una localidad existente: cabecera + flags + secciones. "
                        "Cada sección con UPSERT por `id_seccion` y LWW (`GREATEST` de `fecha_modificacion`). "
                        "Las secciones ausentes en el JSON se dejan intactas (no destructivo).\n\n"
                        "**SIEMPRE COMPACTO / Forma fija / fotos / 400 en 1:1:** igual que POST /documento.")
def actualizar_documento(id_localidad: str, data: LocalidadDocumentoCreate,
                         db: Session = Depends(get_db), _user=Depends(get_current_user)):
    id_edan = service._resolve_localidad_id(db, id_localidad)
    try:
        result = service.apply_document(db, id_edan, data.model_dump(), id_usuario=_user["id_usuario"])
    except HTTPException:
        raise
    except ValueError as e:
        db.rollback()
        raise HTTPException(status_code=400, detail=str(e))
    except Exception as e:
        db.rollback()
        raise db_error(e)
    return SuccessResponse(message="Localidad actualizada desde documento correctamente", data=result)


@router.delete("/localidades/{id_localidad}/documento",
               tags=[TAG_EDAN_LOCALIDADES, TAG_DOCUMENTO],
               dependencies=[Depends(require_rol(*ROLES_LOCALES))],
               response_model=MessageResponse,
               summary="Eliminar localidad completa (todo en uno)",
               description="Elimina FÍSICAMENTE la localidad completa (cabecera + flags + todas las "
                           "secciones) del documento todo-en-uno v2. Acepta `id_localidad` como "
                           "`id_edan_localidad` (int) o `id_local` (UUID).\n\n"
                           "**Regla de negocio:** SOLO se puede borrar si la localidad es HUÉRFANA "
                           "(id_edan NULL). Si está consolidada en un EDAN (id_edan NOT NULL) la API "
                           "responde 403: debe eliminarse con `DELETE /edan/{id}/localidades/{id_localidad}`.")
def eliminar_documento(id_localidad: str, db: Session = Depends(get_db), _user=Depends(get_current_user)):
    try:
        service.delete_document(db, id_localidad)
    except HTTPException:
        raise
    except ValueError as e:
        db.rollback()
        raise HTTPException(status_code=400, detail=str(e))
    except Exception as e:
        db.rollback()
        raise db_error(e)
    return MessageResponse(message="Localidad eliminada correctamente")


# ----------------------------------------------------------------------------
#  1) CABECERA — 1er paso del flujo (crea/actualiza solo la cabecera)
# ----------------------------------------------------------------------------

@router.post("/localidades/cabecera", status_code=201, tags=[TAG_EDAN_LOCALIDADES, TAG_CABECERA],
             dependencies=[Depends(require_rol(*ROLES_LOCALES))],
             summary="Crear/actualizar cabecera de localidad (1er paso del sync por secciones)",
             description="Crea o actualiza SOLO la cabecera de `edan.edan_localidades` usando `id_local` "
                         "(UUID offline) como clave de dedupe. NUNCA toca secciones.\n\n"
                         "Devuelve `id_edan_localidad` para poder enviar las secciones después.\n\n"
                         "**Roles permitidos:** 6 (UGR municipio), 7 (Responsable local).")
def upsert_cabecera(data: LocalidadCabeceraCreate, db: Session = Depends(get_db),
                    _user=Depends(get_current_user)):
    try:
        payload = data.model_dump()
        if payload.get("id_usuario") is None:
            payload["id_usuario"] = _user["id_usuario"]
        result = service.upsert_cabecera(db, payload)
    except Exception as e:
        db.rollback()
        raise db_error(e)
    return SuccessResponse(message="Cabecera guardada correctamente", data=result)


@router.get("/localidades/por-id-local/{id_local}", tags=[TAG_EDAN_LOCALIDADES, TAG_CABECERA],
            summary="Mapear id_local del móvil al id_edan_localidad del servidor")
def mapear_por_id_local(id_local: str, db: Session = Depends(get_db), _user=Depends(get_current_user)):
    result = service._map_localidad_by_id_local(db, id_local)
    if not result:
        raise HTTPException(status_code=404, detail=f"No existe localidad con id_local={id_local}")
    service.validar_scope_localidad(db, _user, result["id_edan_localidad"])
    return SuccessResponse(message="Localidad mapeada correctamente", data=result)


# ----------------------------------------------------------------------------
#  EJEMPLOS JSON POR SECCIÓN (para Swagger /docs/v2)
#  Muestran la estructura exacta que acepta cada POST de sección, tanto en
#  modo ONLINE (id_edan_localidad en el path) como OFFLINE (id_local UUID).
#  El `id_seccion` lo genera el cliente UNA vez y se REUSA en cada edición.
# ----------------------------------------------------------------------------

def _ejemplo_con_foto(updates: dict) -> dict:
    base = {
        "id_seccion": "1a0357323cb-659d0c9c3d415",
        "fotografia": "/uploads/reports/70101/abc123.png",
        "coordenada_lat": -17.3934,
        "coordenada_lon": -66.1574,
    }
    base.update(updates)
    return base


def _ejemplo_sin_foto(updates: dict) -> dict:
    base = {
        "id_seccion": "1a0357323cb-659d0c9c3d415",
    }
    base.update(updates)
    return base


BODY_EXAMPLES_SECCIONES: dict[str, dict] = {
    "impacto-poblacion": {
        "Objeto único": {"value": _ejemplo_sin_foto({"id_grupo_etario": 3, "fallecidos": 2, "heridos": 8, "desaparecidos": 0})},
        "Grupo (array)": {"value": [
            _ejemplo_sin_foto({"id_seccion": "sec_imp_01", "id_grupo_etario": 1, "fallecidos": 0, "heridos": 3}),
            _ejemplo_sin_foto({"id_seccion": "sec_imp_02", "id_grupo_etario": 4, "fallecidos": 1, "heridos": 2}),
        ]},
        "Compat v1 (string legacy)": {"value": _ejemplo_sin_foto({"rango": "Adulto de 19-60 años", "fallecidos": 2, "heridos": 8})},
    },
    "salud-establecimientos": {
        "Objeto único": {"value": _ejemplo_con_foto({
            "nombre_establecimiento": "Centro de Salud 15 de Agosto", "comunidad": "Nuevo Amanecer",
            "nivel_atencion": "2do Nivel", "dano_parcial": True, "dano_total": False,
            "medicos_afectados": 1, "enfermeras_afectadas": 2, "otros_afectados": 1})},
        "Grupo (array)": {"value": [
            _ejemplo_con_foto({"id_seccion": "sec_salud_01", "nombre_establecimiento": "Centro Salud 15 de Agosto", "comunidad": "Nuevo Amanecer", "nivel_atencion": "2do Nivel", "dano_parcial": True, "medicos_afectados": 1}),
            _ejemplo_con_foto({"id_seccion": "sec_salud_02", "nombre_establecimiento": "Posta San Juan", "comunidad": "San Juan", "nivel_atencion": "1er Nivel", "dano_total": True}),
        ]},
    },
    "danos-viales": {
        "Online + GPS": {"value": _ejemplo_con_foto({
            "via": True, "puente": False, "tramo": "Carretera al norte km 5", "dano_parcial": True,
            "dano_total": False, "km_danio": 3.5, "necesidades_inmediatas": "Reposición de señalética",
            "observaciones": "Tramo con derrumbe"})},
        "Grupo (array)": {"value": [
            _ejemplo_con_foto({"id_seccion": "sec_vial_01", "via": True, "puente": False, "tramo": "Carretera norte km 5", "dano_parcial": True, "km_danio": 3.5}),
            _ejemplo_con_foto({"id_seccion": "sec_vial_02", "via": False, "puente": True, "tramo": "Puente sobre río Tarija", "dano_total": True, "km_danio": 0}),
        ]},
    },
    "danos-infra-publica": {
        "Objeto único": {"value": _ejemplo_con_foto({
            "comunidad": "Nuevo Amanecer", "tipo_estructura": "Puente peatonal", "dano_parcial": False,
            "dano_total": True, "observaciones": "Estructura colapsada"})},
        "Grupo (array)": {"value": [
            _ejemplo_con_foto({"id_seccion": "sec_infra_01", "comunidad": "Nuevo Amanecer", "tipo_estructura": "Puente peatonal", "dano_total": True}),
            _ejemplo_con_foto({"id_seccion": "sec_infra_02", "comunidad": "San Juan", "tipo_estructura": "Alcaldía", "dano_parcial": True}),
        ]},
    },
    "servicios-basicos": {
        "Objeto único": {"value": _ejemplo_con_foto({
            "tipo": "energia_electrica", "dano_parcial": False, "dano_total": True,
            "necesidades_inmediatas": "Generador eléctrico", "observaciones": "Poste caído en red primaria"})},
        "Grupo (array)": {"value": [
            _ejemplo_con_foto({"id_seccion": "sec_sb_01", "tipo": "energia_electrica", "dano_total": True, "necesidades_inmediatas": "Generador"}),
            _ejemplo_con_foto({"id_seccion": "sec_sb_02", "tipo": "agua_potable", "dano_parcial": True, "necesidades_inmediatas": "Bombas de repuesto"}),
        ]},
    },
    "unidades-educativas": {
        "Objeto único": {"value": _ejemplo_con_foto({
            "nombre_establecimiento": "Escuela Nuevo Amanecer", "comunidad": "Nuevo Amanecer",
            "dano_parcial": True, "dano_total": False, "suspension_clases": True,
            "perdida_material": True, "funciona_albergue": False,
            "estudiantes": 120, "profesores": 5, "administrativos": 2,
            "observaciones": "Daños en techos"})},
        "Grupo (array)": {"value": [
            _ejemplo_con_foto({"id_seccion": "sec_ue_01", "nombre_establecimiento": "Escuela Nuevo Amanecer", "comunidad": "Nuevo Amanecer", "dano_parcial": True, "suspension_clases": True, "estudiantes": 120}),
            _ejemplo_con_foto({"id_seccion": "sec_ue_02", "nombre_establecimiento": "Colegio San Martín", "comunidad": "San Martín", "dano_total": True, "estudiantes": 200}),
        ]},
    },
    "danos-vivienda": {
        "Objeto único": {"value": _ejemplo_con_foto({
            "comunidad": "Nuevo Amanecer", "dano_parcial": 15, "dano_total": 4,
            "necesidades_inmediatas": "Carpas", "observaciones": "Viviendas de adobe"})},
        "Grupo (array)": {"value": [
            _ejemplo_con_foto({"id_seccion": "sec_viv_01", "comunidad": "Nuevo Amanecer", "dano_parcial": 15, "dano_total": 4, "necesidades_inmediatas": "Carpas"}),
            _ejemplo_con_foto({"id_seccion": "sec_viv_02", "comunidad": "San Juan", "dano_parcial": 8, "dano_total": 2}),
        ]},
    },
    "danos-agricultura": {
        "Objeto único": {"value": _ejemplo_con_foto({
            "tipo_cultivo": "Maíz", "id_cultivo": 12, "hectareas_afectadas": 5,
            "hectareas_perdidas": 2, "necesidades_inmediatas": "Semillas", "observaciones": "Cultivo en floración"})},
        "Grupo (array)": {"value": [
            _ejemplo_con_foto({"id_seccion": "sec_agri_01", "tipo_cultivo": "Maíz", "id_cultivo": 12, "hectareas_afectadas": 5, "hectareas_perdidas": 2, "necesidades_inmediatas": "Semillas"}),
            _ejemplo_con_foto({"id_seccion": "sec_agri_02", "tipo_cultivo": "Trigo", "id_cultivo": 15, "hectareas_afectadas": 3, "hectareas_perdidas": 1}),
        ]},
    },
    "danos-pecuarios": {
        "Objeto único": {"value": _ejemplo_con_foto({
            "especie": "Ganado vacuno", "id_especie": 3, "raza": "Cebuíno", "animales_afectados": 20,
            "animales_muertos": 6, "necesidades_inmediatas": "Forraje"})},
        "Grupo (array)": {"value": [
            _ejemplo_con_foto({"id_seccion": "sec_pec_01", "especie": "Ganado vacuno", "id_especie": 3, "animales_afectados": 20, "animales_muertos": 6}),
            _ejemplo_con_foto({"id_seccion": "sec_pec_02", "especie": "Ovinos", "id_especie": 8, "animales_afectados": 15, "animales_muertos": 3}),
        ]},
    },
    "infra-productiva": {
        "Objeto único": {"value": _ejemplo_con_foto({"tipo": "Almacén", "dano_parcial": 0, "dano_total": 1})},
        "Grupo (array)": {"value": [
            _ejemplo_con_foto({"id_seccion": "sec_infp_01", "tipo": "Almacén", "dano_parcial": 0, "dano_total": 1}),
            _ejemplo_con_foto({"id_seccion": "sec_infp_02", "tipo": "Molino", "dano_parcial": 1, "dano_total": 0}),
        ]},
    },
    "proteccion": {
        "Objeto único": {"value": _ejemplo_sin_foto({
            "id_grupo_vulnerable_catalogo": 2, "mujeres": 10, "hombres": 8,
            "apoyo_psicologico": True, "reposicion_documentos": False, "observaciones": "Niños y niñas"})},
        "Grupo (array)": {"value": [
            _ejemplo_sin_foto({"id_seccion": "sec_prot_01", "id_grupo_vulnerable_catalogo": 2, "mujeres": 10, "hombres": 8, "apoyo_psicologico": True}),
            _ejemplo_sin_foto({"id_seccion": "sec_prot_02", "id_grupo_vulnerable_catalogo": 5, "mujeres": 5, "hombres": 3, "observaciones": "Adultos mayores"}),
        ]},
    },
    "primera-respuesta": {
        "Objeto único": {"value": _ejemplo_sin_foto({"busqueda": True, "salvamento": False, "evacuacion": True, "observaciones": "Evacuación preventiva"})},
    },
    "necesidad-salud": {
        "Objeto único": {"value": _ejemplo_sin_foto({"numero_personas": 40, "otras_necesidades": "medicinas", "observaciones": "Falta insumos de primeros auxilios"})},
    },
    "necesidad-humanitaria": {
        "Objeto único": {"value": _ejemplo_sin_foto({"alimentos": True, "ropa_cama": True, "obs_alimentos": "Ración diaria", "obs_ropa_cama": "Frazadas y colchonetas"})},
    },
}


# ----------------------------------------------------------------------------
#  2) SECCIONES 1:N — grupo JSON (objeto único o array), UPSERT por id_seccion
# ----------------------------------------------------------------------------

SECCIONES_1N = [
    ("impacto-poblacion", TAG_IMPACTO_POBLACION, "Impacto en población",
     "edan_localidades_impacto_poblacion", service.create_impacto_poblacion, "id_impacto_poblacion"),
    ("salud-establecimientos", TAG_SALUD_ESTABLECIMIENTOS, "Establecimientos de salud",
     "edan_localidades_salud_establecimientos", service.create_establecimiento_salud, "id_establecimiento_salud"),
    ("danos-viales", TAG_DANOS_VIALES, "Daños viales",
     "edan_localidades_danos_viales", service.create_dano_vial, "id_dano_vial"),
    ("danos-infra-publica", TAG_DANOS_INFRA_PUBLICA, "Daños a infraestructura pública",
     "edan_localidades_danos_infra_publica", service.create_dano_infra_publica, "id_dano_infra"),
    ("servicios-basicos", TAG_SERVICIOS_BASICOS, "Servicios básicos",
     "edan_localidades_servicios_basicos", service.create_servicio_basico, "id_servicio_basico"),
    ("unidades-educativas", TAG_UNIDADES_EDUCATIVAS, "Unidades educativas",
     "edan_localidades_unidades_educativas", service.create_unidad_educativa, "id_unidad_educativa"),
    ("danos-vivienda", TAG_DANOS_VIVIENDA, "Daños a vivienda",
     "edan_localidades_danos_vivienda", service.create_dano_vivienda, "id_dano_vivienda"),
    ("danos-agricultura", TAG_DANOS_AGRICULTURA, "Daños a agricultura",
     "edan_localidades_danos_agricultura", service.create_dano_agricultura, "id_dano_agricultura"),
    ("danos-pecuarios", TAG_DANOS_PECUARIOS, "Daños pecuarios",
     "edan_localidades_danos_pecuario", service.create_dano_pecuario, "id_dano_pecuario"),
    ("infra-productiva", TAG_INFRA_PRODUCTIVA, "Infraestructura productiva",
     "edan_localidades_infra_productiva", service.create_infra_productiva, "id_infra_productiva"),
    ("proteccion", TAG_PROTECCION, "Grupos vulnerables (protección)",
     "edan_localidades_proteccion", service.create_proteccion, "id_grupo_vulnerable"),
]


def _registrar_seccion_1n(path, tag, label, tabla, create_fn, pk_col):
    @router.get(f"/localidades/{{id_localidad}}/{path}", tags=[TAG_EDAN_LOCALIDADES, tag],
                summary=f"Listar {label} de una localidad")
    def _list(id_localidad: str, skip: int = Query(0, ge=0), limit: int = Query(100, ge=1, le=1000),
              todos: bool = Query(False, description="true = devolver todos sin LIMIT/OFFSET"),
              db: Session = Depends(get_db), _user=Depends(get_current_user)):
        id_edan = service._resolve_localidad_id(db, id_localidad)
        service.validar_scope_localidad(db, _user, id_edan)
        # cantidad → paginación; todos=True → sin LIMIT/OFFSET
        page = "" if todos else " LIMIT :limit OFFSET :skip"
        params = {"id": id_edan}
        if not todos:
            params.update({"limit": limit, "skip": skip})
        rows = service._rows(db, f"""
            SELECT * FROM edan.{tabla} WHERE id_edan_localidad = :id
            ORDER BY {pk_col} DESC {page}
        """, params)
        total = service._row(db, f"SELECT COUNT(*) AS c FROM edan.{tabla} WHERE id_edan_localidad = :id",
                             {"id": id_edan})["c"]
        data = [dict(r) for r in rows]
        if tabla == "edan_localidades_danos_vivienda":
            # v2.53.0: la fila padre lleva el agregado comunidad; las viviendas
            # (una por casa, con coords y foto) van anidadas. El padre solo omite
            # coordenadas si tiene viviendas hijas; las filas legacy sin viviendas
            # conservan las suyas.
            for d in data:
                d["viviendas"] = service._viviendas(db, d["id_dano_vivienda"])
                if d["viviendas"]:
                    d["coordenada_lat"] = None
                    d["coordenada_lon"] = None
        return SuccessResponse(message=f"{label} listados", data=data, total=total)

    schema_cls = PATH_TO_SCHEMA[path]

    @router.post(f"/localidades/{{id_localidad}}/{path}", status_code=201,
                 tags=[TAG_EDAN_LOCALIDADES, tag],
                 dependencies=[Depends(require_rol(*ROLES_LOCALES))],
                 summary=f"Crear/actualizar {label} (grupo JSON sin-foto)",
                 description="Acepta un objeto único o un array de objetos de la MISMA sección.\n"
                             "Cada fila se guarda con UPSERT por su `id_seccion` y los errores se "
                             "aíslan por fila: si un ítem falla, los demás se guardan igual.\n\n"
                             "**Modo offline:** `id_localidad` puede ser `id_local` (UUID) o `id_edan_localidad` (int).\n"
                             "Si usas `id_local`, el servidor resuelve automáticamente.\n\n"
                             "**Roles permitidos:** 6 (UGR municipio), 7 (Responsable local).")
    def _post(id_localidad: str, payload: schema_cls | list[schema_cls] = Body(...,
              openapi_examples=BODY_EXAMPLES_SECCIONES.get(path)),
              db: Session = Depends(get_db), _user=Depends(get_current_user)):
        id_edan = service._resolve_localidad_id(db, id_localidad)
        out = service.upsert_seccion_batch(db, id_edan, create_fn, payload)
        if out["results"]:
            return SuccessResponse(message=f"{label} sincronizados correctamente", data=out)
        raise HTTPException(status_code=400, detail={"message": "Ninguna fila pudo guardarse", "errors": out["errors"]})

    @router.delete(f"/localidades/{{id_localidad}}/{path}/seccion/{{id_seccion}}",
                   tags=[TAG_EDAN_LOCALIDADES, tag],
                   dependencies=[Depends(require_rol(*ROLES_LOCALES))],
                   responses={200: {"model": MessageResponse}},
                   summary=f"Eliminar un ítem de {label} por id_seccion")
    def _delete_item(id_localidad: str, id_seccion: str,
                     db: Session = Depends(get_db), _user=Depends(get_current_user)):
        id_edan = service._resolve_localidad_id(db, id_localidad)
        ok = service.delete_seccion_item(db, tabla, id_edan, id_seccion)
        if not ok:
            raise HTTPException(status_code=404, detail="Ítem con ese id_seccion no encontrado")
        return MessageResponse(message=f"{label}: ítem eliminado correctamente")

    @router.delete(f"/localidades/{{id_localidad}}/{path}",
                   tags=[TAG_EDAN_LOCALIDADES, tag],
                   dependencies=[Depends(require_rol(*ROLES_LOCALES))],
                   responses={200: {"model": MessageResponse}},
                   summary=f"Vaciar toda la sección {label} de una localidad")
    def _delete_all(id_localidad: str, db: Session = Depends(get_db), _user=Depends(get_current_user)):
        id_edan = service._resolve_localidad_id(db, id_localidad)
        n = service.delete_seccion_todo(db, tabla, id_edan)
        return MessageResponse(message=f"{label}: {n} registro(s) eliminado(s)")


for _reg in SECCIONES_1N:
    _registrar_seccion_1n(*_reg)


# ----------------------------------------------------------------------------
#  3) SECCIONES 1:1 — objeto único, UPSERT por id_seccion o id_edan_localidad
# ----------------------------------------------------------------------------

SECCIONES_1TO1 = [
    ("primera-respuesta", TAG_PRIMERA_RESPUESTA, "Primera respuesta",
     "edan_localidades_primera_respuesta", service.create_primera_respuesta),
    ("necesidad-salud", TAG_NECESIDAD_SALUD, "Necesidades de salud",
     "edan_localidades_salud_necesidades", service.create_necesidad_salud),
    ("necesidad-humanitaria", TAG_NECESIDAD_HUMANITARIA, "Necesidades humanitarias",
     "edan_localidades_necesidades_humanitarias", service.create_necesidad_humanitaria),
]


def _registrar_seccion_1to1(path, tag, label, tabla, create_fn):
    @router.get(f"/localidades/{{id_localidad}}/{path}", tags=[TAG_EDAN_LOCALIDADES, tag],
                summary=f"Obtener {label} (sección 1:1)")
    def _get(id_localidad: str, db: Session = Depends(get_db), _user=Depends(get_current_user)):
        id_edan = service._resolve_localidad_id(db, id_localidad)
        service.validar_scope_localidad(db, _user, id_edan)
        row = service._row(db, f"SELECT * FROM edan.{tabla} WHERE id_edan_localidad = :id",
                           {"id": id_edan})
        if not row:
            raise HTTPException(status_code=404, detail=f"{label} no registrada para esta localidad")
        return SuccessResponse(message=f"{label} obtenida", data=dict(row))

    @router.post(f"/localidades/{{id_localidad}}/{path}", status_code=201,
                 tags=[TAG_EDAN_LOCALIDADES, tag],
                 dependencies=[Depends(require_rol(*ROLES_LOCALES))],
                 summary=f"Crear/actualizar {label} (sección 1:1, UPSERT sin foto)",
                 description="UPSERT por `id_seccion` con fallback por `id_edan_localidad` cuando "
                             "no se envía `id_seccion` (nunca duplica).\n\n"
                             "**Modo offline:** `id_localidad` puede ser `id_local` (UUID) o `id_edan_localidad` (int).\n\n"
                             "**Roles permitidos:** 6 (UGR municipio), 7 (Responsable local).")
    def _post(id_localidad: str, payload: dict = Body(...,
            openapi_examples=BODY_EXAMPLES_SECCIONES.get(path)),
              db: Session = Depends(get_db), _user=Depends(get_current_user)):
        id_edan = service._resolve_localidad_id(db, id_localidad)
        try:
            row = create_fn(db, id_edan, {"_id": id_edan, **dict(payload)})
        except Exception as e:
            db.rollback()
            raise db_error(e)
        service._bump_localidad_fecha(db, id_edan)
        db.commit()
        return SuccessResponse(message=f"{label} guardada correctamente", data=row)

    @router.delete(f"/localidades/{{id_localidad}}/{path}",
                   tags=[TAG_EDAN_LOCALIDADES, tag],
                   dependencies=[Depends(require_rol(*ROLES_LOCALES))],
                   responses={200: {"model": MessageResponse}},
                   summary=f"Eliminar {label} de una localidad (sección 1:1)")
    def _delete(id_localidad: str, db: Session = Depends(get_db), _user=Depends(get_current_user)):
        id_edan = service._resolve_localidad_id(db, id_localidad)
        n = service.delete_seccion_todo(db, tabla, id_edan)
        if not n:
            raise HTTPException(status_code=404, detail=f"{label} no registrada para esta localidad")
        return MessageResponse(message=f"{label} eliminada correctamente")


for _reg in SECCIONES_1TO1:
    _registrar_seccion_1to1(*_reg)


# ----------------------------------------------------------------------------
#  CAMBIO DE ESTADO DE LOCALIDAD (por id_local)
# ----------------------------------------------------------------------------

@router.put("/localidades/estado", tags=[TAG_EDAN_LOCALIDADES],
            dependencies=[Depends(require_rol(1, 6, 7))],
            summary="Cambiar estado de localidad (V2, por id_local)",
            description="Actualiza `id_edan_localidad_estado` de una localidad usando su `id_local` (UUID offline).\n\n"
                        "**Estados disponibles:**\n"
                        "- 1: Borrador\n"
                        "- 2: Enviado UGR\n"
                        "- 3: Aprobado UGR\n"
                        "- 4: Rechazado UGR\n"
                        "- 5: Aprobado Ajuste UGR\n"
                        "- 6: En revisión UGR\n\n"
                        "**Roles permitidos:** 1 (superadmin, solo sus propias localidades), 6 (UGR municipio), 7 (Responsable local).\n\n"
                        "Cuerpo adicional: `observacion_estado` (str|null) = motivo del cambio;\n"
                        "OBLIGATORIA si el destino es 'Rechazado UGR' (422 si falta); si no se\n"
                        "envía en otros cambios se conserva la anterior.")
def cambiar_estado_localidad(data: LocalidadEstadoUpdateV2, db: Session = Depends(get_db),
                              _user=Depends(get_current_user)):
    try:
        result = service.cambiar_estado_localidad_por_id_local(db, data.id_local, data.id_edan_localidad_estado,
                                                               data.observacion_estado, _user=_user)
    except HTTPException:
        raise
    except Exception as e:
        db.rollback()
        raise db_error(e)
    if not result:
        raise HTTPException(status_code=404, detail=f"Localidad con id_local={data.id_local} no encontrada")
    return SuccessResponse(message="Estado de localidad actualizado correctamente", data=result)
