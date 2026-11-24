# RIDA — UUID offline independiente para empadronamiento (familia/integrante/ubicación/necesidad) v2.68.0

## 1. Contexto
- **Esquema(s) / módulo(s):** `rida` (empadronamiento: `formulario_rida`, `familia`, `integrante`, `ubicacion_familia`, `necesidad`) + API v2 `api/rida/` y `api/rida/necesidades/`.
- **Rama/commit:** `migraciones`, base `7df17f0` (2026-11-19). Cambios de este paquete: código + migración + docs (ver §3; estado git al momento de redactar: modificaciones en `api/rida/*`, `api/rida/necesidades/*` y nuevos `v2.68.0_*`/docs — **sin commit** salvo indicación del usuario).
- **Referencia de patrón:** EDAN identidad UUID offline (`propuesta_identificadores_uuid_edan.md`, `EDAN_ESQUEMA_BD.md`, `PLAN_APIS_V2_EDAN.md`, migraciones `v2.49.0`–`v2.54.0`, `api/edan/service_v2_nuevas.py`).

## 2. Objetivo y decisiones
- **Objetivo:** reforzar compatibilidad offline de familias, integrantes, ubicaciones y necesidades permitiendo crear/editar/sincronizar sin internet tras la habilitación, sin duplicar registros por reintentos.
- **Decisión acordada:** agregar **UUID técnico independiente y estable** por entidad (clave de sync/idempotencia) **sin migrar/eliminar** el código/string visible `id_familia_off|id_integrante_off|id_ubicacion_off|id_necesidad_off` (se conservan para UI/compatibilidad).
- **Formulario anclado a EDAN (decisión explícita):** `rida.formulario_rida` permanece ligado a `edan.edan_localidades` por `id_edan_localidad` (UNIQUE). **Habilitación = online obligatorio** (con internet); no se crea `uuid_formulario` autónomo. Post-habilitación, el empadronamiento debe operar con/sin internet (requiere cache local de formularios/catálogos tras habilitar).
- **Identidad de sync ≠ identidad de persona:** `uuid_integrante` evita duplicar el *mismo registro* reenviado; la deduplicación de *persona* sigue gobernada por `idx_integrante_unico_persona` + validación en servicio (`api/rida/service.py`).
- **No incluido en esta fase (pendiente, ver §11):** `sync/pull` incremental/watermark/ack, LWW/conflicto por ítem, tombstones/borrados offline propagables (convergencia completa tipo EDAN). El sync actual es push/batch upsert por UUID.

## 3. Archivos

### NUEVOS
- `database/migrations/v2.68.0_rida_uuid_offline_empadronamiento.sql` — migración aditiva: `uuid_familia|uuid_integrante|uuid_ubicacion|uuid_necesidad` (uuid, backfill, triggers de asignación/inmutabilidad, NOT NULL, UNIQUE) en `rida.familia`, `rida.integrante`, `rida.ubicacion_familia`, `rida.necesidad`; conserva `*_off`.
- `despliegue/migraciones/v2.68.0_rida_uuid_offline_empadronamiento.sql` — **espejo textual idéntico** (verificado `diff -q`).
- `docs/rida_empadronamiento_offline_uuid_web.md` — guía para frontend web: flujo online/offline, contrato de UUIDs/`*_off`, mapeos uuid↔id, ejemplos y limitaciones.
- `cambios_replicacion/RIDA_uuid_offline_empadronamiento_v268.md` — este handoff.

### MODIFICADOS
- `api/rida/schemas.py`:
  - `IntegranteBase/Nested/Response`, `UbicacionFamiliaBase/Nested/Response`, `FamiliaBase/Response`: añaden `uuid_integrante|uuid_ubicacion|uuid_familia` y `uuid_familia` en vínculos/nested; mantienen `*_off` con descripción “código visible/compat”.
  - `FormularioRidaCreate.id_edan_localidad`: descripción aclara ancla de habilitación online.
