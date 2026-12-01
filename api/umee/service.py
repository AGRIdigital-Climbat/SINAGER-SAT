"""Servicio del módulo UMEE / Respuesta Inmediata.

Fase 1: expediente base sin motor de aprobaciones ni máquina de estados.
Fase 2: gestión documental del checklist (subir/listar/descargar/actualizar validez),
sin condicionar por etapa ni aprobaciones.
Usa rida.solicitud (modalidad RESPUESTA_RAPIDA_UMEE, id 2) como contenedor.
"""

from datetime import date

from fastapi import HTTPException
from sqlalchemy import text
from sqlalchemy.orm import Session

from ..pagination import pagina_limit_offset
from ..edan.service import _validar_geo

MODALIDAD_UMEE = 2
ETAPA_PLACEHOLDER = "BORRADOR"  # neutra: sin motor/estados (fase 1)


def _row(db: Session, query: str, params: dict) -> dict | None:
    result = db.execute(text(query), params).fetchone()
    return dict(result._mapping) if result else None


def _rows(db: Session, query: str, params: dict) -> list:
    result = db.execute(text(query), params).fetchall()
    return [dict(r._mapping) for r in result]


def listar_cat_unidades_militares(db: Session) -> list:
    """Catálogo completo de unidades militares activas (sin paginar)."""
    return _rows(db, """
        SELECT id_unidad AS id_unidad_militar, codigo, nombre, comando, activo
        FROM rida.cat_unidad_militar
        WHERE activo = TRUE
        ORDER BY nombre
    """, {})


def get_evento_geo(db: Session, id_evento_rida: int) -> dict | None:
    return _row(db, """
        SELECT ev.id_evento_rida, e.id_municipio, e.id_departamento,
               m.nombre AS municipio_nombre, d.nombre AS departamento_nombre,
               e.codigo_edan, ce.codigo AS evento_codigo
        FROM rida.evento_rida ev
        JOIN edan.edan e ON e.id_edan = ev.id_edan
        LEFT JOIN shared.municipio m ON m.id = e.id_municipio
        LEFT JOIN shared.departamento d ON d.id = e.id_departamento
        LEFT JOIN rida.cat_estado_evento ce ON ce.id_estado_evento = ev.id_estado
        WHERE ev.id_evento_rida = :id_evento_rida
    """, {"id_evento_rida": id_evento_rida})


def _user_scope(user: dict) -> dict:
    """Scope geográfico efectivo del usuario (roles 1-4: nacional, sin restricción)."""
    rol = user.get("id_rol")
    if rol in (1, 2, 3, 4):
        return {}
    scope = {}
    if user.get("id_municipio"):
        scope["id_municipio"] = user["id_municipio"]
    elif user.get("id_departamento"):
        scope["id_departamento"] = user["id_departamento"]
    return scope


def validar_scope_expediente(db: Session, user: dict, id_solicitud: int) -> dict:
    sol = _row(db, """
        SELECT id_solicitud, id_modalidad, id_municipio, id_departamento, etapa
        FROM rida.solicitud
        WHERE id_solicitud = :id_solicitud
    """, {"id_solicitud": id_solicitud})
    if not sol:
        raise HTTPException(status_code=404, detail="Expediente UMEE no encontrado")
    if sol["id_modalidad"] != MODALIDAD_UMEE:
        raise HTTPException(status_code=404, detail="Expediente UMEE no encontrado")
    _validar_geo(db, user, sol.get("id_departamento"), sol.get("id_municipio"))
    return sol


def crear_expediente(db: Session, id_evento_rida: int, id_usuario: int,
                     observaciones: str | None = None) -> int:
    geo = get_evento_geo(db, id_evento_rida)
    if not geo:
        raise HTTPException(status_code=404, detail=f"Evento RIDA {id_evento_rida} no encontrado")
    if geo["evento_codigo"] == "CERRADO":
        raise HTTPException(status_code=400, detail="El evento RIDA está cerrado; no admite nuevos expedientes")

    query = """
        INSERT INTO rida.solicitud (
            id_evento_rida, id_modalidad, id_municipio, id_departamento,
            id_usuario_crea, observaciones, etapa, fecha_inicio
        )
        VALUES (
            :id_evento_rida, :id_modalidad, :id_municipio, :id_departamento,
            :id_usuario_crea, :observaciones, :etapa, (NOW() AT TIME ZONE 'America/La_Paz')
        )
        RETURNING id_solicitud
    """
    params = {
        "id_evento_rida": id_evento_rida,
        "id_modalidad": MODALIDAD_UMEE,
        "id_municipio": geo["id_municipio"],
        "id_departamento": geo["id_departamento"],
        "id_usuario_crea": id_usuario,
        "observaciones": observaciones,
        "etapa": ETAPA_PLACEHOLDER,
    }
    result = db.execute(text(query), params).fetchone()
    db.commit()
    # Importante: NO se crean filas de aprobaciones ni se inicia motor alguno.
    return result[0]


