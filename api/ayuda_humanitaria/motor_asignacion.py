"""Motor de asignacion por necesidades familiares (Ley 602 / DS 2342).

Fuente unica: rida.necesidad (empadronamiento por familia).
- Prioridad: necesidad.prioridad ASC (1 alta primero).
- Vulnerabilidad (desempate): score desde integrantes empadronados.
- Sin reserva: usa stock disponible real (almacen_stock) al momento del calculo.
- Multinivel: MUNICIPAL -> DEPARTAMENTAL -> NACIONAL -> OTRA_INSTANCIA.
- Trazabilidad: plan_asignacion + detalle; faltantes generan solicitud_apoyo.

No mueve stock. El stock solo baja al despachar (PECOSA/almacenes).
"""

from __future__ import annotations

from typing import Any

from sqlalchemy import text
from sqlalchemy.orm import Session

CONDICIONES = {"TODOS", "GESTANTE", "LACTANTE", "NNA_0_5", "NNA_6_12", "ADULTO_MAYOR", "DISCAPACIDAD", "SEXO_F", "SEXO_M"}


def _rows(db: Session, sql: str, params: dict | None = None) -> list[dict]:
    return [dict(r._mapping) for r in db.execute(text(sql), params or {}).fetchall()]


def _row(db: Session, sql: str, params: dict | None = None) -> dict | None:
    r = db.execute(text(sql), params or {}).fetchone()
    return dict(r._mapping) if r else None


def calcular_personas_base(db: Session, id_familia: int, condicion: str = "TODOS") -> int:
    """Cuenta integrantes elegibles de la familia segun condicion (empadronamiento)."""
    c = (condicion or "TODOS").upper()
    if c not in CONDICIONES:
        c = "TODOS"
    base = """
        SELECT COUNT(*)::int AS n
        FROM rida.integrante i
        WHERE i.id_familia = :id_familia
    """
    filtros = {
        "TODOS": "",
        "GESTANTE": " AND i.gestante_semanas IS NOT NULL AND i.gestante_semanas > 0",
        "LACTANTE": " AND i.lactante_meses IS NOT NULL AND i.lactante_meses > 0",
        "NNA_0_5": " AND i.fecha_nacimiento IS NOT NULL AND age(current_date, i.fecha_nacimiento) < interval '6 years'",
        "NNA_6_12": " AND i.fecha_nacimiento IS NOT NULL AND age(current_date, i.fecha_nacimiento) >= interval '6 years' AND age(current_date, i.fecha_nacimiento) < interval '13 years'",
        "ADULTO_MAYOR": " AND i.fecha_nacimiento IS NOT NULL AND age(current_date, i.fecha_nacimiento) >= interval '60 years'",
        "DISCAPACIDAD": " AND i.id_discapacidad IS NOT NULL",
        "SEXO_F": " AND i.sexo = 'F'",
        "SEXO_M": " AND i.sexo = 'M'",
    }
    row = _row(db, base + filtros[c], {"id_familia": id_familia})
    return int((row or {}).get("n") or 0)


