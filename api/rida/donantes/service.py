from sqlalchemy import text


def _row(db, query, params=None):
    result = db.execute(text(query), params or {}).mappings().first()
    return dict(result) if result else None


def _rows(db, query, params=None):
    return [dict(r) for r in db.execute(text(query), params or {}).mappings().all()]


def _cols(db):
    try:
        rows = _rows(db, """
            SELECT column_name FROM information_schema.columns
            WHERE table_schema='rida' AND table_name='proveedor'
        """)
        return {r["column_name"] for r in rows}
    except Exception:
        return {
            "id_proveedor", "nombre", "tipo_donante", "nit", "rubro", "representante",
            "telefono", "activo"
        }


def listar_donantes(db, q=None, tipo_donante=None, activo=None, skip=0, limit=100, todos=False):
    cols = _cols(db)
    conds = ["1=1"]
    params = {}
    if q:
        qconds = ["LOWER(nombre) LIKE LOWER(:q)"]
        if "sigla" in cols:
            qconds.append("LOWER(COALESCE(sigla,'')) LIKE LOWER(:q)")
        if "nit" in cols:
            qconds.append("LOWER(COALESCE(nit,'')) LIKE LOWER(:q)")
        conds.append("(" + " OR ".join(qconds) + ")")
        params["q"] = f"%{q}%"
    if tipo_donante and "tipo_donante" in cols:
        conds.append("tipo_donante = :tipo_donante")
        params["tipo_donante"] = tipo_donante
    if activo is not None:
        conds.append("activo = :activo")
        params["activo"] = activo
    where = " AND ".join(conds)
    total = _row(db, f"SELECT COUNT(*) AS total FROM rida.proveedor WHERE {where}", params)["total"]
    page = "" if todos else " LIMIT :limit OFFSET :skip"
    qp = {**params, "limit": limit, "skip": skip} if not todos else params
    select_cols = [
        "id_proveedor", "nombre",
        "COALESCE(tipo_donante,'INSTITUCION') AS tipo_donante" if "tipo_donante" in cols else "'INSTITUCION' AS tipo_donante",
        "nit", "rubro", "representante", "telefono",
        "email" if "email" in cols else "NULL::varchar AS email",
        "direccion" if "direccion" in cols else "NULL::varchar AS direccion",
        "pais" if "pais" in cols else "NULL::varchar AS pais",
        "sigla" if "sigla" in cols else "NULL::varchar AS sigla",
        "contacto" if "contacto" in cols else "NULL::varchar AS contacto",
        "observaciones" if "observaciones" in cols else "NULL::text AS observaciones",
        "activo",
        "fecha_creacion" if "fecha_creacion" in cols else "NULL::timestamp AS fecha_creacion",
        "fecha_modificacion" if "fecha_modificacion" in cols else "NULL::timestamp AS fecha_modificacion",
    ]
    rows = _rows(db, f"""
        SELECT {', '.join(select_cols)}
        FROM rida.proveedor
        WHERE {where}
        ORDER BY nombre
        {page}
    """, qp)
    return rows, int(total)


def obtener_donante(db, id_proveedor):
    cols = _cols(db)
    select_cols = [
        "id_proveedor", "nombre",
        "COALESCE(tipo_donante,'INSTITUCION') AS tipo_donante" if "tipo_donante" in cols else "'INSTITUCION' AS tipo_donante",
        "nit", "rubro", "representante", "telefono",
        "email" if "email" in cols else "NULL::varchar AS email",
        "direccion" if "direccion" in cols else "NULL::varchar AS direccion",
        "pais" if "pais" in cols else "NULL::varchar AS pais",
        "sigla" if "sigla" in cols else "NULL::varchar AS sigla",
        "contacto" if "contacto" in cols else "NULL::varchar AS contacto",
        "observaciones" if "observaciones" in cols else "NULL::text AS observaciones",
        "activo",
        "fecha_creacion" if "fecha_creacion" in cols else "NULL::timestamp AS fecha_creacion",
        "fecha_modificacion" if "fecha_modificacion" in cols else "NULL::timestamp AS fecha_modificacion",
    ]
    return _row(db, f"SELECT {', '.join(select_cols)} FROM rida.proveedor WHERE id_proveedor = :id", {"id": id_proveedor})


def crear_donante(db, data, user):
    cols = _cols(db)
    payload = {k: v for k, v in data.items() if k in cols}
    if "id_usuario_crea" in cols:
        payload["id_usuario_crea"] = user.get("id_usuario") if isinstance(user, dict) else None
    if "id_usuario_modifica" in cols:
        payload["id_usuario_modifica"] = user.get("id_usuario") if isinstance(user, dict) else None
    keys = list(payload.keys())
    vals = ", ".join(f":{k}" for k in keys)
    row = db.execute(text(f"""
        INSERT INTO rida.proveedor ({', '.join(keys)})
        VALUES ({vals})
        RETURNING id_proveedor
    """), payload).fetchone()
    db.commit()
    return obtener_donante(db, row[0])


def actualizar_donante(db, id_proveedor, data, user):
    cols = _cols(db)
    sets = []
    params = {"id": id_proveedor}
    for k, v in data.items():
        if v is not None and k in cols:
            sets.append(f"{k} = :{k}")
            params[k] = v
    if "id_usuario_modifica" in cols:
        sets.append("id_usuario_modifica = :id_usuario_modifica")
        params["id_usuario_modifica"] = user.get("id_usuario") if isinstance(user, dict) else None
    if "fecha_modificacion" in cols:
        sets.append("fecha_modificacion = NOW()")
    if not sets:
        return obtener_donante(db, id_proveedor)
    db.execute(text(f"UPDATE rida.proveedor SET {', '.join(sets)} WHERE id_proveedor = :id"), params)
    db.commit()
    return obtener_donante(db, id_proveedor)


def eliminar_donante(db, id_proveedor):
    uso = _row(db, "SELECT COUNT(*) AS c FROM rida.apoyo_externo WHERE id_proveedor = :id", {"id": id_proveedor})
    if uso and uso["c"] > 0:
        raise ValueError("No se puede eliminar: el donante tiene apoyos externos asociados")
    uso2 = _row(db, "SELECT COUNT(*) AS c FROM rida.almacen_entrada WHERE id_proveedor = :id", {"id": id_proveedor})
    if uso2 and uso2["c"] > 0:
        raise ValueError("No se puede eliminar: el donante tiene entradas de almacén asociadas")
    db.execute(text("DELETE FROM rida.proveedor WHERE id_proveedor = :id"), {"id": id_proveedor})
    db.commit()
    return True
