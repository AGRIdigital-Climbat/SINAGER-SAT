from datetime import datetime

from sqlalchemy import text

from ...motor_aprobacion import service as _ms
from ..solicitudes import service as _sol_service


def item_etapa_terminal(etapa):
    return etapa in ("RECHAZADA", "CERRADA")


def _scope_usuario(user: dict) -> dict:
    rol = user.get("id_rol")
    if rol in (6, 7, 8) and user.get("id_municipio"):
        return {"id_municipio": user["id_municipio"]}
    if rol in (6, 7) and user.get("id_departamento"):
        return {"id_departamento": user["id_departamento"]}
    if rol in (5, 9, 14) and user.get("id_departamento"):
        return {"id_departamento": user["id_departamento"]}
    return {}


def _row(db, query, params=None):
    result = db.execute(text(query), params or {}).mappings().first()
    return dict(result) if result else None


def _rows(db, query, params=None):
    return [dict(r) for r in db.execute(text(query), params or {}).mappings().all()]


def _motor_por_modalidad(id_modalidad):
    return _ms.motor_code_por_modalidad(id_modalidad)


def _workflow(db, motor_code):
    if not motor_code:
        return None
    return _ms._workflow(db, motor_code)


def _niveles(db, motor_code):
    if not motor_code:
        return [], []
    wf = _workflow(db, motor_code)
    niveles = _ms._niveles(db, wf["id_workflow"])
    return wf, niveles


def _workflows_cache(db):
    rows = _rows(db, "SELECT id_workflow, codigo, nombre, id_modalidad FROM rida.workflow_definicion WHERE activo = TRUE")
    return {r["id_modalidad"]: r for r in rows}


def _niveles_por_workflow(db):
    rows = _rows(db, "SELECT id_workflow, nivel, orden, roles, alcance, etapa_exigida, etapa_resultante, gate_code FROM rida.workflow_nivel WHERE activo = TRUE ORDER BY id_workflow, orden")
    out = {}
    for r in rows:
        out.setdefault(r["id_workflow"], []).append(r)
    return out


def _aprobaciones_por_solicitud(db, ids):
    if not ids:
        return {}
    rows = _rows(db, """
        SELECT id_solicitud, nivel, estado, observacion, por, fecha
        FROM rida.workflow_aprobacion
        WHERE id_solicitud = ANY(:ids)
    """, {"ids": list(ids)})
    out = {}
    for r in rows:
        out.setdefault(r["id_solicitud"], []).append(r)
    return out


def _documentos_por_solicitud(db, ids):
    if not ids:
        return {}, {}, {}
    rows = _rows(db, """
        SELECT id_solicitud, COUNT(*) AS total,
               COUNT(*) FILTER (WHERE valido IS TRUE) AS validos,
               MAX(fecha_subida) AS ultimo
        FROM rida.solicitud_documento
        WHERE id_solicitud = ANY(:ids)
        GROUP BY id_solicitud
    """, {"ids": list(ids)})
    totals = {}
    validos = {}
    ultimos = {}
    for r in rows:
        totals[r["id_solicitud"]] = r["total"]
        validos[r["id_solicitud"]] = r["validos"]
        ultimos[r["id_solicitud"]] = r["ultimo"]
    return totals, validos, ultimos


def _ultimo_evento_por_solicitud(db, ids):
    if not ids:
        return {}
    rows = _rows(db, """
        SELECT id_solicitud, MAX(fecha) AS ultimo
        FROM rida.bitacora
        WHERE id_solicitud = ANY(:ids)
        GROUP BY id_solicitud
    """, {"ids": list(ids)})
    return {r["id_solicitud"]: r["ultimo"] for r in rows}


def _base_query(filtros, user_scope):
    conds = ["1=1"]
    params = {}
    if filtros.get("motor"):
        # motor se filtra despues de derivar; no se puede filtrar en SQL simple
        pass
    if filtros.get("id_modalidad"):
        conds.append("s.id_modalidad = :id_modalidad")
        params["id_modalidad"] = filtros["id_modalidad"]
    if filtros.get("id_solicitud"):
        conds.append("s.id_solicitud = :id_solicitud")
        params["id_solicitud"] = filtros["id_solicitud"]
    if filtros.get("id_evento_rida"):
        conds.append("s.id_evento_rida = :id_evento_rida")
        params["id_evento_rida"] = filtros["id_evento_rida"]
    if filtros.get("id_municipio"):
        conds.append("s.id_municipio = :id_municipio")
        params["id_municipio"] = filtros["id_municipio"]
    if filtros.get("id_departamento"):
        conds.append("s.id_departamento = :id_departamento")
        params["id_departamento"] = filtros["id_departamento"]
    if filtros.get("etapa"):
        conds.append("s.etapa = :etapa")
        params["etapa"] = filtros["etapa"]
    if filtros.get("q"):
        conds.append("s.observaciones ILIKE :q")
        params["q"] = f"%{filtros['q']}%"
    if user_scope.get("id_municipio"):
        conds.append("COALESCE(s.id_municipio, e.id_municipio) = :scope_municipio")
        params["scope_municipio"] = user_scope["id_municipio"]
    elif user_scope.get("id_departamento"):
        conds.append("COALESCE(s.id_departamento, e.id_departamento) = :scope_departamento")
        params["scope_departamento"] = user_scope["id_departamento"]
    where = " AND ".join(conds)
    return where, params


