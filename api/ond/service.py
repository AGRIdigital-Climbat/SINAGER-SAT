"""Servicios del Observatorio Nacional de Desastres (OND).

Agregaciones sobre EDAN (incl. excel_legacy), repositorio (declaratorias) y
RIDA (atenciones). Sin generación de PDF/Excel (frontend).
"""
from sqlalchemy import text
from sqlalchemy.orm import Session


def _rows(db: Session, sql: str, params: dict | None = None) -> list[dict]:
    return [dict(r) for r in db.execute(text(sql), params or {}).mappings().all()]


def _scalar(db: Session, sql: str, params: dict | None = None):
    return db.execute(text(sql), params or {}).scalar()


def _edan_svc():
    from ..edan import service as s
    return s


def _base_filtros(f: dict | None) -> dict:
    f = f or {}
    out = {
        "id_departamento": f.get("id_departamento"),
        "id_municipio": f.get("id_municipio"),
        "id_tipo_evento": f.get("id_tipo_evento"),
        "procedencia": f.get("procedencia"),
        "fecha_evento_desde": f.get("desde") or f.get("fecha_evento_desde"),
        "fecha_evento_hasta": f.get("hasta") or f.get("fecha_evento_hasta"),
    }
    return out


def _where_localidades(f: dict | None):
    ef = _base_filtros(f)
    return _edan_svc()._where_localidades(ef)


def _apply_legal(where: str, incluir_historico: bool) -> str:
    if incluir_historico:
        return where
    cond = ("l.id_edan IS NOT NULL AND EXISTS ("
            "SELECT 1 FROM edan.edan e WHERE e.id_edan = l.id_edan AND e.id_estado = 3)")
    if where.strip():
        return where + " AND " + cond
    return " WHERE " + cond


def _fecha_corte(db: Session) -> str:
    v = _scalar(db, "SELECT MAX(fecha_modificacion) FROM edan.edan_localidades")
    if v is None:
        v = _scalar(db, "SELECT MAX(fecha_llenado) FROM edan.edan_localidades")
    return str(v) if v is not None else None


def _decl_where(f: dict | None) -> tuple[str, dict]:
    f = f or {}
    conds = []
    params = {}
    if f.get("id_tipo_evento") is not None:
        conds.append("dc.id_tipo_evento = :id_tipo_evento")
        params["id_tipo_evento"] = f["id_tipo_evento"]
    if f.get("desde"):
        conds.append("dc.fecha_promulgacion >= :desde")
        params["desde"] = f["desde"]
    if f.get("hasta"):
        conds.append("dc.fecha_promulgacion <= :hasta")
        params["hasta"] = f["hasta"]
    if f.get("nivel"):
        conds.append("dc.nivel = :nivel")
        params["nivel"] = f["nivel"]
    if f.get("tipo"):
        conds.append("dc.tipo = :tipo")
        params["tipo"] = f["tipo"]
    if f.get("id_departamento") is not None:
        conds.append("dc.id_departamento = :id_departamento")
        params["id_departamento"] = f["id_departamento"]
    if f.get("id_municipio") is not None:
        conds.append("dc.id_municipio = :id_municipio")
        params["id_municipio"] = f["id_municipio"]
    return (" AND ".join(conds) if conds else "TRUE"), params


def indicadores(db: Session, f: dict | None = None, incluir_historico: bool = False) -> dict:
    f = f or {}
    where, params = _where_localidades(f)
    where = _apply_legal(where, incluir_historico)

    # base EDAN
    base = _rows(db, f"""
        SELECT
            COUNT(DISTINCT l.id_departamento) FILTER (WHERE l.id_departamento IS NOT NULL) AS departamentos_con_afectacion,
            COUNT(DISTINCT l.id_municipio) FILTER (WHERE l.id_municipio IS NOT NULL) AS municipios,
            COUNT(DISTINCT CASE WHEN COALESCE(TRIM(l.localidad),'') <> '' THEN l.localidad ELSE l.id_municipio::text END) AS comunidades,
            COALESCE(SUM(l.total_familias_afectadas),0) AS familias_afectadas,
            COALESCE(SUM(l.total_familias_damnificadas),0) AS familias_damnificadas
        FROM edan.edan_localidades l {where}
    """, params)
    b = base[0] if base else {}

    total_familias = int(b.get("familias_afectadas") or 0) + int(b.get("familias_damnificadas") or 0)

    # viviendas
    viv = _rows(db, f"""
        SELECT COALESCE(SUM(v.dano_parcial),0) AS viviendas_afectadas,
               COALESCE(SUM(v.dano_total),0) AS viviendas_destruidas
        FROM edan.edan_localidades_danos_vivienda v
        JOIN edan.edan_localidades l ON l.id_edan_localidad = v.id_edan_localidad
        {where}
    """, params)
    v = viv[0] if viv else {}

    # hectareas
    has_ = _rows(db, f"""
        SELECT COALESCE(SUM(a.hectareas_afectadas),0) AS has_afectadas,
               COALESCE(SUM(a.hectareas_perdidas),0) AS has_perdidas
        FROM edan.edan_localidades_danos_agricultura a
        JOIN edan.edan_localidades l ON l.id_edan_localidad = a.id_edan_localidad
        {where}
    """, params)
    h = has_[0] if has_ else {}

    # ganado
    gan = _rows(db, f"""
        SELECT COALESCE(SUM(p.animales_afectados),0) AS ganado_afectadas,
               COALESCE(SUM(p.animales_muertos),0) AS ganado_perdido
        FROM edan.edan_localidades_danos_pecuario p
        JOIN edan.edan_localidades l ON l.id_edan_localidad = p.id_edan_localidad
        {where}
    """, params)
    g = gan[0] if gan else {}

    # fallecidos / desaparecidos
    imp = _rows(db, f"""
        SELECT COALESCE(SUM(i.fallecidos),0) AS fallecidos,
               COALESCE(SUM(i.desaparecidos),0) AS desaparecidos
        FROM edan.edan_localidades_impacto_poblacion i
        JOIN edan.edan_localidades l ON l.id_edan_localidad = i.id_edan_localidad
        {where}
    """, params)
    im = imp[0] if imp else {}

    if where.strip():
        ev_sql = f"""SELECT COUNT(*) FROM edan.edan_localidades_primera_respuesta pr
                     JOIN edan.edan_localidades l ON l.id_edan_localidad = pr.id_edan_localidad
                     {where} AND pr.evacuacion = TRUE"""
    else:
        ev_sql = """SELECT COUNT(*) FROM edan.edan_localidades_primera_respuesta pr
                    JOIN edan.edan_localidades l ON l.id_edan_localidad = pr.id_edan_localidad
                    WHERE pr.evacuacion = TRUE"""
    ev_count = _scalar(db, ev_sql, params) or 0

    # declaratorias (cruce repositorio)
    dw, dp = _decl_where(f)
    decl = _rows(db, f"""
        SELECT
            COUNT(*) FILTER (WHERE nivel='departamental' AND tipo='desastre') AS desastre_departamental,
            COUNT(*) FILTER (WHERE nivel='departamental' AND tipo='emergencia') AS emergencia_departamental,
            COUNT(*) FILTER (WHERE nivel='municipal' AND tipo='desastre') AS desastre_municipal,
            COUNT(*) FILTER (WHERE nivel='municipal' AND tipo='emergencia') AS emergencia_municipal
        FROM ond.v_declaratorias dc
        WHERE {dw}
    """, dp)
    d = decl[0] if decl else {}

    # evento/municipios: distinct municipio por evento
    evento_mun = _scalar(db, f"""
        SELECT COUNT(DISTINCT l.id_municipio) FROM edan.edan_localidades l {where}
    """, params) or 0

    return {
        "departamentos_con_afectacion": int(b.get("departamentos_con_afectacion") or 0),
        "desastre_departamental": int(d.get("desastre_departamental") or 0),
        "emergencia_departamental": int(d.get("emergencia_departamental") or 0),
        "desastre_municipal": int(d.get("desastre_municipal") or 0),
        "emergencia_municipal": int(d.get("emergencia_municipal") or 0),
        "evento_municipios": int(evento_mun),
        "municipios": int(b.get("municipios") or 0),
        "comunidades": int(b.get("comunidades") or 0),
        "familias_afectadas": int(b.get("familias_afectadas") or 0),
        "familias_damnificadas": int(b.get("familias_damnificadas") or 0),
        "total_familias": total_familias,
        "has_afectadas": float(h.get("has_afectadas") or 0),
        "has_perdidas": float(h.get("has_perdidas") or 0),
        "ganado_afectadas": int(g.get("ganado_afectadas") or 0),
        "ganado_perdido": int(g.get("ganado_perdido") or 0),
        "viviendas_afectadas": int(v.get("viviendas_afectadas") or 0),
        "viviendas_destruidas": int(v.get("viviendas_destruidas") or 0),
        "fallecidos": int(im.get("fallecidos") or 0),
        "desaparecidos": int(im.get("desaparecidos") or 0),
        "evacuados": int(ev_count or 0),
        "fecha_corte": _fecha_corte(db),
        "fuente": "EDAN + Repositorio (OND)",
    }


