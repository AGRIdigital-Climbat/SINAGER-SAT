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
            "SELECT 1 FROM edan.edan e WHERE e.id_edan = l.id_edan AND e.id_estado IN (3, 5))")
    if where.strip():
        return where + " AND " + cond
    return " WHERE " + cond


def _fecha_corte(db: Session) -> str:
    v = _scalar(db, "SELECT MAX(fecha_modificacion) FROM edan.edan_localidades")
    if v is None:
        v = _scalar(db, "SELECT MAX(fecha_llenado) FROM edan.edan_localidades")
    return str(v) if v is not None else None


def _decl_where(f: dict | None, incluir_historico: bool = False) -> tuple[str, dict]:
    f = f or {}
    conds = []
    params = {}
    if not incluir_historico:
        conds.append(
            "dc.id_edan IS NOT NULL AND EXISTS ("
            "SELECT 1 FROM edan.edan e WHERE e.id_edan = dc.id_edan AND e.id_estado IN (3, 5))")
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
    dw, dp = _decl_where(f, incluir_historico)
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
    dw, dp = _decl_where(f, incluir_historico)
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

    dw, dp = _decl_where(f, incluir_historico)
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

DECLARATORIA_TIPOS_CODIGOS = (
    "declaratoria_emergencia",
    "declaratoria_desastre",
    "declaratoria_emergencia_departamental",
    "declaratoria_desastre_departamental",
)

DECLARATORIA_TIPOS_PUBLICOS = set(DECLARATORIA_TIPOS_CODIGOS)


def _doc_urls(id_documento, tipo_codigo=None):
    if not id_documento:
        return None
    base = f"/api/v2/repositorio/documentos/{int(id_documento)}"
    # Descarga publica solo para los 4 tipos de declaratoria; el resto mantiene auth.
    if tipo_codigo in DECLARATORIA_TIPOS_PUBLICOS:
        url_descarga = f"/api/v2/publico/repositorio/documentos/{int(id_documento)}/descargar"
    else:
        url_descarga = f"{base}/descargar"
    return {
        "id_documento": int(id_documento),
        "url_detalle": base,
        "url_descarga": url_descarga,
    }


def declaratorias(db: Session, f: dict | None = None, limit: int = 100, skip: int = 0, todos: bool = False,
                  incluir_historico: bool = False):
    f = f or {}
    dw, dp = _decl_where(f, incluir_historico)
    page = "" if todos else " LIMIT :limit OFFSET :skip"
    qp = {**dp, "limit": limit, "skip": skip} if not todos else dp
    total = _scalar(db, f"SELECT COUNT(*) FROM ond.v_declaratorias dc WHERE {dw}", dp) or 0
    rows = _rows(db, f"""
        SELECT dc.id_documento, dc.nivel, dc.tipo, dc.fecha_promulgacion,
               dc.nombre_documento, dc.codigo_documento, dc.id_departamento,
               dc.departamento, dc.id_municipio, dc.municipio, dc.codigo_ine_municipio,
               dc.id_edan, dc.id_evento_rida, dc.id_tipo_evento, dc.evento, dc.multievento,
               dc.origen, dc.codigo_edan, dc.id_estado, dc.estado_edan,
               dc.id_tipo_documento, dc.tipo_documento_codigo, dc.tipo_documento_nombre
        FROM ond.v_declaratorias dc
        WHERE {dw}
        ORDER BY dc.fecha_promulgacion DESC NULLS LAST, dc.id_documento DESC
        {page}
    """, qp)
    out = []
    for r in rows:
        id_documento = r.get("id_documento")
        out.append({
            "id_documento": id_documento,
            "id_tipo_documento": r.get("id_tipo_documento"),
            "tipo_documento_codigo": r.get("tipo_documento_codigo"),
            "tipo_documento_nombre": r.get("tipo_documento_nombre"),
            "nivel": r.get("nivel"),
            "tipo": r.get("tipo"),
            "numero_ley_decreto": r.get("codigo_documento") or r.get("nombre_documento"),
            "fecha_promulgacion": str(r.get("fecha_promulgacion")) if r.get("fecha_promulgacion") else None,
            "fecha_publicacion": str(r.get("fecha_promulgacion")) if r.get("fecha_promulgacion") else None,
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
            "id_edan": r.get("id_edan"),
            "id_evento_rida": r.get("id_evento_rida"),
            "codigo_edan": r.get("codigo_edan"),
            "id_estado": r.get("id_estado"),
            "estado_edan": r.get("estado_edan"),
            "origen": r.get("origen"),
            "documento": _doc_urls(id_documento, r.get("tipo_documento_codigo")),
            "fuente": "Repositorio (OND)",
        })
    return out, int(total)


def declaratorias_catalogo_tipos(db: Session, f: dict | None = None, incluir_historico: bool = False):
    f = f or {}
    dw, dp = _decl_where(f, incluir_historico)
    rows = _rows(db, f"""
        SELECT td.id_tipo_documento, td.codigo, td.nombre, td.descripcion, td.orden, td.activo,
               COALESCE(c.cantidad, 0) AS cantidad
        FROM repositorio.tipo_documento td
        LEFT JOIN (
            SELECT dc.id_tipo_documento, COUNT(*)::int AS cantidad
            FROM ond.v_declaratorias dc
            WHERE {dw}
            GROUP BY dc.id_tipo_documento
        ) c ON c.id_tipo_documento = td.id_tipo_documento
        WHERE td.codigo IN :codigos
        ORDER BY td.orden, td.nombre
    """, {**dp, "codigos": DECLARATORIA_TIPOS_CODIGOS})
    out = []
    for r in rows:
        out.append({
            "id_tipo_documento": r.get("id_tipo_documento"),
            "codigo": r.get("codigo"),
            "nombre": r.get("nombre"),
            "descripcion": r.get("descripcion"),
            "orden": r.get("orden"),
            "activo": bool(r.get("activo")),
            "cantidad": int(r.get("cantidad") or 0),
        })
    return out


def atenciones_resumen(db: Session, f: dict | None = None, incluir_historico: bool = False):
    f = f or {}
    # build filters on rida
    conds = ["s.id_evento_rida IS NOT NULL"]
    params = {}
    if not incluir_historico:
        conds.append("ev.id_edan IS NOT NULL AND ed.id_estado IN (3, 5)")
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
        conds.append("ev.id_edan IS NOT NULL AND ed.id_estado IN (3, 5)")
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
        conds.append("EXISTS (SELECT 1 FROM rida.evento_rida ev JOIN edan.edan ed ON ed.id_edan = ev.id_edan WHERE ev.id_evento_rida = s.id_evento_rida AND ed.id_estado IN (3, 5))")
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
        conds.append("ed.id_estado IN (3, 5)")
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
                    "SELECT 1 FROM edan.edan e WHERE e.id_edan = l.id_edan AND e.id_estado IN (3, 5))")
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
    dw, dp = _decl_where(f, incluir_historico)
    decl = _rows(db, f"""
        SELECT nivel, tipo, COUNT(*) AS cantidad
        FROM ond.v_declaratorias dc
        WHERE {dw}
        GROUP BY nivel, tipo
    """, dp)
    for r in af:
        r["evento"] = {
            "id": r.get("evento_id"),
            "nombre": r.get("evento_nombre"),
        } if r.get("evento_id") else r.get("evento_nombre")
    atn = atenciones_resumen(db, {"desde": None, "hasta": None}, incluir_historico=incluir_historico)
    return {
        "fecha_corte": fecha_corte,
        "afectacion_por_evento": af,
        "declaratorias": decl,
        "atenciones": atn,
        "umee_efectivos": None,
        "focos_calor_referencia": None,
        "fuente": "EDAN + Repositorio + RIDA (OND)",
    }


def proyeccion_riesgo(db: Session, f: dict | None = None, limit: int = 100, skip: int = 0, todos: bool = False,
                      incluir_historico: bool = False):
    f = f or {}
    # recurrence: count events by municipality from EDAN
    params = {}
    conds = []
    if f.get("id_tipo_evento") is not None:
        conds.append("l.id_tipo_evento = :id_tipo_evento")
        params["id_tipo_evento"] = f["id_tipo_evento"]
    where = (" WHERE " + " AND ".join(conds)) if conds else ""
    where = _apply_legal(where, incluir_historico)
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


