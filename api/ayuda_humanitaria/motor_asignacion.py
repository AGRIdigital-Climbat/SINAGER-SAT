"""Motor UNICO v2.85: kit x empadronamiento + asignacion contra stock.

Un solo modulo, dos etapas:

  Etapa 1 - calcular_necesidades_desde_kits
      Resuelve el kit aplicable por familia (MUNICIPAL -> ZONA ->
      DEPARTAMENTAL -> NACIONAL) y expande el BOM contra el empadronamiento:
        POR_FAMILIA: cantidad_base * 1
        POR_PERSONA: cantidad_base * COUNT(integrante WHERE condicion)
      Redondea hacia arriba (ceil). No toca stock.

  Etapa 1b - persistir_necesidades_kit
      Escribe en rida.necesidad con fuente='motor', id_kit, personas_base.
      No pisa filas fuente='manual' salvo forzar=True. Idempotente por
      (id_familia, id_articulo, id_kit).

  Etapa 2 - ejecutar_asignacion
      Toma rida.necesidad (manual + motor) pendientes y las asigna contra
      almacen_stock REAL, SIN reserva. Prioriza necesidad.prioridad ASC
      (1 alta) y usa score_vulnerabilidad DESC como desempate. Escala por
      nivel (MUNICIPAL -> DEPARTAMENTAL -> NACIONAL) y genera faltantes
      hacia OTRA_INSTANCIA. No mueve stock: el descuento ocurre solo al
      despachar PECOSA (movimiento SALIDA / trigger fn_almacen_stock_update).

Salida (ambas etapas) reorganizada por RIDA -> por_localidad -> {articulo,
perfil_vulnerable, prioridad}. La lista de "perfiles_vulnerables" siempre
incluye los 7 estandares (Ley 602 art.5.7) para UI; los items con familias
o personas = 0 vienen con resaltar=false para que el operador no tenga que
filtrar.

Base legal: Ley 602 art.5 (vulnerables), DS 2342 art.19/32.h/61/63/67.
"""

from __future__ import annotations

import math
from typing import Any

from sqlalchemy import text
from sqlalchemy.orm import Session

PERFILES_VULNERABLES = (
    "GESTANTE", "LACTANTE", "NNA_0_5", "NNA_6_17",
    "ADULTO_MAYOR", "DISCAPACIDAD", "ENFERMEDAD_CRONICA", "JEFE_HOGAR_FEM",
)
CONDICIONES_KIT = {
    "TODOS", "GESTANTE", "LACTANTE", "NNA_0_5", "NNA_6_12",
    "ADULTO_MAYOR", "DISCAPACIDAD", "SEXO_F", "SEXO_M",
}
NIVELES_ORDEN = ("MUNICIPAL", "DEPARTAMENTAL", "NACIONAL")


# ============================================================================
# Helpers SQL (lecturas base)
# ============================================================================

def _rows(db: Session, sql: str, params: dict | None = None) -> list[dict]:
    return [dict(r._mapping) for r in db.execute(text(sql), params or {}).fetchall()]


def _row(db: Session, sql: str, params: dict | None = None) -> dict | None:
    r = db.execute(text(sql), params or {}).fetchone()
    return dict(r._mapping) if r else None


def _ceil(valor) -> int:
    return int(math.ceil(float(valor)))


# ============================================================================
# Empadronamiento: familias, integrantes, condiciones
# ============================================================================

SQL_FAMILIAS_EVENTO = """
    SELECT f.id_familia,
           f.id_edan_localidad,
           el.localidad,
           e.id_municipio,
           e.id_departamento
    FROM rida.familia f
    LEFT JOIN edan.edan_localidades el ON el.id_edan_localidad = f.id_edan_localidad
    JOIN rida.formulario_rida fr ON fr.id_formulario = f.id_formulario
    JOIN rida.evento_rida ev ON ev.id_evento_rida = fr.id_evento_rida
    JOIN edan.edan e ON e.id_edan = ev.id_edan
    WHERE fr.id_evento_rida = :id_evento
"""


def contar_por_condicion(db: Session, id_familia: int) -> dict[str, int]:
    """Cuenta integrantes de la familia agrupados por condicion vulnerable.
    Se apoya en los campos tipados del empadronamiento (rida.integrante)."""
    row = _row(db, """
        SELECT
          COUNT(*)::int AS total,
          COUNT(*) FILTER (WHERE i.sexo='F' AND i.gestante_semanas IS NOT NULL
                                  AND i.gestante_semanas > 0)::int AS gestantes,
          COUNT(*) FILTER (WHERE i.lactante_meses IS NOT NULL
                                  AND i.lactante_meses > 0)::int AS lactantes,
          COUNT(*) FILTER (WHERE i.fecha_nacimiento IS NOT NULL
                                  AND age(current_date, i.fecha_nacimiento)
                                      < interval '6 years')::int AS nna_0_5,
          COUNT(*) FILTER (WHERE i.fecha_nacimiento IS NOT NULL
                                  AND age(current_date, i.fecha_nacimiento)
                                      >= interval '6 years'
                                  AND age(current_date, i.fecha_nacimiento)
                                      < interval '18 years')::int AS nna_6_17,
          COUNT(*) FILTER (WHERE i.fecha_nacimiento IS NOT NULL
                                  AND age(current_date, i.fecha_nacimiento)
                                      >= interval '60 years')::int AS adultos_mayores,
          COUNT(*) FILTER (WHERE i.id_discapacidad IS NOT NULL)::int AS discapacidad,
          COUNT(*) FILTER (WHERE i.id_enfermedad IS NOT NULL)::int AS enfermedad,
          COUNT(*) FILTER (WHERE i.es_jefe = TRUE AND i.sexo='F')::int AS jefas
        FROM rida.integrante i WHERE i.id_familia = :id
    """, {"id": id_familia}) or {}
    return {
        "TODOS": int(row.get("total") or 0),
        "GESTANTE": int(row.get("gestantes") or 0),
        "LACTANTE": int(row.get("lactantes") or 0),
        "NNA_0_5": int(row.get("nna_0_5") or 0),
        "NNA_6_12": int(row.get("nna_6_17") or 0),
        "ADULTO_MAYOR": int(row.get("adultos_mayores") or 0),
        "DISCAPACIDAD": int(row.get("discapacidad") or 0),
        "SEXO_F": None,
        "SEXO_M": None,
        "NNA_6_17": int(row.get("nna_6_17") or 0),
        "ENFERMEDAD_CRONICA": int(row.get("enfermedad") or 0),
        "JEFE_HOGAR_FEM": int(row.get("jefas") or 0),
    }


def calcular_personas_base(db: Session, id_familia: int, condicion: str = "TODOS") -> int:
    """Cuantos integrantes de la familia cumplen la condicion del kit."""
    conteos = contar_por_condicion(db, id_familia)
    return int(conteos.get(condicion) or 0)