def listar_expedientes(db: Session, filtros: dict, *, limit: int = 50, skip: int = 0,
                       todos: bool = False, user: dict | None = None) -> tuple[list, int]:
    conds = ["s.id_modalidad = :id_modalidad"]
    params = {"id_modalidad": MODALIDAD_UMEE}

    if filtros.get("id_evento_rida"):
        conds.append("s.id_evento_rida = :id_evento_rida")
        params["id_evento_rida"] = filtros["id_evento_rida"]
    if filtros.get("id_departamento"):
        conds.append("s.id_departamento = :id_departamento")
        params["id_departamento"] = filtros["id_departamento"]
    if filtros.get("id_municipio"):
        conds.append("s.id_municipio = :id_municipio")
        params["id_municipio"] = filtros["id_municipio"]
    if filtros.get("fecha_desde"):
        conds.append("s.fecha_inicio::date >= :fecha_desde")
        params["fecha_desde"] = filtros["fecha_desde"]
    if filtros.get("fecha_hasta"):
        conds.append("s.fecha_inicio::date <= :fecha_hasta")
        params["fecha_hasta"] = filtros["fecha_hasta"]
    if filtros.get("q"):
        conds.append("(e.codigo_edan ILIKE :q OR m.nombre ILIKE :q OR s.observaciones ILIKE :q)")
        params["q"] = f"%{filtros['q']}%"

    if user:
        scope = _user_scope(user)
        if scope.get("id_municipio"):
            conds.append("s.id_municipio = :scope_id_municipio")
            params["scope_id_municipio"] = scope["id_municipio"]
        elif scope.get("id_departamento"):
            conds.append("s.id_departamento = :scope_id_departamento")
            params["scope_id_departamento"] = scope["id_departamento"]

    where = " AND ".join(conds)

    base_from = """
        FROM rida.solicitud s
        JOIN rida.cat_modalidad cm ON cm.id_modalidad = s.id_modalidad
        LEFT JOIN rida.evento_rida ev ON ev.id_evento_rida = s.id_evento_rida
        LEFT JOIN edan.edan e ON e.id_edan = ev.id_edan
        LEFT JOIN rida.cat_estado_evento ce ON ce.id_estado_evento = ev.id_estado
        LEFT JOIN shared.municipio m ON m.id = s.id_municipio
        LEFT JOIN shared.departamento d ON d.id = s.id_departamento
    """

    total = _row(db, f"SELECT COUNT(*) AS total {base_from} WHERE {where}", params)["total"]

    page, page_params = pagina_limit_offset(limit, skip, todos)
    query_params = {**params, **page_params}
    filas = _rows(db, f"""
        SELECT s.id_solicitud, s.id_evento_rida, s.id_modalidad, cm.nombre AS nombre_modalidad,
               s.etapa, s.id_municipio, m.nombre AS nombre_municipio,
               s.id_departamento, d.nombre AS nombre_departamento,
               e.codigo_edan, ce.codigo AS evento_codigo,
               s.fecha_inicio, s.fecha_cierre, s.observaciones, s.id_usuario_crea
        {base_from}
        WHERE {where}
        ORDER BY s.fecha_inicio DESC NULLS LAST, s.id_solicitud DESC
        {page}
    """, query_params)
    return filas, total


def obtener_expediente(db: Session, id_solicitud: int) -> dict | None:
    return _row(db, """
        SELECT s.id_solicitud, s.id_evento_rida, s.id_modalidad, cm.nombre AS nombre_modalidad,
               s.etapa, s.id_municipio, m.nombre AS nombre_municipio,
               s.id_departamento, d.nombre AS nombre_departamento,
               e.codigo_edan, ce.codigo AS evento_codigo,
               s.fecha_inicio, s.fecha_cierre, s.observaciones, s.id_usuario_crea
        FROM rida.solicitud s
        JOIN rida.cat_modalidad cm ON cm.id_modalidad = s.id_modalidad
        LEFT JOIN rida.evento_rida ev ON ev.id_evento_rida = s.id_evento_rida
        LEFT JOIN edan.edan e ON e.id_edan = ev.id_edan
        LEFT JOIN rida.cat_estado_evento ce ON ce.id_estado_evento = ev.id_estado
        LEFT JOIN shared.municipio m ON m.id = s.id_municipio
        LEFT JOIN shared.departamento d ON d.id = s.id_departamento
        WHERE s.id_solicitud = :id_solicitud AND s.id_modalidad = :id_modalidad
    """, {"id_solicitud": id_solicitud, "id_modalidad": MODALIDAD_UMEE})


def get_checklist(db: Session, id_solicitud: int) -> list:
    """Checklist de requisitos de la modalidad UMEE con estado de completitud documental."""
    return _rows(db, """
        SELECT r.id_requisito, r.id_modalidad, r.orden, r.nombre_paso,
               r.id_tipo_documento, r.instancia, r.es_documento, r.es_hito_aprobacion, r.activo,
               CASE WHEN sd.id_solicitud_documento IS NOT NULL THEN TRUE ELSE FALSE END AS completado,
               sd.id_solicitud_documento, sd.id_documento, sd.fecha_subida, sd.valido,
               sd.observaciones AS observaciones_doc
        FROM rida.cat_requisito r
        LEFT JOIN rida.solicitud_documento sd ON sd.id_requisito = r.id_requisito
            AND sd.id_solicitud = :id_solicitud AND sd.valido = TRUE
        WHERE r.id_modalidad = :id_modalidad
        ORDER BY r.orden
    """, {"id_solicitud": id_solicitud, "id_modalidad": MODALIDAD_UMEE})


# ============================================================================
#  FASE 2 - Gestión documental (sin motor de aprobaciones ni estados)
# ============================================================================

def _get_expediente_ctx(db: Session, id_solicitud: int) -> dict:
    """Contexto del expediente UMEE para operaciones documentales (incluye geo y evento)."""
    ctx = _row(db, """
        SELECT s.id_solicitud, s.id_evento_rida, s.id_modalidad, s.id_municipio, s.id_departamento,
               m.id_provincia, ev.id_edan
        FROM rida.solicitud s
        LEFT JOIN shared.municipio m ON m.id = s.id_municipio
        LEFT JOIN rida.evento_rida ev ON ev.id_evento_rida = s.id_evento_rida
        WHERE s.id_solicitud = :id_solicitud
    """, {"id_solicitud": id_solicitud})
    if not ctx:
        raise HTTPException(status_code=404, detail="Expediente UMEE no encontrado")
    if ctx["id_modalidad"] != MODALIDAD_UMEE:
        raise HTTPException(status_code=404, detail="Expediente UMEE no encontrado")
    return ctx