def score_vulnerabilidad_familia(db: Session, id_familia: int) -> tuple[int, dict]:
    """Score ponderado por vulnerabilidad (Ley 602 art.5.7) desde empadronamiento."""
    pesos = {r["clave"]: int(r["peso"]) for r in _rows(db, "SELECT clave, peso FROM rida.parametro_prioridad WHERE activo = TRUE")}
    def p(k):
        return int(pesos.get(k, 0))

    row = _row(db, """
        SELECT
          COUNT(*) FILTER (WHERE i.gestante_semanas IS NOT NULL AND i.gestante_semanas > 0) AS gestantes,
          COUNT(*) FILTER (WHERE i.lactante_meses IS NOT NULL AND i.lactante_meses > 0) AS lactantes,
          COUNT(*) FILTER (WHERE i.id_discapacidad IS NOT NULL) AS discapacidad,
          COUNT(*) FILTER (WHERE i.id_enfermedad IS NOT NULL) AS enfermedad,
          COUNT(*) FILTER (WHERE i.fecha_nacimiento IS NOT NULL AND age(current_date, i.fecha_nacimiento) < interval '6 years') AS nna_0_5,
          COUNT(*) FILTER (WHERE i.fecha_nacimiento IS NOT NULL AND age(current_date, i.fecha_nacimiento) >= interval '6 years' AND age(current_date, i.fecha_nacimiento) < interval '18 years') AS nna_6_17,
          COUNT(*) FILTER (WHERE i.fecha_nacimiento IS NOT NULL AND age(current_date, i.fecha_nacimiento) >= interval '60 years') AS adultos_mayores,
          COUNT(*) FILTER (WHERE i.es_jefe = TRUE AND i.sexo = 'F') AS jefas
        FROM rida.integrante i
        WHERE i.id_familia = :id_familia
    """, {"id_familia": id_familia}) or {}

    detalle = {
        "gestantes": int(row.get("gestantes") or 0),
        "lactantes": int(row.get("lactantes") or 0),
        "discapacidad": int(row.get("discapacidad") or 0),
        "enfermedad_cronica": int(row.get("enfermedad") or 0),
        "nna_0_5": int(row.get("nna_0_5") or 0),
        "nna_6_17": int(row.get("nna_6_17") or 0),
        "adultos_mayores": int(row.get("adultos_mayores") or 0),
        "jefas_hogar": int(row.get("jefas") or 0),
    }
    score = (detalle["gestantes"] * p("GESTANTE")
             + detalle["nna_0_5"] * p("NNA_0_5")
             + detalle["adultos_mayores"] * p("ADULTO_MAYOR")
             + detalle["discapacidad"] * p("DISCAPACIDAD")
             + detalle["lactantes"] * p("LACTANTE")
             + detalle["nna_6_17"] * p("NNA_6_17")
             + detalle["enfermedad_cronica"] * p("ENFERMEDAD_CRONICA")
             + detalle["jefas_hogar"] * p("JEFE_HOGAR_FEM"))
    return score, detalle


def _necesidades_pendientes(db: Session, id_evento_rida: int, filtros: dict) -> list[dict]:
    where = ["fr.id_evento_rida = :id_evento", "COALESCE(n.estado, FALSE) = FALSE"]
    p: dict[str, Any] = {"id_evento": id_evento_rida}
    if filtros.get("id_municipio"):
        where.append("e.id_municipio = :id_municipio")
        p["id_municipio"] = filtros["id_municipio"]
    if filtros.get("id_edan_localidad"):
        where.append("f.id_edan_localidad = :id_edan_localidad")
        p["id_edan_localidad"] = filtros["id_edan_localidad"]
    if filtros.get("prioridad_max"):
        where.append("n.prioridad <= :prioridad_max")
        p["prioridad_max"] = int(filtros["prioridad_max"])
    if filtros.get("id_categoria_ayuda"):
        where.append("n.id_categoria = :id_categoria_ayuda")
        p["id_categoria_ayuda"] = filtros["id_categoria_ayuda"]
    sql = f"""
        SELECT n.id_necesidad, n.id_familia, n.id_articulo, n.cantidad, n.prioridad,
               n.id_kit, n.personas_base, n.unidad_de_medida,
               a.nombre AS articulo, a.unidad_de_medida, a.peso_unitario_kg, a.volumen_unitario_m3,
               a.id_categoria_ayuda,
               f.id_edan_localidad,
               el.localidad AS nombre_localidad,
               e.id_municipio, mun.nombre AS municipio,
               e.id_departamento, dep.nombre AS departamento
        FROM rida.necesidad n
        JOIN rida.familia f ON f.id_familia = n.id_familia
        LEFT JOIN edan.edan_localidades el ON el.id_edan_localidad = f.id_edan_localidad
        JOIN rida.formulario_rida fr ON fr.id_formulario = f.id_formulario
        JOIN rida.evento_rida ev ON ev.id_evento_rida = fr.id_evento_rida
        JOIN edan.edan e ON e.id_edan = ev.id_edan
        LEFT JOIN shared.municipio mun ON mun.id = e.id_municipio
        LEFT JOIN shared.departamento dep ON dep.id = e.id_departamento
        LEFT JOIN rida.cat_articulo a ON a.id_articulo = n.id_articulo
        WHERE {' AND '.join(where)}
        ORDER BY n.prioridad ASC NULLS LAST, n.fecha_requerida ASC NULLS LAST, n.id_necesidad ASC
    """
    return _rows(db, sql, p)


