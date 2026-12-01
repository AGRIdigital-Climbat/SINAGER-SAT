from fastapi import APIRouter, Depends, Query, HTTPException
from sqlalchemy.orm import Session

from ...database import get_db
from ...dependencies import get_current_user
from ...response import DataListResponse, DataItemResponse, SuccessResponse
from . import schemas, service

router = APIRouter(prefix="/rida/donantes", tags=["RIDA > Donantes"])


@router.get("", response_model=DataListResponse[schemas.DonanteResponse],
            summary="Listar donantes/instituciones/ONG")
def listar_donantes(
    q: str | None = Query(None),
    tipo_donante: str | None = Query(None),
    activo: bool | None = Query(None),
    skip: int = Query(0, ge=0),
    limit: int = Query(100, ge=1, le=500),
    todos: bool = Query(False),
    db: Session = Depends(get_db),
    _user=Depends(get_current_user),
):
    data, total = service.listar_donantes(db, q=q, tipo_donante=tipo_donante, activo=activo, skip=skip, limit=limit, todos=todos)
    return DataListResponse(message="Donantes listados correctamente", data=data, total=total)


@router.get("/{id_proveedor}", response_model=DataItemResponse[schemas.DonanteResponse],
            summary="Obtener donante")
def obtener_donante(id_proveedor: int, db: Session = Depends(get_db), _user=Depends(get_current_user)):
    data = service.obtener_donante(db, id_proveedor)
    if not data:
        raise HTTPException(status_code=404, detail="Donante no encontrado")
    return DataItemResponse(message="Donante obtenido correctamente", data=data)


@router.post("", response_model=DataItemResponse[schemas.DonanteResponse], status_code=201,
             summary="Crear donante")
def crear_donante(body: schemas.DonanteCreate, db: Session = Depends(get_db), _user=Depends(get_current_user)):
    data = service.crear_donante(db, body.model_dump(), _user)
    return DataItemResponse(message="Donante creado correctamente", data=data)


@router.put("/{id_proveedor}", response_model=DataItemResponse[schemas.DonanteResponse],
            summary="Actualizar donante")
def actualizar_donante(id_proveedor: int, body: schemas.DonanteUpdate, db: Session = Depends(get_db), _user=Depends(get_current_user)):
    data = service.actualizar_donante(db, id_proveedor, body.model_dump(exclude_unset=True), _user)
    if not data:
        raise HTTPException(status_code=404, detail="Donante no encontrado")
    return DataItemResponse(message="Donante actualizado correctamente", data=data)


@router.delete("/{id_proveedor}", response_model=SuccessResponse,
               summary="Eliminar donante")
def eliminar_donante(id_proveedor: int, db: Session = Depends(get_db), _user=Depends(get_current_user)):
    try:
        service.eliminar_donante(db, id_proveedor)
    except ValueError as e:
        raise HTTPException(status_code=409, detail=str(e))
    return SuccessResponse(message="Donante eliminado correctamente", data={"eliminado": True})