def por_departamento(db: Session, f: dict | None = None, limit: int = 100, skip: int = 0, todos: bool = False, incluir_historico: bool = False):
    f = f or {}
    where, params = _where_localidades(f)
    where = _apply_legal(where, incluir_historico)
    page = "" if todos else " LIMIT :limit OFFSET :skip"
    qp = {**params, "limit": limit, "skip": skip} if not todos else params

    rows = _rows(db, f"""
        SELECT d.id AS id_departamento, d.codigo_ine AS departamento_codigo_ine, d.nombre AS departamento_nombre,
            COUNT(DISTINCT l.id_municipio) AS municipios,
            COUNT(DISTINCT CASE WHEN COALESCE(TRIM(l.localidad),'') <> '' THEN l.localidad ELSE l.id_municipio::text END) AS comunidades,
            COALESCE(SUM(l.total_familias_afectadas),0) AS familias_afectadas,
            COALESCE(SUM(l.total_familias_damnificadas),0) AS familias_damnificadas
        FROM edan.edan_localidades l
        LEFT JOIN shared.departamento d ON d.id = l.id_departamento
        {where}
        GROUP BY d.id, d.nombre
        ORDER BY d.nombre
        {page}
    """, qp)

    # viviendas por depto
    viv_rows = _rows(db, f"""
        SELECT l.id_departamento,
            COALESCE(SUM(v.dano_parcial),0) AS viviendas_afectadas,
            COALESCE(SUM(v.dano_total),0) AS viviendas_destruidas
        FROM edan.edan_localidades_danos_vivienda v
        JOIN edan.edan_localidades l ON l.id_edan_localidad = v.id_edan_localidad
        {where}
        GROUP BY l.id_departamento
    """, params)
    viv_map = {r.get("id_departamento"): r for r in viv_rows}

    has_rows = _rows(db, f"""
        SELECT l.id_departamento,
            COALESCE(SUM(a.hectareas_afectadas),0) AS has_afectadas,
            COALESCE(SUM(a.hectareas_perdidas),0) AS has_perdidas
        FROM edan.edan_localidades_danos_agricultura a
        JOIN edan.edan_localidades l ON l.id_edan_localidad = a.id_edan_localidad
        {where}
        GROUP BY l.id_departamento
    """, params)
    has_map = {r.get("id_departamento"): r for r in has_rows}

    gan_rows = _rows(db, f"""
        SELECT l.id_departamento,
            COALESCE(SUM(p.animales_afectados),0) AS ganado_afectadas,
            COALESCE(SUM(p.animales_muertos),0) AS ganado_perdido
        FROM edan.edan_localidades_danos_pecuario p
        JOIN edan.edan_localidades l ON l.id_edan_localidad = p.id_edan_localidad
        {where}
        GROUP BY l.id_departamento
    """, params)
    gan_map = {r.get("id_departamento"): r for r in gan_rows}

    imp_rows = _rows(db, f"""
        SELECT l.id_departamento,
            COALESCE(SUM(i.fallecidos),0) AS fallecidos,
            COALESCE(SUM(i.desaparecidos),0) AS desaparecidos
        FROM edan.edan_localidades_impacto_poblacion i
        JOIN edan.edan_localidades l ON l.id_edan_localidad = i.id_edan_localidad
        {where}
        GROUP BY l.id_departamento
    """, params)
    imp_map = {r.get("id_departamento"): r for r in imp_rows}

    ev_rows = _rows(db, f"""
        SELECT l.id_departamento, COUNT(*) AS evacuados
        FROM edan.edan_localidades_primera_respuesta pr
        JOIN edan.edan_localidades l ON l.id_edan_localidad = pr.id_edan_localidad
        {where} AND pr.evacuacion = TRUE
        GROUP BY l.id_departamento
    """, params) if False else _rows(db, f"""
        SELECT l.id_departamento, COUNT(*) AS evacuados
        FROM edan.edan_localidades_primera_respuesta pr
        JOIN edan.edan_localidades l ON l.id_edan_localidad = pr.id_edan_localidad
        {where} {"AND" if where.strip() else "WHERE"} pr.evacuacion = TRUE
        GROUP BY l.id_departamento
    """, params) if where.strip() else _rows(db, """
        SELECT l.id_departamento, COUNT(*) AS evacuados
        FROM edan.edan_localidades_primera_respuesta pr
        JOIN edan.edan_localidades l ON l.id_edan_localidad = pr.id_edan_localidad
        WHERE pr.evacuacion = TRUE
        GROUP BY l.id_departamento
    """, params)
    ev_map = {r.get("id_departamento"): r for r in ev_rows}

    # declaratorias por depto
    dw, dp = _decl_where(f)
    decl_rows = _rows(db, f"""
        SELECT dc.id_departamento,
            COUNT(*) FILTER (WHERE dc.nivel='departamental' AND dc.tipo='desastre') AS desastre_departamental,
            COUNT(*) FILTER (WHERE dc.nivel='departamental' AND dc.tipo='emergencia') AS emergencia_departamental,
            COUNT(*) FILTER (WHERE dc.nivel='municipal' AND dc.tipo='desastre') AS desastre_municipal,
            COUNT(*) FILTER (WHERE dc.nivel='municipal' AND dc.tipo='emergencia') AS emergencia_municipal
        FROM ond.v_declaratorias dc
        WHERE {dw}
        GROUP BY dc.id_departamento
    """, dp)
    decl_map = {r.get("id_departamento"): r for r in decl_rows}

    total = _scalar(db, f"SELECT COUNT(DISTINCT l.id_departamento) FROM edan.edan_localidades l {where}", params) or 0

    out = []
    for r in rows:
        dep_id = r.get("id_departamento")
        v = viv_map.get(dep_id, {})
        h = has_map.get(dep_id, {})
        g = gan_map.get(dep_id, {})
        im = imp_map.get(dep_id, {})
        dc = decl_map.get(dep_id, {})
        fa = int(r.get("familias_afectadas") or 0)
        fd = int(r.get("familias_damnificadas") or 0)
        out.append({
            "id_departamento": dep_id,
            "departamento": {
                "id": dep_id,
                "codigo_ine": r.get("departamento_codigo_ine"),
                "nombre": r.get("departamento_nombre"),
            },
            "departamentos_con_afectacion": 1 if r.get("municipios") else 0,
            "desastre_departamental": int(dc.get("desastre_departamental") or 0),
            "emergencia_departamental": int(dc.get("emergencia_departamental") or 0),
            "desastre_municipal": int(dc.get("desastre_municipal") or 0),
            "emergencia_municipal": int(dc.get("emergencia_municipal") or 0),
            "evento_municipios": int(r.get("municipios") or 0),
            "municipios": int(r.get("municipios") or 0),
            "comunidades": int(r.get("comunidades") or 0),
            "familias_afectadas": fa,
            "familias_damnificadas": fd,
            "total_familias": fa + fd,
            "has_afectadas": float(h.get("has_afectadas") or 0),
            "has_perdidas": float(h.get("has_perdidas") or 0),
            "ganado_afectadas": int(g.get("ganado_afectadas") or 0),
            "ganado_perdido": int(g.get("ganado_perdido") or 0),
            "viviendas_afectadas": int(v.get("viviendas_afectadas") or 0),
            "viviendas_destruidas": int(v.get("viviendas_destruidas") or 0),
            "fallecidos": int(im.get("fallecidos") or 0),
            "desaparecidos": int(im.get("desaparecidos") or 0),
            "evacuados": int(ev_map.get(dep_id, {}).get("evacuados") or 0),
            "fecha_corte": _fecha_corte(db),
            "fuente": "EDAN + Repositorio (OND)",
        })
    return out, int(total)


