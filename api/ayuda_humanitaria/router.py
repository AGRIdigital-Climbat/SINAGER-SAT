"""Router de Ayuda Humanitaria (Work Queue VIDECI).

Prefijo: /ayuda-humanitaria (montado en /api/v2 por main.py).
Contrato: AYUDA_HUMANITARIA_BACKEND.md v1.3.

Orden de rutas: los catalogos (/estados, /aprobacion/cadena, /kits, /parametros-prioridad)
van ANTES de /expedientes/{id_solicitud}: FastAPI resuelve en orden de
declaracion y un id_solicitud tipado int se llevaria paths genericos.
"""

from uuid import UUID

from fastapi import APIRouter, Depends, Query
from sqlalchemy.orm import Session

from ..database import get_db
from ..dependencies import get_current_user
from ..response import DataItemResponse, DataListResponse, MessageResponse, SuccessResponse
from ..auth.permisos import module_permiso
from ..edan.utils import require_rol
from . import service
from ..motor_aprobacion import service as motor_service
from ..motor_aprobacion.schemas import WorkflowAprobacionResponse
from .schemas import (
    ActaRecepcionCreate, AprobacionAyudaRequest, AprobacionesAyudaResponse,
    AsignacionRequest, CalcularNecesidadesRequest,
    DespacharRequest, EvaluacionCreate, ExpedienteDetalleResponse,
    ExpedienteResponse, EstadoRidaResponse, KitCreate, KitUpdate,
    OrdenDespachoCreate, PrepararRequest,
    ReporteQuery, TransicionAyudaRequest,
    ZonaGeograficaCreate, ZonaGeograficaUpdate,
)

router = APIRouter(
    prefix="/ayuda-humanitaria",
    dependencies=[Depends(module_permiso("RIDA"))],
)

TAG_AYUDA = "RIDA > Ayuda Humanitaria"
TAG_ASIGN = "RIDA > Asignación por Necesidades (v2.85)"
ROLES_CONFIG = (1, 2)

# Roles con alcance nacional en el listado; 5/9/14 -> departamento, 8 -> municipio
ROLES_NACIONALES_LISTADO = (1, 2, 3, 4, 6, 7)

DESC_CADENA = (
    "Niveles del motor SECUENCIAL de ayuda humanitaria (pasos 4-9 VIDECI), su "
    "rol, su alcance, la cadena por defecto y las cadenas por modalidad.\n\n"
    "A diferencia del motor de visaciones (cadena no estricta), aqui NO se "
    "puede aprobar un nivel sin que el anterior este aprobado: evaluacion → "
    "determinacion → autorizacion → almacen → despacho → entrega → cierre."
)

DESC_PUT_APROBACION = (
    "Aprueba o devuelve un nivel del motor de ayuda humanitaria. Cuerpo "
    "canonico: `{\"aprobado\": bool, \"observacion\": str}`.\n\n"
    "- **Cadena secuencial**: para aprobar, TODOS los niveles anteriores deben "
    "estar `aprobado` (409 si no).\n"
    "- `aprobado: false` devuelve al nivel ANTERIOR (motivo obligatorio en su "
    "fila, min "
    f"{service.OBS_MIN} caracteres) y deja este nivel en `espera_correccion`.\n"
    "- Al completarse los 7 niveles la solicitud pasa a `CERRADA`.\n\n"
    "| Codigo | Cuando |\n|---|---|\n"
    "| **400** | Nivel fuera de la cadena; devolver desde el primer nivel. |\n"
    "| **403** | Rol/alcance insuficiente para ese nivel. |\n"
    "| **404** | La solicitud no existe. |\n"
    "| **409** | El motor no esta iniciado (etapa EN_APROBACION); el nivel "
    "anterior no esta aprobado. |\n"
    "| **422** | `observacion` vacia o con menos de "
    f"{service.OBS_MIN} caracteres. |"
)


@router.get("/estados", tags=[TAG_AYUDA],
            response_model=DataListResponse[EstadoRidaResponse],
            summary="Badges del Work Queue (cat_estado_rida)")
def listar_estados(db: Session = Depends(get_db)):
    data = service.listar_estados(db)
    return DataListResponse(message="Estados listados correctamente", data=data, total=len(data))


@router.get("/aprobacion/cadena", tags=[TAG_AYUDA],
            summary="Catálogo de la cadena AH (workflow real)",
            description=(
                "Devuelve niveles, roles, alcance, etapas y gates del workflow "
                "`AYUDA_HUMANITARIA` leyendo `rida.workflow_nivel`."
            ))
def listar_cadena_ayuda(db: Session = Depends(get_db)):
    data = service.listar_cadena_flujo(db)
    return SuccessResponse(message="Cadena AH obtenida correctamente", data=data)


# ---------------------------------------------------------------------------
#  Reglas del motor de NECESIDADES (v2.61.0): catalogo -> COMPLETO
# ---------------------------------------------------------------------------

# ---------------------------------------------------------------------------
#  Work Queue
# ---------------------------------------------------------------------------