def subir_documento(
    db: Session,
    id_solicitud: int,
    id_requisito: int,
    id_usuario: int,
    path_archivo: str,
    tamano: int,
    hash_sha: str,
    nombre_original: str,
    fecha_documento: date,
    nombre_documento: str,
    observaciones: str | None = None,
) -> int:
    """Sube un PDF a un requisito del expediente UMEE (nueva versión).

    Invalida la versión válida previa del mismo requisito (valido=FALSE) y crea
    un nuevo registro en repositorio.documentos + rida.solicitud_documento.
    No condiciona por etapa ni por aprobaciones.
    """
    ctx = _get_expediente_ctx(db, id_solicitud)

    req = _row(db, """
        SELECT id_requisito, id_modalidad, id_tipo_documento, es_documento
        FROM rida.cat_requisito
        WHERE id_requisito = :id_requisito AND id_modalidad = :id_modalidad
    """, {"id_requisito": id_requisito, "id_modalidad": MODALIDAD_UMEE})
    if not req:
        raise HTTPException(status_code=400, detail="El requisito no pertenece a la modalidad UMEE")
    if not req.get("es_documento", False):
        raise HTTPException(status_code=400, detail="El requisito no es de tipo documento")

    # Marcar versiones válidas anteriores del mismo requisito como no válidas (historial)
    db.execute(text("""
        UPDATE rida.solicitud_documento
        SET valido = FALSE
        WHERE id_solicitud = :id_solicitud AND id_requisito = :id_requisito AND valido = TRUE
    """), {"id_solicitud": id_solicitud, "id_requisito": id_requisito})

    id_documento = db.execute(text("""
        INSERT INTO repositorio.documentos
            (id_edan, id_evento_rida, origen, id_tipo_documento, nombre_original, path_archivo,
             tamano_bytes, hash_sha256, id_usuario_subio,
             id_municipio, id_departamento, id_provincia,
             fecha_documento, nombre_documento, observaciones, tiene_firma_digital)
        VALUES
            (:id_edan, :id_evento_rida, 'RIDA', :id_tipo_documento, :nombre_original, :path_archivo,
             :tamano_bytes, :hash_sha256, :id_usuario_subio,
             :id_municipio, :id_departamento, :id_provincia,
             :fecha_documento, :nombre_documento, :observaciones, FALSE)
        RETURNING id_documento
    """), {
        "id_edan": ctx["id_edan"],
        "id_evento_rida": ctx["id_evento_rida"],
        "id_tipo_documento": req.get("id_tipo_documento"),
        "nombre_original": nombre_original,
        "path_archivo": path_archivo,
        "tamano_bytes": tamano,
        "hash_sha256": hash_sha,
        "id_usuario_subio": id_usuario,
        "id_municipio": ctx["id_municipio"],
        "id_departamento": ctx["id_departamento"],
        "id_provincia": ctx.get("id_provincia"),
        "fecha_documento": fecha_documento,
        "nombre_documento": nombre_documento,
        "observaciones": observaciones,
    }).fetchone()[0]

    id_sd = db.execute(text("""
        INSERT INTO rida.solicitud_documento
            (id_solicitud, id_requisito, id_documento, id_usuario_subio, observaciones, valido, fecha_subida)
        VALUES (:id_solicitud, :id_requisito, :id_documento, :id_usuario_subio, :observaciones, TRUE, NOW())
        RETURNING id_solicitud_documento
    """), {
        "id_solicitud": id_solicitud,
        "id_requisito": id_requisito,
        "id_documento": id_documento,
        "id_usuario_subio": id_usuario,
        "observaciones": observaciones,
    }).fetchone()[0]

    db.commit()
    return id_sd


def listar_documentos(
    db: Session, id_solicitud: int,
    *, limit: int = 50, skip: int = 0, todos: bool = False,
) -> tuple[list, int]:
    """Documentos del expediente UMEE. Dinámico, paginado, más recientes primero."""
    where = "WHERE sd.id_solicitud = :id_solicitud"
    params = {"id_solicitud": id_solicitud}

    total = _row(db, f"""
        SELECT COUNT(*) AS total
        FROM rida.solicitud_documento sd
        {where}
    """, params)["total"]

    page, page_params = pagina_limit_offset(limit, skip, todos)
    query_params = {**params, **page_params}
    rows = _rows(db, f"""
        SELECT sd.id_solicitud_documento, sd.id_solicitud, sd.id_requisito, sd.id_documento,
               sd.id_usuario_subio, sd.fecha_subida, sd.valido, sd.observaciones,
               r.orden, r.nombre_paso, r.instancia, r.es_documento, r.es_hito_aprobacion,
               r.id_tipo_documento,
               d.nombre_original, d.nombre_documento, d.path_archivo, d.tamano_bytes,
               d.fecha_documento, d.tiene_firma_digital
        FROM rida.solicitud_documento sd
        JOIN rida.cat_requisito r ON r.id_requisito = sd.id_requisito
        JOIN repositorio.documentos d ON d.id_documento = sd.id_documento
        {where}
        ORDER BY sd.fecha_subida DESC NULLS LAST, sd.id_solicitud_documento DESC
        {page}
    """, query_params)
    return rows, total


def obtener_documento(db: Session, id_solicitud: int, id_solicitud_documento: int) -> dict | None:
    return _row(db, """
        SELECT sd.id_solicitud_documento, sd.id_solicitud, sd.id_requisito, sd.id_documento,
               sd.id_usuario_subio, sd.fecha_subida, sd.valido, sd.observaciones,
               r.orden, r.nombre_paso, r.instancia, r.es_documento, r.es_hito_aprobacion,
               r.id_tipo_documento,
               d.nombre_original, d.nombre_documento, d.path_archivo, d.tamano_bytes,
               d.fecha_documento, d.tiene_firma_digital
        FROM rida.solicitud_documento sd
        JOIN rida.cat_requisito r ON r.id_requisito = sd.id_requisito
        JOIN repositorio.documentos d ON d.id_documento = sd.id_documento
        WHERE sd.id_solicitud = :id_solicitud AND sd.id_solicitud_documento = :id_sd
    """, {"id_solicitud": id_solicitud, "id_sd": id_solicitud_documento})