def por_municipio(db: Session, f: dict | None = None, limit: int = 100, skip: int = 0, todos: bool = False, incluir_historico: bool = False):
    f = f or {}
    where, params = _where_localidades(f)
    where = _apply_legal(where, incluir_historico)
    page = "" if todos else " LIMIT :limit OFFSET :skip"
    qp = {**params, "limit": limit, "skip": skip} if not todos else params
    total = _scalar(db, f"SELECT COUNT(*) FROM edan.edan_localidades l {where}", params) or 0

    rows = _rows(db, f"""
        SELECT l.id_edan_localidad, l.id_municipio, m.codigo_ine AS municipio_codigo_ine, m.nombre AS municipio_nombre,
               d.id AS id_departamento, d.codigo_ine AS departamento_codigo_ine, d.nombre AS departamento_nombre,
               l.id_tipo_evento, te.nombre AS tipo_evento_nombre,
               l.fecha_evento, l.fecha_llenado,
               l.total_familias_afectadas, l.total_familias_damnificadas,
               l.total_poblacion_afectada, l.localidad
        FROM edan.edan_localidades l
        LEFT JOIN shared.municipio m ON m.id = l.id_municipio
        LEFT JOIN shared.departamento d ON d.id = l.id_departamento
        LEFT JOIN edan.tipo_evento te ON te.id_tipo_evento = l.id_tipo_evento
        {where}
        ORDER BY l.fecha_modificacion DESC NULLS LAST, l.id_edan_localidad DESC
        {page}
    """, qp)

    ids = [r["id_edan_localidad"] for r in rows]
    # viviendas
    viv_map = {}
    if ids:
        vr = _rows(db, f"""
            SELECT id_edan_localidad, COALESCE(SUM(dano_parcial),0) AS va, COALESCE(SUM(dano_total),0) AS vd
            FROM edan.edan_localidades_danos_vivienda
            WHERE id_edan_localidad = ANY(:ids)
            GROUP BY id_edan_localidad
        """, {"ids": ids})
        for r in vr:
            viv_map[r["id_edan_localidad"]] = r
    # has
    has_map = {}
    if ids:
        hr = _rows(db, f"""
            SELECT id_edan_localidad, COALESCE(SUM(hectareas_afectadas),0) AS ha, COALESCE(SUM(hectareas_perdidas),0) AS hp
            FROM edan.edan_localidades_danos_agricultura
            WHERE id_edan_localidad = ANY(:ids)
            GROUP BY id_edan_localidad
        """, {"ids": ids})
        for r in hr:
            has_map[r["id_edan_localidad"]] = r
    # ganado
    gan_map = {}
    if ids:
        gr = _rows(db, f"""
            SELECT id_edan_localidad, COALESCE(SUM(animales_afectados),0) AS ga, COALESCE(SUM(animales_muertos),0) AS gp
            FROM edan.edan_localidades_danos_pecuario
            WHERE id_edan_localidad = ANY(:ids)
            GROUP BY id_edan_localidad
        """, {"ids": ids})
        for r in gr:
            gan_map[r["id_edan_localidad"]] = r
    # impacto
    imp_map = {}
    if ids:
        ir = _rows(db, f"""
            SELECT id_edan_localidad, COALESCE(fallecidos,0) AS fal, COALESCE(desaparecidos,0) AS des
            FROM edan.edan_localidades_impacto_poblacion
            WHERE id_edan_localidad = ANY(:ids)
        """, {"ids": ids})
        for r in ir:
            imp_map[r["id_edan_localidad"]] = r
    # evacuados
    ev_set = set()
    if ids:
        evr = _rows(db, f"""
            SELECT id_edan_localidad FROM edan.edan_localidades_primera_respuesta
            WHERE id_edan_localidad = ANY(:ids) AND evacuacion = TRUE
        """, {"ids": ids})
        ev_set = {r["id_edan_localidad"] for r in evr}

    out = []
    for r in rows:
        iid = r["id_edan_localidad"]
        v = viv_map.get(iid, {})
        h = has_map.get(iid, {})
        g = gan_map.get(iid, {})
        im = imp_map.get(iid, {})
        fa = int(r.get("total_familias_afectadas") or 0)
        fd = int(r.get("total_familias_damnificadas") or 0)
        out.append({
            "id_edan_localidad": iid,
            "codigo_ine": r.get("municipio_codigo_ine"),
            "municipio": {
                "id": r.get("id_municipio"),
                "codigo_ine": r.get("municipio_codigo_ine"),
                "nombre": r.get("municipio_nombre"),
            },
            "departamento": {
                "id": r.get("id_departamento"),
                "codigo_ine": r.get("departamento_codigo_ine"),
                "nombre": r.get("departamento_nombre"),
            },
            "id_tipo_evento": r.get("id_tipo_evento"),
            "tipo_evento": {
                "id": r.get("id_tipo_evento"),
                "nombre": r.get("tipo_evento_nombre"),
            } if r.get("id_tipo_evento") else r.get("tipo_evento_nombre"),
            "fecha_evento": str(r.get("fecha_evento")) if r.get("fecha_evento") else None,
            "fecha_registro": str(r.get("fecha_llenado") or r.get("fecha_evento")) if (r.get("fecha_llenado") or r.get("fecha_evento")) else None,
            "localidad": r.get("localidad"),
            "departamentos_con_afectacion": 1,
            "desastre_departamental": 0,
            "emergencia_departamental": 0,
            "desastre_municipal": 0,
            "emergencia_municipal": 0,
            "evento_municipios": 1,
            "municipios": 1,
            "comunidades": 1 if r.get("localidad") else 0,
            "familias_afectadas": fa,
            "familias_damnificadas": fd,
            "total_familias": fa + fd,
            "has_afectadas": float(h.get("ha") or 0),
            "has_perdidas": float(h.get("hp") or 0),
            "ganado_afectadas": int(g.get("ga") or 0),
            "ganado_perdido": int(g.get("gp") or 0),
            "viviendas_afectadas": int(v.get("va") or 0),
            "viviendas_destruidas": int(v.get("vd") or 0),
            "fallecidos": int(im.get("fal") or 0),
            "desaparecidos": int(im.get("des") or 0),
            "evacuados": 1 if iid in ev_set else 0,
            "fecha_corte": _fecha_corte(db),
            "fuente": "EDAN + Repositorio (OND)",
        })
    return out, int(total)


