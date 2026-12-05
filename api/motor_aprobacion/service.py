from fastapi import HTTPException
from sqlalchemy import text
from sqlalchemy.orm import Session

from ..database import get_db  # noqa: F401
from ..response import SuccessResponse


def _row(db: Session, query: str, params: dict = None):
    result = db.execute(text(query), params or {}).mappings().first()
    return dict(result) if result else None


def _rows(db: Session, query: str, params: dict = None):
    return [dict(r) for r in db.execute(text(query), params or {}).mappings().all()]


OBS_MIN = 10


def _workflow(db: Session, motor_code: str):
    wf = _row(db, """
        SELECT id_workflow, codigo, nombre, id_modalidad
        FROM rida.workflow_definicion
        WHERE codigo = :c AND activo = TRUE
    """, {"c": motor_code})
    if not wf:
        raise HTTPException(status_code=404, detail="Workflow no encontrado")
    return wf


def _niveles(db: Session, id_workflow: int):
    return _rows(db, """
        SELECT nivel, orden, roles, alcance, etapa_exigida, etapa_resultante, gate_code
        FROM rida.workflow_nivel
        WHERE id_workflow = :w AND activo = TRUE
        ORDER BY orden
    """, {"w": id_workflow})


def _validar_scope(db, user, id_solicitud):
    from ..rida.solicitudes import service as sol_service
    return sol_service.validar_scope_solicitud(db, user, id_solicitud)


def _existe(db, query: str, params: dict) -> bool:
    return bool(_row(db, query, params))


def gate_estado(db, id_solicitud: int, sol: dict, gate_code: str | None) -> tuple[bool, str | None]:
    """Evalúa un gate sin lanzar excepción. Devuelve (cumple, faltante)."""
    if not gate_code:
        return True, None

    id_evento = sol.get("id_evento_rida")

    if gate_code == "checklist_instancia_1":
        fila = _row(db, """
            SELECT COUNT(*) AS total,
                   COUNT(sd.id_solicitud_documento) AS completados
            FROM rida.cat_requisito r
            LEFT JOIN rida.solicitud_documento sd
              ON sd.id_requisito = r.id_requisito
             AND sd.id_solicitud = :id_solicitud AND sd.valido = TRUE
            WHERE r.id_modalidad = :id_modalidad AND r.instancia = 1 AND r.es_documento = TRUE
        """, {"id_solicitud": id_solicitud, "id_modalidad": sol["id_modalidad"]})
        if not fila or fila["total"] == 0 or fila["completados"] < fila["total"]:
            return False, "Falta checklist de instancia 1 completo"
        return True, None

    if gate_code == "calculo_operativo":
        if not _existe(db, """
            SELECT 1 FROM rida.plan_asignacion
            WHERE id_solicitud = :id AND modo = 'confirmado' AND estado = 'vigente'
        """, {"id": id_solicitud}):
            return False, "Falta plan de asignación confirmado"
        return True, None

    if gate_code == "plan_asignacion_vigente":
        if not _existe(db, """
            SELECT 1 FROM rida.plan_asignacion
            WHERE id_solicitud = :id AND modo = 'confirmado' AND estado = 'vigente'
        """, {"id": id_solicitud}):
            return False, "Falta plan de asignación vigente (POST /expedientes/{id}/asignacion/confirmar)"
        return True, None

    if gate_code == "necesidades_persistidas":
        if not _existe(db, """
            SELECT 1
            FROM rida.necesidad n
            JOIN rida.familia f ON f.id_familia = n.id_familia
            JOIN rida.formulario_rida fr ON fr.id_formulario = f.id_formulario
            WHERE fr.id_evento_rida = :id_evento
        """, {"id_evento": id_evento}):
            return False, "Faltan necesidades registradas para el evento"
        return True, None

    if gate_code == "orden_despacho":
        if not _existe(db, """
            SELECT 1 FROM rida.entrega e
            WHERE e.id_solicitud = :id AND e.tipo = 'AYUDA_HUMANITARIA'
        """, {"id": id_solicitud}):
            return False, "Falta orden/PECOSA de ayuda humanitaria"
        return True, None

    if gate_code in ("despacho_registrado", "dispatch_registrado"):
        if not _existe(db, """
            SELECT 1 FROM rida.entrega e
            WHERE e.id_solicitud = :id AND e.estado_despacho = 'DESPACHADA'
              AND EXISTS (
                  SELECT 1 FROM rida.almacen_movimiento m
                  WHERE m.referencia_tipo = 'PECOSA' AND m.referencia_id = e.id_entrega
                    AND m.tipo_movimiento = 'SALIDA'
              )
        """, {"id": id_solicitud}):
            return False, "Falta despacho registrado con descuento de stock"
        return True, None

    if gate_code == "acta_recepcion":
        if not _existe(db, """
            SELECT 1 FROM rida.acta_entrega ae
            JOIN rida.entrega e ON e.id_entrega = ae.id_entrega
            WHERE e.id_solicitud = :id AND ae.tipo IN ('ACTA_ENTREGA', 'ACTA_ENTREGA_MUNICIPIO', 'ACTA_RECEPCION_UMEE')
        """, {"id": id_solicitud}):
            return False, "Falta acta de recepción/entrega"
        return True, None

    if gate_code == "pecosa_creada":
        if not _existe(db, """
            SELECT 1 FROM rida.entrega e
            WHERE e.id_solicitud = :id AND e.tipo = 'INSUMOS_REHABILITACION'
        """, {"id": id_solicitud}):
            return False, "Falta PECOSA de rehabilitación"
        return True, None

    if gate_code == "carpeta_descargo":
        if not _existe(db, """
            SELECT 1 FROM rida.acta_entrega ae
            JOIN rida.entrega e ON e.id_entrega = ae.id_entrega
            WHERE e.id_solicitud = :id AND ae.tipo = 'ACTA_DESCARGO'
        """, {"id": id_solicitud}):
            return False, "Falta acta/descargo de rehabilitación"
        return True, None

    if gate_code == "requerimiento_umee":
        if not _existe(db, """
            SELECT 1 FROM rida.requerimiento_umee WHERE id_solicitud = :id
        """, {"id": id_solicitud}):
            return False, "Falta requerimiento UMEE"
        return True, None

    if gate_code == "factibilidad_umee":
        if not _existe(db, """
            SELECT 1 FROM rida.almacen_solicitud WHERE id_solicitud = :id
        """, {"id": id_solicitud}):
            return False, "Falta solicitud de salida/factibilidad"
        return True, None

    return True, None