@router.get("/expedientes", tags=[TAG_AYUDA],
            response_model=DataListResponse[ExpedienteResponse],
            summary="Work Queue: expedientes de ayuda humanitaria (los más recientes primero)",
            description="Lista solicitudes desde ENVIADA en adelante (etapas de la cola "
                        "VIDECI). Los campos `estado` (badge), `dias_en_estado`, "
                        "`nombre_tecnico` y `tiene_motor` se **derivan del motor** en cada "
                        "lectura (regla 3): no son columnas.\n\n"
                        "**v2.85.2**: por default solo devuelve solicitudes "
                        "`id_modalidad=1` (Ayuda Humanitaria). UMEE (2) y "
                        "Rehabilitación (3/4) tienen sus APIs propias "
                        "(`/rida/umee/expedientes`, `/rida/solicitudes?id_modalidad=3`). "
                        "Para ver todas mezcladas (auditoría): `?todas_modalidades=true`.\n\n"
                        "- `limit`: cantidad a devolver (los más recientes primero).\n"
                        "- `skip`: desplazamiento.\n"
                        "- `todos=true`: devuelve todo sin paginar (lotes/KPIs).\n"
                        "- `estado`: código de `cat_estado_rida` (derivado).\n"
                        "- `q`: búsqueda por código RIDA o municipio.")
def listar_expedientes(
    estado: str | None = Query(None, description="Código de cat_estado_rida (ej. EN_APROBACION)"),
    id_municipio: int | None = Query(None, description="Filtrar por municipio"),
    id_departamento: int | None = Query(None, description="Filtrar por departamento"),
    id_modalidad: int | None = Query(None, description="(deprecated en AH: siempre 1) Si viene distinto de 1 sin todas_modalidades=true, devuelve 422"),
    todas_modalidades: bool = Query(False, description="v2.85.2: true = ver UMEE/Rehabilitación mezcladas (auditoría). Ignora id_modalidad."),
    tipo_evento: str | None = Query(None, description="Filtrar por tipo de evento (texto)"),
    fecha_desde: str | None = Query(None, description="Fecha desde (YYYY-MM-DD)"),
    fecha_hasta: str | None = Query(None, description="Fecha hasta (YYYY-MM-DD)"),
    q: str | None = Query(None, description="Código RIDA o nombre de municipio"),
    skip: int = Query(0, ge=0, description="Desplazamiento"),
    limit: int = Query(20, ge=1, le=100, description="Cantidad (los más recientes primero)"),
    todos: bool = Query(False, description="Devolver todos sin paginar"),
    db: Session = Depends(get_db),
    _user=Depends(get_current_user),
):
    filtros = {k: v for k, v in {
        "estado": estado, "id_municipio": id_municipio, "id_departamento": id_departamento,
        "id_modalidad": id_modalidad, "todas_modalidades": todas_modalidades,
        "tipo_evento": tipo_evento,
        "fecha_desde": fecha_desde, "fecha_hasta": fecha_hasta, "q": q,
    }.items() if v is not None}
    user_scope: dict = {}
    rol = _user.get("id_rol")
    if rol == 8 and _user.get("id_municipio"):
        user_scope["id_municipio"] = _user["id_municipio"]
    elif rol in (5, 9, 14) and _user.get("id_departamento"):
        user_scope["id_departamento"] = _user["id_departamento"]
    data, total = service.listar_expedientes(db, filtros, skip, limit, todos, user_scope)
    return DataListResponse(message="Expedientes listados correctamente", data=data, total=total)


@router.post("/expedientes/{id_solicitud}/iniciar", tags=[TAG_AYUDA],
             response_model=DataItemResponse[AprobacionesAyudaResponse],
             summary="Iniciar el motor (ENVIADA → EN_APROBACION, regla 0)",
             description="Crea una fila `pendiente` por cada nivel de la cadena activa y "
                         "avanza la solicitud a EN_APROBACION. Idempotente si ya está "
                         "iniciado. Requiere etapa ENVIADA (v2.60.0) y el checklist de "
                         "instancia 1 completo (409 si no).")
def iniciar_motor(id_solicitud: int, body: TransicionAyudaRequest | None = None,
                  db: Session = Depends(get_db), _user=Depends(get_current_user)):
    data = motor_service.iniciar_motor(db, id_solicitud, "AYUDA_HUMANITARIA", _user)
    return DataItemResponse(message="Motor de ayuda humanitaria iniciado", data=service._schema_aprobaciones_ayuda(db, data, id_solicitud))


@router.get("/expedientes/{id_solicitud}", tags=[TAG_AYUDA],
            response_model=DataItemResponse[ExpedienteDetalleResponse],
            summary="Detalle del expediente (Maestro-Detalle)",
            description="Cabecera + derivados + máquina de aprobaciones + evaluación + "
                        "artículos del motor + orden de despacho + acta + documentos del "
                        "evento RIDA (repositorio, **solo lectura**).")
def get_expediente(id_solicitud: int, db: Session = Depends(get_db),
                   _user=Depends(get_current_user)):
    data = service.get_expediente(db, id_solicitud, _user)
    if not data:
        from fastapi import HTTPException
        raise HTTPException(status_code=404, detail="Solicitud no encontrada")
    return DataItemResponse(message="Expediente obtenido correctamente", data=data)


# ---------------------------------------------------------------------------
#  Motor de aprobaciones
# ---------------------------------------------------------------------------

