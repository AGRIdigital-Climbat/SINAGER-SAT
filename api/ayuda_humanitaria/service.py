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
from datetime import date, datetime

from fastapi import HTTPException
from sqlalchemy import text
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from . import motor, motor_necesidades, motor_asignacion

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
    import json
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


def _sol_or_404(db: Session, id_solicitud: int) -> dict:
    sol = _row(db, """
        SELECT id_solicitud, id_evento_rida, id_modalidad, etapa,
               id_municipio, id_departamento
        FROM rida.solicitud WHERE id_solicitud = :id
    """, {"id": id_solicitud})
    if not sol:
        raise HTTPException(status_code=404, detail="Solicitud no encontrada")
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
        SELECT 1 AS ok FROM rida.solicitud_articulo
        WHERE id_solicitud = :id LIMIT 1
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
    volumenes de la cola son pequenos y `todos` cubre lotes/KPIs."""
    conds = ["s.etapa = ANY(CAST(:etapas AS text[]))"]
    params: dict = {"etapas": list(ETAPAS_COLA)}
    if user_scope.get("id_municipio"):
        conds.append("COALESCE(s.id_municipio, e.id_municipio) = :scope_municipio")
        params["scope_municipio"] = user_scope["id_municipio"]
    elif user_scope.get("id_departamento"):
        conds.append("COALESCE(s.id_departamento, e.id_departamento) = :scope_departamento")
        params["scope_departamento"] = user_scope["id_departamento"]
    if filtros.get("id_modalidad"):
        conds.append("s.id_modalidad = :id_modalidad")
        params["id_modalidad"] = filtros["id_modalidad"]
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
    return _rows(db, """
        SELECT sa.id_solicitud_articulo, sa.id_solicitud, sa.id_articulo,
               a.nombre AS articulo, a.codigo AS codigo_articulo,
               sa.id_regla, r.nombre_regla,
               sa.cantidad, sa.unidad, sa.aprobado, sa.fuente, sa.observaciones, sa.fecha
        FROM rida.solicitud_articulo sa
        JOIN rida.cat_articulo a ON a.id_articulo = sa.id_articulo
        LEFT JOIN rida.regla_calculo_kit r ON r.id_regla = sa.id_regla
        WHERE sa.id_solicitud = :id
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


def _persistir_agregados(db: Session, id_solicitud: int, agregados: list,
                         forzar: bool) -> int:
    """Upsert de los totales por articulo en solicitud_articulo (fuente='motor').

    Las filas fuente='manual' NO se tocan salvo forzar=True.
    Devuelve cuantas filas se escribieron.
    """
    existentes = {a["id_articulo"]: a for a in listar_articulos(db, id_solicitud)}
    escritas = 0
    for calc in agregados:
        ex = existentes.get(calc["id_articulo"])
        if ex and ex["fuente"] == "manual" and not forzar:
            continue  # el ajuste manual manda sobre el motor
        if ex:
            db.execute(text("""
                UPDATE rida.solicitud_articulo
                SET cantidad = :cant, unidad = :uni, id_regla = :reg,
                    fecha = CURRENT_TIMESTAMP
                WHERE id_solicitud = :id AND id_articulo = :art
            """), {"cant": calc["cantidad"], "uni": calc["unidad"],
                   "reg": calc["id_regla"], "id": id_solicitud,
                   "art": calc["id_articulo"]})
        else:
            db.execute(text("""
                INSERT INTO rida.solicitud_articulo
                    (id_solicitud, id_articulo, id_regla, cantidad, unidad, fuente)
                VALUES (:id, :art, :reg, :cant, :uni, 'motor')
            """), {"id": id_solicitud, "art": calc["id_articulo"],
                   "reg": calc["id_regla"], "cant": calc["cantidad"],
                   "uni": calc["unidad"]})
        escritas += 1
    return escritas


def _ultima_version(db: Session, id_regla: int) -> dict | None:
    return _row(db, """
        SELECT id_version, numero_version, configuracion_json
        FROM rida.regla_calculo_version
        WHERE id_regla = :id ORDER BY numero_version DESC LIMIT 1
    """, {"id": id_regla})


def _registrar_ejecucion(db: Session, id_solicitud: int, id_usuario: int | None,
                         por_familia: list, version_map: dict) -> str:
    """Historial de una ejecucion OPERATIVA: cabecera + detalle por familia."""
    id_calculo = db.execute(text("""
        INSERT INTO rida.ejecucion_calculo (id_solicitud, modo, estado, id_usuario)
        VALUES (:sol, 'operativo', 'completado', :usr)
        RETURNING id_calculo
    """), {"sol": id_solicitud, "usr": id_usuario}).scalar()
    for f in por_familia:
        id_version = version_map.get(f["id_regla"])
        if id_version is None:
            raise HTTPException(
                status_code=409,
                detail=f"La regla {f['id_regla']} está publicada sin versión "
                       f"registrada; publíquela de nuevo")
        db.execute(text("""
            INSERT INTO rida.ejecucion_calculo_detalle
                (id_calculo, id_familia, id_regla, id_version, id_articulo,
                 cantidad_calculada, unidad_medida)
            VALUES (:calc, :fam, :reg, :ver, :art, :cant, :uni)
        """), {"calc": id_calculo, "fam": f["id_familia"], "reg": f["id_regla"],
               "ver": id_version, "art": f["id_articulo"],
               "cant": f["cantidad"], "uni": f["unidad"]})
    return str(id_calculo)


def ejecutar_motor_calculo(db: Session, id_solicitud: int, user: dict | None,
                           forzar: bool = False, persistir: bool = True) -> dict:
    """Motor de calculo por KITS (§2.6). persistir=False = preview.

    Cada kit devuelve UNA fila por detalle (calculados); al persistir las
    cantidades se SUMAN por articulo (un mismo articulo en 2 kits se suma)
    y el id_regla guardado es el del kit con mayor prioridad. v2.58.0: una
    ejecucion persistida queda en el historial (ejecucion_calculo + detalle
    por familia); el preview no deja rastro.
    """
    sol = _sol_or_404(db, id_solicitud)
    if user is not None:
        validar_scope(db, user, id_solicitud)
    if persistir and sol["etapa"] != "EN_APROBACION":
        raise HTTPException(
            status_code=409,
            detail=f"El motor debe estar iniciado (etapa EN_APROBACION, actual: {sol['etapa']})")
    calculados, por_familia = motor.ejecutar_kits_completo(
        db, sol["id_evento_rida"], con_desglose=True)
    agregados = motor.agrupar_calculados(calculados)
    if persistir:
        _persistir_agregados(db, id_solicitud, agregados, forzar)
        version_map = {}
        for rid in {c["id_regla"] for c in calculados}:
            v = _ultima_version(db, rid)
            if v:
                version_map[rid] = v["id_version"]
        _registrar_ejecucion(
            db, id_solicitud, user["id_usuario"] if user else None,
            por_familia, version_map)
        _registrar_paso(db, id_solicitud, 2, "Motor de cálculo", "EJECUTAR_CALCULO",
                        "EN_APROBACION", None, user["id_usuario"] if user else None,
                        nivel="determinacion", tipo_evento="CALCULO_EJECUTADO",
                        metadata={"articulos": len(agregados), "familias": len(por_familia)})
        db.commit()
    return {
        "id_solicitud": id_solicitud,
        "persistido": persistir,
        "calculados": calculados,
        "articulos": listar_articulos(db, id_solicitud) if persistir else agregados,
    }


