# RIDA — Catálogo de tipo de documento de identidad + FK en integrante (v2.91.0)

## 1. Contexto
- **Esquema(s) / módulo(s):** `rida` (`cat_tipo_documento_identidad`, `integrante`) + API v2 `api/rida/` (empadronamiento).
- **Rama/commit:** `feature/todos-cambios-v292-20261212`, base `5056099` (2026-12-13). Cambios de este paquete: código + migración + docs (sin commit salvo indicación del usuario).
- **Motivo:** al registrar un nuevo integrante el frontend debe ofrecer el tipo de documento de identidad desde un catálogo (Carnet de Identidad, Certificado de Nacimiento) en lugar de texto libre.

## 2. Objetivo y decisiones
- **Objetivo:** exponer `GET /api/v2/rida/empadronamiento/cat-tipo-documento-identidad` (lista completa) y permitir registrar el integrante por `id_tipo_documento_identidad` o por el código `tipo_documento`.
- **Decisión acordada (con el usuario):** crear el catálogo **y** una FK nueva `integrante.id_tipo_documento_identidad`, **manteniendo** el texto `tipo_documento` por compatibilidad. Ambos campos se sincronizan (API + trigger de BD). Es la opción "Catálogo + FK nueva en integrante".
- **Códigos elegidos:** `CARNET` y `CERTIFICADO` (compatibles con los valores ya existentes y con el índice único `idx_integrante_unico_persona`); los **nombres** mostrados son "Carnet de Identidad" y "Certificado de Nacimiento".
- **Alias heredado:** el texto `CI` se normaliza a `CARNET` (había 1 fila con `CI`).
- **Defaults:** si no se envía ninguno al crear, se usa `CARNET`. En actualización parcial no se resetea si el cliente no envía el campo (se sobreescribe el default de `IntegranteUpdate`).
- **No incluido:** CRUD administrativo del catálogo (POST/PUT/DELETE). Solo GET; las semillas se gestionan por migración.

## 3. Archivos

### NUEVOS
- `database/migrations/v2.91.0_rida_cat_tipo_documento_identidad.sql` — crea catálogo, semillas, FK en integrante, backfill, normalización `CI→CARNET`, índice y trigger de sincronización.
- `despliegue/migraciones/v2.91.0_rida_cat_tipo_documento_identidad.sql` — **espejo textual idéntico** (`diff -q` sin diferencias).
- `cambios_replicacion/RIDA_cat_tipo_documento_identidad_v291.md` — este handoff.

### MODIFICADOS
- `api/rida/schemas.py`:
  - nuevo `CatTipoDocumentoIdentidadResponse` (id, codigo, nombre, orden, activo).
  - `IntegranteBase`: nuevo `id_tipo_documento_identidad`; descripción de `tipo_documento` actualizada.
  - `IntegranteUpdate`: override `tipo_documento=None` e `id_tipo_documento_identidad=None` para no resetear en update parcial.
  - `IntegranteResponse`: agrega `id_tipo_documento_identidad` y `tipo_documento_nombre`.
  - `IntegranteReporteItem`: agrega `tipo_documento_nombre` e `id_tipo_documento_identidad`.
- `api/rida/service.py`:
  - `catalogo_tipos_documento_identidad(db)`.
  - helper `_resolver_tipo_documento_identidad(db, data, *, defecto=False)`: valida id/código activo, acepta alias `CI`, sincroniza texto+id; 400 `"Tipo de documento de identidad no válido"`.
  - `crear_integrante` / `actualizar_integrante`: llaman al helper antes de validar duplicados; incluyen la FK en columnas de INSERT/UPDATE.
  - `SQL_INTEGRANTE`, `_SQL_INTEGRANTES_POR_EVENTO` y SQL de `buscar_personas`: join al catálogo y columnas `id_tipo_documento_identidad` + `tipo_documento_nombre`.
  - `buscar_personas`: ahora aplica el filtro `tipo_documento` (antes se recibía pero no se usaba) y agrega `id_tipo_documento_identidad`.
- `api/rida/router.py`:
  - nuevo `GET /rida/empadronamiento/cat-tipo-documento-identidad`.
  - `GET /personas/buscar`: nuevo query param `id_tipo_documento_identidad` y descripciones actualizadas.
- `docs/manual/02-empadronamiento.md` — ejemplo/campos de integrante + catálogo + filtros de búsqueda.
- `Documentacion-Base-Datos-RIDA.md` — columna FK y nueva tabla catálogo (§3.3.1).
- `doc_rida.md` — fila de migración v2.91.0 y catálogo en el listado de endpoints.
- `cambios_replicacion/INSTRUCCIONES.md` — fila índice de este cambio.

### FUERA DEL REPO
- Ninguno.

