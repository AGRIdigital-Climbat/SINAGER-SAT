"""Servicio de Ayuda Humanitaria: Work Queue VIDECI (pasos 4-9).

Espeja el motor de visaciones de api/rida/solicitudes/service.py (mismos
estados por nivel, misma regla de devolucion) con DOS diferencias de diseño
(AYUDA_HUMANITARIA_BACKEND.md v1.2):

1. La cadena es SECUENCIAL: no se puede aprobar un nivel sin que el anterior
   este aprobado (en el motor de visaciones se puede saltar niveles).
2. El badge NO se almacena: se deriva en cada lectura (regla 3). La cabecera
   `solicitud.etapa` solo se toca en 3 anclas: EN_APROBACION (iniciar),
   RECHAZADA y CERRADA (cadena completa).

El expediente ES la `solicitud` (sin columnas nuevas): el evento, municipio y
departamento se resuelven por `solicitud.id_evento_rida -> evento_rida -> edan`.
"""

import json
import math
from datetime import date, datetime

from fastapi import HTTPException
from sqlalchemy import text
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from . import motor_asignacion

# ============================================================================
#  Helpers SQL (mismo patron que el resto de la API)
# ============================================================================

def _row(db: Session, query: str, params: dict) -> dict | None:
    result = db.execute(text(query), params).fetchone()
    return dict(result._mapping) if result else None


def _rows(db: Session, query: str, params: dict) -> list:
    result = db.execute(text(query), params).fetchall()
    return [dict(r._mapping) for r in result]


# ============================================================================
#  Constantes del motor (FUENTE DE VERDAD: rida.workflow_nivel / workflow_definicion
#  codigo='AYUDA_HUMANITARIA', ejecutado por api.motor_aprobacion.service).
#  Alineado a Ley 602/2014 y DS 2342/2015 (SISRADE/COE, respuesta y rehabilitación).
# ============================================================================

NIVELES_AYUDA = ["evaluacion", "determinacion", "autorizacion",
                 "almacen", "despacho", "entrega", "cierre"]

ETIQUETA_NIVEL = {
    "evaluacion": "Evaluación Nacional",
    "determinacion": "Determinación de artículos",
    "autorizacion": "Autorización",
    "almacen": "Almacén / preparación de orden",
    "despacho": "Despacho",
    "entrega": "Entrega / acta de recepción",
    "cierre": "Cierre",
}

# Referencia documental (NO fuente de verdad). La fuente de verdad es workflow_nivel en BD.
ROLES_NIVEL_REF = {
    "evaluacion": (3, 9),
    "determinacion": (3, 9),
    "autorizacion": (3, 9),
    "almacen": (14, 3, 9),
    "despacho": (14, 9),
    "entrega": (6, 3, 9),
    "cierre": (3, 9),
}
ALCANCE_NIVEL_REF = {
    "evaluacion": "nacional",
    "determinacion": "nacional",
    "autorizacion": "nacional",
    "almacen": "departamento",
    "despacho": "departamento",
    "entrega": "departamento",
    "cierre": "nacional",
}
BADGE_POR_NIVEL_REF = {
    "evaluacion": "EN_APROBACION",
    "determinacion": "APROBADA",
    "autorizacion": "AUTORIZADA",
    "almacen": "EN_PREPARACION",
    "despacho": "DESPACHADA",
    "entrega": "ENTREGADA",
    "cierre": "ENTREGADA",
}
# Compatibilidad con código legado interno
ROLES_NIVEL = ROLES_NIVEL_REF
ALCANCE_NIVEL = ALCANCE_NIVEL_REF
BADGE_POR_NIVEL = BADGE_POR_NIVEL_REF

ROLES_ADMIN = (1, 2)
OBS_MIN = 10

# v2.85.2: el Work Queue de Ayuda Humanitaria SOLO muestra solicitudes
# id_modalidad=1 (Ayuda Humanitaria). UMEE (2) y Rehabilitacion (3/4) tienen
# sus APIs propias. Para auditoria: ?todas_modalidades=true en el listado.
MODALIDAD_AH = 1

# Etapas visibles en el Work Queue: desde ENVIADA (v2.60.0: la solicitud nace
# ahi, sin BORRADOR ni acciones revisar/validar; candidata al paso 4) hasta
# CERRADA/RECHAZADA.
ETAPAS_COLA = (
    "ENVIADA", "EN_APROBACION", "APROBADA", "AUTORIZADA", "EN_SUMINISTROS",
    "DESPACHO_AUTORIZADO", "DESPACHADA", "EN_TRANSPORTE", "RECIBIDA",
    "EN_DISTRIBUCION", "ENTREGADA", "CERRADA", "RECHAZADA",
)


# ============================================================================
#  Catalogos
# ============================================================================

def listar_estados(db: Session) -> list:
    return _rows(db, """
        SELECT id_estado_rida, codigo, nombre, tono, orden, activo
        FROM rida.cat_estado_rida
        WHERE activo
        ORDER BY orden
    """, {})


def badge_de(db: Session, codigo: str | None) -> dict | None:
    if not codigo:
        return None
    return _row(db, """
        SELECT id_estado_rida, codigo, nombre, tono
        FROM rida.cat_estado_rida
        WHERE codigo = :c AND activo
    """, {"c": codigo})


def listar_cadena_flujo(db: Session) -> dict:
    """GET /ayuda-humanitaria/aprobacion/cadena: catálogo real del workflow AH.

    Lee `rida.workflow_nivel` (fuente vigente desde v2.70/v2.79), no las tablas
    legadas de aprobaciones. Devuelve niveles, roles, alcance, etapa exigida y
    etapa resultante para que el frontend dibuje la cadena sin replicarla.
    """
    filas = _rows(db, """
        SELECT wn.nivel, wn.orden, wn.roles, wn.alcance, wn.etapa_exigida,
               wn.etapa_resultante, wn.gate_code, wd.codigo AS motor
        FROM rida.workflow_nivel wn
        JOIN rida.workflow_definicion wd ON wd.id_workflow = wn.id_workflow
        WHERE wd.codigo = 'AYUDA_HUMANITARIA'
          AND wn.activo = TRUE
        ORDER BY wn.orden
    """, {})
    ids_roles = sorted({int(r) for f in filas for r in (f.get("roles") or [])}) or [0]
    roles_meta = {f["id_rol"]: f["nombre"] for f in _rows(
        db, "SELECT id_rol, nombre FROM usuarios.rol WHERE id_rol = ANY(:ids)", {"ids": ids_roles}
    )}
    niveles = []
    for f in filas:
        roles = list(f.get("roles") or [])
        niveles.append({
            "codigo": f["nivel"],
            "label": ETIQUETA_NIVEL.get(f["nivel"], f["nivel"].replace("_", " ").title()),
            "roles": roles,
            "nom_roles": [roles_meta.get(r, f"Rol {r}") for r in roles],
            "alcance": f.get("alcance"),
            "orden": f.get("orden"),
            "etapa_exigida": f.get("etapa_exigida"),
            "etapa_resultante": f.get("etapa_resultante"),
            "gate_code": f.get("gate_code"),
        })
    return {
        "motor": "AYUDA_HUMANITARIA",
        "niveles": niveles,
        "default": [n["codigo"] for n in niveles],
        "accesible": {
            "1": [n["codigo"] for n in niveles],
            "2": [n["codigo"] for n in niveles],
            **{str(role): [n["codigo"] for n in niveles if role in n["roles"]]
               for role in ids_roles},
        },
    }


def listar_cadena(db: Session) -> dict:
    """Compatibilidad legada: delega al workflow real (fuente de verdad BD)."""
    return listar_cadena_flujo(db)


# ============================================================================
#  Motor de aprobaciones: cadena, filas y estado derivado
#  Fuente de verdad: rida.workflow_nivel / rida.workflow_aprobacion (motor_aprobacion).
# ============================================================================

def resolver_cadena(db: Session, id_modalidad: int = None) -> list[str]:
    """Cadena activa desde workflow BD (id_modalidad se ignora: AH usa workflow único)."""
    filas = _rows(db, """
        SELECT wn.nivel
        FROM rida.workflow_nivel wn
        JOIN rida.workflow_definicion wd ON wd.id_workflow = wn.id_workflow
        WHERE wd.codigo = 'AYUDA_HUMANITARIA' AND wn.activo = TRUE
        ORDER BY wn.orden
    """, {})
    return [f["nivel"] for f in filas] or list(NIVELES_AYUDA)


def asegurar_aprobaciones(db: Session, id_solicitud: int, id_modalidad: int = None) -> list[str]:
    """Asegura filas pendientes en rida.workflow_aprobacion (tabla real del motor)."""
    wf = _row(db, "SELECT id_workflow FROM rida.workflow_definicion WHERE codigo='AYUDA_HUMANITARIA' AND activo=TRUE", {})
    cadena = resolver_cadena(db, id_modalidad)
    if not wf:
        return cadena
    for nivel in cadena:
        db.execute(text("""
            INSERT INTO rida.workflow_aprobacion (id_solicitud, id_workflow, nivel, estado)
            VALUES (:id, :wf, :nivel, 'pendiente')
            ON CONFLICT (id_solicitud, nivel) DO NOTHING
        """), {"id": id_solicitud, "wf": wf["id_workflow"], "nivel": nivel})
    return cadena


def _get_niveles(db: Session, id_solicitud: int) -> dict:
    filas = _rows(db, """
        SELECT nivel, estado, observacion, por, fecha
        FROM rida.workflow_aprobacion
        WHERE id_solicitud = :id_solicitud
    """, {"id_solicitud": id_solicitud})
    return {f["nivel"]: f for f in filas}


def _estado_nivel(niveles: dict, nivel: str) -> str:
    return (niveles.get(nivel) or {}).get("estado") or "pendiente"


def estado_global(niveles: dict, cadena: list[str], etapa: str | None = None) -> str:
    """Regla 3: badge DERIVADO, nunca almacenado."""
    for nivel in cadena:
        if _estado_nivel(niveles, nivel) == "observado":
            return "OBSERVADA"
    if etapa == "RECHAZADA":
        return "RECHAZADA"
    for nivel in cadena:
        if _estado_nivel(niveles, nivel) != "aprobado":
            return BADGE_POR_NIVEL[nivel]
    return "CERRADA"


def get_aprobaciones(db: Session, id_solicitud: int, user: dict | None = None) -> dict | None:
    """Máquina completa de aprobación AH.

    Fuente de verdad: workflow AYUDA_HUMANITARIA (rida.workflow_nivel/definicion),
    ejecutado por api.motor_aprobacion.service.
    """
    from ..motor_aprobacion import service as motor_service
    u = user or {"id_usuario": None, "id_rol": 1}
    try:
        return motor_service.obtener_aprobacion(db, id_solicitud, "AYUDA_HUMANITARIA", u)
    except HTTPException:
        return None


# ============================================================================
#  Regla 4: autorizacion (rol + alcance) y scope geografico
# ============================================================================

def _niveles_del_usuario(user: dict) -> set[str]:
    """Los admin (1, 2) pueden todos: bypass total, igual que en visaciones."""
    if user.get("id_rol") in ROLES_ADMIN:
        return set(NIVELES_AYUDA)
    return {n for n, roles in ROLES_NIVEL.items() if user.get("id_rol") in roles}


def _alcance_cumple(nivel: str, user: dict, sol: dict) -> bool:
    if ALCANCE_NIVEL[nivel] == "nacional":
        return True
    return (user.get("id_departamento") is not None
            and user["id_departamento"] == sol["id_departamento"])


def validar_nivel(db: Session, user: dict, sol: dict, nivel: str, cadena: list[str]) -> None:
    """Valida usando workflow BD (fuente de verdad)."""
    if nivel not in cadena:
        raise HTTPException(status_code=400, detail=f"El nivel '{nivel}' no pertenece a la cadena AH: {cadena}")
    if user.get("id_rol") in ROLES_ADMIN:
        return
    cfg = _row(db, """
        SELECT wn.roles, wn.alcance
        FROM rida.workflow_nivel wn
        JOIN rida.workflow_definicion wd ON wd.id_workflow=wn.id_workflow
        WHERE wd.codigo='AYUDA_HUMANITARIA' AND wn.nivel=:n AND wn.activo=TRUE
    """, {"n": nivel})
    roles = [int(r) for r in ((cfg or {}).get("roles") or ROLES_NIVEL_REF.get(nivel, ()))]
    alcance = (cfg or {}).get("alcance") or ALCANCE_NIVEL_REF.get(nivel, "nacional")
    if user.get("id_rol") not in roles:
        raise HTTPException(status_code=403, detail=f"Rol {user.get('id_rol')} no autorizado para '{nivel}' (roles permitidos: {roles})")
    if alcance == "departamento":
        if user.get("id_departamento") is None or user.get("id_departamento") != sol.get("id_departamento"):
            raise HTTPException(status_code=403, detail=f"El nivel '{nivel}' exige alcance departamental y el expediente está fuera de su jurisdicción")