def actualizar_articulo(db: Session, id_solicitud: int, id_articulo: int, body,
                        user: dict | None = None) -> dict:
    sol = _sol_or_404(db, id_solicitud)
    if user is not None:
        validar_scope(db, user, id_solicitud)
    art = _row(db, """
        SELECT id_articulo, unidad_de_medida FROM rida.cat_articulo
        WHERE id_articulo = :id
    """, {"id": id_articulo})
    if not art:
        raise HTTPException(status_code=404, detail=f"Artículo {id_articulo} no encontrado")
    ex = _row(db, """
        SELECT id_solicitud_articulo FROM rida.solicitud_articulo
        WHERE id_solicitud = :id AND id_articulo = :art
    """, {"id": id_solicitud, "art": id_articulo})
    if ex:
        sets, params = ["fuente = 'manual'", "fecha = CURRENT_TIMESTAMP"], \
                       {"id": id_solicitud, "art": id_articulo}
        if body.cantidad is not None:
            sets.append("cantidad = :cant")
            params["cant"] = body.cantidad
        if body.aprobado is not None:
            sets.append("aprobado = :aprob")
            params["aprob"] = body.aprobado
        if body.observaciones is not None:
            sets.append("observaciones = :obs")
            params["obs"] = body.observaciones
        db.execute(text(
            f"UPDATE rida.solicitud_articulo SET {', '.join(sets)} "
            f"WHERE id_solicitud = :id AND id_articulo = :art"), params)
    else:
        db.execute(text("""
            INSERT INTO rida.solicitud_articulo
                (id_solicitud, id_articulo, cantidad, unidad, aprobado, fuente, observaciones)
            VALUES (:id, :art, :cant, :uni, COALESCE(:aprob, FALSE), 'manual', :obs)
        """), {"id": id_solicitud, "art": id_articulo, "cant": body.cantidad or 0,
               "uni": art["unidad_de_medida"], "aprob": body.aprobado,
               "obs": body.observaciones})
    _registrar_paso(db, id_solicitud, 2, "Ajuste manual de artículo", "ACTUALIZAR_ARTICULO",
                    sol["etapa"], body.observaciones,
                    user["id_usuario"] if user else id_usuario, nivel="determinacion",
                    tipo_evento="ARTICULO_ACTUALIZADO",
                    metadata={"id_articulo": id_articulo, "cantidad": body.cantidad})
    db.commit()
    return next((a for a in listar_articulos(db, id_solicitud)
                 if a["id_articulo"] == id_articulo), None)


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
#  CRUD de reglas del motor por KITS (§2.6)
# ============================================================================

_SQL_REGLA_BASE = """
    SELECT k.id_regla, k.nombre_regla, k.criterio_aplicacion,
           k.rango_edad_min_dias, k.rango_edad_max_dias, k.requiere_gestante,
           k.requiere_discapacidad, k.sexo, k.dias_duracion, k.redondeo,
           k.prioridad, k.activo, k.orden, k.estado, k.fecha_creacion,
           k.fecha_modificacion,
           COALESCE((SELECT MAX(v.numero_version)
                     FROM rida.regla_calculo_version v
                     WHERE v.id_regla = k.id_regla), 0) AS version_actual
    FROM rida.regla_calculo_kit k
"""

_COLUMNAS_REGLA = (
    "nombre_regla", "criterio_aplicacion", "rango_edad_min_dias",
    "rango_edad_max_dias", "requiere_gestante", "requiere_discapacidad", "sexo",
    "dias_duracion", "redondeo", "prioridad", "activo", "orden",
)


def _detalles_de_regla(db: Session, id_regla: int) -> list:
    return _rows(db, """
        SELECT d.id_detalle_regla, d.id_articulo, d.cantidad_base_diaria,
               d.cantidad_min, d.cantidad_max, a.nombre AS articulo,
               a.unidad_de_medida AS unidad
        FROM rida.detalle_parametro_kit d
        JOIN rida.cat_articulo a ON a.id_articulo = d.id_articulo
        WHERE d.id_regla = :id
        ORDER BY d.id_detalle_regla
    """, {"id": id_regla})


def _regla_response(db: Session, id_regla: int) -> dict | None:
    regla = _row(db, _SQL_REGLA_BASE + " WHERE k.id_regla = :id", {"id": id_regla})
    if not regla:
        return None
    regla["detalles"] = _detalles_de_regla(db, id_regla)
    return regla


def listar_reglas(db: Session, id_articulo: int | None = None,
                  criterio_aplicacion: str | None = None,
                  solo_activas: bool = False,
                  estado: str | None = None) -> list:
    conds, params = ["1 = 1"], {}
    if id_articulo:
        conds.append("EXISTS (SELECT 1 FROM rida.detalle_parametro_kit d "
                     "WHERE d.id_regla = k.id_regla AND d.id_articulo = :art)")
        params["art"] = id_articulo
    if criterio_aplicacion:
        conds.append("k.criterio_aplicacion = :crit")
        params["crit"] = criterio_aplicacion
    if solo_activas:
        conds.append("k.activo")
    if estado:
        conds.append("k.estado = :estado")
        params["estado"] = estado
    filas = _rows(db, f"{_SQL_REGLA_BASE} WHERE {' AND '.join(conds)} "
                      "ORDER BY k.orden, k.prioridad, k.id_regla", params)
    for f in filas:
        f["detalles"] = _detalles_de_regla(db, f["id_regla"])
    return filas


def _validar_detalles(db: Session, detalles) -> None:
    if not detalles:
        raise HTTPException(status_code=422, detail="El kit debe tener al menos un artículo")
    vistos = set()
    for i, d in enumerate(detalles):
        if not _row(db, "SELECT 1 AS ok FROM rida.cat_articulo WHERE id_articulo = :id",
                    {"id": d.id_articulo}):
            raise HTTPException(status_code=409,
                                detail=f"detalles[{i}]: artículo {d.id_articulo} no existe")
        if d.id_articulo in vistos:
            raise HTTPException(status_code=409,
                                detail=f"detalles[{i}]: artículo {d.id_articulo} repetido en el kit")
        vistos.add(d.id_articulo)
        if d.cantidad_max is not None and d.cantidad_min is not None \
                and d.cantidad_max < d.cantidad_min:
            raise HTTPException(
                status_code=400,
                detail=f"detalles[{i}]: cantidad_max no puede ser menor que cantidad_min")


def _validar_regla(db: Session, body) -> None:
    _validar_detalles(db, body.detalles)
    for err in motor.validar_criterio(body.model_dump()):
        raise HTTPException(status_code=422, detail=err)


