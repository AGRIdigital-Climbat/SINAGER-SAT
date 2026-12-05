import hashlib
import json
import re
import unicodedata
import uuid
from datetime import datetime
from pathlib import Path
from typing import Any, Literal, Optional

from sqlalchemy import text
from sqlalchemy.orm import Session

from ..config import settings
from ..upload import detect_image_ext


class AlmacenesService:
    def __init__(self, db: Session):
        self.db = db

    def _es_admin(self, usuario: dict) -> bool:
        rol = usuario.get("id_rol")
        return rol in (1, 2)

    def _es_superadmin(self, usuario: dict) -> bool:
        return usuario.get("id_rol") == 1

    def _es_videci_nacional(self, usuario: dict) -> bool:
        rol = usuario.get("id_rol")
        return rol in (1, 2)  # VIDECI nacional / admin

    def _puede_escribir_almacenes(self, usuario: dict) -> bool:
        rol = usuario.get("id_rol")
        if rol == 1:
            return False  # Superadmin solo lectura (según regla solicitada)
        if rol in (2, 14):
            return True
        if rol == 6:
            return True  # UGR municipio: gestión dentro de su alcance
        if rol in (7,):
            return True
        return False

    def _check_scope_almacen(self, usuario: dict, almacen: dict, *, write: bool = False):
        if self._es_admin(usuario):
            return
        rol = usuario.get("id_rol")
        if write and rol == 1:
            raise Exception("Superadmin solo tiene acceso de lectura")
        if rol == 6:
            u_mun = usuario.get("id_municipio")
            if u_mun and almacen.get("id_municipio") and int(almacen["id_municipio"]) != int(u_mun):
                raise Exception("El almacén está fuera de su municipio (UGR)")
            return
        if rol == 14:
            u_mun = usuario.get("id_municipio")
            u_dep = usuario.get("id_departamento")
            if u_mun and almacen.get("id_municipio") and int(almacen["id_municipio"]) != int(u_mun):
                raise Exception("El almacén está fuera de su territorio")
            if u_dep and almacen.get("id_departamento") and int(almacen["id_departamento"]) != int(u_dep):
                raise Exception("El almacén está fuera de su territorio")
            return
        # Otros roles con contexto territorial
        u_mun = usuario.get("id_municipio")
        u_dep = usuario.get("id_departamento")
        if u_mun and almacen.get("id_municipio") and int(almacen["id_municipio"]) != int(u_mun):
            raise Exception("El almacén está fuera de su municipio")
        if u_dep and almacen.get("id_departamento") and int(almacen["id_departamento"]) != int(u_dep):
            raise Exception("El almacén está fuera de su departamento")

    def _get_almacen_or_404(self, id_almacen: int, usuario: dict, *, write: bool = False) -> dict:
        alm = self.obtener_almacen(id_almacen)
        if not alm:
            raise Exception("Almacén no encontrado")
        self._check_scope_almacen(usuario, alm, write=write)
        return alm

    def _first(self, sql: str, params: dict = None):
        row = self.db.execute(text(sql), params or {}).mappings().first()
        return dict(row) if row else None

    def _all(self, sql: str, params: dict = None):
        return [dict(r) for r in self.db.execute(text(sql), params or {}).mappings().all()]

    def _page_params(self, params: dict, limit: int, skip: int, todos: bool) -> tuple[str, dict]:
        page = "" if todos else " LIMIT :limit OFFSET :skip"
        qp = {**params} if todos else {**params, "limit": limit, "skip": skip}
        return page, qp

    def _order_by(self, value: Optional[str], allowed: dict, default: str) -> str:
        if not value:
            return default
        key = str(value).strip().lower()
        return allowed.get(key, default)

    def _parse_date(self, value: Any) -> Any:
        if value is None or value == "":
            return None
        if hasattr(value, "isoformat") and not isinstance(value, str):
            try:
                return value.isoformat()
            except Exception:
                return value
        return str(value)

    def _sql_dt(self, name: str, value: Any) -> tuple[str, Any]:
        """Devuelve (expresion_sql, valor) evitando :: en bind params de SQLAlchemy text()."""
        v = self._parse_date(value)
        if isinstance(v, str) and len(v) == 10:
            return f"CAST(:{name} AS date)", v
        return f"CAST(:{name} AS timestamp)", v

    def _normaliza_ci(self, valor: Optional[str]) -> str:
        return "".join(re.findall(r"\d+", valor or ""))

    def _sin_acentos(self, valor: Optional[str]) -> str:
        texto = str(valor or "").casefold().strip()
        texto = unicodedata.normalize("NFKD", texto)
        return "".join(c for c in texto if not unicodedata.combining(c))

    def _tokens(self, valor: Optional[str]) -> set[str]:
        return {t for t in self._sin_acentos(valor).split() if len(t) > 2}

    def _nombre_coincide(self, payload: Optional[str], db_nombre: Optional[str], db_apellido: Optional[str]) -> bool:
        payload_tokens = self._tokens(payload)
        db_tokens = self._tokens(f"{db_nombre or ''} {db_apellido or ''}")
        if not payload_tokens or not db_tokens:
            return False
        return bool(payload_tokens & db_tokens) and payload_tokens.issubset(db_tokens)

    def _valida_usuario(self, id_usuario: Optional[int], usuario_actual: dict):
        if not id_usuario:
            return usuario_actual.get("id_usuario")
        ok = self._first(
            "SELECT 1 AS ok FROM usuarios.usuario WHERE id_usuario = :id AND COALESCE(activo, TRUE) = TRUE",
            {"id": id_usuario},
        )
        if not ok:
            raise Exception(f"Usuario responsable no válido: {id_usuario}")
        return id_usuario

    def _valida_documento_repos(self, id_documento: Optional[int]):
        if not id_documento:
            return None
        ok = self._first(
            "SELECT 1 AS ok FROM repositorio.documentos WHERE id_documento = :id AND activo = TRUE",
            {"id": id_documento},
        )
        if not ok:
            raise Exception(f"Documento no válido: {id_documento}")
        return id_documento

    def _resolve_codigo_familia(self, familia: dict, codigo_familia: Optional[str]) -> str:
        candidates = {
            str(familia.get("id_familia_off") or ""),
            str(familia.get("uuid_familia") or ""),
            f"FAM-{familia.get('id_familia')}",
        }
        codigo = (codigo_familia or "").strip()
        if not codigo:
            return next((c for c in candidates if c), f"FAM-{familia['id_familia']}")
        if codigo not in candidates:
            raise Exception(
                f"codigo_familia no coincide con la familia: {codigo} "
                f"(valores válidos: {', '.join(sorted(x for x in candidates if x))})"
            )
        return codigo

    def _valida_familia_en_solicitud(self, id_familia: int, id_evento_rida: int, codigo_familia: Optional[str]):
        familia = self._first(
            """
            SELECT f.id_familia, f.id_familia_off, f.uuid_familia, fr.id_evento_rida
            FROM rida.familia f
            JOIN rida.formulario_rida fr ON fr.id_formulario = f.id_formulario
            WHERE f.id_familia = :id
            """,
            {"id": id_familia},
        )
        if not familia:
            raise Exception("La familia no existe en rida.familia")
        if familia["id_evento_rida"] != id_evento_rida:
            raise Exception("La familia no pertenece al evento de la solicitud/PECOSA")
        codigo = self._resolve_codigo_familia(familia, codigo_familia)
        return familia, codigo

    def _valida_beneficiario(self, id_familia: int, ci: str, nombre: str):
        ci_norm = self._normaliza_ci(ci)
        if not ci_norm:
            raise Exception("CI no válido")
        jefe = self._first(
            """
            SELECT id_integrante, es_jefe, nombre, apellido,
                   COALESCE(NULLIF(numero_documento, ''), NULLIF(numero_ci, '')) AS documento
            FROM rida.integrante
            WHERE id_familia = :familia
              AND es_jefe = TRUE
              AND COALESCE(NULLIF(numero_documento, ''), NULLIF(numero_ci, '')) ~ :ci
            LIMIT 1
            """,
            {"familia": id_familia, "ci": ci_norm},
        ) or self._first(
            """
            SELECT id_integrante, es_jefe, nombre, apellido,
                   COALESCE(NULLIF(numero_documento, ''), NULLIF(numero_ci, '')) AS documento
            FROM rida.integrante
            WHERE id_familia = :familia
              AND COALESCE(NULLIF(numero_documento, ''), NULLIF(numero_ci, '')) ~ :ci
            ORDER BY es_jefe DESC NULLS LAST, id_integrante
            LIMIT 1
            """,
            {"familia": id_familia, "ci": ci_norm},
        )
        if not jefe:
            raise Exception(f"No existe un integrante de la familia con CI {ci}")
        if not self._nombre_coincide(nombre, jefe.get("nombre"), jefe.get("apellido")):
            raise Exception(
                f"El nombre no coincide con el beneficiario registrado para el CI {ci}"
            )
        return jefe

    def _obt_entrega_contexto(self, id_entrega: int, usuario: dict) -> dict:
        ent = self._first(
            """
            SELECT e.id_entrega, e.id_solicitud, e.tipo, e.estado, e.estado_despacho, e.nro_orden,
                   s.id_evento_rida, COALESCE(s.id_municipio, e.id_almacen) AS id_municipio,
                   s.id_departamento
            FROM rida.entrega e
            LEFT JOIN rida.solicitud s ON s.id_solicitud = e.id_solicitud
            WHERE e.id_entrega = :id
            """,
            {"id": id_entrega},
        )
        if not ent:
            raise Exception("PECOSA no encontrada")
        if not self._es_admin(usuario):
            if usuario.get("id_municipio") and ent.get("id_municipio") and ent["id_municipio"] != usuario["id_municipio"]:
                raise Exception("La PECOSA está fuera de su municipio")
            if usuario.get("id_departamento") and ent.get("id_departamento") and ent["id_departamento"] != usuario["id_departamento"]:
                raise Exception("La PECOSA está fuera de su departamento")
        return ent

    def _ext_archivo_evidencia(self, filename: str, mime: Optional[str], contents: bytes) -> tuple[str, str]:
        ext = detect_image_ext(contents)
        if ext:
            return ext, "image/jpeg" if ext == ".jpg" else f"image/{ext[1:]}"
        if contents[:4] == b"%PDF" or (mime or "").lower() == "application/pdf" or filename.lower().endswith(".pdf"):
            return ".pdf", "application/pdf"
        raise Exception("Archivo no soportado. Use JPG, PNG, WEBP, HEIC/HEIF, AVIF o PDF")

    def _guardar_evidencia_file(self, *, contents: bytes, filename: str, mime: Optional[str],
                                id_municipio: Optional[int]) -> tuple[str, str, int, str]:
        if not contents:
            raise Exception("El archivo está vacío")
        if len(contents) > 10 * 1024 * 1024:
            raise Exception("El archivo excede 10 MB")
        ext, real_mime = self._ext_archivo_evidencia(filename or "", mime, contents)
        codigo_ine = "general"
        if id_municipio:
            row = self._first("SELECT codigo_ine FROM shared.municipio WHERE id = :id", {"id": id_municipio})
            codigo_ine = str(row["codigo_ine"]) if row and row.get("codigo_ine") else "general"
        uid = uuid.uuid4().hex
        subfolder = Path("almacenes") / "entregas" / codigo_ine
        upload_dir = Path(settings.UPLOAD_DIR) / subfolder
        try:
            upload_dir.mkdir(parents=True, exist_ok=True)
        except (PermissionError, OSError) as e:
            raise Exception(f"Sin permisos para crear carpeta de subida: {upload_dir} ({e})")
        stored_name = f"evidencia_{uid}{ext}"
        path = upload_dir / stored_name
        try:
            path.write_bytes(contents)
        except (PermissionError, OSError) as e:
            raise Exception(f"Sin permisos para escribir archivo: {path} ({e})")
        sha = hashlib.sha256(contents).hexdigest()
        return f"/uploads/{subfolder.as_posix()}/{stored_name}", real_mime, len(contents), sha

    def _vincular_evidencias_pendientes(self, id_entrega_beneficiario: int, local_uuid: Optional[uuid.UUID], id_entrega: int) -> int:
        if not local_uuid:
            return 0
        result = self.db.execute(
            text("""
                UPDATE rida.entrega_evidencia
                SET id_entrega_beneficiario = :eb,
                    id_entrega = :entrega,
                    sincronizado_en = CASE WHEN id_documento_servidor IS NOT NULL THEN COALESCE(sincronizado_en, NOW()) ELSE sincronizado_en END,
                    sync_status = CASE WHEN id_documento_servidor IS NOT NULL THEN 'SINCRONIZADO' ELSE sync_status END
                WHERE local_uuid_entrega = :local
                  AND id_entrega_beneficiario IS NULL
            """),
            {"eb": id_entrega_beneficiario, "entrega": id_entrega, "local": local_uuid},
        )
        return result.rowcount or 0

    def listar_almacenes(self, usuario: dict, limit: int = 100, skip: int = 0, todos: bool = False,
                         nivel: Optional[str] = None, estado: Optional[str] = None, q: Optional[str] = None,
                         id_municipio: Optional[int] = None, id_departamento: Optional[int] = None,
                         id_responsable_operativo: Optional[int] = None, order_by: Optional[str] = None) -> tuple[list, int]:
        where = ["1=1"]
        p: dict[str, Any] = {}
        # Fase 1: por defecto solo municipal (puede sobreescribirse explícitamente)
        if not nivel:
            nivel = "municipal"
        if not self._es_admin(usuario):
            rol = usuario.get("id_rol")
            if rol == 6 and usuario.get("id_municipio"):
                where.append("a.id_municipio = :um")
                p["um"] = usuario["id_municipio"]
            elif rol == 14:
                if usuario.get("id_municipio"):
                    where.append("a.id_municipio = :um")
                    p["um"] = usuario["id_municipio"]
                elif usuario.get("id_departamento"):
                    where.append("a.id_departamento = :ud")
                    p["ud"] = usuario["id_departamento"]
            else:
                if usuario.get("id_municipio"):
                    where.append("a.id_municipio = :um")
                    p["um"] = usuario["id_municipio"]
                elif usuario.get("id_departamento"):
                    where.append("a.id_departamento = :ud")
                    p["ud"] = usuario["id_departamento"]
        if nivel:
            where.append("a.nivel = :nivel")
            p["nivel"] = nivel
        if estado:
            where.append("a.estado = :estado")
            p["estado"] = estado
        if q:
            where.append("(LOWER(a.nombre) LIKE LOWER(:q) OR LOWER(COALESCE(a.codigo,'')) LIKE LOWER(:q) OR LOWER(COALESCE(a.direccion,'')) LIKE LOWER(:q))")
            p["q"] = f"%{q}%"
        if id_municipio:
            where.append("a.id_municipio = :id_municipio")
            p["id_municipio"] = id_municipio
        if id_departamento:
            where.append("a.id_departamento = :id_departamento")
            p["id_departamento"] = id_departamento
        if id_responsable_operativo:
            where.append("a.id_responsable_operativo = :id_responsable_operativo")
            p["id_responsable_operativo"] = id_responsable_operativo

        w = " AND ".join(where)
        order = self._order_by(order_by, {
            "reciente": "a.fecha_creacion DESC NULLS LAST, a.id_almacen DESC",
            "nombre_asc": "a.nombre ASC, a.id_almacen DESC",
            "nombre_desc": "a.nombre DESC, a.id_almacen DESC",
            "codigo_asc": "a.codigo ASC, a.id_almacen DESC",
        }, "a.fecha_creacion DESC NULLS LAST, a.id_almacen DESC")
        total = self.db.execute(text(f"SELECT COUNT(*) AS total FROM rida.almacen a WHERE {w}"), p).scalar() or 0
        page, qp = self._page_params(p, limit, skip, todos)
        sql = f"SELECT a.* FROM rida.almacen a WHERE {w} ORDER BY {order} {page}"
        rows = self.db.execute(text(sql), qp).mappings().all()
        return [dict(r) for r in rows], int(total)

    def obtener_almacen(self, id_almacen: int) -> dict:
        row = self.db.execute(text("SELECT * FROM rida.almacen WHERE id_almacen = :id"), {"id": id_almacen}).mappings().first()
        return dict(row) if row else None

    def crear_almacen(self, data: dict, usuario: dict) -> dict:
        self._get_almacen_or_404  # no-op reference guard
        if not self._puede_escribir_almacenes(usuario):
            raise Exception("No autorizado para crear almacenes")
        rol = usuario.get("id_rol")
        if rol == 6:
            u_mun = usuario.get("id_municipio")
            if not u_mun:
                raise Exception("Usuario UGR sin municipio asignado")
            data["id_municipio"] = u_mun
            if data.get("nivel") == "municipal" and data.get("id_municipio") and int(data["id_municipio"]) != int(u_mun):
                raise Exception("UGR solo puede crear almacenes de su municipio")
        if data.get("nivel") and data.get("nivel") != "municipal":
            raise Exception("Fase 1: solo se permiten almacenes de nivel municipal")
        data.setdefault("nivel", "municipal")
        maxid = self.db.execute(text("SELECT COALESCE(MAX(id_almacen),0)+1 FROM rida.almacen")).scalar()
        codigo = data.get("codigo") or f"ALM-{datetime.now().year}-{maxid:06d}"
        sql = text("""
            INSERT INTO rida.almacen (codigo,nombre,descripcion,nivel,id_municipio,id_departamento,direccion,lat,lon,capacidad_m2,estado,id_responsable_operativo,creado_por,fecha_creacion,fecha_modificacion)
            VALUES (:codigo,:nombre,:descripcion,:nivel,:id_municipio,:id_departamento,:direccion,:lat,:lon,:capacidad_m2,:estado,:id_responsable_operativo,:creado_por,NOW(),NOW())
            RETURNING *
        """)
        row = self.db.execute(sql, {**data, "codigo": codigo, "creado_por": usuario.get("id_usuario")}).mappings().first()
        self.db.commit()
        return dict(row)

    def actualizar_almacen(self, id_almacen: int, data: dict, usuario: dict) -> dict:
        if not self._puede_escribir_almacenes(usuario):
            raise Exception("No autorizado para modificar almacenes")
        self._get_almacen_or_404(id_almacen, usuario, write=True)
        data = {k: v for k, v in data.items() if v is not None}
        if data.get("nivel") and data.get("nivel") != "municipal":
            raise Exception("Fase 1: solo se permiten almacenes de nivel municipal")
        rol = usuario.get("id_rol")
        if rol == 6:
            u_mun = usuario.get("id_municipio")
            if u_mun and "id_municipio" in data and data["id_municipio"] and int(data["id_municipio"]) != int(u_mun):
                raise Exception("UGR solo puede gestionar almacenes de su municipio")
        if not data:
            return self.obtener_almacen(id_almacen)
        sets = ", ".join([f"{k}=:{k}" for k in data.keys()])
        sql = text(f"UPDATE rida.almacen SET {sets}, fecha_modificacion=NOW() WHERE id_almacen=:id_almacen RETURNING *")
        row = self.db.execute(sql, {**data, "id_almacen": id_almacen}).mappings().first()
        self.db.commit()
        return dict(row) if row else None

    def eliminar_almacen(self, id_almacen: int, usuario: dict) -> bool:
        if not self._puede_escribir_almacenes(usuario):
            raise Exception("No autorizado para eliminar almacenes")
        self._get_almacen_or_404(id_almacen, usuario, write=True)
        deps = self._first("""
            SELECT
              (SELECT COUNT(*) FROM rida.almacen_stock WHERE id_almacen=:id) AS stock,
              (SELECT COUNT(*) FROM rida.almacen_movimiento WHERE id_almacen=:id) AS movimientos,
              (SELECT COUNT(*) FROM rida.almacen_entrada WHERE id_almacen=:id) AS entradas,
              (SELECT COUNT(*) FROM rida.entrega WHERE id_almacen=:id) AS salidas,
              (SELECT COUNT(*) FROM rida.almacen_solicitud WHERE id_almacen=:id) AS solicitudes
        """, {"id": id_almacen}) or {}
        bloqueos = {k: int(v or 0) for k, v in deps.items() if int(v or 0) > 0}
        if bloqueos:
            detalle = ", ".join(f"{k}={v}" for k, v in bloqueos.items())
            raise Exception(f"CONFLICTO: No se puede eliminar el almacén porque tiene registros asociados ({detalle}). Solo se puede eliminar si está vacío; si ya fue usado, cámbielo a INACTIVO.")
        res = self.db.execute(text("DELETE FROM rida.almacen WHERE id_almacen=:id"), {"id": id_almacen})
        self.db.commit()
        return res.rowcount > 0

    # Solicitudes
    def crear_solicitud_salida(self, id_almacen: int, data: dict, usuario: dict) -> dict:
        self._get_almacen_or_404(id_almacen, usuario, write=True)
        if not self._puede_escribir_almacenes(usuario):
            raise Exception("No autorizado para crear solicitudes de salida")
        if not (data.get("motivo") or "").strip():
            raise Exception("motivo es obligatorio")
        if not data.get("detalle"):
            raise Exception("Debe incluir al menos un artículo en detalle")
        maxid = self.db.execute(text("SELECT COALESCE(MAX(id_solicitud_salida),0)+1 FROM rida.almacen_solicitud")).scalar()
        nro = f"SOL-SAL-{datetime.now().year}-{maxid:06d}"
        fecha_sol = data.get("fecha_solicitud")
        sql = text("""
            INSERT INTO rida.almacen_solicitud (nro_solicitud,id_solicitud,id_almacen,id_municipio,id_departamento,tipo,motivo,id_usuario_solicita,estado,observaciones,fecha_solicitud)
            VALUES (:nro_solicitud,:id_solicitud,:id_almacen,:id_municipio,:id_departamento,:tipo,:motivo,:id_usuario_solicita,'SOLICITADA',:observaciones,COALESCE(:fecha_solicitud, NOW()))
            RETURNING id_solicitud_salida
        """)
        payload = {**data, "nro_solicitud": nro, "id_almacen": id_almacen, "id_usuario_solicita": usuario.get("id_usuario"), "fecha_solicitud": fecha_sol}
        id_sol = self.db.execute(sql, payload).scalar()
        for d in data.get("detalle", []):
            self.db.execute(text("""
                INSERT INTO rida.almacen_solicitud_detalle (id_solicitud_salida,id_articulo,cantidad_solicitada,observaciones)
                VALUES (:id_solicitud_salida,:id_articulo,:cantidad_solicitada,:observaciones)
            """), {"id_solicitud_salida": id_sol, **d})
        self.db.commit()
        return {"id_solicitud_salida": id_sol, "nro_solicitud": nro, "estado": "SOLICITADA"}

    def listar_solicitudes_salida(self, id_almacen: int, usuario: dict, *, limit: int = 100, skip: int = 0, todos: bool = False,
                                   estado: Optional[str] = None, tipo: Optional[str] = None, q: Optional[str] = None,
                                   id_solicitud: Optional[int] = None, fecha_desde: Optional[str] = None,
                                   fecha_hasta: Optional[str] = None, order_by: Optional[str] = None) -> tuple[list, int]:
        self._get_almacen_or_404(id_almacen, usuario)
        where = ["s.id_almacen = :id"]
        p: dict[str, Any] = {"id": id_almacen}
        if estado:
            where.append("s.estado = :estado")
            p["estado"] = estado
        if tipo:
            where.append("s.tipo = :tipo")
            p["tipo"] = tipo
        if id_solicitud:
            where.append("s.id_solicitud = :id_solicitud")
            p["id_solicitud"] = id_solicitud
        if q:
            where.append("(LOWER(COALESCE(s.nro_solicitud,'')) LIKE LOWER(:q) OR LOWER(COALESCE(s.motivo,'')) LIKE LOWER(:q) OR LOWER(COALESCE(s.observaciones,'')) LIKE LOWER(:q))")
            p["q"] = f"%{q}%"
        if fecha_desde:
            where.append("s.fecha_solicitud >= CAST(:fecha_desde AS timestamp)")
            p["fecha_desde"] = self._parse_date(fecha_desde)
        if fecha_hasta:
            fh = self._parse_date(fecha_hasta)
            if isinstance(fh, str) and len(fh) == 10:
                where.append("s.fecha_solicitud < (CAST(:fecha_hasta AS date) + interval '1 day')")
            else:
                where.append("s.fecha_solicitud <= CAST(:fecha_hasta AS timestamp)")
            p["fecha_hasta"] = fh
        w = " AND ".join(where)
        order = self._order_by(order_by, {
            "reciente": "s.fecha_solicitud DESC, s.id_solicitud_salida DESC",
            "fecha_asc": "s.fecha_solicitud ASC, s.id_solicitud_salida ASC",
            "fecha_desc": "s.fecha_solicitud DESC, s.id_solicitud_salida DESC",
        }, "s.fecha_solicitud DESC, s.id_solicitud_salida DESC")
        total = self.db.execute(text(f"SELECT COUNT(*) FROM rida.almacen_solicitud s WHERE {w}"), p).scalar() or 0
        page, qp = self._page_params(p, limit, skip, todos)
        sql = f"SELECT s.* FROM rida.almacen_solicitud s WHERE {w} ORDER BY {order} {page}"
        rows = self.db.execute(text(sql), qp).mappings().all()
        return [dict(r) for r in rows], int(total)

    def aprobar_solicitud_salida(self, id_solicitud_salida: int, data: dict, usuario: dict) -> dict:
        if not self._es_videci_nacional(usuario):
            raise Exception("Solo VIDECI nacional puede aprobar/rechazar solicitudes")
        actual = self._first("SELECT estado FROM rida.almacen_solicitud WHERE id_solicitud_salida=:id", {"id": id_solicitud_salida})
        if not actual:
            raise Exception("Solicitud de salida no encontrada")
        if actual.get("estado") != "SOLICITADA":
            raise Exception(f"CONFLICTO: La solicitud no puede aprobarse en estado {actual.get('estado')}")
        sql = text("""UPDATE rida.almacen_solicitud
            SET estado='APROBADA', id_usuario_autoriza=:u, fecha_autorizacion=NOW(), observaciones=COALESCE(:obs, observaciones)
            WHERE id_solicitud_salida=:id AND estado='SOLICITADA' RETURNING *""")
        row = self.db.execute(sql, {"u": usuario.get("id_usuario"), "obs": data.get("motivo_justificacion"), "id": id_solicitud_salida}).mappings().first()
        if not row:
            raise Exception("CONFLICTO: La solicitud cambió de estado")
        self.db.commit()
        return dict(row)

    def rechazar_solicitud_salida(self, id_solicitud_salida: int, data: dict, usuario: dict) -> dict:
        if not self._es_videci_nacional(usuario):
            raise Exception("Solo VIDECI nacional puede aprobar/rechazar solicitudes")
        motivo = (data.get("motivo_rechazo") or "").strip()
        if len(motivo) < 10:
            raise Exception("motivo_rechazo es obligatorio (mínimo 10 caracteres)")
        actual = self._first("SELECT estado FROM rida.almacen_solicitud WHERE id_solicitud_salida=:id", {"id": id_solicitud_salida})
        if not actual:
            raise Exception("Solicitud de salida no encontrada")
        if actual.get("estado") != "SOLICITADA":
            raise Exception(f"CONFLICTO: La solicitud no puede rechazarse en estado {actual.get('estado')}")
        sql = text("""UPDATE rida.almacen_solicitud
            SET estado='RECHAZADA', id_usuario_autoriza=:u, fecha_autorizacion=NOW(), motivo_rechazo=:m
            WHERE id_solicitud_salida=:id AND estado='SOLICITADA' RETURNING *""")
        row = self.db.execute(sql, {"u": usuario.get("id_usuario"), "m": motivo, "id": id_solicitud_salida}).mappings().first()
        if not row:
            raise Exception("CONFLICTO: La solicitud cambió de estado")
        self.db.commit()
        return dict(row)

    def cobertura_necesidades_rida(self, params: dict, usuario: dict = None) -> list:
        where = ["1=1"]
        p: dict[str, Any] = {}
        usuario = usuario or {}
        if not self._es_admin(usuario):
            if usuario.get("id_municipio"):
                where.append("e.id_municipio = :u_municipio")
                p["u_municipio"] = usuario["id_municipio"]
            elif usuario.get("id_departamento"):
                where.append("e.id_departamento = :u_departamento")
                p["u_departamento"] = usuario["id_departamento"]
        if params.get("id_municipio"):
            where.append("e.id_municipio = :id_municipio")
            p["id_municipio"] = params["id_municipio"]
        if params.get("id_departamento"):
            where.append("e.id_departamento = :id_departamento")
            p["id_departamento"] = params["id_departamento"]
        if params.get("id_evento_rida"):
            where.append("fr.id_evento_rida = :id_evento_rida")
            p["id_evento_rida"] = params["id_evento_rida"]
        if params.get("id_solicitud"):
            where.append("fr.id_evento_rida = (SELECT s.id_evento_rida FROM rida.solicitud s WHERE s.id_solicitud = :id_solicitud)")
            p["id_solicitud"] = params["id_solicitud"]
        if params.get("id_almacen"):
            where.append("EXISTS (SELECT 1 FROM rida.almacen ax WHERE ax.id_almacen=:id_almacen)")
            p["id_almacen"] = params["id_almacen"]

        # scope de stock: si hay almacen usa ese; si no, usa territorio (municipio/departamento) cuando aplique
        stock_scope = "TRUE"
        if params.get("id_almacen"):
            stock_scope = "st.id_almacen = :id_almacen"
        elif params.get("id_municipio") or (not self._es_admin(usuario) and usuario.get("id_municipio")):
            stock_scope = "al.id_municipio = :scope_stock_municipio"
            p["scope_stock_municipio"] = params.get("id_municipio") or usuario.get("id_municipio")
        elif params.get("id_departamento") or (not self._es_admin(usuario) and usuario.get("id_departamento")):
            stock_scope = "al.id_departamento = :scope_stock_departamento"
            p["scope_stock_departamento"] = params.get("id_departamento") or usuario.get("id_departamento")

        where_sql = " AND ".join(where)
        _dp = params.get("desglosar_prioridad", False)
        prioridad_group = ", n.prioridad" if (_dp is True or str(_dp).lower() in ("1","true","si","yes")) else ""
        prioridad_sel = ", n.prioridad" if prioridad_group else ""
        sql = f"""
        SELECT n.id_articulo, a.nombre, a.unidad_de_medida{prioridad_sel},
               ev.id_evento_rida, ev.codigo AS codigo_rida,
               COALESCE(ce.nombre, ce.codigo, CAST(ev.id_estado AS TEXT)) AS estado_evento,
               e.id_municipio, mun.nombre AS municipio,
               COALESCE(SUM(n.cantidad),0) as necesidad_total,
               COALESCE((SELECT SUM(st.cantidad_disponible)
                         FROM rida.almacen_stock st
                         JOIN rida.almacen al ON al.id_almacen = st.id_almacen AND al.estado = 'ACTIVO'
                         WHERE st.id_articulo = n.id_articulo AND {stock_scope}),0) as disponible_total
        FROM rida.necesidad n
        JOIN rida.familia f ON f.id_familia = n.id_familia
        JOIN rida.formulario_rida fr ON fr.id_formulario = f.id_formulario
        JOIN rida.evento_rida ev ON ev.id_evento_rida = fr.id_evento_rida
        LEFT JOIN rida.cat_estado_evento ce ON ce.id_estado_evento = ev.id_estado
        JOIN edan.edan e ON e.id_edan = ev.id_edan
        LEFT JOIN shared.municipio mun ON mun.id = e.id_municipio
        JOIN rida.cat_articulo a ON a.id_articulo = n.id_articulo
        WHERE {where_sql}
        GROUP BY n.id_articulo, a.nombre, a.unidad_de_medida{prioridad_group}, ev.id_evento_rida, ev.codigo, ce.nombre, ce.codigo, ev.id_estado, e.id_municipio, mun.nombre
        ORDER BY ev.id_evento_rida DESC NULLS LAST, { 'n.prioridad ASC NULLS LAST,' if prioridad_group else '' } a.nombre ASC, n.id_articulo ASC
        """
        rows = self.db.execute(text(sql), p).mappings().all()
        res = []
        for r in rows:
            need = float(r['necesidad_total'] or 0)
            disp = float(r['disponible_total'] or 0)
            cubierto = min(need, disp)
            pendiente = max(0, need - disp)
            item = {
                **dict(r),
                "necesidad": r.get("nombre"),
                "requerido": need,
                "cubierto": cubierto,
                "pendiente": pendiente,
                "faltante": pendiente,
                "cobertura_pct": round((disp/need*100) if need>0 else 100, 2),
            }
            res.append(item)
        return res

    def _resolver_proveedor_donante(self, data: dict, usuario: dict) -> dict:
        donante = data.get("donante") or {}
        if not isinstance(donante, dict):
            donante = {}
        id_proveedor = data.get("id_proveedor") or donante.get("id_proveedor")
        nombre = (donante.get("nombre") or data.get("proveedor_donante") or "").strip() or None
        tipo_donante = (donante.get("tipo_donante") or "INSTITUCION").strip().upper()
        tipos_validos = {
            "INSTITUCION", "ONG", "GOBIERNO", "EMPRESA", "OTRO",
            "ORGANISMO_INTERNACIONAL", "INSTITUCION_PUBLICA", "INSTITUCION_PRIVADA", "PERSONA"
        }
        if tipo_donante not in tipos_validos:
            raise Exception("tipo_donante inválido")

        if id_proveedor:
            prov = self._first("SELECT * FROM rida.proveedor WHERE id_proveedor=:id", {"id": id_proveedor})
            if not prov:
                raise Exception("Proveedor/donante no encontrado")
            if prov.get("activo") is False:
                raise Exception("Proveedor/donante inactivo")
            return {
                "id_proveedor": prov["id_proveedor"],
                "proveedor_donante": prov.get("nombre"),
                "proveedor": prov,
            }

        if not nombre:
            return {"id_proveedor": None, "proveedor_donante": None, "proveedor": None}

        existente = self._first(
            """
            SELECT * FROM rida.proveedor
            WHERE LOWER(TRIM(nombre)) = LOWER(TRIM(:nombre))
            ORDER BY id_proveedor
            LIMIT 1
            """,
            {"nombre": nombre},
        )
        if existente:
            return {
                "id_proveedor": existente["id_proveedor"],
                "proveedor_donante": existente.get("nombre") or nombre,
                "proveedor": existente,
            }

        # Crear proveedor maestro para trazabilidad (catálogo rida.proveedor)
        row = self.db.execute(text("""
            INSERT INTO rida.proveedor (
                nombre, tipo_donante, nit, rubro, representante, telefono, activo,
                sigla, email, direccion, pais, contacto, observaciones,
                fecha_creacion, fecha_modificacion, id_usuario_crea, id_usuario_modifica
            ) VALUES (
                :nombre, :tipo_donante, :nit, :rubro, :representante, :telefono, TRUE,
                :sigla, :email, :direccion, :pais, :contacto, :observaciones,
                NOW(), NOW(), :id_usuario, :id_usuario
            )
            RETURNING *
        """), {
            "nombre": nombre,
            "tipo_donante": tipo_donante,
            "nit": donante.get("nit"),
            "rubro": donante.get("rubro"),
            "representante": donante.get("representante"),
            "telefono": donante.get("telefono"),
            "sigla": donante.get("sigla"),
            "email": donante.get("email"),
            "direccion": donante.get("direccion"),
            "pais": donante.get("pais") or "Bolivia",
            "contacto": donante.get("contacto"),
            "observaciones": donante.get("observaciones"),
            "id_usuario": usuario.get("id_usuario"),
        }).mappings().first()
        prov = dict(row) if row else None
        return {
            "id_proveedor": prov["id_proveedor"] if prov else None,
            "proveedor_donante": nombre,
            "proveedor": prov,
        }

    def _validar_evento_rida(self, id_evento_rida: Optional[int]):
        if not id_evento_rida:
            return None
        ev = self._first(
            """
            SELECT ev.id_evento_rida, ev.id_edan, ed.id_tipo_evento, ed.fecha_evento
            FROM rida.evento_rida ev
            LEFT JOIN edan.edan ed ON ed.id_edan = ev.id_edan
            WHERE ev.id_evento_rida=:id
            """,
            {"id": id_evento_rida},
        )
        if not ev:
            raise Exception("Evento RIDA no encontrado")
        return ev

    def _validar_solicitud_rida(self, id_solicitud: Optional[int], id_evento_rida: Optional[int] = None):
        if not id_solicitud:
            return None
        sol = self._first(
            "SELECT id_solicitud, id_evento_rida, id_modalidad, etapa, id_municipio, id_departamento FROM rida.solicitud WHERE id_solicitud=:id",
            {"id": id_solicitud},
        )
        if not sol:
            raise Exception("Solicitud RIDA no encontrada")
        if id_evento_rida and sol.get("id_evento_rida") and int(sol["id_evento_rida"]) != int(id_evento_rida):
            raise Exception("La solicitud no pertenece al evento RIDA indicado")
        return sol

    def crear_nea(self, id_almacen: int, data: dict, usuario: dict) -> dict:
        self._get_almacen_or_404(id_almacen, usuario, write=True)
        if not self._puede_escribir_almacenes(usuario):
            raise Exception("No autorizado para registrar entradas")
        if not data.get("detalle"):
            raise Exception("Debe registrar al menos un artículo en el detalle")

        tipo = data.get("tipo")
        id_evento_rida = data.get("id_evento_rida")
        id_solicitud = data.get("id_solicitud")
        evento = self._validar_evento_rida(id_evento_rida)
        solicitud = self._validar_solicitud_rida(id_solicitud, id_evento_rida or (evento or {}).get("id_evento_rida"))
        if solicitud and not id_evento_rida:
            id_evento_rida = solicitud.get("id_evento_rida")

        donante = self._resolver_proveedor_donante(data, usuario)
        proveedor_donante = donante.get("proveedor_donante")
        id_proveedor = donante.get("id_proveedor")

        if tipo == "DONACION" and not id_proveedor and not proveedor_donante:
            raise Exception("Las donaciones deben indicar donante/proveedor (id_proveedor o donante.nombre/proveedor_donante)")
        if tipo == "DONACION" and not id_evento_rida:
            raise Exception("Las donaciones deben indicar id_evento_rida para trazabilidad")

        self._valida_documento_repos(data.get("id_documento_soporte"))

        maxid = self.db.execute(text("SELECT COALESCE(MAX(id_entrada),0)+1 FROM rida.almacen_entrada")).scalar()
        nro = f"NEA-{datetime.now().year}-{maxid:06d}"
        sql = text("""
            INSERT INTO rida.almacen_entrada (
                nro_nea,id_almacen,tipo,proveedor_donante,id_proveedor,id_evento_rida,id_solicitud,
                id_documento_soporte,fecha_entrada,hora_entrada,observaciones,
                id_usuario_registra,estado,fecha_creacion,fecha_modificacion
            )
            VALUES (
                :nro_nea,:id_almacen,:tipo,:proveedor_donante,:id_proveedor,:id_evento_rida,:id_solicitud,
                :id_documento_soporte,:fecha_entrada,:hora_entrada,:observaciones,
                :id_usuario_registra,'REGISTRADA',NOW(),NOW()
            )
            RETURNING id_entrada
        """)
        id_ent = self.db.execute(sql, {
            "nro_nea": nro,
            "id_almacen": id_almacen,
            "tipo": tipo,
            "proveedor_donante": proveedor_donante,
            "id_proveedor": id_proveedor,
            "id_evento_rida": id_evento_rida,
            "id_solicitud": id_solicitud,
            "id_documento_soporte": data.get("id_documento_soporte"),
            "fecha_entrada": data.get("fecha_entrada"),
            "hora_entrada": data.get("hora_entrada"),
            "observaciones": data.get("observaciones"),
            "id_usuario_registra": usuario.get("id_usuario"),
        }).scalar()

        totales = {"items": 0, "cantidad_total": 0.0, "peso_total_kg": 0.0, "volumen_total_m3": 0.0, "valor_total_bs": 0.0}

        for d in data.get("detalle", []):
            id_articulo = d.get("id_articulo")
            art = self._first("""
                SELECT id_articulo, codigo, nombre, unidad_de_medida, peso_unitario_kg, volumen_unitario_m3,
                       controla_lote, controla_vencimiento, activo
                FROM rida.cat_articulo WHERE id_articulo=:id
            """, {"id": id_articulo})
            if not art:
                raise Exception(f"Artículo no encontrado: {id_articulo}")
            if art.get("activo") is False:
                raise Exception(f"Artículo inactivo: {id_articulo}")

            cantidad = float(d.get("cantidad") or 0)
            if cantidad <= 0:
                raise Exception("La cantidad debe ser mayor a 0")

            unidad = (d.get("unidad_de_medida") or art.get("unidad_de_medida") or "unidad")
            unidad = str(unidad).strip()
            art_unidad = str(art.get("unidad_de_medida") or "unidad").strip()
            if unidad.lower() != art_unidad.lower():
                raise Exception(f"Unidad inválida para artículo {id_articulo}: esperado '{art_unidad}', recibido '{unidad}'")

            lote = d.get("lote")
            fv = d.get("fecha_vencimiento")
            if art.get("controla_lote") and not lote:
                raise Exception(f"El artículo {art.get('nombre')} requiere lote")
            if art.get("controla_vencimiento") and not fv:
                raise Exception(f"El artículo {art.get('nombre')} requiere fecha de vencimiento")

            peso_unit = d.get("peso_unitario_kg")
            vol_unit = d.get("volumen_unitario_m3")
            peso_unit = float(art.get("peso_unitario_kg")) if peso_unit is None and art.get("peso_unitario_kg") is not None else (float(peso_unit) if peso_unit is not None else None)
            vol_unit = float(art.get("volumen_unitario_m3")) if vol_unit is None and art.get("volumen_unitario_m3") is not None else (float(vol_unit) if vol_unit is not None else None)
            peso_total = cantidad * peso_unit if peso_unit is not None else None
            vol_total = cantidad * vol_unit if vol_unit is not None else None
            valor_unit = float(d.get("valor_unitario_bs") or 0)
            valor_total = float(d.get("valor_total_bs") or (valor_unit * cantidad))

            self.db.execute(text("""
                INSERT INTO rida.almacen_entrada_detalle (
                    id_entrada,id_articulo,cantidad,lote,fecha_vencimiento,valor_unitario_bs,valor_total_bs,
                    unidad_de_medida,peso_unitario_kg,volumen_unitario_m3,peso_total_kg,volumen_total_m3,observaciones
                ) VALUES (
                    :id_entrada,:id_articulo,:cantidad,:lote,:fecha_vencimiento,:valor_unitario_bs,:valor_total_bs,
                    :unidad_de_medida,:peso_unitario_kg,:volumen_unitario_m3,:peso_total_kg,:volumen_total_m3,:observaciones
                )
            """), {
                "id_entrada": id_ent,
                "id_articulo": id_articulo,
                "cantidad": cantidad,
                "lote": lote,
                "fecha_vencimiento": fv,
                "valor_unitario_bs": valor_unit,
                "valor_total_bs": valor_total,
                "unidad_de_medida": art_unidad,
                "peso_unitario_kg": peso_unit,
                "volumen_unitario_m3": vol_unit,
                "peso_total_kg": peso_total,
                "volumen_total_m3": vol_total,
                "observaciones": d.get("observaciones"),
            })

            obs_mov = d.get("observaciones") or data.get("observaciones")
            if tipo == "DONACION" and proveedor_donante:
                pref = f"Donación de {proveedor_donante}"
                obs_mov = f"{pref}. {obs_mov}" if obs_mov else pref

            self.db.execute(text("""
                INSERT INTO rida.almacen_movimiento (
                    id_almacen,id_articulo,lote,fecha_vencimiento,tipo_movimiento,cantidad_signed,cantidad_abs,
                    referencia_tipo,referencia_id,nro_documento,id_usuario,fecha_movimiento,observacion
                )
                VALUES (
                    :id_almacen,:id_articulo,:lote,:fecha_vencimiento,'ENTRADA',:cantidad,:cantidad,
                    'NEA',:id_entrada,:nro_nea,:id_usuario,NOW(),:observacion
                )
            """), {
                "id_almacen": id_almacen,
                "id_articulo": id_articulo,
                "lote": lote,
                "fecha_vencimiento": fv,
                "cantidad": cantidad,
                "id_entrada": id_ent,
                "nro_nea": nro,
                "id_usuario": usuario.get("id_usuario"),
                "observacion": obs_mov,
            })

            totales["items"] += 1
            totales["cantidad_total"] += cantidad
            totales["valor_total_bs"] += valor_total
            if peso_total is not None:
                totales["peso_total_kg"] += peso_total
            if vol_total is not None:
                totales["volumen_total_m3"] += vol_total

        # Trazabilidad cruzada con apoyo externo (si existe tabla v2.73.0)
        try:
            nested = self.db.begin_nested()
            apoyo_exists = self._first("SELECT to_regclass('rida.apoyo_externo') AS reg") or {}
            if apoyo_exists.get("reg") and tipo == "DONACION":
                for d in data.get("detalle", []):
                    art = self._first("SELECT id_articulo, unidad_de_medida, peso_unitario_kg, volumen_unitario_m3 FROM rida.cat_articulo WHERE id_articulo=:id", {"id": d.get("id_articulo")}) or {}
                    cantidad = float(d.get("cantidad") or 0)
                    peso_unit = d.get("peso_unitario_kg", art.get("peso_unitario_kg"))
                    vol_unit = d.get("volumen_unitario_m3", art.get("volumen_unitario_m3"))
                    self.db.execute(text("""
                        INSERT INTO rida.apoyo_externo (
                            id_proveedor, donante_nombre, id_evento_rida, id_solicitud, id_almacen_entrada,
                            id_articulo, cantidad, unidad, peso_kg, volumen_m3, valor_bs, fecha_apoyo,
                            id_documento, observaciones, id_usuario_crea, id_usuario_modifica
                        ) VALUES (
                            :id_proveedor, :donante_nombre, :id_evento_rida, :id_solicitud, :id_almacen_entrada,
                            :id_articulo, :cantidad, :unidad, :peso_kg, :volumen_m3, :valor_bs, :fecha_apoyo,
                            :id_documento, :observaciones, :id_usuario, :id_usuario
                        )
                    """), {
                        "id_proveedor": id_proveedor,
                        "donante_nombre": proveedor_donante,
                        "id_evento_rida": id_evento_rida,
                        "id_solicitud": id_solicitud,
                        "id_almacen_entrada": id_ent,
                        "id_articulo": d.get("id_articulo"),
                        "cantidad": cantidad,
                        "unidad": (d.get("unidad_de_medida") or art.get("unidad_de_medida") or "unidad"),
                        "peso_kg": (cantidad * float(peso_unit)) if peso_unit is not None else None,
                        "volumen_m3": (cantidad * float(vol_unit)) if vol_unit is not None else None,
                        "valor_bs": float(d.get("valor_total_bs") or (float(d.get("valor_unitario_bs") or 0) * cantidad)),
                        "fecha_apoyo": data.get("fecha_entrada"),
                        "id_documento": data.get("id_documento_soporte"),
                        "observaciones": d.get("observaciones") or data.get("observaciones"),
                        "id_usuario": usuario.get("id_usuario"),
                    })
            nested.commit()
        except Exception:
            # Integración opcional: no bloquear NEA si apoyo_externo difiere/esquema no disponible
            try:
                nested.rollback()
            except Exception:
                pass

        self.db.commit()
        return {
            "id_entrada": id_ent,
            "nro_nea": nro,
            "tipo": tipo,
            "id_almacen": id_almacen,
            "id_proveedor": id_proveedor,
            "proveedor_donante": proveedor_donante,
            "id_evento_rida": id_evento_rida,
            "id_solicitud": id_solicitud,
            "totales": totales,
        }

    def listar_entradas(self, id_almacen: Optional[int] = None, usuario: dict = None, *,
                        limit: int = 100, skip: int = 0, todos: bool = False,
                        tipo: Optional[str] = None, estado: Optional[str] = None,
                        q: Optional[str] = None, fecha_desde: Optional[str] = None,
                        fecha_hasta: Optional[str] = None, id_evento_rida: Optional[int] = None,
                        id_proveedor: Optional[int] = None, donante_q: Optional[str] = None,
                        order_by: Optional[str] = None):
        conds = ["1=1"]
        params: dict[str, Any] = {}
        usuario = usuario or {}
        if not self._es_admin(usuario):
            rol = usuario.get("id_rol")
            if rol == 6 and usuario.get("id_municipio"):
                conds.append("al.id_municipio = :u_municipio")
                params["u_municipio"] = usuario["id_municipio"]
            elif usuario.get("id_municipio"):
                conds.append("al.id_municipio = :u_municipio")
                params["u_municipio"] = usuario["id_municipio"]
            elif usuario.get("id_departamento"):
                conds.append("al.id_departamento = :u_departamento")
                params["u_departamento"] = usuario["id_departamento"]
        if id_almacen:
            self._get_almacen_or_404(id_almacen, usuario)
            conds.append("ne.id_almacen = :id_almacen")
            params["id_almacen"] = id_almacen
        if tipo:
            conds.append("ne.tipo = :tipo")
            params["tipo"] = tipo
        if estado:
            conds.append("ne.estado = :estado")
            params["estado"] = estado
        if id_evento_rida:
            conds.append("ne.id_evento_rida = :id_evento_rida")
            params["id_evento_rida"] = id_evento_rida
        if id_proveedor:
            conds.append("ne.id_proveedor = :id_proveedor")
            params["id_proveedor"] = id_proveedor
        if donante_q:
            conds.append("(LOWER(COALESCE(p.nombre, ne.proveedor_donante, '')) LIKE LOWER(:donante_q))")
            params["donante_q"] = f"%{donante_q}%"
        if q:
            conds.append("""(LOWER(ne.nro_nea) LIKE LOWER(:q)
                OR LOWER(COALESCE(ne.proveedor_donante,'')) LIKE LOWER(:q)
                OR LOWER(COALESCE(p.nombre,'')) LIKE LOWER(:q)
                OR LOWER(COALESCE(ne.observaciones,'')) LIKE LOWER(:q))""")
            params["q"] = f"%{q}%"
        if fecha_desde:
            conds.append("ne.fecha_entrada >= CAST(:fecha_desde AS date)")
            params["fecha_desde"] = self._parse_date(fecha_desde)
        if fecha_hasta:
            conds.append("ne.fecha_entrada <= CAST(:fecha_hasta AS date)")
            params["fecha_hasta"] = self._parse_date(fecha_hasta)
        where = " AND ".join(conds)
        order = self._order_by(order_by, {
            "reciente": "ne.fecha_entrada DESC, ne.id_entrada DESC",
            "fecha_desc": "ne.fecha_entrada DESC, ne.id_entrada DESC",
            "fecha_asc": "ne.fecha_entrada ASC, ne.id_entrada ASC",
        }, "ne.fecha_entrada DESC, ne.id_entrada DESC")
        page, qp = self._page_params(params, limit, skip, todos)
        total = self._first(f"""
            SELECT COUNT(*) AS total
            FROM rida.almacen_entrada ne
            JOIN rida.almacen al ON al.id_almacen=ne.id_almacen
            LEFT JOIN rida.proveedor p ON p.id_proveedor=ne.id_proveedor
            WHERE {where}
        """, params) or {"total": 0}
        rows = self._all(f"""
            SELECT ne.*, al.nombre AS almacen_nombre,
                   p.nombre AS donante_nombre, p.tipo_donante, p.sigla AS donante_sigla,
                   ed.fecha_evento, ev.id_edan,
                   COUNT(DISTINCT ned.id_detalle_entrada) AS detalles,
                   COALESCE(SUM(ned.cantidad),0) AS cantidad_total,
                   COALESCE(SUM(ned.peso_total_kg),0) AS peso_total_kg,
                   COALESCE(SUM(ned.volumen_total_m3),0) AS volumen_total_m3,
                   COALESCE(SUM(ned.valor_total_bs),0) AS valor_total_bs
            FROM rida.almacen_entrada ne
            JOIN rida.almacen al ON al.id_almacen = ne.id_almacen
            LEFT JOIN rida.proveedor p ON p.id_proveedor = ne.id_proveedor
            LEFT JOIN rida.evento_rida ev ON ev.id_evento_rida = ne.id_evento_rida
            LEFT JOIN edan.edan ed ON ed.id_edan = ev.id_edan
            LEFT JOIN rida.almacen_entrada_detalle ned ON ned.id_entrada = ne.id_entrada
            WHERE {where}
            GROUP BY ne.id_entrada, al.nombre, p.nombre, p.tipo_donante, p.sigla, ed.fecha_evento, ev.id_edan
            ORDER BY {order}
            {page}
        """, qp)
        return rows, int(total["total"] or 0)

    def obtener_entrada(self, id_entrada: int, usuario: dict = None) -> dict:
        row = self._first(
            """
            SELECT ne.*, al.nombre AS almacen_nombre, al.nivel AS almacen_nivel, al.id_municipio, al.id_departamento,
                   p.nombre AS donante_nombre, p.tipo_donante, p.sigla AS donante_sigla, p.nit AS donante_nit,
                   ed.fecha_evento, ev.id_edan, ed.id_tipo_evento
            FROM rida.almacen_entrada ne
            JOIN rida.almacen al ON al.id_almacen = ne.id_almacen
            LEFT JOIN rida.proveedor p ON p.id_proveedor = ne.id_proveedor
            LEFT JOIN rida.evento_rida ev ON ev.id_evento_rida = ne.id_evento_rida
            LEFT JOIN edan.edan ed ON ed.id_edan = ev.id_edan
            WHERE ne.id_entrada = :id
            """,
            {"id": id_entrada},
        )
        if not row:
            raise Exception("Entrada no encontrada")
        if not self._es_admin(usuario or {}):
            if (usuario or {}).get("id_municipio") and row.get("id_municipio") and row["id_municipio"] != usuario["id_municipio"]:
                raise Exception("La entrada está fuera de su municipio")
            if (usuario or {}).get("id_departamento") and row.get("id_departamento") and row["id_departamento"] != usuario["id_departamento"]:
                raise Exception("La entrada está fuera de su departamento")
        row["detalle"] = self._all(
            """
            SELECT ned.*,
                   a.codigo, a.nombre AS articulo, a.unidad_de_medida AS articulo_unidad,
                   COALESCE(ned.unidad_de_medida, a.unidad_de_medida) AS unidad_de_medida,
                   COALESCE(ned.peso_unitario_kg, a.peso_unitario_kg) AS peso_unitario_kg_eff,
                   COALESCE(ned.volumen_unitario_m3, a.volumen_unitario_m3) AS volumen_unitario_m3_eff,
                   COALESCE(ned.peso_total_kg, ned.cantidad * a.peso_unitario_kg) AS peso_total_kg,
                   COALESCE(ned.volumen_total_m3, ned.cantidad * a.volumen_unitario_m3) AS volumen_total_m3
            FROM rida.almacen_entrada_detalle ned
            LEFT JOIN rida.cat_articulo a ON a.id_articulo = ned.id_articulo
            WHERE ned.id_entrada = :id
            ORDER BY ned.id_detalle_entrada
            """,
            {"id": id_entrada},
        )
        row["totales"] = {
            "items": len(row["detalle"]),
            "cantidad_total": float(sum(float(d.get("cantidad") or 0) for d in row["detalle"])),
            "peso_total_kg": float(sum(float(d.get("peso_total_kg") or 0) for d in row["detalle"])),
            "volumen_total_m3": float(sum(float(d.get("volumen_total_m3") or 0) for d in row["detalle"])),
            "valor_total_bs": float(sum(float(d.get("valor_total_bs") or 0) for d in row["detalle"])),
        }
        return row

    def _derive_tipo_pecosa(self, data: dict) -> str:
        tipo = data.get("tipo")
        id_solicitud = data.get("id_solicitud")
        derived = None
        if id_solicitud:
            row = self._first(
                """
                SELECT mo.codigo, mo.nombre
                FROM rida.solicitud s
                JOIN rida.cat_modalidad mo ON mo.id_modalidad = s.id_modalidad
                WHERE s.id_solicitud = :id
                """,
                {"id": id_solicitud},
            )
            if not row:
                raise Exception(f"Solicitud {id_solicitud} no encontrada")
            codigo = (row.get("codigo") or "").upper()
            if "REHABILITACION_INSUMOS" in codigo:
                derived = "INSUMOS_REHABILITACION"
            elif "REHABILITACION_RECONSTRUCCION" in codigo:
                raise Exception("Rehabilitación-Reconstrucción aún no usa PECOSA; esperar control de maquinaria")
            elif "AYUDA_HUMANITARIA" in codigo:
                derived = "AYUDA_HUMANITARIA"
            elif "RESPUESTA" in codigo or "UMEE" in codigo:
                derived = "EQUIPAMIENTO_UMEE"
        if tipo and derived and tipo != derived:
            raise Exception(f"tipo={tipo} no corresponde a la modalidad de la solicitud ({derived})")
        if tipo and not derived:
            return tipo
        return derived or "AYUDA_HUMANITARIA"

    def crear_pecosa(self, id_almacen: int, data: dict, usuario: dict) -> dict:
        tipo = self._derive_tipo_pecosa(data)
        maxid = self.db.execute(text("SELECT COALESCE(MAX(id_entrega),0)+1 FROM rida.entrega")).scalar()
        nro = data.get("nro_orden") or f"PECOSA-{datetime.now().year}-{maxid:06d}"
        sql = text("""
            INSERT INTO rida.entrega (id_solicitud, id_solicitud_salida, id_almacen, tipo, responsable, transporte, placa, fecha_salida, estado, nro_orden, estado_despacho, observaciones, id_usuario_crea, fecha_creacion, fecha_modificacion)
            VALUES (:id_solicitud,:id_solicitud_salida,:id_almacen,:tipo,:responsable,:transporte,:placa,:fecha_salida,'AUTORIZADA',:nro_orden,'GENERADA',:observaciones,:id_usuario_crea,NOW(),NOW())
            RETURNING id_entrega
        """)
        id_ent = self.db.execute(sql, {
            "id_solicitud": data.get("id_solicitud"),
            "id_solicitud_salida": data.get("id_solicitud_salida"),
            "id_almacen": id_almacen,
            "tipo": tipo,
            "responsable": data.get("nombre_quien_recibe") or data.get("responsable"),
            "transporte": data.get("transporte"),
            "placa": data.get("placa"),
            "fecha_salida": data.get("fecha_salida"),
            "nro_orden": nro,
            "observaciones": data.get("observaciones") or data.get("motivo"),
            "id_usuario_crea": usuario.get("id_usuario")
        }).scalar()

        for d in data.get("detalle", []):
            cantidad = float(d.get("cantidad") or 0)
            id_art = d.get("id_articulo")
            lote_req = d.get("lote")
            fv_req = d.get("fecha_vencimiento")
            art = self._first("SELECT controla_lote FROM rida.cat_articulo WHERE id_articulo=:id", {"id": id_art})
            if not art:
                raise Exception(f"Artículo no válido: {id_art}")
            if art.get("controla_lote") and not lote_req:
                raise Exception(f"Artículo {id_art} requiere lote")

            if lote_req:
                stock = self._first(
                    """
                    SELECT COALESCE(SUM(cantidad_disponible),0) AS disp
                    FROM rida.almacen_stock
                    WHERE id_almacen=:a AND id_articulo=:art AND COALESCE(lote,'')=COALESCE(:lote,'')
                    """,
                    {"a": id_almacen, "art": id_art, "lote": lote_req},
                ) or {"disp": 0}
                if float(stock["disp"] or 0) < cantidad:
                    raise Exception(f"Stock insuficiente para artículo {id_art} lote {lote_req}. Disponible: {stock['disp']}")
                self.db.execute(text("""
                    INSERT INTO rida.entrega_detalle (id_entrega,id_articulo,cantidad,lote,fecha_vencimiento,cantidad_despachada,cantidad_entregada_acumulada,fecha_creacion)
                    VALUES (:id_entrega,:id_articulo,:cantidad,:lote,:fecha_vencimiento,0,0,NOW())
                """), {"id_entrega": id_ent, **{k: v for k, v in d.items() if k in ['id_articulo', 'lote', 'fecha_vencimiento']}, "cantidad": cantidad})
            else:
                lotes = self._all(
                    """
                    SELECT lote, fecha_vencimiento, cantidad_disponible
                    FROM rida.almacen_stock
                    WHERE id_almacen=:a AND id_articulo=:art AND cantidad_disponible > 0
                    ORDER BY fecha_vencimiento ASC NULLS LAST
                    """,
                    {"a": id_almacen, "art": id_art},
                )
                disponible = sum(float(x.get("cantidad_disponible") or 0) for x in lotes)
                if disponible < cantidad:
                    raise Exception(f"Stock insuficiente para artículo {id_art}. Disponible: {disponible}")
                pend = cantidad
                for lt in lotes:
                    if pend <= 0:
                        break
                    tomar = min(float(lt.get("cantidad_disponible") or 0), pend)
                    self.db.execute(text("""
                        INSERT INTO rida.entrega_detalle (id_entrega,id_articulo,cantidad,lote,fecha_vencimiento,cantidad_despachada,cantidad_entregada_acumulada,fecha_creacion)
                        VALUES (:id_entrega,:id_articulo,:cantidad,:lote,:fv,0,0,NOW())
                    """), {"id_entrega": id_ent, "id_articulo": id_art, "cantidad": tomar, "lote": lt.get("lote"), "fv": lt.get("fecha_vencimiento")})
                    pend -= tomar
        self.db.commit()
        out = {
            "id_entrega": id_ent,
            "nro_orden": nro,
            "tipo": tipo,
            "estado": "AUTORIZADA",
            "estado_despacho": "GENERADA",
        }
        if data.get("despachar") is True:
            out["despacho"] = self.despachar_pecosa(id_ent, data, usuario)
        return out

    def despachar_pecosa(self, id_entrega: int, data: dict, usuario: dict) -> dict:
        ent = self._first(
            """
            SELECT e.id_entrega, e.id_solicitud, e.id_almacen, e.tipo, e.nro_orden,
                   e.estado, e.estado_despacho, e.fecha_despacho, e.responsable
            FROM rida.entrega e
            WHERE e.id_entrega = :id
            """,
            {"id": id_entrega},
        )
        if not ent:
            raise Exception("PECOSA no encontrada")
        self._get_almacen_or_404(int(ent["id_almacen"]), usuario, write=True)
        if not self._puede_escribir_almacenes(usuario):
            raise Exception("No autorizado para despachar PECOSA")
        if ent.get("estado") in ("ANULADA", "CERRADA"):
            raise Exception("PECOSA anulada o cerrada")
        if ent.get("estado_despacho") == "DESPACHADA":
            raise Exception("CONFLICTO: La PECOSA ya fue despachada")

        detalles = self._all(
            """
            SELECT id_detalle, id_articulo, cantidad, COALESCE(cantidad_despachada, 0) AS cantidad_despachada,
                   lote, fecha_vencimiento
            FROM rida.entrega_detalle
            WHERE id_entrega = :id
            ORDER BY id_detalle
            """,
            {"id": id_entrega},
        )
        if not detalles:
            raise Exception("La PECOSA no tiene detalle para despachar")

        movimientos = 0
        for det in detalles:
            cantidad = float(det.get("cantidad") or det.get("cantidad_despachada") or 0)
            if cantidad <= 0:
                raise Exception(f"Detalle {det['id_detalle']} sin cantidad para despachar")
            id_art = det["id_articulo"]
            lote = det.get("lote")
            fv = det.get("fecha_vencimiento")
            if lote:
                stock = self._first(
                    """
                    SELECT COALESCE(SUM(cantidad_disponible),0) AS disp
                    FROM rida.almacen_stock
                    WHERE id_almacen=:a AND id_articulo=:art AND COALESCE(lote,'')=COALESCE(:lote,'')
                    """,
                    {"a": ent["id_almacen"], "art": id_art, "lote": lote},
                ) or {"disp": 0}
                if float(stock["disp"] or 0) < cantidad:
                    raise Exception(f"Stock insuficiente al despachar artículo {id_art} lote {lote}. Disponible: {stock['disp']}")
                self.db.execute(text("""
                    INSERT INTO rida.almacen_movimiento (id_almacen,id_articulo,lote,fecha_vencimiento,tipo_movimiento,cantidad_signed,cantidad_abs,referencia_tipo,referencia_id,nro_documento,id_usuario,fecha_movimiento)
                    VALUES (:id_almacen,:id_articulo,:lote,:fecha_vencimiento,'SALIDA',:neg,:cantidad,'PECOSA',:id_entrega,:nro_orden,:id_usuario,NOW())
                """), {
                    "id_almacen": ent["id_almacen"],
                    "id_articulo": id_art,
                    "lote": lote,
                    "fecha_vencimiento": fv,
                    "neg": -cantidad,
                    "cantidad": cantidad,
                    "id_entrega": id_entrega,
                    "nro_orden": ent.get("nro_orden"),
                    "id_usuario": usuario.get("id_usuario"),
                })
                self.db.execute(text("UPDATE rida.entrega_detalle SET cantidad_despachada=:c WHERE id_detalle=:id"), {"c": cantidad, "id": det["id_detalle"]})
                movimientos += 1
            else:
                lotes = self._all(
                    """
                    SELECT lote, fecha_vencimiento, cantidad_disponible
                    FROM rida.almacen_stock
                    WHERE id_almacen=:a AND id_articulo=:art AND cantidad_disponible > 0
                    ORDER BY fecha_vencimiento ASC NULLS LAST
                    """,
                    {"a": ent["id_almacen"], "art": id_art},
                )
                disponible = sum(float(x.get("cantidad_disponible") or 0) for x in lotes)
                if disponible < cantidad:
                    raise Exception(f"Stock insuficiente al despachar artículo {id_art}. Disponible: {disponible}")
                pend = cantidad
                for lt in lotes:
                    if pend <= 0:
                        break
                    tomar = min(float(lt.get("cantidad_disponible") or 0), pend)
                    self.db.execute(text("""
                        INSERT INTO rida.almacen_movimiento (id_almacen,id_articulo,lote,fecha_vencimiento,tipo_movimiento,cantidad_signed,cantidad_abs,referencia_tipo,referencia_id,nro_documento,id_usuario,fecha_movimiento)
                        VALUES (:id_almacen,:id_articulo,:lote,:fecha_vencimiento,'SALIDA',:neg,:cantidad,'PECOSA',:id_entrega,:nro_orden,:id_usuario,NOW())
                    """), {
                        "id_almacen": ent["id_almacen"],
                        "id_articulo": id_art,
                        "lote": lt.get("lote"),
                        "fecha_vencimiento": lt.get("fecha_vencimiento"),
                        "neg": -tomar,
                        "cantidad": tomar,
                        "id_entrega": id_entrega,
                        "nro_orden": ent.get("nro_orden"),
                        "id_usuario": usuario.get("id_usuario"),
                    })
                    movimientos += 1
                    pend -= tomar
                self.db.execute(text("UPDATE rida.entrega_detalle SET cantidad_despachada=:c WHERE id_detalle=:id"), {"c": cantidad, "id": det["id_detalle"]})

        set_parts = ["estado='DESPACHADA'", "estado_despacho='DESPACHADA'", "fecha_despacho=NOW()", "id_usuario_despacha=:usr"]
        if data.get("transporte"):
            set_parts.append("transporte=:transporte")
        if data.get("placa"):
            set_parts.append("placa=:placa")
        if data.get("nombre_quien_recibe") or data.get("responsable"):
            set_parts.append("responsable=:responsable")
        params = {"id_entrega": id_entrega, "usr": usuario.get("id_usuario"),
                  "transporte": data.get("transporte"), "placa": data.get("placa"),
                  "responsable": data.get("nombre_quien_recibe") or data.get("responsable")}
        self.db.execute(text(f"UPDATE rida.entrega SET {', '.join(set_parts)} WHERE id_entrega=:id_entrega"), params)

        if ent.get("id_solicitud"):
            # v2.85: ya no se mantiene rida.solicitud_articulo. El seguimiento
            # de "atendido" queda en rida.entrega_beneficiario (que si existe)
            # y en el plan_asignacion_detalle si el despacho viene de un plan.
            self.db.execute(text("""
                UPDATE rida.plan_asignacion_detalle pad
                   SET estado_linea = 'DESPACHADA',
                       id_entrega = :id_entrega
                  FROM rida.plan_asignacion pa
                 WHERE pa.id_plan = pad.id_plan
                   AND pa.id_solicitud = :id_solicitud
                   AND pad.id_articulo = ANY(:arts)
                   AND pad.estado_linea IN ('ASIGNADA','PARCIAL','PENDIENTE')
            """), {"id_entrega": id_entrega, "id_solicitud": ent["id_solicitud"],
                   "arts": [int(d["id_articulo"]) for d in detalles if d.get("id_articulo")]})

        self.db.commit()
        return {
            "id_entrega": id_entrega,
            "despachado": True,
            "estado": "DESPACHADA",
            "estado_despacho": "DESPACHADA",
            "nro_orden": ent.get("nro_orden"),
            "movimientos_creados": movimientos,
        }

    def listar_pecosas(self, usuario: dict, *, id_solicitud: Optional[int] = None,
                       id_almacen: Optional[int] = None, tipo: Optional[str] = None,
                       estado: Optional[str] = None, estado_despacho: Optional[str] = None,
                       id_evento_rida: Optional[int] = None, id_departamento: Optional[int] = None,
                       id_municipio: Optional[int] = None, q: Optional[str] = None,
                       fecha_desde: Optional[str] = None, fecha_hasta: Optional[str] = None,
                       order_by: Optional[str] = None,
                       limit: int = 100, skip: int = 0, todos: bool = False):
        conds = ["1=1"]
        params: dict[str, Any] = {}
        usuario = usuario or {}
        if not self._es_admin(usuario):
            rol = usuario.get("id_rol")
            if rol == 6 and usuario.get("id_municipio"):
                conds.append("COALESCE(s.id_municipio, a.id_municipio) = :u_municipio")
                params["u_municipio"] = usuario["id_municipio"]
            elif usuario.get("id_municipio"):
                conds.append("COALESCE(s.id_municipio, a.id_municipio) = :u_municipio")
                params["u_municipio"] = usuario["id_municipio"]
            elif usuario.get("id_departamento"):
                conds.append("COALESCE(s.id_departamento, a.id_departamento) = :u_departamento")
                params["u_departamento"] = usuario["id_departamento"]
        if id_solicitud:
            conds.append("e.id_solicitud=:id_solicitud")
            params["id_solicitud"] = id_solicitud
        if id_almacen:
            self._get_almacen_or_404(id_almacen, usuario)
            conds.append("e.id_almacen=:id_almacen")
            params["id_almacen"] = id_almacen
        if tipo:
            conds.append("e.tipo=:tipo")
            params["tipo"] = tipo
        if estado:
            conds.append("e.estado=:estado")
            params["estado"] = estado
        if estado_despacho:
            conds.append("e.estado_despacho=:estado_despacho")
            params["estado_despacho"] = estado_despacho
        if id_evento_rida:
            conds.append("s.id_evento_rida=:id_evento_rida")
            params["id_evento_rida"] = id_evento_rida
        if id_departamento:
            conds.append("s.id_departamento=:id_departamento")
            params["id_departamento"] = id_departamento
        if id_municipio:
            conds.append("s.id_municipio=:id_municipio")
            params["id_municipio"] = id_municipio
        if q:
            conds.append("(LOWER(COALESCE(e.nro_orden,'')) LIKE LOWER(:q) OR LOWER(COALESCE(e.responsable,'')) LIKE LOWER(:q) OR LOWER(COALESCE(e.observaciones,'')) LIKE LOWER(:q))")
            params["q"] = f"%{q}%"
        if fecha_desde:
            conds.append("COALESCE(e.fecha_salida, e.fecha_creacion) >= CAST(:desde AS timestamp)")
            params["desde"] = self._parse_date(fecha_desde)
        if fecha_hasta:
            fh = self._parse_date(fecha_hasta)
            if isinstance(fh, str) and len(fh) == 10:
                conds.append("COALESCE(e.fecha_salida, e.fecha_creacion) < (CAST(:hasta AS date) + interval '1 day')")
            else:
                conds.append("COALESCE(e.fecha_salida, e.fecha_creacion) <= CAST(:hasta AS timestamp)")
            params["hasta"] = fh
        where = " AND ".join(conds)
        order = self._order_by(order_by, {
            "reciente": "e.fecha_creacion DESC, e.id_entrega DESC",
            "fecha_desc": "e.fecha_creacion DESC, e.id_entrega DESC",
            "fecha_asc": "e.fecha_creacion ASC, e.id_entrega ASC",
        }, "e.fecha_creacion DESC, e.id_entrega DESC")
        froms = """
            FROM rida.entrega e
            LEFT JOIN rida.solicitud s ON s.id_solicitud = e.id_solicitud
            LEFT JOIN rida.almacen a ON a.id_almacen = e.id_almacen
            LEFT JOIN shared.municipio m ON m.id = s.id_municipio
            LEFT JOIN shared.departamento dep ON dep.id = s.id_departamento
        """
        page, qp = self._page_params(params, limit, skip, todos)
        total = self._first(f"SELECT COUNT(*) AS total {froms} WHERE {where}", params) or {"total": 0}
        rows = self._all(f"""
            SELECT
                e.id_entrega, e.id_solicitud, s.id_evento_rida, s.id_modalidad, e.id_almacen, a.nombre AS almacena_nombre,
                e.tipo, e.nro_orden, e.estado, e.estado_despacho, e.estado_nuevo, e.responsable, e.transporte,
                e.placa, e.fecha_salida, e.fecha_despacho, e.fecha_entrega, e.observaciones, e.observaciones_acta,
                s.etapa AS solicitud_etapa, s.id_municipio, m.nombre AS municipio, s.id_departamento, dep.nombre AS departamento,
                COUNT(DISTINCT ed.id_detalle) AS detalles,
                COALESCE(SUM(ed.cantidad),0) AS cantidad_solicitada,
                COALESCE(SUM(CASE WHEN ed.cantidad_despachada > 0 THEN ed.cantidad_despachada WHEN e.estado_despacho='DESPACHADA' THEN ed.cantidad ELSE 0 END),0) AS cantidad_despachada,
                COALESCE(SUM(ed.cantidad_entregada_acumulada),0) AS cantidad_entregada,
                COUNT(DISTINCT m2.id_movimiento) AS movimientos,
                COUNT(DISTINCT eb.id_entrega_beneficiario) AS entregas_familia,
                COUNT(DISTINCT em.id_entrega_maquinaria) AS controles_maquinaria,
                COUNT(DISTINCT ae.id_acta_entrega) AS actas
            {froms}
            LEFT JOIN rida.entrega_detalle ed ON ed.id_entrega = e.id_entrega
            LEFT JOIN rida.almacen_movimiento m2 ON m2.referencia_tipo='PECOSA' AND m2.referencia_id = e.id_entrega
            LEFT JOIN rida.entrega_beneficiario eb ON eb.id_entrega = e.id_entrega
            LEFT JOIN rida.entrega_maquinaria em ON em.id_entrega = e.id_entrega
            LEFT JOIN rida.acta_entrega ae ON ae.id_entrega = e.id_entrega
            WHERE {where}
            GROUP BY e.id_entrega, e.id_solicitud, s.id_evento_rida, s.id_modalidad, e.id_almacen, a.nombre,
                     e.tipo, e.nro_orden, e.estado, e.estado_despacho, e.estado_nuevo, e.responsable,
                     e.transporte, e.placa, e.fecha_salida, e.fecha_despacho, e.fecha_entrega, e.observaciones,
                     e.observaciones_acta, s.etapa, s.id_municipio, m.nombre, s.id_departamento, dep.nombre
            ORDER BY {order}
            {page}
        """, qp)
        return rows, int(total["total"] or 0)

    def listar_actas_pecosa(self, id_entrega: int, usuario: dict) -> list:
        self._obt_entrega_contexto(id_entrega, usuario)
        return self._all(
            """
            SELECT ae.*, d.nombre_original AS documento_nombre, d.path_archivo AS documento_path, d.mime_type
            FROM rida.acta_entrega ae
            LEFT JOIN repositorio.documentos d ON d.id_documento = ae.id_documento
            WHERE ae.id_entrega = :id
            ORDER BY ae.id_acta_entrega DESC
            """,
            {"id": id_entrega},
        )

    def obtener_pecosa(self, id_entrega: int, usuario: dict) -> dict:
        ent = self._obt_entrega_contexto(id_entrega, usuario)
        row = self._first(
            """
            SELECT e.*, s.id_evento_rida, s.id_modalidad, s.etapa AS solicitud_etapa,
                   s.id_municipio AS solicitud_municipio, s.id_departamento AS solicitud_departamento,
                   m.nombre AS municipio, dep.nombre AS departamento, al.nombre AS almacen_nombre
            FROM rida.entrega e
            LEFT JOIN rida.solicitud s ON s.id_solicitud = e.id_solicitud
            LEFT JOIN shared.municipio m ON m.id = COALESCE(s.id_municipio, e.id_almacen)
            LEFT JOIN shared.departamento dep ON dep.id = COALESCE(s.id_departamento, e.id_almacen)
            LEFT JOIN rida.almacen al ON al.id_almacen = e.id_almacen
            WHERE e.id_entrega = :id
            """,
            {"id": id_entrega},
        )
        if not row:
            raise Exception("PECOSA no encontrada")
        row["detalle"] = self._all(
            """
            SELECT ed.*, a.codigo AS codigo_articulo, a.nombre AS articulo, a.unidad_de_medida, a.controla_lote, a.controla_vencimiento
            FROM rida.entrega_detalle ed
            LEFT JOIN rida.cat_articulo a ON a.id_articulo = ed.id_articulo
            WHERE ed.id_entrega = :id
            ORDER BY ed.id_detalle
            """,
            {"id": id_entrega},
        )
        row["movimientos"] = self._all(
            """
            SELECT m.*, a.codigo AS codigo_articulo, a.nombre AS articulo, a.unidad_de_medida
            FROM rida.almacen_movimiento m
            LEFT JOIN rida.cat_articulo a ON a.id_articulo = m.id_articulo
            WHERE m.referencia_tipo='PECOSA' AND m.referencia_id = :id
            ORDER BY m.fecha_movimiento, m.id_movimiento
            """,
            {"id": id_entrega},
        )
        row["entregas_beneficiario"] = self._first(
            """
            SELECT COUNT(*) AS total,
                   COUNT(*) FILTER (WHERE cumple_evidencia) AS con_evidencia,
                   COUNT(*) FILTER (WHERE NOT cumple_evidencia) AS sin_evidencia
            FROM rida.v_entrega_evidencia_cumplimiento
            WHERE id_entrega = :id
            """,
            {"id": id_entrega},
        ) or {}
        row["maquinaria"] = self._all(
            """
            SELECT em.*, i.codigo AS codigo_insumo, i.nombre AS insumo
            FROM rida.entrega_maquinaria em
            LEFT JOIN rida.cat_insumo_rehabilitacion i ON i.id_insumo = em.id_insumo_rehabilitacion
            WHERE em.id_entrega = :id
            ORDER BY em.id_entrega_maquinaria
            """,
            {"id": id_entrega},
        )
        row["actas"] = self._all(
            """
            SELECT ae.*, d.nombre_original AS documento_nombre, d.path_archivo AS documento_path
            FROM rida.acta_entrega ae
            LEFT JOIN repositorio.documentos d ON d.id_documento = ae.id_documento
            WHERE ae.id_entrega = :id
            ORDER BY ae.id_acta_entrega DESC
            """,
            {"id": id_entrega},
        )
        return row

    def crear_acta_entrega(self, id_entrega: int, data: dict, usuario: dict, tipo: str) -> dict:
        if tipo not in ("ACTA_ENTREGA", "ACTA_ENTREGA_MUNICIPIO", "ACTA_DESCARGO", "ACTA_RECEPCION_UMEE"):
            raise Exception("Tipo de acta no válido")
        ent = self._obt_entrega_contexto(id_entrega, usuario)
        if not self._puede_escribir_almacenes(usuario):
            raise Exception("No autorizado para registrar actas")
        row_ent = self._first("SELECT id_almacen FROM rida.entrega WHERE id_entrega=:id", {"id": id_entrega})
        if row_ent and row_ent.get("id_almacen"):
            self._get_almacen_or_404(int(row_ent["id_almacen"]), usuario, write=True)
        id_documento = self._valida_documento_repos(data.get("id_documento"))
        firmas = data.get("firmas") or []
        id_acta = self.db.execute(text("""
            INSERT INTO rida.acta_entrega (
                id_entrega, id_solicitud, id_documento, firmas, observaciones,
                fecha, id_usuario_registra, fuente, tipo, id_municipio,
                nombre_recibe, cargo_recibe, ci_recibe, lat, lon, hora_dispositivo
            )
            VALUES (
                :id_entrega, :id_solicitud, :id_documento, CAST(:firmas AS jsonb), :observaciones,
                NOW(), :id_usuario, :fuente, :tipo, :id_municipio,
                :nombre_recibe, :cargo_recibe, :ci_recibe, :lat, :lon, :hora_dispositivo
            )
            RETURNING id_acta_entrega
        """), {
            "id_entrega": id_entrega,
            "id_solicitud": ent.get("id_solicitud"),
            "id_documento": id_documento,
            "firmas": json.dumps(firmas),
            "observaciones": data.get("observaciones"),
            "id_usuario": usuario.get("id_usuario"),
            "fuente": data.get("fuente") or "ONLINE",
            "tipo": tipo,
            "id_municipio": ent.get("id_municipio"),
            "nombre_recibe": data.get("nombre_recibe") or data.get("nombre_quien_recibe"),
            "cargo_recibe": data.get("cargo_recibe"),
            "ci_recibe": data.get("ci_recibe"),
            "lat": data.get("lat"),
            "lon": data.get("lon"),
            "hora_dispositivo": self._parse_dt(data.get("hora_dispositivo")),
        }).scalar()
        if tipo in ("ACTA_ENTREGA", "ACTA_ENTREGA_MUNICIPIO", "ACTA_RECEPCION_UMEE"):
            self.db.execute(text("""
                UPDATE rida.entrega
                SET estado = 'ENTREGADA_TOTAL',
                    estado_nuevo = 'ENTREGADA_TOTAL',
                    fecha_entrega = COALESCE(fecha_entrega, NOW()),
                    responsable = COALESCE(:nombre_recibe, responsable),
                    id_documento = COALESCE(:id_documento, id_documento),
                    firmas = COALESCE(CAST(:firmas AS jsonb), firmas),
                    observaciones_acta = COALESCE(:observaciones, observaciones_acta)
                WHERE id_entrega = :id_entrega
                  AND estado_despacho = 'DESPACHADA'
            """), {
                "id_entrega": id_entrega,
                "nombre_recibe": data.get("nombre_recibe") or data.get("nombre_quien_recibe"),
                "id_documento": id_documento,
                "firmas": json.dumps(firmas),
                "observaciones": data.get("observaciones"),
            })
            self.db.execute(text("""
                UPDATE rida.entrega_detalle
                SET cantidad_entregada_acumulada = COALESCE(cantidad_despachada, cantidad)
                WHERE id_entrega = :id_entrega
            """), {"id_entrega": id_entrega})
            self.db.execute(text("""
                UPDATE rida.entrega_beneficiario
                SET id_acta_entrega = :id_acta
                WHERE id_entrega = :id_entrega
            """), {"id_acta": id_acta, "id_entrega": id_entrega})
        self.db.commit()
        return {"id_acta_entrega": id_acta, "tipo": tipo, "id_entrega": id_entrega}

    def registrar_maquinaria(self, data: dict, usuario: dict) -> dict:
        if not self._puede_escribir_almacenes(usuario):
            raise Exception("No autorizado para registrar maquinaria")
        id_solicitud = data.get("id_solicitud")
        id_entrega = data.get("id_entrega")
        if not id_solicitud:
            raise Exception("id_solicitud es obligatorio")
        sol = self._first(
            """
            SELECT s.id_solicitud, s.id_modalidad, s.id_evento_rida, s.id_municipio, s.id_departamento, mo.codigo AS modalidad_codigo
            FROM rida.solicitud s
            JOIN rida.cat_modalidad mo ON mo.id_modalidad = s.id_modalidad
            WHERE s.id_solicitud = :id
            """,
            {"id": id_solicitud},
        )
        if not sol:
            raise Exception("Solicitud no encontrada")
        if "REHABILITACION" not in (sol.get("modalidad_codigo") or ""):
            raise Exception("El control de maquinaria es solo para modalidades de rehabilitación")
        local_uuid = data.get("local_uuid") or uuid.uuid4()
        existente = self._first("SELECT id_entrega_maquinaria, id_solicitud FROM rida.entrega_maquinaria WHERE local_uuid=:u", {"u": local_uuid})
        if existente:
            if existente["id_solicitud"] != id_solicitud:
                raise Exception("local_uuid ya pertenece a otra solicitud")
            return {"id_entrega_maquinaria": existente["id_entrega_maquinaria"], "local_uuid": str(local_uuid), "creado": False}
        if id_entrega:
            ent = self._first("SELECT id_entrega, id_solicitud FROM rida.entrega WHERE id_entrega=:id", {"id": id_entrega})
            if not ent:
                raise Exception("PECOSA no encontrada")
            if ent.get("id_solicitud") != id_solicitud:
                raise Exception("La PECOSA no pertenece a esta solicitud")
        if data.get("id_insumo_rehabilitacion"):
            ins = self._first("SELECT id_insumo FROM rida.cat_insumo_rehabilitacion WHERE id_insumo=:id", {"id": data["id_insumo_rehabilitacion"]})
            if not ins:
                raise Exception("Insumo de rehabilitación no válido")
        id_maq = self.db.execute(text("""
            INSERT INTO rida.entrega_maquinaria (
                local_uuid, id_solicitud, id_entrega, id_insumo_rehabilitacion, tipo_maquinaria, placa,
                operador_nombre, operador_ci, cantidad_horas, cantidad_dias, fecha_desde, fecha_hasta,
                lat, lon, fuente, dispositivo_id, observaciones, id_usuario_crea, fecha_creacion, fecha_modificacion
            )
            VALUES (
                :local_uuid, :id_solicitud, :id_entrega, :id_insumo_rehabilitacion, :tipo_maquinaria, :placa,
                :operador_nombre, :operador_ci, :cantidad_horas, :cantidad_dias, :fecha_desde, :fecha_hasta,
                :lat, :lon, :fuente, :dispositivo_id, :observaciones, :id_usuario, NOW(), NOW()
            )
            RETURNING id_entrega_maquinaria
        """), {
            **{k: v for k, v in data.items() if k in {
                "id_entrega", "id_insumo_rehabilitacion", "tipo_maquinaria", "placa", "operador_nombre",
                "operador_ci", "cantidad_horas", "cantidad_dias", "fecha_desde", "fecha_hasta", "lat", "lon",
                "dispositivo_id", "observaciones"
            }},
            "id_solicitud": id_solicitud,
            "local_uuid": local_uuid,
            "fuente": data.get("fuente") or "ONLINE",
            "id_usuario": usuario.get("id_usuario"),
        }).scalar()
        self.db.commit()
        return {"id_entrega_maquinaria": id_maq, "local_uuid": str(local_uuid), "creado": True}

    def entregar_beneficiario(self, id_entrega: int, data: dict, usuario: dict) -> dict:
        ent = self._obt_entrega_contexto(id_entrega, usuario)
        if not self._puede_escribir_almacenes(usuario):
            raise Exception("No autorizado para registrar entregas a beneficiarios")
        row_ent = self._first("SELECT id_almacen, estado, estado_despacho FROM rida.entrega WHERE id_entrega=:id", {"id": id_entrega})
        if row_ent and row_ent.get("id_almacen"):
            self._get_almacen_or_404(int(row_ent["id_almacen"]), usuario, write=True)
        if (row_ent or {}).get("estado") == "CERRADA":
            raise Exception("CONFLICTO: La PECOSA está cerrada; no se pueden registrar entregas")
        if (row_ent or {}).get("estado_despacho") != "DESPACHADA":
            raise Exception("La PECOSA debe estar DESPACHADA antes de entregar a beneficiarios")
        fam = data.get("id_familia")
        local_uuid = data.get("local_uuid")
        fuente = data.get("fuente") or "ONLINE"
        if fuente not in ("ONLINE", "OFFLINE"):
            raise Exception("fuente debe ser ONLINE u OFFLINE")
        if not local_uuid:
            local_uuid = uuid.uuid4()

        existente = self._first(
            """
            SELECT id_entrega_beneficiario, id_entrega, id_acta_entrega
            FROM rida.entrega_beneficiario
            WHERE local_uuid = :u
            """,
            {"u": local_uuid},
        )
        if existente:
            if existente["id_entrega"] != id_entrega:
                raise Exception("local_uuid ya pertenece a otra PECOSA")
            vinculadas = self._vincular_evidencias_pendientes(existente["id_entrega_beneficiario"], local_uuid, id_entrega)
            self.db.commit()
            return {
                "id_entrega_beneficiario": existente["id_entrega_beneficiario"],
                "local_uuid": str(local_uuid),
                "creado": False,
                "evidencias_vinculadas": vinculadas,
                "id_acta_entrega": existente.get("id_acta_entrega"),
            }

        if ent.get("estado") in ("ENTREGADA_TOTAL", "CERRADA"):
            raise Exception("PECOSA ya entregada/cerrada")
        if ent.get("estado_despacho") != "DESPACHADA":
            raise Exception("La PECOSA debe estar DESPACHADA antes de registrar entregas por familia")

        if not ent.get("id_evento_rida"):
            raise Exception("La PECOSA no tiene solicitud/evento asociado; no se puede validar la familia")
        familia, codigo = self._valida_familia_en_solicitud(fam, ent["id_evento_rida"], data.get("codigo_familia"))
        self._valida_beneficiario(fam, data.get("ci_jefe_familia"), data.get("nombre_jefe_familia"))

        dup = self._first(
            "SELECT 1 FROM rida.entrega_beneficiario WHERE id_entrega=:e AND id_familia=:f",
            {"e": id_entrega, "f": fam},
        )
        if dup:
            raise Exception("Esta familia ya fue registrada en esta PECOSA")

        id_usuario_entrega = self._valida_usuario(data.get("id_usuario_entrega"), usuario)
        id_documento = self._valida_documento_repos(data.get("id_documento_lista_firmada"))
        id_acta = data.get("id_acta_entrega")
        if id_acta:
            ok_acta = self._first(
                "SELECT 1 AS ok FROM rida.acta_entrega WHERE id_acta_entrega=:id AND id_entrega=:e",
                {"id": id_acta, "e": id_entrega},
            )
            if not ok_acta:
                raise Exception("id_acta_entrega no corresponde a esta PECOSA")
        hora_dispositivo = self._parse_dt(data.get("hora_dispositivo")) or datetime.now()
        fecha_entrega = self._parse_dt(data.get("fecha_hora_entrega")) or datetime.now()
        cantidad_total = sum(float(d.get("cantidad") or 0) for d in data.get("detalle", []))

        sql = text("""
            INSERT INTO rida.entrega_beneficiario (
                id_entrega,id_familia,cantidad,fecha,codigo_familia,ci_jefe_familia,nombre_jefe_familia,metodo_verificacion,
                id_usuario_entrega,fecha_hora_entrega,id_acta_entrega,id_documento_lista_firmada,testigo_nombre,
                testigo_ci,parentesco,tipo_documento,observaciones,id_usuario_crea,fecha_creacion,fecha_modificacion,
                local_uuid,fuente,hora_dispositivo,hora_servidor,lat,lon,precision_m,dispositivo_id
            )
            VALUES (
                :id_entrega,:id_familia,:cantidad,:fecha,:codigo_familia,:ci_jefe_familia,:nombre_jefe_familia,:metodo_verificacion,
                :id_usuario_entrega,:fecha_hora_entrega,:id_acta_entrega,:id_documento_lista_firmada,:testigo_nombre,
                :testigo_ci,:parentesco,:tipo_documento,:observaciones,:id_usuario_crea,NOW(),NOW(),
                :local_uuid,:fuente,:hora_dispositivo,NOW(),:lat,:lon,:precision_m,:dispositivo_id
            )
            RETURNING id_entrega_beneficiario
        """)
        id_eb = self.db.execute(sql, {
            **{
                k: v for k, v in data.items()
                if k in {
                    "id_familia", "ci_jefe_familia", "nombre_jefe_familia", "metodo_verificacion",
                    "fecha_hora_entrega", "testigo_nombre", "testigo_ci", "parentesco",
                    "tipo_documento", "observaciones", "lat", "lon", "precision_m",
                }
            },
            "id_entrega": id_entrega,
            "cantidad": cantidad_total,
            "fecha": fecha_entrega.date() if fecha_entrega else None,
            "fecha_hora_entrega": fecha_entrega,
            "codigo_familia": codigo,
            "id_usuario_entrega": id_usuario_entrega,
            "id_acta_entrega": id_acta,
            "id_documento_lista_firmada": id_documento,
            "id_usuario_crea": usuario.get("id_usuario"),
            "local_uuid": local_uuid,
            "fuente": fuente,
            "hora_dispositivo": hora_dispositivo,
            "dispositivo_id": data.get("dispositivo_id"),
        }).scalar()
        vinculadas = self._vincular_evidencias_pendientes(id_eb, local_uuid, id_entrega)

        total_pend = 0
        for d in data.get("detalle", []):
            cantidad = float(d.get("cantidad") or 0)
            rowd = self.db.execute(text("""
                SELECT COALESCE(cantidad_despachada,0) as desp, COALESCE(cantidad_entregada_acumulada,0) as ent
                FROM rida.entrega_detalle
                WHERE id_entrega=:e AND id_articulo=:a AND COALESCE(lote,'')=COALESCE(:lote,'')
            """), {"e": id_entrega, "a": d['id_articulo'], "lote": d.get('lote')}).mappings().first()
            if not rowd:
                raise Exception("Detalle no encontrado en PECOSA")
            if cantidad > float(rowd['desp']) - float(rowd['ent']):
                raise Exception("Cantidad excede pendiente por entregar")
            self.db.execute(text("""
                INSERT INTO rida.almacen_entrega_beneficiario_detalle (id_entrega_beneficiario,id_articulo,lote,fecha_vencimiento,cantidad_entregada)
                VALUES (:id_eb,:id_articulo,:lote,:fecha_vencimiento,:cantidad)
            """), {"id_eb": id_eb, **d})
            self.db.execute(text("""
                UPDATE rida.entrega_detalle SET cantidad_entregada_acumulada = COALESCE(cantidad_entregada_acumulada,0) + :cantidad
                WHERE id_entrega = :id_entrega AND id_articulo = :id_articulo AND COALESCE(lote,'') = COALESCE(:lote,'')
            """), {"id_entrega": id_entrega, "cantidad": cantidad, **{k: v for k, v in d.items() if k in ['id_articulo', 'lote', 'fecha_vencimiento']}})
            total_pend += float(rowd['desp']) - float(rowd['ent']) - cantidad

        if total_pend <= 0:
            self.db.execute(text("UPDATE rida.entrega SET estado='ENTREGADA_TOTAL', estado_despacho='DESPACHADA' WHERE id_entrega=:id"), {"id": id_entrega})
        else:
            self.db.execute(text("UPDATE rida.entrega SET estado='ENTREGADA_PARCIAL' WHERE id_entrega=:id AND estado!='ENTREGADA_TOTAL'"), {"id": id_entrega})
        self.db.commit()
        return {
            "id_entrega_beneficiario": id_eb,
            "local_uuid": str(local_uuid),
            "creado": True,
            "evidencias_vinculadas": vinculadas,
            "estado": "ENTREGADA_TOTAL" if total_pend <= 0 else "ENTREGADA_PARCIAL",
        }

    def _parse_dt(self, value: Any) -> Optional[datetime]:
        if not value:
            return None
        if isinstance(value, datetime):
            return value.replace(tzinfo=None)
        try:
            return datetime.fromisoformat(str(value).replace("Z", "+00:00")).replace(tzinfo=None)
        except ValueError:
            raise Exception(f"Fecha/hora inválida: {value}")

    def _contexto_para_documento(self, *, id_entrega_beneficiario: Optional[int] = None,
                                  local_uuid_entrega: Optional[uuid.UUID] = None,
                                  id_entrega: Optional[int] = None) -> dict:
        if id_entrega_beneficiario:
            ctx = self._first(
                """
                SELECT eb.id_entrega_beneficiario, eb.local_uuid, eb.id_entrega,
                       et.id_solicitud, et.tipo, s.id_evento_rida,
                       s.id_municipio, s.id_departamento, m.id_provincia, m.codigo_ine
                FROM rida.entrega_beneficiario eb
                JOIN rida.entrega et ON et.id_entrega = eb.id_entrega
                LEFT JOIN rida.solicitud s ON s.id_solicitud = et.id_solicitud
                LEFT JOIN shared.municipio m ON m.id = s.id_municipio
                WHERE eb.id_entrega_beneficiario = :id
                """,
                {"id": id_entrega_beneficiario},
            )
            if not ctx:
                raise Exception("Entrega por familia no encontrada")
            ctx["modo"] = "entrega_beneficiario"
            return ctx
        if local_uuid_entrega:
            ctx = self._first(
                """
                SELECT eb.id_entrega_beneficiario, eb.local_uuid, eb.id_entrega,
                       et.id_solicitud, et.tipo, s.id_evento_rida,
                       s.id_municipio, s.id_departamento, m.id_provincia, m.codigo_ine
                FROM rida.entrega_beneficiario eb
                JOIN rida.entrega et ON et.id_entrega = eb.id_entrega
                LEFT JOIN rida.solicitud s ON s.id_solicitud = et.id_solicitud
                LEFT JOIN shared.municipio m ON m.id = s.id_municipio
                WHERE eb.local_uuid = :u
                """,
                {"u": local_uuid_entrega},
            )
            if ctx:
                ctx["modo"] = "entrega_beneficiario"
                return ctx
        if id_entrega:
            ctx = self._first(
                """
                SELECT NULL::bigint AS id_entrega_beneficiario, NULL::uuid AS local_uuid, e.id_entrega,
                       e.id_solicitud, e.tipo, s.id_evento_rida,
                       s.id_municipio, s.id_departamento, m.id_provincia, m.codigo_ine
                FROM rida.entrega e
                LEFT JOIN rida.solicitud s ON s.id_solicitud = e.id_solicitud
                LEFT JOIN shared.municipio m ON m.id = s.id_municipio
                WHERE e.id_entrega = :id
                """,
                {"id": id_entrega},
            )
            if ctx:
                ctx["modo"] = "entrega"
                return ctx
        raise Exception("Debe existir id_entrega_beneficiario, local_uuid_entrega o id_entrega válido")

    def subir_evidencia(self, *, data: dict, contents: bytes, usuario: dict) -> dict:
        if not self._puede_escribir_almacenes(usuario):
            raise Exception("No autorizado para subir evidencias")
        tipo_evidencia = data.get("tipo_evidencia")
        if not tipo_evidencia:
            raise Exception("tipo_evidencia es obligatorio")
        local_uuid_evidencia = data.get("local_uuid_evidencia") or uuid.uuid4()
        existente = self._first(
            """
            SELECT id_entrega_evidencia, id_entrega_beneficiario, sync_status, id_documento_servidor
            FROM rida.entrega_evidencia
            WHERE local_uuid_evidencia = :u
            """,
            {"u": local_uuid_evidencia},
        )
        if existente:
            return {
                "id_entrega_evidencia": existente["id_entrega_evidencia"],
                "local_uuid_evidencia": str(local_uuid_evidencia),
                "creado": False,
                "sync_status": existente["sync_status"],
            }
        ctx = self._contexto_para_documento(
            id_entrega_beneficiario=data.get("id_entrega_beneficiario"),
            local_uuid_entrega=data.get("local_uuid_entrega"),
            id_entrega=data.get("id_entrega"),
        )
        ent_ctx = self._obt_entrega_contexto(ctx["id_entrega"], usuario)
        row_ent = self._first("SELECT id_almacen FROM rida.entrega WHERE id_entrega=:id", {"id": ctx["id_entrega"]})
        if row_ent and row_ent.get("id_almacen"):
            self._get_almacen_or_404(int(row_ent["id_almacen"]), usuario, write=True)
        hora_dispositivo = self._parse_dt(data.get("hora_dispositivo"))
        lat = data.get("lat")
        lon = data.get("lon")
        if tipo_evidencia in ("FOTO_ENTREGA", "FOTO_IDENTIFICACION", "FOTO_BENEFICIARIO"):
            if hora_dispositivo is None or lat is None or lon is None:
                raise Exception("Las fotos de entrega/identificación exigen lat, lon y hora_dispositivo")
        ruta, mime, tam, sha = self._guardar_evidencia_file(
            contents=contents,
            filename=data.get("archivo_nombre") or "evidencia",
            mime=data.get("archivo_tipo_mime"),
            id_municipio=ctx.get("id_municipio"),
        )
        id_documento = self.db.execute(text("""
            INSERT INTO repositorio.documentos (
                id_evento_rida, origen, id_tipo_documento, nombre_original, path_archivo,
                tamano_bytes, hash_sha256, id_usuario_subio, id_municipio, id_departamento,
                id_provincia, fecha_documento, nombre_documento, observaciones, tiene_firma_digital
            )
            VALUES (
                :id_evento_rida, 'RIDA',
                (SELECT id_tipo_documento FROM repositorio.tipo_documento WHERE codigo = 'evidencia_entrega' LIMIT 1),
                :nombre_original, :path_archivo, :tamano_bytes, :hash_sha256, :usuario,
                :id_municipio, :id_departamento, :id_provincia, CURRENT_DATE, :nombre_documento,
                :observaciones, FALSE
            )
            RETURNING id_documento
        """), {
            "id_evento_rida": ctx.get("id_evento_rida"),
            "nombre_original": data.get("archivo_nombre") or f"evidencia_{local_uuid_evidencia}.jpg",
            "path_archivo": ruta,
            "tamano_bytes": tam,
            "hash_sha256": sha,
            "usuario": usuario.get("id_usuario"),
            "id_municipio": ctx.get("id_municipio"),
            "id_departamento": ctx.get("id_departamento"),
            "id_provincia": ctx.get("id_provincia"),
            "nombre_documento": f"Evidencia {tipo_evidencia}",
            "observaciones": data.get("observaciones"),
        }).scalar()
        resuelto = ctx.get("modo") == "entrega_beneficiario"
        sync_status = "SINCRONIZADO" if resuelto else "PENDIENTE"
        id_ev = self.db.execute(text("""
            INSERT INTO rida.entrega_evidencia (
                local_uuid_evidencia, local_uuid_entrega, id_entrega_beneficiario, id_entrega,
                id_acta_entrega, id_documento_servidor, tipo_evidencia, archivo_nombre, archivo_tipo_mime,
                archivo_tamano_bytes, archivo_hash_sha256, ruta_local, lat, lon, precision_m,
                hora_dispositivo, hora_servidor, fuente, dispositivo_id, id_usuario_captura,
                sync_status, sincronizado_en, es_principal, fecha_captura, observaciones
            )
            VALUES (
                :local_uuid_evidencia, :local_uuid_entrega, :id_entrega_beneficiario, :id_entrega,
                :id_acta_entrega, :id_documento_servidor, :tipo_evidencia, :archivo_nombre, :archivo_tipo_mime,
                :archivo_tamano_bytes, :archivo_hash_sha256, :ruta_local, :lat, :lon, :precision_m,
                :hora_dispositivo, NOW(), :fuente, :dispositivo_id, :id_usuario_captura,
                :sync_status, :sincronizado_en, :es_principal, COALESCE(:fecha_captura, NOW()), :observaciones
            )
            RETURNING id_entrega_evidencia
        """), {
            "local_uuid_evidencia": local_uuid_evidencia,
            "local_uuid_entrega": ctx.get("local_uuid") or data.get("local_uuid_entrega"),
            "id_entrega_beneficiario": ctx.get("id_entrega_beneficiario") if resuelto else None,
            "id_entrega": ctx["id_entrega"],
            "id_acta_entrega": data.get("id_acta_entrega"),
            "id_documento_servidor": id_documento,
            "tipo_evidencia": tipo_evidencia,
            "archivo_nombre": data.get("archivo_nombre") or f"evidencia_{local_uuid_evidencia}",
            "archivo_tipo_mime": mime,
            "archivo_tamano_bytes": tam,
            "archivo_hash_sha256": sha,
            "ruta_local": data.get("ruta_local"),
            "lat": lat,
            "lon": lon,
            "precision_m": data.get("precision_m"),
            "hora_dispositivo": hora_dispositivo or datetime.now(),
            "fuente": data.get("fuente") or "OFFLINE",
            "dispositivo_id": data.get("dispositivo_id"),
            "id_usuario_captura": usuario.get("id_usuario"),
            "sync_status": sync_status,
            "sincronizado_en": datetime.now() if resuelto else None,
            "es_principal": bool(data.get("es_principal", True)),
            "fecha_captura": self._parse_dt(data.get("fecha_captura")),
            "observaciones": data.get("observaciones"),
        }).scalar()
        self.db.commit()
        return {
            "id_entrega_evidencia": id_ev,
            "id_documento_servidor": id_documento,
            "local_uuid_evidencia": str(local_uuid_evidencia),
            "creado": True,
            "sync_status": sync_status,
            "path": ruta,
        }

    def listar_entregas_beneficiario(self, id_entrega: int, usuario: dict, *, limit: int = 100, skip: int = 0,
                                     todos: bool = False, q: Optional[str] = None,
                                     evidencia: Optional[Literal["completa", "incompleta"]] = None,
                                     id_familia: Optional[int] = None, fecha_desde: Optional[str] = None,
                                     fecha_hasta: Optional[str] = None, order_by: Optional[str] = None):
        self._obt_entrega_contexto(id_entrega, usuario)
        where = ["v.id_entrega = :id_entrega"]
        p: dict[str, Any] = {"id_entrega": id_entrega}
        if q:
            where.append("""
                (
                    LOWER(COALESCE(v.tipo_entrega,'')) LIKE LOWER(:q)
                    OR LOWER(COALESCE(eb.ci_jefe_familia,'')) LIKE LOWER(:q)
                    OR LOWER(COALESCE(eb.nombre_jefe_familia,'')) LIKE LOWER(:q)
                    OR LOWER(COALESCE(eb.codigo_familia,'')) LIKE LOWER(:q)
                    OR CAST(v.local_uuid AS TEXT) = :q_raw
                )
            """)
            p["q"] = f"%{q}%"
            p["q_raw"] = str(q)
        if evidencia == "completa":
            where.append("v.cumple_evidencia IS TRUE")
        elif evidencia == "incompleta":
            where.append("COALESCE(v.cumple_evidencia, FALSE) IS FALSE")
        if id_familia:
            where.append("eb.id_familia = :id_familia")
            p["id_familia"] = id_familia
        if fecha_desde:
            where.append("eb.fecha_hora_entrega >= CAST(:fecha_desde AS timestamp)")
            p["fecha_desde"] = self._parse_date(fecha_desde)
        if fecha_hasta:
            fh = self._parse_date(fecha_hasta)
            if isinstance(fh, str) and len(fh) == 10:
                where.append("eb.fecha_hora_entrega < (CAST(:fecha_hasta AS date) + interval '1 day')")
            else:
                where.append("eb.fecha_hora_entrega <= CAST(:fecha_hasta AS timestamp)")
            p["fecha_hasta"] = fh
        w = " AND ".join(where)
        order = self._order_by(order_by, {
            "reciente": "eb.fecha_hora_entrega DESC NULLS LAST, eb.id_entrega_beneficiario DESC",
            "fecha_desc": "eb.fecha_hora_entrega DESC NULLS LAST, eb.id_entrega_beneficiario DESC",
            "fecha_asc": "eb.fecha_hora_entrega ASC NULLS LAST, eb.id_entrega_beneficiario ASC",
        }, "eb.fecha_hora_entrega DESC NULLS LAST, eb.id_entrega_beneficiario DESC")
        total = self.db.execute(text(f"""
            SELECT COUNT(*) AS total
            FROM rida.v_entrega_evidencia_cumplimiento v
            JOIN rida.entrega_beneficiario eb ON eb.id_entrega_beneficiario = v.id_entrega_beneficiario
            WHERE {w}
        """), p).scalar() or 0
        page, qp = self._page_params(p, limit, skip, todos)
        rows = self._all(f"""
            SELECT
                eb.*,
                v.evidencias_totales,
                v.fotos_validas,
                v.cumple_evidencia,
                COALESCE(v.evidencias_totales, 0) AS total_evidencias
            FROM rida.v_entrega_evidencia_cumplimiento v
            JOIN rida.entrega_beneficiario eb ON eb.id_entrega_beneficiario = v.id_entrega_beneficiario
            WHERE {w}
            ORDER BY {order}
            {page}
        """, qp)
        return rows, int(total or 0)

    def sincronizar_entregas_lote(self, data: dict, usuario: dict) -> dict:
        if not self._puede_escribir_almacenes(usuario):
            raise Exception("No autorizado para sincronizar entregas")
        dispositivo = data.get("dispositivo_id")
        out = {"creados": 0, "existentes": 0, "evidencias_vinculadas": 0, "errores": []}
        for item in data.get("entregas", []):
            id_entrega = item.get("id_entrega")
            try:
                if not id_entrega:
                    raise Exception("Cada entrega sincronizada requiere id_entrega")
                item["dispositivo_id"] = item.get("dispositivo_id") or dispositivo
                item["fuente"] = "OFFLINE"
                res = self.entregar_beneficiario(id_entrega, item, usuario)
                if res.get("creado"):
                    out["creados"] += 1
                else:
                    out["existentes"] += 1
                out["evidencias_vinculadas"] += int(res.get("evidencias_vinculadas") or 0)
            except Exception as exc:
                out["errores"].append({
                    "id_entrega": id_entrega,
                    "local_uuid": str(item.get("local_uuid")) if item.get("local_uuid") else None,
                    "detail": str(exc),
                })
        return out

    def pull_entregas_sync(self, usuario: dict, *, id_entrega: Optional[int] = None,
                           dispositivo_id: Optional[str] = None, id_almacen: Optional[int] = None,
                           estado_despacho: Optional[str] = None, fecha_desde: Optional[str] = None,
                           fecha_hasta: Optional[str] = None, limit: int = 200, skip: int = 0,
                           todos: bool = False):
        where = ["e.tipo IN ('AYUDA_HUMANITARIA','INSUMOS_REHABILITACION')"]
        p: dict[str, Any] = {}
        usuario = usuario or {}
        if not self._es_admin(usuario):
            if usuario.get("id_municipio"):
                where.append("(s.id_municipio=:um OR a.id_municipio=:um)")
                p["um"] = usuario["id_municipio"]
            elif usuario.get("id_departamento"):
                where.append("(s.id_departamento=:ud OR a.id_departamento=:ud)")
                p["ud"] = usuario["id_departamento"]
        if estado_despacho:
            where.append("e.estado_despacho = :estado_despacho")
            p["estado_despacho"] = estado_despacho
        else:
            where.append("e.estado_despacho='DESPACHADA'")
        if id_entrega:
            where.append("e.id_entrega=:id_entrega")
            p["id_entrega"] = id_entrega
        if id_almacen:
            self._get_almacen_or_404(id_almacen, usuario)
            where.append("e.id_almacen=:id_almacen")
            p["id_almacen"] = id_almacen
        if fecha_desde:
            where.append("COALESCE(e.fecha_despacho, e.fecha_creacion) >= CAST(:fecha_desde AS timestamp)")
            p["fecha_desde"] = self._parse_date(fecha_desde)
        if fecha_hasta:
            fh = self._parse_date(fecha_hasta)
            if isinstance(fh, str) and len(fh) == 10:
                where.append("COALESCE(e.fecha_despacho, e.fecha_creacion) < (CAST(:fecha_hasta AS date) + interval '1 day')")
            else:
                where.append("COALESCE(e.fecha_despacho, e.fecha_creacion) <= CAST(:fecha_hasta AS timestamp)")
            p["fecha_hasta"] = fh
        w = " AND ".join(where)
        total = self.db.execute(text(f"""
            SELECT COUNT(*) AS total
            FROM rida.entrega e
            LEFT JOIN rida.solicitud s ON s.id_solicitud=e.id_solicitud
            LEFT JOIN rida.almacen a ON a.id_almacen=e.id_almacen
            WHERE {w}
        """), p).scalar() or 0
        page, qp = self._page_params(p, limit, skip, todos)
        rows = self._all(f"""
            SELECT
                e.id_entrega, e.id_solicitud, e.tipo, e.nro_orden, e.estado, e.estado_despacho,
                s.id_evento_rida, s.id_municipio, s.id_departamento,
                COALESCE(SUM(GREATEST(ed.cantidad_despachada, ed.cantidad)-COALESCE(ed.cantidad_entregada_acumulada,0)),0) AS pendiente_total,
                COUNT(DISTINCT eb.id_entrega_beneficiario) AS entregas_familia,
                COUNT(DISTINCT ev.id_entrega_evidencia) AS evidencias,
                :dispositivo_id AS dispositivo_id
            FROM rida.entrega e
            LEFT JOIN rida.solicitud s ON s.id_solicitud=e.id_solicitud
            LEFT JOIN rida.almacen a ON a.id_almacen=e.id_almacen
            LEFT JOIN rida.entrega_detalle ed ON ed.id_entrega=e.id_entrega
            LEFT JOIN rida.entrega_beneficiario eb ON eb.id_entrega=e.id_entrega
            LEFT JOIN rida.entrega_evidencia ev ON ev.id_entrega=e.id_entrega
            WHERE {w}
            GROUP BY e.id_entrega, e.id_solicitud, e.tipo, e.nro_orden, e.estado, e.estado_despacho,
                     s.id_evento_rida, s.id_municipio, s.id_departamento
            ORDER BY e.fecha_despacho DESC NULLS LAST, e.id_entrega DESC
            {page}
        """, {**qp, "dispositivo_id": dispositivo_id})
        return rows, int(total or 0)

    def pendiente_entregar(self, id_entrega: int) -> dict:
        sql = text("""
        SELECT ed.id_articulo, a.nombre, ed.lote, ed.fecha_vencimiento,
               COALESCE(ed.cantidad_despachada,ed.cantidad) as despachado,
               COALESCE(ed.cantidad_entregada_acumulada,0) as entregado_acumulado,
               (COALESCE(ed.cantidad_despachada,ed.cantidad)-COALESCE(ed.cantidad_entregada_acumulada,0)) as pendiente
        FROM rida.entrega_detalle ed
        LEFT JOIN rida.cat_articulo a ON a.id_articulo=ed.id_articulo
        WHERE ed.id_entrega=:id AND (COALESCE(ed.cantidad_despachada,ed.cantidad)-COALESCE(ed.cantidad_entregada_acumulada,0)) > 0
        ORDER BY a.nombre
        """)
        rows = [dict(r) for r in self.db.execute(sql, {"id": id_entrega}).mappings().all()]
        familias = self._all("""
            SELECT eb.id_familia, eb.codigo_familia, eb.ci_jefe_familia, eb.nombre_jefe_familia
            FROM rida.entrega_beneficiario eb
            WHERE eb.id_entrega = :id
            ORDER BY eb.id_entrega_beneficiario DESC
        """, {"id": id_entrega})
        for f in familias:
            f["articulos_pendientes"] = [
                {"id_articulo": r.get("id_articulo"), "nombre": r.get("nombre"), "lote": r.get("lote"), "pendiente": r.get("pendiente")}
                for r in rows
            ]
        return {
            "id_entrega": id_entrega,
            "total_pendiente": float(sum(float(r.get("pendiente") or 0) for r in rows)),
            "detalle_pendiente": rows,
            "familias": familias,
        }

    def cerrar_pecosa(self, id_entrega: int, usuario: dict) -> dict:
        if not self._es_videci_nacional(usuario):
            raise Exception("Solo VIDECI nacional puede cerrar la PECOSA")
        ent = self._obt_entrega_contexto(id_entrega, usuario)
        if ent.get("estado") == "CERRADA":
            raise Exception("CONFLICTO: La PECOSA ya está cerrada")
        if ent.get("estado_despacho") != "DESPACHADA":
            raise Exception("La PECOSA debe estar DESPACHADA antes de cerrar")
        if ent.get("tipo") == "AYUDA_HUMANITARIA":
            entregas = self._all(
                """
                SELECT id_entrega_beneficiario, cumple_evidencia, fotos_validas
                FROM rida.v_entrega_evidencia_cumplimiento
                WHERE id_entrega = :id
                ORDER BY id_entrega_beneficiario
                """,
                {"id": id_entrega},
            )
            if not entregas:
                raise Exception("No hay entregas por familia registradas para cerrar la PECOSA")
            faltan = [r["id_entrega_beneficiario"] for r in entregas if not r["cumple_evidencia"]]
            if faltan:
                raise Exception(f"Faltan fotos de entrega/identificación con GPS en: {faltan}")
        row = self.db.execute(text("UPDATE rida.entrega SET estado='CERRADA' WHERE id_entrega=:id AND estado<>'CERRADA' RETURNING *"), {"id": id_entrega}).mappings().first()
        if not row:
            raise Exception("CONFLICTO: La PECOSA ya está cerrada")
        self.db.commit()
        return dict(row)

    def listar_stock(self, id_almacen: int, usuario: dict, *, limit: int = 100, skip: int = 0, todos: bool = False,
                     q: Optional[str] = None, id_articulo: Optional[int] = None, lote: Optional[str] = None,
                     fecha_vencimiento_desde: Optional[str] = None, fecha_vencimiento_hasta: Optional[str] = None,
                     stock_bajo: Optional[bool] = None, con_stock: Optional[bool] = None,
                     order_by: Optional[str] = None) -> tuple[list, int]:
        self._get_almacen_or_404(id_almacen, usuario)
        where = ["s.id_almacen = :id"]
        p: dict[str, Any] = {"id": id_almacen}
        if id_articulo:
            where.append("s.id_articulo = :id_articulo")
            p["id_articulo"] = id_articulo
        if lote:
            where.append("LOWER(COALESCE(s.lote,'')) LIKE LOWER(:lote)")
            p["lote"] = f"%{lote}%"
        if q:
            where.append("(LOWER(a.nombre) LIKE LOWER(:q) OR LOWER(COALESCE(s.lote,'')) LIKE LOWER(:q) OR CAST(s.id_articulo AS TEXT) LIKE :q_raw)")
            p["q"] = f"%{q}%"
            p["q_raw"] = f"%{q}%"
        if fecha_vencimiento_desde:
            where.append("s.fecha_vencimiento >= CAST(:fv_desde AS date)")
            p["fv_desde"] = self._parse_date(fecha_vencimiento_desde)
        if fecha_vencimiento_hasta:
            where.append("s.fecha_vencimiento <= CAST(:fv_hasta AS date)")
            p["fv_hasta"] = self._parse_date(fecha_vencimiento_hasta)
        if stock_bajo is True:
            where.append("s.stock_minimo IS NOT NULL AND s.cantidad_disponible <= s.stock_minimo")
        if con_stock is True:
            where.append("s.cantidad_disponible > 0")
        elif con_stock is False:
            where.append("s.cantidad_disponible <= 0")
        w = " AND ".join(where)
        order = self._order_by(order_by, {
            "articulo_asc": "a.nombre ASC, s.fecha_vencimiento NULLS LAST, s.id_stock ASC",
            "articulo_desc": "a.nombre DESC, s.fecha_vencimiento NULLS LAST, s.id_stock DESC",
            "cantidad_desc": "s.cantidad_disponible DESC, a.nombre ASC",
            "cantidad_asc": "s.cantidad_disponible ASC, a.nombre ASC",
            "vencimiento_asc": "s.fecha_vencimiento ASC NULLS LAST, a.nombre ASC",
            "vencimiento_desc": "s.fecha_vencimiento DESC NULLS LAST, a.nombre ASC",
            "reciente": "s.fecha_ultima_actualizacion DESC, s.id_stock DESC",
        }, "a.nombre ASC, s.fecha_vencimiento NULLS LAST, s.id_stock ASC")
        total = self.db.execute(text(f"SELECT COUNT(*) FROM rida.almacen_stock s LEFT JOIN rida.cat_articulo a ON a.id_articulo=s.id_articulo WHERE {w}"), p).scalar() or 0
        page, qp = self._page_params(p, limit, skip, todos)
        sql = f"""
        SELECT s.*, a.nombre as articulo_nombre, a.unidad_de_medida,
               a.peso_unitario_kg, a.volumen_unitario_m3,
               COALESCE(s.cantidad_disponible * a.peso_unitario_kg, 0) AS peso_total_kg,
               COALESCE(s.cantidad_disponible * a.volumen_unitario_m3, 0) AS volumen_total_m3,
               (s.stock_minimo IS NOT NULL AND s.cantidad_disponible <= s.stock_minimo) AS es_stock_bajo
        FROM rida.almacen_stock s
        LEFT JOIN rida.cat_articulo a ON a.id_articulo=s.id_articulo
        WHERE {w}
        ORDER BY {order} {page}
        """
        rows = self.db.execute(text(sql), qp).mappings().all()
        data = []
        for r in rows:
            d = dict(r)
            d["nombre_articulo"] = d.get("articulo_nombre")
            d["unidad"] = d.get("unidad_de_medida")
            d["articulo"] = d.get("articulo_nombre")
            data.append(d)
        return data, int(total)

    def _enrich_kardex_row(self, d: dict) -> dict:
        d["fecha"] = d.get("fecha_movimiento")
        d["nombre_articulo"] = d.get("articulo_nombre")
        d["articulo"] = d.get("articulo_nombre")
        d["unidad"] = d.get("unidad_de_medida")
        d["cantidad"] = d.get("cantidad_abs")
        d["observaciones"] = d.get("observacion")
        d["nro_orden"] = d.get("nro_documento")
        d["motivo"] = d.get("motivo_ref") or d.get("observacion")
        return d

    # === REPORTES / DASHBOARD ===
    def reportes_resumen(self, usuario: dict, *, id_departamento: Optional[int] = None,
                         id_municipio: Optional[int] = None, id_almacen: Optional[int] = None) -> dict:
        usuario = usuario or {}
        alm_where = ["1=1"]
        p: dict[str, Any] = {}
        if not self._es_admin(usuario):
            if usuario.get("id_municipio"):
                alm_where.append("a.id_municipio=:u_mun"); p["u_mun"] = usuario["id_municipio"]
            elif usuario.get("id_departamento"):
                alm_where.append("a.id_departamento=:u_dep"); p["u_dep"] = usuario["id_departamento"]
        if id_departamento:
            alm_where.append("a.id_departamento=:id_departamento"); p["id_departamento"] = id_departamento
        if id_municipio:
            alm_where.append("a.id_municipio=:id_municipio"); p["id_municipio"] = id_municipio
        if id_almacen:
            self._get_almacen_or_404(id_almacen, usuario)
            alm_where.append("a.id_almacen=:id_almacen"); p["id_almacen"] = id_almacen
        aw = " AND ".join(alm_where)

        almacenes = self._first(f"""
            SELECT COUNT(*) AS total,
                   COUNT(*) FILTER (WHERE a.estado='ACTIVO') AS activos,
                   COUNT(*) FILTER (WHERE a.estado='INACTIVO') AS inactivos
            FROM rida.almacen a WHERE {aw}
        """, p) or {}

        stock = self._first(f"""
            SELECT COUNT(*) AS items,
                   COALESCE(SUM(s.cantidad_disponible),0) AS cantidad_total,
                   COALESCE(SUM(s.cantidad_disponible * COALESCE(ar.peso_unitario_kg,0)),0) AS peso_total_kg,
                   COALESCE(SUM(s.cantidad_disponible * COALESCE(ar.volumen_unitario_m3,0)),0) AS volumen_total_m3,
                   COUNT(*) FILTER (WHERE s.stock_minimo IS NOT NULL AND s.cantidad_disponible <= s.stock_minimo) AS stock_bajo
            FROM rida.almacen_stock s
            JOIN rida.almacen a ON a.id_almacen=s.id_almacen
            LEFT JOIN rida.cat_articulo ar ON ar.id_articulo=s.id_articulo
            WHERE {aw}
        """, p) or {}

        movs = self._first(f"""
            SELECT
              COUNT(*) FILTER (WHERE m.tipo_movimiento='ENTRADA') AS entradas,
              COUNT(*) FILTER (WHERE m.tipo_movimiento='SALIDA') AS salidas,
              COUNT(*) FILTER (WHERE m.tipo_movimiento='AJUSTE') AS ajustes,
              COUNT(*) AS total
            FROM rida.almacen_movimiento m
            JOIN rida.almacen a ON a.id_almacen=m.id_almacen
            WHERE {aw}
        """, p) or {}

        pecosas = self._first(f"""
            SELECT COUNT(*) AS total,
                   COUNT(*) FILTER (WHERE e.estado_despacho='GENERADA') AS generadas,
                   COUNT(*) FILTER (WHERE e.estado_despacho='DESPACHADA') AS despachadas,
                   COUNT(*) FILTER (WHERE e.estado='CERRADA') AS cerradas
            FROM rida.entrega e
            JOIN rida.almacen a ON a.id_almacen=e.id_almacen
            WHERE {aw}
        """, p) or {}

        donaciones = self._first(f"""
            SELECT COUNT(DISTINCT ne.id_entrada) AS entradas_donacion,
                   COUNT(DISTINCT ne.id_proveedor) AS donantes,
                   COUNT(DISTINCT ne.id_evento_rida) AS eventos,
                   COALESCE(SUM(ned.cantidad),0) AS cantidad_total,
                   COALESCE(SUM(ned.peso_total_kg),0) AS peso_total_kg,
                   COALESCE(SUM(ned.volumen_total_m3),0) AS volumen_total_m3,
                   COALESCE(SUM(ned.valor_total_bs),0) AS valor_total_bs
            FROM rida.almacen_entrada ne
            JOIN rida.almacen a ON a.id_almacen=ne.id_almacen
            LEFT JOIN rida.almacen_entrada_detalle ned ON ned.id_entrada=ne.id_entrada
            WHERE {aw} AND ne.tipo='DONACION'
        """, p) or {}

        return {
            "almacenes": almacenes,
            "stock": stock,
            "movimientos": movs,
            "pecosas": pecosas,
            "donaciones": donaciones,
        }

    def reportes_donaciones(self, usuario: dict, *, id_departamento: Optional[int] = None,
                            id_municipio: Optional[int] = None, id_almacen: Optional[int] = None,
                            id_evento_rida: Optional[int] = None, id_proveedor: Optional[int] = None,
                            fecha_desde: Optional[str] = None, fecha_hasta: Optional[str] = None,
                            q: Optional[str] = None, group_by: str = "donante",
                            limit: int = 100, skip: int = 0, todos: bool = False):
        usuario = usuario or {}
        where = ["ne.tipo = 'DONACION'"]
        p: dict[str, Any] = {}
        if not self._es_admin(usuario):
            if usuario.get("id_municipio"):
                where.append("a.id_municipio=:u_mun"); p["u_mun"] = usuario["id_municipio"]
            elif usuario.get("id_departamento"):
                where.append("a.id_departamento=:u_dep"); p["u_dep"] = usuario["id_departamento"]
        if id_departamento:
            where.append("a.id_departamento=:id_departamento"); p["id_departamento"] = id_departamento
        if id_municipio:
            where.append("a.id_municipio=:id_municipio"); p["id_municipio"] = id_municipio
        if id_almacen:
            self._get_almacen_or_404(id_almacen, usuario)
            where.append("ne.id_almacen=:id_almacen"); p["id_almacen"] = id_almacen
        if id_evento_rida:
            where.append("ne.id_evento_rida=:id_evento_rida"); p["id_evento_rida"] = id_evento_rida
        if id_proveedor:
            where.append("ne.id_proveedor=:id_proveedor"); p["id_proveedor"] = id_proveedor
        if fecha_desde:
            where.append("ne.fecha_entrada >= CAST(:fd AS date)"); p["fd"] = self._parse_date(fecha_desde)
        if fecha_hasta:
            where.append("ne.fecha_entrada <= CAST(:fh AS date)"); p["fh"] = self._parse_date(fecha_hasta)
        if q:
            where.append("""(LOWER(COALESCE(p.nombre, ne.proveedor_donante,'')) LIKE LOWER(:q)
                OR LOWER(COALESCE(ne.nro_nea,'')) LIKE LOWER(:q)
                OR LOWER(COALESCE(ar.nombre,'')) LIKE LOWER(:q))""")
            p["q"] = f"%{q}%"
        w = " AND ".join(where)

        group_map = {
            "donante": {
                "select": "ne.id_proveedor, COALESCE(p.nombre, ne.proveedor_donante, 'SIN DONANTE') AS donante, p.tipo_donante, p.sigla",
                "group": "ne.id_proveedor, COALESCE(p.nombre, ne.proveedor_donante, 'SIN DONANTE'), p.tipo_donante, p.sigla",
                "order": "peso_total_kg DESC NULLS LAST, cantidad_total DESC, donante ASC",
            },
            "evento": {
                "select": "ne.id_evento_rida, ed.fecha_evento, ev.id_edan",
                "group": "ne.id_evento_rida, ed.fecha_evento, ev.id_edan",
                "order": "ed.fecha_evento DESC NULLS LAST, cantidad_total DESC",
            },
            "almacen": {
                "select": "ne.id_almacen, a.nombre AS almacen_nombre, a.nivel, a.id_municipio, a.id_departamento",
                "group": "ne.id_almacen, a.nombre, a.nivel, a.id_municipio, a.id_departamento",
                "order": "cantidad_total DESC, almacen_nombre ASC",
            },
            "articulo": {
                "select": "ned.id_articulo, ar.nombre AS articulo_nombre, COALESCE(ned.unidad_de_medida, ar.unidad_de_medida) AS unidad_de_medida",
                "group": "ned.id_articulo, ar.nombre, COALESCE(ned.unidad_de_medida, ar.unidad_de_medida)",
                "order": "cantidad_total DESC, articulo_nombre ASC",
            },
            "detalle": {
                "select": """ne.id_entrada, ne.nro_nea, ne.fecha_entrada, ne.id_almacen, a.nombre AS almacen_nombre,
                             ne.id_evento_rida, ed.fecha_evento, ne.id_proveedor, COALESCE(p.nombre, ne.proveedor_donante) AS donante,
                             p.tipo_donante, ned.id_articulo, ar.nombre AS articulo_nombre,
                             COALESCE(ned.unidad_de_medida, ar.unidad_de_medida) AS unidad_de_medida""",
                "group": """ne.id_entrada, ne.nro_nea, ne.fecha_entrada, ne.id_almacen, a.nombre,
                            ne.id_evento_rida, ed.fecha_evento, ne.id_proveedor, COALESCE(p.nombre, ne.proveedor_donante),
                            p.tipo_donante, ned.id_articulo, ar.nombre, COALESCE(ned.unidad_de_medida, ar.unidad_de_medida)""",
                "order": "ne.fecha_entrada DESC, ne.id_entrada DESC, ar.nombre ASC",
            },
        }
        g = group_map.get(group_by, group_map["donante"])
        base = f"""
            FROM rida.almacen_entrada ne
            JOIN rida.almacen a ON a.id_almacen=ne.id_almacen
            LEFT JOIN rida.proveedor p ON p.id_proveedor=ne.id_proveedor
            LEFT JOIN rida.evento_rida ev ON ev.id_evento_rida=ne.id_evento_rida
            LEFT JOIN edan.edan ed ON ed.id_edan = ev.id_edan
            LEFT JOIN rida.almacen_entrada_detalle ned ON ned.id_entrada=ne.id_entrada
            LEFT JOIN rida.cat_articulo ar ON ar.id_articulo=ned.id_articulo
            WHERE {w}
            GROUP BY {g['group']}
        """
        total = self._first(f"SELECT COUNT(*) AS total FROM (SELECT 1 {base}) t", p) or {"total": 0}
        page, qp = self._page_params(p, limit, skip, todos)
        rows = self._all(f"""
            SELECT {g['select']},
                   COUNT(DISTINCT ne.id_entrada) AS entradas,
                   COALESCE(SUM(ned.cantidad),0) AS cantidad_total,
                   COALESCE(SUM(ned.peso_total_kg),0) AS peso_total_kg,
                   COALESCE(SUM(ned.volumen_total_m3),0) AS volumen_total_m3,
                   COALESCE(SUM(ned.valor_total_bs),0) AS valor_total_bs
            {base}
            ORDER BY {g['order']}
            {page}
        """, qp)
        return rows, int(total["total"] or 0)

    def reportes_stock_por_articulo(self, usuario: dict, *, id_almacen: Optional[int] = None,
                                    id_departamento: Optional[int] = None, id_municipio: Optional[int] = None,
                                    q: Optional[str] = None, stock_bajo: Optional[bool] = None,
                                    limit: int = 100, skip: int = 0, todos: bool = False):
        usuario = usuario or {}
        where = ["1=1"]
        p: dict[str, Any] = {}
        if not self._es_admin(usuario):
            if usuario.get("id_municipio"):
                where.append("a.id_municipio=:u_mun"); p["u_mun"] = usuario["id_municipio"]
            elif usuario.get("id_departamento"):
                where.append("a.id_departamento=:u_dep"); p["u_dep"] = usuario["id_departamento"]
        if id_almacen:
            self._get_almacen_or_404(id_almacen, usuario)
            where.append("s.id_almacen=:id_almacen"); p["id_almacen"] = id_almacen
        if id_departamento:
            where.append("a.id_departamento=:id_departamento"); p["id_departamento"] = id_departamento
        if id_municipio:
            where.append("a.id_municipio=:id_municipio"); p["id_municipio"] = id_municipio
        if q:
            where.append("LOWER(COALESCE(ar.nombre,'')) LIKE LOWER(:q)"); p["q"] = f"%{q}%"
        w = " AND ".join(where)
        having = ""
        if stock_bajo is True:
            having = "HAVING COALESCE(SUM(s.cantidad_disponible),0) <= COALESCE(MAX(s.stock_minimo),0) AND MAX(s.stock_minimo) IS NOT NULL"
        base = f"""
            FROM rida.almacen_stock s
            JOIN rida.almacen a ON a.id_almacen=s.id_almacen
            LEFT JOIN rida.cat_articulo ar ON ar.id_articulo=s.id_articulo
            WHERE {w}
            GROUP BY s.id_articulo, ar.nombre, ar.unidad_de_medida, ar.peso_unitario_kg, ar.volumen_unitario_m3
            {having}
        """
        total = self._first(f"SELECT COUNT(*) AS total FROM (SELECT s.id_articulo {base}) t", p) or {"total": 0}
        page, qp = self._page_params(p, limit, skip, todos)
        rows = self._all(f"""
            SELECT s.id_articulo, ar.nombre AS articulo_nombre, ar.unidad_de_medida,
                   COALESCE(SUM(s.cantidad_disponible),0) AS cantidad_disponible,
                   COUNT(DISTINCT s.id_almacen) AS almacenes,
                   MAX(s.stock_minimo) AS stock_minimo_ref,
                   ar.peso_unitario_kg,
                   ar.volumen_unitario_m3,
                   COALESCE(SUM(s.cantidad_disponible * COALESCE(ar.peso_unitario_kg,0)),0) AS peso_total_kg,
                   COALESCE(SUM(s.cantidad_disponible * COALESCE(ar.volumen_unitario_m3,0)),0) AS volumen_total_m3
            {base}
            ORDER BY volumen_total_m3 DESC NULLS LAST, cantidad_disponible DESC, ar.nombre ASC
            {page}
        """, qp)
        return rows, int(total["total"] or 0)

    def reportes_movimientos(self, usuario: dict, *, id_almacen: Optional[int] = None,
                             fecha_desde: Optional[str] = None, fecha_hasta: Optional[str] = None,
                             id_departamento: Optional[int] = None, id_municipio: Optional[int] = None):
        usuario = usuario or {}
        where = ["1=1"]
        p: dict[str, Any] = {}
        if not self._es_admin(usuario):
            if usuario.get("id_municipio"):
                where.append("a.id_municipio=:u_mun"); p["u_mun"] = usuario["id_municipio"]
            elif usuario.get("id_departamento"):
                where.append("a.id_departamento=:u_dep"); p["u_dep"] = usuario["id_departamento"]
        if id_almacen:
            self._get_almacen_or_404(id_almacen, usuario)
            where.append("m.id_almacen=:id_almacen"); p["id_almacen"] = id_almacen
        if id_departamento:
            where.append("a.id_departamento=:id_departamento"); p["id_departamento"] = id_departamento
        if id_municipio:
            where.append("a.id_municipio=:id_municipio"); p["id_municipio"] = id_municipio
        if fecha_desde:
            where.append("m.fecha_movimiento >= CAST(:fd AS timestamp)"); p["fd"] = self._parse_date(fecha_desde)
        if fecha_hasta:
            fh = self._parse_date(fecha_hasta)
            if isinstance(fh, str) and len(fh) == 10:
                where.append("m.fecha_movimiento < (CAST(:fh AS date) + interval '1 day')")
            else:
                where.append("m.fecha_movimiento <= CAST(:fh AS timestamp)")
            p["fh"] = fh
        w = " AND ".join(where)
        rows = self._all(f"""
            SELECT date_trunc('day', m.fecha_movimiento)::date AS fecha,
                   COUNT(*) FILTER (WHERE m.tipo_movimiento='ENTRADA') AS entradas,
                   COUNT(*) FILTER (WHERE m.tipo_movimiento='SALIDA') AS salidas,
                   COUNT(*) FILTER (WHERE m.tipo_movimiento='AJUSTE') AS ajustes,
                   COALESCE(SUM(m.cantidad_abs) FILTER (WHERE m.tipo_movimiento='ENTRADA'),0) AS cantidad_entradas,
                   COALESCE(SUM(m.cantidad_abs) FILTER (WHERE m.tipo_movimiento='SALIDA'),0) AS cantidad_salidas
            FROM rida.almacen_movimiento m
            JOIN rida.almacen a ON a.id_almacen=m.id_almacen
            WHERE {w}
            GROUP BY 1
            ORDER BY 1 DESC
            LIMIT 366
        """, p)
        return rows

    def listar_kardex(self, id_almacen: int, usuario: dict, *, limit: int = 100, skip: int = 0, todos: bool = False,
                      id_articulo: Optional[int] = None, tipo_movimiento: Optional[str] = None,
                      referencia_tipo: Optional[str] = None, fecha_desde: Optional[str] = None, fecha_hasta: Optional[str] = None,
                      q: Optional[str] = None, lote: Optional[str] = None, nro_documento: Optional[str] = None,
                      nro_orden: Optional[str] = None, referencia_id: Optional[int] = None, id_usuario: Optional[int] = None,
                      cantidad_min: Optional[float] = None, cantidad_max: Optional[float] = None,
                      order_by: Optional[str] = None, incluir_saldo: bool = False) -> tuple[list, int]:
        self._get_almacen_or_404(id_almacen, usuario)
        where = ["m.id_almacen = :id"]
        p: dict[str, Any] = {"id": id_almacen}
        if id_articulo:
            where.append("m.id_articulo = :id_articulo")
            p["id_articulo"] = id_articulo
        if tipo_movimiento:
            where.append("m.tipo_movimiento = :tipo_movimiento")
            p["tipo_movimiento"] = tipo_movimiento
        if referencia_tipo:
            where.append("m.referencia_tipo = :referencia_tipo")
            p["referencia_tipo"] = referencia_tipo
        if referencia_id is not None:
            where.append("m.referencia_id = :referencia_id")
            p["referencia_id"] = referencia_id
        if id_usuario is not None:
            where.append("m.id_usuario = :id_usuario_f")
            p["id_usuario_f"] = id_usuario
        if lote:
            where.append("LOWER(COALESCE(m.lote,'')) LIKE LOWER(:lote)")
            p["lote"] = f"%{lote}%"
        nro_doc = nro_documento or nro_orden
        if nro_doc:
            where.append("LOWER(COALESCE(m.nro_documento,'')) LIKE LOWER(:nro_documento)")
            p["nro_documento"] = f"%{nro_doc}%"
        if cantidad_min is not None:
            where.append("m.cantidad_abs >= :cantidad_min")
            p["cantidad_min"] = cantidad_min
        if cantidad_max is not None:
            where.append("m.cantidad_abs <= :cantidad_max")
            p["cantidad_max"] = cantidad_max
        if fecha_desde:
            try:
                fd = self._parse_date(fecha_desde)
                where.append("m.fecha_movimiento >= CAST(:fecha_desde AS timestamp)")
                p["fecha_desde"] = fd
            except Exception:
                raise Exception("fecha_desde inválida; use ISO YYYY-MM-DD o YYYY-MM-DDTHH:MM:SS")
        if fecha_hasta:
            try:
                fh = self._parse_date(fecha_hasta)
            except Exception:
                raise Exception("fecha_hasta inválida; use ISO YYYY-MM-DD o YYYY-MM-DDTHH:MM:SS")
            # Si viene solo fecha YYYY-MM-DD, incluir todo el día
            if isinstance(fh, str) and len(fh) == 10:
                where.append("m.fecha_movimiento < (CAST(:fecha_hasta AS date) + interval '1 day')")
            else:
                where.append("m.fecha_movimiento <= CAST(:fecha_hasta AS timestamp)")
            p["fecha_hasta"] = fh
        if q:
            where.append("""(
                LOWER(COALESCE(a.nombre,'')) LIKE LOWER(:q)
                OR LOWER(COALESCE(m.nro_documento,'')) LIKE LOWER(:q)
                OR LOWER(COALESCE(m.lote,'')) LIKE LOWER(:q)
                OR LOWER(COALESCE(m.observacion,'')) LIKE LOWER(:q)
                OR CAST(m.id_movimiento AS TEXT) LIKE :q_raw
            )""")
            p["q"] = f"%{q}%"
            p["q_raw"] = f"%{q}%"
        w = " AND ".join(where)
        order = self._order_by(order_by, {
            "fecha_desc": "m.fecha_movimiento DESC, m.id_movimiento DESC",
            "fecha_asc": "m.fecha_movimiento ASC, m.id_movimiento ASC",
            "articulo_asc": "a.nombre ASC, m.fecha_movimiento DESC, m.id_movimiento DESC",
            "articulo_desc": "a.nombre DESC, m.fecha_movimiento DESC, m.id_movimiento DESC",
            "cantidad_desc": "m.cantidad_abs DESC, m.fecha_movimiento DESC",
            "cantidad_asc": "m.cantidad_abs ASC, m.fecha_movimiento DESC",
        }, "m.fecha_movimiento DESC, m.id_movimiento DESC")

        total = self.db.execute(text(f"""
            SELECT COUNT(*)
            FROM rida.almacen_movimiento m
            LEFT JOIN rida.cat_articulo a ON a.id_articulo=m.id_articulo
            WHERE {w}
        """), p).scalar() or 0

        page, qp = self._page_params(p, limit, skip, todos)

        saldo_select = ""
        saldo_join = ""
        if incluir_saldo:
            saldo_select = """,
               sal.saldo_resultante"""
            saldo_join = """
        LEFT JOIN (
            SELECT id_movimiento,
                   SUM(cantidad_signed) OVER (
                       PARTITION BY id_almacen, id_articulo
                       ORDER BY fecha_movimiento ASC, id_movimiento ASC
                       ROWS BETWEEN UNBOUNDED PRECEDING AND CURRENT ROW
                   ) AS saldo_resultante
            FROM rida.almacen_movimiento
            WHERE id_almacen = :id
        ) sal ON sal.id_movimiento = m.id_movimiento"""

        sql = f"""
        SELECT m.*, a.nombre as articulo_nombre, a.unidad_de_medida,
               a.peso_unitario_kg, a.volumen_unitario_m3,
               (m.cantidad_abs * COALESCE(a.peso_unitario_kg,0)) AS peso_total_kg,
               (m.cantidad_abs * COALESCE(a.volumen_unitario_m3,0)) AS volumen_total_m3,
               COALESCE(ne.observaciones, e.observaciones, m.observacion) AS motivo_ref
               {saldo_select}
        FROM rida.almacen_movimiento m
        LEFT JOIN rida.cat_articulo a ON a.id_articulo=m.id_articulo
        LEFT JOIN rida.almacen_entrada ne ON m.referencia_tipo='NEA' AND ne.id_entrada = m.referencia_id
        LEFT JOIN rida.entrega e ON m.referencia_tipo='PECOSA' AND e.id_entrega = m.referencia_id
        {saldo_join}
        WHERE {w}
        ORDER BY {order} {page}
        """
        rows = self.db.execute(text(sql), qp).mappings().all()
        data = [self._enrich_kardex_row(dict(r)) for r in rows]
        return data, int(total)