def validar_scope(db: Session, user: dict, id_solicitud: int) -> dict:
    """5 (DGR), 9 (VIDECI Dep.) y 14 (Almacen) -> su departamento.
    8 (Alcalde) -> su municipio. Resto: nacional."""
    rol = user.get("id_rol")
    if rol not in (5, 8, 9, 14):
        return {}
    sol = _row(db, """
        SELECT id_municipio, id_departamento FROM rida.solicitud
        WHERE id_solicitud = :id
    """, {"id": id_solicitud})
    if not sol:
        raise HTTPException(status_code=404, detail="Solicitud no encontrada")
    if rol == 8:
        if user.get("id_municipio") is None:
            raise HTTPException(status_code=403, detail="El usuario no tiene municipio asignado")
        if sol["id_municipio"] != user["id_municipio"]:
            raise HTTPException(status_code=403, detail="Solicitud fuera de su municipio")
        return {"id_municipio": sol["id_municipio"]}
    if user.get("id_departamento") is None:
        raise HTTPException(status_code=403, detail="El usuario no tiene departamento asignado")
    if sol["id_departamento"] != user["id_departamento"]:
        raise HTTPException(status_code=403, detail="Solicitud fuera de su departamento")
    return {"id_departamento": sol["id_departamento"]}


# ============================================================================
#  Bitacora
# ============================================================================

def _registrar_paso(db: Session, id_solicitud: int, paso_orden: int, paso_nombre: str,
                    accion: str, estado_resultante: str, observaciones: str | None,
                    id_usuario: int, motor: str = "AYUDA_HUMANITARIA",
                    nivel: str | None = None, tipo_evento: str | None = None,
                    metadata: dict | None = None) -> None:
    id_workflow = None
    wf = _row(db, "SELECT id_workflow FROM rida.workflow_definicion WHERE codigo = :c", {"c": motor})
    if wf:
        id_workflow = wf["id_workflow"]
    db.execute(text("""
        INSERT INTO rida.bitacora
            (id_solicitud, paso_orden, paso_nombre, accion, estado_resultante, observaciones,
             id_usuario, motor, id_workflow, nivel, tipo_evento, metadata)
        VALUES (:id, :orden, :nombre, :accion, :estado, :obs, :usr, :motor, :wf, :nivel,
                :tipo, CAST(:meta AS jsonb))
    """), {"id": id_solicitud, "orden": paso_orden, "nombre": paso_nombre,
           "accion": accion, "estado": estado_resultante, "obs": observaciones,
           "usr": id_usuario, "motor": motor, "wf": id_workflow, "nivel": nivel,
           "tipo": tipo_evento or accion, "meta": json.dumps(metadata or {})})


# ============================================================================
#  Expedientes: listado (Work Queue) y detalle
# ============================================================================

SQL_EXPEDIENTE_BASE = """
    SELECT s.id_solicitud, s.id_evento_rida, s.etapa,
           ev.codigo AS codigo_rida,
           s.id_modalidad, mo.nombre AS nombre_modalidad,
           COALESCE(s.id_municipio, e.id_municipio) AS id_municipio,
           m.nombre AS nombre_municipio,
           COALESCE(s.id_departamento, e.id_departamento) AS id_departamento,
           d.nombre AS nombre_departamento,
           te.nombre AS tipo_evento,
           s.fecha_inicio AS fecha_solicitud
    FROM rida.solicitud s
    JOIN rida.evento_rida ev ON ev.id_evento_rida = s.id_evento_rida
    JOIN rida.cat_modalidad mo ON mo.id_modalidad = s.id_modalidad
    LEFT JOIN edan.edan e ON e.id_edan = ev.id_edan
    LEFT JOIN shared.municipio m ON m.id = COALESCE(s.id_municipio, e.id_municipio)
    LEFT JOIN shared.departamento d ON d.id = COALESCE(s.id_departamento, e.id_departamento)
    LEFT JOIN edan.tipo_evento te ON te.id_tipo_evento = e.id_tipo_evento
"""


def _sol_or_404(db: Session, id_solicitud: int, *,
                solo_ah: bool = True) -> dict:
    """Carga la solicitud o lanza 404.

    v2.85.2: por defecto tambien valida que la solicitud sea de modalidad 1
    (Ayuda Humanitaria). Lanza 409 si es otra modalidad (UMEE/Rehabilitacion),
    para evitar que el frontend abra planes/ordenes AH sobre un expediente de
    otra via."""
    sol = _row(db, """
        SELECT id_solicitud, id_evento_rida, id_modalidad, etapa,
               id_municipio, id_departamento
        FROM rida.solicitud WHERE id_solicitud = :id
    """, {"id": id_solicitud})
    if not sol:
        raise HTTPException(status_code=404, detail="Solicitud no encontrada")
    if solo_ah and int(sol.get("id_modalidad") or 0) != MODALIDAD_AH:
        raise HTTPException(
            status_code=409,
            detail=(f"La solicitud {id_solicitud} no es de Ayuda Humanitaria "
                    f"(id_modalidad={sol['id_modalidad']}). Usa la API "
                    f"correspondiente (UMEE /rida/umee/expedientes o "
                    f"Rehabilitacion /rida/solicitudes?id_modalidad=N)."))
    return sol


def _derivados(db: Session, sol: dict) -> dict:
    """Badge (regla 3), dias_en_estado, asignado, tiene_motor. TODO derivado."""
    from ..motor_aprobacion import service as _ms
    _wf = _ms._workflow(db, "AYUDA_HUMANITARIA")
    cadena = [n["nivel"] for n in _ms._niveles(db, _wf["id_workflow"])]
    niveles = _get_niveles(db, sol["id_solicitud"])
    badge = estado_global(niveles, cadena, sol.get("etapa"))

    # Nivel accionable = primer nivel no aprobado (cadena secuencial).
    accionable = None
    for n in cadena:
        fila = niveles.get(n) or {}
        if (fila.get("estado") or "pendiente") != "aprobado":
            accionable = fila
            break
    fecha_ref = (accionable or {}).get("fecha")
    if fecha_ref is None and niveles:
        fechas = [f["fecha"] for f in niveles.values() if f.get("fecha")]
        fecha_ref = max(fechas) if fechas else None
    dias = (datetime.now() - fecha_ref).days if fecha_ref else None

    id_asignado = (accionable or {}).get("por")
    nombre = None
    if id_asignado:
        u = _row(db, "SELECT nombre FROM usuarios.usuario WHERE id_usuario = :id",
                 {"id": id_asignado})
        nombre = u["nombre"] if u else None

    tiene = _row(db, """
        SELECT 1 AS ok FROM rida.plan_asignacion
        WHERE id_solicitud = :id AND modo='confirmado' AND estado='vigente'
        LIMIT 1
    """, {"id": sol["id_solicitud"]})

    return {
        "estado": badge_de(db, badge),
        "badge": badge,
        "dias_en_estado": dias,
        "id_usuario_asignado": id_asignado,
        "nombre_tecnico": nombre,
        "tiene_motor": bool(tiene),
        "motor_iniciado": bool(niveles),
    }


def listar_expedientes(db: Session, filtros: dict, skip: int, limit: int,
                       todos: bool, user_scope: dict) -> tuple[list, int]:
    """Work Queue: los mas recientes primero. El filtro `estado` es derivado
    (regla 3), asi que se aplica en Python tras calcular el badge: los
    volumenes de la cola son pequenos y `todos` cubre lotes/KPIs.

    v2.85.2: por defecto SOLO lista solicitudes id_modalidad=1 (Ayuda
    Humanitaria). Para ver todas (auditoria): `?todas_modalidades=true`.
    Si llega `id_modalidad` explicito, gana sobre el default."""
    conds = ["s.etapa = ANY(CAST(:etapas AS text[]))"]
    params: dict = {"etapas": list(ETAPAS_COLA)}
    if user_scope.get("id_municipio"):
        conds.append("COALESCE(s.id_municipio, e.id_municipio) = :scope_municipio")
        params["scope_municipio"] = user_scope["id_municipio"]
    elif user_scope.get("id_departamento"):
        conds.append("COALESCE(s.id_departamento, e.id_departamento) = :scope_departamento")
        params["scope_departamento"] = user_scope["id_departamento"]
    # v2.85.2: el Work Queue AH SIEMPRE filtra por modalidad=1 salvo
    # `todas_modalidades=true` (escape hatch para auditoria). Si el cliente
    # manda `id_modalidad` explicito sin `todas_modalidades`, se 422 para
    # evitar confusion entre endpoints.
    if filtros.get("todas_modalidades"):
        pass
    elif filtros.get("id_modalidad") is not None and int(filtros["id_modalidad"]) != MODALIDAD_AH:
        raise HTTPException(
            status_code=422,
            detail=("El Work Queue de Ayuda Humanitaria solo lista "
                    "id_modalidad=1. Use `?todas_modalidades=true` "
                    "(auditoría) o las APIs propias de UMEE / Rehabilitación."))
    else:
        conds.append("s.id_modalidad = :id_modalidad")
        params["id_modalidad"] = MODALIDAD_AH
    if filtros.get("id_departamento"):
        conds.append("COALESCE(s.id_departamento, e.id_departamento) = :id_departamento")
        params["id_departamento"] = filtros["id_departamento"]
    if filtros.get("id_municipio"):
        conds.append("COALESCE(s.id_municipio, e.id_municipio) = :id_municipio")
        params["id_municipio"] = filtros["id_municipio"]
    if filtros.get("tipo_evento"):
        conds.append("te.nombre ILIKE :tipo_evento")
        params["tipo_evento"] = f"%{filtros['tipo_evento']}%"
    if filtros.get("fecha_desde"):
        conds.append("s.fecha_inicio >= CAST(:fecha_desde AS timestamp)")
        params["fecha_desde"] = filtros["fecha_desde"]
    if filtros.get("fecha_hasta"):
        conds.append("s.fecha_inicio < CAST(:fecha_hasta AS timestamp) + INTERVAL '1 day'")
        params["fecha_hasta"] = filtros["fecha_hasta"]
    if filtros.get("q"):
        conds.append("(ev.codigo ILIKE :q OR m.nombre ILIKE :q)")
        params["q"] = f"%{filtros['q']}%"

    rows = _rows(db, SQL_EXPEDIENTE_BASE + " WHERE " + " AND ".join(conds) + """
        ORDER BY s.fecha_inicio DESC, s.id_solicitud DESC
    """, params)

    estado_filtro = filtros.get("estado")
    items = []
    for r in rows:
        deriv = _derivados(db, r)
        if estado_filtro and deriv["badge"] != estado_filtro:
            continue
        items.append({**r, **deriv})
    total = len(items)
    if not todos:
        items = items[skip:skip + limit]
    return items, total


def listar_articulos(db: Session, id_solicitud: int) -> list:
    """Articulos del expediente derivados del plan de asignacion vigente
    (v2.85). Reemplaza a la antigua lectura de solicitud_articulo."""
    return _rows(db, """
        SELECT MIN(d.id_plan_detalle) AS id_solicitud_articulo,
               d.id_articulo, a.nombre AS articulo, a.codigo AS codigo_articulo,
               NULL::int AS id_regla, NULL::varchar AS nombre_regla,
               SUM(d.asignado) AS cantidad,
               MAX(a.unidad_de_medida) AS unidad,
               NULL::bool AS aprobado, 'motor' AS fuente,
               NULL::text AS observaciones,
               MAX(d.fecha_creacion) AS fecha
        FROM rida.plan_asignacion_detalle d
        JOIN rida.plan_asignacion p ON p.id_plan = d.id_plan
        JOIN rida.cat_articulo a ON a.id_articulo = d.id_articulo
        WHERE p.id_solicitud = :id AND p.modo='confirmado' AND p.estado='vigente'
        GROUP BY d.id_articulo, a.nombre, a.codigo
        ORDER BY a.nombre
    """, {"id": id_solicitud})


def _orden_actual(db: Session, id_solicitud: int) -> dict | None:
    return _row(db, """
        SELECT id_entrega, id_almacen, nro_orden, estado, estado_despacho, responsable,
               transporte, placa, fecha_salida, fecha_entrega, firmas,
               id_documento, observaciones_acta, observaciones
        FROM rida.entrega
        WHERE id_solicitud = :id AND tipo = 'AYUDA_HUMANITARIA'
              AND nro_orden IS NOT NULL
        ORDER BY id_entrega DESC
        LIMIT 1
    """, {"id": id_solicitud})


def get_orden_despacho(db: Session, id_solicitud: int) -> dict | None:
    orden = _orden_actual(db, id_solicitud)
    if not orden:
        return None
    orden["detalle"] = _rows(db, """
        SELECT ed.id_detalle, ed.id_articulo, a.nombre AS articulo,
               a.codigo AS codigo_articulo, ed.cantidad, ed.peso_kg, ed.valor_bs
        FROM rida.entrega_detalle ed
        JOIN rida.cat_articulo a ON a.id_articulo = ed.id_articulo
        WHERE ed.id_entrega = :id
        ORDER BY ed.id_detalle
    """, {"id": orden["id_entrega"]})
    return orden


def get_expediente(db: Session, id_solicitud: int, user: dict | None = None) -> dict | None:
    # v2.85.2: valida modalidad=1 (lanza 409 si es UMEE/Rehabilitacion).
    _sol_or_404(db, id_solicitud)
    sol = _row(db, SQL_EXPEDIENTE_BASE + " WHERE s.id_solicitud = :id",
               {"id": id_solicitud})
    if not sol:
        return None
    if user is not None:
        validar_scope(db, user, id_solicitud)
    data = {**sol, **_derivados(db, sol)}
    data["aprobacion"] = get_aprobaciones(db, id_solicitud, user)

    ev = _row(db, """
        SELECT id_solicitud_evaluacion, id_usuario_tecnico, observaciones, fecha
        FROM rida.solicitud_evaluacion
        WHERE id_solicitud = :id
        ORDER BY fecha DESC, id_solicitud_evaluacion DESC
        LIMIT 1
    """, {"id": id_solicitud})
    if ev and ev["id_usuario_tecnico"]:
        u = _row(db, "SELECT nombre FROM usuarios.usuario WHERE id_usuario = :id",
                 {"id": ev["id_usuario_tecnico"]})
        ev["nombre_tecnico"] = u["nombre"] if u else None
    data["evaluacion"] = ev

    data["articulos"] = listar_articulos(db, id_solicitud)
    orden = get_orden_despacho(db, id_solicitud)
    data["orden_despacho"] = orden
    data["acta_recepcion"] = (
        {
            "id_entrega": orden["id_entrega"],
            "nro_orden": orden["nro_orden"],
            "firmas": orden["firmas"],
            "id_documento": orden["id_documento"],
            "observaciones": orden["observaciones_acta"],
        }
        if orden else None
    )

    # Documentos del expediente (repositorio del evento RIDA): SOLO LECTURA.
    from ..repositorio import service as repo_service
    docs, _total = repo_service.list_documentos_by_evento_rida(
        db, sol["id_evento_rida"], todos=True)
    data["documentos"] = docs
    return data