def crear_regla(db: Session, body) -> dict:
    _validar_regla(db, body)
    try:
        rid = db.execute(text("""
            INSERT INTO rida.regla_calculo_kit
                (nombre_regla, criterio_aplicacion, rango_edad_min_dias,
                 rango_edad_max_dias, requiere_gestante, requiere_discapacidad,
                 sexo, dias_duracion, redondeo, prioridad, activo, orden, estado)
            VALUES (:nombre, :criterio, :emin, :emax, :gestante, :disc, :sexo,
                    :dias, :redondeo, :prioridad, :activo, :orden, 'borrador')
            RETURNING id_regla
        """), {"nombre": body.nombre_regla, "criterio": body.criterio_aplicacion,
               "emin": body.rango_edad_min_dias, "emax": body.rango_edad_max_dias,
               "gestante": body.requiere_gestante, "disc": body.requiere_discapacidad,
               "sexo": body.sexo, "dias": body.dias_duracion,
               "redondeo": body.redondeo, "prioridad": body.prioridad,
               "activo": body.activo, "orden": body.orden}).scalar()
        for d in body.detalles:
            db.execute(text("""
                INSERT INTO rida.detalle_parametro_kit
                    (id_regla, id_articulo, cantidad_base_diaria, cantidad_min, cantidad_max)
                VALUES (:reg, :art, :base, :mini, :maxi)
            """), {"reg": rid, "art": d.id_articulo, "base": d.cantidad_base_diaria,
                   "mini": d.cantidad_min, "maxi": d.cantidad_max})
        db.commit()
    except IntegrityError as exc:
        db.rollback()
        raise HTTPException(status_code=400, detail="No se pudo crear la regla kit")
    return _regla_response(db, rid)


def actualizar_regla(db: Session, id_regla: int, body) -> dict:
    actual = _regla_response(db, id_regla)
    if not actual:
        raise HTTPException(status_code=404, detail=f"Regla {id_regla} no encontrada")
    cambios = body.model_dump(exclude_unset=True)
    detalles = body.detalles
    cambios.pop("detalles", None)
    if not cambios and detalles is None:
        raise HTTPException(status_code=400, detail="Nada que actualizar")
    fusion = {k: actual[k] for k in ("criterio_aplicacion", "rango_edad_min_dias",
                                     "rango_edad_max_dias", "requiere_gestante",
                                     "requiere_discapacidad", "sexo")}
    fusion.update({k: v for k, v in cambios.items() if k in fusion})
    for err in motor.validar_criterio(fusion):
        raise HTTPException(status_code=422, detail=err)
    if detalles is not None:
        _validar_detalles(db, detalles)
    columnas = {k: v for k, v in cambios.items() if k in _COLUMNAS_REGLA}
    if columnas or detalles is not None:
        # v2.58.0: editar una regla PUBLICADA la devuelve a 'borrador' — la
        # configuración publicada es inmutable (versiones); hay que volver a
        # publicar para que el motor vuelva a usarla.
        if actual["estado"] == "publicada":
            columnas = dict(columnas)
            columnas["estado"] = "borrador"
        if columnas:
            sets, params = [], {"id": id_regla}
            for campo, valor in columnas.items():
                sets.append(f"{campo} = :{campo}")
                params[campo] = valor
            sets.append("fecha_modificacion = CURRENT_TIMESTAMP")
            db.execute(text(
                f"UPDATE rida.regla_calculo_kit SET {', '.join(sets)} WHERE id_regla = :id"),
                params)
        if detalles is not None:
            db.execute(text("DELETE FROM rida.detalle_parametro_kit WHERE id_regla = :id"),
                       {"id": id_regla})
            for d in detalles:
                db.execute(text("""
                    INSERT INTO rida.detalle_parametro_kit
                        (id_regla, id_articulo, cantidad_base_diaria, cantidad_min, cantidad_max)
                    VALUES (:reg, :art, :base, :mini, :maxi)
                """), {"reg": id_regla, "art": d.id_articulo, "base": d.cantidad_base_diaria,
                       "mini": d.cantidad_min, "maxi": d.cantidad_max})
        db.commit()
    return _regla_response(db, id_regla)


def eliminar_regla(db: Session, id_regla: int) -> None:
    if not _regla_response(db, id_regla):
        raise HTTPException(status_code=404, detail=f"Regla {id_regla} no encontrada")
    ref = _row(db, """
        SELECT COUNT(*) AS c FROM rida.solicitud_articulo WHERE id_regla = :id
    """, {"id": id_regla})
    if ref["c"] > 0:
        raise HTTPException(
            status_code=409,
            detail=f"La regla tiene {ref['c']} artículo(s) generados; "
                   f"desactívela (activo=false) en lugar de eliminarla")
    hist = _row(db, """
        SELECT COUNT(*) AS c FROM rida.ejecucion_calculo_detalle WHERE id_regla = :id
    """, {"id": id_regla})
    if hist["c"] > 0:
        raise HTTPException(
            status_code=409,
            detail=f"La regla aparece en {hist['c']} detalle(s) de ejecuciones "
                   f"del motor; desactívela (activo=false) en lugar de eliminarla")
    db.execute(text("DELETE FROM rida.regla_calculo_kit WHERE id_regla = :id"), {"id": id_regla})
    db.commit()


# ============================================================================
#  Ciclo de vida de reglas (v2.58.0): validar / simular / publicar / versiones
# ============================================================================

def get_regla(db: Session, id_regla: int) -> dict:
    regla = _regla_response(db, id_regla)
    if not regla:
        raise HTTPException(status_code=404, detail=f"Regla {id_regla} no encontrada")
    return regla


def _validar_estructura_regla(db: Session, regla: dict) -> dict:
    """Estructura + parámetros de una regla (contrato /validar).

    Devuelve {valida, errores, advertencias, resumen}; NO lanza excepciones.
    """
    errores: list[str] = []
    advertencias: list[str] = []

    if not (regla.get("nombre_regla") or "").strip():
        errores.append("nombre_regla es obligatorio")
    if not regla["detalles"]:
        errores.append("El kit debe tener al menos un artículo")

    vistos: set[int] = set()
    for i, d in enumerate(regla["detalles"]):
        art = _row(db, """
            SELECT nombre, activo FROM rida.cat_articulo WHERE id_articulo = :id
        """, {"id": d["id_articulo"]})
        if not art:
            errores.append(f"detalles[{i}]: artículo {d['id_articulo']} no existe en el catálogo")
            continue
        if not art["activo"]:
            errores.append(f"detalles[{i}]: artículo {d['id_articulo']} "
                           f"({art['nombre']}) no está habilitado")
        if d["id_articulo"] in vistos:
            errores.append(f"detalles[{i}]: artículo {d['id_articulo']} repetido en el kit")
        vistos.add(d["id_articulo"])
        if (d.get("cantidad_max") is not None and d.get("cantidad_min") is not None
                and float(d["cantidad_max"]) < float(d["cantidad_min"])):
            errores.append(f"detalles[{i}]: cantidad_max no puede ser menor que cantidad_min")
        if float(d["cantidad_base_diaria"]) <= 0:
            errores.append(f"detalles[{i}]: cantidad_base_diaria debe ser mayor que cero")

    for err in motor.validar_criterio(regla):
        errores.append(err)

    if regla.get("dias_duracion") is None:
        advertencias.append("sin dias_duracion: la cantidad se calcula POR DÍA")
    if all(d.get("cantidad_min") is None and d.get("cantidad_max") is None
           for d in regla["detalles"]):
        advertencias.append("sin acotaciones cantidad_min/cantidad_max en los artículos")
    if regla.get("estado") == "publicada":
        advertencias.append("la regla ya está publicada: editarla la devolverá a borrador")

    resumen = {
        "id_regla": regla.get("id_regla"),
        "nombre_regla": regla.get("nombre_regla"),
        "criterio_aplicacion": regla.get("criterio_aplicacion"),
        "estado": regla.get("estado"),
        "version_actual": regla.get("version_actual"),
        "dias_duracion": regla.get("dias_duracion"),
        "redondeo": regla.get("redondeo"),
        "articulos": [d["articulo"] for d in regla["detalles"]],
    }
    return {"valida": not errores, "errores": errores,
            "advertencias": advertencias, "resumen": resumen}