def actualizar_documento(db: Session, id_solicitud: int, id_solicitud_documento: int, data: dict) -> dict | None:
    """Actualiza validez/observaciones del vínculo documental (trazabilidad)."""
    doc = obtener_documento(db, id_solicitud, id_solicitud_documento)
    if not doc:
        return None
    set_parts = []
    params = {"id_sd": id_solicitud_documento}
    if "valido" in data and data["valido"] is not None:
        set_parts.append("valido = :valido")
        params["valido"] = data["valido"]
    if "observaciones" in data and data["observaciones"] is not None:
        set_parts.append("observaciones = :observaciones")
        params["observaciones"] = data["observaciones"]
    if set_parts:
        db.execute(text(f"""
            UPDATE rida.solicitud_documento
            SET {", ".join(set_parts)}
            WHERE id_solicitud_documento = :id_sd
        """), params)
        db.commit()
    return obtener_documento(db, id_solicitud, id_solicitud_documento)


# ============================================================================
#  FASE 3 - Datos operativos UMEE (comando incidente y requerimientos)
#  Sin motor de aprobaciones ni estados.
# ============================================================================

def _next_comando_codigo(db: Session, id_solicitud: int) -> str:
    row = _row(db, "SELECT COUNT(*) AS c FROM rida.comando_incidente WHERE id_solicitud = :id",
               {"id": id_solicitud})
    n = (row["c"] or 0) + 1
    return f"CI-{id_solicitud}-{n}"


def listar_comandos(db: Session, id_solicitud: int, *, limit: int = 50, skip: int = 0,
                    todos: bool = False) -> tuple[list, int]:
    where = "WHERE id_solicitud = :id_solicitud"
    params = {"id_solicitud": id_solicitud}
    total = _row(db, f"SELECT COUNT(*) AS total FROM rida.comando_incidente {where}", params)["total"]
    page, page_params = pagina_limit_offset(limit, skip, todos)
    rows = _rows(db, f"""
        SELECT id_comando, id_solicitud, codigo, fecha_conformacion, responsable, estado
        FROM rida.comando_incidente
        {where}
        ORDER BY fecha_conformacion DESC NULLS LAST, id_comando DESC
        {page}
    """, {**params, **page_params})
    return rows, total


def obtener_comando(db: Session, id_solicitud: int, id_comando: int) -> dict | None:
    return _row(db, """
        SELECT id_comando, id_solicitud, codigo, fecha_conformacion, responsable, estado
        FROM rida.comando_incidente
        WHERE id_comando = :id_comando AND id_solicitud = :id_solicitud
    """, {"id_comando": id_comando, "id_solicitud": id_solicitud})


def crear_comando(db: Session, id_solicitud: int, data: dict) -> int:
    codigo = data.get("codigo") or _next_comando_codigo(db, id_solicitud)
    existing = _row(db, "SELECT 1 AS ok FROM rida.comando_incidente WHERE codigo = :codigo", {"codigo": codigo})
    if existing:
        raise HTTPException(status_code=400, detail=f"Ya existe un comando con codigo '{codigo}'")
    result = db.execute(text("""
        INSERT INTO rida.comando_incidente (id_solicitud, codigo, fecha_conformacion, responsable, estado)
        VALUES (:id_solicitud, :codigo, :fecha_conformacion, :responsable, :estado)
        RETURNING id_comando
    """), {
        "id_solicitud": id_solicitud,
        "codigo": codigo,
        "fecha_conformacion": data.get("fecha_conformacion"),
        "responsable": data.get("responsable"),
        "estado": data.get("estado") or "ACTIVO",
    }).fetchone()
    db.commit()
    return result[0]


def actualizar_comando(db: Session, id_solicitud: int, id_comando: int, data: dict) -> dict | None:
    if not obtener_comando(db, id_solicitud, id_comando):
        return None
    allowed = ("codigo", "fecha_conformacion", "responsable", "estado")
    set_parts, params = [], {"id_comando": id_comando, "id_solicitud": id_solicitud}
    for k in allowed:
        if k in data and data[k] is not None:
            set_parts.append(f"{k} = :{k}")
            params[k] = data[k]
    if set_parts:
        db.execute(text(f"""
            UPDATE rida.comando_incidente SET {", ".join(set_parts)}
            WHERE id_comando = :id_comando AND id_solicitud = :id_solicitud
        """), params)
        db.commit()
    return obtener_comando(db, id_solicitud, id_comando)


def listar_requerimientos(db: Session, id_solicitud: int, *, limit: int = 50, skip: int = 0,
                          todos: bool = False) -> tuple[list, int]:
    where = "WHERE id_solicitud = :id_solicitud"
    params = {"id_solicitud": id_solicitud}
    total = _row(db, f"SELECT COUNT(*) AS total FROM rida.requerimiento_umee {where}", params)["total"]
    page, page_params = pagina_limit_offset(limit, skip, todos)
    rows = _rows(db, f"""
        SELECT id_requerimiento, id_comando, id_solicitud, informe_necesidades, prioridad, fecha, estado
        FROM rida.requerimiento_umee
        {where}
        ORDER BY fecha DESC NULLS LAST, id_requerimiento DESC
        {page}
    """, {**params, **page_params})
    return rows, total