def auditoria_inconsistentes(db: Session, f: dict | None = None, limit: int = 100, skip: int = 0, todos: bool = False,
                             incluir_historico: bool = False):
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
    w = _apply_legal(w, incluir_historico)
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


def cortes(db: Session, f: dict | None = None, limit: int = 100, skip: int = 0, todos: bool = False,
           incluir_historico: bool = False):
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


def _rida_where(f: dict | None = None, incluir_historico: bool = False, alias: str = "s"):
    f = f or {}
    conds = [f"{alias}.id_evento_rida IS NOT NULL"]
    params = {}
    if not incluir_historico:
        conds.append(f"EXISTS (SELECT 1 FROM rida.evento_rida ev JOIN edan.edan ed ON ed.id_edan = ev.id_edan WHERE ev.id_evento_rida = {alias}.id_evento_rida AND ed.id_estado IN (3, 5))")
    if f.get("id_departamento") is not None:
        conds.append(f"{alias}.id_departamento = :id_departamento")
        params["id_departamento"] = f["id_departamento"]
    if f.get("id_municipio") is not None:
        conds.append(f"{alias}.id_municipio = :id_municipio")
        params["id_municipio"] = f["id_municipio"]
    if f.get("id_modalidad") is not None:
        conds.append(f"{alias}.id_modalidad = :id_modalidad")
        params["id_modalidad"] = f["id_modalidad"]
    if f.get("motor") is not None:
        conds.append("EXISTS (SELECT 1 FROM rida.workflow_definicion wd WHERE wd.id_modalidad = {}.id_modalidad AND wd.codigo = :motor)".format(alias))
        params["motor"] = f["motor"]
    if f.get("etapa") is not None:
        conds.append(f"{alias}.etapa = :etapa")
        params["etapa"] = f["etapa"]
    if f.get("id_tipo_evento") is not None:
        conds.append("ed.id_tipo_evento = :id_tipo_evento")
        params["id_tipo_evento"] = f["id_tipo_evento"]
    if f.get("desde"):
        conds.append("ed.fecha_evento >= :desde")
        params["desde"] = f["desde"]
    if f.get("hasta"):
        conds.append("ed.fecha_evento <= :hasta")
        params["hasta"] = f["hasta"]
    return " AND ".join(conds), params


def _evento_aprobado_exists(evento_expr: str, incluir_historico: bool) -> str | None:
    if incluir_historico:
        return None
    return (
        "EXISTS (SELECT 1 FROM rida.evento_rida ev "
        "JOIN edan.edan ed ON ed.id_edan = ev.id_edan "
        f"WHERE ev.id_evento_rida = {evento_expr} AND ed.id_estado IN (3, 5))"
    )


def rida_kpi(db: Session, f: dict | None = None, incluir_historico: bool = False):
    f = f or {}
    where, params = _rida_where(f, incluir_historico=incluir_historico, alias="s")

    base = _rows(db, f"""
        SELECT
            COUNT(DISTINCT ev.id_evento_rida) AS eventos_rida,
            COUNT(DISTINCT s.id_solicitud) AS solicitudes,
            COUNT(DISTINCT s.id_municipio) AS municipios,
            COUNT(DISTINCT s.id_departamento) AS departamentos
        FROM rida.solicitud s
        LEFT JOIN rida.evento_rida ev ON ev.id_evento_rida = s.id_evento_rida
        LEFT JOIN edan.edan ed ON ed.id_edan = ev.id_edan
        LEFT JOIN rida.cat_modalidad mod ON mod.id_modalidad = s.id_modalidad
        WHERE {where}
    """, params)
    b = base[0] if base else {}

    por_etapa = _rows(db, f"""
        SELECT s.etapa, COUNT(*) AS cantidad
        FROM rida.solicitud s
        LEFT JOIN rida.evento_rida ev ON ev.id_evento_rida = s.id_evento_rida
        LEFT JOIN edan.edan ed ON ed.id_edan = ev.id_edan
        LEFT JOIN rida.cat_modalidad mod ON mod.id_modalidad = s.id_modalidad
        WHERE {where}
        GROUP BY s.etapa ORDER BY s.etapa
    """, params)

    por_modalidad = _rows(db, f"""
        SELECT mod.codigo AS motor, mod.nombre AS modalidad, COUNT(*) AS cantidad
        FROM rida.solicitud s
        LEFT JOIN rida.evento_rida ev ON ev.id_evento_rida = s.id_evento_rida
        LEFT JOIN edan.edan ed ON ed.id_edan = ev.id_edan
        LEFT JOIN rida.cat_modalidad mod ON mod.id_modalidad = s.id_modalidad
        WHERE {where}
        GROUP BY mod.codigo, mod.nombre ORDER BY mod.codigo
    """, params)

    familias_registradas = _scalar(db, f"""
        SELECT COUNT(DISTINCT f.id_familia)
        FROM rida.familia f
        JOIN rida.formulario_rida fr ON fr.id_formulario = f.id_formulario
        WHERE fr.id_evento_rida IN (
            SELECT DISTINCT s.id_evento_rida
            FROM rida.solicitud s
            LEFT JOIN rida.evento_rida ev ON ev.id_evento_rida = s.id_evento_rida
            LEFT JOIN edan.edan ed ON ed.id_edan = ev.id_edan
            LEFT JOIN rida.cat_modalidad mod ON mod.id_modalidad = s.id_modalidad
            WHERE {where}
        )
    """, params) or 0

    conds_entrega = [f"e.id_solicitud IN (SELECT s.id_solicitud FROM rida.solicitud s LEFT JOIN rida.evento_rida ev ON ev.id_evento_rida = s.id_evento_rida LEFT JOIN edan.edan ed ON ed.id_edan = ev.id_edan LEFT JOIN rida.cat_modalidad mod ON mod.id_modalidad = s.id_modalidad WHERE {where})"]
    where_entrega = " AND ".join(conds_entrega)
    entregas = _scalar(db, f"SELECT COUNT(DISTINCT e.id_entrega) FROM rida.entrega e WHERE {where_entrega}", params) or 0
    peso_valor = _rows(db, f"""
        SELECT COALESCE(SUM(edet.peso_kg),0) AS peso_kg, COALESCE(SUM(edet.valor_bs),0) AS valor_bs
        FROM rida.entrega_detalle edet
        JOIN rida.entrega e ON e.id_entrega = edet.id_entrega
        WHERE {where_entrega}
    """, params)
    pv = peso_valor[0] if peso_valor else {}

    familias_atendidas = _scalar(db, f"""
        SELECT COUNT(DISTINCT eb.id_familia)
        FROM rida.entrega_beneficiario eb
        JOIN rida.entrega e ON e.id_entrega = eb.id_entrega
        WHERE {where_entrega}
    """, params) or 0

    solicitud_ids_where = f"""
        SELECT s.id_solicitud
        FROM rida.solicitud s
        LEFT JOIN rida.evento_rida ev ON ev.id_evento_rida = s.id_evento_rida
        LEFT JOIN edan.edan ed ON ed.id_edan = ev.id_edan
        LEFT JOIN rida.cat_modalidad mod ON mod.id_modalidad = s.id_modalidad
        WHERE {where}
    """
    evidencia = _rows(db, f"""
        SELECT COUNT(*) AS entregas_familia,
               COUNT(*) FILTER (WHERE cumple_evidencia) AS entregas_con_evidencia,
               COUNT(*) FILTER (WHERE NOT cumple_evidencia) AS entregas_sin_evidencia,
               COUNT(*) FILTER (WHERE fuente = 'OFFLINE') AS entregas_offline,
               COUNT(*) FILTER (WHERE tipo_entrega = 'AYUDA_HUMANITARIA') AS entregas_ayuda,
               COUNT(*) FILTER (WHERE tipo_entrega = 'INSUMOS_REHABILITACION') AS entregas_rehabilitacion,
               COUNT(*) FILTER (WHERE id_acta_entrega IS NOT NULL) AS entregas_con_acta
        FROM rida.v_entrega_evidencia_cumplimiento
        WHERE id_solicitud IN ({solicitud_ids_where})
    """, params)
    ev = evidencia[0] if evidencia else {}
    evidencias_pendientes = _scalar(db, f"""
        SELECT COUNT(*)
        FROM rida.entrega_evidencia
        WHERE id_solicitud IN ({solicitud_ids_where.replace('s.id_solicitud', 'e.id_solicitud')})
    """, params) if False else _scalar(db, f"""
        SELECT COUNT(*)
        FROM rida.entrega_evidencia ee
        WHERE ee.sync_status IN ('PENDIENTE', 'SUBIENDO', 'ERROR')
          AND ee.id_entrega IN (SELECT e.id_entrega FROM rida.entrega e WHERE {where_entrega})
    """, params) or 0
    pecosas_rehab = _scalar(db, f"""
        SELECT COUNT(*)
        FROM rida.entrega e
        WHERE {where_entrega} AND e.tipo = 'INSUMOS_REHABILITACION'
    """, params) or 0

    stock_params = {"id_departamento": f.get("id_departamento"), "id_municipio": f.get("id_municipio")}
    stock = _scalar(db, """
        SELECT COALESCE(SUM(st.cantidad_disponible),0)
        FROM rida.almacen_stock st
        JOIN rida.almacen a ON a.id_almacen = st.id_almacen
        WHERE (:id_departamento IS NULL OR a.id_departamento = :id_departamento)
          AND (:id_municipio IS NULL OR a.id_municipio = :id_municipio)
    """, stock_params) or 0

    procesos = _rows(db, f"""
        SELECT s.etapa, COUNT(*) AS cantidad
        FROM rida.solicitud s
        LEFT JOIN rida.evento_rida ev ON ev.id_evento_rida = s.id_evento_rida
        LEFT JOIN edan.edan ed ON ed.id_edan = ev.id_edan
        LEFT JOIN rida.cat_modalidad mod ON mod.id_modalidad = s.id_modalidad
        WHERE {where}
        GROUP BY s.etapa ORDER BY s.etapa
    """, params)

    return {
        "eventos_rida": int(b.get("eventos_rida") or 0),
        "solicitudes": int(b.get("solicitudes") or 0),
        "municipios": int(b.get("municipios") or 0),
        "departamentos": int(b.get("departamentos") or 0),
        "familias_registradas": int(familias_registradas),
        "familias_atendidas": int(familias_atendidas),
        "entregas": int(entregas),
        "peso_kg": float(pv.get("peso_kg") or 0),
        "toneladas": float(pv.get("peso_kg") or 0) / 1000.0,
        "valor_bs": float(pv.get("valor_bs") or 0),
        "stock_disponible": float(stock),
        "entregas_familia": int(ev.get("entregas_familia") or 0),
        "entregas_con_evidencia": int(ev.get("entregas_con_evidencia") or 0),
        "entregas_sin_evidencia": int(ev.get("entregas_sin_evidencia") or 0),
        "entregas_offline": int(ev.get("entregas_offline") or 0),
        "entregas_con_acta": int(ev.get("entregas_con_acta") or 0),
        "evidencias_pendientes_sync": int(evidencias_pendientes),
        "pecosas_rehabilitacion": int(pecosas_rehab),
        "por_etapa": por_etapa,
        "por_modalidad": por_modalidad,
        "procesos_por_etapa": procesos,
    }