def score_vulnerabilidad_familia(db: Session, id_familia: int) -> tuple[int, list[str]]:
    """Score ponderado por pesos configurables (Ley 602 art.5.7). Devuelve
    (score, [perfiles_vulnerables_detectados])."""
    pesos = {r["clave"]: int(r["peso"])
             for r in _rows(db, "SELECT clave, peso FROM rida.parametro_prioridad "
                                "WHERE activo = TRUE")}
    def p(k):
        return int(pesos.get(k, 0))
    conteos = contar_por_condicion(db, id_familia)
    score = (
        conteos["GESTANTE"] * p("GESTANTE")
        + conteos["NNA_0_5"] * p("NNA_0_5")
        + conteos["ADULTO_MAYOR"] * p("ADULTO_MAYOR")
        + conteos["DISCAPACIDAD"] * p("DISCAPACIDAD")
        + conteos["LACTANTE"] * p("LACTANTE")
        + conteos["NNA_6_17"] * p("NNA_6_17")
        + conteos["ENFERMEDAD_CRONICA"] * p("ENFERMEDAD_CRONICA")
        + conteos["JEFE_HOGAR_FEM"] * p("JEFE_HOGAR_FEM")
    )
    presentes = [k for k in PERFILES_VULNERABLES if conteos.get(k, 0) > 0]
    return score, presentes


# ============================================================================
# Etapa 1: calculo de necesidades desde kit x empadronamiento
# ============================================================================

SQL_KIT_APLICABLE = """
    WITH familia_ctx AS (
        SELECT f.id_familia, e.id_municipio, e.id_departamento
        FROM rida.familia f
        JOIN rida.formulario_rida fr ON fr.id_formulario = f.id_formulario
        JOIN rida.evento_rida ev ON ev.id_evento_rida = fr.id_evento_rida
        JOIN edan.edan e ON e.id_edan = ev.id_edan
        WHERE f.id_familia = :fam
    ),
    zonas AS (
        SELECT zm.id_zona
        FROM familia_ctx fc
        JOIN rida.cat_zona_municipio zm ON zm.id_municipio = fc.id_municipio
    )
    SELECT k.id_kit, k.codigo, k.nombre, k.version, k.objetivo, k.alcance,
           k.id_municipio, k.id_departamento, k.id_zona,
           k.id_categoria_ayuda, k.id_tipo_evento,
           (CASE
              WHEN k.alcance='MUNICIPAL' AND k.id_municipio = fc.id_municipio THEN 1
              WHEN k.alcance='ZONA' AND z.id_zona IN (SELECT id_zona FROM zonas) THEN 2
              WHEN k.alcance='DEPARTAMENTAL' AND k.id_departamento = fc.id_departamento THEN 3
              WHEN k.alcance='NACIONAL' THEN 4
            END) AS prioridad,
           COALESCE(k.prioridad_resolucion, 100) AS pr
    FROM familia_ctx fc
    JOIN rida.cat_kit k ON k.activo = TRUE
      AND ((k.alcance='MUNICIPAL' AND k.id_municipio = fc.id_municipio)
        OR (k.alcance='ZONA' AND k.id_zona IN (SELECT id_zona FROM zonas))
        OR (k.alcance='DEPARTAMENTAL' AND k.id_departamento = fc.id_departamento)
        OR (k.alcance='NACIONAL'))
    LEFT JOIN zonas z ON z.id_zona = k.id_zona
    WHERE (CASE WHEN k.id_categoria_ayuda IS NOT NULL THEN TRUE ELSE TRUE END)
      AND (:cat IS NULL OR k.id_categoria_ayuda = :cat)
    ORDER BY prioridad, pr, k.fecha_creacion DESC
    LIMIT 1
"""

SQL_KIT_CON_DETALLE = """
    SELECT k.id_kit, k.codigo, k.nombre, k.version, k.objetivo, k.alcance,
           d.id_kit_detalle, d.id_articulo, d.cantidad_base, d.unidad_base,
           d.condicion, a.nombre AS articulo, a.unidad_de_medida,
           a.peso_unitario_kg, a.volumen_unitario_m3, a.id_categoria_ayuda
    FROM rida.cat_kit k
    JOIN rida.cat_kit_detalle d ON d.id_kit = k.id_kit AND d.activo = TRUE
    JOIN rida.cat_articulo a ON a.id_articulo = d.id_articulo
    WHERE k.id_kit = :id
    ORDER BY d.id_kit_detalle
"""


def resolver_kit_aplicable(db: Session, id_familia: int,
                           id_categoria_ayuda: int | None = None) -> dict | None:
    """Devuelve el kit aplicable a la familia segun su municipio/zona/depto,
    o None si no hay ninguno configurado. Respeta id_categoria_ayuda opcional."""
    return _row(db, SQL_KIT_APLICABLE, {"fam": id_familia, "cat": id_categoria_ayuda})