def validar_regla(db: Session, id_regla: int) -> dict:
    regla = _regla_response(db, id_regla)
    if not regla:
        raise HTTPException(status_code=404, detail=f"Regla {id_regla} no encontrada")
    resultado = _validar_estructura_regla(db, regla)
    if not resultado["valida"]:
        raise HTTPException(status_code=422, detail=resultado)
    return resultado


def simular_regla(db: Session, id_regla: int, body) -> dict:
    """Fórmula unitaria de la regla SIN persistir (población sintética).

    cantidad = clamp(redondeo(cantidad_base × dias × poblacion), min, max)
    por artículo; nada toca la base de datos.
    """
    regla = _regla_response(db, id_regla)
    if not regla:
        raise HTTPException(status_code=404, detail=f"Regla {id_regla} no encontrada")
    poblacion = body.poblacion if (body and body.poblacion) else 1
    dias = (body.dias_duracion if (body and body.dias_duracion is not None)
            else regla["dias_duracion"]) or 1
    if body and body.detalles:
        entradas = []
        for d in body.detalles:
            art = _row(db, """
                SELECT nombre, unidad_de_medida FROM rida.cat_articulo
                WHERE id_articulo = :id
            """, {"id": d.id_articulo})
            if not art:
                raise HTTPException(status_code=404,
                                    detail=f"Artículo {d.id_articulo} no existe")
            entradas.append({"id_articulo": d.id_articulo, "articulo": art["nombre"],
                             "unidad": art["unidad_de_medida"],
                             "cantidad_base_diaria": d.cantidad_base_diaria,
                             "cantidad_min": d.cantidad_min, "cantidad_max": d.cantidad_max})
    else:
        entradas = [{"id_articulo": d["id_articulo"], "articulo": d["articulo"],
                     "unidad": d["unidad"], "cantidad_base_diaria": d["cantidad_base_diaria"],
                     "cantidad_min": d["cantidad_min"], "cantidad_max": d["cantidad_max"]}
                    for d in regla["detalles"]]

    resultado = []
    for d in entradas:
        cantidad = float(d["cantidad_base_diaria"]) * dias * poblacion
        cantidad = motor._redondear(cantidad, regla["redondeo"])
        if d["cantidad_max"] is not None and cantidad > float(d["cantidad_max"]):
            cantidad = float(d["cantidad_max"])
        if d["cantidad_min"] is not None and cantidad < float(d["cantidad_min"]):
            cantidad = float(d["cantidad_min"])
        resultado.append({"id_articulo": d["id_articulo"], "articulo": d["articulo"],
                          "cantidad": cantidad, "unidad": d["unidad"]})
    return {
        "simulacion": True,
        "regla": {"id_regla": regla["id_regla"], "nombre_regla": regla["nombre_regla"],
                  "criterio_aplicacion": regla["criterio_aplicacion"],
                  "estado": regla["estado"]},
        "resultado": resultado,
        "poblacion": poblacion,
        "dias_duracion": dias,
        "persistido_como_necesidad": False,
    }


def _snapshot_regla(regla: dict) -> dict:
    """Configuración exacta de la regla (columnas + detalles) para la versión."""
    snap = {c: regla[c] for c in motor.CAMPOS_KIT_JSON}
    snap["estado"] = "publicada"
    snap["detalles"] = [{
        "id_articulo": d["id_articulo"],
        "cantidad_base_diaria": float(d["cantidad_base_diaria"]),
        "cantidad_min": float(d["cantidad_min"]) if d["cantidad_min"] is not None else None,
        "cantidad_max": float(d["cantidad_max"]) if d["cantidad_max"] is not None else None,
    } for d in regla["detalles"]]
    return snap


def publicar_regla(db: Session, id_regla: int, body, id_usuario: int | None = None) -> dict:
    """Publica una regla: crea la versión inmutable y activa para el motor.

    Exige {confirmar: true} y que la regla supere la validación (422 si no).
    Publicar una regla ya publicada es 409: edítela (vuelve a borrador) y
    vuelva a publicar para generar una versión nueva.
    """
    if not (body and body.confirmar is True):
        raise HTTPException(status_code=400,
                            detail='Debe confirmar la publicación con {"confirmar": true}')
    regla = _regla_response(db, id_regla)
    if not regla:
        raise HTTPException(status_code=404, detail=f"Regla {id_regla} no encontrada")
    validacion = _validar_estructura_regla(db, regla)
    if not validacion["valida"]:
        raise HTTPException(status_code=422, detail=validacion)
    if regla["estado"] == "publicada":
        raise HTTPException(
            status_code=409,
            detail=f"La regla {id_regla} ya está publicada (versión "
                   f"{regla['version_actual']}); edítela —vuelve a borrador— y "
                   f"publique de nuevo para generar otra versión")

    num = db.execute(text("""
        INSERT INTO rida.regla_calculo_version
            (id_regla, numero_version, configuracion_json, publicado_por)
        SELECT :id, COALESCE(MAX(numero_version), 0) + 1,
               CAST(:snap AS jsonb), :usr
        FROM rida.regla_calculo_version WHERE id_regla = :id
        RETURNING numero_version
    """), {"id": id_regla, "snap": json.dumps(_snapshot_regla(regla), default=str),
           "usr": id_usuario}).scalar()
    db.execute(text("""
        UPDATE rida.regla_calculo_kit SET estado = 'publicada',
               fecha_modificacion = CURRENT_TIMESTAMP
        WHERE id_regla = :id
    """), {"id": id_regla})
    db.commit()
    return {"publicada": True, "regla_id": id_regla, "version": num, "estado": "publicada"}