# ============================================================================
#  Regla 0: iniciar el motor
# ============================================================================

def _checklist_instancia1_completo(db: Session, id_solicitud: int) -> bool:
    """Checklist de instancia 1 completo (documentos del UGR).

    v2.60.0: reemplaza el gate que tenia la accion 'validar' (eliminada): el
    motor de Ayuda Humanitaria arranca desde ENVIADA y exige que el UGR haya
    cargado todos sus documentos.
    """
    fila = _row(db, """
        SELECT COUNT(*) AS total,
               COUNT(sd.id_solicitud_documento) AS completados
        FROM rida.cat_requisito r
        LEFT JOIN rida.solicitud_documento sd
          ON sd.id_requisito = r.id_requisito
         AND sd.id_solicitud = :id_solicitud AND sd.valido = TRUE
        WHERE r.id_modalidad = (SELECT id_modalidad FROM rida.solicitud
                                WHERE id_solicitud = :id_solicitud)
          AND r.instancia = 1 AND r.es_documento = TRUE
    """, {"id_solicitud": id_solicitud})
    return bool(fila and fila["total"] > 0 and fila["completados"] >= fila["total"])


def iniciar_motor(db: Session, id_solicitud: int, id_usuario: int,
                  user: dict | None = None, observaciones: str | None = None) -> dict:
    """Inicia motor AH (fuente de verdad: motor_aprobacion + workflow BD)."""
    from ..motor_aprobacion import service as motor_service
    u = user or {"id_usuario": id_usuario, "id_rol": 1}
    # motor_aprobacion valida scope/gate ENVIADA+checklist y crea workflow_aprobacion
    res = motor_service.iniciar_motor(db, id_solicitud, "AYUDA_HUMANITARIA", u)
    if observaciones:
        _registrar_paso(db, id_solicitud, 1, "Inicio del motor de ayuda humanitaria (paso 4)",
                        "INICIAR_AYUDA", "EN_APROBACION", observaciones, id_usuario)
        db.commit()
    return res


# ============================================================================
#  Reglas 1 y 2: aprobar / devolver (cadena SECUENCIAL)
# ============================================================================

def aprobar_nivel(db: Session, id_solicitud: int, nivel: str, id_usuario: int,
                  user: dict | None = None) -> dict:
    """Aprueba nivel AH delegando al motor (fuente de verdad BD)."""
    from ..motor_aprobacion import service as motor_service
    u = user or {"id_usuario": id_usuario, "id_rol": 1}
    return motor_service.aprobar_nivel(db, id_solicitud, "AYUDA_HUMANITARIA", nivel, u, None)


def devolver_nivel(db: Session, id_solicitud: int, nivel: str, observacion: str,
                   id_usuario: int, user: dict | None = None) -> dict:
    """Devuelve nivel AH delegando al motor (fuente de verdad BD)."""
    from ..motor_aprobacion import service as motor_service
    u = user or {"id_usuario": id_usuario, "id_rol": 1}
    return motor_service.devolver_nivel(db, id_solicitud, "AYUDA_HUMANITARIA", nivel, observacion or "", u)


# ============================================================================
#  Acciones de paso (§5.4): cada una ejecuta su logica Y el aprobar(nivel)
# ============================================================================

def guardar_evaluacion(db: Session, id_solicitud: int, id_usuario: int, body,
                       user: dict | None = None) -> dict:
    sol = _sol_or_404(db, id_solicitud)
    if user is not None:
        validar_scope(db, user, id_solicitud)
    if sol["etapa"] != "EN_APROBACION":
        raise HTTPException(
            status_code=409,
            detail=f"El motor debe estar iniciado (etapa EN_APROBACION, actual: {sol['etapa']})")
    db.execute(text("""
        INSERT INTO rida.solicitud_evaluacion (id_solicitud, id_usuario_tecnico, observaciones)
        VALUES (:id, :tec, :obs)
    """), {"id": id_solicitud, "tec": body.id_usuario_tecnico or id_usuario,
           "obs": body.observaciones})
    _registrar_paso(db, id_solicitud, 1, "Evaluación técnica", "GUARDAR_EVALUACION",
                    "EN_APROBACION", body.observaciones, id_usuario, nivel="evaluacion",
                    tipo_evento="EVALUACION_GUARDADA")
    db.commit()
    from ..motor_aprobacion import service as _ms
    resultado = _ms.aprobar_nivel(db, id_solicitud, "AYUDA_HUMANITARIA", "evaluacion", user or {"id_usuario": id_usuario, "id_rol": 1}, None)
    return _schema_aprobaciones_ayuda(db, resultado, id_solicitud)


def autorizar_ayuda(db: Session, id_solicitud: int, id_usuario: int,
                    user: dict | None = None) -> dict:
    from ..motor_aprobacion import service as _ms
    resultado = _ms.aprobar_nivel(db, id_solicitud, "AYUDA_HUMANITARIA", "autorizacion", user or {"id_usuario": id_usuario, "id_rol": 1}, None)
    return _schema_aprobaciones_ayuda(db, resultado, id_solicitud)


def rechazar_ayuda(db: Session, id_solicitud: int, id_usuario: int,
                   user: dict | None = None, observaciones: str | None = None) -> dict:
    sol = _sol_or_404(db, id_solicitud)
    if user is not None:
        validar_scope(db, user, id_solicitud)
    if sol["etapa"] not in ("ENVIADA", "EN_APROBACION"):
        raise HTTPException(
            status_code=400,
            detail=f"Solo se puede rechazar desde ENVIADA o EN_APROBACION "
                   f"(actual: {sol['etapa']})")
    db.execute(text("""
        UPDATE rida.solicitud SET etapa = 'RECHAZADA' WHERE id_solicitud = :id
    """), {"id": id_solicitud})
    _registrar_paso(db, id_solicitud, 1, "Rechazo del expediente", "RECHAZAR",
                    "RECHAZADA", observaciones, id_usuario)
    db.commit()
    return {
        "id_solicitud": id_solicitud,
        "etapa": "RECHAZADA",
        "badge": badge_de(db, "RECHAZADA"),
        "aprobacion": get_aprobaciones(db, id_solicitud, user),
    }


def generar_orden_despacho(db: Session, id_solicitud: int, id_usuario: int, body,
                           user: dict | None = None) -> dict:
    from ..almacenes.service import AlmacenesService
    sol = _sol_or_404(db, id_solicitud)
    if user is not None:
        validar_scope(db, user, id_solicitud)
    orden_existente = _orden_actual(db, id_solicitud)
    if orden_existente:
        from ..motor_aprobacion import service as _ms
        niveles = _get_niveles(db, id_solicitud)
        if (niveles.get("almacen") or {}).get("estado") != "aprobado" and sol["etapa"] == "APROBADA":
            _ms.aprobar_nivel(db, id_solicitud, "AYUDA_HUMANITARIA", "almacen", user or {"id_usuario": id_usuario, "id_rol": 1}, getattr(body, "observaciones", None))
        aprob = _ms.obtener_aprobacion(db, id_solicitud, "AYUDA_HUMANITARIA", user or {"id_usuario": id_usuario, "id_rol": 1})
        return {
            "orden": get_orden_despacho(db, id_solicitud),
            "pecosa": {
                "id_entrega": orden_existente["id_entrega"],
                "nro_orden": orden_existente["nro_orden"],
                "tipo": "AYUDA_HUMANITARIA",
                "estado": orden_existente["estado"],
                "estado_despacho": orden_existente["estado_despacho"],
            },
            "aprobacion": _schema_aprobaciones_ayuda(db, aprob, id_solicitud),
        }
    if sol["etapa"] != "APROBADA":
        raise HTTPException(
            status_code=409,
            detail=f"La orden de despacho exige etapa APROBADA (actual: {sol['etapa']})")
    id_almacen = getattr(body, "id_almacen", None) or 1
    fecha_salida = getattr(body, "fecha_salida", None) or date.today()
    responsable = getattr(body, "nombre_quien_recibe", None) or (user or {}).get("nombre") or "VIDECI"
    payload = {
        "id_solicitud": id_solicitud,
        "id_solicitud_salida": None,
        "tipo": "AYUDA_HUMANITARIA",
        "fecha_salida": fecha_salida,
        "nombre_quien_recibe": responsable,
        "observaciones": getattr(body, "observaciones", None),
        "despachar": False,
        "detalle": [
            {"id_articulo": item.id_articulo, "cantidad": float(item.cantidad)}
            for item in (getattr(body, "serie", None) or [])
        ],
    }
    try:
        pecosa = AlmacenesService(db).crear_pecosa(id_almacen, payload, user or {"id_usuario": id_usuario, "id_rol": 1})
    except Exception as exc:
        raise HTTPException(status_code=409, detail=str(exc))
    nro = pecosa["nro_orden"]
    _registrar_paso(db, id_solicitud, 4, "Orden de despacho", "GENERAR_ORDEN_DESPACHO",
                    "APROBADA", getattr(body, "observaciones", None), id_usuario, nivel="almacen",
                    tipo_evento="ORDEN_DESPACHO_CREADA", metadata={"nro_orden": nro, "id_entrega": pecosa["id_entrega"]})
    from ..motor_aprobacion import service as _ms
    resultado = _ms.aprobar_nivel(db, id_solicitud, "AYUDA_HUMANITARIA", "almacen", user or {"id_usuario": id_usuario, "id_rol": 1}, None)
    return {"orden": get_orden_despacho(db, id_solicitud), "pecosa": pecosa, "aprobacion": _schema_aprobaciones_ayuda(db, resultado, id_solicitud)}


def preparar_orden(db: Session, id_solicitud: int, body, user: dict | None = None) -> dict:
    sol = _sol_or_404(db, id_solicitud)
    if user is not None:
        validar_scope(db, user, id_solicitud)
    orden = _orden_actual(db, id_solicitud)
    if not orden:
        raise HTTPException(status_code=404, detail="El expediente no tiene orden de despacho")
    objetivo = body.estado or "PREPARADA"
    if objetivo not in ("EN_PREPARACION", "PREPARADA"):
        raise HTTPException(status_code=400, detail="estado debe ser EN_PREPARACION o PREPARADA")
    transiciones = {
        "GENERADA": ("EN_PREPARACION", "PREPARADA"),
        "EN_PREPARACION": ("EN_PREPARACION", "PREPARADA"),
        "PREPARADA": ("PREPARADA",),
        "DESPACHADA": (),
    }
    if objetivo not in transiciones.get(orden["estado_despacho"] or "GENERADA", ()):
        raise HTTPException(
            status_code=409,
            detail=f"No se puede pasar de {orden['estado_despacho']} a {objetivo}")
    db.execute(text("""
        UPDATE rida.entrega SET estado_despacho = :e WHERE id_entrega = :id_entrega
    """), {"e": objetivo, "id_entrega": orden["id_entrega"]})
    _registrar_paso(db, id_solicitud, 4, "Preparación de orden", "PREPARAR_ORDEN",
                    sol["etapa"], None, (user or {}).get("id_usuario"), nivel="almacen",
                    tipo_evento="ORDEN_PREPARADA", metadata={"estado": objetivo})
    db.commit()
    return get_orden_despacho(db, id_solicitud)


def despachar_orden(db: Session, id_solicitud: int, id_usuario: int, body,
                    user: dict | None = None) -> dict:
    from ..almacenes.service import AlmacenesService
    sol = _sol_or_404(db, id_solicitud)
    if user is not None:
        validar_scope(db, user, id_solicitud)
    orden = _orden_actual(db, id_solicitud)
    if not orden:
        raise HTTPException(status_code=404, detail="El expediente no tiene orden de despacho")
    try:
        despacho = AlmacenesService(db).despachar_pecosa(
            orden["id_entrega"],
            {
                "transporte": getattr(body, "transporte", None),
                "placa": getattr(body, "placa", None),
                "observaciones": getattr(body, "observaciones", None),
            },
            user or {"id_usuario": id_usuario, "id_rol": 1},
        )
    except Exception as exc:
        raise HTTPException(status_code=409, detail=str(exc))
    _registrar_paso(db, id_solicitud, 5, "Despacho", "DESPACHAR", "AUTORIZADA",
                    getattr(body, "observaciones", None), id_usuario, nivel="despacho",
                    tipo_evento="DESPACHO_REGISTRADO", metadata=despacho)
    from ..motor_aprobacion import service as _ms
    resultado = _ms.aprobar_nivel(db, id_solicitud, "AYUDA_HUMANITARIA", "despacho", user or {"id_usuario": id_usuario, "id_rol": 1}, None)
    return {"orden": get_orden_despacho(db, id_solicitud), "despacho": despacho, "aprobacion": _schema_aprobaciones_ayuda(db, resultado, id_solicitud)}