def listar_procesos(db, filtros, skip, limit, todos, user_scope, solo_mios=False, user=None):
    where, params = _base_query(filtros, user_scope)
    query = f"""
        SELECT s.id_solicitud, s.id_evento_rida, s.id_modalidad, cm.nombre AS nombre_modalidad,
               s.etapa, s.id_municipio, m.nombre AS nombre_municipio,
               s.id_departamento, d.nombre AS nombre_departamento,
               e.codigo_edan, ev.codigo AS codigo_rida,
               s.fecha_inicio, s.observaciones, s.id_usuario_crea
        FROM rida.solicitud s
        JOIN rida.cat_modalidad cm ON cm.id_modalidad = s.id_modalidad
        LEFT JOIN rida.evento_rida ev ON ev.id_evento_rida = s.id_evento_rida
        LEFT JOIN edan.edan e ON e.id_edan = ev.id_edan
        LEFT JOIN shared.municipio m ON m.id = s.id_municipio
        LEFT JOIN shared.departamento d ON d.id = s.id_departamento
        WHERE {where}
        ORDER BY s.id_solicitud DESC
    """
    filas = _rows(db, query, params)
    ids = [f["id_solicitud"] for f in filas]
    aprobaciones = _aprobaciones_por_solicitud(db, ids)
    docs_total, docs_validos, docs_ultimo = _documentos_por_solicitud(db, ids)
    ultimos = _ultimo_evento_por_solicitud(db, ids)
    workflows = _workflows_cache(db)
    niveles_por_wf = _niveles_por_workflow(db)

    result = []
    rol = (user or {}).get("id_rol")
    is_admin = rol in (1, 2)
    for f in filas:
        motor = _motor_por_modalidad(f["id_modalidad"])
        wf = workflows.get(f["id_modalidad"])
        niveles = niveles_por_wf.get(wf["id_workflow"], []) if wf else []
        cadena = [n["nivel"] for n in niveles]
        by_nivel = {r["nivel"]: r for r in aprobaciones.get(f["id_solicitud"], [])}
        estado_global = _ms.estado_global_proceso(db, f["id_solicitud"], motor, f["etapa"]) if motor else None

        nivel_actual = None
        roles_resp = []
        asignado_id = None
        asignado_nombre = None
        ninfo_actual = None
        motor_iniciado = bool(by_nivel)
        if motor and f.get("etapa") in ("ENVIADA", "BORRADOR") and not motor_iniciado:
            nivel_actual = "INICIAR_MOTOR"
            roles_resp = [1, 2, 5, 6, 7, 8, 9] if motor == "RESPUESTA_INMEDIATA" else [1, 2, 6, 7, 9]
        else:
            for n in niveles:
                estado_nivel = (by_nivel.get(n["nivel"]) or {}).get("estado") or "pendiente"
                if estado_nivel != "aprobado":
                    nivel_actual = n["nivel"]
                    roles_resp = n["roles"] or []
                    ninfo_actual = n
                    fila = by_nivel.get(n["nivel"]) or {}
                    asignado_id = fila.get("por")
                    break
        if asignado_id:
            u = _row(db, "SELECT nombre FROM usuarios.usuario WHERE id_usuario = :id", {"id": asignado_id})
            asignado_nombre = u["nombre"] if u else None

        dias = None
        fecha_ref = None
        if nivel_actual:
            fila = by_nivel.get(nivel_actual) or {}
            fecha_ref = fila.get("fecha")
        if fecha_ref is None and by_nivel:
            fechas = [r["fecha"] for r in by_nivel.values() if r.get("fecha")]
            fecha_ref = max(fechas) if fechas else None
        if fecha_ref is None:
            fecha_ref = f.get("fecha_inicio")
        if fecha_ref:
            dias = (datetime.now() - fecha_ref).days

        tiene_motor = bool(by_nivel)
        motor_iniciado = bool(by_nivel)

        if filtros.get("motor") and motor != filtros["motor"]:
            continue
        if filtros.get("estado") and estado_global != filtros["estado"]:
            continue

        puede_iniciar = bool(motor and f.get("etapa") in ("ENVIADA", "BORRADOR") and not motor_iniciado and (rol in ([1, 2, 5, 6, 7, 8, 9] if motor == "RESPUESTA_INMEDIATA" else [1, 2, 6, 7, 9])))

        categoria = "SIN_MOTOR"
        accion = None
        faltante = None
        estado_nivel_actual = ((by_nivel.get(nivel_actual) or {}).get("estado") if nivel_actual else None)
        if f.get("etapa") == "CERRADA":
            categoria, accion = "CERRADO", None
        elif f.get("etapa") == "RECHAZADA":
            categoria, accion = "RECHAZADO", None
        elif nivel_actual == "INICIAR_MOTOR":
            categoria, accion = "POR_INICIAR", "INICIAR_MOTOR"
        elif estado_global == "OBSERVADA" or estado_nivel_actual == "espera_correccion":
            categoria, accion = "OBSERVADO", "CORREGIR"
            faltante = (by_nivel.get(nivel_actual) or {}).get("observacion")
        else:
            rol_puede = bool(is_admin or rol in (roles_resp or []))
            etapa_ok = True
            gate_ok = True
            if ninfo_actual:
                etapa_ok = f.get("etapa") == (ninfo_actual.get("etapa_exigida") or f.get("etapa"))
                gate_ok, faltante_gate = _ms.gate_estado(db, f["id_solicitud"], f, ninfo_actual.get("gate_code"))
                if not gate_ok:
                    faltante = faltante_gate
            if not rol_puede:
                categoria, accion = "SEGUIMIENTO", None
            elif not etapa_ok or not gate_ok:
                categoria, accion = "BLOQUEADO", "SUBSANAR"
            else:
                categoria, accion = "ACCIONABLE", "APROBAR"

        filtros_vista = filtros.get("vista") or "todas"
        if filtros_vista == "pendientes":
            if categoria not in ("ACCIONABLE", "BLOQUEADO", "OBSERVADO"):
                continue
        elif filtros_vista == "bloqueados":
            if categoria != "BLOQUEADO":
                continue
        elif filtros_vista == "por_iniciar":
            if categoria != "POR_INICIAR":
                continue
        elif filtros_vista == "seguimiento":
            if categoria != "SEGUIMIENTO":
                continue
        elif filtros_vista == "historial":
            if categoria not in ("CERRADO", "RECHAZADO"):
                continue

        if solo_mios:
            if categoria not in ("ACCIONABLE", "BLOQUEADO", "OBSERVADO"):
                continue

        item = {
            "id_solicitud": f["id_solicitud"],
            "id_evento_rida": f["id_evento_rida"],
            "codigo_rida": f.get("codigo_rida"),
            "motor": motor,
            "nombre_motor": wf["nombre"] if wf else None,
            "id_modalidad": f["id_modalidad"],
            "nombre_modalidad": f["nombre_modalidad"],
            "etapa": f["etapa"],
            "estado_global": estado_global,
            "categoria": categoria,
            "accion": accion,
            "faltante": faltante,
            "nivel_actual": nivel_actual,
            "roles_responsables": roles_resp,
            "asignado_id": asignado_id,
            "asignado_nombre": asignado_nombre,
            "dias_en_estado": dias,
            "fecha_ultimo_evento": ultimos.get(f["id_solicitud"]),
            "documentos_total": docs_total.get(f["id_solicitud"], 0),
            "documentos_validos": docs_validos.get(f["id_solicitud"], 0),
            "ultimo_documento": docs_ultimo.get(f["id_solicitud"]),
            "tiene_motor": tiene_motor,
            "motor_iniciado": motor_iniciado,
            "puede_iniciar": puede_iniciar,
            "id_municipio": f["id_municipio"],
            "nombre_municipio": f["nombre_municipio"],
            "id_departamento": f["id_departamento"],
            "nombre_departamento": f["nombre_departamento"],
            "observaciones": f["observaciones"],
            "fecha_inicio": f["fecha_inicio"],
        }
        result.append(item)

    if not todos:
        start = skip
        end = skip + limit
        page_items = result[start:end]
    else:
        page_items = result
    return page_items, len(result)