@router.get("/expedientes/{id_solicitud}/aprobacion", tags=[TAG_AYUDA],
            response_model=DataItemResponse[WorkflowAprobacionResponse],
            summary="Máquina de aprobaciones del expediente",
            description="Motor híbrido común.")
def get_aprobacion(id_solicitud: int, db: Session = Depends(get_db),
                   _user=Depends(get_current_user)):
    data = motor_service.obtener_aprobacion(db, id_solicitud, "AYUDA_HUMANITARIA", _user)
    return DataItemResponse(message="Aprobaciones obtenidas correctamente", data=data)


@router.put("/expedientes/{id_solicitud}/aprobacion/{nivel}", tags=[TAG_AYUDA],
            response_model=DataItemResponse[WorkflowAprobacionResponse],
            summary="Aprobar o devolver un nivel",
            description="Motor híbrido común.")
def set_aprobacion_nivel(id_solicitud: int, nivel: str, body: AprobacionAyudaRequest,
                         db: Session = Depends(get_db), _user=Depends(get_current_user)):
    if body.aprobado:
        data = motor_service.aprobar_nivel(db, id_solicitud, "AYUDA_HUMANITARIA", nivel, _user, body.observacion)
        msg = f"Aprobación {nivel} registrada"
    else:
        data = motor_service.devolver_nivel(db, id_solicitud, "AYUDA_HUMANITARIA", nivel, body.observacion or "", _user)
        msg = f"Devolución de {nivel} registrada"
    return DataItemResponse(message=msg, data=data)


# ---------------------------------------------------------------------------
#  Acciones de paso (cada una aprueba su nivel, §5.4)
# ---------------------------------------------------------------------------

@router.post("/expedientes/{id_solicitud}/evaluacion", tags=[TAG_AYUDA],
             response_model=DataItemResponse[AprobacionesAyudaResponse],
             summary="Paso 4: guardar evaluación nacional + aprobar 'evaluacion'")
def guardar_evaluacion(id_solicitud: int, body: EvaluacionCreate,
                       db: Session = Depends(get_db), _user=Depends(get_current_user)):
    data = service.guardar_evaluacion(db, id_solicitud, _user["id_usuario"], body, _user)
    return DataItemResponse(message="Evaluación registrada", data=data)


# ===========================================================================
#  MOTOR NUEVO v2.84: ASIGNACIÓN POR NECESIDADES (Ley 602 / DS 2342)
#  Fuente: rida.necesidad (empadronamiento). Kit=BOM por persona (opcional).
#  Sin reserva: stock baja solo al despachar. Multinivel: M->D->N->Otra instancia.
# ===========================================================================

@router.get("/kits", tags=[TAG_ASIGN],
            summary="Kits geográficos (BOM por persona/familia). Listado dinámico")
def listar_kits(
    limit: int = Query(100, ge=1, le=500, description="Cantidad (más recientes primero)"),
    skip: int = Query(0, ge=0, description="Saltar registros"),
    todos: bool = Query(False, description="Sin paginar (catálogo completo)"),
    id_categoria_ayuda: int | None = Query(None, description="Filtrar por categoría de ayuda"),
    alcance: str | None = Query(None, description="MUNICIPAL | DEPARTAMENTAL | ZONA | NACIONAL"),
    municipio: int | None = Query(None, description="Kits aplicables a este municipio (incluye sus ZONA y DEPARTAMENTAL y NACIONAL)"),
    departamento: int | None = Query(None, description="Kits del departamento"),
    zona: int | None = Query(None, description="Kits de la zona geográfica"),
    objetivo: str | None = Query(None, description="POR_PERSONA | POR_FAMILIA (kit-level)"),
    q: str | None = Query(None, description="Buscar por código/nombre"),
    activo: bool | None = Query(None, description="Filtrar por activo/inactivo"),
    db: Session = Depends(get_db), _user=Depends(get_current_user)):
    """Lista de kits con alcance geográfico. `todos=true` ignora limit/skip.
    Orden: fecha_creacion DESC. Si viene `municipio`, se devuelven los kits
    aplicables (incluye los de su zona/departamento/nacionales)."""
    data, total = service.listar_kits(db, limit=limit, skip=skip, todos=todos,
                                       id_categoria_ayuda=id_categoria_ayuda,
                                       alcance=alcance, municipio=municipio,
                                       departamento=departamento, zona=zona,
                                       objetivo=objetivo, q=q, activo=activo)
    return {"success": True, "message": "Kits listados", "data": data, "total": total}


@router.post("/kits", tags=[TAG_ASIGN], status_code=201,
             summary="Crear kit geográfico (alcance MUNICIPAL/DEPARTAMENTAL/ZONA/NACIONAL)")
def crear_kit(body: KitCreate, db: Session = Depends(get_db), _user=Depends(get_current_user)):
    """Roles 1/2: cualquier alcance. Rol 6 UGR Municipal: solo MUNICIPAL con
    id_municipio == municipio del usuario."""
    return {"success": True, "message": "Kit creado",
            "data": service.crear_kit(db, body.model_dump(), user=_user)}