def registrar_acta(db: Session, id_solicitud: int, id_usuario: int, body,
                   user: dict | None = None) -> dict:
    sol = _sol_or_404(db, id_solicitud)
    if user is not None:
        validar_scope(db, user, id_solicitud)
    orden = _orden_actual(db, id_solicitud)
    if not orden:
        raise HTTPException(status_code=404, detail="El expediente no tiene orden de despacho")
    id_documento = getattr(body, "id_documento", None)
    observaciones = getattr(body, "observaciones", None)
    firmas = [f.model_dump() for f in (getattr(body, "firmas", None) or [])]
    if id_documento is not None:
        if not _row(db, "SELECT 1 AS ok FROM repositorio.documentos WHERE id_documento = :id",
                    {"id": id_documento}):
            raise HTTPException(
                status_code=404,
                detail=f"Documento {id_documento} no encontrado en el repositorio")
    id_acta = db.execute(text("""
        INSERT INTO rida.acta_entrega (
            id_entrega, id_solicitud, id_documento, firmas, observaciones,
            fecha, id_usuario_registra, fuente
        )
        VALUES (
            :id_entrega, :id_solicitud, :id_documento, CAST(:firmas AS jsonb), :observaciones,
            NOW(), :id_usuario, 'ONLINE'
        )
        RETURNING id_acta_entrega
    """), {
        "id_entrega": orden["id_entrega"], "id_solicitud": id_solicitud,
        "id_documento": id_documento, "firmas": json.dumps(firmas),
        "observaciones": observaciones, "id_usuario": id_usuario,
    }).scalar()
    db.execute(text("UPDATE rida.entrega_beneficiario SET id_acta_entrega=:id_acta WHERE id_entrega=:id_entrega"),
               {"id_acta": id_acta, "id_entrega": orden["id_entrega"]})
    db.execute(text("""
        UPDATE rida.entrega
        SET firmas = CAST(:firmas AS jsonb),
            id_documento = COALESCE(:doc, id_documento),
            observaciones_acta = COALESCE(:obs, observaciones_acta),
            fecha_entrega = COALESCE(fecha_entrega, NOW())
        WHERE id_entrega = :id_entrega
    """), {"firmas": json.dumps(firmas),
           "doc": id_documento, "obs": observaciones,
           "id_entrega": orden["id_entrega"]})
    _registrar_paso(db, id_solicitud, 6, "Acta de recepción", "REGISTRAR_ACTA",
                    "EN_APROBACION", observaciones, id_usuario, nivel="entrega",
                    tipo_evento="ACTA_RECEPCION_REGISTRADA",
                    metadata={"id_documento": id_documento, "id_acta_entrega": id_acta})
    from ..motor_aprobacion import service as _ms
    resultado = _ms.aprobar_nivel(db, id_solicitud, "AYUDA_HUMANITARIA", "entrega", user or {"id_usuario": id_usuario, "id_rol": 1}, None)
    return {
        "acta": {
            "id_acta_entrega": id_acta,
            "id_entrega": orden["id_entrega"],
            "nro_orden": orden["nro_orden"],
            "firmas": firmas,
            "id_documento": id_documento,
            "observaciones": observaciones,
        },
        "aprobacion": resultado,
    }


def _valida_entregas_con_evidencia(db: Session, id_solicitud: int) -> dict:
    orden = _orden_actual(db, id_solicitud)
    if not orden:
        raise HTTPException(status_code=409, detail="No hay orden de despacho/ayuda humanitaria para cerrar")
    entregas = _rows(db, """
        SELECT id_entrega_beneficiario, cumple_evidencia, fotos_validas
        FROM rida.v_entrega_evidencia_cumplimiento
        WHERE id_solicitud = :id
        ORDER BY id_entrega_beneficiario
    """, {"id": id_solicitud})
    if not entregas:
        raise HTTPException(status_code=409, detail="No hay entregas por familia registradas para cerrar el expediente")
    faltan = [r["id_entrega_beneficiario"] for r in entregas if not r["cumple_evidencia"]]
    if faltan:
        raise HTTPException(
            status_code=409,
            detail=f"Faltan fotos de entrega/identificación con GPS en las entregas: {faltan}",
        )
    return orden


def _schema_aprobaciones_ayuda(db: Session, resultado: dict, id_solicitud: int) -> dict:
    sol = _row(db, "SELECT id_modalidad, etapa FROM rida.solicitud WHERE id_solicitud=:id", {"id": id_solicitud})
    out = dict(resultado or {})
    out.setdefault("id_solicitud", id_solicitud)
    if sol:
        out["id_modalidad"] = sol["id_modalidad"]
        out.setdefault("etapa", sol["etapa"])
    aprobaciones = out.get("aprobaciones") or {}
    if isinstance(aprobaciones, dict):
        cadena = out.get("cadena") or []
        out["aprobaciones"] = [aprobaciones[n] for n in cadena if n in aprobaciones]
    out.setdefault("aprobaciones", [])
    out.setdefault("cadena", [])
    return out


def cerrar_ayuda(db: Session, id_solicitud: int, id_usuario: int,
                 user: dict | None = None, observaciones: str | None = None) -> dict:
    from ..motor_aprobacion import service as _ms
    sol = _row(db, "SELECT id_modalidad, etapa FROM rida.solicitud WHERE id_solicitud=:id", {"id": id_solicitud})
    if sol and sol.get("etapa") == "CERRADA":
        resultado = _ms.obtener_aprobacion(db, id_solicitud, "AYUDA_HUMANITARIA", user or {"id_usuario": id_usuario, "id_rol": 1})
        return _schema_aprobaciones_ayuda(db, resultado, id_solicitud)
    _valida_entregas_con_evidencia(db, id_solicitud)
    niveles = _get_niveles(db, id_solicitud)
    if (niveles.get("entrega") or {}).get("estado") != "aprobado":
        _ms.aprobar_nivel(db, id_solicitud, "AYUDA_HUMANITARIA", "entrega", user or {"id_usuario": id_usuario, "id_rol": 1}, observaciones)
    resultado = _ms.aprobar_nivel(db, id_solicitud, "AYUDA_HUMANITARIA", "cierre", user or {"id_usuario": id_usuario, "id_rol": 1}, None)
    _registrar_paso(db, id_solicitud, 7, "Cierre del expediente", "CERRAR",
                    "CERRADA", observaciones, id_usuario, nivel="cierre",
                    tipo_evento="EXPEDIENTE_CERRADO")
    db.commit()
    return _schema_aprobaciones_ayuda(db, resultado, id_solicitud)


# ============================================================================
#  MOTOR DE ASIGNACION POR NECESIDADES FAMILIARES (v2.84.0) - REEMPLAZO OPERATIVO
#  Fuente: rida.necesidad (empadronamiento). Sin reserva. Multinivel.
# ============================================================================

def _get_evento_rida_de_solicitud(db: Session, id_solicitud: int) -> dict:
    sol = _sol_or_404(db, id_solicitud)
    ev = _row(db, """
        SELECT ev.id_evento_rida, ev.codigo, e.id_departamento, e.id_municipio,
               mun.nombre AS municipio, dep.nombre AS departamento
        FROM rida.evento_rida ev
        JOIN edan.edan e ON e.id_edan = ev.id_edan
        LEFT JOIN shared.municipio mun ON mun.id = e.id_municipio
        LEFT JOIN shared.departamento dep ON dep.id = e.id_departamento
        WHERE ev.id_evento_rida = :id
    """, {"id": sol["id_evento_rida"]})
    if not ev:
        raise HTTPException(status_code=404, detail="Evento RIDA no encontrado para la solicitud")
    return {**sol, **ev}


def listar_kits(db: Session, *, limit: int = 100, skip: int = 0, todos: bool = False,
                id_categoria_ayuda: int | None = None, objetivo: str | None = None,
                q: str | None = None, activo: bool | None = None,
                alcance: str | None = None, municipio: int | None = None,
                departamento: int | None = None, zona: int | None = None,
                user: dict | None = None
                ) -> tuple[list[dict], int]:
    """Kits: listado dinamico. Orden fecha_creacion DESC.
    Si viene `municipio` se incluye: MUNICIPAL de ese municipio + ZONA que
    contenga al municipio + DEPARTAMENTAL del departamento + NACIONAL."""
    where = ["1=1"]
    p: dict = {}
    if user is not None:
        id_rol = user.get("id_rol")
        if id_rol == 6:
            # rol 6 UGR Municipal: ver Municipal del usuario + Zona del usuario + Nacional
            u_mun = user.get("id_municipio")
            u_dep = user.get("id_departamento")
            where.append("(k.alcance='NACIONAL' OR (k.alcance='MUNICIPAL' AND k.id_municipio=:u_mun) "
                         "OR (k.alcance='DEPARTAMENTAL' AND k.id_departamento=:u_dep) "
                         "OR (k.alcance='ZONA' AND k.id_zona IN (SELECT id_zona FROM rida.cat_zona_municipio WHERE id_municipio=:u_mun2)))")
            p["u_mun"] = u_mun; p["u_dep"] = u_dep; p["u_mun2"] = u_mun
        elif id_rol in (3, 9, 14, 15, 19):
            u_dep = user.get("id_departamento")
            where.append("(k.alcance='NACIONAL' OR k.alcance='ZONA' OR (k.alcance='DEPARTAMENTAL' AND k.id_departamento=:u_dep) OR k.id_municipio IN (SELECT id FROM shared.municipio WHERE id_departamento=:u_dep2))")
            p["u_dep"] = u_dep; p["u_dep2"] = u_dep
    if activo is not None:
        where.append("k.activo = :activo")
        p["activo"] = activo
    if id_categoria_ayuda:
        where.append("k.id_categoria_ayuda = :cat")
        p["cat"] = id_categoria_ayuda
    if alcance:
        where.append("k.alcance = :alcance")
        p["alcance"] = alcance
    if municipio:
        where.append("(k.alcance='MUNICIPAL' AND k.id_municipio = :municipio) "
                     "OR (k.alcance='ZONA' AND k.id_zona IN (SELECT id_zona FROM rida.cat_zona_municipio WHERE id_municipio=:municipio)) "
                     "OR (k.alcance='DEPARTAMENTAL' AND k.id_departamento = (SELECT id_departamento FROM shared.municipio WHERE id=:municipio)) "
                     "OR k.alcance='NACIONAL'")
        p["municipio"] = int(municipio)
    elif departamento:
        where.append("(k.alcance='DEPARTAMENTAL' AND k.id_departamento = :dep) OR k.alcance='NACIONAL'")
        p["dep"] = int(departamento)
    if zona:
        where.append("(k.alcance='ZONA' AND k.id_zona = :zona) OR k.alcance='NACIONAL'")
        p["zona"] = int(zona)
    if objetivo:
        where.append("k.objetivo = :objetivo")
        p["objetivo"] = objetivo
    if q:
        where.append("(k.nombre ILIKE :q OR k.codigo ILIKE :q)")
        p["q"] = f"%{q}%"
    where_sql = " AND ".join(where)
    page = "" if todos else " LIMIT :limit OFFSET :skip"
    qp = dict(p)
    if not todos:
        qp["limit"] = limit; qp["skip"] = skip
    kits = _rows(db, f"""
        SELECT k.*, c.nombre AS categoria,
               m.nombre AS municipio_nombre, d.nombre AS departamento_nombre,
               z.nombre AS zona_nombre, te.nombre AS tipo_evento_nombre
        FROM rida.cat_kit k
        LEFT JOIN rida.cat_categoria_ayuda c ON c.id_categoria_ayuda = k.id_categoria_ayuda
        LEFT JOIN shared.municipio m ON m.id = k.id_municipio
        LEFT JOIN shared.departamento d ON d.id = k.id_departamento
        LEFT JOIN rida.cat_zona_geografica z ON z.id_zona = k.id_zona
        LEFT JOIN edan.tipo_evento te ON te.id_tipo_evento = k.id_tipo_evento
        WHERE {where_sql}
        ORDER BY k.fecha_creacion DESC, k.nombre ASC
        {page}
    """, qp)
    total = (_row(db, f"SELECT COUNT(*) AS n FROM rida.cat_kit k WHERE {where_sql}", p) or {}).get("n", 0)
    for k in kits:
        k["detalles"] = _rows(db, """
            SELECT d.*, a.nombre AS articulo, a.unidad_de_medida,
                   a.peso_unitario_kg, a.volumen_unitario_m3
            FROM rida.cat_kit_detalle d
            JOIN rida.cat_articulo a ON a.id_articulo = d.id_articulo
            WHERE d.id_kit = :id AND d.activo = TRUE
            ORDER BY d.id_kit_detalle
        """, {"id": k["id_kit"]})
    return kits, int(total)


def _validar_kit_geo_alcance(data: dict) -> None:
    a = data.get("alcance") or "NACIONAL"
    if a == 'MUNICIPAL' and not data.get("id_municipio"):
        raise HTTPException(status_code=422, detail="alcance MUNICIPAL exige id_municipio")
    if a == 'DEPARTAMENTAL' and not data.get("id_departamento"):
        raise HTTPException(status_code=422, detail="alcance DEPARTAMENTAL exige id_departamento")
    if a == 'ZONA' and not data.get("id_zona"):
        raise HTTPException(status_code=422, detail="alcance ZONA exige id_zona")
    if a == 'NACIONAL' and any(data.get(k) for k in ("id_municipio","id_departamento","id_zona")):
        raise HTTPException(status_code=422, detail="alcance NACIONAL no admite id_municipio/id_departamento/id_zona")