def por_evento(db: Session, f: dict | None = None, limit: int = 100, skip: int = 0, todos: bool = False, incluir_historico: bool = False):
    f = f or {}
    where, params = _where_localidades(f)
    where = _apply_legal(where, incluir_historico)
    page = "" if todos else " LIMIT :limit OFFSET :skip"
    qp = {**params, "limit": limit, "skip": skip} if not todos else params

    rows = _rows(db, f"""
        SELECT te.id_tipo_evento, COALESCE(te.nombre,'Sin tipo') AS evento,
            COUNT(DISTINCT l.id_departamento) AS departamentos_con_afectacion,
            COUNT(DISTINCT l.id_municipio) AS municipios,
            COUNT(DISTINCT CASE WHEN COALESCE(TRIM(l.localidad),'') <> '' THEN l.localidad ELSE l.id_municipio::text END) AS comunidades,
            COALESCE(SUM(l.total_familias_afectadas),0) AS familias_afectadas,
            COALESCE(SUM(l.total_familias_damnificadas),0) AS familias_damnificadas
        FROM edan.edan_localidades l
        LEFT JOIN edan.tipo_evento te ON te.id_tipo_evento = l.id_tipo_evento
        {where}
        GROUP BY te.id_tipo_evento, te.nombre
        ORDER BY te.nombre
        {page}
    """, qp)

    # viviendas
    viv_rows = _rows(db, f"""
        SELECT l.id_tipo_evento,
            COALESCE(SUM(v.dano_parcial),0) AS viviendas_afectadas,
            COALESCE(SUM(v.dano_total),0) AS viviendas_destruidas
        FROM edan.edan_localidades_danos_vivienda v
        JOIN edan.edan_localidades l ON l.id_edan_localidad = v.id_edan_localidad
        {where}
        GROUP BY l.id_tipo_evento
    """, params)
    viv_map = {r.get("id_tipo_evento"): r for r in viv_rows}

    has_rows = _rows(db, f"""
        SELECT l.id_tipo_evento,
            COALESCE(SUM(a.hectareas_afectadas),0) AS has_afectadas,
            COALESCE(SUM(a.hectareas_perdidas),0) AS has_perdidas
        FROM edan.edan_localidades_danos_agricultura a
        JOIN edan.edan_localidades l ON l.id_edan_localidad = a.id_edan_localidad
        {where}
        GROUP BY l.id_tipo_evento
    """, params)
    has_map = {r.get("id_tipo_evento"): r for r in has_rows}

    gan_rows = _rows(db, f"""
        SELECT l.id_tipo_evento,
            COALESCE(SUM(p.animales_afectados),0) AS ganado_afectadas,
            COALESCE(SUM(p.animales_muertos),0) AS ganado_perdido
        FROM edan.edan_localidades_danos_pecuario p
        JOIN edan.edan_localidades l ON l.id_edan_localidad = p.id_edan_localidad
        {where}
        GROUP BY l.id_tipo_evento
    """, params)
    gan_map = {r.get("id_tipo_evento"): r for r in gan_rows}

    imp_rows = _rows(db, f"""
        SELECT l.id_tipo_evento,
            COALESCE(SUM(i.fallecidos),0) AS fallecidos,
            COALESCE(SUM(i.desaparecidos),0) AS desaparecidos
        FROM edan.edan_localidades_impacto_poblacion i
        JOIN edan.edan_localidades l ON l.id_edan_localidad = i.id_edan_localidad
        {where}
        GROUP BY l.id_tipo_evento
    """, params)
    imp_map = {r.get("id_tipo_evento"): r for r in imp_rows}

    ev_rows = _rows(db, f"""
        SELECT l.id_tipo_evento, COUNT(*) AS evacuados
        FROM edan.edan_localidades_primera_respuesta pr
        JOIN edan.edan_localidades l ON l.id_edan_localidad = pr.id_edan_localidad
        {where} {"AND" if where.strip() else "WHERE"} pr.evacuacion = TRUE
        GROUP BY l.id_tipo_evento
    """, params) if where.strip() else _rows(db, """
        SELECT l.id_tipo_evento, COUNT(*) AS evacuados
        FROM edan.edan_localidades_primera_respuesta pr
        JOIN edan.edan_localidades l ON l.id_edan_localidad = pr.id_edan_localidad
        WHERE pr.evacuacion = TRUE
        GROUP BY l.id_tipo_evento
    """, params)
    ev_map = {r.get("id_tipo_evento"): r for r in ev_rows}

    dw, dp = _decl_where(f)
    decl_rows = _rows(db, f"""
        SELECT ed.id_tipo_evento,
            COUNT(*) FILTER (WHERE dc.nivel='departamental' AND dc.tipo='desastre') AS desastre_departamental,
            COUNT(*) FILTER (WHERE dc.nivel='departamental' AND dc.tipo='emergencia') AS emergencia_departamental,
            COUNT(*) FILTER (WHERE dc.nivel='municipal' AND dc.tipo='desastre') AS desastre_municipal,
            COUNT(*) FILTER (WHERE dc.nivel='municipal' AND dc.tipo='emergencia') AS emergencia_municipal
        FROM ond.v_declaratorias dc
        LEFT JOIN edan.edan ed ON ed.id_edan = dc.id_edan
        WHERE {dw}
        GROUP BY ed.id_tipo_evento
    """, dp)
    decl_map = {r.get("id_tipo_evento"): r for r in decl_rows}

    total = _scalar(db, f"SELECT COUNT(DISTINCT l.id_tipo_evento) FROM edan.edan_localidades l {where}", params) or 0

    out = []
    for r in rows:
        eid = r.get("id_tipo_evento")
        v = viv_map.get(eid, {})
        h = has_map.get(eid, {})
        g = gan_map.get(eid, {})
        im = imp_map.get(eid, {})
        ev = ev_map.get(eid, {})
        dc = decl_map.get(eid, {})
        fa = int(r.get("familias_afectadas") or 0)
        fd = int(r.get("familias_damnificadas") or 0)
        out.append({
            "id_tipo_evento": eid,
            "evento": {
                "id": r.get("id_tipo_evento"),
                "nombre": r.get("evento"),
            } if r.get("id_tipo_evento") else r.get("evento"),
            "departamentos_con_afectacion": int(r.get("departamentos_con_afectacion") or 0),
            "desastre_departamental": int(dc.get("desastre_departamental") or 0),
            "emergencia_departamental": int(dc.get("emergencia_departamental") or 0),
            "desastre_municipal": int(dc.get("desastre_municipal") or 0),
            "emergencia_municipal": int(dc.get("emergencia_municipal") or 0),
            "evento_municipios": int(r.get("municipios") or 0),
            "municipios": int(r.get("municipios") or 0),
            "comunidades": int(r.get("comunidades") or 0),
            "familias_afectadas": fa,
            "familias_damnificadas": fd,
            "total_familias": fa + fd,
            "has_afectadas": float(h.get("has_afectadas") or 0),
            "has_perdidas": float(h.get("has_perdidas") or 0),
            "ganado_afectadas": int(g.get("ganado_afectadas") or 0),
            "ganado_perdido": int(g.get("ganado_perdido") or 0),
            "viviendas_afectadas": int(v.get("viviendas_afectadas") or 0),
            "viviendas_destruidas": int(v.get("viviendas_destruidas") or 0),
            "fallecidos": int(im.get("fallecidos") or 0),
            "desaparecidos": int(im.get("desaparecidos") or 0),
            "evacuados": int(ev.get("evacuados") or 0),
            "fecha_corte": _fecha_corte(db),
            "fuente": "EDAN + Repositorio (OND)",
        })
    return out, int(total)