def calcular_necesidades_desde_kits(db: Session, *, id_evento_rida: int,
                                    id_municipio: int | None = None,
                                    id_departamento: int | None = None,
                                    id_edan_localidad: int | None = None,
                                    id_categoria_ayuda: int | None = None,
                                    id_kit_forzado: int | None = None,
                                    resolucion_kit: str = "AUTOMATICA",
                                    prioridad_por_defecto: int = 2,
                                    prioridad_por_perfil: dict[str, int] | None = None,
                                    con_desglose_personas: bool = False) -> dict:
    """Etapa 1. NO persiste. Devuelve el requerimiento calculado por RIDA y
    disgregado por localidad (perfil vulnerable, prioridad, articulo).

    resolucion_kit:
        AUTOMATICA  -> por cada familia se resuelve el kit aplicable.
        EXPLICITO   -> se usa id_kit_forzado para todas las familias del scope.

    prioridad_por_perfil (opcional, v2.85.1): mapa {perfil -> prioridad 1..3}.
    Si una familia tiene un perfil vulnerable listado, la prioridad de sus
    lineas pasa a ser MIN(prioridad_por_defecto, min(perfiles_presentes)).
    La priorizacion por perfil NUNCA sube una prioridad por encima del default.
    """
    filtros: dict = {"id_evento": id_evento_rida}
    where_extra = ""
    if id_municipio:
        where_extra += " AND e.id_municipio = :id_municipio"
        filtros["id_municipio"] = int(id_municipio)
    if id_departamento:
        where_extra += " AND e.id_departamento = :id_departamento"
        filtros["id_departamento"] = int(id_departamento)
    if id_edan_localidad:
        where_extra += " AND f.id_edan_localidad = :id_edan_localidad"
        filtros["id_edan_localidad"] = int(id_edan_localidad)
    familias = _rows(db, SQL_FAMILIAS_EVENTO + where_extra, filtros)

    rida = _row(db, """
        SELECT ev.id_evento_rida, ev.codigo, ev.fecha_habilitacion,
               e.id_municipio, mun.nombre AS municipio,
               e.id_departamento, dep.nombre AS departamento,
               te.nombre AS tipo_evento
        FROM rida.evento_rida ev
        JOIN edan.edan e ON e.id_edan = ev.id_edan
        LEFT JOIN shared.municipio mun ON mun.id = e.id_municipio
        LEFT JOIN shared.departamento dep ON dep.id = e.id_departamento
        LEFT JOIN edan.tipo_evento te ON te.id_tipo_evento = e.id_tipo_evento
        WHERE ev.id_evento_rida = :id
    """, {"id": id_evento_rida})

    cache_kits: dict[int, list] = {}
    lineas: list[dict] = []
    alertas: list[dict] = []
    familias_sin_kit: list[int] = []
    familias_sin_integrantes: list[int] = []
    localidades: dict[int, dict] = {}

    for fam in familias:
        id_fam = int(fam["id_familia"])
        if resolucion_kit == "EXPLICITO" and id_kit_forzado:
            kit_id = int(id_kit_forzado)
            if kit_id not in cache_kits:
                cache_kits[kit_id] = _rows(db, SQL_KIT_CON_DETALLE, {"id": kit_id})
            detalles = cache_kits[kit_id]
            kit_info = {"id_kit": kit_id, "alcance": "EXPLICITO"}
        else:
            kit = resolver_kit_aplicable(db, id_fam, id_categoria_ayuda)
            if not kit:
                familias_sin_kit.append(id_fam)
                continue
            kit_id = int(kit["id_kit"])
            if kit_id not in cache_kits:
                cache_kits[kit_id] = _rows(db, SQL_KIT_CON_DETALLE, {"id": kit_id})
            detalles = cache_kits[kit_id]
            kit_info = kit

        if not detalles:
            alertas.append({"tipo": "KIT_SIN_DETALLE",
                            "id_kit": kit_id, "familia": id_fam,
                            "detalle": "Kit sin BOM configurado"})
            continue

        conteos = contar_por_condicion(db, id_fam)
        score, perfiles = score_vulnerabilidad_familia(db, id_fam)
        if conteos["TODOS"] == 0:
            familias_sin_integrantes.append(id_fam)

        # v2.85.1: prioridad por perfil vulnerable (nunca sube por encima
        # del default; solo baja el numero = prioriza mas).
        prioridad_familia = int(prioridad_por_defecto)
        motivo_prioridad = "DEFAULT"
        if prioridad_por_perfil and perfiles:
            candidatos = []
            for pf in perfiles:
                pv = prioridad_por_perfil.get(pf)
                if pv is not None and 1 <= int(pv) <= 3:
                    candidatos.append(int(pv))
            if candidatos:
                derivada = min(candidatos)
                if derivada < prioridad_familia:
                    prioridad_familia = derivada
                    motivo_prioridad = "DERIVADA_VULNERABLE"

        loc_key = int(fam["id_edan_localidad"] or 0)
        loc = localidades.setdefault(loc_key, {
            "id_edan_localidad": fam["id_edan_localidad"],
            "localidad": fam["localidad"],
            "familias_set": set(), "personas": 0,
            "perfiles_personas": {k: 0 for k in PERFILES_VULNERABLES},
            "perfiles_familias": {k: set() for k in PERFILES_VULNERABLES},
            "por_articulo": {}, "por_prioridad": {1: {"familias": set(), "requerido": 0.0, "personas": 0},
                                                    2: {"familias": set(), "requerido": 0.0, "personas": 0},
                                                    3: {"familias": set(), "requerido": 0.0, "personas": 0}},
            "familias": [],
        })
        loc["familias_set"].add(id_fam)
        loc["personas"] += conteos["TODOS"]
        for pf in PERFILES_VULNERABLES:
            loc["perfiles_personas"][pf] += conteos.get(pf, 0)
            if conteos.get(pf, 0) > 0:
                loc["perfiles_familias"][pf].add(id_fam)

        familia_articulos: dict[int, dict] = {}
        for d in detalles:
            ub = d.get("unidad_base") or "POR_FAMILIA"
            cb = float(d.get("cantidad_base") or 0)
            cond = d.get("condicion") or "TODOS"
            if ub == "POR_PERSONA":
                n_elegibles = int(conteos.get(cond) or 0)
                cantidad = _ceil(cb * n_elegibles)
            else:  # POR_FAMILIA
                n_elegibles = conteos["TODOS"]
                cantidad = _ceil(cb * 1)
            if cantidad <= 0:
                continue
            key_a = int(d["id_articulo"])
            linea = familia_articulos.setdefault(key_a, {
                "id_familia": id_fam,
                "id_edan_localidad": fam["id_edan_localidad"],
                "localidad": fam["localidad"],
                "id_articulo": key_a,
                "articulo": d.get("articulo"),
                "unidad": d.get("unidad_de_medida"),
                "peso_unitario_kg": float(d.get("peso_unitario_kg") or 0),
                "volumen_unitario_m3": float(d.get("volumen_unitario_m3") or 0),
                "cantidad": 0,
                "personas_elegibles": 0,
                "detalles_kit": [],
                "id_kit": kit_id,
                "kit_codigo": kit_info.get("codigo"),
                "kit_nombre": kit_info.get("nombre"),
                "kit_version": kit_info.get("version"),
                "prioridad": prioridad_familia,
                "motivo_prioridad": motivo_prioridad,
                "score_vulnerabilidad": score,
                "perfil_vulnerables": perfiles,
                "resaltar": bool(perfiles),
            })
            linea["cantidad"] += cantidad
            linea["personas_elegibles"] = max(linea["personas_elegibles"], n_elegibles)
            linea["detalles_kit"].append({
                "id_kit_detalle": d.get("id_kit_detalle"),
                "cantidad_base": cb, "unidad_base": ub, "condicion": cond,
                "aplicada_a": n_elegibles, "producido": cantidad,
            })

        for k, v in familia_articulos.items():
            lineas.append(v)
            loc_a = loc["por_articulo"].setdefault(k, {
                "id_articulo": v["id_articulo"],
                "articulo": v["articulo"], "unidad": v["unidad"],
                "requerido": 0, "familias": set(), "personas": 0,
                "peso_kg": 0.0, "volumen_m3": 0.0,
                "vulnerables_afectados": 0,
                "por_prioridad": {1: 0, 2: 0, 3: 0},
            })
            loc_a["requerido"] += v["cantidad"]
            loc_a["familias"].add(id_fam)
            loc_a["personas"] += v["personas_elegibles"]
            loc_a["peso_kg"] += v["cantidad"] * v["peso_unitario_kg"]
            loc_a["volumen_m3"] += v["cantidad"] * v["volumen_unitario_m3"]
            if v["resaltar"]:
                loc_a["vulnerables_afectados"] += 1
            loc_a["por_prioridad"][v["prioridad"]] = loc_a["por_prioridad"].get(v["prioridad"], 0) + v["cantidad"]
            pr = loc["por_prioridad"][v["prioridad"]]
            pr["familias"].add(id_fam); pr["requerido"] += v["cantidad"]; pr["personas"] += v["personas_elegibles"]

        loc["familias"].append({
            "id_familia": id_fam,
            "personas_base": conteos["TODOS"],
            "vulnerabilidades": perfiles,
            "score_vulnerabilidad": score,
            "resaltar": bool(perfiles),
            "total_requerido": sum(l["cantidad"] for l in familia_articulos.values()),
            "articulos": [{
                "id_articulo": l["id_articulo"], "articulo": l["articulo"],
                "cantidad": l["cantidad"], "prioridad": l["prioridad"],
                "resaltar": l["resaltar"],
            } for l in familia_articulos.values()],
        })

    if familias_sin_kit:
        alertas.append({
            "tipo": "SIN_KIT_CONFIGURADO",
            "familias": len(familias_sin_kit),
            "detalle": f"{len(familias_sin_kit)} familias sin kit aplicable (MUNICIPAL/ZONA/DEPARTAMENTAL/NACIONAL)",
        })
    if familias_sin_integrantes:
        alertas.append({
            "tipo": "FAMILIA_SIN_INTEGRANTES",
            "familias": len(familias_sin_integrantes),
            "detalle": f"{len(familias_sin_integrantes)} familias sin integrantes empadronados",
        })

    # Serializar localidades
    por_localidad = []
    for loc in localidades.values():
        articulos = []
        for art in sorted(loc["por_articulo"].values(), key=lambda x: x["articulo"] or ""):
            art["familias"] = len(art["familias"])
            art["peso_kg"] = round(art["peso_kg"], 3)
            art["volumen_m3"] = round(art["volumen_m3"], 6)
            articulos.append(art)
        perfiles = []
        for pf in PERFILES_VULNERABLES:
            perfiles.append({
                "perfil": pf,
                "familias": len(loc["perfiles_familias"][pf]),
                "personas": int(loc["perfiles_personas"][pf]),
                "resaltar": int(loc["perfiles_personas"][pf]) > 0,
            })
        prioridades = []
        for pr in (1, 2, 3):
            d = loc["por_prioridad"][pr]
            prioridades.append({
                "prioridad": pr, "familias": len(d["familias"]),
                "personas": int(d["personas"]),
                "requerido": round(float(d["requerido"]), 3),
            })
        totales = {
            "familias": len(loc["familias_set"]),
            "personas": int(loc["personas"]),
            "requerido": round(sum(a["requerido"] for a in articulos), 3),
            "vulnerabilidades": [p["perfil"] for p in perfiles if p["resaltar"]],
        }
        por_localidad.append({
            "id_edan_localidad": loc["id_edan_localidad"],
            "localidad": loc["localidad"],
            "totales_localidad": totales,
            "por_articulo": articulos,
            "por_perfil_vulnerable": perfiles,
            "por_prioridad": prioridades,
            "familias": sorted(loc["familias"], key=lambda f: (-f["score_vulnerabilidad"], f["id_familia"])),
        })
    por_localidad.sort(key=lambda l: (l["localidad"] or ""))

    total_requerido = round(sum(sum(a["requerido"] for a in l["por_articulo"]) for l in por_localidad), 3)
    total_familias = sum(l["totales_localidad"]["familias"] for l in por_localidad)
    total_personas = sum(l["totales_localidad"]["personas"] for l in por_localidad)
    perfiles_totales = {pf: sum(l["perfiles_familias"][pf] and len(l["perfiles_familias"][pf]) or 0
                                 for l in localidades.values()) for pf in PERFILES_VULNERABLES}
    perfiles_personas_totales = {pf: sum(l["perfiles_personas"][pf] for l in localidades.values())
                                 for pf in PERFILES_VULNERABLES}
    peso_total = round(sum(sum(a["peso_kg"] for a in l["por_articulo"]) for l in por_localidad), 3)
    volumen_total = round(sum(sum(a["volumen_m3"] for a in l["por_articulo"]) for l in por_localidad), 6)

    return {
        "rida": rida or {},
        "parametros": {
            "resolucion_kit": resolucion_kit,
            "id_kit_forzado": id_kit_forzado,
            "prioridad_por_defecto": prioridad_por_defecto,
            "prioridad_por_perfil": prioridad_por_perfil,
            "id_categoria_ayuda": id_categoria_ayuda,
            "fuente_orden": "familia -> kit aplicable (MUNICIPAL->ZONA->DEPARTAMENTAL->NACIONAL)",
            "unidad_base": "POR_FAMILIA=1x, POR_PERSONA=cantidad_base x personas_elegibles",
            "redondeo": "ceil",
            "regla_prioridad": ("min(default, min(perfiles_presentes)) si "
                                  "prioridad_por_perfil; si no, default fijo"),
        },
        "totales": {
            "familias": total_familias, "personas": total_personas,
            "requerido": total_requerido, "lineas": len(lineas),
            "peso_kg": peso_total, "volumen_m3": volumen_total,
            "perfiles_vulnerables_familias": perfiles_totales,
            "perfiles_vulnerables_personas": perfiles_personas_totales,
        },
        "por_localidad": por_localidad,
        "alertas": alertas,
        "_lineas_planas": lineas,  # para persistir
    }