def _validar_scope_kit_usuario(user: dict, data: dict, kit_actual: dict | None = None) -> None:
    if not user:
        return
    rol = user.get("id_rol")
    if rol in (1, 2):
        return
    if rol == 6:  # UGR Municipal
        if data.get("alcance") not in (None, "MUNICIPAL"):
            raise HTTPException(status_code=403, detail="Rol 6 solo puede crear/editar kits de alcance MUNICIPAL")
        u_mun = user.get("id_municipio")
        nuevo_mun = data.get("id_municipio")
        if nuevo_mun and u_mun and int(nuevo_mun) != int(u_mun):
            raise HTTPException(status_code=403, detail="Rol 6 solo puede crear/editar kits de su municipio")
        if kit_actual and int(kit_actual.get("id_municipio") or 0) != int(u_mun or 0):
            raise HTTPException(status_code=403, detail="Rol 6 no puede modificar kits de otro municipio")
        return
    raise HTTPException(status_code=403, detail=f"Rol {rol} no puede escribir kits")


def obtener_kit(db: Session, id_kit: int) -> dict:
    kit = _row(db, """
        SELECT k.*, c.nombre AS categoria,
               m.nombre AS municipio_nombre, d.nombre AS departamento_nombre,
               z.nombre AS zona_nombre, te.nombre AS tipo_evento_nombre
        FROM rida.cat_kit k
        LEFT JOIN rida.cat_categoria_ayuda c ON c.id_categoria_ayuda = k.id_categoria_ayuda
        LEFT JOIN shared.municipio m ON m.id = k.id_municipio
        LEFT JOIN shared.departamento d ON d.id = k.id_departamento
        LEFT JOIN rida.cat_zona_geografica z ON z.id_zona = k.id_zona
        LEFT JOIN edan.tipo_evento te ON te.id_tipo_evento = k.id_tipo_evento
        WHERE k.id_kit=:id
    """, {"id": id_kit})
    if not kit:
        raise HTTPException(status_code=404, detail="Kit no encontrado")
    kit["detalles"] = _rows(db, """
        SELECT d.*, a.nombre AS articulo, a.unidad_de_medida,
               a.peso_unitario_kg, a.volumen_unitario_m3
        FROM rida.cat_kit_detalle d
        JOIN rida.cat_articulo a ON a.id_articulo = d.id_articulo
        WHERE d.id_kit = :id ORDER BY d.id_kit_detalle
    """, {"id": id_kit})
    return kit


def crear_kit(db: Session, data: dict, user: dict | None = None) -> dict:
    _validar_kit_geo_alcance(data)
    _validar_scope_kit_usuario(user, data)
    if not user:
        pass
    elif user.get("id_rol") == 6 and not data.get("id_municipio"):
        # forzar el municipio del usuario
        data = {**data, "id_municipio": user.get("id_municipio"), "alcance": "MUNICIPAL"}
        _validar_kit_geo_alcance(data)
    existe = _row(db, "SELECT 1 FROM rida.cat_kit WHERE codigo=:c", {"c": data["codigo"]})
    if existe:
        raise HTTPException(status_code=409, detail=f"Ya existe un kit con codigo {data['codigo']}")
    kit = _row(db, """
        INSERT INTO rida.cat_kit (codigo, nombre, id_categoria_ayuda, objetivo, version,
                                   base_normativa, activo, alcance, id_municipio,
                                   id_departamento, id_zona, id_tipo_evento, prioridad_resolucion)
        VALUES (:codigo, :nombre, :id_categoria_ayuda, :objetivo, :version,
                :base_normativa, :activo, :alcance, :id_municipio,
                :id_departamento, :id_zona, :id_tipo_evento, :prioridad_resolucion)
        RETURNING *
    """, {"codigo": data["codigo"], "nombre": data["nombre"],
          "id_categoria_ayuda": data.get("id_categoria_ayuda"),
          "objetivo": data.get("objetivo") or "POR_FAMILIA",
          "version": data.get("version") or 1,
          "base_normativa": data.get("base_normativa"),
          "activo": data.get("activo") if data.get("activo") is not None else True,
          "alcance": data.get("alcance") or "NACIONAL",
          "id_municipio": data.get("id_municipio"),
          "id_departamento": data.get("id_departamento"),
          "id_zona": data.get("id_zona"),
          "id_tipo_evento": data.get("id_tipo_evento"),
          "prioridad_resolucion": int(data.get("prioridad_resolucion") or 100)})
    for d in data.get("detalles") or []:
        db.execute(text("""
            INSERT INTO rida.cat_kit_detalle (id_kit, id_articulo, cantidad_base, unidad_base,
                                               unidad, condicion, activo)
            VALUES (:id_kit, :id_articulo, :cantidad_base, :unidad_base,
                    :unidad, :condicion, TRUE)
            ON CONFLICT (id_kit, id_articulo, condicion, unidad_base)
              DO UPDATE SET cantidad_base=EXCLUDED.cantidad_base,
                            unidad=EXCLUDED.unidad, activo=TRUE
        """), {"id_kit": kit["id_kit"], "id_articulo": d["id_articulo"],
               "cantidad_base": float(d.get("cantidad_base") or 0),
               "unidad_base": d.get("unidad_base") or "POR_FAMILIA",
               "unidad": d.get("unidad"), "condicion": d.get("condicion", "TODOS")})
    db.commit()
    return obtener_kit(db, kit["id_kit"])


def actualizar_kit(db: Session, id_kit: int, data: dict, user: dict | None = None) -> dict:
    actual = obtener_kit(db, id_kit)
    _validar_scope_kit_usuario(user, data, kit_actual=actual)
    if "alcance" in data or "id_municipio" in data or "id_departamento" in data or "id_zona" in data:
        merged = {**actual, **data}
        _validar_kit_geo_alcance(merged)
    campos = {k: v for k, v in data.items()
              if k in {"nombre","id_categoria_ayuda","objetivo","version","base_normativa",
                        "activo","alcance","id_municipio","id_departamento","id_zona",
                        "id_tipo_evento","prioridad_resolucion"} and v is not None}
    if campos:
        sets = ", ".join([f"{k}=:{k}" for k in campos.keys()])
        campos["id"] = id_kit
        db.execute(text(f"UPDATE rida.cat_kit SET {sets}, fecha_modificacion=NOW() WHERE id_kit=:id"), campos)
    if data.get("detalles") is not None:
        db.execute(text("DELETE FROM rida.cat_kit_detalle WHERE id_kit=:id"), {"id": id_kit})
        for d in data.get("detalles") or []:
            db.execute(text("""
                INSERT INTO rida.cat_kit_detalle (id_kit, id_articulo, cantidad_base, unidad_base,
                                                   unidad, condicion, activo)
                VALUES (:id_kit, :id_articulo, :cantidad_base, :unidad_base,
                        :unidad, :condicion, TRUE)
            """), {"id_kit": id_kit, "id_articulo": d["id_articulo"],
                   "cantidad_base": float(d.get("cantidad_base") or 0),
                   "unidad_base": d.get("unidad_base") or "POR_FAMILIA",
                   "unidad": d.get("unidad"), "condicion": d.get("condicion", "TODOS")})
    db.commit()
    return obtener_kit(db, id_kit)


def desactivar_kit(db: Session, id_kit: int, user: dict | None = None) -> dict:
    actual = obtener_kit(db, id_kit)
    _validar_scope_kit_usuario(user, {"alcance": actual.get("alcance"),
                                        "id_municipio": actual.get("id_municipio")}, kit_actual=actual)
    db.execute(text("UPDATE rida.cat_kit SET activo=FALSE, fecha_modificacion=NOW() WHERE id_kit=:id"),
               {"id": id_kit})
    db.commit()
    return obtener_kit(db, id_kit)


def listar_municipios_donde_aplica_kit(db: Session, id_kit: int) -> list[dict]:
    kit = obtener_kit(db, id_kit)
    alcance = kit.get("alcance")
    if alcance == "NACIONAL":
        return _rows(db, "SELECT id, nombre, id_departamento FROM shared.municipio ORDER BY nombre")
    if alcance == "MUNICIPAL":
        return _rows(db, "SELECT id, nombre, id_departamento FROM shared.municipio WHERE id=:m",
                     {"m": kit["id_municipio"]})
    if alcance == "DEPARTAMENTAL":
        return _rows(db, "SELECT id, nombre, id_departamento FROM shared.municipio WHERE id_departamento=:d ORDER BY nombre",
                     {"d": kit["id_departamento"]})
    if alcance == "ZONA":
        return _rows(db, """
            SELECT m.id, m.nombre, m.id_departamento
            FROM rida.cat_zona_municipio zm JOIN shared.municipio m ON m.id = zm.id_municipio
            WHERE zm.id_zona = :z ORDER BY m.nombre
        """, {"z": kit["id_zona"]})
    return []


def calcular_necesidad_kit_familia(db: Session, id_familia: int, id_kit: int) -> dict:
    kit = obtener_kit(db, id_kit)
    conteos = motor_asignacion.contar_por_condicion(db, id_familia)
    detalle = []
    for d in kit["detalles"]:
        ub = d.get("unidad_base") or "POR_FAMILIA"
        cond = d.get("condicion") or "TODOS"
        cb = float(d.get("cantidad_base") or 0)
        if ub == "POR_PERSONA":
            n_elegibles = int(conteos.get(cond) or 0)
            cantidad = math.ceil(cb * n_elegibles)
        else:
            n_elegibles = int(conteos.get("TODOS") or 0)
            cantidad = math.ceil(cb)
        detalle.append({
            "id_articulo": d["id_articulo"], "articulo": d.get("articulo"),
            "condicion": cond, "unidad_base": ub, "cantidad_base": cb,
            "personas_elegibles": n_elegibles,
            "cantidad_sugerida": cantidad,
            "unidad": d.get("unidad") or d.get("unidad_de_medida"),
        })
    total_personas = int(conteos.get("TODOS") or 0)
    return {"id_familia": id_familia, "id_kit": id_kit, "kit": kit.get("nombre"),
            "objetivo": kit.get("objetivo"), "alcance": kit.get("alcance"),
            "personas_base_familia": total_personas, "detalle": detalle}


def _persistir_plan(db: Session, id_solicitud: int, id_evento_rida: int, resultado: dict, user: dict | None) -> str:
    plan = _row(db, """
        INSERT INTO rida.plan_asignacion
            (id_solicitud, id_evento_rida, modo, estado, alcance, total_necesidades, total_familias,
             total_requerido, total_asignado, total_faltante, id_usuario)
        VALUES (:sol, :ev, 'confirmado', 'vigente', CAST(:alcance AS jsonb), :ln, :fam, :req, :asig, :falt, :usr)
        RETURNING id_plan
    """, {"sol": id_solicitud, "ev": id_evento_rida, "alcance": json.dumps(resultado.get("parametros", {})),
          "ln": resultado["totales"]["lineas"], "fam": resultado["totales"]["familias"],
          "req": resultado["totales"]["requerido"], "asig": resultado["totales"]["asignado"],
          "falt": resultado["totales"]["faltante"], "usr": (user or {}).get("id_usuario")})
    id_plan = plan["id_plan"]
    for l in resultado.get("detalle", []):
        if not l.get("id_articulo"):
            continue
        db.execute(text("""
            INSERT INTO rida.plan_asignacion_detalle
                (id_plan, id_necesidad, id_familia, id_edan_localidad, localidad, id_articulo, id_kit,
                 prioridad_necesidad, score_vulnerabilidad, personas_base, requerido, atendido_previo,
                 brecha, asignado, faltante, id_almacen, nivel_origen, estado_linea, motivo_faltante,
                 perfil_vulnerables)
            VALUES (:id_plan, :id_necesidad, :id_familia, :id_edan_localidad, :localidad, :id_articulo, :id_kit,
                 :prioridad, :score, :personas, :requerido, :atendido, :brecha, :asignado, :faltante,
                 :id_almacen, :nivel, :estado, :motivo, CAST(:perf AS jsonb))
        """), {"id_plan": id_plan, "id_necesidad": l.get("id_necesidad"), "id_familia": l.get("id_familia"),
               "id_edan_localidad": l.get("id_edan_localidad"), "localidad": l.get("localidad"),
               "id_articulo": l.get("id_articulo"), "id_kit": l.get("id_kit"),
               "prioridad": l.get("prioridad_necesidad"), "score": l.get("score_vulnerabilidad"),
               "personas": l.get("personas_base"), "requerido": l.get("requerido"),
               "atendido": l.get("atendido_previo"), "brecha": l.get("brecha"),
               "asignado": l.get("asignado"), "faltante": l.get("faltante"),
               "id_almacen": l.get("id_almacen"), "nivel": l.get("nivel_origen", "SIN_COBERTURA"),
               "estado": l.get("estado_linea", "PENDIENTE"), "motivo": l.get("motivo_faltante"),
               "perf": json.dumps(l.get("perfil_vulnerables") or [])})

    for ap in resultado.get("solicitudes_apoyo", []):
        cab = _row(db, """
            INSERT INTO rida.solicitud_apoyo
                (id_plan, id_solicitud, id_evento_rida, nivel_origen, nivel_destino, estado, motivo, id_usuario)
            VALUES (:id_plan, :sol, :ev, :origen, :destino, 'PENDIENTE', :motivo, :usr)
            RETURNING id_solicitud_apoyo
        """, {"id_plan": id_plan, "sol": id_solicitud, "ev": id_evento_rida,
              "origen": ap.get("nivel_origen"), "destino": ap.get("nivel_destino"),
              "motivo": f"Faltante por falta de stock en nivel {ap.get('nivel_origen')}",
              "usr": (user or {}).get("id_usuario")})
        db.execute(text("""
            INSERT INTO rida.solicitud_apoyo_detalle
                (id_solicitud_apoyo, id_articulo, cantidad_faltante, prioridad_maxima, familias_afectadas, localidad_resumen)
            VALUES (:id_ap, :id_articulo, :cant, :prio, :fam, :loc)
        """), {"id_ap": cab["id_solicitud_apoyo"], "id_articulo": ap.get("id_articulo"),
               "cant": ap.get("cantidad_faltante"), "prio": ap.get("prioridad_maxima"),
               "fam": ap.get("familias_afectadas"), "loc": ", ".join(ap.get("localidades") or [])})
    return str(id_plan)