def declaratorias(db: Session, f: dict | None = None, limit: int = 100, skip: int = 0, todos: bool = False):
    f = f or {}
    dw, dp = _decl_where(f)
    page = "" if todos else " LIMIT :limit OFFSET :skip"
    qp = {**dp, "limit": limit, "skip": skip} if not todos else dp
    total = _scalar(db, f"SELECT COUNT(*) FROM ond.v_declaratorias dc WHERE {dw}", dp) or 0
    rows = _rows(db, f"""
        SELECT dc.id_documento, dc.nivel, dc.tipo, dc.fecha_promulgacion,
               dc.nombre_documento, dc.codigo_documento, dc.id_departamento,
               dc.departamento, dc.id_municipio, dc.municipio, dc.codigo_ine_municipio,
               dc.id_edan, dc.id_evento_rida, dc.id_tipo_evento, dc.evento, dc.multievento
        FROM ond.v_declaratorias dc
        WHERE {dw}
        ORDER BY dc.fecha_promulgacion DESC NULLS LAST, dc.id_documento DESC
        {page}
    """, qp)
    out = []
    for r in rows:
        out.append({
            "id_documento": r.get("id_documento"),
            "nivel": r.get("nivel"),
            "tipo": r.get("tipo"),
            "numero_ley_decreto": r.get("codigo_documento") or r.get("nombre_documento"),
            "fecha_promulgacion": str(r.get("fecha_promulgacion")) if r.get("fecha_promulgacion") else None,
            "departamento": {
                "id": r.get("id_departamento"),
                "codigo_ine": None,
                "nombre": r.get("departamento"),
            } if r.get("id_departamento") else r.get("departamento"),
            "municipio": {
                "id": r.get("id_municipio"),
                "codigo_ine": r.get("codigo_ine_municipio"),
                "nombre": r.get("municipio"),
            } if r.get("id_municipio") else r.get("municipio"),
            "codigo_ine": r.get("codigo_ine_municipio"),
            "evento": {
                "id": r.get("id_tipo_evento"),
                "nombre": r.get("evento"),
            } if r.get("id_tipo_evento") else r.get("evento"),
            "multievento": bool(r.get("multievento")),
            "fuente": "Repositorio (OND)",
        })
    return out, int(total)


def atenciones_resumen(db: Session, f: dict | None = None, incluir_historico: bool = False):
    f = f or {}
    # build filters on rida
    conds = ["s.id_evento_rida IS NOT NULL"]
    params = {}
    if not incluir_historico:
        conds.append("ev.id_edan IS NOT NULL AND ed.id_estado = 3")
    if f.get("id_departamento") is not None:
        conds.append("s.id_departamento = :id_departamento")
        params["id_departamento"] = f["id_departamento"]
    if f.get("desde"):
        conds.append("e.fecha_entrega >= :desde")
        params["desde"] = f["desde"]
    if f.get("hasta"):
        conds.append("e.fecha_entrega <= :hasta")
        params["hasta"] = f["hasta"]
    # evento filter via edan
    if f.get("id_tipo_evento") is not None:
        conds.append("ed.id_tipo_evento = :id_tipo_evento")
        params["id_tipo_evento"] = f["id_tipo_evento"]
    where = " AND ".join(conds)

    rows = _rows(db, f"""
        SELECT CASE
                 WHEN mod.codigo IN ('AYUDA_HUMANITARIA','RESPUESTA_RAPIDA_UMEE') THEN 'Dirección General de Emergencias y Auxilio'
                 WHEN mod.codigo IN ('REHABILITACION_INSUMOS','REHABILITACION_RECONSTRUCCION') THEN 'Dirección General de Prevención y Reconstrucción'
                 ELSE COALESCE(mod.nombre, 'Sin modalidad')
               END AS direccion,
               COUNT(DISTINCT e.id_entrega) AS entregas,
               COUNT(DISTINCT s.id_municipio) AS municipios_atendidos,
               COUNT(DISTINCT eb.id_familia) AS familias_damnificadas_atendidas,
               COALESCE(SUM(edet.peso_kg),0) AS toneladas,
               COALESCE(SUM(edet.valor_bs),0) AS monto_bs
        FROM rida.entrega e
        JOIN rida.solicitud s ON s.id_solicitud = e.id_solicitud
        LEFT JOIN rida.cat_modalidad mod ON mod.id_modalidad = s.id_modalidad
        LEFT JOIN rida.entrega_detalle edet ON edet.id_entrega = e.id_entrega
        LEFT JOIN rida.entrega_beneficiario eb ON eb.id_entrega = e.id_entrega
        LEFT JOIN rida.evento_rida ev ON ev.id_evento_rida = s.id_evento_rida
        LEFT JOIN edan.edan ed ON ed.id_edan = ev.id_edan
        WHERE {where}
        GROUP BY 1
        ORDER BY 1
    """, params)
    # normalize toneladas kg->ton
    for r in rows:
        r["toneladas"] = float(r.get("toneladas") or 0) / 1000.0
        r["monto_bs"] = float(r.get("monto_bs") or 0)
    return rows