def listar_versiones(db: Session, id_regla: int) -> list:
    if not _row(db, "SELECT 1 AS ok FROM rida.regla_calculo_kit WHERE id_regla = :id",
                {"id": id_regla}):
        raise HTTPException(status_code=404, detail=f"Regla {id_regla} no encontrada")
    return _rows(db, """
        SELECT v.id_version, v.id_regla, v.numero_version, v.configuracion_json,
               v.fecha_publicacion, v.publicado_por
        FROM rida.regla_calculo_version v
        WHERE v.id_regla = :id
        ORDER BY v.numero_version DESC
    """, {"id": id_regla})


# ============================================================================
#  Ejecuciones del motor (v2.58.0): POST /calculos + consultas
# ============================================================================

def crear_calculo(db: Session, body, user: dict | None = None) -> dict:
    """POST /calculos: ejecuta el motor para un expediente.

    - modo 'previsualizacion': calcula (por familia y total) SIN persistir y
      SIN dejar historial (calculo_id = null).
    - modo 'operativo': exige etapa EN_APROBACION, hace el upsert de
      solicitud_articulo (mismas reglas de siempre) y REGISTRA la ejecución
      (cabecera + detalle por familia, con la versión exacta de cada regla).
    - reglas[] permite fijar la versión exacta a ejecutar: una versión antigua
      se ejecuta desde su snapshot JSONB (reproducibilidad histórica).
    """
    sol = _sol_or_404(db, body.id_solicitud)
    if user is not None:
        validar_scope(db, user, body.id_solicitud)
    operativo = body.modo == "operativo"
    if operativo and body.familias:
        raise HTTPException(
            status_code=400,
            detail="familias[] solo se admite en modo previsualizacion: el modo "
                   "operativo calcula TODAS las familias del evento")
    if operativo and sol["etapa"] != "EN_APROBACION":
        raise HTTPException(
            status_code=409,
            detail=f"El modo operativo exige etapa EN_APROBACION (actual: {sol['etapa']})")

    kits_inyectados: list[dict] | None = None
    version_map: dict[int, int] = {}
    if body.reglas:
        kits_inyectados = []
        for r in body.reglas:
            regla = _row(db, _SQL_REGLA_BASE + " WHERE k.id_regla = :id", {"id": r.id_regla})
            if not regla:
                raise HTTPException(status_code=404, detail=f"Regla {r.id_regla} no encontrada")
            if regla["estado"] != "publicada":
                raise HTTPException(
                    status_code=409,
                    detail=f"La regla {r.id_regla} está en borrador; publíquela para ejecutarla")
            if r.numero_version is None:
                v = _ultima_version(db, r.id_regla)
                if not v:
                    raise HTTPException(
                        status_code=409,
                        detail=f"La regla {r.id_regla} no tiene versiones publicadas")
            else:
                v = _row(db, """
                    SELECT id_version, numero_version, configuracion_json
                    FROM rida.regla_calculo_version
                    WHERE id_regla = :id AND numero_version = :nv
                """, {"id": r.id_regla, "nv": r.numero_version})
                if not v:
                    raise HTTPException(
                        status_code=404,
                        detail=f"La regla {r.id_regla} no tiene la versión {r.numero_version}")
            version_map[r.id_regla] = v["id_version"]
            kits_inyectados.extend(
                motor._kits_desde_snapshot(db, r.id_regla, v["configuracion_json"]))

    if body.familias:
        validas = {x["id_familia"] for x in _rows(db, """
            SELECT f.id_familia FROM rida.familia f
            JOIN rida.formulario_rida fr ON fr.id_formulario = f.id_formulario
            WHERE fr.id_evento_rida = :ev AND f.id_familia = ANY(:fams)
        """, {"ev": sol["id_evento_rida"], "fams": body.familias})}
        faltan = [f for f in body.familias if f not in validas]
        if faltan:
            raise HTTPException(
                status_code=404,
                detail=f"Familias inexistentes o fuera del expediente: {faltan}")

    calculados, por_familia = motor.ejecutar_kits_completo(
        db, sol["id_evento_rida"], kits=kits_inyectados,
        id_familias=body.familias, con_desglose=True)
    if not version_map:
        for rid in {c["id_regla"] for c in calculados}:
            v = _ultima_version(db, rid)
            if v:
                version_map[rid] = v["id_version"]
    agregados = motor.agrupar_calculados(calculados)

    res_map: dict[int, list] = {}
    for f in por_familia:
        res_map.setdefault(f["id_familia"], []).append({
            "id_regla": f["id_regla"], "id_articulo": f["id_articulo"],
            "articulo": f["articulo"], "cantidad": f["cantidad"], "unidad": f["unidad"]})
    resultados = [{"id_familia": fid, "articulos": arts} for fid, arts in res_map.items()]

    id_calculo = None
    if operativo:
        _persistir_agregados(db, body.id_solicitud, agregados, body.forzar)
        id_usuario = user["id_usuario"] if user else None
        id_calculo = _registrar_ejecucion(
            db, body.id_solicitud, id_usuario, por_familia, version_map)
        db.commit()

    return {
        "calculo_id": id_calculo,
        "estado": "completado",
        "modo": body.modo,
        "id_solicitud": body.id_solicitud,
        "resultados": resultados,
        "articulos": agregados,
        "inventario_consultado": False,
        "necesidades_registradas": operativo,
    }


def _calculo_cabecera(db: Session, id_calculo, user: dict | None) -> dict:
    """Cabecera de una ejecución + chequeo de scope sobre su solicitud."""
    cab = _row(db, """
        SELECT e.id_calculo, e.id_solicitud, e.modo, e.estado,
               e.fecha_ejecucion, e.id_usuario,
               (SELECT COUNT(*) FROM rida.ejecucion_calculo_detalle d
                 WHERE d.id_calculo = e.id_calculo) AS total_detalles,
               (SELECT COUNT(DISTINCT d.id_familia) FROM rida.ejecucion_calculo_detalle d
                 WHERE d.id_calculo = e.id_calculo) AS total_familias
        FROM rida.ejecucion_calculo e
        WHERE e.id_calculo = :id
    """, {"id": id_calculo})
    if not cab:
        raise HTTPException(status_code=404,
                            detail=f"Ejecución {id_calculo} no encontrada")
    if user is not None:
        validar_scope(db, user, cab["id_solicitud"])
    cab["id_calculo"] = str(cab["id_calculo"])
    return cab


def get_calculo(db: Session, id_calculo, user: dict | None = None) -> dict:
    return _calculo_cabecera(db, id_calculo, user)


def get_calculo_detalle(db: Session, id_calculo, user: dict | None = None) -> list:
    _calculo_cabecera(db, id_calculo, user)
    filas = _rows(db, """
        SELECT d.id_detalle, d.id_calculo, d.id_familia, d.id_regla, d.id_version,
               d.id_articulo, a.nombre AS articulo,
               d.cantidad_calculada, d.unidad_medida
        FROM rida.ejecucion_calculo_detalle d
        JOIN rida.cat_articulo a ON a.id_articulo = d.id_articulo
        WHERE d.id_calculo = :id
        ORDER BY d.id_familia, d.id_regla, d.id_detalle
    """, {"id": id_calculo})
    for f in filas:
        f["id_calculo"] = str(f["id_calculo"])
    return filas