@router.get("/kits/{id_kit}", tags=[TAG_ASIGN], summary="Detalle de kit")
def obtener_kit(id_kit: int, db: Session = Depends(get_db), _user=Depends(get_current_user)):
    return {"success": True, "message": "Kit obtenido", "data": service.obtener_kit(db, id_kit)}


@router.put("/kits/{id_kit}", tags=[TAG_ASIGN],
            summary="Actualizar kit [1/2 global; 6 si MUNICIPAL propio]")
def actualizar_kit(id_kit: int, body: KitUpdate, db: Session = Depends(get_db), _user=Depends(get_current_user)):
    return {"success": True, "message": "Kit actualizado",
            "data": service.actualizar_kit(db, id_kit, body.model_dump(exclude_unset=True), user=_user)}


@router.delete("/kits/{id_kit}", tags=[TAG_ASIGN],
               summary="Borrado lógico de kit [1/2 global; 6 si MUNICIPAL propio]")
def desactivar_kit(id_kit: int, db: Session = Depends(get_db), _user=Depends(get_current_user)):
    return {"success": True, "message": "Kit desactivado",
            "data": service.desactivar_kit(db, id_kit, user=_user)}


@router.get("/kits/{id_kit}/aplicable-municipios", tags=[TAG_ASIGN],
            summary="Municipios donde aplica el kit (expande ZONA si aplica)")
def applicable_municipios(id_kit: int, db: Session = Depends(get_db), _user=Depends(get_current_user)):
    return {"success": True, "message": "Municipios aplicables",
            "data": service.listar_municipios_donde_aplica_kit(db, id_kit)}


@router.post("/kits/{id_kit}/calcular-familia/{id_familia}", tags=[TAG_ASIGN],
             summary="Cantidad sugerida del kit para una familia (integrantes empadronados)")
def calcular_kit_familia(id_kit: int, id_familia: int, db: Session = Depends(get_db),
                         _user=Depends(get_current_user)):
    return {"success": True, "message": "Cálculo por familia",
            "data": service.calcular_necesidad_kit_familia(db, id_familia, id_kit)}


# ---- MOTOR UNICO v2.85: calcular necesidades desde kits x empadronamiento ----

@router.post("/kits/calcular-necesidades", tags=[TAG_ASIGN],
             summary="Etapa 1: calcular necesidades desde kit x empadronamiento (RIDA -> localidad -> perfil vulnerable)")
def calcular_necesidades(body: CalcularNecesidadesRequest,
                          db: Session = Depends(get_db), _user=Depends(get_current_user)):
    """NO asigna stock ni genera plan. Devuelve el requerimiento calculado.
    Si `persistir_en_necesidad=true` materializa en rida.necesidad
    (fuente='motor'). No pisa filas 'manual' salvo `forzar_manual=true`."""
    data = service.calcular_necesidades_desde_kits(db, body.model_dump(exclude_unset=True), _user)
    return {"success": True, "message": "Necesidades calculadas", "data": data}


# ---- Zonas geograficas (catálogo A3) ----

@router.get("/zonas-geograficas", tags=[TAG_ASIGN],
            summary="Catálogo de zonas geográficas (COMPLETO)")
def listar_zonas(solo_activos: bool = Query(False),
                  db: Session = Depends(get_db), _user=Depends(get_current_user)):
    """Catálogo pequeño: sin paginar (skill listados)."""
    data = service.listar_zonas_geograficas(db, solo_activos=solo_activos)
    return {"success": True, "message": "Zonas listadas", "data": data, "total": len(data)}


@router.get("/zonas-geograficas/{id_zona}/municipios", tags=[TAG_ASIGN],
            summary="Municipios asociados a una zona")
def municipios_zona(id_zona: int, db: Session = Depends(get_db), _user=Depends(get_current_user)):
    data = service.listar_municipios_de_zona(db, id_zona)
    return {"success": True, "message": "Municipios de la zona", "data": data, "total": len(data)}


@router.post("/zonas-geograficas", tags=[TAG_ASIGN], status_code=201,
             dependencies=[Depends(require_rol(*ROLES_CONFIG))],
             summary="Crear zona geográfica [1/2]")
def crear_zona(body: ZonaGeograficaCreate, db: Session = Depends(get_db), _user=Depends(get_current_user)):
    return {"success": True, "message": "Zona creada",
            "data": service.crear_zona_geografica(db, body.model_dump())}


@router.put("/zonas-geograficas/{id_zona}", tags=[TAG_ASIGN],
            dependencies=[Depends(require_rol(*ROLES_CONFIG))],
            summary="Actualizar zona [1/2]")
def actualizar_zona(id_zona: int, body: ZonaGeograficaUpdate,
                     db: Session = Depends(get_db), _user=Depends(get_current_user)):
    return {"success": True, "message": "Zona actualizada",
            "data": service.actualizar_zona_geografica(db, id_zona, body.model_dump(exclude_unset=True))}


@router.delete("/zonas-geograficas/{id_zona}", tags=[TAG_ASIGN],
               dependencies=[Depends(require_rol(*ROLES_CONFIG))],
               summary="Borrado lógico de zona [1/2]")
def desactivar_zona(id_zona: int, db: Session = Depends(get_db), _user=Depends(get_current_user)):
    return {"success": True, "message": "Zona desactivada",
            "data": service.desactivar_zona_geografica(db, id_zona)}