def atenciones_entregas(db: Session, f: dict | None = None, limit: int = 100, skip: int = 0, todos: bool = False, incluir_historico: bool = False):
    f = f or {}
    conds = ["s.id_evento_rida IS NOT NULL"]
    params = {}
    if not incluir_historico:
        conds.append("ev.id_edan IS NOT NULL AND ed.id_estado = 3")
    if f.get("id_departamento") is not None:
        conds.append("s.id_departamento = :id_departamento")
        params["id_departamento"] = f["id_departamento"]
    if f.get("id_municipio") is not None:
        conds.append("s.id_municipio = :id_municipio")
        params["id_municipio"] = f["id_municipio"]
    if f.get("desde"):
        conds.append("e.fecha_entrega >= :desde")
        params["desde"] = f["desde"]
    if f.get("hasta"):
        conds.append("e.fecha_entrega <= :hasta")
        params["hasta"] = f["hasta"]
    if f.get("id_tipo_evento") is not None:
        conds.append("ed.id_tipo_evento = :id_tipo_evento")
        params["id_tipo_evento"] = f["id_tipo_evento"]
    where = " AND ".join(conds)
    page = "" if todos else " LIMIT :limit OFFSET :skip"
    qp = {**params, "limit": limit, "skip": skip} if not todos else params
    total = _scalar(db, f"""
        SELECT COUNT(DISTINCT e.id_entrega) FROM rida.entrega e
        JOIN rida.solicitud s ON s.id_solicitud = e.id_solicitud
        LEFT JOIN rida.evento_rida ev ON ev.id_evento_rida = s.id_evento_rida
        LEFT JOIN edan.edan ed ON ed.id_edan = ev.id_edan
        WHERE {where}
    """, params) or 0

    rows = _rows(db, f"""
        SELECT e.id_entrega, e.fecha_entrega, e.tipo, e.estado, e.nro_orden,
               s.id_departamento, dep.codigo_ine AS departamento_codigo_ine, dep.nombre AS departamento_nombre,
               s.id_municipio, mun.codigo_ine AS municipio_codigo_ine, mun.nombre AS municipio_nombre,
               mod.nombre AS modalidad, mod.codigo AS modalidad_codigo, te.id_tipo_evento AS evento_id, te.nombre AS evento_nombre,
               COALESCE((SELECT SUM(edet.peso_kg) FROM rida.entrega_detalle edet WHERE edet.id_entrega = e.id_entrega),0) AS peso_kg,
               COALESCE((SELECT SUM(edet.valor_bs) FROM rida.entrega_detalle edet WHERE edet.id_entrega = e.id_entrega),0) AS valor_bs,
               (SELECT COUNT(DISTINCT eb.id_familia) FROM rida.entrega_beneficiario eb WHERE eb.id_entrega = e.id_entrega) AS familias_atendidas
        FROM rida.entrega e
        JOIN rida.solicitud s ON s.id_solicitud = e.id_solicitud
        LEFT JOIN shared.municipio mun ON mun.id = s.id_municipio
        LEFT JOIN shared.departamento dep ON dep.id = s.id_departamento
        LEFT JOIN rida.cat_modalidad mod ON mod.id_modalidad = s.id_modalidad
        LEFT JOIN rida.evento_rida ev ON ev.id_evento_rida = s.id_evento_rida
        LEFT JOIN edan.edan ed ON ed.id_edan = ev.id_edan
        LEFT JOIN edan.tipo_evento te ON te.id_tipo_evento = ed.id_tipo_evento
        WHERE {where}
        ORDER BY e.fecha_entrega DESC NULLS LAST, e.id_entrega DESC
        {page}
    """, qp)
    for r in rows:
        r["toneladas"] = float(r.get("peso_kg") or 0) / 1000.0
        r["monto_bs"] = float(r.get("valor_bs") or 0)
        r["departamento"] = {
            "id": r.get("id_departamento"),
            "codigo_ine": r.get("departamento_codigo_ine"),
            "nombre": r.get("departamento_nombre"),
        } if r.get("id_departamento") else r.get("departamento_nombre")
        r["municipio"] = {
            "id": r.get("id_municipio"),
            "codigo_ine": r.get("municipio_codigo_ine"),
            "nombre": r.get("municipio_nombre"),
        } if r.get("id_municipio") else r.get("municipio_nombre")
        r["evento"] = {
            "id": r.get("evento_id"),
            "nombre": r.get("evento_nombre"),
        } if r.get("evento_id") else r.get("evento_nombre")
        r["direccion"] = "Dirección General de Emergencias y Auxilio" if r.get("modalidad_codigo") in ("AYUDA_HUMANITARIA","RESPUESTA_RAPIDA_UMEE") else ("Dirección General de Prevención y Reconstrucción" if r.get("modalidad_codigo") in ("REHABILITACION_INSUMOS","REHABILITACION_RECONSTRUCCION") else r.get("modalidad"))
        r["recursos_movilizados"] = r.get("tipo")
    return rows, int(total)


def solicitudes_pendientes(db: Session, f: dict | None = None, limit: int = 100, skip: int = 0, todos: bool = False, incluir_historico: bool = False):
    f = f or {}
    conds = ["s.etapa NOT IN ('ENTREGADA','CERRADA')"]
    params = {}
    if not incluir_historico:
        conds.append("EXISTS (SELECT 1 FROM rida.evento_rida ev JOIN edan.edan ed ON ed.id_edan = ev.id_edan WHERE ev.id_evento_rida = s.id_evento_rida AND ed.id_estado = 3)")
    if f.get("id_departamento") is not None:
        conds.append("s.id_departamento = :id_departamento")
        params["id_departamento"] = f["id_departamento"]
    if f.get("hasta"):
        conds.append("s.fecha_inicio <= :hasta")
        params["hasta"] = f["hasta"]
    where = " AND ".join(conds)
    page = "" if todos else " LIMIT :limit OFFSET :skip"
    qp = {**params, "limit": limit, "skip": skip} if not todos else params
    total = _scalar(db, f"SELECT COUNT(*) FROM rida.solicitud s WHERE {where}", params) or 0

    rows = _rows(db, f"""
        SELECT s.id_solicitud, s.id_departamento, dep.codigo_ine AS departamento_codigo_ine, dep.nombre AS departamento_nombre,
               s.id_municipio, mun.codigo_ine AS municipio_codigo_ine, mun.nombre AS municipio_nombre, s.etapa,
               (SELECT COUNT(DISTINCT f.id_familia) FROM rida.familia f
                JOIN rida.formulario_rida fr ON fr.id_formulario = f.id_formulario
                WHERE fr.id_evento_rida = s.id_evento_rida) AS familias_damnificadas,
               (SELECT COUNT(DISTINCT f.id_edan_localidad) FROM rida.familia f
                JOIN rida.formulario_rida fr ON fr.id_formulario = f.id_formulario
                WHERE fr.id_evento_rida = s.id_evento_rida) AS comunidades
        FROM rida.solicitud s
        LEFT JOIN shared.departamento dep ON dep.id = s.id_departamento
        LEFT JOIN shared.municipio mun ON mun.id = s.id_municipio
        WHERE {where}
        ORDER BY s.fecha_inicio DESC
        {page}
    """, qp)
    # aggregate municipios count
    municipios = _scalar(db, f"SELECT COUNT(DISTINCT id_municipio) FROM rida.solicitud s WHERE {where}", params) or 0
    familias = _scalar(db, f"""
        SELECT COUNT(DISTINCT f.id_familia) FROM rida.familia f
        JOIN rida.formulario_rida fr ON fr.id_formulario = f.id_formulario
        JOIN rida.solicitud s ON s.id_evento_rida = fr.id_evento_rida
        WHERE {where}
    """, params) or 0
    comunidades = _scalar(db, f"""
        SELECT COUNT(DISTINCT f.id_edan_localidad) FROM rida.familia f
        JOIN rida.formulario_rida fr ON fr.id_formulario = f.id_formulario
        JOIN rida.solicitud s ON s.id_evento_rida = fr.id_evento_rida
        WHERE {where}
    """, params) or 0
    summary = {
        "municipios": int(municipios),
        "familias_damnificadas": int(familias),
        "comunidades": int(comunidades),
    }
    for r in rows:
        r["departamento"] = {
            "id": r.get("id_departamento"),
            "codigo_ine": r.get("departamento_codigo_ine"),
            "nombre": r.get("departamento_nombre"),
        } if r.get("id_departamento") else r.get("departamento_nombre")
        r["municipio"] = {
            "id": r.get("id_municipio"),
            "codigo_ine": r.get("municipio_codigo_ine"),
            "nombre": r.get("municipio_nombre"),
        } if r.get("id_municipio") else r.get("municipio_nombre")
    return {"summary": summary, "items": rows, "total": int(total)}