def persistir_necesidades_kit(db: Session, resultado: dict, *,
                              forzar_manual: bool = False,
                              id_usuario: int | None = None) -> int:
    """Etapa 1b. UPSERT en rida.necesidad con fuente='motor'. Conserva filas
    fuente='manual' salvo forzar_manual=True. Idempotente por
    (id_familia, id_articulo, COALESCE(id_kit,-1))."""
    escritas = 0
    for l in resultado.get("_lineas_planas", []):
        if not l.get("id_familia") or not l.get("id_articulo"):
            continue
        cat = _row(db, """
            SELECT id_categoria_ayuda FROM rida.cat_articulo
            WHERE id_articulo = :id
        """, {"id": l["id_articulo"]})
        id_cat = (cat or {}).get("id_categoria_ayuda")
        if not id_cat:
            continue
        r = _row(db, """
            INSERT INTO rida.necesidad
                (id_familia, id_categoria_ayuda, id_articulo,
                 cantidad, unidad_de_medida, prioridad, estado, fuente,
                 id_kit, personas_base, regla_calculo)
            VALUES (:fam, :cat, :art, :cant, :unidad, :pri, FALSE, 'motor',
                    :kit, :personas, :regla)
            ON CONFLICT (id_familia, COALESCE(id_kit, -1), id_articulo)
              WHERE fuente='motor' AND id_articulo IS NOT NULL
            DO UPDATE SET cantidad=EXCLUDED.cantidad,
                          unidad_de_medida=EXCLUDED.unidad_de_medida,
                          prioridad=EXCLUDED.prioridad,
                          personas_base=EXCLUDED.personas_base,
                          regla_calculo=EXCLUDED.regla_calculo,
                          fecha_modificacion=NOW()
            WHERE rida.necesidad.fuente='motor' OR :forzar
            RETURNING id_necesidad
        """, {"fam": l["id_familia"], "cat": id_cat, "art": l["id_articulo"],
              "cant": l["cantidad"], "unidad": l.get("unidad"),
              "pri": l["prioridad"], "kit": l.get("id_kit"),
              "personas": l.get("personas_elegibles"),
              "regla": f"KIT:{l.get('kit_codigo')}:{l.get('kit_version')}",
              "forzar": forzar_manual})
        if r:
            escritas += 1
        elif not forzar_manual:
            # podria existir manual que se conserva
            pass
    db.commit()
    return escritas


# ============================================================================
# Etapa 2: asignacion contra stock (sin reserva)
# ============================================================================

def _necesidades_pendientes(db: Session, id_evento_rida: int, filtros: dict) -> list[dict]:
    where = ["fr.id_evento_rida = :id_evento", "COALESCE(n.estado, FALSE) = FALSE"]
    p: dict[str, Any] = {"id_evento": id_evento_rida}
    if filtros.get("id_municipio"):
        where.append("e.id_municipio = :id_municipio")
        p["id_municipio"] = filtros["id_municipio"]
    if filtros.get("id_departamento"):
        where.append("e.id_departamento = :id_departamento")
        p["id_departamento"] = filtros["id_departamento"]
    if filtros.get("id_edan_localidad"):
        where.append("f.id_edan_localidad = :id_edan_localidad")
        p["id_edan_localidad"] = filtros["id_edan_localidad"]
    if filtros.get("prioridad_max"):
        where.append("n.prioridad <= :prioridad_max")
        p["prioridad_max"] = int(filtros["prioridad_max"])
    if filtros.get("id_categoria_ayuda"):
        where.append("n.id_categoria_ayuda = :id_categoria_ayuda")
        p["id_categoria_ayuda"] = filtros["id_categoria_ayuda"]
    sql = f"""
        SELECT n.id_necesidad, n.id_familia, n.id_articulo, n.cantidad, n.prioridad,
               n.id_kit, n.personas_base, n.unidad_de_medida, n.fuente,
               a.nombre AS articulo, a.unidad_de_medida AS unidad_articulo,
               a.peso_unitario_kg, a.volumen_unitario_m3,
               f.id_edan_localidad, el.localidad,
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
        ORDER BY n.prioridad ASC NULLS LAST, n.fecha_requerida ASC NULLS LAST,
                 n.id_necesidad ASC
    """
    return _rows(db, sql, p)