def panel_procesos(db, user, filtros=None):
    user_scope = _scope_usuario(user)
    base = dict(filtros or {})
    base["vista"] = "todas"
    items, _total = listar_procesos(db, base, 0, 0, True, user_scope, False, user)

    categorias = ["ACCIONABLE", "BLOQUEADO", "OBSERVADO", "POR_INICIAR", "SEGUIMIENTO", "CERRADO", "RECHAZADO"]
    totales = {c: 0 for c in categorias}
    for item in items:
        totales[item.get("categoria") or "SIN_MOTOR"] = totales.get(item.get("categoria") or "SIN_MOTOR", 0) + 1

    eventos = {}
    for ev in _rows(db, """
        SELECT
            ev.id_evento_rida,
            ev.codigo,
            ce.codigo AS estado_evento,
            COALESCE(mun.nombre, d.nombre, 'Sin municipio') AS municipio,
            d.nombre AS departamento,
            e.codigo_edan
        FROM rida.evento_rida ev
        JOIN edan.edan e ON e.id_edan = ev.id_edan
        JOIN rida.cat_estado_evento ce ON ce.id_estado_evento = ev.id_estado
        LEFT JOIN shared.municipio mun ON mun.id = e.id_municipio
        LEFT JOIN shared.departamento d ON d.id = e.id_departamento
        WHERE ce.codigo <> 'CERRADO'
          AND (:scope_municipio IS NULL OR e.id_municipio = :scope_municipio)
          AND (:scope_departamento IS NULL OR e.id_departamento = :scope_departamento)
        ORDER BY ev.id_evento_rida DESC
    """, {
        "scope_municipio": user_scope.get("id_municipio"),
        "scope_departamento": user_scope.get("id_departamento"),
    }):
        eventos[ev["id_evento_rida"]] = {
            **ev,
            "solicitudes": 0,
            "pendientes": 0,
            "bloqueados": 0,
            "por_iniciar": 0,
            "seguimiento": 0,
            "observadas": 0,
            "cerradas": 0,
            "rechazadas": 0,
            "ultimo_evento": None,
        }

    for item in items:
        eid = item.get("id_evento_rida")
        if eid is None:
            continue
        if eid not in eventos:
            eventos[eid] = {
                "id_evento_rida": eid,
                "codigo": item.get("codigo_rida"),
                "estado_evento": "SIN DATO",
                "municipio": item.get("nombre_municipio"),
                "departamento": item.get("nombre_departamento"),
                "codigo_edan": None,
                "solicitudes": 0,
                "pendientes": 0,
                "bloqueados": 0,
                "por_iniciar": 0,
                "seguimiento": 0,
                "observadas": 0,
                "cerradas": 0,
                "rechazadas": 0,
                "ultimo_evento": None,
            }
        ev = eventos[eid]
        ev["solicitudes"] += 1
        if item.get("categoria") == "ACCIONABLE":
            ev["pendientes"] += 1
        elif item.get("categoria") == "BLOQUEADO":
            ev["bloqueados"] += 1
        elif item.get("categoria") == "OBSERVADO":
            ev["observadas"] += 1
        elif item.get("categoria") == "POR_INICIAR":
            ev["por_iniciar"] += 1
        elif item.get("categoria") == "SEGUIMIENTO":
            ev["seguimiento"] += 1
        elif item.get("categoria") == "CERRADO":
            ev["cerradas"] += 1
        elif item.get("categoria") == "RECHAZADO":
            ev["rechazadas"] += 1
        if item.get("fecha_ultimo_evento"):
            if not ev["ultimo_evento"] or item["fecha_ultimo_evento"] > ev["ultimo_evento"]:
                ev["ultimo_evento"] = item["fecha_ultimo_evento"]

    acciones = [
        {
            "id_solicitud": item["id_solicitud"],
            "id_evento_rida": item.get("id_evento_rida"),
            "codigo_rida": item.get("codigo_rida"),
            "motor": item.get("motor"),
            "nombre_modalidad": item.get("nombre_modalidad"),
            "etapa": item.get("etapa"),
            "categoria": item.get("categoria"),
            "accion": item.get("accion"),
            "nivel_actual": item.get("nivel_actual"),
            "faltante": item.get("faltante"),
            "dias_en_estado": item.get("dias_en_estado"),
            "roles_responsables": item.get("roles_responsables") or [],
        }
        for item in items
        if item.get("categoria") in ("ACCIONABLE", "BLOQUEADO", "OBSERVADO", "POR_INICIAR")
    ]
    acciones.sort(key=lambda x: (x.get("dias_en_estado") is None, -(x.get("dias_en_estado") or 0)))

    return {
        "usuario_rol": user.get("id_rol"),
        "alcance": user_scope or {"tipo": "nacional"},
        "totales": totales,
        "mis_pendientes": totales["ACCIONABLE"] + totales["BLOQUEADO"] + totales["OBSERVADO"],
        "eventos": list(eventos.values()),
        "acciones_recomendadas": acciones[:20],
    }

