from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from ..database import get_db
from ..dependencies import get_current_user
from ..auth.permisos import module_permiso
from ..response import DataItemResponse, SuccessResponse
from ..motor_aprobacion.router_factory import crear_router
from . import schemas, service

MOTOR_TAG = "RIDA > Rehabilitacion e insumos (motor)"
TAG = "RIDA > Rehabilitacion e insumos (operacion)"
PREFIX = "/rida/rehabilitacion-insumos"

motor_router = crear_router("REHABILITACION_INSUMOS", PREFIX, MOTOR_TAG)

router = APIRouter(dependencies=[Depends(module_permiso("RIDA"))])
router.include_router(motor_router)


@router.get(
    f"{PREFIX}/expedientes/{{id_solicitud}}/operacion",
    tags=[TAG],
    response_model=DataItemResponse[dict],
    summary="Expediente operativo de rehabilitación e insumos",
)
def expediente_operacion(id_solicitud: int, db: Session = Depends(get_db), user=Depends(get_current_user)):
    data = service.obtener_expediente(db, id_solicitud, user)
    return SuccessResponse(message="Expediente operativo obtenido", data=data)


@router.post(
    f"{PREFIX}/expedientes/{{id_solicitud}}/pecosa",
    tags=[TAG],
    status_code=201,
    response_model=DataItemResponse[dict],
    summary="Crear PECOSA de rehabilitación",
)
def crear_pecosa(id_solicitud: int, body: schemas.RehabPecosaCreate, db: Session = Depends(get_db), user=Depends(get_current_user)):
    data = service.crear_pecosa_rehab(db, id_solicitud, body, user)
    return SuccessResponse(message="PECOSA de rehabilitación creada", data=data)


@router.post(
    f"{PREFIX}/expedientes/{{id_solicitud}}/maquinaria",
    tags=[TAG],
    status_code=201,
    response_model=DataItemResponse[dict],
    summary="Registrar control simple de maquinaria",
)
def maquinaria(id_solicitud: int, body: schemas.RehabMaquinariaCreate, db: Session = Depends(get_db), user=Depends(get_current_user)):
    data = service.registrar_maquinaria_rehab(db, id_solicitud, body, user)
    return SuccessResponse(message="Maquinaria registrada", data=data)


@router.post(
    f"{PREFIX}/expedientes/{{id_solicitud}}/entrega-municipio",
    tags=[TAG],
    status_code=201,
    response_model=DataItemResponse[dict],
    summary="Registrar entrega directa al municipio",
)
def entrega_municipio(id_solicitud: int, body: schemas.RehabEntregaMunicipioCreate, db: Session = Depends(get_db), user=Depends(get_current_user)):
    data = service.entregar_municipio_rehab(db, id_solicitud, body, user)
    return SuccessResponse(message="Entrega al municipio registrada", data=data)


@router.post(
    f"{PREFIX}/expedientes/{{id_solicitud}}/descargo",
    tags=[TAG],
    status_code=201,
    response_model=DataItemResponse[dict],
    summary="Registrar acta/descargo de rehabilitación",
)
def descargo(id_solicitud: int, body: schemas.RehabDescargoCreate, db: Session = Depends(get_db), user=Depends(get_current_user)):
    data = service.registrar_descargo_rehab(db, id_solicitud, body, user)
    return SuccessResponse(message="Descargo registrado", data=data)
