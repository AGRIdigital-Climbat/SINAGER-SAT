from datetime import date
from fastapi import APIRouter, Depends, Query, HTTPException
from sqlalchemy.orm import Session

from ...database import get_db
from ...dependencies import get_current_user
from ...response import DataListResponse, DataItemResponse, SuccessResponse
from . import schemas, service

router = APIRouter(prefix="/rida/apoyos-externos", tags=["RIDA > Apoyos externos"])


@router.get("", response_model=DataListResponse[schemas.ApoyoExternoResponse],
            summary="Listar apoyos externos (instituciones/ONG)")
def listar_apoyos(
    id_proveedor: int | None = Query(None),
    id_evento_rida: int | None = Query(None),
    id_solicitud: int | None = Query(None),
    id_departamento: int | None = Query(None),
    id_municipio: int | None = Query(None),
    id_familia: int | None = Query(None),
    id_articulo: int | None = Query(None),
    desde: date | None = Query(None),
    hasta: date | None = Query(None),
    skip: int = Query(0, ge=0),
    limit: int = Query(100, ge=1, le=500),
    todos: bool = Query(False),
    db: Session = Depends(get_db),
    _user=Depends(get_current_user),
):
    f = {
        "id_proveedor": id_proveedor, "id_evento_rida": id_evento_rida, "id_solicitud": id_solicitud,
        "id_departamento": id_departamento, "id_municipio": id_municipio, "id_familia": id_familia,
        "id_articulo": id_articulo, "desde": desde, "hasta": hasta,
    }
    data, total = service.listar_apoyos(db, f, skip=skip, limit=limit, todos=todos)
    return DataListResponse(message="Apoyos externos listados correctamente", data=data, total=total)


@router.get("/{id_apoyo}", response_model=DataItemResponse[schemas.ApoyoExternoResponse],
            summary="Obtener apoyo externo")
def obtener_apoyo(id_apoyo: int, db: Session = Depends(get_db), _user=Depends(get_current_user)):
    data = service.obtener_apoyo(db, id_apoyo)
    if not data:
        raise HTTPException(status_code=404, detail="Apoyo externo no encontrado")
    return DataItemResponse(message="Apoyo externo obtenido correctamente", data=data)


@router.post("", response_model=DataItemResponse[schemas.ApoyoExternoResponse], status_code=201,
             summary="Registrar apoyo externo")
def crear_apoyo(body: schemas.ApoyoExternoCreate, db: Session = Depends(get_db), _user=Depends(get_current_user)):
    try:
        data = service.crear_apoyo(db, body.model_dump(), _user)
    except ValueError as e:
        raise HTTPException(status_code=422, detail=str(e))
    return DataItemResponse(message="Apoyo externo registrado correctamente", data=data)


@router.put("/{id_apoyo}", response_model=DataItemResponse[schemas.ApoyoExternoResponse],
            summary="Actualizar apoyo externo")
def actualizar_apoyo(id_apoyo: int, body: schemas.ApoyoExternoUpdate, db: Session = Depends(get_db), _user=Depends(get_current_user)):
    data = service.actualizar_apoyo(db, id_apoyo, body.model_dump(exclude_unset=True), _user)
    if not data:
        raise HTTPException(status_code=404, detail="Apoyo externo no encontrado")
    return DataItemResponse(message="Apoyo externo actualizado correctamente", data=data)


@router.delete("/{id_apoyo}", response_model=SuccessResponse,
               summary="Eliminar apoyo externo")
def eliminar_apoyo(id_apoyo: int, db: Session = Depends(get_db), _user=Depends(get_current_user)):
    service.eliminar_apoyo(db, id_apoyo)
    return SuccessResponse(message="Apoyo externo eliminado correctamente", data={"eliminado": True})
