from sqlalchemy import text

from ...response import SuccessResponse  # noqa: F401


def _row(db, query, params=None):
    result = db.execute(text(query), params or {}).mappings().first()
    return dict(result) if result else None


def _rows(db, query, params=None):
    return [dict(r) for r in db.execute(text(query), params or {}).mappings().all()]


def listar_donantes(db, q=None, tipo_donante=None, activo=None, skip=0, limit=100, todos=False):
    conds = ["1=1"]
    params = {}
    if q:
        conds.append("LOWER(nombre) LIKE LOWER(:q)")
        params["q"] = f"%{q}%"
    if tipo_donante:
        conds.append("tipo_donante = :tipo_donante")
        params["tipo_donante"] = tipo_donante
    if activo is not None:
        conds.append("activo = :activo")
        params["activo"] = activo
    where = " AND ".join(conds)
    total = _row(db, f"SELECT COUNT(*) AS total FROM rida.proveedor WHERE {where}", params)["total"]
    page = "" if todos else " LIMIT :limit OFFSET :skip"
    qp = {**params, "limit": limit, "skip": skip} if not todos else params
    rows = _rows(db, f"""
        SELECT id_proveedor, nombre, tipo_donante, nit, rubro, representante, telefono, activo, NULL::timestamp AS fecha_creacion
        FROM rida.proveedor
        WHERE {where}
        ORDER BY nombre
        {page}
    """, qp)
    return rows, int(total)


def obtener_donante(db, id_proveedor):
    return _row(db, "SELECT id_proveedor, nombre, tipo_donante, nit, rubro, representante, telefono, activo, NULL::timestamp AS fecha_creacion FROM rida.proveedor WHERE id_proveedor = :id", {"id": id_proveedor})


def crear_donante(db, data, user):
    row = db.execute(text("""
        INSERT INTO rida.proveedor (nombre, tipo_donante, nit, rubro, representante, telefono, activo)
        VALUES (:nombre, :tipo_donante, :nit, :rubro, :representante, :telefono, :activo)
        RETURNING id_proveedor
    """), data).fetchone()
    db.commit()
    return obtener_donante(db, row[0])


def actualizar_donante(db, id_proveedor, data, user):
    sets = []
    params = {"id": id_proveedor}
    for k, v in data.items():
        if v is not None:
            sets.append(f"{k} = :{k}")
            params[k] = v
    if not sets:
        return obtener_donante(db, id_proveedor)
    db.execute(text(f"UPDATE rida.proveedor SET {', '.join(sets)} WHERE id_proveedor = :id"), params)
    db.commit()
    return obtener_donante(db, id_proveedor)


def eliminar_donante(db, id_proveedor):
    uso = _row(db, "SELECT COUNT(*) AS c FROM rida.apoyo_externo WHERE id_proveedor = :id", {"id": id_proveedor})
    if uso and uso["c"] > 0:
        raise ValueError("No se puede eliminar: el donante tiene apoyos externos asociados")
    db.execute(text("DELETE FROM rida.proveedor WHERE id_proveedor = :id"), {"id": id_proveedor})
    db.commit()
    return True