@router.post("/zonas-geograficas/{id_zona}/municipios", tags=[TAG_ASIGN],
             dependencies=[Depends(require_rol(*ROLES_CONFIG))],
             summary="Asociar municipios a la zona [1/2]")
def asociar_municipios(id_zona: int, body: dict, db: Session = Depends(get_db),
                        _user=Depends(get_current_user)):
    ids = body.get("id_municipios") or []
    return {"success": True, "message": "Municipios asociados",
            "data": service.asociar_municipios_zona(db, id_zona, ids)}


@router.delete("/zonas-geograficas/{id_zona}/municipios/{id_municipio}", tags=[TAG_ASIGN],
               dependencies=[Depends(require_rol(*ROLES_CONFIG))],
               summary="Desasociar municipio de la zona [1/2]")
def desasociar_municipio(id_zona: int, id_municipio: int, db: Session = Depends(get_db),
                          _user=Depends(get_current_user)):
    return {"success": True, "message": "Municipio desasociado",
            "data": service.desasociar_municipio_zona(db, id_zona, id_municipio)}


# ---- REPORTES 1 y 2 ----

@router.get("/reportes/que-se-necesita/{id_evento_rida}", tags=[TAG_ASIGN],
            summary="Reporte 1: ¿Qué se necesita? (kit x empadronamiento, sin stock)")
def reporte_que_se_necesita(
    id_evento_rida: int,
    municipio: int | None = Query(None, description="Override municipio (default: el del evento)"),
    id_edan_localidad: int | None = Query(None, description="Filtrar a una localidad"),
    id_categoria_ayuda: int | None = Query(None),
    prioridad: int | None = Query(None, ge=1, le=3),
    con_desglose_personas: bool = Query(False, description="Opt-in: desglose por integrante"),
    incluir_familias: bool = Query(True),
    limit_familias: int = Query(20, ge=1, le=500),
    limit_articulos: int = Query(50, ge=1, le=500),
    todos: bool = Query(False, description="Sin paginar sub-listados"),
    db: Session = Depends(get_db), _user=Depends(get_current_user)):
    """Reporte de requerimientos del RIDA sin mirar stock. Salida por_rida ->
    por_localidad -> {por_articulo, por_perfil_vulnerable, por_prioridad}.
    Los perfiles vulnerables siempre vienen (Ley 602 art.5.7) con resaltar=true
    si tienen afectados."""
    filtros = {k: v for k, v in {
        "municipio": municipio, "id_edan_localidad": id_edan_localidad,
        "id_categoria_ayuda": id_categoria_ayuda, "prioridad": prioridad,
        "con_desglose_personas": con_desglose_personas,
        "incluir_familias": incluir_familias, "limit_familias": limit_familias,
        "limit_articulos": limit_articulos, "todos": todos,
    }.items() if v is not None}
    data = service.reporte_que_se_necesita(db, id_evento_rida, filtros, _user)
    return {"success": True, "message": "Reporte necesidades", "data": data}


@router.get("/reportes/que-puedo-entregar/{id_evento_rida}", tags=[TAG_ASIGN],
            summary="Reporte 2: ¿Qué puedo entregar ya? (necesidad x stock municipal->depto->nacional)")
def reporte_que_puedo_entregar(
    id_evento_rida: int,
    municipio: int | None = Query(None, description="Override municipio (default: el del evento)"),
    departamento: int | None = Query(None, description="Override departamento"),
    id_edan_localidad: int | None = Query(None),
    id_categoria_ayuda: int | None = Query(None),
    prioridad: int | None = Query(None, ge=1, le=3),
    nivel_almacen: str | None = Query(None, description="Solo stock de este nivel: MUNICIPAL | DEPARTAMENTAL | NACIONAL"),
    con_desglose_personas: bool = Query(False),
    incluir_familias: bool = Query(True),
    limit_familias: int = Query(20, ge=1, le=500),
    limit_articulos: int = Query(50, ge=1, le=500),
    todos: bool = Query(False),
    db: Session = Depends(get_db), _user=Depends(get_current_user)):
    """Reporte con comparacion necesidad vs stock. Resalta el municipio del
    evento: almacenes_propios, disponible_municipal, disponible_departamental,
    disponible_nacional, brecha_por_nivel. Reutiliza plan_vigente si existe
    (no reserva: el stock no se bloquea)."""
    filtros = {k: v for k, v in {
        "municipio": municipio, "departamento": departamento,
        "id_edan_localidad": id_edan_localidad,
        "id_categoria_ayuda": id_categoria_ayuda, "prioridad": prioridad,
        "nivel_almacen": nivel_almacen, "con_desglose_personas": con_desglose_personas,
        "incluir_familias": incluir_familias, "limit_familias": limit_familias,
        "limit_articulos": limit_articulos, "todos": todos,
    }.items() if v is not None}
    data = service.reporte_que_puedo_entregar(db, id_evento_rida, filtros, _user)
    return {"success": True, "message": "Reporte entrega", "data": data}


@router.get("/reportes/rida/{id_evento_rida}/localidades", tags=[TAG_ASIGN],
            summary="Listado dinámico de localidades del RIDA (drill-down)")