def _atendido_previo(db: Session, id_evento_rida: int) -> dict[tuple[int, int], float]:
    """Cantidad ya despachada/entregada por (id_familia, id_articulo) para el evento."""
    rows = _rows(db, """
        SELECT eb.id_familia, eb.id_articulo, COALESCE(SUM(eb.cantidad),0) AS atendido
        FROM rida.entrega_beneficiario eb
        JOIN rida.entrega e ON e.id_entrega = eb.id_entrega
        JOIN rida.solicitud s ON s.id_solicitud = e.id_solicitud
        WHERE s.id_evento_rida = :id_evento
          AND COALESCE(e.estado_despacho, e.estado) IN ('DESPACHADA','ENTREGADA','CERRADA')
        GROUP BY eb.id_familia, eb.id_articulo
    """, {"id_evento": id_evento_rida})
    return {(int(r["id_familia"]), int(r["id_articulo"])): float(r["atendido"] or 0) for r in rows}


def _stock_disponible_por_nivel(db: Session, id_evento_rida: int) -> list[dict]:
    """Stock disponible agrupado por almacen/articulo con nivel territorial relativo al evento."""
    ev = _row(db, """
        SELECT e.id_departamento, e.id_municipio
        FROM rida.evento_rida ev
        JOIN edan.edan e ON e.id_edan = ev.id_edan
        WHERE ev.id_evento_rida = :id
    """, {"id": id_evento_rida}) or {}
    id_dep = ev.get("id_departamento")
    id_mun = ev.get("id_municipio")
    rows = _rows(db, """
        SELECT s.id_almacen, a.nombre AS almacen, a.id_departamento, a.id_municipio,
               s.id_articulo, ca.nombre AS articulo, ca.unidad_de_medida,
               COALESCE(ca.peso_unitario_kg,0) AS peso_unitario_kg,
               COALESCE(ca.volumen_unitario_m3,0) AS volumen_unitario_m3,
               COALESCE(SUM(s.cantidad_disponible),0) AS disponible
        FROM rida.almacen_stock s
        JOIN rida.almacen a ON a.id_almacen = s.id_almacen AND a.estado = 'ACTIVO'
        JOIN rida.cat_articulo ca ON ca.id_articulo = s.id_articulo
        GROUP BY s.id_almacen, a.nombre, a.id_departamento, a.id_municipio,
                 s.id_articulo, ca.nombre, ca.unidad_de_medida, ca.peso_unitario_kg, ca.volumen_unitario_m3
        HAVING COALESCE(SUM(s.cantidad_disponible),0) > 0
        ORDER BY a.nombre, ca.nombre
    """)
    for r in rows:
        if id_mun and r.get("id_municipio") == id_mun:
            r["nivel_origen"] = "MUNICIPAL"
            r["nivel_rank"] = 1
        elif id_dep and r.get("id_departamento") == id_dep:
            r["nivel_origen"] = "DEPARTAMENTAL"
            r["nivel_rank"] = 2
        else:
            r["nivel_origen"] = "NACIONAL"
            r["nivel_rank"] = 3
        r["disponible"] = float(r["disponible"] or 0)
    rows.sort(key=lambda x: (x["nivel_rank"], x["id_almacen"], x["id_articulo"]))
    return rows