def _validar_gate(db, motor_code: str, nivel: str, id_solicitud: int, sol: dict, user: dict, gate_code: str | None):
    if not gate_code:
        return
    if user.get("id_rol") in (1, 2):
        return
    cumple, faltante = gate_estado(db, id_solicitud, sol, gate_code)
    if not cumple:
        raise HTTPException(status_code=409, detail=f"Gate no cumplido: {faltante}")


def iniciar_motor(db: Session, id_solicitud: int, motor_code: str, user: dict):
    from ..rida.solicitudes import service as sol_service
    sol = sol_service.obtener_solicitud(db, id_solicitud)
    if not sol:
        raise HTTPException(status_code=404, detail="Solicitud no encontrada")
    _validar_scope(db, user, id_solicitud)
    if sol["etapa"] != "ENVIADA":
        raise HTTPException(status_code=409, detail="La solicitud no esta en etapa ENVIADA")

    wf = _workflow(db, motor_code)
    # Limpieza idempotente por si se reinicia.
    db.execute(text("DELETE FROM rida.workflow_aprobacion WHERE id_solicitud = :id"), {"id": id_solicitud})
    niveles = _niveles(db, wf["id_workflow"])
    for n in niveles:
        db.execute(text("""
            INSERT INTO rida.workflow_aprobacion (id_solicitud, id_workflow, nivel, estado)
            VALUES (:id, :w, :nivel, 'pendiente')
        """), {"id": id_solicitud, "w": wf["id_workflow"], "nivel": n["nivel"]})
    db.execute(text("UPDATE rida.solicitud SET etapa = 'EN_APROBACION' WHERE id_solicitud = :id"), {"id": id_solicitud})
    from ..rida.solicitudes import service as _sol_service
    _sol_service.registrar_evento(
        db, id_solicitud, motor=motor_code, accion="INICIAR_MOTOR",
        estado_resultante="EN_APROBACION", id_usuario=user["id_usuario"],
        paso_orden=1, tipo_evento="MOTOR_INICIADO",
        metadata={"motor": motor_code}, paso_nombre=motor_code)
    db.commit()
    return obtener_aprobacion(db, id_solicitud, motor_code, user)