def trazabilidad(db: Session, f: dict | None = None, incluir_historico: bool = False):
    f = f or {}
    # registered families by municipio/depto/evento
    conds = ["fr.id_evento_rida IS NOT NULL"]
    params = {}
    if not incluir_historico:
        conds.append("ed.id_estado = 3")
    if f.get("id_tipo_evento") is not None:
        conds.append("ed.id_tipo_evento = :id_tipo_evento")
        params["id_tipo_evento"] = f["id_tipo_evento"]
    if f.get("desde"):
        conds.append("ed.fecha_evento >= :desde")
        params["desde"] = f["desde"]
    if f.get("hasta"):
        conds.append("ed.fecha_evento <= :hasta")
        params["hasta"] = f["hasta"]
    where = " AND ".join(conds)

    rows = _rows(db, f"""
        SELECT s.id_municipio, mun.codigo_ine AS municipio_codigo_ine, COALESCE(mun.nombre,'') AS municipio_nombre,
               s.id_departamento, dep.codigo_ine AS departamento_codigo_ine, COALESCE(dep.nombre,'') AS departamento_nombre,
               ed.id_tipo_evento AS amenaza_id, COALESCE(te.nombre,'Sin tipo') AS amenaza_nombre,
               COUNT(DISTINCT f.id_familia) AS familias_registradas,
               COUNT(DISTINCT CASE WHEN eb.id_familia IS NOT NULL THEN f.id_familia END) AS familias_atendidas
        FROM rida.familia f
        JOIN rida.formulario_rida fr ON fr.id_formulario = f.id_formulario
        JOIN rida.evento_rida ev ON ev.id_evento_rida = fr.id_evento_rida
        JOIN rida.solicitud s ON s.id_evento_rida = ev.id_evento_rida
        LEFT JOIN rida.entrega_beneficiario eb ON eb.id_familia = f.id_familia
        LEFT JOIN shared.municipio mun ON mun.id = s.id_municipio
        LEFT JOIN shared.departamento dep ON dep.id = s.id_departamento
        LEFT JOIN edan.edan ed ON ed.id_edan = ev.id_edan
        LEFT JOIN edan.tipo_evento te ON te.id_tipo_evento = ed.id_tipo_evento
        WHERE {where}
        GROUP BY s.id_municipio, mun.codigo_ine, s.id_departamento, dep.codigo_ine, ed.id_tipo_evento, mun.nombre, dep.nombre, te.nombre
        ORDER BY dep.nombre, mun.nombre
    """, params)
    for r in rows:
        reg = int(r.get("familias_registradas") or 0)
        at = int(r.get("familias_atendidas") or 0)
        r["municipio"] = {
            "id": r.get("id_municipio"),
            "codigo_ine": r.get("municipio_codigo_ine"),
            "nombre": r.get("municipio_nombre"),
        } if r.get("id_municipio") else r.get("municipio_nombre")
        r["departamento"] = {
            "id": r.get("id_departamento"),
            "codigo_ine": r.get("departamento_codigo_ine"),
            "nombre": r.get("departamento_nombre"),
        } if r.get("id_departamento") else r.get("departamento_nombre")
        r["amenaza"] = {
            "id": r.get("amenaza_id"),
            "nombre": r.get("amenaza_nombre"),
        } if r.get("amenaza_id") else r.get("amenaza_nombre")
        r["porcentaje_cobertura"] = round((at / reg * 100.0) if reg else 0.0, 2)
    return rows


def situacion_nacional(db: Session, f: dict | None = None, incluir_historico: bool = False):
    f = f or {}
    fecha_corte = f.get("fecha_corte") or _fecha_corte(db)
    # afectacion por evento
    if incluir_historico:
        af_where = ""
    else:
        af_where = (" WHERE l.id_edan IS NOT NULL AND EXISTS ("
                    "SELECT 1 FROM edan.edan e WHERE e.id_edan = l.id_edan AND e.id_estado = 3)")
    af = _rows(db, f"""
        SELECT te.id_tipo_evento AS evento_id, te.nombre AS evento_nombre,
               COUNT(DISTINCT l.id_municipio) AS municipios,
               COALESCE(SUM(l.total_familias_afectadas),0) AS familias_afectadas,
               COALESCE(SUM(l.total_familias_damnificadas),0) AS familias_damnificadas
        FROM edan.edan_localidades l
        LEFT JOIN edan.tipo_evento te ON te.id_tipo_evento = l.id_tipo_evento
        {af_where}
        GROUP BY te.id_tipo_evento, te.nombre ORDER BY te.nombre
    """)
    decl = _rows(db, "SELECT nivel, tipo, COUNT(*) AS cantidad FROM ond.v_declaratorias GROUP BY nivel, tipo")
    for r in af:
        r["evento"] = {
            "id": r.get("evento_id"),
            "nombre": r.get("evento_nombre"),
        } if r.get("evento_id") else r.get("evento_nombre")
    atn = atenciones_resumen(db, {"desde": None, "hasta": None})
    return {
        "fecha_corte": fecha_corte,
        "afectacion_por_evento": af,
        "declaratorias": decl,
        "atenciones": atn,
        "umee_efectivos": None,
        "focos_calor_referencia": None,
        "fuente": "EDAN + Repositorio + RIDA (OND)",
    }