## 4. Migraciones
- **Archivo:** `database/migrations/v2.91.0_rida_cat_tipo_documento_identidad.sql` (+ espejo idéntico en `despliegue/migraciones/`).
- **Idempotencia:** `CREATE TABLE IF NOT EXISTS`, `INSERT ... ON CONFLICT (codigo) DO NOTHING`, `ADD COLUMN IF NOT EXISTS`, backfill `WHERE id_tipo_documento_identidad IS NULL`, `CREATE INDEX IF NOT EXISTS`, `CREATE OR REPLACE FUNCTION`, `DROP TRIGGER IF EXISTS` + `CREATE TRIGGER`, `BEGIN..COMMIT`. **Probada 2 veces sin error** en dev.
- **Aplicación:**
  ```bash
  psql "$DATABASE_URL" -v ON_ERROR_STOP=1 -f database/migrations/v2.91.0_rida_cat_tipo_documento_identidad.sql
  # o flujo estándar: bash despliegue/scripts/actualizar.sh
  ```
- **Orden:** posterior a `v2.90.0`. Requiere `rida.familia`, `rida.integrante` y las columnas previas `tipo_documento`/`numero_documento` (existentes en dev; la migración las agrega defensivamente con `IF NOT EXISTS` para el gemelo).

## 5. BD — objetos creados/alterados

| Esquema.objeto | Tipo/definición | Notas |
|---|---|---|
| `rida.cat_tipo_documento_identidad` | tabla nueva | `id_tipo_documento_identidad SERIAL PK`, `codigo VARCHAR(30) NOT NULL UNIQUE`, `nombre VARCHAR(100) NOT NULL`, `orden INTEGER`, `activo BOOLEAN DEFAULT TRUE`. |
| `rida.cat_tipo_documento_identidad` (datos) | semillas | `1 / CARNET / Carnet de Identidad / 1`, `2 / CERTIFICADO / Certificado de Nacimiento / 2`. |
| `rida.integrante.id_tipo_documento_identidad` | columna nueva | `INTEGER REFERENCES rida.cat_tipo_documento_identidad(id_tipo_documento_identidad)`. Backfill 40/40 filas. |
| `rida.integrante.tipo_documento` | sin cambio de tipo | `VARCHAR(20) DEFAULT 'CARNET'`; se mantiene y sincroniza con la FK. |
| `rida.idx_integrante_tipo_documento_identidad` | índice | btree sobre `id_tipo_documento_identidad`. |
| `rida.trg_integrante_tipo_documento_identidad` | trigger | `BEFORE INSERT OR UPDATE OF tipo_documento, id_tipo_documento_identidad` por fila. |
| `rida.fn_sync_integrante_tipo_documento_identidad()` | función trigger | Si llega id → fija `tipo_documento = codigo`. Si solo llega texto (incl. `CI`) → resuelve id y normaliza el código. |
| `rida.idx_integrante_unico_persona` | sin cambios | Sigue sobre `tipo_documento` (código) + documento + nombre + apellido + fecha. |

> Nota de replicación: las columnas `tipo_documento`, `numero_documento`, `uuid_integrante` y el índice único de deduplicación **preexisten** en la BD de origen pero no están en migraciones versionadas previas. La migración v2.91.0 agrega defensivamente `tipo_documento` y `numero_documento` con `IF NOT EXISTS` (no toca `uuid_integrante`).

## 6. APIs y esquemas

### `GET /api/v2/rida/empadronamiento/cat-tipo-documento-identidad`
- **Auth:** JWT + `module_permiso("RIDA")` (GET/READ permitido a cualquier rol autenticado; sin token → 401).
- **Parámetros:** ninguno (catálogo: lista completa, sin paginación).
- **Response model:** `DataListResponse[CatTipoDocumentoIdentidadResponse]`.
- **Ejemplo real (HTTP 200):**
  ```json
  {
    "success": true,
    "message": "Tipos de documento de identidad listados correctamente",
    "data": [
      {"id_tipo_documento_identidad": 1, "codigo": "CARNET", "nombre": "Carnet de Identidad", "orden": 1, "activo": true},
      {"id_tipo_documento_identidad": 2, "codigo": "CERTIFICADO", "nombre": "Certificado de Nacimiento", "orden": 2, "activo": true}
    ],
    "total": 2
  }
  ```
- **Errores:** `401 {"detail":"Not authenticated"}` sin token.

### `POST /api/v2/rida/empadronamiento/familias/{id_familia}/integrantes` (modificado)
- Acepta `id_tipo_documento_identidad` (nuevo) y/o `tipo_documento` (compat).
- Si llegan ambos, **manda el id**. Si solo llega texto, se resuelve el id. `CI` → `CARNET`.
- Si el id/código no existe o está inactivo → `400 {"detail":"Tipo de documento de identidad no válido"}`.
- La respuesta (`IntegranteResponse`) agrega `id_tipo_documento_identidad` y `tipo_documento_nombre`.