- `api/rida/service.py`:
  - helper `_norm_uuid(val)` (422 si inválido); selects `SQL_FAMILIA/SQL_INTEGRANTE/SQL_UBICACION` exponen `uuid_*` (e `i`→`fa.uuid_familia`).
  - `crear_familia/crear_integrante/crear_ubicacion`: **upsert idempotente por `uuid_*`** (prioridad) con fallback a `*_off`; insertan `uuid_*` si llega; reintento mismo uuid → actualización del mismo registro.
  - `sync_familia/sync_integrante/sync_ubicacion`: resuelven vínculos por `uuid_familia` (preferido) o `id_familia_off`/`id_familia`; normalizan UUIDs; devuelven mapeos `uuid_*` + `*_off` + `id_*` + `aplicado` + `data`.
  - `sync_empadronamiento`: flujo batch existente (formularios→familias→integrantes→ubicaciones, errores parciales) conservado; `sync_formulario` sigue por `id_edan_localidad` (anclado).
- `api/rida/router.py`: docstring `POST /api/v2/rida/empadronamiento/sync` actualizado (uuid preferido, compat `*_off`, formulario por `id_edan_localidad`, idempotencia por uuid, mapeos uuid/off→server).
- `api/rida/necesidades/schemas.py`: `NecesidadCreate/Response/SyncIn` añaden `uuid_necesidad` y `uuid_familia` (vínculo); mantienen `id_necesidad_off`/`id_familia_off`.
- `api/rida/necesidades/service.py`: `_norm_uuid`; selects incluyen `n.uuid_necesidad`, `fa.uuid_familia`; `crear_necesidad` inserta `uuid_necesidad`; `sync_necesidades` resuelve familia por `uuid_familia`→`id_familia_off`→`id_familia` y upsert por `uuid_necesidad` (preferido) o `id_necesidad_off`, retornando `uuid_necesidad` en resultados/errores.
- `api/rida/necesidades/router.py`: docstring `POST /api/v2/rida/necesidades/sync` actualizado (idempotente por `uuid_necesidad`, vínculos por uuid).
- `cambios_replicacion/INSTRUCCIONES.md`: fila índice L (este cambio).

### FUERA DEL REPO
- Ninguno.

## 4. Migraciones
- **Archivo:** `database/migrations/v2.68.0_rida_uuid_offline_empadronamiento.sql` (+ **espejo idéntico** `despliegue/migraciones/v2.68.0_rida_uuid_offline_empadronamiento.sql`; `diff -q` sin diferencias).
- **Idempotencia:** `ADD COLUMN IF NOT EXISTS`, backfill `WHERE uuid_* IS NULL`, `CREATE OR REPLACE FUNCTION`, `DROP TRIGGER IF EXISTS` + `CREATE TRIGGER`, `DO $$` para `SET NOT NULL` condicional, `CREATE UNIQUE INDEX IF NOT EXISTS`, `SELECT 'IDEMPOTENT OK ...'`. 2ª pasada sin error (validar en gemelo).
- **Aplicación:**
  ```bash
  psql "$DATABASE_URL" -v ON_ERROR_STOP=1 -f database/migrations/v2.68.0_rida_uuid_offline_empadronamiento.sql
  # o via flujo estandar:
  # bash despliegue/scripts/actualizar.sh
  ```
- **Orden:** posterior a `v2.67.0_*`; no depende de cambios EDAN. Requiere que existan `rida.familia`, `rida.integrante`, `rida.ubicacion_familia`, `rida.necesidad` y columnas `*_off` (v2.19/v2.20/v2.21/v2.23).

## 5. BD — objetos creados/alterados

| Esquema.tabla | Columna/objeto | Tipo/definición | Notas |
|---|---|---|---|
| `rida.familia` | `uuid_familia` | `uuid NOT NULL` | identidad sync offline, inmutable. UNIQUE `uq_familia_uuid`. Trigger `trg_uuid_familia` (`rida.fn_uuid_familia`): INSERT usa valor cliente o deriva de `id_familia_off` si UUID válido, sino `gen_random_uuid()`; UPDATE preserva OLD (inmutable). `id_familia_off varchar(36)` **se conserva** (código visible). |
| `rida.integrante` | `uuid_integrante` | `uuid NOT NULL` | UNIQUE `uq_integrante_uuid`, trigger `trg_uuid_integrante`/`fn_uuid_integrante`. `id_integrante_off` conservado. Dedupe persona `idx_integrante_unico_persona` **sin cambios**. |
| `rida.ubicacion_familia` | `uuid_ubicacion` | `uuid NOT NULL` | UNIQUE `uq_ubicacion_uuid`, trigger `trg_uuid_ubicacion`/`fn_uuid_ubicacion`. `id_ubicacion_off` conservado. |
| `rida.necesidad` | `uuid_necesidad` | `uuid NOT NULL` | UNIQUE `uq_necesidad_uuid`, trigger `trg_uuid_necesidad`/`fn_uuid_necesidad`. `id_necesidad_off varchar(50)` **conservado** (índice parcial no único previo sigue). `uq_necesidad_motor_familia_articulo` (fuente motor) **sin cambios**. |