def rida_solicitudes(db: Session, f: dict | None = None, limit: int = 100, skip: int = 0, todos: bool = False, incluir_historico: bool = False):
    f = f or {}
    where, params = _rida_where(f, incluir_historico=incluir_historico, alias="s")
    page = "" if todos else " LIMIT :limit OFFSET :skip"
    qp = {**params, "limit": limit, "skip": skip} if not todos else params
    total = _scalar(db, f"""
        SELECT COUNT(*) FROM rida.solicitud s
        LEFT JOIN rida.evento_rida ev ON ev.id_evento_rida = s.id_evento_rida
        LEFT JOIN edan.edan ed ON ed.id_edan = ev.id_edan
        LEFT JOIN rida.cat_modalidad mod ON mod.id_modalidad = s.id_modalidad
        WHERE {where}
    """, params) or 0

    rows = _rows(db, f"""
        SELECT s.id_solicitud, s.id_evento_rida, ev.codigo AS codigo_rida, s.id_modalidad,
               mod.codigo AS modalidad_codigo, mod.nombre AS modalidad, s.etapa,
               s.id_municipio, mun.nombre AS municipio_nombre, mun.codigo_ine AS municipio_codigo_ine,
               s.id_departamento, dep.nombre AS departamento_nombre, dep.codigo_ine AS departamento_codigo_ine,
               s.fecha_inicio, s.fecha_cierre, s.observaciones,
               (SELECT COUNT(*) FROM rida.solicitud_documento sd WHERE sd.id_solicitud = s.id_solicitud) AS documentos
        FROM rida.solicitud s
        LEFT JOIN rida.evento_rida ev ON ev.id_evento_rida = s.id_evento_rida
        LEFT JOIN edan.edan ed ON ed.id_edan = ev.id_edan
        LEFT JOIN rida.cat_modalidad mod ON mod.id_modalidad = s.id_modalidad
        LEFT JOIN shared.municipio mun ON mun.id = s.id_municipio
        LEFT JOIN shared.departamento dep ON dep.id = s.id_departamento
        WHERE {where}
        ORDER BY s.id_solicitud DESC
        {page}
    """, qp)

    from ..motor_aprobacion import service as _ms
    for r in rows:
        r["motor"] = _ms.motor_code_por_modalidad(r["id_modalidad"])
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
        r["estado_global"] = _ms.estado_global_proceso(db, r["id_solicitud"], r.get("motor"), r.get("etapa"))
        r["direccion"] = "Dirección General de Emergencias y Auxilio" if r.get("motor") in ("AYUDA_HUMANITARIA", "RESPUESTA_INMEDIATA") else ("Dirección General de Prevención y Reconstrucción" if r.get("motor") in ("REHABILITACION_INSUMOS", "REHABILITACION_RECONSTRUCCION") else r.get("modalidad"))
    return rows, int(total)


def rida_procesos(db: Session, f: dict | None = None, incluir_historico: bool = False):
    rows, _ = rida_solicitudes(db, f, limit=10000, skip=0, todos=True, incluir_historico=incluir_historico)
    grouped = {}
    for r in rows:
        key = (r.get("motor"), r.get("etapa"), r.get("estado_global"))
        g = grouped.setdefault(key, {"motor": key[0], "etapa": key[1], "estado_global": key[2], "cantidad": 0})
        g["cantidad"] += 1
    return sorted(grouped.values(), key=lambda x: (str(x["motor"]), str(x["etapa"]), str(x["estado_global"])))


def rida_stock(db: Session, f: dict | None = None, limit: int = 100, skip: int = 0, todos: bool = False,
               incluir_historico: bool = False):
    f = f or {}
    conds = ["1=1"]
    params = {}
    if f.get("id_almacen") is not None:
        conds.append("st.id_almacen = :id_almacen")
        params["id_almacen"] = f["id_almacen"]
    if f.get("id_articulo") is not None:
        conds.append("st.id_articulo = :id_articulo")
        params["id_articulo"] = f["id_articulo"]
    if f.get("id_departamento") is not None:
        conds.append("a.id_departamento = :id_departamento")
        params["id_departamento"] = f["id_departamento"]
    if f.get("id_municipio") is not None:
        conds.append("a.id_municipio = :id_municipio")
        params["id_municipio"] = f["id_municipio"]
    where = " AND ".join(conds)
    page = "" if todos else " LIMIT :limit OFFSET :skip"
    qp = {**params, "limit": limit, "skip": skip} if not todos else params
    total = _scalar(db, f"""
        SELECT COUNT(*) FROM rida.almacen_stock st
        JOIN rida.almacen a ON a.id_almacen = st.id_almacen
        WHERE {where}
    """, params) or 0
    rows = _rows(db, f"""
        SELECT st.id_stock, st.id_almacen, a.codigo AS almacen_codigo, a.nombre AS almacen_nombre,
               a.id_departamento, a.id_municipio, st.id_articulo, art.nombre AS articulo_nombre,
               st.lote, st.fecha_vencimiento, st.cantidad_disponible, st.costo_referencia_bs,
               st.fecha_ultima_actualizacion
        FROM rida.almacen_stock st
        JOIN rida.almacen a ON a.id_almacen = st.id_almacen
        LEFT JOIN rida.cat_articulo art ON art.id_articulo = st.id_articulo
        WHERE {where}
        ORDER BY a.id_almacen, st.id_articulo, st.fecha_vencimiento NULLS LAST
        {page}
    """, qp)
    for r in rows:
        r["toneladas"] = float(r.get("cantidad_disponible") or 0) / 1000.0
    return rows, int(total)