def obtener_requerimiento(db: Session, id_solicitud: int, id_requerimiento: int) -> dict | None:
    return _row(db, """
        SELECT id_requerimiento, id_comando, id_solicitud, informe_necesidades, prioridad, fecha, estado
        FROM rida.requerimiento_umee
        WHERE id_requerimiento = :id_requerimiento AND id_solicitud = :id_solicitud
    """, {"id_requerimiento": id_requerimiento, "id_solicitud": id_solicitud})


def crear_requerimiento(db: Session, id_solicitud: int, data: dict) -> int:
    id_comando = data.get("id_comando")
    if id_comando is not None:
        cmd = obtener_comando(db, id_solicitud, id_comando)
        if not cmd:
            raise HTTPException(status_code=400, detail="El comando de incidente no pertenece a este expediente")
    prioridad = data.get("prioridad") if data.get("prioridad") is not None else 3
    result = db.execute(text("""
        INSERT INTO rida.requerimiento_umee (id_comando, id_solicitud, informe_necesidades, prioridad, fecha, estado)
        VALUES (:id_comando, :id_solicitud, :informe_necesidades, :prioridad, :fecha, :estado)
        RETURNING id_requerimiento
    """), {
        "id_comando": id_comando,
        "id_solicitud": id_solicitud,
        "informe_necesidades": data.get("informe_necesidades"),
        "prioridad": prioridad,
        "fecha": data.get("fecha"),
        "estado": data.get("estado") or "PENDIENTE",
    }).fetchone()
    db.commit()
    return result[0]


def actualizar_requerimiento(db: Session, id_solicitud: int, id_requerimiento: int, data: dict) -> dict | None:
    if not obtener_requerimiento(db, id_solicitud, id_requerimiento):
        return None
    if "id_comando" in data and data["id_comando"] is not None:
        cmd = obtener_comando(db, id_solicitud, data["id_comando"])
        if not cmd:
            raise HTTPException(status_code=400, detail="El comando de incidente no pertenece a este expediente")
    allowed = ("id_comando", "informe_necesidades", "prioridad", "fecha", "estado")
    set_parts, params = [], {"id_requerimiento": id_requerimiento, "id_solicitud": id_solicitud}
    for k in allowed:
        if k in data and data[k] is not None:
            set_parts.append(f"{k} = :{k}")
            params[k] = data[k]
    if set_parts:
        db.execute(text(f"""
            UPDATE rida.requerimiento_umee SET {", ".join(set_parts)}
            WHERE id_requerimiento = :id_requerimiento AND id_solicitud = :id_solicitud
        """), params)
        db.commit()
    return obtener_requerimiento(db, id_solicitud, id_requerimiento)


# ============================================================================
#  FASE 4 - Suministros, almacen y logistica (registro, sin aprobaciones)
# ============================================================================

def _get_almacen_stock_info(db: Session, id_almacen: int | None = None) -> dict | None:
    if id_almacen is None:
        return None
    return _row(db, "SELECT id_almacen, nombre, nivel, id_municipio, id_departamento, estado FROM rida.almacen WHERE id_almacen = :id",
                {"id": id_almacen})


def listar_disponibilidad(db: Session, *, id_almacen: int | None = None, id_articulo: int | None = None,
                          q: str | None = None, limit: int = 50, skip: int = 0,
                          todos: bool = False) -> tuple[list, int]:
    """Disponibilidad de stock por almacen/articulo (registro informativo)."""
    conds = ["1=1"]
    params = {}
    if id_almacen is not None:
        conds.append("s.id_almacen = :id_almacen")
        params["id_almacen"] = id_almacen
    if id_articulo is not None:
        conds.append("s.id_articulo = :id_articulo")
        params["id_articulo"] = id_articulo
    if q:
        conds.append("(a.nombre ILIKE :q OR al.nombre ILIKE :q)")
        params["q"] = f"%{q}%"
    where = " AND ".join(conds)
    base = """
        FROM rida.almacen_stock s
        JOIN rida.cat_articulo a ON a.id_articulo = s.id_articulo
        JOIN rida.almacen al ON al.id_almacen = s.id_almacen
    """
    total = _row(db, f"SELECT COUNT(*) AS total {base} WHERE {where}", params)["total"]
    page, page_params = pagina_limit_offset(limit, skip, todos)
    rows = _rows(db, f"""
        SELECT s.id_stock, s.id_almacen, al.nombre AS nombre_almacen,
               s.id_articulo, a.nombre AS nombre_articulo, a.unidad_de_medida,
               s.lote, s.fecha_vencimiento, s.cantidad_disponible, s.fecha_ultima_actualizacion AS ultima_actualizacion
        {base}
        WHERE {where}
        ORDER BY al.nombre, a.nombre, s.lote NULLS LAST
        {page}
    """, {**params, **page_params})
    return rows, total


def _next_nro_solicitud_salida(db: Session, id_solicitud: int) -> str:
    row = _row(db, "SELECT COUNT(*) AS c FROM rida.almacen_solicitud WHERE id_solicitud = :id", {"id": id_solicitud})
    n = (row["c"] or 0) + 1
    return f"SAL-UMEE-{id_solicitud}-{n:04d}"


def listar_solicitudes_salida(db: Session, id_solicitud: int, *, limit: int = 50, skip: int = 0,
                              todos: bool = False) -> tuple[list, int]:
    where = "WHERE s.id_solicitud = :id_solicitud"
    params = {"id_solicitud": id_solicitud}
    total = _row(db, f"SELECT COUNT(*) AS total FROM rida.almacen_solicitud s {where}", params)["total"]
    page, page_params = pagina_limit_offset(limit, skip, todos)
    rows = _rows(db, f"""
        SELECT s.id_solicitud_salida, s.nro_solicitud, s.id_solicitud, s.id_almacen,
               s.id_municipio, s.id_departamento, s.tipo, s.motivo, s.id_usuario_solicita,
               s.fecha_solicitud, s.estado, s.observaciones
        FROM rida.almacen_solicitud s
        {where}
        ORDER BY s.fecha_solicitud DESC NULLS LAST, s.id_solicitud_salida DESC
        {page}
    """, {**params, **page_params})
    return rows, total


