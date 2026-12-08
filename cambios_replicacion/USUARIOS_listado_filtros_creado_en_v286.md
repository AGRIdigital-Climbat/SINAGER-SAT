# USUARIOS — listado v2: filtros + paginación + `creado_en`

## 1) Contexto
- **Esquema/módulo:** `usuarios` / API `api/usuarios`.
- **Rama:** `actualizaciones` (working tree, sin commitear al documentar).
- **Fecha:** 2026-12-07.
- **Estado:** aplicado y verificado en dev; requiere migración en gemelo.

## 2) Objetivo y decisiones
- `GET /api/v2/usuarios/` no devolvía fecha de creación y le faltaban filtros/paginación según la convención de listados.
- Se agrega `creado_en` (fecha de creación de cuenta) a la tabla y a la respuesta; el listado devuelve los más recientes primero.
- Filtros de fecha: `fecha_desde` / `fecha_hasta` (ISO `YYYY-MM-DD`, inclusivos por día; `fecha_hasta` usa `< fecha_hasta::date + interval '1 day'`). Nombres alineados a la convención (`*_desde`/`*_hasta`).
- Filtro geográfico: **uno a la vez** (departamento/provincia/municipio) → 400 si llegan 2+ (ya existía; se mantiene).

## 3) Archivos

### NUEVOS
- `database/migrations/v2.86.0_usuarios_usuario_creado_en.sql` — migración idempotente (columna `creado_en`).
- `despliegue/migraciones/v2.86.0_usuarios_usuario_creado_en.sql` — espejo byte-a-byte.
- `cambios_replicacion/USUARIOS_listado_filtros_creado_en_v286.md` — este handoff.

### MODIFICADOS
- `api/usuarios/router.py` — `GET /` (listar_usuarios): nuevos params `limit, skip, todos, q, id_rol, activo, id_departamento, id_provincia, id_municipio, fecha_desde, fecha_hasta`; docstring; pasa filtros al service.
- `api/usuarios/service.py` — `SELECT_USUARIO` incluye `u.creado_en`; `get_usuarios(...)` acepta `q, activo, fecha_desde, fecha_hasta`; arma WHERE con los mismos filtros para `COUNT` y para el SELECT; orden `ORDER BY u.creado_en DESC NULLS LAST, u.id_usuario DESC`; paginación `limit/skip` o `todos`.
- `api/usuarios/schemas.py` — `UsuarioResponse.creado_en: datetime | None = None`.

## 4) Migraciones
- **Nueva:** `v2.86.0_usuarios_usuario_creado_en.sql` (+ espejo en `despliegue/migraciones/`).
  ```sql
  ALTER TABLE usuarios.usuario
      ADD COLUMN IF NOT EXISTS creado_en TIMESTAMP WITHOUT TIME ZONE DEFAULT NOW();
  UPDATE usuarios.usuario SET creado_en = NOW() WHERE creado_en IS NULL;
  ```
- Idempotente (`ADD COLUMN IF NOT EXISTS` + backfill defensivo). Aplicada en dev.

## 5) BD — objetos creados/alterados
- Esquema `usuarios`, tabla `usuarios.usuario`: **nueva columna** `creado_en TIMESTAMP WITHOUT TIME ZONE DEFAULT NOW()` (nullable en definición, backfilled). Sin índices nuevos, sin FK, sin cambio de PK.

## 6) APIs y esquemas

### Endpoints afectados

| Método y ruta | Auth | Cambio |
|---|---|---|
| `GET /api/v2/usuarios/` | JWT (`get_current_user`, igual que antes) | Agrega filtros/paginación y devuelve `creado_en` por item; orden más recientes primero. Contrato de respuesta se mantiene (`SuccessResponse` con `data`+`total`). |

**Query params (v2):**
- `limit` (int, default 50, ge=1, le=500) — cantidad (más recientes primero).
- `skip` (int, default 0, ge=0) — offset (solo con limit).
- `todos` (bool, default false) — sin LIMIT/OFFSET.
- `q` (str|null) — búsqueda ILIKE en `nombre, usuario, carnet, correo, cargo, comunidad`.
- `id_rol` (int|null) — filtro por rol.
- `activo` (bool|null) — `true` activo / `false` inactivo.
- `id_departamento` / `id_provincia` / `id_municipio` (int|null) — filtro geográfico, **solo uno a la vez** (si 2+ → 400).
- `fecha_desde` (str|null, `YYYY-MM-DD`) — `creado_en >= fecha_desde`.
- `fecha_hasta` (str|null, `YYYY-MM-DD`) — `creado_en < fecha_hasta + 1 day` (incluye el día).

**Respuesta (item, campos relevantes añadidos; resto igual):**
```json
{
  "success": true,
  "message": "Usuarios listados correctamente",
  "data": [
    {
      "id_usuario": 1366,
      "usuario": "2289292",
      "nombre": "Roberto Tejada",
      "activo": true,
      "creado_en": "2026-12-07T17:29:49.561017",
      "id_rol": 7,
      "rol": {"id_rol": 7, "nombre": "...", "descripcion": "..."},
      "departamento": {"id": 2, "codigo_ine": "02", "nombre": "La Paz"}
    }
  ],
  "total": 546
}
```
`creado_en` es `datetime` ISO o `null`. Los demás campos del usuario no cambian.

**Contratos que NO cambian:** ruta, método, auth, forma de respuesta (`SuccessResponse`+`data`+`total`), resto de endpoints de usuarios.

## 7) Config/entorno
- No aplica.

## 8) Servicios/procesos
- Reiniciar API para cargar el código nuevo.

## 9) Replicación en el gemelo
0. **Backup antes de tocar nada:** `bash despliegue/scripts/generar_dump.sh`.
1. Aplicar migración: `psql -f despliegue/migraciones/v2.86.0_usuarios_usuario_creado_en.sql` (idempotente).
2. Desplegar código (`api/usuarios/router.py`, `api/usuarios/service.py`, `api/usuarios/schemas.py`).
3. Reiniciar API (`./stop.sh && ./start_api.sh` o systemd).
4. Verificación.

## 10) Verificación
**Dev (realizado, 2026-12-07, TestClient sobre app real):**
- `GET /api/v2/usuarios/?limit=2` → 200, `total=546`, items con `creado_en` poblado, orden desc.
- `?activo=true` → 200, `total=539`.
- `?q=admin` → 200, `total=2` (administrador/admin).
- `?fecha_desde=2026-01-01&fecha_hasta=2099-12-31` → 200, `total=546`.
- `?id_departamento=1&id_provincia=1` → 400 “Solo se permite un filtro de geografía a la vez...”.
- `?todos=true&q=admin` → 200, `total=2`, n=2.

**Gemelo (sugerido):**
```bash
# tras migración + reinicio
curl -sS -H "Authorization: Bearer <TOKEN>" "http://127.0.0.1:<PUERTO>/api/v2/usuarios/?limit=2"
# esperar: 200, data[].creado_en presente, orden reciente primero
curl -sS -H "Authorization: Bearer <TOKEN>" "http://127.0.0.1:<PUERTO>/api/v2/usuarios/?q=admin&fecha_desde=2026-01-01"
# esperar: 200
```

## 11) Notas
- `creado_en` para filas existentes se backfillea con `NOW()` al aplicar la migración (no hay fecha histórica real previa); las cuentas nuevas la tomarán por defecto.
- Si un cliente veía 422 en `fecha_desde/fecha_hasta`, era contra un proceso con código viejo (antes del reinicio); con este código los params son aceptados (verificado).
- No commiteado al documentar.