def rida_cobertura(db: Session, f: dict | None = None, incluir_historico: bool = False):
    f = f or {}
    where, params = _rida_where(f, incluir_historico=incluir_historico, alias="s")
    reg = _rows(db, f"""
        SELECT s.id_departamento, s.id_municipio, dep.nombre AS departamento_nombre, mun.nombre AS municipio_nombre,
               COUNT(DISTINCT f.id_familia) AS familias_registradas
        FROM rida.familia f
        JOIN rida.formulario_rida fr ON fr.id_formulario = f.id_formulario
        JOIN rida.solicitud s ON s.id_evento_rida = fr.id_evento_rida
        LEFT JOIN rida.evento_rida ev ON ev.id_evento_rida = s.id_evento_rida
        LEFT JOIN edan.edan ed ON ed.id_edan = ev.id_edan
        LEFT JOIN rida.cat_modalidad mod ON mod.id_modalidad = s.id_modalidad
        LEFT JOIN shared.departamento dep ON dep.id = s.id_departamento
        LEFT JOIN shared.municipio mun ON mun.id = s.id_municipio
        WHERE {where}
        GROUP BY s.id_departamento, s.id_municipio, dep.nombre, mun.nombre
        ORDER BY dep.nombre, mun.nombre
    """, params)

    att_where = where.replace("s.id_evento_rida IS NOT NULL", "e.id_solicitud IS NOT NULL")
    # Build attended aggregation from entregas of filtered solicitudes.
    att = _rows(db, f"""
        SELECT s.id_departamento, s.id_municipio,
               COUNT(DISTINCT eb.id_familia) AS familias_atendidas
        FROM rida.entrega e
        JOIN rida.solicitud s ON s.id_solicitud = e.id_solicitud
        LEFT JOIN rida.evento_rida ev ON ev.id_evento_rida = s.id_evento_rida
        LEFT JOIN edan.edan ed ON ed.id_edan = ev.id_edan
        LEFT JOIN rida.cat_modalidad mod ON mod.id_modalidad = s.id_modalidad
        LEFT JOIN rida.entrega_beneficiario eb ON eb.id_entrega = e.id_entrega
        WHERE {where}
        GROUP BY s.id_departamento, s.id_municipio
    """, params)

    att_map = {(r.get("id_departamento"), r.get("id_municipio")): int(r.get("familias_atendidas") or 0) for r in att}
    for r in reg:
        at = att_map.get((r.get("id_departamento"), r.get("id_municipio")), 0)
        reg_count = int(r.get("familias_registradas") or 0)
        r["familias_atendidas"] = at
        r["porcentaje_cobertura"] = round((at / reg_count * 100.0) if reg_count else 0.0, 2)
        r["departamento"] = r.get("departamento_nombre")
        r["municipio"] = r.get("municipio_nombre")
    return reg


def rida_trazabilidad(db: Session, f: dict | None = None, incluir_historico: bool = False):
    f = f or {}
    where, params = _rida_where(f, incluir_historico=incluir_historico, alias="s")
    rows = _rows(db, f"""
        SELECT s.id_departamento, dep.codigo_ine AS departamento_codigo_ine, COALESCE(dep.nombre,'') AS departamento_nombre,
               s.id_municipio, mun.codigo_ine AS municipio_codigo_ine, COALESCE(mun.nombre,'') AS municipio_nombre,
               ed.id_tipo_evento AS amenaza_id, COALESCE(te.nombre,'Sin tipo') AS amenaza_nombre,
               COUNT(DISTINCT f.id_familia) AS familias_registradas,
               COUNT(DISTINCT CASE WHEN eb.id_familia IS NOT NULL THEN f.id_familia END) AS familias_atendidas
        FROM rida.familia f
        JOIN rida.formulario_rida fr ON fr.id_formulario = f.id_formulario
        JOIN rida.evento_rida ev ON ev.id_evento_rida = fr.id_evento_rida
        JOIN rida.solicitud s ON s.id_evento_rida = ev.id_evento_rida
        LEFT JOIN rida.entrega e ON e.id_solicitud = s.id_solicitud
        LEFT JOIN rida.entrega_beneficiario eb ON eb.id_entrega = e.id_entrega AND eb.id_familia = f.id_familia
        LEFT JOIN shared.municipio mun ON mun.id = s.id_municipio
        LEFT JOIN shared.departamento dep ON dep.id = s.id_departamento
        LEFT JOIN edan.edan ed ON ed.id_edan = ev.id_edan
        LEFT JOIN edan.tipo_evento te ON te.id_tipo_evento = ed.id_tipo_evento
        WHERE {where}
        GROUP BY s.id_departamento, dep.codigo_ine, s.id_municipio, mun.codigo_ine, ed.id_tipo_evento, dep.nombre, mun.nombre, te.nombre
        ORDER BY dep.nombre, mun.nombre, te.nombre
    """, params)
    for r in rows:
        reg = int(r.get("familias_registradas") or 0)
        at = int(r.get("familias_atendidas") or 0)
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
        r["amenaza"] = {
            "id": r.get("amenaza_id"),
            "nombre": r.get("amenaza_nombre"),
        } if r.get("amenaza_id") else r.get("amenaza_nombre")
        r["porcentaje_cobertura"] = round((at / reg * 100.0) if reg else 0.0, 2)
    return rows