def reporte_localidades(
    id_evento_rida: int,
    limit: int = Query(50, ge=1, le=500, description="Cantidad (por faltante DESC)"),
    skip: int = Query(0, ge=0),
    todos: bool = Query(False),
    municipio: int | None = Query(None),
    prioridad: int | None = Query(None, ge=1, le=3),
    con_resumen_articulos: bool = Query(False),
    db: Session = Depends(get_db), _user=Depends(get_current_user)):
    """Disgregación paginable por localidad. Orden por faltante DESC,
    prioridad_maxima ASC."""
    data, total = service.reporte_localidades_paginadas(
        db, id_evento_rida, limit=limit, skip=skip, todos=todos,
        municipio=municipio, prioridad=prioridad,
        con_resumen_articulos=con_resumen_articulos, user=_user)
    return {"success": True, "message": "Localidades del RIDA",
            "data": data, "total": total}


# ---- Parámetros de vulnerabilidad (catálogo Ley 602 art.5.7) ----

@router.get("/parametros-prioridad", tags=[TAG_ASIGN],
            summary="Catálogo de parámetros de vulnerabilidad (COMPLETO)")
def listar_parametros(solo_activos: bool = Query(False),
                      db: Session = Depends(get_db), _user=Depends(get_current_user)):
    """Catálogo pequeño. Devuelve completo (sin limit/skip/todos) para poblar UI."""
    data = service.listar_parametros_prioridad(db, solo_activos=solo_activos)
    return {"success": True, "message": "Parámetros listados", "data": data, "total": len(data)}


@router.post("/parametros-prioridad", tags=[TAG_ASIGN], status_code=201,
             dependencies=[Depends(require_rol(*ROLES_CONFIG))],
             summary="Crear/actualizar parámetro [roles 1/2] (upsert por clave)")
def crear_parametro(body: dict, db: Session = Depends(get_db), _user=Depends(get_current_user)):
    if not body.get("clave"):
        raise HTTPException(status_code=422, detail="clave requerida")
    return {"success": True, "message": "Parámetro guardado",
            "data": service.crear_parametro_prioridad(db, body)}


@router.put("/parametros-prioridad/{id_parametro}", tags=[TAG_ASIGN],
            dependencies=[Depends(require_rol(*ROLES_CONFIG))],
            summary="Actualizar parámetro [roles 1/2]")
def actualizar_parametro(id_parametro: int, body: dict, db: Session = Depends(get_db),
                         _user=Depends(get_current_user)):
    return {"success": True, "message": "Parámetro actualizado",
            "data": service.actualizar_parametro_prioridad(db, id_parametro, body)}


@router.delete("/parametros-prioridad/{id_parametro}", tags=[TAG_ASIGN],
               dependencies=[Depends(require_rol(*ROLES_CONFIG))],
               summary="Borrado lógico de parámetro [roles 1/2]")
def desactivar_parametro(id_parametro: int, db: Session = Depends(get_db),
                         _user=Depends(get_current_user)):
    return {"success": True, "message": "Parámetro desactivado",
            "data": service.desactivar_parametro_prioridad(db, id_parametro)}


# ---- Motor de asignación por necesidad ----

@router.post("/expedientes/{id_solicitud}/asignacion/preview", tags=[TAG_ASIGN],
             summary="Preview asignación por necesidades (sin persistir, sin reservar stock)")
def preview_asignacion(id_solicitud: int, body: AsignacionRequest | None = None,
                       db: Session = Depends(get_db), _user=Depends(get_current_user)):
    filtros = body.model_dump(exclude_unset=True) if body else {}
    return {"success": True, "message": "Asignación previsualizada",
            "data": service.preview_asignacion_necesidades(db, id_solicitud, filtros, _user)}


@router.post("/expedientes/{id_solicitud}/asignacion/confirmar", tags=[TAG_ASIGN],
             summary="Confirmar asignación (persiste plan trazable, sin reservar stock)")
def confirmar_asignacion(id_solicitud: int, body: AsignacionRequest | None = None,
                         db: Session = Depends(get_db), _user=Depends(get_current_user)):
    filtros = body.model_dump(exclude_unset=True) if body else {}
    return {"success": True, "message": "Asignación confirmada",
            "data": service.confirmar_asignacion_necesidades(db, id_solicitud, filtros, _user)}


@router.get("/expedientes/{id_solicitud}/asignacion/planes", tags=[TAG_ASIGN],
            summary="Listar planes del expediente (los más recientes primero)")
def listar_planes(
    id_solicitud: int,
    limit: int = Query(50, ge=1, le=500, description="Cantidad (más recientes primero)"),
    skip: int = Query(0, ge=0, description="Saltar registros"),
    todos: bool = Query(False, description="Sin paginar"),
    modo: str | None = Query(None, description="preview | confirmado"),
    estado: str | None = Query(None, description="vigente | reemplazado | anulado"),
    fecha_desde=None, fecha_hasta=None,
    db: Session = Depends(get_db), _user=Depends(get_current_user)):
    service.validar_scope(db, _user, id_solicitud)
    data, total = service.listar_planes_asignacion(
        db, id_solicitud, limit=limit, skip=skip, todos=todos,
        modo=modo, estado=estado, fecha_desde=fecha_desde, fecha_hasta=fecha_hasta)
    return {"success": True, "message": "Planes listados", "data": data, "total": total}