- **Sin cambios:** `rida.formulario_rida` (anclado por `id_edan_localidad` UNIQUE), relaciones/FKs existentes, catálogos, motor necesidades.
- **Comentarios:** `COMMENT ON COLUMN ... 'Identidad estable para sync offline...'` en las 4 columnas nuevas.

## 6. APIs y esquemas

Prefijo base: `/api/v2` (rutas FastAPI). Envelope: `{"success":true,"message":"...","data":...,"total"?}`. Auth: JWT `get_current_user` + `module_permiso("RIDA")`; escritura `require_rol(1,2,6,7)` según endpoint.

| Método y ruta | Auth | Cambio |
|---|---|---|
| `POST /api/v2/rida/empadronamiento/formularios` | JWT + RIDA + rol escritura | **sin cambio de contrato**: body `FormularioRidaCreate{id_edan_localidad*, id_edan?, id_estado?}`; ancla online (doc actualizada). |
| `GET /api/v2/rida/empadronamiento/formularios*` `/familias*` | JWT + RIDA | Response incluye **`uuid_familia`**, **`uuid_integrante`**, **`uuid_ubicacion`** y `uuid_familia` en integrante; conserva `*_off`. |
| `POST /api/v2/rida/empadronamiento/formularios/{id_formulario}/familias` | escritura | Acepta `uuid_familia` + `id_familia_off`; **upsert idempotente por `uuid_familia`** (preferido) o `id_familia_off`. `FamiliaResponse` devuelve ambos + `id_familia`. |
| `POST /api/v2/rida/empadronamiento/familias/{id_familia}/integrantes` | escritura | Acepta `uuid_integrante` + `id_integrante_off`; upsert por `uuid_integrante`/compat; **dedupe persona** puede retornar 400 (misma persona). |
| `POST /api/v2/rida/empadronamiento/familias/{id_familia}/ubicaciones` | escritura | Acepta `uuid_ubicacion` + `id_ubicacion_off`; upsert idempotente. |
| `POST /api/v2/rida/empadronamiento/sync` | escritura | Batch `EmpadronamientoSyncIn{formularios,familias,integrantes[Nested{uuid_familia?,id_familia_off?}],ubicaciones[Nested{uuid_familia?,id_familia_off?}]}`. Claves: `uuid_familia|uuid_integrante|uuid_ubicacion` (preferidas) o `*_off`; formulario por `id_edan_localidad`. Orden formularios→familias→integrantes→ubicaciones. Retorna mapeos **uuid/off→id** y `errores[]` por ítem. |
| `POST /api/v2/rida/necesidades/formularios/{id}/necesidades` `/familias/{id}/necesidades` | escritura | `NecesidadCreate` acepta `uuid_necesidad` + `id_necesidad_off`; `id_familia` obligatorio. `NecesidadResponse` incluye `uuid_necesidad`, `uuid_familia`, `id_formulario` derivado. |
| `POST /api/v2/rida/necesidades/sync` | escritura | `SyncNecesidadesIn{necesidades[]}` con `uuid_necesidad?`, `uuid_familia?`/`id_familia_off?`/`id_familia?`; idempotente por `uuid_necesidad`→`id_necesidad_off`. |
| `GET /api/v2/rida/necesidades/*` | JWT + RIDA | Responses incluyen `uuid_necesidad`, `uuid_familia`. |