def proyeccion_riesgo(db: Session, f: dict | None = None, limit: int = 100, skip: int = 0, todos: bool = False):
    f = f or {}
    # recurrence: count events by municipality from EDAN
    params = {}
    conds = []
    if f.get("id_tipo_evento") is not None:
        conds.append("l.id_tipo_evento = :id_tipo_evento")
        params["id_tipo_evento"] = f["id_tipo_evento"]
    where = (" WHERE " + " AND ".join(conds)) if conds else ""
    page = "" if todos else " LIMIT :limit OFFSET :skip"
    qp = {**params, "limit": limit, "skip": skip} if not todos else params
    rows = _rows(db, f"""
        SELECT m.id AS id_municipio, m.codigo_ine AS municipio_codigo_ine, m.nombre AS municipio_nombre,
               d.id AS id_departamento, d.codigo_ine AS departamento_codigo_ine, d.nombre AS departamento_nombre,
               COUNT(*) AS recurrencia_eventos
        FROM edan.edan_localidades l
        LEFT JOIN shared.municipio m ON m.id = l.id_municipio
        LEFT JOIN shared.departamento d ON d.id = l.id_departamento
        {where}
        GROUP BY m.id, m.codigo_ine, m.nombre, d.id, d.codigo_ine, d.nombre
        ORDER BY recurrencia_eventos DESC
        {page}
    """, qp)
    total = _scalar(db, f"SELECT COUNT(DISTINCT l.id_municipio) FROM edan.edan_localidades l {where}", params) or 0
    for r in rows:
        rec = int(r.get("recurrencia_eventos") or 0)
        r["municipio"] = {
            "id": r.get("id_municipio"),
            "codigo_ine": r.get("municipio_codigo_ine"),
            "nombre": r.get("municipio_nombre"),
        }
        r["departamento"] = {
            "id": r.get("id_departamento"),
            "codigo_ine": r.get("departamento_codigo_ine"),
            "nombre": r.get("departamento_nombre"),
        } if r.get("id_departamento") else r.get("departamento_nombre")
        r["nivel_riesgo"] = "alto" if rec >= 5 else ("medio" if rec >= 2 else "bajo")
        r["trimestre"] = f.get("trimestre")
        r["senamhi_disponible"] = False
    return rows, int(total)


def auditoria_inconsistentes(db: Session, f: dict | None = None, limit: int = 100, skip: int = 0, todos: bool = False):
    f = f or {}
    # from import log
    params = {}
    conds = []
    if f.get("id_tipo_evento") is not None:
        conds.append("TRUE")
    where = (" WHERE " + " AND ".join(conds)) if conds else ""
    rows = _rows(db, "SELECT id_importacion, fecha_importacion, filas_insertadas, filas_actualizadas, filas_omitidas, errores, detalle FROM edan.edan_importacion_log ORDER BY fecha_importacion DESC", {})
    out = []
    for r in rows:
        det = r.get("detalle") or []
        if isinstance(det, str):
            import json
            try:
                det = json.loads(det)
            except Exception:
                det = []
        for item in (det if isinstance(det, list) else []):
            out.append({
                "id_importacion": r.get("id_importacion"),
                "fecha_importacion": str(r.get("fecha_importacion")) if r.get("fecha_importacion") else None,
                "fila_origen": item.get("fila") if isinstance(item, dict) else None,
                "motivo": item.get("motivo") if isinstance(item, dict) else str(item),
                "fuente": "edan_importacion_log",
            })
    # additional rule-based detection on edan_localidades
    w, p = _where_localidades(f)
    bad = _rows(db, f"""
        SELECT l.id_edan_localidad, l.origen_id, l.procedencia, l.id_municipio,
               l.total_familias_afectadas, l.total_familias_damnificadas
        FROM edan.edan_localidades l
        {w}
        AND (l.total_familias_afectadas < 0 OR l.total_familias_damnificadas < 0)
        LIMIT 500
    """, p) if w else _rows(db, """
        SELECT l.id_edan_localidad, l.origen_id, l.procedencia, l.id_municipio,
               l.total_familias_afectadas, l.total_familias_damnificadas
        FROM edan.edan_localidades l
        WHERE (l.total_familias_afectadas < 0 OR l.total_familias_damnificadas < 0)
        LIMIT 500
    """, p)
    for r in bad:
        out.append({
            "id_edan_localidad": r.get("id_edan_localidad"),
            "origen_id": r.get("origen_id"),
            "procedencia": r.get("procedencia"),
            "motivo": "valor negativo en familias",
            "fuente": "edan_localidades",
        })
    # hectareas iguales al ganado por copia (sospechoso)
    if w.strip():
        susp_sql = f"""
            SELECT a.id_edan_localidad, a.hectareas_afectadas, p.animales_afectados
            FROM edan.edan_localidades_danos_agricultura a
            JOIN edan.edan_localidades_danos_pecuario p ON p.id_edan_localidad = a.id_edan_localidad
            JOIN edan.edan_localidades l ON l.id_edan_localidad = a.id_edan_localidad
            {w}
            AND a.hectareas_afectadas IS NOT NULL AND p.animales_afectados IS NOT NULL
            AND a.hectareas_afectadas = p.animales_afectados
            LIMIT 500
        """
    else:
        susp_sql = """
            SELECT a.id_edan_localidad, a.hectareas_afectadas, p.animales_afectados
            FROM edan.edan_localidades_danos_agricultura a
            JOIN edan.edan_localidades_danos_pecuario p ON p.id_edan_localidad = a.id_edan_localidad
            JOIN edan.edan_localidades l ON l.id_edan_localidad = a.id_edan_localidad
            WHERE a.hectareas_afectadas IS NOT NULL AND p.animales_afectados IS NOT NULL
            AND a.hectareas_afectadas = p.animales_afectados
            LIMIT 500
        """
    susp = _rows(db, susp_sql, p)
    for r in susp:
        out.append({
            "id_edan_localidad": r.get("id_edan_localidad"),
            "motivo": "hectareas_afectadas igual a animales_afectados (posible copia)",
            "fuente": "edan_localidades_danos_agricultura",
        })
    # paginate
    total = len(out)
    if not todos:
        out = out[skip:skip + limit]
    return out, total


def cortes(db: Session, f: dict | None = None, limit: int = 100, skip: int = 0, todos: bool = False):
    f = f or {}
    conds = []
    params = {}
    if f.get("id_tipo_evento") is not None:
        conds.append("id_tipo_evento = :id_tipo_evento")
        params["id_tipo_evento"] = f["id_tipo_evento"]
    if f.get("desde"):
        conds.append("fecha_corte >= :desde")
        params["desde"] = f["desde"]
    if f.get("hasta"):
        conds.append("fecha_corte <= :hasta")
        params["hasta"] = f["hasta"]
    where = (" WHERE " + " AND ".join(conds)) if conds else ""
    page = "" if todos else " LIMIT :limit OFFSET :skip"
    qp = {**params, "limit": limit, "skip": skip} if not todos else params
    total = _scalar(db, f"SELECT COUNT(*) FROM ond.corte_publicado{where}", params) or 0
    rows = _rows(db, f"""
        SELECT id_corte, fecha_corte, id_tipo_evento, cifras, fuente, fecha_publicacion
        FROM ond.corte_publicado
        {where}
        ORDER BY fecha_corte DESC, id_corte DESC
        {page}
    """, qp)
    return rows, int(total)
