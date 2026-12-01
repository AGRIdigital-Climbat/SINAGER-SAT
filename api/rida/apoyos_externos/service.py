from sqlalchemy import text

from ...motor_aprobacion import service as _ms  # noqa: F401


def _row(db, query, params=None):
    result = db.execute(text(query), params or {}).mappings().first()
    return dict(result) if result else None


def _rows(db, query, params=None):
    return [dict(r) for r in db.execute(text(query), params or {}).mappings().all()]


def _base_where(f):
    conds = ["1=1"]
    params = {}
    if f.get("id_proveedor") is not None:
        conds.append("ae.id_proveedor = :id_proveedor")
        params["id_proveedor"] = f["id_proveedor"]
    if f.get("id_evento_rida") is not None:
        conds.append("ae.id_evento_rida = :id_evento_rida")
        params["id_evento_rida"] = f["id_evento_rida"]
    if f.get("id_solicitud") is not None:
        conds.append("ae.id_solicitud = :id_solicitud")
        params["id_solicitud"] = f["id_solicitud"]
    if f.get("id_departamento") is not None:
        conds.append("ae.id_departamento = :id_departamento")
        params["id_departamento"] = f["id_departamento"]
    if f.get("id_municipio") is not None:
        conds.append("ae.id_municipio = :id_municipio")
        params["id_municipio"] = f["id_municipio"]
    if f.get("id_familia") is not None:
        conds.append("ae.id_familia = :id_familia")
        params["id_familia"] = f["id_familia"]
    if f.get("id_articulo") is not None:
        conds.append("ae.id_articulo = :id_articulo")
        params["id_articulo"] = f["id_articulo"]
    if f.get("desde"):
        conds.append("ae.fecha_apoyo >= :desde")
        params["desde"] = f["desde"]
    if f.get("hasta"):
        conds.append("ae.fecha_apoyo <= :hasta")
        params["hasta"] = f["hasta"]
    return " AND ".join(conds), params


def listar_apoyos(db, f=None, skip=0, limit=100, todos=False):
    f = f or {}
    where, params = _base_where(f)
    total = _row(db, f"SELECT COUNT(*) AS total FROM rida.apoyo_externo ae WHERE {where}", params)["total"]
    page = "" if todos else " LIMIT :limit OFFSET :skip"
    qp = {**params, "limit": limit, "skip": skip} if not todos else params
    rows = _rows(db, f"""
        SELECT ae.*, COALESCE(p.nombre, ae.donante_nombre) AS donante
        FROM rida.apoyo_externo ae
        LEFT JOIN rida.proveedor p ON p.id_proveedor = ae.id_proveedor
        WHERE {where}
        ORDER BY ae.fecha_apoyo DESC, ae.id_apoyo_externo DESC
        {page}
    """, qp)
    return rows, int(total)


def obtener_apoyo(db, id_apoyo):
    return _row(db, """
        SELECT ae.*, COALESCE(p.nombre, ae.donante_nombre) AS donante
        FROM rida.apoyo_externo ae
        LEFT JOIN rida.proveedor p ON p.id_proveedor = ae.id_proveedor
        WHERE ae.id_apoyo_externo = :id
    """, {"id": id_apoyo})


def crear_apoyo(db, data, user):
    if not data.get("id_proveedor") and not data.get("donante_nombre"):
        raise ValueError("Debe indicar id_proveedor o donante_nombre")
    data["id_usuario_crea"] = user.get("id_usuario")
    data["id_usuario_modifica"] = user.get("id_usuario")
    row = db.execute(text("""
        INSERT INTO rida.apoyo_externo (
            id_proveedor, donante_nombre, id_evento_rida, id_solicitud, id_almacen_entrada,
            id_departamento, id_municipio, id_edan_localidad, id_familia, id_integrante,
            id_articulo, cantidad, unidad, peso_kg, volumen_m3, valor_bs, fecha_apoyo,
            id_documento, observaciones, id_usuario_crea, id_usuario_modifica
        ) VALUES (
            :id_proveedor, :donante_nombre, :id_evento_rida, :id_solicitud, :id_almacen_entrada,
            :id_departamento, :id_municipio, :id_edan_localidad, :id_familia, :id_integrante,
            :id_articulo, :cantidad, :unidad, :peso_kg, :volumen_m3, :valor_bs, :fecha_apoyo,
            :id_documento, :observaciones, :id_usuario_crea, :id_usuario_modifica
        ) RETURNING id_apoyo_externo
    """), data).fetchone()
    db.commit()
    return obtener_apoyo(db, row[0])


def actualizar_apoyo(db, id_apoyo, data, user):
    data["id_usuario_modifica"] = user.get("id_usuario")
    sets = []
    params = {"id": id_apoyo}
    for k, v in data.items():
        if v is not None:
            sets.append(f"{k} = :{k}")
            params[k] = v
    if not sets:
        return obtener_apoyo(db, id_apoyo)
    db.execute(text(f"UPDATE rida.apoyo_externo SET {', '.join(sets)}, fecha_modificacion = CURRENT_TIMESTAMP WHERE id_apoyo_externo = :id"), params)
    db.commit()
    return obtener_apoyo(db, id_apoyo)


def eliminar_apoyo(db, id_apoyo):
    db.execute(text("DELETE FROM rida.apoyo_externo WHERE id_apoyo_externo = :id"), {"id": id_apoyo})
    db.commit()
    return True