def preview_asignacion_necesidades(db: Session, id_solicitud: int, filtros: dict, user: dict | None) -> dict:
    ctx = _get_evento_rida_de_solicitud(db, id_solicitud)
    validar_scope(db, user or {}, id_solicitud)
    resultado = motor_asignacion.ejecutar_asignacion(
        db, id_solicitud=id_solicitud, id_evento_rida=ctx["id_evento_rida"], filtros=filtros)
    resultado["evento"] = {k: ctx.get(k) for k in ["id_evento_rida","codigo","id_departamento","id_municipio","municipio","departamento"]}
    resultado["modo"] = "preview"
    return resultado


def confirmar_asignacion_necesidades(db: Session, id_solicitud: int, filtros: dict, user: dict | None) -> dict:
    ctx = _get_evento_rida_de_solicitud(db, id_solicitud)
    validar_scope(db, user or {}, id_solicitud)
    # solo en etapas operativas de aprobacion/gestion
    resultado = motor_asignacion.ejecutar_asignacion(
        db, id_solicitud=id_solicitud, id_evento_rida=ctx["id_evento_rida"], filtros=filtros)
    resultado["evento"] = {k: ctx.get(k) for k in ["id_evento_rida","codigo","id_departamento","id_municipio","municipio","departamento"]}
    # marcar planes previos vigentes como reemplazados
    db.execute(text("UPDATE rida.plan_asignacion SET estado='reemplazado' WHERE id_solicitud=:id AND estado='vigente'"), {"id": id_solicitud})
    id_plan = _persistir_plan(db, id_solicitud, ctx["id_evento_rida"], resultado, user)
    db.commit()
    resultado["id_plan"] = id_plan
    resultado["modo"] = "confirmado"
    return resultado


def listar_planes_asignacion(db: Session, id_solicitud: int, *,
                             limit: int = 50, skip: int = 0, todos: bool = False,
                             modo: str | None = None, estado: str | None = None,
                             fecha_desde=None, fecha_hasta=None
                             ) -> tuple[list[dict], int]:
    """Planes del expediente: más recientes primero. Filtros opcionales.
    v2.85.2: valida que la solicitud sea modalidad=1 (AH)."""
    _sol_or_404(db, id_solicitud)
    where = ["id_solicitud = :id"]
    p: dict = {"id": id_solicitud}
    if modo:
        where.append("modo = :modo")
        p["modo"] = modo
    if estado:
        where.append("estado = :estado")
        p["estado"] = estado
    if fecha_desde:
        where.append("fecha_creacion >= :fd")
        p["fd"] = fecha_desde
    if fecha_hasta:
        where.append("fecha_creacion <= :fh")
        p["fh"] = fecha_hasta
    ws = " AND ".join(where)
    page = "" if todos else " LIMIT :limit OFFSET :skip"
    qp = dict(p)
    if not todos:
        qp["limit"] = limit; qp["skip"] = skip
    rows = _rows(db, f"""
        SELECT pa.id_plan, pa.id_solicitud, pa.id_evento_rida, pa.modo, pa.estado,
               pa.total_necesidades, pa.total_familias, pa.total_requerido,
               pa.total_asignado, pa.total_faltante, pa.id_usuario, pa.fecha_creacion,
               u.nombre AS usuario
        FROM rida.plan_asignacion pa
        LEFT JOIN usuarios.usuario u ON u.id_usuario = pa.id_usuario
        WHERE {ws}
        ORDER BY pa.fecha_creacion DESC
        {page}
    """, qp)
    total = (_row(db, f"SELECT COUNT(*) AS n FROM rida.plan_asignacion pa WHERE {ws}", p) or {}).get("n", 0)
    return rows, int(total)


def obtener_plan_asignacion(db: Session, id_plan: str) -> dict:
    plan = _row(db, "SELECT * FROM rida.plan_asignacion WHERE id_plan = CAST(:id AS uuid)", {"id": id_plan})
    if not plan:
        raise HTTPException(status_code=404, detail="Plan de asignación no encontrado")
    detalle = _rows(db, """
        SELECT d.*, a.nombre AS articulo, a.unidad_de_medida, al.nombre AS almacen
        FROM rida.plan_asignacion_detalle d
        LEFT JOIN rida.cat_articulo a ON a.id_articulo = d.id_articulo
        LEFT JOIN rida.almacen al ON al.id_almacen = d.id_almacen
                WHERE d.id_plan = CAST(:id AS uuid)
        ORDER BY d.prioridad_necesidad ASC NULLS LAST, d.score_vulnerabilidad DESC, d.localidad NULLS LAST, d.id_familia, d.id_plan_detalle
    """, {"id": id_plan})
    apoyos = _rows(db, """
        SELECT sa.*, (
            SELECT json_agg(json_build_object('id_articulo', sd.id_articulo, 'articulo', ar.nombre, 'cantidad_faltante', sd.cantidad_faltante,
                           'prioridad_maxima', sd.prioridad_maxima, 'familias_afectadas', sd.familias_afectadas, 'localidad_resumen', sd.localidad_resumen))
            FROM rida.solicitud_apoyo_detalle sd LEFT JOIN rida.cat_articulo ar ON ar.id_articulo=sd.id_articulo
            WHERE sd.id_solicitud_apoyo = sa.id_solicitud_apoyo
        ) AS detalle
        FROM rida.solicitud_apoyo sa WHERE sa.id_plan = CAST(:id AS uuid) ORDER BY sa.id_solicitud_apoyo
    """, {"id": id_plan})
    plan["detalle"] = detalle
    plan["solicitudes_apoyo"] = apoyos
    return plan