def listar_calculos(db: Session, id_solicitud: int, user: dict | None,
                    limit: int = 100, skip: int = 0, todos: bool = False
                    ) -> tuple[list, int]:
    """Historial de ejecuciones de un expediente (recientes primero)."""
    _sol_or_404(db, id_solicitud)
    if user is not None:
        validar_scope(db, user, id_solicitud)
    page = "" if todos else " LIMIT :limit OFFSET :skip"
    params = {"id": id_solicitud}
    if not todos:
        params.update({"limit": limit, "skip": skip})
    filas = _rows(db, f"""
        SELECT e.id_calculo, e.id_solicitud, e.modo, e.estado, e.fecha_ejecucion,
               e.id_usuario,
               (SELECT COUNT(*) FROM rida.ejecucion_calculo_detalle d
                 WHERE d.id_calculo = e.id_calculo) AS total_detalles,
               (SELECT COUNT(DISTINCT d.id_familia)
                  FROM rida.ejecucion_calculo_detalle d
                 WHERE d.id_calculo = e.id_calculo) AS total_familias
        FROM rida.ejecucion_calculo e
        WHERE e.id_solicitud = :id
        ORDER BY e.fecha_ejecucion DESC{page}
    """, params)
    for f in filas:
        f["id_calculo"] = str(f["id_calculo"])
    total = _row(db, """
        SELECT COUNT(*) AS total FROM rida.ejecucion_calculo WHERE id_solicitud = :id
    """, {"id": id_solicitud})["total"]
    return filas, total


# ============================================================================
#  Motor de NECESIDADES (v2.61.0): CRUD de reglas + preview/persistencia
# ============================================================================

_COLUMNAS_REGLA_NECESIDAD = (
    "nombre", "criterio_aplicacion", "id_categoria_ayuda", "id_articulo",
    "cantidad_base", "dias_duracion", "condiciones", "prioridad", "orden",
    "activo",
)

_SQL_REGLA_NECESIDAD = """
    SELECT r.id_regla_necesidad, r.nombre, r.criterio_aplicacion,
           r.id_categoria_ayuda, c.nombre AS categoria,
           r.id_articulo, a.nombre AS articulo, a.unidad_de_medida AS unidad,
           r.cantidad_base, r.dias_duracion, r.condiciones,
           r.prioridad, r.orden, r.activo,
           r.fecha_creacion, r.fecha_modificacion
    FROM rida.regla_necesidad r
    JOIN rida.cat_articulo a ON a.id_articulo = r.id_articulo
    JOIN rida.cat_categoria_ayuda c
      ON c.id_categoria_ayuda = r.id_categoria_ayuda
"""


def _regla_necesidad_response(db: Session, id_regla: int) -> dict | None:
    return _row(db, _SQL_REGLA_NECESIDAD +
                " WHERE r.id_regla_necesidad = :id", {"id": id_regla})


def listar_reglas_necesidad(db: Session, *, activo: bool | None = None,
                            criterio_aplicacion: str | None = None,
                            id_categoria_ayuda: int | None = None) -> list:
    conds, params = ["1 = 1"], {}
    if activo is not None:
        conds.append("r.activo = :activo")
        params["activo"] = activo
    if criterio_aplicacion:
        conds.append("r.criterio_aplicacion = :crit")
        params["crit"] = criterio_aplicacion
    if id_categoria_ayuda:
        conds.append("r.id_categoria_ayuda = :cat")
        params["cat"] = id_categoria_ayuda
    return _rows(db, _SQL_REGLA_NECESIDAD + " WHERE " + " AND ".join(conds) +
                 " ORDER BY r.orden, r.prioridad, r.id_regla_necesidad", params)


def get_regla_necesidad(db: Session, id_regla: int) -> dict:
    regla = _regla_necesidad_response(db, id_regla)
    if not regla:
        raise HTTPException(status_code=404,
                            detail=f"Regla de necesidad {id_regla} no encontrada")
    return regla


def _validar_regla_necesidad(db: Session, data: dict) -> None:
    id_categoria = data["id_categoria_ayuda"]
    id_articulo = data["id_articulo"]
    cat = _row(db, """
        SELECT 1 AS ok FROM rida.cat_categoria_ayuda
        WHERE id_categoria_ayuda = :id
    """, {"id": id_categoria})
    if not cat:
        raise HTTPException(status_code=400,
                            detail=f"La categoría {id_categoria} no existe")
    art = _row(db, """
        SELECT id_categoria_ayuda FROM rida.cat_articulo
        WHERE id_articulo = :id
    """, {"id": id_articulo})
    if not art:
        raise HTTPException(status_code=400,
                            detail=f"El artículo {id_articulo} no existe")
    if art["id_categoria_ayuda"] != id_categoria:
        raise HTTPException(
            status_code=400,
            detail=f"El artículo {id_articulo} no pertenece a la categoría "
                   f"{id_categoria}")
    for err in motor_necesidades.validar_condiciones(
            data["criterio_aplicacion"], data.get("condiciones")):
        raise HTTPException(status_code=422, detail=err)


def _condiciones_json(condiciones) -> str:
    if condiciones is None:
        condiciones = {}
    if hasattr(condiciones, "model_dump"):
        condiciones = condiciones.model_dump(exclude_none=True)
    return json.dumps(condiciones)


def crear_regla_necesidad(db: Session, body) -> dict:
    data = body.model_dump()
    data["condiciones"] = body.condiciones.model_dump(exclude_none=True)
    _validar_regla_necesidad(db, data)
    try:
        rid = db.execute(text("""
            INSERT INTO rida.regla_necesidad
                (nombre, criterio_aplicacion, id_categoria_ayuda, id_articulo,
                 cantidad_base, dias_duracion, condiciones, prioridad, orden,
                 activo)
            VALUES (:nombre, :criterio, :cat, :art, :base, :dias,
                    CAST(:cond AS jsonb), :pri, :orden, :activo)
            RETURNING id_regla_necesidad
        """), {"nombre": data["nombre"],
               "criterio": data["criterio_aplicacion"],
               "cat": data["id_categoria_ayuda"],
               "art": data["id_articulo"],
               "base": data["cantidad_base"],
               "dias": data["dias_duracion"],
               "cond": _condiciones_json(data["condiciones"]),
               "pri": data["prioridad"], "orden": data["orden"],
               "activo": data["activo"]}).scalar()
        db.commit()
    except IntegrityError as exc:
        db.rollback()
        raise HTTPException(status_code=400,
                            detail="No se pudo crear la regla de necesidad")
    return _regla_necesidad_response(db, rid)