### `PUT /api/v2/rida/empadronamiento/integrantes/{id_integrante}` (modificado)
- Mismas reglas. En actualización parcial, si no se envía el tipo de documento, **no se resetea**.

### `GET /api/v2/rida/empadronamiento/personas/buscar` (modificado)
- Nuevo query param `id_tipo_documento_identidad` (`int`).
- `tipo_documento` ahora filtra por código (antes no se aplicaba).
- La data agrega `id_tipo_documento_identidad` y `tipo_documento_nombre`.

### Contratos que NO cambian
- Los campos `tipo_documento`/`numero_documento` y sus nombres siguen iguales; el índice de deduplicación se mantiene. El sync offline (`POST /sync`) hereda los nuevos campos vía `IntegranteNested`.

## 7. Config/entorno
- No aplica (sin variables nuevas ni cambios en `requirements.txt`).

## 8. Servicios/procesos
- Unidad afectada: `sinagersat-api.service` (uvicorn `api.main:app`, 3 workers, puerto 8000). Reiniciada en dev para publicar la ruta:
  ```bash
  sudo systemctl restart sinagersat-api.service
  systemctl is-active sinagersat-api.service   # active
  ```
- No se reinicia `services.motoria_embeddings`.

## 9. Replicación en el gemelo (pasos)
0. Respaldo de seguridad: `bash despliegue/scripts/generar_dump.sh` (verificar dump en `despliegue/dump/`).
1. `git pull` de la rama `feature/todos-cambios-v292-20261212` (o los commits de este paquete).
2. `pip install -r requirements.txt` (no hubo cambios de dependencias; puede omitirse).
3. Aplicar migración (idempotente):
   ```bash
   psql "$DATABASE_URL" -v ON_ERROR_STOP=1 -f database/migrations/v2.91.0_rida_cat_tipo_documento_identidad.sql
   ```
4. Reiniciar API: `sudo systemctl restart sinagersat-api.service`.
5. (Si aplica) regenerar `despliegue/dump/` para el paquete que viaja: `bash despliegue/scripts/generar_dump.sh`. **No regenerado en este paquete** (pendiente para el cierre/despliegue).

## 10. Verificación (origen, 2026-12-13)
- **Migración 2×** → `IDEMPOTENT OK v2.91.0 rida.cat_tipo_documento_identidad` (sin error en la 2ª pasada).
- **SQL catálogo:** 2 filas (CARNET/CERTIFICADO con sus nombres y orden).
- **SQL backfill:** 40/40 integrantes con `id_tipo_documento_identidad` no nulo; `CI` normalizado (`CARNET`=35, `CERTIFICADO`=5).
- **Trigger (transacción con rollback):** insert con texto `CI` → `CARNET`/id 1; insert con id 2 y texto `CARNET` → `CERTIFICADO`/id 2.
- **py_compile:** `api/rida/{schemas,service,router}.py` OK.
- **HTTP:**
  - `GET .../cat-tipo-documento-identidad` sin token → **401** `Not authenticated`.
  - Con token (JWT de usuario activo) → **200**, `total: 2` (JSON mostrado en §6).
  - `GET .../personas/buscar?id_tipo_documento_identidad=2&limit=2` → **200**, `total: 5`, filas con `tipo_documento_nombre: "Certificado de Nacimiento"`.
  - `GET .../personas/buscar?tipo_documento=CI&limit=1` → **200**, `total: 35`, primera fila `CARNET` / "Carnet de Identidad" (alias aplicado).
  - OpenAPI registra `/api/v2/rida/empadronamiento/cat-tipo-documento-identidad`.
- **Regresión:** los endpoints existentes del router conservan su contrato; `tipo_documento`/`numero_documento` intactos.

## 11. Notas / rollback
- **Compatibilidad:** los datos y el frontend actual que envían `tipo_documento: "CARNET"|"CERTIFICADO"` siguen funcionando; `CI` también se acepta.
- **Pendiente (no incluido):** CRUD administrativo del catálogo y seed de otros tipos (pasaporte, DNI extranjero, etc.) si se requiere.
- **Rollback preciso:**
  ```sql
  DROP TRIGGER IF EXISTS trg_integrante_tipo_documento_identidad ON rida.integrante;
  DROP FUNCTION IF EXISTS rida.fn_sync_integrante_tipo_documento_identidad();
  DROP INDEX IF EXISTS rida.idx_integrante_tipo_documento_identidad;
  ALTER TABLE rida.integrante DROP COLUMN IF EXISTS id_tipo_documento_identidad;
  DROP TABLE IF EXISTS rida.cat_tipo_documento_identidad;
  ```
  (El rollback revierte solo v2.91.0; conserva `tipo_documento` y sus datos.)