def plan_abastecimiento_rida(db: Session, id_solicitud: int, filtros: dict, user: dict | None) -> dict:
    """API de calculo completo para atender un RIDA: necesidades, brecha, stock, logistica, por localidad."""
    res = preview_asignacion_necesidades(db, id_solicitud, filtros, user)
    # agregar pasos/estimacion operativa
    total_familias = res["totales"]["familias"]
    peso = float(res["totales"].get("peso_total_kg") or 0)
    volumen = float(res["totales"].get("volumen_total_m3") or 0)
    # estimaciones logísticas simples (configurables a futuro)
    cap_camion_kg = 3500
    cap_camion_m3 = 20
    camiones_por_peso = (peso / cap_camion_kg) if cap_camion_kg else 0
    camiones_por_vol = (volumen / cap_camion_m3) if cap_camion_m3 else 0
    res["estimacion_logistica"] = {
        "peso_total_kg": peso,
        "volumen_total_m3": volumen,
        "camiones_estimados_por_peso_3_5t": round(camiones_por_peso, 2),
        "camiones_estimados_por_volumen_20m3": round(camiones_por_vol, 2),
        "camiones_estimados_recomendados": int(-(-max(camiones_por_peso, camiones_por_vol) // 1)) if max(camiones_por_peso, camiones_por_vol) > 0 else 0,
        "familias_total": total_familias,
        "nota": "Estimación referencial. Ajustar con capacidad real de vehículo y ruta."
    }
    # pasos operativos sugeridos
    res["pasos_operativos"] = [
        {"orden": 1, "paso": "Validar empadronamiento y necesidades por familia (fuente)"},
        {"orden": 2, "paso": "Ejecutar asignación por prioridad (alta->baja) y vulnerabilidad"},
        {"orden": 3, "paso": "Verificar stock por almacén (municipal->departamental->nacional)"},
        {"orden": 4, "paso": "Generar PECOSA por almacén desde consolidado asignado"},
        {"orden": 5, "paso": "Despachar (FEFO, registro SALIDA, evidencia) por localidad"},
        {"orden": 6, "paso": "Registrar acta/firma/foto/GPS por familia"},
        {"orden": 7, "paso": "Emitir solicitud de apoyo por faltantes a nivel superior"},
    ]
    return res


def anular_plan_asignacion(db: Session, id_plan: str, user: dict | None) -> dict:
    plan = _row(db, "SELECT * FROM rida.plan_asignacion WHERE id_plan = CAST(:id AS uuid)", {"id": id_plan})
    if not plan:
        raise HTTPException(status_code=404, detail="Plan de asignación no encontrado")
    if plan["estado"] != "vigente":
        raise HTTPException(status_code=409, detail=f"Plan ya no está vigente (estado={plan['estado']})")
    db.execute(text("UPDATE rida.plan_asignacion SET estado='anulado' WHERE id_plan=CAST(:id AS uuid)"), {"id": id_plan})
    db.execute(text("""UPDATE rida.solicitud_apoyo SET estado='CANCELADA'
        WHERE id_plan = CAST(:id AS uuid) AND estado='PENDIENTE'"""), {"id": id_plan})
    db.commit()
    return obtener_plan_asignacion(db, id_plan)


def plan_consolidado(db: Session, id_plan: str) -> list[dict]:
    obtener_plan_asignacion(db, id_plan)
    return _rows(db, """
        SELECT d.id_articulo, a.nombre AS articulo, a.unidad_de_medida AS unidad,
               d.id_almacen, al.nombre AS almacen, d.nivel_origen,
               SUM(d.requerido) AS requerido, SUM(d.atendido_previo) AS atendido_previo,
               SUM(d.brecha) AS brecha, SUM(d.asignado) AS asignado, SUM(d.faltante) AS faltante,
               COUNT(DISTINCT d.id_familia) AS familias,
               COUNT(DISTINCT d.id_edan_localidad) AS localidades,
               ROUND(SUM(d.asignado * COALESCE(a.peso_unitario_kg,0)),3) AS peso_total_kg,
               ROUND(SUM(d.asignado * COALESCE(a.volumen_unitario_m3,0)),6) AS volumen_total_m3,
               MIN(d.prioridad_necesidad) AS prioridad_maxima
        FROM rida.plan_asignacion_detalle d
        JOIN rida.cat_articulo a ON a.id_articulo = d.id_articulo
        LEFT JOIN rida.almacen al ON al.id_almacen = d.id_almacen
        WHERE d.id_plan = CAST(:id AS uuid)
        GROUP BY d.id_articulo, a.nombre, a.unidad_de_medida, d.id_almacen, al.nombre, d.nivel_origen
        ORDER BY prioridad_maxima ASC, d.nivel_origen ASC, a.nombre ASC, al.nombre NULLS LAST
    """, {"id": id_plan})


def plan_por_localidad(db: Session, id_plan: str) -> list[dict]:
    obtener_plan_asignacion(db, id_plan)
    return _rows(db, """
        SELECT d.id_edan_localidad, d.localidad,
               COUNT(DISTINCT d.id_familia) AS familias,
               SUM(d.personas_base) AS personas_base,
               SUM(d.requerido) AS requerido, SUM(d.atendido_previo) AS atendido_previo,
               SUM(d.brecha) AS brecha, SUM(d.asignado) AS asignado, SUM(d.faltante) AS faltante,
               ROUND(SUM(d.asignado * COALESCE(a.peso_unitario_kg,0)),3) AS peso_kg,
               ROUND(SUM(d.asignado * COALESCE(a.volumen_unitario_m3,0)),6) AS volumen_m3,
               MIN(d.prioridad_necesidad) AS prioridad_maxima,
               MAX(d.score_vulnerabilidad) AS score_max
        FROM rida.plan_asignacion_detalle d
        LEFT JOIN rida.cat_articulo a ON a.id_articulo = d.id_articulo
        WHERE d.id_plan = CAST(:id AS uuid)
        GROUP BY d.id_edan_localidad, d.localidad
        ORDER BY prioridad_maxima ASC, faltante DESC, localidad NULLS LAST
    """, {"id": id_plan})


def plan_faltantes(db: Session, id_plan: str) -> list[dict]:
    obtener_plan_asignacion(db, id_plan)
    return _rows(db, """
        SELECT d.*
        FROM rida.plan_asignacion_detalle d
        WHERE d.id_plan = CAST(:id AS uuid) AND d.faltante > 0
        ORDER BY d.prioridad_necesidad ASC, d.score_vulnerabilidad DESC, d.faltante DESC, d.id_plan_detalle
    """, {"id": id_plan})


def listar_solicitudes_apoyo(db: Session, *, limit: int = 100, skip: int = 0, todos: bool = False,
                             id_plan: str | None = None, id_evento_rida: int | None = None,
                             id_solicitud: int | None = None, estado: str | None = None,
                             nivel_destino: str | None = None, nivel_origen: str | None = None,
                             fecha_desde=None, fecha_hasta=None) -> tuple[list[dict], int]:
    where = ["1=1"]
    p: dict = {}
    if id_plan:
        where.append("sa.id_plan = CAST(:plan AS uuid)")
        p["plan"] = id_plan
    if id_evento_rida:
        where.append("sa.id_evento_rida = :ev")
        p["ev"] = id_evento_rida
    if id_solicitud:
        where.append("sa.id_solicitud = :sol")
        p["sol"] = id_solicitud
    if estado:
        where.append("sa.estado = :estado")
        p["estado"] = estado
    if nivel_destino:
        where.append("sa.nivel_destino = :nd")
        p["nd"] = nivel_destino
    if nivel_origen:
        where.append("sa.nivel_origen = :no")
        p["no"] = nivel_origen
    if fecha_desde:
        where.append("sa.fecha_creacion >= :fd")
        p["fd"] = fecha_desde
    if fecha_hasta:
        where.append("sa.fecha_creacion <= :fh")
        p["fh"] = fecha_hasta
    ws = " AND ".join(where)
    page = "" if todos else " LIMIT :limit OFFSET :skip"
    qp = dict(p)
    if not todos:
        qp["limit"] = limit; qp["skip"] = skip
    rows = _rows(db, f"""
        SELECT sa.*, ev.codigo AS codigo_rida,
               u.nombre AS solicitante,
               (SELECT COUNT(*) FROM rida.solicitud_apoyo_detalle sd WHERE sd.id_solicitud_apoyo = sa.id_solicitud_apoyo) AS n_articulos,
               (SELECT COALESCE(SUM(sd.cantidad_faltante),0) FROM rida.solicitud_apoyo_detalle sd WHERE sd.id_solicitud_apoyo = sa.id_solicitud_apoyo) AS cantidad_total
        FROM rida.solicitud_apoyo sa
        LEFT JOIN rida.evento_rida ev ON ev.id_evento_rida = sa.id_evento_rida
        LEFT JOIN usuarios.usuario u ON u.id_usuario = sa.id_usuario
        WHERE {ws}
        ORDER BY sa.fecha_creacion DESC
        {page}
    """, qp)
    total = (_row(db, f"SELECT COUNT(*) AS n FROM rida.solicitud_apoyo sa WHERE {ws}", p) or {}).get("n", 0)
    for r in rows:
        r["detalle"] = _rows(db, """
            SELECT sd.*, a.nombre AS articulo, a.unidad_de_medida
            FROM rida.solicitud_apoyo_detalle sd
            LEFT JOIN rida.cat_articulo a ON a.id_articulo = sd.id_articulo
            WHERE sd.id_solicitud_apoyo = :id ORDER BY sd.id_detalle
        """, {"id": r["id_solicitud_apoyo"]})
    return rows, int(total)


def actualizar_solicitud_apoyo(db: Session, id_solicitud_apoyo: int, estado: str, user: dict | None) -> dict:
    if estado not in ("PENDIENTE","ENVIADA","ATENDIDA","RECHAZADA","CANCELADA"):
        raise HTTPException(status_code=422, detail="Estado inválido")
    sa = _row(db, "SELECT * FROM rida.solicitud_apoyo WHERE id_solicitud_apoyo=:id", {"id": id_solicitud_apoyo})
    if not sa:
        raise HTTPException(status_code=404, detail="Solicitud de apoyo no encontrada")
    sa = _row(db, """UPDATE rida.solicitud_apoyo
        SET estado=:estado, fecha_atencion = CASE WHEN :estado IN ('ATENDIDA','RECHAZADA','CANCELADA') THEN NOW() ELSE fecha_atencion END
        WHERE id_solicitud_apoyo=:id RETURNING *""", {"id": id_solicitud_apoyo, "estado": estado})
    db.commit()
    return sa


def listar_parametros_prioridad(db: Session, solo_activos: bool = False) -> list[dict]:
    """Catálogo: devuelve completo (Ley 602 art.5.7: vulnerables)."""
    where = "WHERE activo = TRUE" if solo_activos else ""
    return _rows(db, f"SELECT * FROM rida.parametro_prioridad {where} ORDER BY clave", {})


def crear_parametro_prioridad(db: Session, data: dict) -> dict:
    r = _row(db, """INSERT INTO rida.parametro_prioridad (clave, descripcion, peso, activo)
        VALUES (:clave, :descripcion, :peso, COALESCE(:activo, TRUE))
        ON CONFLICT (clave) DO UPDATE SET descripcion=EXCLUDED.descripcion, peso=EXCLUDED.peso, activo=EXCLUDED.activo
        RETURNING *""",
        {"clave": data["clave"], "descripcion": data.get("descripcion"),
         "peso": int(data.get("peso") or 0), "activo": data.get("activo")})
    db.commit()
    return dict(r._mapping) if hasattr(r, "_mapping") else r


def actualizar_parametro_prioridad(db: Session, id_parametro: int, data: dict) -> dict:
    campos = {k: v for k, v in data.items() if k in ("descripcion", "peso", "activo") and v is not None}
    if not campos:
        raise HTTPException(status_code=422, detail="Nada que actualizar")
    campos["id"] = id_parametro
    sets = ", ".join(f"{k}=:{k}" for k in campos if k != "id")
    r = _row(db, f"UPDATE rida.parametro_prioridad SET {sets} WHERE id_parametro=:id RETURNING *", campos)
    if not r:
        raise HTTPException(status_code=404, detail="Parámetro no encontrado")
    db.commit()
    return r


def desactivar_parametro_prioridad(db: Session, id_parametro: int) -> dict:
    r = _row(db, "UPDATE rida.parametro_prioridad SET activo=FALSE WHERE id_parametro=:id RETURNING *",
             {"id": id_parametro})
    if not r:
        raise HTTPException(status_code=404, detail="Parámetro no encontrado")
    db.commit()
    return r



# ============================================================================
#  MOTOR UNICO v2.85: calcular necesidades + reportes (RIDA -> localidad)
# ============================================================================

def _validar_scope_evento_rida(db: Session, user: dict | None, id_evento_rida: int) -> dict:
    ev = _row(db, """
        SELECT ev.id_evento_rida, ev.codigo, e.id_municipio, e.id_departamento
        FROM rida.evento_rida ev JOIN edan.edan e ON e.id_edan = ev.id_edan
        WHERE ev.id_evento_rida = :id
    """, {"id": id_evento_rida})
    if not ev:
        raise HTTPException(status_code=404, detail="Evento RIDA no encontrado")
    if user is None:
        return ev
    rol = user.get("id_rol")
    if rol in (1, 2, 4):  # admin/superadmin/videci nacional bypass
        return ev
    if rol in (3, 5, 9, 14, 15, 19):
        if ev.get("id_departamento") and user.get("id_departamento") and int(ev["id_departamento"]) != int(user["id_departamento"]):
            raise HTTPException(status_code=403, detail="Evento fuera del departamento del usuario")
        return ev
    if rol == 6:
        if ev.get("id_municipio") and user.get("id_municipio") and int(ev["id_municipio"]) != int(user["id_municipio"]):
            raise HTTPException(status_code=403, detail="Evento fuera del municipio del usuario")
        return ev
    # rol por defecto: nacional
    return ev


def _paginar_lista(items: list, limit: int, skip: int, todos: bool) -> list:
    if todos:
        return items
    return items[skip: skip + limit] if limit else items


def _paginar_reporte(reporte: dict, filtros: dict) -> dict:
    """Pagina los sub-listados (familias y por_articulo) dentro de cada
    localidad, segun limit_familias/limit_articulos/todos."""
    if filtros.get("todos"):
        return reporte
    lf = int(filtros.get("limit_familias") or 20)
    la = int(filtros.get("limit_articulos") or 50)
    for loc in reporte.get("por_localidad", []):
        loc["familias"] = _paginar_lista(loc.get("familias", []), lf, 0, False)
        loc["por_articulo"] = _paginar_lista(loc.get("por_articulo", []), la, 0, False)
        loc["totales_localidad"]["familias_devueltas"] = len(loc["familias"])
        loc["totales_localidad"]["articulos_devueltos"] = len(loc["por_articulo"])
    return reporte


def calcular_necesidades_desde_kits(db: Session, body: dict, user: dict | None = None) -> dict:
    """Etapa 1 del motor unico. NO toca stock. Opcional persist."""
    id_ev = body.get("id_evento_rida")
    id_sol = body.get("id_solicitud")
    if not id_ev and id_sol:
        ev = _get_evento_rida_de_solicitud(db, id_sol)
        id_ev = ev["id_evento_rida"]
    if not id_ev:
        raise HTTPException(status_code=422, detail="Se requiere id_evento_rida o id_solicitud")
    if user is not None:
        _validar_scope_evento_rida(db, user, int(id_ev))
    r = motor_asignacion.calcular_necesidades_desde_kits(
        db,
        id_evento_rida=int(id_ev),
        id_municipio=body.get("id_municipio"),
        id_departamento=body.get("id_departamento"),
        id_edan_localidad=body.get("id_edan_localidad"),
        id_categoria_ayuda=body.get("id_categoria_ayuda"),
        id_kit_forzado=body.get("id_kit_forzado"),
        resolucion_kit=body.get("resolucion_kit") or "AUTOMATICA",
        prioridad_por_defecto=int(body.get("prioridad_por_defecto") or 2),
        prioridad_por_perfil=body.get("prioridad_por_perfil"),
        con_desglose_personas=bool(body.get("con_desglose_personas")),
    )
    escritas = 0
    if body.get("persistir_en_necesidad"):
        escritas = motor_asignacion.persistir_necesidades_kit(
            db, r, forzar_manual=bool(body.get("forzar_manual")),
            id_usuario=(user or {}).get("id_usuario"))
        r["persistidas"] = escritas
    else:
        r["persistidas"] = None
    r = _paginar_reporte(r, body)
    r.pop("_lineas_planas", None)
    return r


# ---- Zonas geograficas ----

def listar_zonas_geograficas(db: Session, solo_activos: bool = False) -> list[dict]:
    """Catalogo: sin paginar. Incluye n_municipios."""
    where = "WHERE z.activo = TRUE" if solo_activos else ""
    return _rows(db, f"""
        SELECT z.*, (SELECT COUNT(*) FROM rida.cat_zona_municipio zm WHERE zm.id_zona = z.id_zona) AS n_municipios
        FROM rida.cat_zona_geografica z {where} ORDER BY z.codigo
    """, {})


def obtener_zona(db: Session, id_zona: int) -> dict:
    z = _row(db, "SELECT * FROM rida.cat_zona_geografica WHERE id_zona=:id", {"id": id_zona})
    if not z:
        raise HTTPException(status_code=404, detail="Zona no encontrada")
    z["municipios"] = _rows(db, """
        SELECT m.id, m.nombre, m.id_departamento
        FROM rida.cat_zona_municipio zm JOIN shared.municipio m ON m.id = zm.id_municipio
        WHERE zm.id_zona=:id ORDER BY m.nombre
    """, {"id": id_zona})
    return z


def crear_zona_geografica(db: Session, data: dict) -> dict:
    z = _row(db, """
        INSERT INTO rida.cat_zona_geografica (codigo, nombre, descripcion, altitud_media_m, activo)
        VALUES (:codigo, :nombre, :descripcion, :altitud_media_m, :activo)
        RETURNING *
    """, {"codigo": data["codigo"], "nombre": data["nombre"],
          "descripcion": data.get("descripcion"),
          "altitud_media_m": data.get("altitud_media_m"),
          "activo": data.get("activo") if data.get("activo") is not None else True})
    for m in data.get("id_municipios") or []:
        db.execute(text("INSERT INTO rida.cat_zona_municipio (id_zona, id_municipio) VALUES (:z,:m) ON CONFLICT DO NOTHING"),
                   {"z": z["id_zona"], "m": int(m)})
    db.commit()
    return obtener_zona(db, z["id_zona"])


def actualizar_zona_geografica(db: Session, id_zona: int, data: dict) -> dict:
    obtener_zona(db, id_zona)
    campos = {k: v for k, v in data.items() if k in ("nombre","descripcion","altitud_media_m","activo") and v is not None}
    if campos:
        sets = ", ".join(f"{k}=:{k}" for k in campos)
        campos["id"] = id_zona
        db.execute(text(f"UPDATE rida.cat_zona_geografica SET {sets} WHERE id_zona=:id"), campos)
    if "id_municipios" in data and data["id_municipios"] is not None:
        db.execute(text("DELETE FROM rida.cat_zona_municipio WHERE id_zona=:id"), {"id": id_zona})
        for m in data["id_municipios"]:
            db.execute(text("INSERT INTO rida.cat_zona_municipio (id_zona, id_municipio) VALUES (:z,:m) ON CONFLICT DO NOTHING"),
                       {"z": id_zona, "m": int(m)})
    db.commit()
    return obtener_zona(db, id_zona)


def desactivar_zona_geografica(db: Session, id_zona: int) -> dict:
    obtener_zona(db, id_zona)
    db.execute(text("UPDATE rida.cat_zona_geografica SET activo=FALSE WHERE id_zona=:id"), {"id": id_zona})
    db.commit()
    return obtener_zona(db, id_zona)


def listar_municipios_de_zona(db: Session, id_zona: int) -> list[dict]:
    obtener_zona(db, id_zona)
    return _rows(db, """
        SELECT m.id, m.nombre, m.id_departamento, d.nombre AS departamento
        FROM rida.cat_zona_municipio zm
        JOIN shared.municipio m ON m.id = zm.id_municipio
        LEFT JOIN shared.departamento d ON d.id = m.id_departamento
        WHERE zm.id_zona=:z ORDER BY m.nombre
    """, {"z": id_zona})


def asociar_municipios_zona(db: Session, id_zona: int, id_municipios: list[int]) -> dict:
    obtener_zona(db, id_zona)
    agregados = 0
    for m in id_municipios or []:
        r = db.execute(text("""
            INSERT INTO rida.cat_zona_municipio (id_zona, id_municipio) VALUES (:z,:m)
            ON CONFLICT DO NOTHING
        """), {"z": id_zona, "m": int(m)}).rowcount
        agregados += r
    db.commit()
    return {"id_zona": id_zona, "agregados": agregados,
            "municipios": listar_municipios_de_zona(db, id_zona)}


def desasociar_municipio_zona(db: Session, id_zona: int, id_municipio: int) -> dict:
    obtener_zona(db, id_zona)
    db.execute(text("DELETE FROM rida.cat_zona_municipio WHERE id_zona=:z AND id_municipio=:m"),
               {"z": id_zona, "m": id_municipio})
    db.commit()
    return {"id_zona": id_zona, "desasociado": int(id_municipio),
            "municipios": listar_municipios_de_zona(db, id_zona)}


# ---- REPORTES ----

def _resumen_municipio_evento(db: Session, id_evento_rida: int, id_municipio: int | None) -> dict:
    """Almacenes municipales, departamentales y nacional con conteos."""
    ev = _row(db, """
        SELECT ev.id_evento_rida, ev.codigo, e.id_municipio, e.id_departamento,
               m.nombre AS municipio_nombre, d.nombre AS departamento_nombre
        FROM rida.evento_rida ev JOIN edan.edan e ON e.id_edan=ev.id_edan
        LEFT JOIN shared.municipio m ON m.id = e.id_municipio
        LEFT JOIN shared.departamento d ON d.id = e.id_departamento
        WHERE ev.id_evento_rida=:id
    """, {"id": id_evento_rida}) or {}
    mun = id_municipio or ev.get("id_municipio")
    dep = ev.get("id_departamento")
    propios = _rows(db, """
        SELECT a.id_almacen, a.codigo, a.nombre, a.nivel,
               COALESCE((SELECT COUNT(DISTINCT s.id_articulo) FROM rida.almacen_stock s WHERE s.id_almacen=a.id_almacen AND s.cantidad_disponible > 0),0) AS n_articulos,
               COALESCE((SELECT SUM(s.cantidad_disponible) FROM rida.almacen_stock s WHERE s.id_almacen=a.id_almacen),0) AS n_unidades
        FROM rida.almacen a WHERE a.estado='ACTIVO' AND a.id_municipio=:m
        ORDER BY a.nombre
    """, {"m": mun}) if mun else []
    depto = _rows(db, """
        SELECT a.id_almacen, a.codigo, a.nombre, a.nivel,
               COALESCE((SELECT COUNT(DISTINCT s.id_articulo) FROM rida.almacen_stock s WHERE s.id_almacen=a.id_almacen AND s.cantidad_disponible > 0),0) AS n_articulos,
               COALESCE((SELECT SUM(s.cantidad_disponible) FROM rida.almacen_stock s WHERE s.id_almacen=a.id_almacen),0) AS n_unidades
        FROM rida.almacen a WHERE a.estado='ACTIVO' AND a.id_departamento=:d AND (a.id_municipio IS NULL OR a.id_municipio <> :m)
        ORDER BY a.nombre
    """, {"d": dep, "m": mun}) if dep else []
    nac = _row(db, """
        SELECT a.id_almacen, a.codigo, a.nombre, a.nivel,
               COALESCE((SELECT COUNT(DISTINCT s.id_articulo) FROM rida.almacen_stock s WHERE s.id_almacen=a.id_almacen AND s.cantidad_disponible > 0),0) AS n_articulos,
               COALESCE((SELECT SUM(s.cantidad_disponible) FROM rida.almacen_stock s WHERE s.id_almacen=a.id_almacen),0) AS n_unidades
        FROM rida.almacen a WHERE a.estado='ACTIVO' AND a.nivel='nacional' LIMIT 1
    """, {})
    return {
        "id_evento_rida": id_evento_rida,
        "id_municipio": mun, "municipio": ev.get("municipio_nombre"),
        "id_departamento": dep, "departamento": ev.get("departamento_nombre"),
        "almacenes_propios": [dict(r) for r in propios],
        "almacenes_departamento": [dict(r) for r in depto],
        "almacen_nacional": dict(nac) if nac else None,
    }


def _aplicar_nivel_almacen(asignacion: dict, nivel: str | None) -> dict:
    """Si el operador pide ver solo MUNICIPAL (o DEPARTAMENTAL), reasigna las
    cifras 'hasta_nacional' y brechas. Filtra consolidado y por_articulo para
    reflejar ese alcance."""
    if not nivel:
        return asignacion
    niveles = {"MUNICIPAL": ["MUNICIPAL"],
               "DEPARTAMENTAL": ["MUNICIPAL", "DEPARTAMENTAL"],
               "NACIONAL": ["MUNICIPAL", "DEPARTAMENTAL", "NACIONAL"]}[nivel]
    # filtrar consolidado
    asignacion["consolidado"] = [c for c in asignacion.get("consolidado", [])
                                   if c.get("nivel_origen") in niveles]
    # recalcular totales con filtro
    tot_req = 0.0; tot_asig = 0.0; tot_falt = 0.0
    tot_am = 0.0; tot_ad = 0.0; tot_an = 0.0
    for l in asignacion.get("detalle", []):
        a_mun = float(l.get("asignado_municipal") or 0)
        a_dep = float(l.get("asignado_departamental") or 0) if "DEPARTAMENTAL" in niveles else 0.0
        a_nac = float(l.get("asignado_nacional") or 0) if "NACIONAL" in niveles else 0.0
        asignado_local = a_mun + a_dep + a_nac
        brecha_local = float(l.get("brecha") or 0)
        faltante_local = max(brecha_local - asignado_local, 0.0)
        tot_req += float(l.get("requerido") or 0)
        tot_am += a_mun; tot_ad += a_dep; tot_an += a_nac
        tot_asig += asignado_local; tot_falt += faltante_local
        l["asignado_departamental_visible"] = a_dep
        l["asignado_nacional_visible"] = a_nac
        l["asignado_visible"] = asignado_local
        l["faltante_visible"] = faltante_local
    asignacion["totales"]["asignado_municipal"] = round(tot_am, 3)
    asignacion["totales"]["asignado_departamental"] = round(tot_ad, 3)
    asignacion["totales"]["asignado_nacional"] = round(tot_an, 3)
    asignacion["totales"]["asignado"] = round(tot_asig, 3)
    asignacion["totales"]["faltante"] = round(tot_falt, 3)
    req = asignacion["totales"]["requerido"]
    asignacion["totales"]["cobertura_pct"] = round((tot_asig / req * 100) if req > 0 else 100, 2)
    asignacion["brecha_por_nivel"] = {
        "alcance_consultado": nivel,
        "asignable": round(tot_asig, 3),
        "faltante": round(tot_falt, 3),
        "cobertura_pct": asignacion["totales"]["cobertura_pct"],
        "desglose": {
            "MUNICIPAL": round(tot_am, 3),
            "DEPARTAMENTAL": round(tot_ad, 3) if "DEPARTAMENTAL" in niveles else None,
            "NACIONAL": round(tot_an, 3) if "NACIONAL" in niveles else None,
        },
    }
    # refrescar por_localidad con el filtro
    for loc in asignacion.get("por_localidad", []):
        for a in loc.get("por_articulo", []):
            ad = float(a.get("asignado_departamental") or 0) if "DEPARTAMENTAL" in niveles else 0.0
            an = float(a.get("asignado_nacional") or 0) if "NACIONAL" in niveles else 0.0
            a["asignado_departamental"] = round(ad, 3)
            a["asignado_nacional"] = round(an, 3)
            a["asignado"] = round(float(a.get("asignado_municipal") or 0) + ad + an, 3)
            a["faltante"] = round(max(float(a.get("brecha") or 0) - a["asignado"], 0.0), 3)
            if a["asignado_municipal"] >= a["brecha"]:
                a["recomendacion"] = "OK_DESPACHO_MUNICIPAL"
            elif "DEPARTAMENTAL" in niveles and a["asignado_municipal"] + a["asignado_departamental"] >= a["brecha"]:
                a["recomendacion"] = "ESCALAR_A_DEPARTAMENTAL"
            elif "NACIONAL" in niveles and a["asignado_municipal"] + a["asignado_departamental"] + a["asignado_nacional"] >= a["brecha"]:
                a["recomendacion"] = "ESCALAR_A_NACIONAL"
            else:
                a["recomendacion"] = "SOLICITAR_A_OTRA_INSTANCIA"
        t = loc["totales_localidad"]
        t["asignado_departamental"] = round(sum(a["asignado_departamental"] for a in loc["por_articulo"]), 3)
        t["asignado_nacional"] = round(sum(a["asignado_nacional"] for a in loc["por_articulo"]), 3)
        t["asignado"] = round(sum(a["asignado"] for a in loc["por_articulo"]), 3)
        t["faltante"] = round(sum(a["faltante"] for a in loc["por_articulo"]), 3)
    return asignacion


def reporte_que_se_necesita(db: Session, id_evento_rida: int, filtros: dict, user: dict | None = None) -> dict:
    """Etapa 1: calculo desde kit x empadronamiento. No mira stock."""
    _validar_scope_evento_rida(db, user, int(id_evento_rida))
    r = motor_asignacion.calcular_necesidades_desde_kits(
        db,
        id_evento_rida=int(id_evento_rida),
        id_municipio=filtros.get("municipio"),
        id_departamento=filtros.get("departamento"),
        id_edan_localidad=filtros.get("id_edan_localidad"),
        id_categoria_ayuda=filtros.get("id_categoria_ayuda"),
        resolucion_kit=filtros.get("resolucion_kit") or "AUTOMATICA",
        id_kit_forzado=filtros.get("id_kit_forzado"),
        prioridad_por_defecto=int(filtros.get("prioridad_por_defecto") or 2),
        prioridad_por_perfil=filtros.get("prioridad_por_perfil"),
        con_desglose_personas=bool(filtros.get("con_desglose_personas")),
    )
    r = _paginar_reporte(r, filtros)
    r.pop("_lineas_planas", None)
    # aplicar filtro de prioridad (opcional)
    pr = filtros.get("prioridad")
    if pr:
        for loc in r.get("por_localidad", []):
            loc["por_articulo"] = [a for a in loc["por_articulo"]
                                    if not a.get("por_prioridad") or a["por_prioridad"].get(int(pr), 0) > 0]
            loc["familias"] = [f for f in loc["familias"]
                                 if any(int(x.get("prioridad") or 3) <= int(pr) for x in f["articulos"])]
    return r


def reporte_que_puedo_entregar(db: Session, id_evento_rida: int, filtros: dict, user: dict | None = None) -> dict:
    """Etapa 2: calculo necesidades vs stock. Escala municipal->depto->nacional."""
    _validar_scope_evento_rida(db, user, int(id_evento_rida))
    # id_solicitud asociada (si existe)
    sol = _row(db, """
        SELECT id_solicitud, etapa FROM rida.solicitud
        WHERE id_evento_rida=:id AND id_modalidad=1 ORDER BY id_solicitud DESC LIMIT 1
    """, {"id": id_evento_rida}) or {}
    # contexto territorial del municipio
    municipio_info = _resumen_municipio_evento(db, int(id_evento_rida), filtros.get("municipio"))
    a = motor_asignacion.ejecutar_asignacion(
        db,
        id_solicitud=int(sol.get("id_solicitud") or 0),
        id_evento_rida=int(id_evento_rida),
        filtros={
            "id_municipio": filtros.get("municipio"),
            "id_departamento": filtros.get("departamento"),
            "id_edan_localidad": filtros.get("id_edan_localidad"),
            "id_categoria_ayuda": filtros.get("id_categoria_ayuda"),
            "prioridad_max": filtros.get("prioridad"),
        },
        con_desglose_personas=bool(filtros.get("con_desglose_personas")),
    )
    a = _aplicar_nivel_almacen(a, filtros.get("nivel_almacen"))
    a = _paginar_reporte(a, filtros)
    # enriquecer con municipio y plan vigente
    a["municipio"] = municipio_info
    a["id_solicitud"] = sol.get("id_solicitud")
    a["etapa_solicitud"] = sol.get("etapa")
    # plan vigente
    pv = _row(db, """
        SELECT id_plan, fecha_creacion, estado FROM rida.plan_asignacion
        WHERE id_evento_rida=:id AND modo='confirmado' AND estado='vigente'
        ORDER BY fecha_creacion DESC LIMIT 1
    """, {"id": id_evento_rida})
    a["plan_vigente"] = dict(pv) if pv else None
    return a


def reporte_localidades_paginadas(db: Session, id_evento_rida: int, *,
                                   limit: int = 50, skip: int = 0, todos: bool = False,
                                   municipio: int | None = None, prioridad: int | None = None,
                                   con_resumen_articulos: bool = False,
                                   user: dict | None = None) -> tuple[list, int]:
    """Disgregacion paginable por localidad, basada en la etapa 1."""
    _validar_scope_evento_rida(db, user, int(id_evento_rida))
    r = motor_asignacion.calcular_necesidades_desde_kits(
        db, id_evento_rida=int(id_evento_rida), id_municipio=municipio,
        prioridad_por_defecto=2 if not prioridad else prioridad,
    )
    locs = r.get("por_localidad", [])
    out = []
    for l in locs:
        item = {"id_edan_localidad": l["id_edan_localidad"],
                "localidad": l["localidad"],
                "totales_localidad": l["totales_localidad"],
                "por_perfil_vulnerable": l["por_perfil_vulnerable"]}
        if con_resumen_articulos:
            item["por_articulo"] = l["por_articulo"][:20]
        out.append(item)
    total = len(out)
    if todos:
        return out, total
    return out[skip: skip + limit], total