def _atendido_previo(db: Session, id_evento_rida: int) -> dict[tuple[int, int], float]:
    rows = _rows(db, """
        SELECT eb.id_familia, eb.id_articulo, COALESCE(SUM(eb.cantidad),0) AS atendido
        FROM rida.entrega_beneficiario eb
        JOIN rida.entrega e ON e.id_entrega = eb.id_entrega
        JOIN rida.solicitud s ON s.id_solicitud = e.id_solicitud
        WHERE s.id_evento_rida = :id_evento
          AND COALESCE(e.estado_despacho, e.estado) IN ('DESPACHADA','ENTREGADA','CERRADA')
        GROUP BY eb.id_familia, eb.id_articulo
    """, {"id_evento": id_evento_rida})
    return {(int(r["id_familia"]), int(r["id_articulo"])): float(r["atendido"] or 0)
            for r in rows}


def _almacenes_por_nivel(db: Session, id_municipio: int | None, id_departamento: int | None) -> dict[int, str]:
    rows = _rows(db, """
        SELECT id_almacen, nivel, id_municipio, id_departamento FROM rida.almacen
        WHERE estado = 'ACTIVO'
    """)
    out: dict[int, str] = {}
    for r in rows:
        if id_municipio and r.get("id_municipio") == id_municipio:
            out[int(r["id_almacen"])] = "MUNICIPAL"
        elif id_departamento and r.get("id_departamento") == id_departamento:
            out.setdefault(int(r["id_almacen"]), "DEPARTAMENTAL")
        else:
            out.setdefault(int(r["id_almacen"]), "NACIONAL")
    return out


def _stock_disponible(db: Session) -> list[dict]:
    """Stock agrupado por almacen+articulo. Incluye niveles territorialmente."""
    return _rows(db, """
        SELECT s.id_almacen, a.nombre AS almacen, a.nivel,
               a.id_municipio, a.id_departamento,
               s.id_articulo, ca.nombre AS articulo, ca.unidad_de_medida,
               COALESCE(ca.peso_unitario_kg,0) AS peso_unitario_kg,
               COALESCE(ca.volumen_unitario_m3,0) AS volumen_unitario_m3,
               COALESCE(SUM(s.cantidad_disponible),0) AS disponible,
               MIN(s.lote) AS lote_fefo_sugerido,
               MIN(s.fecha_vencimiento) AS fv_fefo_sugerida
        FROM rida.almacen_stock s
        JOIN rida.almacen a ON a.id_almacen = s.id_almacen AND a.estado = 'ACTIVO'
        JOIN rida.cat_articulo ca ON ca.id_articulo = s.id_articulo
        GROUP BY s.id_almacen, a.nombre, a.nivel, a.id_municipio, a.id_departamento,
                 s.id_articulo, ca.nombre, ca.unidad_de_medida,
                 ca.peso_unitario_kg, ca.volumen_unitario_m3
        HAVING COALESCE(SUM(s.cantidad_disponible),0) > 0
    """)