def rida_beneficiarios(db: Session, f: dict | None = None, limit: int = 100, skip: int = 0, todos: bool = False, incluir_historico: bool = False):
    f = f or {}
    where, params = _rida_where(f, incluir_historico=incluir_historico, alias="s")

    total = _scalar(db, f"""
        SELECT COUNT(DISTINCT f.id_familia)
        FROM rida.familia f
        JOIN rida.formulario_rida fr ON fr.id_formulario = f.id_formulario
        JOIN rida.evento_rida ev ON ev.id_evento_rida = fr.id_evento_rida
        JOIN rida.solicitud s ON s.id_evento_rida = ev.id_evento_rida
        LEFT JOIN edan.edan ed ON ed.id_edan = ev.id_edan
        LEFT JOIN rida.cat_modalidad mod ON mod.id_modalidad = s.id_modalidad
        WHERE {where}
    """, params) or 0

    page = "" if todos else " LIMIT :limit OFFSET :skip"
    qp = {**params, "limit": limit, "skip": skip} if not todos else params
    ids = _rows(db, f"""
        SELECT DISTINCT f.id_familia
        FROM rida.familia f
        JOIN rida.formulario_rida fr ON fr.id_formulario = f.id_formulario
        JOIN rida.evento_rida ev ON ev.id_evento_rida = fr.id_evento_rida
        JOIN rida.solicitud s ON s.id_evento_rida = ev.id_evento_rida
        LEFT JOIN edan.edan ed ON ed.id_edan = ev.id_edan
        LEFT JOIN rida.cat_modalidad mod ON mod.id_modalidad = s.id_modalidad
        WHERE {where}
        ORDER BY f.id_familia DESC
        {page}
    """, qp)

    out = []
    for row in ids:
        fid = row["id_familia"]
        det = _rows(db, """
            SELECT f.id_familia, f.id_edan_localidad, el.localidad AS localidad_nombre,
                   f.id_ubicacion_familia,
                   (SELECT COUNT(*) FROM rida.integrante i WHERE i.id_familia = f.id_familia) AS personas,
                   (SELECT string_agg(DISTINCT (i.nombre || ' ' || i.apellido), ', ')
                    FROM rida.integrante i WHERE i.id_familia = f.id_familia AND i.es_jefe IS TRUE) AS jefe_familia,
                   (SELECT i.numero_documento FROM rida.integrante i WHERE i.id_familia = f.id_familia AND i.es_jefe IS TRUE LIMIT 1) AS ci_jefe
            FROM rida.familia f
            LEFT JOIN edan.edan_localidades el ON el.id_edan_localidad = f.id_edan_localidad
            WHERE f.id_familia = :fid
        """, {"fid": fid})
        d = det[0] if det else {"id_familia": fid}
        # representative filtered solicitud/event for geo and motor
        rep = _rows(db, f"""
            SELECT s.id_solicitud, s.id_municipio, mun.nombre AS municipio_nombre, mun.codigo_ine AS municipio_codigo_ine,
                   s.id_departamento, dep.nombre AS departamento_nombre, dep.codigo_ine AS departamento_codigo_ine,
                   s.etapa, mod.codigo AS modalidad_codigo, mod.nombre AS modalidad,
                   string_agg(DISTINCT wd.codigo, ', ') AS motores,
                   string_agg(DISTINCT s.etapa, ', ') AS etapas
            FROM rida.solicitud s
            JOIN rida.evento_rida ev ON ev.id_evento_rida = s.id_evento_rida
            JOIN rida.formulario_rida fr ON fr.id_evento_rida = ev.id_evento_rida
            LEFT JOIN rida.cat_modalidad mod ON mod.id_modalidad = s.id_modalidad
            LEFT JOIN rida.workflow_definicion wd ON wd.id_modalidad = s.id_modalidad
            LEFT JOIN shared.municipio mun ON mun.id = s.id_municipio
            LEFT JOIN shared.departamento dep ON dep.id = s.id_departamento
            LEFT JOIN edan.edan ed ON ed.id_edan = ev.id_edan
            WHERE fr.id_evento_rida = (
                SELECT fr2.id_evento_rida FROM rida.formulario_rida fr2 WHERE fr2.id_formulario = (
                    SELECT f2.id_formulario FROM rida.familia f2 WHERE f2.id_familia = :fid
                )
            )
            AND ({where.replace('s.id_evento_rida IS NOT NULL', 'TRUE')})
            GROUP BY s.id_solicitud, s.id_municipio, mun.nombre, mun.codigo_ine, s.id_departamento, dep.nombre, dep.codigo_ine, s.etapa, mod.codigo, mod.nombre
            ORDER BY s.id_solicitud
            LIMIT 1
        """, {**params, "fid": fid})
        r = rep[0] if rep else {}
        supports = _rows(db, """
            SELECT COUNT(DISTINCT e.id_entrega) AS entregas,
                   COALESCE(SUM(eb.cantidad),0) AS cantidad_apoyada,
                   MAX(e.fecha_entrega) AS ultima_entrega
            FROM rida.entrega_beneficiario eb
            JOIN rida.entrega e ON e.id_entrega = eb.id_entrega
            WHERE eb.id_familia = :fid
        """, {"fid": fid})
        sp = supports[0] if supports else {}
        d.update({
            "id_departamento": r.get("id_departamento"),
            "departamento": {
                "id": r.get("id_departamento"),
                "codigo_ine": r.get("departamento_codigo_ine"),
                "nombre": r.get("departamento_nombre"),
            } if r.get("id_departamento") else r.get("departamento_nombre"),
            "id_municipio": r.get("id_municipio"),
            "municipio": {
                "id": r.get("id_municipio"),
                "codigo_ine": r.get("municipio_codigo_ine"),
                "nombre": r.get("municipio_nombre"),
            } if r.get("id_municipio") else r.get("municipio_nombre"),
            "motores": [x for x in (r.get("motores") or "").split(", ") if x],
            "etapas": [x for x in (r.get("etapas") or "").split(", ") if x],
            "modalidad": r.get("modalidad"),
            "entregas": int(sp.get("entregas") or 0),
            "cantidad_apoyada": float(sp.get("cantidad_apoyada") or 0),
            "ultima_entrega": sp.get("ultima_entrega"),
        })
        out.append(d)
    return {"items": out, "total": int(total)}


def rida_apoyos(db: Session, f: dict | None = None, agrupar_por: str = "familia", limit: int = 100, skip: int = 0,
                todos: bool = False, incluir_historico: bool = False):
    f = f or {}
    # Event/scope/motor filters come from RIDA; desde/hasta apply to the delivery date.
    fe = {k: v for k, v in f.items() if k not in ("desde", "hasta")}
    where_event, params = _rida_where(fe, incluir_historico=incluir_historico, alias="s")
    conds = [where_event]
    if f.get("desde"):
        conds.append("e.fecha_entrega >= :desde")
        params["desde"] = f["desde"]
    if f.get("hasta"):
        conds.append("e.fecha_entrega <= :hasta")
        params["hasta"] = f["hasta"]
    where = " AND ".join(conds)
    group_map = {
        "familia": ("eb.id_familia", "COALESCE(eb.nombre_jefe_familia, 'Familia ' || eb.id_familia)"),
        "persona": ("COALESCE(NULLIF(TRIM(eb.ci_jefe_familia), ''), eb.nombre_jefe_familia)", "COALESCE(eb.nombre_jefe_familia, eb.ci_jefe_familia, 'Sin nombre')"),
        "comunidad": ("f.id_edan_localidad", "COALESCE(el.localidad, 'Comunidad ' || f.id_edan_localidad)"),
        "municipio": ("s.id_municipio", "COALESCE(mun.nombre, 'Municipio ' || s.id_municipio)"),
        "departamento": ("s.id_departamento", "COALESCE(dep.nombre, 'Departamento ' || s.id_departamento)"),
    }
    if agrupar_por not in group_map:
        agrupar_por = "familia"
    key_expr, label_expr = group_map[agrupar_por]

    joins = """
        FROM rida.entrega_beneficiario eb
        JOIN rida.entrega e ON e.id_entrega = eb.id_entrega
        JOIN rida.solicitud s ON s.id_solicitud = e.id_solicitud
        LEFT JOIN rida.familia f ON f.id_familia = eb.id_familia
        LEFT JOIN edan.edan_localidades el ON el.id_edan_localidad = f.id_edan_localidad
        LEFT JOIN rida.evento_rida ev ON ev.id_evento_rida = s.id_evento_rida
        LEFT JOIN edan.edan ed ON ed.id_edan = ev.id_edan
        LEFT JOIN rida.cat_modalidad mod ON mod.id_modalidad = s.id_modalidad
        LEFT JOIN shared.municipio mun ON mun.id = s.id_municipio
        LEFT JOIN shared.departamento dep ON dep.id = s.id_departamento
    """
    page = "" if todos else " LIMIT :limit OFFSET :skip"
    qp = {**params, "limit": limit, "skip": skip} if not todos else params
    total = _scalar(db, f"""
        SELECT COUNT(DISTINCT {key_expr}) {joins} WHERE {where}
    """, params) or 0
    rows = _rows(db, f"""
        SELECT {key_expr} AS grupo_id,
               {label_expr} AS grupo,
               COUNT(DISTINCT e.id_entrega) AS entregas,
               COUNT(eb.id_entrega_beneficiario) AS beneficiarios,
               COALESCE(SUM(eb.cantidad),0) AS cantidad,
               MIN(e.fecha_entrega) AS primera_entrega,
               MAX(e.fecha_entrega) AS ultima_entrega
        {joins}
        WHERE {where}
        GROUP BY {key_expr}, {label_expr}
        ORDER BY entregas DESC, grupo
        {page}
    """, qp)
    return {"items": rows, "total": int(total), "agrupar_por": agrupar_por}