def actualizar_regla_necesidad(db: Session, id_regla: int, body) -> dict:
    actual = get_regla_necesidad(db, id_regla)
    cambios = body.model_dump(exclude_unset=True)
    if not cambios:
        raise HTTPException(status_code=400, detail="Nada que actualizar")
    if "condiciones" in cambios and body.condiciones is not None:
        cambios["condiciones"] = body.condiciones.model_dump(exclude_none=True)

    fusion = {k: actual[k] for k in (
        "nombre", "criterio_aplicacion", "id_categoria_ayuda", "id_articulo",
        "cantidad_base", "dias_duracion", "condiciones", "prioridad", "orden",
        "activo")}
    fusion.update(cambios)
    _validar_regla_necesidad(db, fusion)

    sets, params = [], {"id": id_regla}
    for campo in _COLUMNAS_REGLA_NECESIDAD:
        if campo in cambios:
            valor = cambios[campo]
            if campo == "condiciones":
                sets.append("condiciones = CAST(:condiciones AS jsonb)")
                valor = _condiciones_json(valor)
            else:
                sets.append(f"{campo} = :{campo}")
            params[campo] = valor
    sets.append("fecha_modificacion = CURRENT_TIMESTAMP")
    db.execute(text(
        f"UPDATE rida.regla_necesidad SET {', '.join(sets)} "
        f"WHERE id_regla_necesidad = :id"), params)
    db.commit()
    return _regla_necesidad_response(db, id_regla)


def eliminar_regla_necesidad(db: Session, id_regla: int) -> None:
    get_regla_necesidad(db, id_regla)
    ref = _row(db, """
        SELECT COUNT(*) AS c FROM rida.necesidad
        WHERE id_regla_necesidad = :id
    """, {"id": id_regla})
    if ref["c"] > 0:
        raise HTTPException(
            status_code=409,
            detail=f"La regla generó {ref['c']} necesidad(es); desactívela "
                   f"(activo=false) en lugar de eliminarla")
    db.execute(text("DELETE FROM rida.regla_necesidad "
                    "WHERE id_regla_necesidad = :id"), {"id": id_regla})
    db.commit()


def _familias_evento(db: Session, id_evento_rida: int) -> list[int]:
    return [r["id_familia"] for r in _rows(db, """
        SELECT f.id_familia
        FROM rida.familia f
        JOIN rida.formulario_rida fr ON fr.id_formulario = f.id_formulario
        WHERE fr.id_evento_rida = :ev
    """, {"ev": id_evento_rida})]


def preview_motor_necesidades(db: Session, id_solicitud: int,
                              user: dict | None = None) -> dict:
    """Calcula necesidades sin persistir (vista previa del frontend)."""
    sol = _sol_or_404(db, id_solicitud)
    if user is not None:
        validar_scope(db, user, id_solicitud)
    necesidades, resumen = motor_necesidades.evaluar(
        db, sol["id_evento_rida"])
    resumen = {**resumen, "manuales_reemplazadas": 0, "motoras_eliminadas": 0}
    return {"id_solicitud": id_solicitud, "persistido": False,
            "necesidades": necesidades, "resumen": resumen}


def ejecutar_motor_necesidades(db: Session, id_solicitud: int,
                               user: dict | None = None) -> dict:
    """Calcula y persiste necesidades. El motor manda.

    Reemplaza las necesidades MANUALES de las categorías que el motor cubre
    para cada familia y todas las filas `fuente='motor'` previas del evento;
    luego inserta el resultado actual. Requiere etapa ENVIADA o EN_APROBACION.
    """
    sol = _sol_or_404(db, id_solicitud)
    if user is not None:
        validar_scope(db, user, id_solicitud)
    if sol["etapa"] not in ("ENVIADA", "EN_APROBACION"):
        raise HTTPException(
            status_code=409,
            detail="El motor de necesidades solo persiste en ENVIADA o "
                   f"EN_APROBACION (actual: {sol['etapa']})")

    necesidades, resumen = motor_necesidades.evaluar(
        db, sol["id_evento_rida"])
    familias = _familias_evento(db, sol["id_evento_rida"])

    cubiertas: dict[int, set[int]] = {}
    for n in necesidades:
        cubiertas.setdefault(n["id_familia"], set()).add(n["id_categoria_ayuda"])

    try:
        ids_borrar: list[int] = []
        for id_familia, cats in cubiertas.items():
            ids_borrar.extend(r["id_necesidad"] for r in _rows(db, """
                SELECT id_necesidad FROM rida.necesidad
                WHERE fuente = 'manual' AND id_familia = :fam
                  AND id_categoria_ayuda = ANY(:cats)
            """, {"fam": id_familia, "cats": list(cats)}))
        motoras = _rows(db, """
            SELECT id_necesidad FROM rida.necesidad
            WHERE fuente = 'motor' AND id_familia = ANY(:fams)
        """, {"fams": familias})
        ids_borrar.extend(r["id_necesidad"] for r in motoras)

        if ids_borrar:
            # Defensivo: familia.id_necesidad es un FK legacy.
            db.execute(text("""
                UPDATE rida.familia SET id_necesidad = NULL
                WHERE id_necesidad = ANY(:ids)
            """), {"ids": ids_borrar})
            db.execute(text("DELETE FROM rida.necesidad "
                            "WHERE id_necesidad = ANY(:ids)"),
                       {"ids": ids_borrar})

        for n in necesidades:
            db.execute(text("""
                INSERT INTO rida.necesidad
                    (id_familia, id_categoria_ayuda, id_articulo, cantidad,
                     unidad_de_medida, prioridad, estado, fuente,
                     id_regla_necesidad)
                VALUES (:fam, :cat, :art, :cant, :uni, 3, FALSE, 'motor', :reg)
            """), {"fam": n["id_familia"], "cat": n["id_categoria_ayuda"],
                   "art": n["id_articulo"], "cant": n["cantidad"],
                   "uni": n["unidad"], "reg": n["id_regla"]})
        db.commit()
    except Exception:
        db.rollback()
        raise

    resumen = {**resumen,
               "manuales_reemplazadas": len(ids_borrar) - len(motoras),
               "motoras_eliminadas": len(motoras)}
    return {"id_solicitud": id_solicitud, "persistido": True,
            "necesidades": necesidades, "resumen": resumen}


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
                q: str | None = None, activo: bool | None = None
                ) -> tuple[list[dict], int]:
    """Kits: si `todos=true` sin paginar (catálogo fijo). Si no, los más recientes
    primero (fecha_creacion DESC). Filtros opcionales."""
    where = ["1=1"]
    p: dict = {}
    if activo is not None:
        where.append("k.activo = :activo")
        p["activo"] = activo
    if id_categoria_ayuda:
        where.append("k.id_categoria_ayuda = :cat")
        p["cat"] = id_categoria_ayuda
    if objetivo:
        where.append("k.objetivo = :objetivo")
        p["objetivo"] = objetivo
    if q:
        where.append("(k.nombre ILIKE :q OR k.codigo ILIKE :q)")
        p["q"] = f"%{q}%"
    where_sql = " AND ".join(where)
    page = "" if todos else " LIMIT :limit OFFSET :skip"
    qp = dict(p); 
    if not todos:
        qp["limit"] = limit; qp["skip"] = skip
    kits = _rows(db, f"""
        SELECT k.*, c.nombre AS categoria
        FROM rida.cat_kit k
        LEFT JOIN rida.cat_categoria_ayuda c ON c.id_categoria_ayuda = k.id_categoria_ayuda
        WHERE {where_sql}
        ORDER BY k.fecha_creacion DESC, k.nombre ASC
        {page}
    """, qp)
    total = (_row(db, f"SELECT COUNT(*) AS n FROM rida.cat_kit k WHERE {where_sql}", p) or {}).get("n", 0)
    for k in kits:
        k["detalles"] = _rows(db, """
            SELECT d.*, a.nombre AS articulo, a.unidad_de_medida, a.peso_unitario_kg, a.volumen_unitario_m3
            FROM rida.cat_kit_detalle d
            JOIN rida.cat_articulo a ON a.id_articulo = d.id_articulo
            WHERE d.id_kit = :id AND d.activo = TRUE
            ORDER BY d.id_kit_detalle
        """, {"id": k["id_kit"]})
    return kits, int(total)