def obtener_solicitud_salida(db: Session, id_solicitud: int, id_solicitud_salida: int) -> dict | None:
    sol = _row(db, """
        SELECT s.id_solicitud_salida, s.nro_solicitud, s.id_solicitud, s.id_almacen,
               s.id_municipio, s.id_departamento, s.tipo, s.motivo, s.id_usuario_solicita,
               s.fecha_solicitud, s.estado, s.observaciones
        FROM rida.almacen_solicitud s
        WHERE s.id_solicitud_salida = :id AND s.id_solicitud = :id_solicitud
    """, {"id": id_solicitud_salida, "id_solicitud": id_solicitud})
    if not sol:
        return None
    detalle = _rows(db, """
        SELECT id_detalle_sol_salida, id_solicitud_salida, id_articulo,
               cantidad_solicitada, cantidad_atendida, observaciones
        FROM rida.almacen_solicitud_detalle
        WHERE id_solicitud_salida = :id
        ORDER BY id_detalle_sol_salida
    """, {"id": id_solicitud_salida})
    sol["detalle"] = detalle
    return sol


def crear_solicitud_salida(db: Session, id_solicitud: int, data: dict, id_usuario: int) -> int:
    ctx = _get_expediente_ctx(db, id_solicitud)
    nro = _next_nro_solicitud_salida(db, id_solicitud)
    tipo = data.get("tipo") or "DESPACHO"
    if tipo not in ("DESPACHO", "MERMA", "VENCIMIENTO", "OTRO"):
        raise HTTPException(status_code=400, detail="tipo inválido")
    id_almacen = data.get("id_almacen")
    id_municipio = data.get("id_municipio") or ctx.get("id_municipio")
    id_departamento = data.get("id_departamento") or ctx.get("id_departamento")
    result = db.execute(text("""
        INSERT INTO rida.almacen_solicitud
            (nro_solicitud, id_solicitud, id_almacen, id_municipio, id_departamento,
             tipo, motivo, id_usuario_solicita, estado, observaciones, fecha_solicitud)
        VALUES (:nro, :id_solicitud, :id_almacen, :id_municipio, :id_departamento,
                :tipo, :motivo, :id_usuario, 'SOLICITADA', :observaciones, NOW())
        RETURNING id_solicitud_salida
    """), {
        "nro": nro, "id_solicitud": id_solicitud, "id_almacen": id_almacen,
        "id_municipio": id_municipio, "id_departamento": id_departamento,
        "tipo": tipo, "motivo": data.get("motivo"),
        "id_usuario": id_usuario, "observaciones": data.get("observaciones"),
    }).fetchone()
    id_sol_salida = result[0]
    for det in (data.get("detalle") or []):
        db.execute(text("""
            INSERT INTO rida.almacen_solicitud_detalle
                (id_solicitud_salida, id_articulo, cantidad_solicitada, observaciones)
            VALUES (:id_sol, :id_articulo, :cantidad, :obs)
        """), {
            "id_sol": id_sol_salida,
            "id_articulo": det.get("id_articulo"),
            "cantidad": det.get("cantidad_solicitada"),
            "obs": det.get("observaciones"),
        })
    db.commit()
    return id_sol_salida


# ============================================================================
#  FASE 4/5 - Entregas y logistica (registro, sin aprobaciones)
#  Reutiliza rida.entrega + rida.entrega_detalle. Distribucion a unidades
#  militares via id_unidad_militar.
# ============================================================================

def _next_nro_entrega(db: Session, id_solicitud: int) -> str:
    row = _row(db, "SELECT COUNT(*) AS c FROM rida.entrega WHERE id_solicitud = :id", {"id": id_solicitud})
    n = (row["c"] or 0) + 1
    return f"ENT-UMEE-{id_solicitud}-{n:04d}"


def _validar_unidad_militar(db: Session, id_unidad_militar: int | None):
    if id_unidad_militar is None:
        return
    row = _row(db, "SELECT 1 AS ok FROM rida.cat_unidad_militar WHERE id_unidad = :id", {"id": id_unidad_militar})
    if not row:
        raise HTTPException(status_code=400, detail="Unidad militar no encontrada")


def listar_entregas(db: Session, id_solicitud: int, *, limit: int = 50, skip: int = 0,
                    todos: bool = False) -> tuple[list, int]:
    where = "WHERE e.id_solicitud = :id_solicitud"
    params = {"id_solicitud": id_solicitud}
    total = _row(db, f"SELECT COUNT(*) AS total FROM rida.entrega e {where}", params)["total"]
    page, page_params = pagina_limit_offset(limit, skip, todos)
    rows = _rows(db, f"""
        SELECT e.id_entrega, e.id_solicitud, e.id_almacen, e.tipo, e.id_unidad_militar,
               um.nombre AS nombre_unidad_militar,
               e.responsable, e.transporte, e.placa,
               e.fecha_salida, e.fecha_despacho, e.fecha_entrega,
               e.estado, e.estado_despacho, e.estado_nuevo, e.nro_orden,
               e.observaciones, e.observaciones_acta
        FROM rida.entrega e
        LEFT JOIN rida.cat_unidad_militar um ON um.id_unidad = e.id_unidad_militar
        {where}
        ORDER BY e.id_entrega DESC
        {page}
    """, {**params, **page_params})
    return rows, total