def ejecutar_asignacion(db: Session, *, id_solicitud: int, id_evento_rida: int, filtros: dict) -> dict:
    """Calcula asignacion por necesidad/prioridad/vulnerabilidad contra stock disponible (sin reserva)."""
    necesidades = _necesidades_pendientes(db, id_evento_rida, filtros)
    atendido = _atendido_previo(db, id_evento_rida)
    stock_rows = _stock_disponible_por_nivel(db, id_evento_rida)

    # stock indexado por articulo -> lista de fuentes (mutable disponible)
    stock_por_articulo: dict[int, list[dict]] = {}
    for s in stock_rows:
        stock_por_articulo.setdefault(int(s["id_articulo"]), []).append(dict(s))

    # score por familia (cache)
    score_cache: dict[int, tuple[int, dict]] = {}
    lineas: list[dict] = []

    for n in necesidades:
        fam = int(n["id_familia"])
        if fam not in score_cache:
            score_cache[fam] = score_vulnerabilidad_familia(db, fam)
        score, _detalle_v = score_cache[fam]

        id_art = n.get("id_articulo")
        requerido = float(n.get("cantidad") or 0)
        prev = atendido.get((fam, int(id_art)), 0.0) if id_art else 0.0
        brecha = max(requerido - prev, 0.0)
        personas_base = n.get("personas_base")
        if personas_base is None:
            personas_base = calcular_personas_base(db, fam, "TODOS")

        base_linea = {
            "id_necesidad": n["id_necesidad"],
            "id_familia": fam,
            "id_edan_localidad": n.get("id_edan_localidad"),
            "localidad": n.get("nombre_localidad"),
            "municipio": n.get("municipio"),
            "departamento": n.get("departamento"),
            "id_articulo": id_art,
            "articulo": n.get("articulo"),
            "unidad": n.get("unidad_de_medida") or n.get("unidad_medida"),
            "id_kit": n.get("id_kit"),
            "prioridad_necesidad": int(n.get("prioridad") or 3),
            "score_vulnerabilidad": score,
            "personas_base": personas_base,
            "requerido": requerido,
            "atendido_previo": prev,
            "brecha": brecha,
            "peso_unitario_kg": float(n.get("peso_unitario_kg") or 0),
            "volumen_unitario_m3": float(n.get("volumen_unitario_m3") or 0),
        }

        if not id_art or brecha <= 0:
            lineas.append({**base_linea, "asignado": 0.0, "faltante": 0.0, "id_almacen": None, "almacen": None,
                           "nivel_origen": "SIN_COBERTURA", "estado_linea": "ASIGNADA" if brecha <= 0 else "FALTANTE",
                           "motivo_faltante": None if brecha <= 0 else "SIN_ARTICULO"})
            continue

        restante = brecha
        fuentes = stock_por_articulo.get(int(id_art), [])
        asigno_algo = False
        for fuente in fuentes:
            disp = float(fuente.get("disponible") or 0)
            if disp <= 0 or restante <= 0:
                continue
            toma = min(restante, disp)
            fuente["disponible"] = disp - toma
            restante -= toma
            asigno_algo = True
            lineas.append({**base_linea, "asignado": toma, "faltante": 0.0,
                           "id_almacen": fuente["id_almacen"], "almacen": fuente.get("almacen"),
                           "nivel_origen": fuente["nivel_origen"], "estado_linea": "ASIGNADA",
                           "motivo_faltante": None, "brecha": brecha})
        if restante > 0:
            nivel = "SIN_COBERTURA"
            motivo = "SIN_STOCK_EN_NIVELES_DISPONIBLES"
            # nivel sugerido de escalamiento
            niveles_vistos = {f["nivel_origen"] for f in fuentes}
            if "MUNICIPAL" not in niveles_vistos:
                nivel, motivo = "MUNICIPAL", "SIN_STOCK_MUNICIPAL_ESCALAR_A_DEPARTAMENTAL"
            elif "DEPARTAMENTAL" not in niveles_vistos:
                nivel, motivo = "DEPARTAMENTAL", "SIN_STOCK_DEPARTAMENTAL_ESCALAR_A_NACIONAL"
            else:
                nivel, motivo = "NACIONAL", "SIN_STOCK_NACIONAL_ESCALAR_A_OTRA_INSTANCIA"
            lineas.append({**base_linea, "asignado": 0.0 if not asigno_algo else 0.0, "faltante": restante,
                           "id_almacen": None, "almacen": None, "nivel_origen": nivel,
                           "estado_linea": "PARCIAL" if asigno_algo else "FALTANTE",
                           "motivo_faltante": motivo, "brecha": brecha})

    # ordenar salida por prioridad, vulnerabilidad desc, localidad, familia
    lineas.sort(key=lambda x: (int(x.get("prioridad_necesidad") or 3), -int(x.get("score_vulnerabilidad") or 0),
                               str(x.get("localidad") or ""), int(x.get("id_familia") or 0), int(x.get("id_necesidad") or 0)))

    # consolidado por articulo+almacen+nivel
    cons: dict[tuple, dict] = {}
    for l in lineas:
        key = (l.get("id_articulo"), l.get("id_almacen"), l.get("nivel_origen"), l.get("estado_linea"))
        c = cons.setdefault(key, {"id_articulo": l.get("id_articulo"), "articulo": l.get("articulo"), "unidad": l.get("unidad"),
                                  "id_almacen": l.get("id_almacen"), "almacen": l.get("almacen"), "nivel_origen": l.get("nivel_origen"),
                                  "estado_linea": l.get("estado_linea"), "requerido": 0.0, "asignado": 0.0, "faltante": 0.0,
                                  "familias": set(), "localidades": set(), "peso_kg": 0.0, "volumen_m3": 0.0})
        c["requerido"] += float(l.get("requerido") or 0)
        c["asignado"] += float(l.get("asignado") or 0)
        c["faltante"] += float(l.get("faltante") or 0)
        c["familias"].add(l.get("id_familia"))
        if l.get("localidad"):
            c["localidades"].add(l.get("localidad"))
        c["peso_kg"] += float(l.get("asignado") or 0) * float(l.get("peso_unitario_kg") or 0)
        c["volumen_m3"] += float(l.get("asignado") or 0) * float(l.get("volumen_unitario_m3") or 0)
    consolidado = []
    for c in cons.values():
        c["familias"] = len([x for x in c["familias"] if x is not None])
        c["localidades"] = sorted(list(c["localidades"]))
        c["peso_kg"] = round(c["peso_kg"], 3)
        c["volumen_m3"] = round(c["volumen_m3"], 6)
        consolidado.append(c)
    consolidado.sort(key=lambda x: (str(x.get("nivel_origen") or ""), str(x.get("almacen") or ""), str(x.get("articulo") or "")))

    # consolidado por localidad (para entregas por localidad)
    loc: dict[tuple, dict] = {}
    for l in lineas:
        key = (l.get("id_edan_localidad"), l.get("localidad"))
        c = loc.setdefault(key, {"id_edan_localidad": l.get("id_edan_localidad"), "localidad": l.get("localidad"),
                                 "familias": set(), "personas_base": 0, "requerido": 0.0, "asignado": 0.0, "faltante": 0.0,
                                 "peso_kg": 0.0, "volumen_m3": 0.0, "prioridad_maxima": 3})
        c["familias"].add(l.get("id_familia"))
        c["personas_base"] += int(l.get("personas_base") or 0) if l.get("id_familia") not in c.get("_fam_seen", set()) else 0
        c.setdefault("_fam_seen", set()).add(l.get("id_familia"))
        c["requerido"] += float(l.get("requerido") or 0)
        c["asignado"] += float(l.get("asignado") or 0)
        c["faltante"] += float(l.get("faltante") or 0)
        c["peso_kg"] += float(l.get("asignado") or 0) * float(l.get("peso_unitario_kg") or 0)
        c["volumen_m3"] += float(l.get("asignado") or 0) * float(l.get("volumen_unitario_m3") or 0)
        c["prioridad_maxima"] = min(int(c["prioridad_maxima"]), int(l.get("prioridad_necesidad") or 3))
    por_localidad = []
    for c in loc.values():
        c["familias"] = len([x for x in c["familias"] if x is not None])
        c.pop("_fam_seen", None)
        c["peso_kg"] = round(c["peso_kg"], 3)
        c["volumen_m3"] = round(c["volumen_m3"], 6)
        por_localidad.append(c)
    por_localidad.sort(key=lambda x: (int(x.get("prioridad_maxima") or 3), -(x.get("faltante") or 0), str(x.get("localidad") or "")))

    # faltantes -> solicitudes de apoyo
    falt = [l for l in lineas if float(l.get("faltante") or 0) > 0]
    apoyo: dict[tuple, dict] = {}
    for l in falt:
        # destino sugerido: un nivel arriba del origen faltante
        destino = {"MUNICIPAL": "DEPARTAMENTAL", "DEPARTAMENTAL": "NACIONAL", "NACIONAL": "OTRA_INSTANCIA", "SIN_COBERTURA": "DEPARTAMENTAL"}.get(l.get("nivel_origen"), "NACIONAL")
        key = (destino, l.get("id_articulo"))
        a = apoyo.setdefault(key, {"nivel_origen": l.get("nivel_origen"), "nivel_destino": destino, "id_articulo": l.get("id_articulo"),
                                   "articulo": l.get("articulo"), "unidad": l.get("unidad"), "cantidad_faltante": 0.0,
                                   "prioridad_maxima": 3, "familias": set(), "localidades": set()})
        a["cantidad_faltante"] += float(l.get("faltante") or 0)
        a["prioridad_maxima"] = min(int(a["prioridad_maxima"]), int(l.get("prioridad_necesidad") or 3))
        a["familias"].add(l.get("id_familia"))
        if l.get("localidad"):
            a["localidades"].add(l.get("localidad"))
    solicitudes_apoyo = []
    for a in apoyo.values():
        a["familias_afectadas"] = len([x for x in a["familias"] if x is not None])
        a["localidades"] = sorted(list(a["localidades"]))
        a.pop("familias", None)
        solicitudes_apoyo.append(a)
    solicitudes_apoyo.sort(key=lambda x: (int(x.get("prioridad_maxima") or 3), -(x.get("cantidad_faltante") or 0)))

    total_requerido = round(sum(float(l.get("requerido") or 0) for l in lineas), 3)
    total_asignado = round(sum(float(l.get("asignado") or 0) for l in lineas), 3)
    total_faltante = round(sum(float(l.get("faltante") or 0) for l in lineas), 3)
    familias = len({l.get("id_familia") for l in lineas})
    peso_total = round(sum(float(l.get("asignado") or 0) * float(l.get("peso_unitario_kg") or 0) for l in lineas), 3)
    volumen_total = round(sum(float(l.get("asignado") or 0) * float(l.get("volumen_unitario_m3") or 0) for l in lineas), 6)

    return {
        "id_solicitud": id_solicitud,
        "id_evento_rida": id_evento_rida,
        "parametros": {
            "prioridad": "1_alta_primero",
            "vulnerabilidad": "desempate_por_score_empadronamiento (Ley 602 art.5.7)",
            "stock": "disponible_real_sin_reserva (descuenta solo en despacho)",
            "escalamiento": "MUNICIPAL->DEPARTAMENTAL->NACIONAL->OTRA_INSTANCIA",
            "fuente": "rida.necesidad (empadronamiento por familia)",
        },
        "totales": {
            "lineas": len(lineas),
            "familias": familias,
            "requerido": total_requerido,
            "asignado": total_asignado,
            "faltante": total_faltante,
            "cobertura_pct": round((total_asignado / total_requerido * 100) if total_requerido > 0 else 100, 2),
            "peso_total_kg": peso_total,
            "volumen_total_m3": volumen_total,
        },
        "consolidado": consolidado,
        "por_localidad": por_localidad,
        "solicitudes_apoyo": solicitudes_apoyo,
        "detalle": lineas,
    }