**Ejemplo de respuesta (fragmento, familia creada/sync item):**
```json
{
  "success": true,
  "message": "...",
  "data": {
    "uuid_familia": "8f1b7f3a-6f5f-4d2b-9b1b-1e2d3c4b5a6f",
    "id_familia_off": "FAM-001",
    "id_familia": 987,
    "aplicado": true,
    "data": { "id_familia": 987, "uuid_familia": "8f1b7f3a-...", "id_familia_off": "FAM-001", "id_formulario": 123, "integrantes": [], "ubicaciones": [] }
  }
}
```
**Errores relevantes:** `422` UUID inválido (`detail: "UUID inválido: ..."`); `422`/`400` no se resuelve familia/formulario o validaciones de dominio; `400` duplicado de persona (integrante); `409` ya existente por `id_edan_localidad` (formulario). Errores parciales de batch en `data.errores[]` con `aplicado:false`.

**Contratos NO cambiantes:** rutas, auth, envelopes, campos previos, y semántica de formulario anclado a `id_edan_localidad`; `*_off` siguen presentes. Catálogos/eventos/solicitudes RIDA sin cambios funcionales.

## 7. Config/entorno y servicios
- **.env / requirements:** sin cambios (no nuevas variables, no nuevas dependencias; usa stdlib `uuid`).
- **Servicios/procesos:** API FastAPI (mismo servicio/unidad que el despliegue actual; p.ej. `start_api.sh`/systemd de API según entorno). Reiniciar API tras desplegar código.

## 8. Replicación en el gemelo (orden)
0. **Respaldo ANTES de tocar nada (obligatorio):**
   ```bash
   bash despliegue/scripts/generar_dump.sh
   ls -lh despliegue/dump/
   ```
1. **Código:** `git pull origin migraciones` (o cherry-pick de los commits de este paquete cuando existan). Confirmar presencia de `database/migrations/v2.68.0_rida_uuid_offline_empadronamiento.sql`, su espejo en `despliegue/migraciones/`, cambios en `api/rida/*` y `api/rida/necesidades/*`, y docs.
2. **Dependencias:** no aplica (sin cambios en `requirements.txt`).
3. **Migración (idempotente):**
   ```bash
   diff -q database/migrations/v2.68.0_rida_uuid_offline_empadronamiento.sql despliegue/migraciones/v2.68.0_rida_uuid_offline_empadronamiento.sql
   psql "$DATABASE_URL" -v ON_ERROR_STOP=1 -f database/migrations/v2.68.0_rida_uuid_offline_empadronamiento.sql
   ```
4. **Reiniciar API** (según despliegue del gemelo, p.ej. `./stop.sh && ./start_api.sh` o `systemctl restart <unidad-api>` y verificar `active`/puerto).
5. **Sin precargas de datos/modelos** específicas.

## 9. Verificación

### SQL (BD)
```sql
-- columnas y constraints
SELECT table_name,column_name,data_type,is_nullable
FROM information_schema.columns
WHERE table_schema='rida' AND column_name IN ('uuid_familia','uuid_integrante','uuid_ubicacion','uuid_necesidad')
ORDER BY table_name; -- 4 filas, uuid, NO

SELECT conname, conrelid::regclass FROM pg_constraint
WHERE conname IN ('uq_familia_uuid','uq_integrante_uuid','uq_ubicacion_uuid','uq_necesidad_uuid'); -- 4

SELECT tgname, tgrelid::regclass FROM pg_trigger
WHERE tgname IN ('trg_uuid_familia','trg_uuid_integrante','trg_uuid_ubicacion','trg_uuid_necesidad') AND NOT tgisinternal; -- 4

-- *_off conservados
SELECT column_name FROM information_schema.columns
WHERE table_schema='rida' AND table_name='familia' AND column_name='id_familia_off';
-- idempotencia (2da pasada migración): sin error
```