def ond_rida_donantes(db: Session, f: dict | None = None, incluir_historico: bool = False):
    f = f or {}
    where, params = _rida_where(f, incluir_historico=incluir_historico, alias="s")
    # Donor report is based on external support; event filters apply when linked.
    rows = _rows(db, f"""
        SELECT COALESCE(p.nombre, ae.donante_nombre, 'Sin donante') AS donante,
               p.tipo_donante,
               COUNT(DISTINCT ae.id_apoyo_externo) AS apoyos,
               COUNT(DISTINCT ae.id_familia) FILTER (WHERE ae.id_familia IS NOT NULL) AS familias,
               COUNT(DISTINCT ae.id_integrante) FILTER (WHERE ae.id_integrante IS NOT NULL) AS personas,
               COUNT(DISTINCT ae.id_edan_localidad) FILTER (WHERE ae.id_edan_localidad IS NOT NULL) AS comunidades,
               COUNT(DISTINCT ae.id_municipio) FILTER (WHERE ae.id_municipio IS NOT NULL) AS municipios,
               COALESCE(SUM(ae.cantidad),0) AS cantidad,
               COALESCE(SUM(ae.peso_kg),0) AS peso_kg,
               COALESCE(SUM(ae.volumen_m3),0) AS volumen_m3,
               COALESCE(SUM(ae.valor_bs),0) AS valor_bs,
               MIN(ae.fecha_apoyo) AS primera_fecha,
               MAX(ae.fecha_apoyo) AS ultima_fecha
        FROM rida.apoyo_externo ae
        LEFT JOIN rida.proveedor p ON p.id_proveedor = ae.id_proveedor
        LEFT JOIN rida.solicitud s ON s.id_solicitud = ae.id_solicitud
        LEFT JOIN rida.evento_rida ev ON ev.id_evento_rida = COALESCE(ae.id_evento_rida, s.id_evento_rida)
        LEFT JOIN edan.edan ed ON ed.id_edan = ev.id_edan
        LEFT JOIN rida.cat_modalidad mod ON mod.id_modalidad = s.id_modalidad
        WHERE (ae.id_evento_rida IS NULL OR {where.replace('s.id_evento_rida IS NOT NULL', 'TRUE')})
        GROUP BY COALESCE(p.nombre, ae.donante_nombre, 'Sin donante'), p.tipo_donante
        ORDER BY apoyos DESC, donante
    """, params)
    for r in rows:
        r["toneladas"] = float(r.get("peso_kg") or 0) / 1000.0
    return rows


def ond_rida_apoyos_externos(db: Session, f: dict | None = None, limit: int = 100, skip: int = 0, todos: bool = False,
                             incluir_historico: bool = False):
    f = f or {}
    # Reuse apoyo_externo filters; desde/hasta are delivery/support dates.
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
    aprobado = _evento_aprobado_exists("COALESCE(ae.id_evento_rida, s.id_evento_rida)", incluir_historico)
    if aprobado:
        conds.append(aprobado)
    where = " AND ".join(conds)
    page = "" if todos else " LIMIT :limit OFFSET :skip"
    qp = {**params, "limit": limit, "skip": skip} if not todos else params
    total = _scalar(db, f"""
        SELECT COUNT(*) FROM rida.apoyo_externo ae
        LEFT JOIN rida.solicitud s ON s.id_solicitud = ae.id_solicitud
        WHERE {where}
    """, params) or 0
    rows = _rows(db, f"""
        SELECT ae.*, COALESCE(p.nombre, ae.donante_nombre) AS donante, p.tipo_donante,
               mun.nombre AS municipio_nombre, dep.nombre AS departamento_nombre,
               art.nombre AS articulo_nombre
        FROM rida.apoyo_externo ae
        LEFT JOIN rida.solicitud s ON s.id_solicitud = ae.id_solicitud
        LEFT JOIN rida.proveedor p ON p.id_proveedor = ae.id_proveedor
        LEFT JOIN shared.municipio mun ON mun.id = ae.id_municipio
        LEFT JOIN shared.departamento dep ON dep.id = ae.id_departamento
        LEFT JOIN rida.cat_articulo art ON art.id_articulo = ae.id_articulo
        WHERE {where}
        ORDER BY ae.fecha_apoyo DESC, ae.id_apoyo_externo DESC
        {page}
    """, qp)
    return rows, int(total)


def rida_evidencias(db: Session, f: dict | None = None, limit: int = 100, skip: int = 0, todos: bool = False,
                    evidencia: str | None = None, incluir_historico: bool = False):
    f = f or {}
    conds = ["1=1"]
    params = {}
    if f.get("id_departamento"):
        conds.append("s.id_departamento = :id_departamento")
        params["id_departamento"] = f["id_departamento"]
    if f.get("id_municipio"):
        conds.append("s.id_municipio = :id_municipio")
        params["id_municipio"] = f["id_municipio"]
    if f.get("id_solicitud"):
        conds.append("s.id_solicitud = :id_solicitud")
        params["id_solicitud"] = f["id_solicitud"]
    if f.get("id_evento_rida"):
        conds.append("s.id_evento_rida = :id_evento_rida")
        params["id_evento_rida"] = f["id_evento_rida"]
    if f.get("tipo_entrega"):
        conds.append("e.tipo = :tipo_entrega")
        params["tipo_entrega"] = f["tipo_entrega"]
    if f.get("fuente"):
        conds.append("eb.fuente = :fuente")
        params["fuente"] = f["fuente"]
    if f.get("dispositivo_id"):
        conds.append("eb.dispositivo_id = :dispositivo_id")
        params["dispositivo_id"] = f["dispositivo_id"]
    if evidencia == "completa":
        conds.append("v.cumple_evidencia IS TRUE")
    elif evidencia == "faltante":
        conds.append("COALESCE(v.cumple_evidencia, FALSE) IS FALSE")
    if f.get("desde"):
        conds.append("eb.hora_dispositivo >= :desde")
        params["desde"] = f["desde"]
    if f.get("hasta"):
        conds.append("eb.hora_dispositivo <= (:hasta::date + interval '1 day')")
        params["hasta"] = f["hasta"]
    aprobado = _evento_aprobado_exists("s.id_evento_rida", incluir_historico)
    if aprobado:
        conds.append(aprobado)
    where = " AND ".join(conds)
    page = "" if todos else " LIMIT :limit OFFSET :skip"
    qp = {**params, "limit": limit, "skip": skip} if not todos else params
    total = _scalar(db, f"""
        SELECT COUNT(*)
        FROM rida.v_entrega_evidencia_cumplimiento v
        JOIN rida.entrega_beneficiario eb ON eb.id_entrega_beneficiario = v.id_entrega_beneficiario
        JOIN rida.entrega e ON e.id_entrega = v.id_entrega
        JOIN rida.solicitud s ON s.id_solicitud = v.id_solicitud
        WHERE {where}
    """, params) or 0
    rows = _rows(db, f"""
        SELECT v.id_entrega_beneficiario, v.local_uuid, v.id_entrega, v.id_solicitud, v.id_evento_rida,
               v.tipo_entrega, e.nro_orden, s.etapa, s.id_municipio, mun.nombre AS municipio,
               s.id_departamento, dep.nombre AS departamento,
               eb.ci_jefe_familia, eb.nombre_jefe_familia, eb.codigo_familia, eb.parentesco,
               eb.metodo_verificacion, eb.fuente, eb.dispositivo_id,
               eb.hora_dispositivo, eb.hora_servidor, eb.lat AS entrega_lat, eb.lon AS entrega_lon,
               v.evidencias_totales, v.fotos_validas, v.cumple_evidencia,
               CASE WHEN v.id_acta_entrega IS NOT NULL THEN TRUE ELSE FALSE END AS con_acta
        FROM rida.v_entrega_evidencia_cumplimiento v
        JOIN rida.entrega_beneficiario eb ON eb.id_entrega_beneficiario = v.id_entrega_beneficiario
        JOIN rida.entrega e ON e.id_entrega = v.id_entrega
        JOIN rida.solicitud s ON s.id_solicitud = v.id_solicitud
        LEFT JOIN shared.municipio mun ON mun.id = s.id_municipio
        LEFT JOIN shared.departamento dep ON dep.id = s.id_departamento
        WHERE {where}
        ORDER BY eb.hora_servidor DESC, eb.id_entrega_beneficiario DESC
        {page}
    """, qp)
    return rows, int(total)