def obtener_proceso(db, id_solicitud, user=None):
    user_scope = _scope_usuario(user) if user else {}
    if user:
        sol = _sol_service.obtener_solicitud(db, id_solicitud)
        if not sol:
            return None
        try:
            _sol_service.validar_scope_solicitud(db, user, id_solicitud)
        except Exception:
            return None
    items, _ = listar_procesos(db, {"id_solicitud": id_solicitud}, 0, 1, True, user_scope, False, user)
    return items[0] if items else None

def obtener_seguimiento(db, id_solicitud, user=None):
    proc = obtener_proceso(db, id_solicitud, user)
    if not proc:
        return None
    motor = proc["motor"]
    wf, niveles = _niveles(db, motor) if motor else (None, [])
    by_nivel_rows = _rows(db, "SELECT nivel, estado, observacion, por, fecha, id_usuario_devolucion, fecha_devolucion FROM rida.workflow_aprobacion WHERE id_solicitud = :id", {"id": id_solicitud})
    by_nivel = {r["nivel"]: r for r in by_nivel_rows}

    nivel_responses = []
    rol = (user or {}).get("id_rol")
    is_admin = rol in (1, 2)
    primer = None
    for n in niveles:
        if (by_nivel.get(n["nivel"]) or {}).get("estado") != "aprobado":
            if primer is None:
                primer = n["nivel"]
        fila = by_nivel.get(n["nivel"]) or {}
        estado = fila.get("estado") or "pendiente"
        puede_aprobar = False
        puede_devolver = False
        es_mio = rol in (n["roles"] or []) or is_admin
        if primer == n["nivel"] and es_mio and proc["etapa"] == (n["etapa_exigida"] or proc["etapa"]):
            puede_aprobar = True
        if n["orden"] > 1 and primer == n["nivel"] and es_mio:
            prev = niveles[n["orden"] - 2]["nivel"]
            if (by_nivel.get(prev) or {}).get("estado") == "aprobado":
                puede_devolver = True
        nivel_responses.append({
            "nivel": n["nivel"],
            "orden": n["orden"],
            "estado": estado,
            "observacion": fila.get("observacion"),
            "por": fila.get("por"),
            "fecha": fila.get("fecha"),
            "roles": n["roles"] or [],
            "alcance": n["alcance"],
            "puede_aprobar": puede_aprobar,
            "puede_devolver": puede_devolver,
            "es_mio": es_mio,
        })

    docs = _rows(db, """
        SELECT id_solicitud_documento, id_requisito, id_documento, fecha_subida, valido, observaciones
        FROM rida.solicitud_documento
        WHERE id_solicitud = :id
        ORDER BY fecha_subida DESC
    """, {"id": id_solicitud})

    timeline_rows = _rows(db, """
        SELECT b.id_bitacora, b.fecha, b.motor, b.nivel, b.accion, b.tipo_evento,
               b.estado_resultante, b.observaciones, b.id_usuario, b.metadata,
               u.nombre AS usuario_nombre, r.nombre AS usuario_rol_nombre
        FROM rida.bitacora b
        LEFT JOIN usuarios.usuario u ON u.id_usuario = b.id_usuario
        LEFT JOIN usuarios.rol r ON r.id_rol = u.id_rol
        WHERE b.id_solicitud = :id
        ORDER BY b.fecha, b.id_bitacora
    """, {"id": id_solicitud})

    timeline = []
    for r in timeline_rows:
        md = r.get("metadata")
        if isinstance(md, str):
            try:
                import json
                md = json.loads(md)
            except Exception:
                pass
        timeline.append({
            "id_bitacora": r["id_bitacora"],
            "fecha": r["fecha"],
            "motor": r["motor"],
            "nivel": r["nivel"],
            "accion": r["accion"],
            "tipo_evento": r["tipo_evento"],
            "estado_resultante": r["estado_resultante"],
            "observaciones": r["observaciones"],
            "id_usuario": r["id_usuario"],
            "usuario_nombre": r["usuario_nombre"],
            "usuario_rol_nombre": r["usuario_rol_nombre"],
            "metadata": md,
        })

    proc["niveles"] = nivel_responses
    proc["timeline"] = timeline
    proc["documentos"] = docs
    proc["proximo_paso"] = primer
    return proc
