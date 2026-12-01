from fastapi import APIRouter, Depends, Query
from sqlalchemy.orm import Session

from ...database import get_db
from ...dependencies import get_current_user
from ...response import DataListResponse, DataItemResponse, SuccessResponse
from . import schemas, service

router = APIRouter(prefix="/rida/procesos", tags=["RIDA > Procesos (bandeja)"])

TAG_PROCESOS = "RIDA > Procesos (bandeja)"

@router.get("", response_model=DataListResponse[schemas.ProcesoBandejaResponse],
            summary="Bandeja unificada de procesos RIDA",
            description="Lista procesos de los 3 motores RIDA con estado derivado del workflow. "
                        "Filtros: motor, estado derivado, id_modalidad, id_evento_rida, municipio, departamento, etapa, q. "
                        "Paginacion: skip/limit, todos=true.")
def listar_procesos(
    motor: str | None = Query(None, description="RESPUESTA_INMEDIATA, AYUDA_HUMANITARIA o REHABILITACION_INSUMOS"),
    estado: str | None = Query(None, description="Estado derivado, ej. EVALUACION, OBSERVADA, CERRADA"),
    vista: str | None = Query(
        "todas",
        description="Vista de trabajo: todas, pendientes, bloqueados, por_iniciar, seguimiento, historial",
    ),
    id_modalidad: int | None = Query(None),
    id_evento_rida: int | None = Query(None),
    id_municipio: int | None = Query(None),
    id_departamento: int | None = Query(None),
    etapa: str | None = Query(None),
    q: str | None = Query(None),
    skip: int = Query(0, ge=0),
    limit: int = Query(20, ge=1, le=200),
    todos: bool = Query(False),
    db: Session = Depends(get_db),
    _user=Depends(get_current_user),
):
    filtros = {k: v for k, v in {
        "motor": motor, "estado": estado, "vista": vista, "id_modalidad": id_modalidad,
        "id_evento_rida": id_evento_rida, "id_municipio": id_municipio,
        "id_departamento": id_departamento, "etapa": etapa, "q": q,
    }.items() if v is not None}
    user_scope = service._scope_usuario(_user)
    data, total = service.listar_procesos(db, filtros, skip, limit, todos, user_scope, False, _user)
    return DataListResponse(message="Procesos listados correctamente", data=data, total=total)


@router.get("/mis-pendientes", response_model=DataListResponse[schemas.ProcesoBandejaResponse],
            summary="Mis pendientes reales por rol",
            description=(
                "Devuelve solo expedientes que requieren atención para el rol del usuario: "
                "`ACCIONABLE`, `BLOQUEADO` u `OBSERVADO`. No incluye `POR_INICIAR` ni seguimiento."
            ))
def mis_pendientes(
    motor: str | None = Query(None),
    skip: int = Query(0, ge=0),
    limit: int = Query(20, ge=1, le=200),
    todos: bool = Query(False),
    db: Session = Depends(get_db),
    _user=Depends(get_current_user),
):
    filtros = {"motor": motor, "vista": "pendientes"} if motor else {"vista": "pendientes"}
    user_scope = service._scope_usuario(_user)
    data, total = service.listar_procesos(db, filtros, skip, limit, todos, user_scope, True, _user)
    return DataListResponse(message="Pendientes listados correctamente", data=data, total=total)


@router.get("/panel",
            summary="Panel operativo de la bandeja RIDA",
            description=(
                "Tablero por evento con totales de pendientes, bloqueados, observados, "
                "por iniciar, seguimiento e historial. Compatible con AH, UMEE y Rehabilitación e Insumos."
            ))
def panel_procesos(
    motor: str | None = Query(None, description="Filtrar por motor/modalidad"),
    id_evento_rida: int | None = Query(None),
    id_modalidad: int | None = Query(None),
    id_municipio: int | None = Query(None),
    id_departamento: int | None = Query(None),
    etapa: str | None = Query(None),
    q: str | None = Query(None),
    db: Session = Depends(get_db),
    _user=Depends(get_current_user),
):
    filtros = {k: v for k, v in {
        "motor": motor, "id_evento_rida": id_evento_rida, "id_modalidad": id_modalidad,
        "id_municipio": id_municipio, "id_departamento": id_departamento, "etapa": etapa, "q": q,
    }.items() if v is not None}
    data = service.panel_procesos(db, _user, filtros)
    return SuccessResponse(message="Panel de procesos generado", data=data)


@router.get("/{id_solicitud}", response_model=DataItemResponse[schemas.ProcesoBandejaResponse],
            summary="Detalle de proceso")
def obtener_proceso(id_solicitud: int, db: Session = Depends(get_db), _user=Depends(get_current_user)):
    data = service.obtener_proceso(db, id_solicitud, _user)
    if not data:
        from fastapi import HTTPException
        raise HTTPException(status_code=404, detail="Proceso no encontrado")
    return DataItemResponse(message="Proceso obtenido correctamente", data=data)


@router.post("/{id_solicitud}/iniciar",
             response_model=DataItemResponse[dict],
             summary="Iniciar motor RIDA desde la bandeja",
             description="Deriva el motor por modalidad y arranca el workflow. Para UMEE en BORRADOR usa el envío con checklist.")
def iniciar_proceso(id_solicitud: int, db: Session = Depends(get_db), _user=Depends(get_current_user)):
    from fastapi import HTTPException
    from ...motor_aprobacion import service as ms
    from ..solicitudes.service import obtener_solicitud, validar_scope_solicitud
    sol = obtener_solicitud(db, id_solicitud)
    if not sol:
        raise HTTPException(status_code=404, detail="Solicitud no encontrada")
    validar_scope_solicitud(db, _user, id_solicitud)
    motor = ms.motor_code_por_modalidad(sol["id_modalidad"])
    if not motor:
        raise HTTPException(status_code=409, detail="Esta modalidad no tiene motor operativo habilitado")
    rol = _user.get("id_rol")
    roles_iniciar = [1, 2, 5, 6, 7, 8, 9] if motor == "RESPUESTA_INMEDIATA" else [1, 2, 6, 7, 9]
    if rol not in roles_iniciar:
        raise HTTPException(status_code=403, detail="Rol no autorizado para iniciar este motor")
    if motor == "RESPUESTA_INMEDIATA" and sol.get("etapa") == "BORRADOR":
        from ..umee import service as umee_service
        data = umee_service.enviar_expediente(db, id_solicitud, _user.get("id_usuario"), _user)
        return DataItemResponse(message="Motor de respuesta inmediata iniciado desde UMEE", data=data)
    data = ms.iniciar_motor(db, id_solicitud, motor, _user)
    return DataItemResponse(message="Motor iniciado correctamente", data=data)

@router.get("/{id_solicitud}/seguimiento", response_model=DataItemResponse[schemas.ProcesoSeguimientoResponse],
            summary="Seguimiento tipo DHL/FedEx del proceso")
def seguimiento(id_solicitud: int, db: Session = Depends(get_db), _user=Depends(get_current_user)):
    from ..solicitudes.service import validar_scope_solicitud
    validar_scope_solicitud(db, _user, id_solicitud)
    data = service.obtener_seguimiento(db, id_solicitud, _user)
    if not data:
        from fastapi import HTTPException
        raise HTTPException(status_code=404, detail="Proceso no encontrado")
    return DataItemResponse(message="Seguimiento obtenido correctamente", data=data)