### curl (con `$API`, `$T` token RIDA con rol escritura, formulario habilitado `$ID_FORM/$ID_LOC`)
```bash
# familia (idempotente por uuid)
curl -s -X POST "$API/api/v2/rida/empadronamiento/formularios/$ID_FORM/familias" \
  -H "Authorization: Bearer $T" -H "Content-Type: application/json" \
  -d '{"uuid_familia":"11111111-1111-4111-8111-111111111111","id_familia_off":"FAM-WEB-1","id_edan_localidad":'$ID_LOC'}'
# repetir mismo body -> mismo id_familia/uuid_familia (sin duplicar)

# sync batch (familia->integrante->ubicacion por uuid_familia)
curl -s -X POST "$API/api/v2/rida/empadronamiento/sync" \
  -H "Authorization: Bearer $T" -H "Content-Type: application/json" \
  -d '{"formularios":[],"familias":[{"uuid_familia":"22222222-2222-4222-8222-222222222222","id_edan_localidad":'$ID_LOC'}],
       "integrantes":[{"uuid_integrante":"33333333-3333-4333-8333-333333333333","uuid_familia":"22222222-2222-4222-8222-222222222222","nombre":"Ana","apellido":"P","sexo":"F"}],
       "ubicaciones":[{"uuid_ubicacion":"44444444-4444-4444-8444-444444444444","uuid_familia":"22222222-2222-4222-8222-222222222222","coordenada_lat":-16.5,"coordenada_lon":-68.15}]}'

# necesidad (idempotente por uuid_necesidad, vinculada por uuid_familia)
curl -s -X POST "$API/api/v2/rida/necesidades/sync" \
  -H "Authorization: Bearer $T" -H "Content-Type: application/json" \
  -d '{"necesidades":[{"uuid_necesidad":"55555555-5555-4555-8555-555555555555","uuid_familia":"22222222-2222-4222-8222-222222222222","id_categoria_ayuda":1,"prioridad":2,"estado":false}]}'

# negativos
curl -s -o /dev/null -w "%{http_code}" "$API/api/v2/rida/empadronamiento/formularios" # 401 sin token
# uuid invalido -> 422 {"detail":"UUID inválido: ..."}
```

### Regresión
- Endpoints protegidos siguen exigiendo auth/permiso RIDA. Formulario sigue requiriendo `id_edan_localidad` UNIQUE y EDAN aprobado. `*_off` aceptados en payloads. Dedupe de persona integrante y unicidad motor de necesidades (`uq_necesidad_motor_familia_articulo`) intactas.

### Resultados observados (origen, 2026-11-19, rama `migraciones` base `7df17f0`)
- `python3 -m py_compile` de `api/rida/{schemas,service,router}.py` y `api/rida/necesidades/{schemas,service,router}.py`: **OK**.
- `diff -q` migración espejo (`database/migrations` vs `despliegue/migraciones`): **idénticas**.
- Migración **no aplicada** en esta sesión (no se ejecutó `psql`/cambio de BD ni reinicio de servicio); verificación SQL/curl end-to-end queda para ejecución en entorno con BD disponible (registrar resultados al aplicar).

## 10. Notas, compatibilidad y rollback
- **Compatibilidad:** aditivo; `*_off` conservados como código visible y aceptados; clientes legados que envíen solo `*_off` siguen operando (upsert por `*_off`/lógica existente preservada como fallback). Clientes nuevos deben enviar `uuid_*` para idempotencia real.
- **Duplicado de persona:** respuesta 400 por regla de persona no equivale a fallo de idempotencia de sync (el mismo `uuid_integrante` reintentado resuelve al mismo registro).
- **Limitaciones conocidas (PENDIENTE, fase convergencia):** sin `sync/pull` incremental, sin LWW/conflicto por timestamp del dato, sin tombstones/borrado offline propagable; push sobrescribe por llegada. Recomendado alinear a patrón EDAN (`sync/pull|push|ack`, version/fecha, borrados).
- **Dump:** tras aplicar en BD y validar, regenerar `despliegue/dump/` con `bash despliegue/scripts/generar_dump.sh` y registrar nombre/fecha en este doc.
- **Rollback (preciso):** revertir commit de código y reiniciar API. En BD (si se requiere deshacer, con ventana de mantenimiento y tras verificar que no hay datos que dependan): `DROP TRIGGER IF EXISTS trg_uuid_{familia,integrante,ubicacion,necesidad}` en sus tablas; `DROP FUNCTION IF EXISTS rida.fn_uuid_{familia,integrante,ubicacion,necesidad}()`; `DROP INDEX IF EXISTS rida.uq_{familia,integrante,ubicacion,necesidad}_uuid`; `ALTER TABLE rida.{familia,integrante,ubicacion_familia,necesidad} DROP COLUMN IF EXISTS uuid_{familia,integrante,ubicacion,necesidad}`. (Preferir corrección hacia adelante.)
