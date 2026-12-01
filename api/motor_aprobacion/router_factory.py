from fastapi import APIRouter, Depends, HTTPException, Path
from sqlalchemy.orm import Session

from ..database import get_db
from ..dependencies import get_current_user
from ..auth.permisos import module_permiso
from ..response import SuccessResponse, DataItemResponse
from . import service
from .schemas import WorkflowAprobacionResponse, AprobacionWorkflowRequest


def crear_router(motor_code: str, prefix: str, tag: str) -> APIRouter:
    router = APIRouter(prefix=prefix, dependencies=[Depends(module_permiso("RIDA"))])

    @router.post("/expedientes/{id_solicitud}/iniciar", tags=[tag], response_model=DataItemResponse[WorkflowAprobacionResponse])
    def iniciar(id_solicitud: int, db: Session = Depends(get_db), _user=Depends(get_current_user)):
        data = service.iniciar_motor(db, id_solicitud, motor_code, _user)
        return SuccessResponse(message="Motor iniciado", data=data)

    @router.get("/expedientes/{id_solicitud}/aprobacion", tags=[tag], response_model=DataItemResponse[WorkflowAprobacionResponse])
    def obtener(id_solicitud: int, db: Session = Depends(get_db), _user=Depends(get_current_user)):
        data = service.obtener_aprobacion(db, id_solicitud, motor_code, _user)
        return SuccessResponse(message="Aprobacion obtenida", data=data)

    @router.put("/expedientes/{id_solicitud}/aprobacion/{nivel}", tags=[tag], response_model=DataItemResponse[WorkflowAprobacionResponse])
    def set_nivel(id_solicitud: int, nivel: str, body: AprobacionWorkflowRequest,
                   db: Session = Depends(get_db), _user=Depends(get_current_user)):
        if body.aprobado:
            data = service.aprobar_nivel(db, id_solicitud, motor_code, nivel, _user, body.observacion)
        else:
            if not body.observacion or len(body.observacion.strip()) < service.OBS_MIN:
                raise HTTPException(status_code=422, detail=f"observacion debe tener al menos {service.OBS_MIN} caracteres")
            data = service.devolver_nivel(db, id_solicitud, motor_code, nivel, body.observacion, _user)
        return SuccessResponse(message="Accion registrada", data=data)

    @router.post("/expedientes/{id_solicitud}/rechazar", tags=[tag])
    def rechazar(id_solicitud: int, body: AprobacionWorkflowRequest, db: Session = Depends(get_db), _user=Depends(get_current_user)):
        data = service.rechazar_solicitud(db, id_solicitud, motor_code, body.observacion or "", _user)
        return SuccessResponse(message="Solicitud rechazada", data=data)

    return router