def rida_offline_sync(db: Session, f: dict | None = None, limit: int = 100, skip: int = 0, todos: bool = False,
                      incluir_historico: bool = False):
    f = f or {}
    conds = ["1=1"]
    params = {}
    if f.get("sync_status"):
        conds.append("ee.sync_status = :sync_status")
        params["sync_status"] = f["sync_status"]
    if f.get("fuente"):
        conds.append("ee.fuente = :fuente")
        params["fuente"] = f["fuente"]
    if f.get("dispositivo_id"):
        conds.append("ee.dispositivo_id = :dispositivo_id")
        params["dispositivo_id"] = f["dispositivo_id"]
    if f.get("id_entrega"):
        conds.append("ee.id_entrega = :id_entrega")
        params["id_entrega"] = f["id_entrega"]
    if f.get("id_departamento"):
        conds.append("s.id_departamento = :id_departamento")
        params["id_departamento"] = f["id_departamento"]
    if f.get("id_municipio"):
        conds.append("s.id_municipio = :id_municipio")
        params["id_municipio"] = f["id_municipio"]
    if f.get("desde"):
        conds.append("ee.hora_servidor >= :desde")
        params["desde"] = f["desde"]
    if f.get("hasta"):
        conds.append("ee.hora_servidor <= (:hasta::date + interval '1 day')")
        params["hasta"] = f["hasta"]
    aprobado = _evento_aprobado_exists("s.id_evento_rida", incluir_historico)
    if aprobado:
        conds.append(aprobado)
    where = " AND ".join(conds)
    joins = """
        FROM rida.entrega_evidencia ee
        LEFT JOIN rida.entrega e ON e.id_entrega = ee.id_entrega
        LEFT JOIN rida.solicitud s ON s.id_solicitud = e.id_solicitud
    """
    page = "" if todos else " LIMIT :limit OFFSET :skip"
    qp = {**params, "limit": limit, "skip": skip} if not todos else params
    total = _scalar(db, f"SELECT COUNT(*) {joins} WHERE {where}", params) or 0
    rows = _rows(db, f"""
        SELECT ee.id_entrega_evidencia, ee.local_uuid_evidencia, ee.local_uuid_entrega,
               ee.id_entrega, ee.id_entrega_beneficiario, ee.id_documento_servidor,
               ee.tipo_evidencia, ee.archivo_nombre, ee.archivo_tipo_mime,
               ee.archivo_tamano_bytes, ee.archivo_hash_sha256, ee.lat, ee.lon, ee.precision_m,
               ee.hora_dispositivo, ee.hora_servidor, ee.sincronizado_en, ee.fuente,
               ee.dispositivo_id, ee.sync_status, ee.intentos_sincronizacion, ee.ultimo_error,
               e.nro_orden, s.id_solicitud, s.id_municipio, s.id_departamento
        {joins}
        WHERE {where}
        ORDER BY ee.hora_servidor DESC, ee.id_entrega_evidencia DESC
        {page}
    """, qp)
    return rows, int(total)


def rida_rehabilitacion(db: Session, f: dict | None = None, limit: int = 100, skip: int = 0, todos: bool = False,
                        incluir_historico: bool = False):
    f = f or {}
    conds = ["(e.tipo = 'INSUMOS_REHABILITACION' OR mod.codigo = 'REHABILITACION_INSUMOS')"]
    params = {}
    if f.get("id_departamento"):
        conds.append("s.id_departamento = :id_departamento")
        params["id_departamento"] = f["id_departamento"]
    if f.get("id_municipio"):
        conds.append("s.id_municipio = :id_municipio")
        params["id_municipio"] = f["id_municipio"]
    if f.get("id_solicitud"):
        conds.append("s.id_solicitud = :id_solicitud")
        params["id_solicitud"] = f["id_solicitud"]
    if f.get("id_evento_rida"):
        conds.append("s.id_evento_rida = :id_evento_rida")
        params["id_evento_rida"] = f["id_evento_rida"]
    if f.get("id_modalidad"):
        conds.append("s.id_modalidad = :id_modalidad")
        params["id_modalidad"] = f["id_modalidad"]
    if f.get("etapa"):
        conds.append("s.etapa = :etapa")
        params["etapa"] = f["etapa"]
    if f.get("desde"):
        conds.append("e.fecha_salida >= :desde")
        params["desde"] = f["desde"]
    if f.get("hasta"):
        conds.append("e.fecha_salida <= :hasta")
        params["hasta"] = f["hasta"]
    aprobado = _evento_aprobado_exists("s.id_evento_rida", incluir_historico)
    if aprobado:
        conds.append(aprobado)
    where = " AND ".join(conds)
    joins = """
        FROM rida.entrega e
        JOIN rida.solicitud s ON s.id_solicitud = e.id_solicitud
        JOIN rida.cat_modalidad mod ON mod.id_modalidad = s.id_modalidad
        LEFT JOIN shared.municipio mun ON mun.id = s.id_municipio
        LEFT JOIN shared.departamento dep ON dep.id = s.id_departamento
        LEFT JOIN rida.entrega_detalle ed ON ed.id_entrega = e.id_entrega
        LEFT JOIN rida.entrega_beneficiario eb ON eb.id_entrega = e.id_entrega
        LEFT JOIN rida.v_entrega_evidencia_cumplimiento v ON v.id_entrega_beneficiario = eb.id_entrega_beneficiario
        LEFT JOIN rida.acta_entrega ae ON ae.id_entrega = e.id_entrega
    """
    group = """
        GROUP BY e.id_entrega, e.id_solicitud, s.id_evento_rida, e.tipo, e.nro_orden, e.estado,
                 e.estado_despacho, s.etapa, s.id_municipio, mun.nombre, s.id_departamento,
                 dep.nombre, mod.codigo, mod.nombre
    """
    page = "" if todos else " LIMIT :limit OFFSET :skip"
    qp = {**params, "limit": limit, "skip": skip} if not todos else params
    total = _scalar(db, f"""
        SELECT COUNT(DISTINCT e.id_entrega)
        {joins}
        WHERE {where}
    """, params) or 0
    rows = _rows(db, f"""
        SELECT e.id_entrega, e.id_solicitud, s.id_evento_rida, e.tipo, e.nro_orden, e.estado,
               e.estado_despacho, s.etapa, mod.codigo AS motor, mod.nombre AS modalidad,
               s.id_municipio, mun.nombre AS municipio, s.id_departamento, dep.nombre AS departamento,
               COALESCE(SUM(ed.cantidad_despachada), 0) AS cantidad_despachada,
               COALESCE(SUM(ed.cantidad_entregada_acumulada), 0) AS cantidad_entregada,
               COUNT(DISTINCT ed.id_detalle) AS detalles,
               COUNT(DISTINCT eb.id_entrega_beneficiario) AS entregas_familia,
               COUNT(*) FILTER (WHERE v.cumple_evidencia) AS entregas_con_evidencia,
               COUNT(*) FILTER (WHERE v.id_entrega_beneficiario IS NOT NULL AND COALESCE(v.cumple_evidencia, FALSE) IS FALSE) AS entregas_sin_evidencia,
               COUNT(DISTINCT ae.id_acta_entrega) AS actas
        {joins}
        WHERE {where}
        {group}
        ORDER BY e.fecha_creacion DESC, e.id_entrega DESC
        {page}
    """, qp)
    return rows, int(total)


def rida_maquinaria(db: Session, f: dict | None = None, limit: int = 100, skip: int = 0, todos: bool = False,
                    incluir_historico: bool = False):
    f = f or {}
    conds = ["1=1"]
    params = {}
    if f.get("id_solicitud"):
        conds.append("em.id_solicitud = :id_solicitud")
        params["id_solicitud"] = f["id_solicitud"]
    if f.get("id_evento_rida"):
        conds.append("s.id_evento_rida = :id_evento_rida")
        params["id_evento_rida"] = f["id_evento_rida"]
    if f.get("id_departamento"):
        conds.append("s.id_departamento = :id_departamento")
        params["id_departamento"] = f["id_departamento"]
    if f.get("id_municipio"):
        conds.append("s.id_municipio = :id_municipio")
        params["id_municipio"] = f["id_municipio"]
    if f.get("desde"):
        conds.append("em.fecha_desde >= :desde")
        params["desde"] = f["desde"]
    if f.get("hasta"):
        conds.append("em.fecha_desde <= (:hasta::date + interval '1 day')")
        params["hasta"] = f["hasta"]
    aprobado = _evento_aprobado_exists("s.id_evento_rida", incluir_historico)
    if aprobado:
        conds.append(aprobado)
    where = " AND ".join(conds)
    joins = """
        FROM rida.entrega_maquinaria em
        JOIN rida.solicitud s ON s.id_solicitud = em.id_solicitud
        LEFT JOIN rida.entrega e ON e.id_entrega = em.id_entrega
        LEFT JOIN rida.cat_insumo_rehabilitacion i ON i.id_insumo = em.id_insumo_rehabilitacion
        LEFT JOIN shared.municipio m ON m.id = s.id_municipio
        LEFT JOIN shared.departamento d ON d.id = s.id_departamento
    """
    page = "" if todos else " LIMIT :limit OFFSET :skip"
    qp = {**params, "limit": limit, "skip": skip} if not todos else params
    total = _scalar(db, f"SELECT COUNT(*) {joins} WHERE {where}", params) or 0
    rows = _rows(db, f"""
        SELECT em.*, i.codigo AS codigo_insumo, i.nombre AS insumo, e.nro_orden, e.tipo AS tipo_entrega,
               s.id_evento_rida, s.etapa, s.id_municipio, m.nombre AS municipio, s.id_departamento, d.nombre AS departamento
        {joins}
        WHERE {where}
        ORDER BY COALESCE(em.fecha_desde, em.fecha_creacion) DESC, em.id_entrega_maquinaria DESC
        {page}
    """, qp)
    return rows, int(total)