@router.get("/asignacion/planes/{id_plan}", tags=[TAG_ASIGN],
            summary="Detalle del plan (trazabilidad + apoyos)")
def obtener_plan(id_plan: str, db: Session = Depends(get_db), _user=Depends(get_current_user)):
    return {"success": True, "message": "Plan obtenido", "data": service.obtener_plan_asignacion(db, id_plan)}


@router.delete("/asignacion/planes/{id_plan}", tags=[TAG_ASIGN],
               summary="Anular plan de asignación")
def anular_plan(id_plan: str, db: Session = Depends(get_db), _user=Depends(get_current_user)):
    return {"success": True, "message": "Plan anulado", "data": service.anular_plan_asignacion(db, id_plan, _user)}


@router.get("/asignacion/planes/{id_plan}/consolidado", tags=[TAG_ASIGN],
            summary="Plan: consolidado por artículo + almacén + nivel (para PECOSA/picking)")
def plan_consolidado_ep(id_plan: str, db: Session = Depends(get_db), _user=Depends(get_current_user)):
    data = service.plan_consolidado(db, id_plan)
    return {"success": True, "message": "Consolidado", "data": data, "total": len(data)}


@router.get("/asignacion/planes/{id_plan}/localidades", tags=[TAG_ASIGN],
            summary="Plan: disgregación por localidad (para entregas por localidad)")
def plan_localidades(id_plan: str, db: Session = Depends(get_db), _user=Depends(get_current_user)):
    data = service.plan_por_localidad(db, id_plan)
    return {"success": True, "message": "Por localidad", "data": data, "total": len(data)}


@router.get("/asignacion/planes/{id_plan}/faltantes", tags=[TAG_ASIGN],
            summary="Plan: líneas con faltante (prioridad + vulnerabilidad)")
def plan_faltantes(id_plan: str, db: Session = Depends(get_db), _user=Depends(get_current_user)):
    data = service.plan_faltantes(db, id_plan)
    return {"success": True, "message": "Faltantes", "data": data, "total": len(data)}


@router.get("/asignacion/solicitudes-apoyo", tags=[TAG_ASIGN],
            summary="Solicitudes de apoyo por escalamiento (más recientes primero)")
def listar_apoyos(
    limit: int = Query(50, ge=1, le=500, description="Cantidad (más recientes primero)"),
    skip: int = Query(0, ge=0),
    todos: bool = Query(False, description="Sin paginar"),
    id_plan: str | None = Query(None),
    id_evento_rida: int | None = Query(None),
    id_solicitud: int | None = Query(None),
    estado: str | None = Query(None, description="PENDIENTE|ENVIADA|ATENDIDA|RECHAZADA|CANCELADA"),
    nivel_destino: str | None = Query(None, description="DEPARTAMENTAL|NACIONAL|OTRA_INSTANCIA"),
    nivel_origen: str | None = Query(None, description="MUNICIPAL|DEPARTAMENTAL|NACIONAL"),
    fecha_desde=None, fecha_hasta=None,
    db: Session = Depends(get_db), _user=Depends(get_current_user)):
    data, total = service.listar_solicitudes_apoyo(
        db, limit=limit, skip=skip, todos=todos, id_plan=id_plan,
        id_evento_rida=id_evento_rida, id_solicitud=id_solicitud, estado=estado,
        nivel_destino=nivel_destino, nivel_origen=nivel_origen,
        fecha_desde=fecha_desde, fecha_hasta=fecha_hasta)
    return {"success": True, "message": "Solicitudes de apoyo listadas", "data": data, "total": total}


@router.put("/asignacion/solicitudes-apoyo/{id_solicitud_apoyo}", tags=[TAG_ASIGN],
            summary="Cambiar estado de solicitud de apoyo")
def actualizar_apoyo(id_solicitud_apoyo: int, body: dict, db: Session = Depends(get_db),
                     _user=Depends(get_current_user)):
    estado = body.get("estado")
    if not estado:
        raise HTTPException(status_code=422, detail="estado requerido")
    return {"success": True, "message": "Solicitud de apoyo actualizada",
            "data": service.actualizar_solicitud_apoyo(db, id_solicitud_apoyo, estado, _user)}


@router.post("/expedientes/{id_solicitud}/plan-abastecimiento", tags=[TAG_ASIGN],
             summary="Cálculo completo de abastecimiento del RIDA (logística + por localidad)")
def plan_abastecimiento(id_solicitud: int, body: AsignacionRequest | None = None,
                        db: Session = Depends(get_db), _user=Depends(get_current_user)):
    filtros = body.model_dump(exclude_unset=True) if body else {}
    return {"success": True, "message": "Plan de abastecimiento",
            "data": service.plan_abastecimiento_rida(db, id_solicitud, filtros, _user)}


# ---------------------------------------------------------------------------
#  MOTOR ANTIGUO (POBLACIÓN×KIT) — DEPRECATED, no alimenta flujo operativo.
# ---------------------------------------------------------------------------


@router.post("/expedientes/{id_solicitud}/autorizar", tags=[TAG_AYUDA],
             response_model=DataItemResponse[AprobacionesAyudaResponse],
             summary="Paso 6: autorizar (aprueba 'autorizacion')")