def ejecutar_asignacion(db: Session, *, id_solicitud: int, id_evento_rida: int,
                        filtros: dict, con_desglose_personas: bool = False) -> dict:
    """Etapa 2. Asigna necesidades pendientes contra stock sin reservar."""
    necesidades = _necesidades_pendientes(db, id_evento_rida, filtros)
    atendido = _atendido_previo(db, id_evento_rida)
    stock_rows = _stock_disponible(db)

    # Contexto territorial del evento
    evento = _row(db, """
        SELECT ev.id_evento_rida, ev.codigo, ev.fecha_habilitacion,
               e.id_municipio, mun.nombre AS municipio,
               e.id_departamento, dep.nombre AS departamento,
               te.nombre AS tipo_evento
        FROM rida.evento_rida ev
        JOIN edan.edan e ON e.id_edan = ev.id_edan
        LEFT JOIN shared.municipio mun ON mun.id = e.id_municipio
        LEFT JOIN shared.departamento dep ON dep.id = e.id_departamento
        LEFT JOIN edan.tipo_evento te ON te.id_tipo_evento = e.id_tipo_evento
        WHERE ev.id_evento_rida = :id
    """, {"id": id_evento_rida}) or {}

    id_mun = filtros.get("id_municipio") or evento.get("id_municipio")
    id_dep = filtros.get("id_departamento") or evento.get("id_departamento")
    niveles_almacen = _almacenes_por_nivel(db, id_mun, id_dep)

    for s in stock_rows:
        s["nivel_asignado"] = niveles_almacen.get(int(s["id_almacen"]), "NACIONAL")
        s["disponible"] = float(s["disponible"] or 0)
    # Orden: MUNICIPAL -> DEPARTAMENTAL -> NACIONAL, dentro del nivel por lote FEFO
    orden_nivel = {"MUNICIPAL": 1, "DEPARTAMENTAL": 2, "NACIONAL": 3}
    stock_rows.sort(key=lambda x: (orden_nivel.get(x["nivel_asignado"], 9),
                                   x["fv_fefo_sugerida"] or "9999-12-31",
                                   x["lote_fefo_sugerido"] or "",
                                   x["id_almacen"], x["id_articulo"]))

    # Stock mutable por articulo
    pool: dict[int, list[dict]] = {}
    for s in stock_rows:
        pool.setdefault(int(s["id_articulo"]), []).append(dict(s))

    # Cache score/perfiles por familia
    score_cache: dict[int, tuple[int, list[str]]] = {}
    conteos_cache: dict[int, dict[str, int]] = {}

    # Lineas de asignacion ordenadas
    lineas = []
    for n in necesidades:
        fam = int(n["id_familia"])
        if fam not in score_cache:
            score_cache[fam] = score_vulnerabilidad_familia(db, fam)
            conteos_cache[fam] = contar_por_condicion(db, fam)
        score, perfiles = score_cache[fam]
        conteos_fam = conteos_cache[fam]

        id_art = n.get("id_articulo")
        requerido = float(n.get("cantidad") or 0)
        prev = atendido.get((fam, int(id_art)), 0.0) if id_art else 0.0
        brecha = max(requerido - prev, 0.0)
        personas_base = n.get("personas_base")
        if personas_base is None:
            personas_base = contar_por_condicion(db, fam)["TODOS"]

        base = {
            "id_necesidad": n["id_necesidad"], "id_familia": fam,
            "id_edan_localidad": n.get("id_edan_localidad"),
            "localidad": n.get("localidad"), "municipio": n.get("municipio"),
            "id_articulo": id_art, "articulo": n.get("articulo"),
            "unidad": n.get("unidad_articulo") or n.get("unidad_de_medida"),
            "peso_unitario_kg": float(n.get("peso_unitario_kg") or 0),
            "volumen_unitario_m3": float(n.get("volumen_unitario_m3") or 0),
            "id_kit": n.get("id_kit"), "fuente": n.get("fuente"),
            "prioridad_necesidad": int(n.get("prioridad") or 3),
            "score_vulnerabilidad": score,
            "perfil_vulnerables": perfiles,
            "resaltar": bool(perfiles),
            "personas_base": int(personas_base or 0),
            "requerido": requerido, "atendido_previo": prev, "brecha": brecha,
        }
        if not id_art or brecha <= 0:
            lineas.append({**base, "asignado_municipal": 0.0, "asignado_departamental": 0.0,
                           "asignado_nacional": 0.0, "asignado": 0.0, "faltante": 0.0,
                           "id_almacen": None, "almacen": None, "nivel_origen": "SIN_COBERTURA",
                           "estado_linea": "ASIGNADA" if brecha <= 0 else "FALTANTE",
                           "recomendacion": None, "lote_fefo_sugerido": None,
                           "motivo_faltante": None if brecha <= 0 else "SIN_ARTICULO"})
            continue

        restante = brecha
        fuentes = pool.get(int(id_art), [])
        asig = {"MUNICIPAL": 0.0, "DEPARTAMENTAL": 0.0, "NACIONAL": 0.0}
        lote_sugerido = None
        almacen_primario = None
        nombre_almacen = None
        for fuente in fuentes:
            if restante <= 0:
                break
            disp = float(fuente["disponible"] or 0)
            if disp <= 0:
                continue
            toma = min(restante, disp)
            fuente["disponible"] = disp - toma
            restante -= toma
            asig[fuente["nivel_asignado"]] += toma
            if almacen_primario is None:
                almacen_primario = fuente["id_almacen"]
                nombre_almacen = fuente.get("almacen")
                lote_sugerido = fuente.get("lote_fefo_sugerido")

        asignado_total = asig["MUNICIPAL"] + asig["DEPARTAMENTAL"] + asig["NACIONAL"]
        faltante = round(restante, 3)

        if faltante <= 0:
            estado = "ASIGNADA"
            nivel = ("MUNICIPAL" if asig["MUNICIPAL"] > 0
                     else "DEPARTAMENTAL" if asig["DEPARTAMENTAL"] > 0 else "NACIONAL")
            rec = None
        elif asignado_total > 0:
            estado = "PARCIAL"
            nivel = ("MUNICIPAL" if asig["MUNICIPAL"] > 0
                     else "DEPARTAMENTAL" if asig["DEPARTAMENTAL"] > 0 else "NACIONAL")
            rec = ("ESCALAR_A_DEPARTAMENTAL" if asig["MUNICIPAL"] > 0 and asig["DEPARTAMENTAL"] == 0
                   else "ESCALAR_A_NACIONAL" if asig["DEPARTAMENTAL"] > 0 and asig["NACIONAL"] == 0
                   else "SOLICITAR_OTRA_INSTANCIA")
        else:
            estado = "FALTANTE"
            nivel = "SIN_COBERTURA"
            rec = "SOLICITAR_A_NACIONAL"

        lineas.append({**base,
                       "asignado_municipal": round(asig["MUNICIPAL"], 3),
                       "asignado_departamental": round(asig["DEPARTAMENTAL"], 3),
                       "asignado_nacional": round(asig["NACIONAL"], 3),
                       "asignado": round(asignado_total, 3),
                       "faltante": faltante,
                       "id_almacen": almacen_primario, "almacen": nombre_almacen,
                       "lote_fefo_sugerido": lote_sugerido,
                       "nivel_origen": nivel, "estado_linea": estado,
                       "recomendacion": rec, "motivo_faltante": rec})

    # Ordenar por prioridad ASC + score DESC (desempate) + id_familia
    lineas.sort(key=lambda x: (int(x.get("prioridad_necesidad") or 3),
                               -int(x.get("score_vulnerabilidad") or 0),
                               str(x.get("localidad") or ""),
                               int(x.get("id_familia") or 0),
                               int(x.get("id_necesidad") or 0)))

    # Consolidado por articulo + nivel (para PECOSA)
    cons: dict[tuple[int, str], dict] = {}
    for l in lineas:
        if not l.get("id_articulo"):
            continue
        for nv in ("MUNICIPAL", "DEPARTAMENTAL", "NACIONAL"):
            amt = float(l.get(f"asignado_{nv.lower()}") or 0)
            if amt <= 0:
                continue
            key = (int(l["id_articulo"]), nv)
            c = cons.setdefault(key, {
                "id_articulo": l["id_articulo"], "articulo": l["articulo"],
                "unidad": l["unidad"], "nivel_origen": nv,
                "requerido": 0.0, "asignado": 0.0, "familias": set(),
                "peso_kg": 0.0, "volumen_m3": 0.0, "prioridad_maxima": 3,
                "resaltar": False,
            })
            c["requerido"] += float(l.get("requerido") or 0)
            c["asignado"] += amt
            c["familias"].add(l["id_familia"])
            c["peso_kg"] += amt * float(l.get("peso_unitario_kg") or 0)
            c["volumen_m3"] += amt * float(l.get("volumen_unitario_m3") or 0)
            c["prioridad_maxima"] = min(int(c["prioridad_maxima"]),
                                         int(l.get("prioridad_necesidad") or 3))
            if l.get("resaltar"):
                c["resaltar"] = True
    consolidado = []
    for c in cons.values():
        c["familias"] = len([x for x in c["familias"] if x is not None])
        c["peso_kg"] = round(c["peso_kg"], 3)
        c["volumen_m3"] = round(c["volumen_m3"], 6)
        consolidado.append(c)
    consolidado.sort(key=lambda x: (x["prioridad_maxima"], x["nivel_origen"], x["articulo"] or ""))

    # Disponibilidad por nivel y por articulo (para "que puedo entregar")
    disp_por_nivel: dict[int, dict[str, float]] = {}
    # Volver a leer stock para calcular disponible POR NIVEL SIN descontar la asignacion
    stock_crudo = _stock_disponible(db)
    for s in stock_crudo:
        s["nivel_asignado"] = niveles_almacen.get(int(s["id_almacen"]), "NACIONAL")
        disp_por_nivel.setdefault(int(s["id_articulo"]), {"MUNICIPAL": 0.0, "DEPARTAMENTAL": 0.0, "NACIONAL": 0.0})
        disp_por_nivel[int(s["id_articulo"])][s["nivel_asignado"]] += float(s["disponible"] or 0)

    # Eje LOCALIDAD
    localidades: dict[int, dict] = {}
    for l in lineas:
        loc_key = int(l.get("id_edan_localidad") or 0)
        loc = localidades.setdefault(loc_key, {
            "id_edan_localidad": l.get("id_edan_localidad"),
            "localidad": l.get("localidad"),
            "familias_set": set(), "personas": 0,
            "perfiles_personas": {k: 0 for k in PERFILES_VULNERABLES},
            "perfiles_familias": {k: set() for k in PERFILES_VULNERABLES},
            "por_articulo": {}, "por_prioridad": {p: {"familias": set(), "requerido": 0.0,
                                                        "asignado": 0.0, "asignado_municipal": 0.0,
                                                        "asignado_departamental": 0.0,
                                                        "asignado_nacional": 0.0, "faltante": 0.0}
                                                    for p in (1, 2, 3)},
            "familias_detalle": {},
            "requerido": 0.0, "asignado": 0.0, "faltante": 0.0,
            "asignado_municipal": 0.0, "asignado_departamental": 0.0, "asignado_nacional": 0.0,
            "vulnerables_afectados": 0,
        })
        loc["familias_set"].add(l["id_familia"])
        loc["personas"] += l.get("personas_base") or 0
        loc["requerido"] += float(l.get("requerido") or 0)
        loc["asignado"] += float(l.get("asignado") or 0)
        loc["faltante"] += float(l.get("faltante") or 0)
        loc["asignado_municipal"] += float(l.get("asignado_municipal") or 0)
        loc["asignado_departamental"] += float(l.get("asignado_departamental") or 0)
        loc["asignado_nacional"] += float(l.get("asignado_nacional") or 0)
        if l.get("resaltar"):
            loc["vulnerables_afectados"] += 1
        for pf in (l.get("perfil_vulnerables") or []):
            if pf in loc["perfiles_familias"]:
                loc["perfiles_familias"][pf].add(l["id_familia"])
            # v2.85.1: contar personas unicas por perfil en la localidad
            # (se suma 1 vez por familia, no por linea)
            if l["id_familia"] not in loc.setdefault("_fam_seen_pf", {}).get(pf, set()):
                loc["_fam_seen_pf"].setdefault(pf, set()).add(l["id_familia"])
                loc["perfiles_personas"][pf] += int(conteos_cache.get(l["id_familia"], {}).get(pf, 0))

        # por_articulo dentro de la localidad
        k = int(l["id_articulo"] or 0)
        if k:
            art = loc["por_articulo"].setdefault(k, {
                "id_articulo": k, "articulo": l["articulo"], "unidad": l["unidad"],
                "requerido": 0.0, "atendido_previo": 0.0, "brecha": 0.0,
                "asignado_municipal": 0.0, "asignado_departamental": 0.0, "asignado_nacional": 0.0,
                "asignado": 0.0, "faltante": 0.0,
                "familias_afectadas": set(), "familias_vulnerables_afectadas": set(),
                "peso_kg": 0.0, "volumen_m3": 0.0,
                "disponible_municipal": 0.0, "disponible_departamental": 0.0, "disponible_nacional": 0.0,
                "resaltar": False,
            })
            art["requerido"] += float(l.get("requerido") or 0)
            art["atendido_previo"] += float(l.get("atendido_previo") or 0)
            art["brecha"] += float(l.get("brecha") or 0)
            art["asignado_municipal"] += float(l.get("asignado_municipal") or 0)
            art["asignado_departamental"] += float(l.get("asignado_departamental") or 0)
            art["asignado_nacional"] += float(l.get("asignado_nacional") or 0)
            art["asignado"] += float(l.get("asignado") or 0)
            art["faltante"] += float(l.get("faltante") or 0)
            art["familias_afectadas"].add(l["id_familia"])
            if l.get("resaltar"):
                art["familias_vulnerables_afectadas"].add(l["id_familia"])
                art["resaltar"] = True
            art["peso_kg"] += float(l.get("asignado") or 0) * float(l.get("peso_unitario_kg") or 0)
            art["volumen_m3"] += float(l.get("asignado") or 0) * float(l.get("volumen_unitario_m3") or 0)

        # por_prioridad
        pr = int(l.get("prioridad_necesidad") or 3)
        if pr in loc["por_prioridad"]:
            d = loc["por_prioridad"][pr]
            d["familias"].add(l["id_familia"])
            d["requerido"] += float(l.get("requerido") or 0)
            d["asignado"] += float(l.get("asignado") or 0)
            d["asignado_municipal"] += float(l.get("asignado_municipal") or 0)
            d["asignado_departamental"] += float(l.get("asignado_departamental") or 0)
            d["asignado_nacional"] += float(l.get("asignado_nacional") or 0)
            d["faltante"] += float(l.get("faltante") or 0)

        # detalle de familia
        fam_det = loc["familias_detalle"].setdefault(l["id_familia"], {
            "id_familia": l["id_familia"], "personas_base": l.get("personas_base") or 0,
            "vulnerabilidades": l.get("perfil_vulnerables") or [],
            "score_vulnerabilidad": l.get("score_vulnerabilidad") or 0,
            "resaltar": bool(l.get("resaltar")),
            "asignado_municipal": 0.0, "asignado_departamental": 0.0, "asignado_nacional": 0.0,
            "asignado_total": 0.0, "requerido": 0.0, "faltante": 0.0,
            "articulos_despachables_hoy": [],
        })
        fam_det["asignado_municipal"] += float(l.get("asignado_municipal") or 0)
        fam_det["asignado_departamental"] += float(l.get("asignado_departamental") or 0)
        fam_det["asignado_nacional"] += float(l.get("asignado_nacional") or 0)
        fam_det["asignado_total"] += float(l.get("asignado") or 0)
        fam_det["requerido"] += float(l.get("requerido") or 0)
        fam_det["faltante"] += float(l.get("faltante") or 0)
        if (l.get("asignado") or 0) > 0:
            fam_det["articulos_despachables_hoy"].append({
                "id_articulo": l["id_articulo"], "articulo": l["articulo"],
                "cantidad": round(float(l.get("asignado") or 0), 3),
                "almacen": l.get("almacen"), "nivel": l.get("nivel_origen"),
                "lote": l.get("lote_fefo_sugerido"),
                "resaltar_por_vulnerable": bool(l.get("resaltar")),
            })

    por_localidad = []
    for loc in localidades.values():
        articulos = []
        for a in sorted(loc["por_articulo"].values(), key=lambda x: x["articulo"] or ""):
            k = a["id_articulo"]
            dsp = disp_por_nivel.get(k, {})
            a["disponible_municipal"] = round(dsp.get("MUNICIPAL", 0.0), 3)
            a["disponible_departamental"] = round(dsp.get("DEPARTAMENTAL", 0.0), 3)
            a["disponible_nacional"] = round(dsp.get("NACIONAL", 0.0), 3)
            a["familias_afectadas"] = len(a["familias_afectadas"])
            a["familias_vulnerables_afectadas"] = len(a["familias_vulnerables_afectadas"])
            a["peso_kg"] = round(a["peso_kg"], 3)
            a["volumen_m3"] = round(a["volumen_m3"], 6)
            for kk in ("requerido","atendido_previo","brecha","asignado_municipal",
                        "asignado_departamental","asignado_nacional","asignado","faltante"):
                a[kk] = round(a[kk], 3)
            if a["asignado_municipal"] >= a["brecha"]:
                a["recomendacion"] = "OK_DESPACHO_MUNICIPAL"
                a["posible_reorden"] = False
            elif a["asignado_municipal"] + a["asignado_departamental"] >= a["brecha"]:
                a["recomendacion"] = "ESCALAR_A_DEPARTAMENTAL"
                a["posible_reorden"] = False
            elif a["asignado_municipal"] + a["asignado_departamental"] + a["asignado_nacional"] >= a["brecha"]:
                a["recomendacion"] = "ESCALAR_A_NACIONAL"
                a["posible_reorden"] = False
            else:
                a["recomendacion"] = "SOLICITAR_A_OTRA_INSTANCIA"
                # Si el stock crudo municipal alcanza pero otra localidad
                # lo consumio en esta corrida, se puede reordenar priorizando.
                a["posible_reorden"] = bool(
                    a["brecha"] > 0 and a["disponible_municipal"] >= a["brecha"]
                    and a["asignado_municipal"] < a["brecha"]
                )
            a.pop("familias_afectadas_set", None)
            articulos.append(a)

        perfiles = []
        for pf in PERFILES_VULNERABLES:
            perfiles.append({
                "perfil": pf,
                "familias": len(loc["perfiles_familias"][pf]),
                "personas": int(loc["perfiles_personas"].get(pf) or 0),
                "resaltar": len(loc["perfiles_familias"][pf]) > 0,
            })
        loc.pop("_fam_seen_pf", None)

        prioridades = []
        for pr in (1, 2, 3):
            d = loc["por_prioridad"][pr]
            prioridades.append({
                "prioridad": pr,
                "familias": len(d["familias"]),
                "requerido": round(d["requerido"], 3),
                "asignado": round(d["asignado"], 3),
                "asignado_municipal": round(d["asignado_municipal"], 3),
                "asignado_departamental": round(d["asignado_departamental"], 3),
                "asignado_nacional": round(d["asignado_nacional"], 3),
                "faltante": round(d["faltante"], 3),
            })

        totales_loc = {
            "familias": len(loc["familias_set"]),
            "personas": int(loc["personas"]),
            "requerido": round(loc["requerido"], 3),
            "asignado": round(loc["asignado"], 3),
            "asignado_municipal": round(loc["asignado_municipal"], 3),
            "asignado_departamental": round(loc["asignado_departamental"], 3),
            "asignado_nacional": round(loc["asignado_nacional"], 3),
            "faltante": round(loc["faltante"], 3),
            "vulnerables_afectados": int(loc["vulnerables_afectados"]),
            "resaltar": bool(loc["vulnerables_afectados"]),
            "prioridad_maxima": min((int(p["prioridad"]) for p in prioridades if p["familias"]),
                                    default=3),
        }
        por_localidad.append({
            "id_edan_localidad": loc["id_edan_localidad"],
            "localidad": loc["localidad"],
            "totales_localidad": totales_loc,
            "por_articulo": articulos,
            "por_perfil_vulnerable": perfiles,
            "por_prioridad": prioridades,
            "familias": sorted(loc["familias_detalle"].values(),
                               key=lambda f: (-f["score_vulnerabilidad"], f["id_familia"])),
        })
    por_localidad.sort(key=lambda l: (l["totales_localidad"]["prioridad_maxima"],
                                       -l["totales_localidad"]["asignado_municipal"],
                                       l["localidad"] or ""))

    # Solicitudes de apoyo por faltante consolidado
    apoyo_map: dict[tuple[str, int], dict] = {}
    for l in lineas:
        if float(l.get("faltante") or 0) <= 0 or not l.get("id_articulo"):
            continue
        destino = {"MUNICIPAL": "DEPARTAMENTAL", "DEPARTAMENTAL": "NACIONAL",
                   "NACIONAL": "OTRA_INSTANCIA", "SIN_COBERTURA": "DEPARTAMENTAL"}.get(
                       l.get("nivel_origen"), "NACIONAL")
        key = (destino, int(l["id_articulo"]))
        a = apoyo_map.setdefault(key, {"nivel_destino": destino,
                                        "nivel_origen": l.get("nivel_origen"),
                                        "id_articulo": int(l["id_articulo"]),
                                        "articulo": l["articulo"], "unidad": l["unidad"],
                                        "cantidad_faltante": 0.0, "prioridad_maxima": 3,
                                        "familias": set(), "localidades": set(),
                                        "vulnerables_afectados": 0, "resaltar": False})
        a["cantidad_faltante"] += float(l.get("faltante") or 0)
        a["prioridad_maxima"] = min(int(a["prioridad_maxima"]),
                                     int(l.get("prioridad_necesidad") or 3))
        a["familias"].add(l["id_familia"])
        if l.get("localidad"):
            a["localidades"].add(l["localidad"])
        if l.get("resaltar"):
            a["vulnerables_afectados"] += 1
            a["resaltar"] = True
    solicitudes_apoyo = []
    for a in apoyo_map.values():
        a["familias_afectadas"] = len([x for x in a["familias"] if x is not None])
        a["localidades"] = sorted(list(a["localidades"]))
        a["cantidad_faltante"] = round(a["cantidad_faltante"], 3)
        a.pop("familias", None)
        solicitudes_apoyo.append(a)
    solicitudes_apoyo.sort(key=lambda x: (x["prioridad_maxima"], -x["cantidad_faltante"]))

    # Totales globales
    tot_global = {
        "lineas": len(lineas),
        "familias": len({l["id_familia"] for l in lineas}),
        "personas": sum(int(l.get("personas_base") or 0) for l in {x["id_familia"]: x for x in lineas}.values()),
        "requerido": round(sum(float(l.get("requerido") or 0) for l in lineas), 3),
        "asignado": round(sum(float(l.get("asignado") or 0) for l in lineas), 3),
        "asignado_municipal": round(sum(float(l.get("asignado_municipal") or 0) for l in lineas), 3),
        "asignado_departamental": round(sum(float(l.get("asignado_departamental") or 0) for l in lineas), 3),
        "asignado_nacional": round(sum(float(l.get("asignado_nacional") or 0) for l in lineas), 3),
        "faltante": round(sum(float(l.get("faltante") or 0) for l in lineas), 3),
        "peso_kg": round(sum(float(l.get("asignado") or 0) * float(l.get("peso_unitario_kg") or 0) for l in lineas), 3),
        "volumen_m3": round(sum(float(l.get("asignado") or 0) * float(l.get("volumen_unitario_m3") or 0) for l in lineas), 6),
    }
    req_tot = tot_global["requerido"]
    tot_global["cobertura_pct"] = round((tot_global["asignado"] / req_tot * 100) if req_tot > 0 else 100, 2)
    tot_global["cobertura_pct_municipal"] = round((tot_global["asignado_municipal"] / req_tot * 100) if req_tot > 0 else 100, 2)
    tot_global["perfiles_vulnerables_familias"] = {
        pf: len({l["id_familia"] for l in lineas if pf in (l.get("perfil_vulnerables") or [])})
        for pf in PERFILES_VULNERABLES
    }

    brecha_por_nivel = {
        "solo_municipio": {
            "asignable": tot_global["asignado_municipal"],
            "faltante": round(req_tot - tot_global["asignado_municipal"], 3),
            "cobertura_pct": tot_global["cobertura_pct_municipal"],
        },
        "municipal_mas_depto": {
            "asignable": round(tot_global["asignado_municipal"] + tot_global["asignado_departamental"], 3),
            "faltante": round(req_tot - tot_global["asignado_municipal"] - tot_global["asignado_departamental"], 3),
            "cobertura_pct": round((tot_global["asignado_municipal"] + tot_global["asignado_departamental"]) / req_tot * 100, 2) if req_tot > 0 else 100,
        },
        "hasta_nacional": {
            "asignable": tot_global["asignado"],
            "faltante": tot_global["faltante"],
            "cobertura_pct": tot_global["cobertura_pct"],
        },
        "con_otras_instancias": {
            "asignable": tot_global["asignado"],
            "faltante": tot_global["faltante"],
            "cobertura_pct": tot_global["cobertura_pct"],
            "nota": "Requiere donacion/transferencia externa; no suma stock propio.",
        },
    }

    return {
        "rida": evento,
        "id_solicitud": id_solicitud,
        "id_evento_rida": id_evento_rida,
        "parametros": {
            "prioridad": "1_alta_primero",
            "vulnerabilidad": "desempate_por_score_empadronamiento (Ley 602 art.5.7)",
            "stock": "disponible_real_sin_reserva (descuenta solo en despacho)",
            "escalamiento": "MUNICIPAL->DEPARTAMENTAL->NACIONAL->OTRA_INSTANCIA",
            "fuente_demanda": "rida.necesidad (manual + motor)",
            "con_desglose_personas": con_desglose_personas,
        },
        "totales": tot_global,
        "consolidado": consolidado,
        "por_localidad": por_localidad,
        "solicitudes_apoyo": solicitudes_apoyo,
        "brecha_por_nivel": brecha_por_nivel,
        "detalle": lineas,
    }