def obtener_aprobacion(db: Session, id_solicitud: int, motor_code: str, user: dict):
    from ..rida.solicitudes import service as sol_service
    sol = sol_service.obtener_solicitud(db, id_solicitud)
    if not sol:
        raise HTTPException(status_code=404, detail="Solicitud no encontrada")
    _validar_scope(db, user, id_solicitud)

    wf = _workflow(db, motor_code)
    niveles = _niveles(db, wf["id_workflow"])
    cadena = [n["nivel"] for n in niveles]
    rows = _rows(db, """
        SELECT nivel, estado, observacion, por, fecha, id_usuario_devolucion, fecha_devolucion
        FROM rida.workflow_aprobacion
        WHERE id_solicitud = :id
    """, {"id": id_solicitud})
    by_nivel = {r["nivel"]: r for r in rows}

    # estado global derivado
    estado_global = None
    if rows:
        for n in cadena:
            st = (by_nivel.get(n) or {}).get("estado") or "pendiente"
            if st == "observado":
                estado_global = "OBSERVADA"
                break
            if st != "aprobado":
                estado_global = n.upper()
                break
        else:
            estado_global = "CERRADA"

    primer_no_aprobado = None
    for n in cadena:
        if (by_nivel.get(n) or {}).get("estado") != "aprobado":
            primer_no_aprobado = n
            break

    aprobaciones = {}
    rol = user.get("id_rol")
    is_admin = rol in (1, 2)
    for n in niveles:
        r = by_nivel.get(n["nivel"]) or {}
        estado = r.get("estado") or "pendiente"
        puede_aprobar = False
        puede_devolver = False
        es_mio = rol in (n["roles"] or []) or is_admin
        if primer_no_aprobado == n["nivel"] and es_mio and sol["etapa"] == (n["etapa_exigida"] or sol["etapa"]):
            puede_aprobar = True
        if n["orden"] > 1 and primer_no_aprobado == n["nivel"] and es_mio:
            nivel_prev = niveles[n["orden"] - 2]["nivel"]
            if (by_nivel.get(nivel_prev) or {}).get("estado") == "aprobado":
                puede_devolver = True
        aprobaciones[n["nivel"]] = {
            "nivel": n["nivel"],
            "orden": n["orden"],
            "estado": estado,
            "observacion": r.get("observacion"),
            "por": r.get("por"),
            "fecha": r.get("fecha"),
            "roles": n["roles"] or [],
            "alcance": n["alcance"],
            "puede_aprobar": puede_aprobar,
            "puede_devolver": puede_devolver,
            "es_mio": es_mio,
        }

    return {
        "id_solicitud": id_solicitud,
        "motor": motor_code,
        "etapa": sol["etapa"],
        "cadena": cadena,
        "estado_global": estado_global,
        "aprobaciones": aprobaciones,
    }