def _fetch_entrega_detalle(db: Session, id_entrega: int) -> list:
    return _rows(db, """
        SELECT id_detalle, id_entrega, id_articulo, cantidad, peso_kg, valor_bs,
               lote, fecha_vencimiento, cantidad_despachada, cantidad_entregada_acumulada
        FROM rida.entrega_detalle
        WHERE id_entrega = :id
        ORDER BY id_detalle
    """, {"id": id_entrega})


def obtener_entrega(db: Session, id_solicitud: int, id_entrega: int) -> dict | None:
    row = _row(db, """
        SELECT e.id_entrega, e.id_solicitud, e.id_almacen, e.tipo, e.id_unidad_militar,
               um.nombre AS nombre_unidad_militar,
               e.responsable, e.transporte, e.placa,
               e.fecha_salida, e.fecha_despacho, e.fecha_entrega,
               e.estado, e.estado_despacho, e.estado_nuevo, e.nro_orden,
               e.observaciones, e.observaciones_acta
        FROM rida.entrega e
        LEFT JOIN rida.cat_unidad_militar um ON um.id_unidad = e.id_unidad_militar
        WHERE e.id_entrega = :id AND e.id_solicitud = :id_solicitud
    """, {"id": id_entrega, "id_solicitud": id_solicitud})
    if not row:
        return None
    row["detalle"] = _fetch_entrega_detalle(db, id_entrega)
    return row


def crear_entrega(db: Session, id_solicitud: int, data: dict, id_usuario: int) -> int:
    _get_expediente_ctx(db, id_solicitud)
    _validar_unidad_militar(db, data.get("id_unidad_militar"))
    nro = data.get("nro_orden") or _next_nro_entrega(db, id_solicitud)
    tipo = data.get("tipo") or "EQUIPAMIENTO_UMEE"
    estado = data.get("estado") or "REGISTRADA"
    estado_despacho = data.get("estado_despacho") or "GENERADA"
    # Validaciones basicas contra checks conocidos
    tipos_ok = ("AYUDA_HUMANITARIA", "INSUMOS_REHABILITACION", "EQUIPAMIENTO_UMEE")
    if tipo not in tipos_ok:
        raise HTTPException(status_code=400, detail=f"tipo invalido (permitidos: {tipos_ok})")
    ed_ok = ("GENERADA", "EN_PREPARACION", "PREPARADA", "DESPACHADA")
    if estado_despacho and estado_despacho not in ed_ok:
        raise HTTPException(status_code=400, detail=f"estado_despacho invalido (permitidos: {ed_ok})")
    en_ok = ("BORRADOR", "DESPACHADA", "ENTREGADA_PARCIAL", "ENTREGADA_TOTAL", "CERRADA", "ANULADA")
    estado_nuevo = data.get("estado_nuevo")
    if estado_nuevo and estado_nuevo not in en_ok:
        raise HTTPException(status_code=400, detail=f"estado_nuevo invalido (permitidos: {en_ok})")

    result = db.execute(text("""
        INSERT INTO rida.entrega
            (id_solicitud, id_almacen, tipo, id_unidad_militar, responsable, transporte, placa,
             fecha_salida, fecha_despacho, fecha_entrega, estado, estado_despacho, estado_nuevo,
             nro_orden, observaciones, observaciones_acta, id_usuario_crea)
        VALUES (:id_solicitud, :id_almacen, :tipo, :id_unidad_militar, :responsable, :transporte, :placa,
                :fecha_salida, :fecha_despacho, :fecha_entrega, :estado, :estado_despacho, :estado_nuevo,
                :nro_orden, :observaciones, :observaciones_acta, :id_usuario)
        RETURNING id_entrega
    """), {
        "id_solicitud": id_solicitud,
        "id_almacen": data.get("id_almacen"),
        "tipo": tipo,
        "id_unidad_militar": data.get("id_unidad_militar"),
        "responsable": data.get("responsable"),
        "transporte": data.get("transporte"),
        "placa": data.get("placa"),
        "fecha_salida": data.get("fecha_salida"),
        "fecha_despacho": data.get("fecha_despacho"),
        "fecha_entrega": data.get("fecha_entrega"),
        "estado": estado,
        "estado_despacho": estado_despacho,
        "estado_nuevo": estado_nuevo,
        "nro_orden": nro,
        "observaciones": data.get("observaciones"),
        "observaciones_acta": data.get("observaciones_acta"),
        "id_usuario": id_usuario,
    }).fetchone()
    id_entrega = result[0]
    for det in (data.get("detalle") or []):
        cant = det.get("cantidad")
        db.execute(text("""
            INSERT INTO rida.entrega_detalle
                (id_entrega, id_articulo, cantidad, peso_kg, valor_bs, lote, fecha_vencimiento,
                 cantidad_despachada, cantidad_entregada_acumulada)
            VALUES (:id_entrega, :id_articulo, :cantidad, :peso_kg, :valor_bs, :lote, :fecha_vencimiento,
                    :cantidad_despachada, :cantidad_entregada_acumulada)
        """), {
            "id_entrega": id_entrega,
            "id_articulo": det.get("id_articulo"),
            "cantidad": cant,
            "peso_kg": det.get("peso_kg"),
            "valor_bs": det.get("valor_bs"),
            "lote": det.get("lote"),
            "fecha_vencimiento": det.get("fecha_vencimiento"),
            "cantidad_despachada": det.get("cantidad_despachada") if det.get("cantidad_despachada") is not None else cant,
            "cantidad_entregada_acumulada": det.get("cantidad_entregada_acumulada") or 0,
        })
    db.commit()
    return id_entrega