def rida_operacion(db: Session, f: dict | None = None, limit: int = 100, skip: int = 0, todos: bool = False,
                   motor: str | None = None, incluir_historico: bool = False):
    f = f or {}
    conds = ["s.id_modalidad <> 4", "cm.activo = TRUE"]
    params = {}
    if motor:
        conds.append("wd.codigo = :motor")
        params["motor"] = motor
    if f.get("id_departamento"):
        conds.append("s.id_departamento = :id_departamento")
        params["id_departamento"] = f["id_departamento"]
    if f.get("id_municipio"):
        conds.append("s.id_municipio = :id_municipio")
        params["id_municipio"] = f["id_municipio"]
    if f.get("id_tipo_evento"):
        conds.append("ev.id_tipo_evento = :id_tipo_evento")
        params["id_tipo_evento"] = f["id_tipo_evento"]
    if f.get("desde"):
        conds.append("s.fecha_inicio >= :desde")
        params["desde"] = f["desde"]
    if f.get("hasta"):
        conds.append("s.fecha_inicio <= (:hasta::date + interval '1 day')")
        params["hasta"] = f["hasta"]
    aprobado = _evento_aprobado_exists("ev.id_evento_rida", incluir_historico)
    if aprobado:
        conds.append(aprobado)
    where = " AND ".join(conds)
    base_query = f"""
        SELECT
            s.id_solicitud, s.id_municipio, m.nombre AS municipio, s.id_departamento, d.nombre AS departamento,
            s.id_modalidad, cm.codigo AS modalidad_codigo, cm.nombre AS modalidad, wd.codigo AS motor,
            s.etapa,
            (SELECT COUNT(*) FROM rida.entrega e WHERE e.id_solicitud = s.id_solicitud) AS pecosas,
            (SELECT COUNT(*) FROM rida.entrega e WHERE e.id_solicitud = s.id_solicitud AND e.tipo='AYUDA_HUMANITARIA') AS pecosas_ah,
            (SELECT COUNT(*) FROM rida.entrega e WHERE e.id_solicitud = s.id_solicitud AND e.tipo='INSUMOS_REHABILITACION') AS pecosas_rehab,
            (SELECT COUNT(*) FROM rida.entrega e WHERE e.id_solicitud = s.id_solicitud AND e.tipo='EQUIPAMIENTO_UMEE') AS pecosas_umee,
            (SELECT COUNT(*) FROM rida.entrega e WHERE e.id_solicitud = s.id_solicitud AND e.estado_despacho='DESPACHADA') AS pecosas_despachadas,
            (SELECT COALESCE(SUM(ed.cantidad),0) FROM rida.entrega_detalle ed JOIN rida.entrega e ON e.id_entrega=ed.id_entrega WHERE e.id_solicitud = s.id_solicitud) AS cantidad_planificada,
            (SELECT COALESCE(SUM(ed.cantidad_despachada),0) FROM rida.entrega_detalle ed JOIN rida.entrega e ON e.id_entrega=ed.id_entrega WHERE e.id_solicitud = s.id_solicitud) AS cantidad_despachada,
            (SELECT COUNT(*) FROM rida.entrega_maquinaria em WHERE em.id_solicitud = s.id_solicitud) AS controles_maquinaria,
            (SELECT COALESCE(SUM(em.cantidad_horas),0) FROM rida.entrega_maquinaria em WHERE em.id_solicitud = s.id_solicitud) AS horas_maquinaria,
            (SELECT COUNT(*) FROM rida.acta_entrega ae JOIN rida.entrega e ON e.id_entrega=ae.id_entrega WHERE e.id_solicitud=s.id_solicitud AND ae.tipo IN ('ACTA_ENTREGA','ACTA_ENTREGA_MUNICIPIO','ACTA_RECEPCION_UMEE')) AS actas_entrega,
            (SELECT COUNT(*) FROM rida.acta_entrega ae JOIN rida.entrega e ON e.id_entrega=ae.id_entrega WHERE e.id_solicitud=s.id_solicitud AND ae.tipo='ACTA_DESCARGO') AS actas_descargo,
            (SELECT COUNT(*) FROM rida.entrega_beneficiario eb JOIN rida.entrega e ON e.id_entrega=eb.id_entrega WHERE e.id_solicitud=s.id_solicitud) AS entregas_familia,
            (SELECT COUNT(*) FROM rida.v_entrega_evidencia_cumplimiento v JOIN rida.entrega_beneficiario eb ON eb.id_entrega_beneficiario=v.id_entrega_beneficiario JOIN rida.entrega e ON e.id_entrega=eb.id_entrega WHERE e.id_solicitud=s.id_solicitud AND v.cumple_evidencia) AS entregas_con_evidencia
        FROM rida.solicitud s
        JOIN rida.cat_modalidad cm ON cm.id_modalidad = s.id_modalidad
        JOIN rida.evento_rida ev ON ev.id_evento_rida = s.id_evento_rida
        LEFT JOIN rida.workflow_definicion wd ON wd.id_modalidad = s.id_modalidad
        LEFT JOIN shared.municipio m ON m.id = s.id_municipio
        LEFT JOIN shared.departamento d ON d.id = s.id_departamento
        WHERE {where}
    """
    agg_query = f"""
        SELECT id_municipio AS municipio_id, municipio, id_departamento AS departamento_id, departamento,
               id_modalidad AS modalidad_id, modalidad_codigo, modalidad, motor,
               COUNT(*) AS solicitudes,
               COUNT(*) FILTER (WHERE etapa='CERRADA') AS cerradas,
               COUNT(*) FILTER (WHERE etapa='ENVIADA') AS por_iniciar,
               SUM(pecosas) AS pecosas,
               SUM(pecosas_ah) AS pecosas_ah,
               SUM(pecosas_rehab) AS pecosas_rehab,
               SUM(pecosas_umee) AS pecosas_umee,
               SUM(pecosas_despachadas) AS pecosas_despachadas,
               COALESCE(SUM(cantidad_planificada),0) AS cantidad_planificada,
               COALESCE(SUM(cantidad_despachada),0) AS cantidad_despachada,
               SUM(controles_maquinaria) AS controles_maquinaria,
               COALESCE(SUM(horas_maquinaria),0) AS horas_maquinaria,
               SUM(actas_entrega) AS actas_entrega,
               SUM(actas_descargo) AS actas_descargo,
               SUM(entregas_familia) AS entregas_familia,
               SUM(entregas_con_evidencia) AS entregas_con_evidencia
        FROM ({base_query}) base
        GROUP BY id_municipio, municipio, id_departamento, departamento, id_modalidad, modalidad_codigo, modalidad, motor
        ORDER BY COUNT(*) DESC, departamento, municipio
    """
    total_sql = f"SELECT COUNT(*) FROM (SELECT 1 FROM ({base_query}) base GROUP BY id_municipio, municipio, id_departamento, departamento, id_modalidad, modalidad_codigo, modalidad, motor) x"
    total = _scalar(db, total_sql, params) or 0
    if todos:
        rows = _rows(db, agg_query, params)
    else:
        rows = _rows(db, agg_query + " OFFSET :skip LIMIT :limit", {**params, "skip": skip, "limit": limit})
    return rows, int(total)