def aprobar_nivel(db: Session, id_solicitud: int, motor_code: str, nivel: str, user: dict, observacion: str | None = None):
    from ..rida.solicitudes import service as sol_service
    sol = sol_service.obtener_solicitud(db, id_solicitud)
    if not sol:
        raise HTTPException(status_code=404, detail="Solicitud no encontrada")
    _validar_scope(db, user, id_solicitud)

    wf = _workflow(db, motor_code)
    niveles = _niveles(db, wf["id_workflow"])
    by_code = {n["nivel"]: n for n in niveles}
    if nivel not in by_code:
        raise HTTPException(status_code=400, detail="Nivel no pertenece al workflow")

    ninfo = by_code[nivel]
    rol = user.get("id_rol")
    if rol not in (ninfo["roles"] or []) and rol not in (1, 2):
        raise HTTPException(status_code=403, detail="Rol sin permiso para este nivel")

    rows = _rows(db, """
        SELECT nivel, estado FROM rida.workflow_aprobacion WHERE id_solicitud = :id
    """, {"id": id_solicitud})
    by_estado = {r["nivel"]: r["estado"] for r in rows}
    cadena = [n["nivel"] for n in niveles]
    primer = None
    for n in cadena:
        if by_estado.get(n) != "aprobado":
            primer = n
            break
    if primer != nivel:
        raise HTTPException(status_code=409, detail="Secuencia estricta: no es el nivel accionable")

    if sol["etapa"] != (ninfo["etapa_exigida"] or sol["etapa"]):
        raise HTTPException(status_code=409, detail="Etapa no valida para este nivel")

    _validar_gate(db, motor_code, nivel, id_solicitud, sol, user, ninfo.get("gate_code"))

    db.execute(text("""
        UPDATE rida.workflow_aprobacion
        SET estado = 'aprobado', por = :u, fecha = CURRENT_TIMESTAMP, observacion = :obs
        WHERE id_solicitud = :id AND nivel = :nivel
    """), {"id": id_solicitud, "nivel": nivel, "u": user["id_usuario"], "obs": observacion})

    if ninfo.get("etapa_resultante"):
        db.execute(text("UPDATE rida.solicitud SET etapa = :e WHERE id_solicitud = :id"),
                   {"e": ninfo["etapa_resultante"], "id": id_solicitud})

    from ..rida.solicitudes import service as _sol_service
    _sol_service.registrar_evento(
        db, id_solicitud, motor=motor_code, nivel=nivel, accion="APROBAR",
        estado_resultante=ninfo.get("etapa_resultante") or sol["etapa"],
        id_usuario=user["id_usuario"], paso_orden=ninfo["orden"],
        tipo_evento="NIVEL_APROBADO",
        metadata={"nivel": nivel, "observacion": observacion})
    db.commit()
    return obtener_aprobacion(db, id_solicitud, motor_code, user)


def devolver_nivel(db: Session, id_solicitud: int, motor_code: str, nivel: str, motivo: str, user: dict):
    from ..rida.solicitudes import service as sol_service
    sol = sol_service.obtener_solicitud(db, id_solicitud)
    if not sol:
        raise HTTPException(status_code=404, detail="Solicitud no encontrada")
    _validar_scope(db, user, id_solicitud)

    if not motivo or len(motivo.strip()) < OBS_MIN:
        raise HTTPException(status_code=422, detail=f"observacion debe tener al menos {OBS_MIN} caracteres")

    wf = _workflow(db, motor_code)
    niveles = _niveles(db, wf["id_workflow"])
    by_code = {n["nivel"]: n for n in niveles}
    if nivel not in by_code:
        raise HTTPException(status_code=400, detail="Nivel no pertenece al workflow")

    ninfo = by_code[nivel]
    if ninfo["orden"] <= 1:
        raise HTTPException(status_code=400, detail="No se puede devolver desde el primer nivel")

    rol = user.get("id_rol")
    if rol not in (ninfo["roles"] or []) and rol not in (1, 2):
        raise HTTPException(status_code=403, detail="Rol sin permiso para este nivel")

    cadena = [n["nivel"] for n in niveles]
    primer = None
    rows = _rows(db, "SELECT nivel, estado FROM rida.workflow_aprobacion WHERE id_solicitud = :id", {"id": id_solicitud})
    by_estado = {r["nivel"]: r["estado"] for r in rows}
    for n in cadena:
        if by_estado.get(n) != "aprobado":
            primer = n
            break
    if primer != nivel:
        raise HTTPException(status_code=409, detail="Secuencia estricta: no es el nivel accionable")

    nivel_prev = niveles[ninfo["orden"] - 2]["nivel"]
    if by_estado.get(nivel_prev) != "aprobado":
        raise HTTPException(status_code=409, detail="El nivel anterior no esta aprobado")

    db.execute(text("""
        UPDATE rida.workflow_aprobacion
        SET estado = 'observado', observacion = :obs, id_usuario_devolucion = :u, fecha_devolucion = CURRENT_TIMESTAMP
        WHERE id_solicitud = :id AND nivel = :nivel
    """), {"id": id_solicitud, "nivel": nivel_prev, "obs": motivo.strip(), "u": user["id_usuario"]})
    db.execute(text("""
        UPDATE rida.workflow_aprobacion
        SET estado = 'espera_correccion'
        WHERE id_solicitud = :id AND nivel = :nivel
    """), {"id": id_solicitud, "nivel": nivel})

    etapa_previa = by_code[nivel_prev]["etapa_exigida"] or sol["etapa"]
    db.execute(text("UPDATE rida.solicitud SET etapa = :e WHERE id_solicitud = :id"),
               {"e": etapa_previa, "id": id_solicitud})

    from ..rida.solicitudes import service as _sol_service
    _sol_service.registrar_evento(
        db, id_solicitud, motor=motor_code, nivel=nivel_prev, accion="DEVOLVER",
        estado_resultante=etapa_previa, observaciones=motivo.strip(),
        id_usuario=user["id_usuario"], paso_orden=ninfo["orden"],
        tipo_evento="NIVEL_DEVUELTO",
        metadata={"nivel_devuelto": nivel, "nivel_observado": nivel_prev})
    db.commit()
    return obtener_aprobacion(db, id_solicitud, motor_code, user)