def actualizar_entrega(db: Session, id_solicitud: int, id_entrega: int, data: dict, id_usuario: int) -> dict | None:
    if not obtener_entrega(db, id_solicitud, id_entrega):
        return None
    if "id_unidad_militar" in data:
        _validar_unidad_militar(db, data.get("id_unidad_militar"))
    if data.get("estado_despacho") and data["estado_despacho"] not in ("GENERADA", "EN_PREPARACION", "PREPARADA", "DESPACHADA"):
        raise HTTPException(status_code=400, detail="estado_despacho invalido")
    if data.get("estado_nuevo") and data["estado_nuevo"] not in ("BORRADOR", "DESPACHADA", "ENTREGADA_PARCIAL", "ENTREGADA_TOTAL", "CERRADA", "ANULADA"):
        raise HTTPException(status_code=400, detail="estado_nuevo invalido")
    if data.get("tipo") and data["tipo"] not in ("AYUDA_HUMANITARIA", "INSUMOS_REHABILITACION", "EQUIPAMIENTO_UMEE"):
        raise HTTPException(status_code=400, detail="tipo invalido")
    allowed = ("id_almacen","tipo","id_unidad_militar","responsable","transporte","placa","fecha_salida",
               "fecha_despacho","fecha_entrega","estado","estado_despacho","estado_nuevo","nro_orden",
               "observaciones","observaciones_acta")
    set_parts, params = [], {"id": id_entrega, "id_solicitud": id_solicitud}
    for k in allowed:
        if k in data and data[k] is not None:
            set_parts.append(f"{k} = :{k}")
            params[k] = data[k]
    if set_parts:
        set_parts.append("id_usuario_modifica = :id_usuario_mod")
        params["id_usuario_mod"] = id_usuario
        db.execute(text(f"UPDATE rida.entrega SET {', '.join(set_parts)} WHERE id_entrega = :id AND id_solicitud = :id_solicitud"), params)
        db.commit()
    return obtener_entrega(db, id_solicitud, id_entrega)


def actualizar_entrega_detalle(db: Session, id_solicitud: int, id_entrega: int, id_detalle: int, data: dict) -> dict | None:
    ent = obtener_entrega(db, id_solicitud, id_entrega)
    if not ent:
        return None
    det = _row(db, "SELECT id_detalle FROM rida.entrega_detalle WHERE id_detalle = :id AND id_entrega = :id_entrega",
               {"id": id_detalle, "id_entrega": id_entrega})
    if not det:
        return None
    allowed = ("cantidad","peso_kg","valor_bs","lote","fecha_vencimiento","cantidad_despachada","cantidad_entregada_acumulada")
    set_parts, params = [], {"id": id_detalle}
    for k in allowed:
        if k in data and data[k] is not None:
            set_parts.append(f"{k} = :{k}")
            params[k] = data[k]
    if set_parts:
        db.execute(text(f"UPDATE rida.entrega_detalle SET {', '.join(set_parts)} WHERE id_detalle = :id"), params)
        db.commit()
    return obtener_entrega(db, id_solicitud, id_entrega)


def _checklist_instancia1_umee(db: Session, id_solicitud: int) -> bool:
    fila = _row(db, """
        SELECT COUNT(*) AS total,
               COUNT(sd.id_solicitud_documento) AS completados
        FROM rida.cat_requisito r
        LEFT JOIN rida.solicitud_documento sd
          ON sd.id_requisito = r.id_requisito
         AND sd.id_solicitud = :id_solicitud AND sd.valido = TRUE
        WHERE r.id_modalidad = :id_modalidad AND r.instancia = 1 AND r.es_documento = TRUE
    """, {"id_solicitud": id_solicitud, "id_modalidad": MODALIDAD_UMEE})
    return bool(fila and fila["total"] > 0 and fila["completados"] >= fila["total"])


def enviar_expediente(db: Session, id_solicitud: int, id_usuario: int, user: dict,
                      observaciones: str | None = None) -> dict:
    sol = validar_scope_expediente(db, user, id_solicitud)
    from ..motor_aprobacion import service as _ms

    if sol["etapa"] in ("EN_APROBACION", "APROBADA", "AUTORIZADA", "DESPACHADA", "ENTREGADA", "CERRADA"):
        resultado = _ms.obtener_aprobacion(db, id_solicitud, "RESPUESTA_INMEDIATA", user)
        return {"solicitud": sol, "aprobacion": resultado, "enviado": False}

    if sol["etapa"] != "BORRADOR" and sol["etapa"] != "ENVIADA":
        raise HTTPException(status_code=409, detail=f"No se puede enviar a aprobación desde {sol['etapa']}")

    if not _checklist_instancia1_umee(db, id_solicitud):
        raise HTTPException(
            status_code=409,
            detail="El expediente UMEE exige el checklist de instancia 1 completo antes de enviarlo a aprobación",
        )

    db.execute(text("""
        UPDATE rida.solicitud
        SET etapa = 'ENVIADA', fecha_inicio = COALESCE(fecha_inicio, (NOW() AT TIME ZONE 'America/La_Paz'))
        WHERE id_solicitud = :id
    """), {"id": id_solicitud})
    db.execute(text("""
        INSERT INTO rida.bitacora (id_solicitud, paso_orden, paso_nombre, accion, estado_resultante, observaciones, id_usuario, tipo_evento, metadata)
        VALUES (:id, 0, 'Envío UMEE a aprobación', 'ENVIAR_UMEE', 'ENVIADA', :obs, :usr, 'UMEE_ENVIADO',
                CAST(:meta AS jsonb))
    """), {
        "id": id_solicitud, "obs": observaciones, "usr": id_usuario,
        "meta": '{"motor":"RESPUESTA_INMEDIATA"}',
    })
    db.commit()
    resultado = _ms.iniciar_motor(db, id_solicitud, "RESPUESTA_INMEDIATA", user)
    return {"solicitud": _row(db, "SELECT id_solicitud, etapa FROM rida.solicitud WHERE id_solicitud=:id", {"id": id_solicitud}), "aprobacion": resultado, "enviado": True}