def obtener_kit(db: Session, id_kit: int) -> dict:
    kit = _row(db, "SELECT * FROM rida.cat_kit WHERE id_kit=:id", {"id": id_kit})
    if not kit:
        raise HTTPException(status_code=404, detail="Kit no encontrado")
    kit["detalles"] = _rows(db, """
        SELECT d.*, a.nombre AS articulo, a.unidad_de_medida, a.peso_unitario_kg, a.volumen_unitario_m3
        FROM rida.cat_kit_detalle d
        JOIN rida.cat_articulo a ON a.id_articulo = d.id_articulo
        WHERE d.id_kit = :id ORDER BY d.id_kit_detalle
    """, {"id": id_kit})
    return kit


def crear_kit(db: Session, data: dict) -> dict:
    existe = _row(db, "SELECT 1 FROM rida.cat_kit WHERE codigo=:c", {"c": data["codigo"]})
    if existe:
        raise HTTPException(status_code=409, detail=f"Ya existe un kit con codigo {data['codigo']}")
    kit = _row(db, """
        INSERT INTO rida.cat_kit (codigo, nombre, id_categoria_ayuda, objetivo, version, base_normativa, activo)
        VALUES (:codigo, :nombre, :id_categoria_ayuda, :objetivo, :version, :base_normativa, :activo)
        RETURNING *
    """, {"codigo": data["codigo"], "nombre": data["nombre"],
          "id_categoria_ayuda": data.get("id_categoria_ayuda"),
          "objetivo": data.get("objetivo") or "POR_PERSONA",
          "version": data.get("version") or 1,
          "base_normativa": data.get("base_normativa"),
          "activo": data.get("activo") if data.get("activo") is not None else True})
    for d in data.get("detalles") or []:
        db.execute(text("""
            INSERT INTO rida.cat_kit_detalle (id_kit, id_articulo, cantidad_por_persona, unidad, condicion, activo)
            VALUES (:id_kit, :id_articulo, :cantidad_por_persona, :unidad, :condicion, TRUE)
            ON CONFLICT (id_kit, id_articulo, condicion) DO UPDATE SET cantidad_por_persona=EXCLUDED.cantidad_por_persona, unidad=EXCLUDED.unidad, activo=TRUE
        """), {"id_kit": kit["id_kit"], "id_articulo": d["id_articulo"], "cantidad_por_persona": d.get("cantidad_por_persona", 0),
               "unidad": d.get("unidad"), "condicion": d.get("condicion", "TODOS")})
    db.commit()
    return obtener_kit(db, kit["id_kit"])


def actualizar_kit(db: Session, id_kit: int, data: dict) -> dict:
    obtener_kit(db, id_kit)
    campos = {k: v for k, v in data.items() if k in {"nombre","id_categoria_ayuda","objetivo","version","base_normativa","activo"} and v is not None}
    if campos:
        sets = ", ".join([f"{k}=:{k}" for k in campos.keys()])
        campos["id"] = id_kit
        db.execute(text(f"UPDATE rida.cat_kit SET {sets}, fecha_modificacion=NOW() WHERE id_kit=:id"), campos)
    if data.get("detalles") is not None:
        db.execute(text("DELETE FROM rida.cat_kit_detalle WHERE id_kit=:id"), {"id": id_kit})
        for d in data.get("detalles") or []:
            db.execute(text("""
                INSERT INTO rida.cat_kit_detalle (id_kit, id_articulo, cantidad_por_persona, unidad, condicion, activo)
                VALUES (:id_kit, :id_articulo, :cantidad_por_persona, :unidad, :condicion, TRUE)
            """), {"id_kit": id_kit, "id_articulo": d["id_articulo"], "cantidad_por_persona": d.get("cantidad_por_persona", 0),
                   "unidad": d.get("unidad"), "condicion": d.get("condicion", "TODOS")})
    db.commit()
    return obtener_kit(db, id_kit)


def calcular_necesidad_kit_familia(db: Session, id_familia: int, id_kit: int) -> dict:
    kit = obtener_kit(db, id_kit)
    detalle = []
    for d in kit["detalles"]:
        personas = motor_asignacion.calcular_personas_base(db, id_familia, d.get("condicion") or "TODOS")
        cantidad = round(float(d.get("cantidad_por_persona") or 0) * personas, 3)
        detalle.append({
            "id_articulo": d["id_articulo"], "articulo": d.get("articulo"), "condicion": d.get("condicion"),
            "cantidad_por_persona": float(d.get("cantidad_por_persona") or 0), "personas_elegibles": personas,
            "cantidad_sugerida": cantidad, "unidad": d.get("unidad") or d.get("unidad_de_medida"),
        })
    total_personas = motor_asignacion.calcular_personas_base(db, id_familia, "TODOS")
    return {"id_familia": id_familia, "id_kit": id_kit, "kit": kit.get("nombre"), "objetivo": kit.get("objetivo"),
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
                 brecha, asignado, faltante, id_almacen, nivel_origen, estado_linea, motivo_faltante)
            VALUES (:id_plan, :id_necesidad, :id_familia, :id_edan_localidad, :localidad, :id_articulo, :id_kit,
                 :prioridad, :score, :personas, :requerido, :atendido, :brecha, :asignado, :faltante,
                 :id_almacen, :nivel, :estado, :motivo)
        """), {"id_plan": id_plan, "id_necesidad": l.get("id_necesidad"), "id_familia": l.get("id_familia"),
               "id_edan_localidad": l.get("id_edan_localidad"), "localidad": l.get("localidad"),
               "id_articulo": l.get("id_articulo"), "id_kit": l.get("id_kit"),
               "prioridad": l.get("prioridad_necesidad"), "score": l.get("score_vulnerabilidad"),
               "personas": l.get("personas_base"), "requerido": l.get("requerido"),
               "atendido": l.get("atendido_previo"), "brecha": l.get("brecha"),
               "asignado": l.get("asignado"), "faltante": l.get("faltante"),
               "id_almacen": l.get("id_almacen"), "nivel": l.get("nivel_origen", "SIN_COBERTURA"),
               "estado": l.get("estado_linea", "PENDIENTE"), "motivo": l.get("motivo_faltante")})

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
    """Planes del expediente: más recientes primero. Filtros opcionales."""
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