def rechazar_solicitud(db: Session, id_solicitud: int, motor_code: str, motivo: str, user: dict):
    from ..rida.solicitudes import service as sol_service
    sol = sol_service.obtener_solicitud(db, id_solicitud)
    if not sol:
        raise HTTPException(status_code=404, detail="Solicitud no encontrada")
    _validar_scope(db, user, id_solicitud)
    if sol["etapa"] not in ("ENVIADA", "EN_APROBACION"):
        raise HTTPException(status_code=409, detail="La solicitud no puede rechazarse en esta etapa")
    db.execute(text("UPDATE rida.solicitud SET etapa = 'RECHAZADA' WHERE id_solicitud = :id"), {"id": id_solicitud})
    from ..rida.solicitudes import service as _sol_service
    _sol_service.registrar_evento(
        db, id_solicitud, motor=motor_code, accion="RECHAZAR",
        estado_resultante="RECHAZADA", observaciones=(motivo or "").strip(),
        id_usuario=user["id_usuario"], paso_orden=None,
        tipo_evento="SOLICITUD_RECHAZADA",
        metadata={"motor": motor_code})
    db.commit()
    return sol_service.obtener_solicitud(db, id_solicitud)

MODALIDAD_MOTOR = {
    1: "AYUDA_HUMANITARIA",
    2: "RESPUESTA_INMEDIATA",
    3: "REHABILITACION_INSUMOS",
}


def motor_code_por_modalidad(id_modalidad):
    return MODALIDAD_MOTOR.get(id_modalidad)


def _niveles_de_solicitud(db, id_solicitud, motor_code):
    from sqlalchemy import text
    if not motor_code:
        return {}, []
    wf = _workflow(db, motor_code)
    niveles = _niveles(db, wf["id_workflow"])
    cadena = [n["nivel"] for n in niveles]
    rows = _rows(db, """
        SELECT nivel, estado, observacion, por, fecha, id_usuario_devolucion, fecha_devolucion
        FROM rida.workflow_aprobacion
        WHERE id_solicitud = :id
    """, {"id": id_solicitud})
    by_nivel = {r["nivel"]: r for r in rows}
    return by_nivel, niveles, cadena, wf


def estado_global_proceso(db, id_solicitud, motor_code, etapa):
    if etapa == "RECHAZADA":
        return "RECHAZADA"
    if etapa == "CERRADA":
        return "CERRADA"
    if not motor_code:
        return etapa
    by_nivel, niveles, cadena, wf = _niveles_de_solicitud(db, id_solicitud, motor_code)
    estado_global = None
    if by_nivel:
        for n in cadena:
            st = (by_nivel.get(n) or {}).get("estado") or "pendiente"
            if st == "observado":
                estado_global = "OBSERVADA"
                break
            if st != "aprobado":
                estado_global = n.upper()
                break
        else:
            estado_global = "CERRADA"
    return estado_global


def nivel_accionable(db, id_solicitud, motor_code, etapa):
    if not motor_code:
        return None, None, None
    by_nivel, niveles, cadena, wf = _niveles_de_solicitud(db, id_solicitud, motor_code)
    primer = None
    for n in cadena:
        if (by_nivel.get(n) or {}).get("estado") != "aprobado":
            primer = n
            break
    if not primer:
        return None, None, None
    ninfo = next((n for n in niveles if n["nivel"] == primer), None)
    fila = by_nivel.get(primer) or {}
    return primer, ninfo, fila