def autorizar(id_solicitud: int, body: TransicionAyudaRequest | None = None,
              db: Session = Depends(get_db), _user=Depends(get_current_user)):
    data = service.autorizar_ayuda(db, id_solicitud, _user["id_usuario"], _user)
    return DataItemResponse(message="Expediente autorizado", data=data)


@router.post("/expedientes/{id_solicitud}/rechazar", tags=[TAG_AYUDA],
             summary="Rechazar expediente (ENVIADA/EN_APROBACION → RECHAZADA)",
             description="Terminal: congela las filas del motor y la etapa pasa a "
                         "RECHAZADA (badge RECHAZADA derivado).")
def rechazar(id_solicitud: int, body: TransicionAyudaRequest | None = None,
             db: Session = Depends(get_db), _user=Depends(get_current_user)):
    obs = body.observaciones if body else None
    data = motor_service.rechazar_solicitud(db, id_solicitud, "AYUDA_HUMANITARIA", obs or "", _user)
    return {"success": True, "message": "Expediente rechazado", "data": data}


@router.post("/expedientes/{id_solicitud}/orden-despacho", tags=[TAG_AYUDA], status_code=201,
             summary="Paso 7: generar orden de despacho (rida.entrega) + aprobar 'almacen'",
             description="Crea una fila en `rida.entrega` (tipo AYUDA_HUMANITARIA) con "
                         "`nro_orden` OD-<año>-<NNNN> y `estado_despacho=GENERADA`; la "
                         "`serie` (artículos) va a `rida.entrega_detalle`. Aprueba "
                         "'almacen'. 409 si ya existe una orden.")
def generar_orden(id_solicitud: int, body: OrdenDespachoCreate | None = None,
                  db: Session = Depends(get_db), _user=Depends(get_current_user)):
    from .schemas import OrdenDespachoCreate as _ODC
    data = service.generar_orden_despacho(db, id_solicitud, _user["id_usuario"],
                                          body or _ODC(), _user)
    return {"success": True, "message": "Orden de despacho generada", "data": data}


@router.get("/expedientes/{id_solicitud}/orden-despacho", tags=[TAG_AYUDA],
            summary="Paso 7: leer la orden de despacho (+ detalle de artículos)")
def get_orden(id_solicitud: int, db: Session = Depends(get_db),
              _user=Depends(get_current_user)):
    data = service.get_orden_despacho(db, id_solicitud)
    if not data:
        from fastapi import HTTPException
        raise HTTPException(status_code=404, detail="El expediente no tiene orden de despacho")
    return {"success": True, "message": "Orden obtenida", "data": data}


@router.post("/expedientes/{id_solicitud}/preparar", tags=[TAG_AYUDA],
             summary="Paso 7: preparar (estado_despacho → EN_PREPARACION/PREPARADA)")
def preparar(id_solicitud: int, body: PrepararRequest | None = None,
             db: Session = Depends(get_db), _user=Depends(get_current_user)):
    from .schemas import PrepararRequest as _PR
    data = service.preparar_orden(db, id_solicitud, body or _PR(), _user)
    return {"success": True, "message": "Orden actualizada", "data": data}


@router.post("/expedientes/{id_solicitud}/despachar", tags=[TAG_AYUDA],
             summary="Paso 7: despachar (estado_despacho=DESPACHADA + aprueba 'despacho')")
def despachar(id_solicitud: int, body: DespacharRequest | None = None,
              db: Session = Depends(get_db), _user=Depends(get_current_user)):
    from .schemas import DespacharRequest as _DR
    data = service.despachar_orden(db, id_solicitud, _user["id_usuario"],
                                   body or _DR(), _user)
    return DataItemResponse(message="Despacho registrado", data=data)


@router.post("/expedientes/{id_solicitud}/acta-recepcion", tags=[TAG_AYUDA],
             summary="Paso 8: registrar acta de recepción + aprobar 'entrega'",
             description="Guarda `firmas` (JSONB), `id_documento` (PDF del acta en el "
                         "repositorio) y `observaciones_acta` en la fila de la orden. "
                         "Aprueba 'entrega'.")
def registrar_acta(id_solicitud: int, body: ActaRecepcionCreate | None = None,
                   db: Session = Depends(get_db), _user=Depends(get_current_user)):
    from .schemas import ActaRecepcionCreate as _ARC
    data = service.registrar_acta(db, id_solicitud, _user["id_usuario"],
                                  body or _ARC(), _user)
    return DataItemResponse(message="Acta de recepción registrada", data=data)


@router.post("/expedientes/{id_solicitud}/cerrar", tags=[TAG_AYUDA],
             response_model=DataItemResponse[AprobacionesAyudaResponse],
             summary="Paso 9: cerrar (aprueba 'cierre' → solicitud CERRADA)")
def cerrar(id_solicitud: int, body: TransicionAyudaRequest | None = None,
           db: Session = Depends(get_db), _user=Depends(get_current_user)):
    obs = body.observaciones if body else None
    data = service.cerrar_ayuda(db, id_solicitud, _user["id_usuario"], _user, obs)
    return DataItemResponse(message="Expediente cerrado", data=data)
