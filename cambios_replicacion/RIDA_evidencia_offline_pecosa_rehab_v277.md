# RIDA — Evidencia offline, cierre AH y PECOSA rehabilitación v2.77.0/v2.78.0

## 1. Contexto

- Esquemas afectados: `rida`, `repositorio`.
- Módulos afectados: `api/almacenes`, `api/ayuda_humanitaria`, `api/ond`.
- Rama: `migraciones`.
- Base Git anterior del paquete: `6835835`.
- Fecha: 2026-11-28.
- Cambio solicitado: implementar paquete mínimo:
  - evidencia obligatoria real para entregas por familia;
  - sync offline de entregas/evidencias;
  - PECOSA de rehabilitación e insumos;
  - revisión de reportes OND sobre RIDA;
  - docs web y handoff replicable.

## 2. Objetivo y decisiones

**Objetivo.** Convertir la entrega por familia en un respaldo operativo con
idempotencia offline, foto geolocalizada y vínculo documental, sin exigir firma
digital del beneficiario; permitir PECOSAs de rehabilitación; exponer estos datos
en OND.

Decisiones tomadas:

1. Para cerrar ayuda humanitaria se exige al menos una `rida.entrega_beneficiario`
   por expediente.
2. Cada entrega por familia necesita al menos una evidencia foto sincronizada:
   `FOTO_ENTREGA` **o** `FOTO_IDENTIFICACION`.
3. `FIRMA_DIGITAL` queda como tipo opcional en `rida.entrega_evidencia`; no se
   exige al beneficiario.
4. Las firmas del acta son declarativas; el acta es opcional para cerrar. Si se
   registra, puede tener cero o una firma declarativa sin bloqueo.
5. `id_acta_entrega` en `rida.entrega_beneficiario` es **nullable** y se rellena
   cuando se registra un acta para esa PECOSA.
6. La evidencia offline usa dos UUIDs de cliente:
   - `entrega_beneficiario.local_uuid` para idempotencia de la entrega;
   - `entrega_evidencia.local_uuid_evidencia` para idempotencia del archivo.
7. Si la evidencia llega antes que la entrega, se guarda con
   `local_uuid_entrega` y queda `PENDIENTE`; al sincronizar la entrega se vincula
   y pasa a `SINCRONIZADO`.
8. PECOSA de rehabilitación usa `rida.entrega.tipo='INSUMOS_REHABILITACION'`.
   El servicio deriva el tipo desde la modalidad cuando llega `id_solicitud`.
9. `cat_insumo_rehabilitacion` se prepara con `id_articulo` nullable y
   `es_stock`; maquinaria (`VIA-*`/tipo `VIAS_TALUDES`) queda `es_stock=false`.
10. No se implementó aún flujo operativo completo de maquinaria/horas.
11. Se corrigieron bugs vivos:
   - `crear_nea` no pasaba `id_entrada` a `almacen_movimiento`;
   - `crear_pecosa` no pasaba `id_entrega` a `almacen_movimiento` en FEFO/lote;
   - router de almacenes tenía una llamada muerta `entregar_bbeneficiario ... if False`.

## 3. Archivos

### Nuevos

| Archivo | Contenido |
|---|---|
| `database/migrations/v2.77.0_entrega_evidencia_offline.sql` | Acta, UUID offline/geolocalización en entrega, tabla `rida.entrega_evidencia`, view de cumplimiento, tipo `evidencia_entrega`. |
| `despliegue/migraciones/v2.77.0_entrega_evidencia_offline.sql` | Espejo textual de la migración v2.77.0. |
| `database/migrations/v2.78.0_pecosa_rehabilitacion.sql` | `id_articulo`/`es_stock` en `rida.cat_insumo_rehabilitacion` y view de insumos de stock. |
| `despliegue/migraciones/v2.78.0_pecosa_rehabilitacion.sql` | Espejo textual de la migración v2.78.0. |
| `cambios_replicacion/RIDA_evidencia_offline_pecosa_rehab_v277.md` | Este handoff. |

### Modificados

| Archivo | Cambio |
|---|---|
| `api/almacenes/schemas.py` | `PECOSACreate.tipo`; `EntregaBeneficiarioCreate` con `id_entrega`, `codigo_familia` opcional, `metodo_verificacion` enum, `local_uuid`, `fuente`, `hora_dispositivo`, lat/lon/precision/dispositivo, `id_acta_entrega` nullable; `EntregaSyncLoteCreate`. |
| `api/almacenes/service.py` | Helpers de validación familia/CI/nombre, `crear_pecosa` deriva tipo y corrige `id_entrega`, `entregar_beneficiario` valida/idempotente, `subir_evidencia`, `listar_entregas_beneficiario`, `sincronizar_entregas_lote`, `pull_entregas_sync`, `cerrar_pecosa` exige evidencia AH. |
| `api/almacenes/router.py` | Nuevos endpoints de evidencia/sync y lista de entregas; elimina dead call; endpoints de `entregar-beneficiario` con errores 422/409 por caso. |
| `api/ayuda_humanitaria/service.py` | `registrar_acta` crea `rida.acta_entrega`, valida documento y vincula entregas; `cerrar_ayuda` valida entrega con evidencia, autoaprueba `entrega` si falta, idempotente si ya `CERRADA`, devuelve esquema de `AprobacionesAyudaResponse`. |
| `api/ayuda_humanitaria/schemas.py` | `ActaRecepcionCreate` ya era opcional; no se rompió. |
| `api/ond/service.py` | `rida_kpi` agrega métricas evidencia/offline/rehab; nuevas funciones `rida_evidencias`, `rida_offline_sync`, `rida_rehabilitacion`. |
| `api/ond/router.py` | Nuevos endpoints OND `/rida/evidencias`, `/rida/offline-sync`, `/rida/rehabilitacion`. |
| `docs/03-offline-y-sincronizacion.md` | Contrato técnico de sync de entregas/evidencias. |
| `docs/manual/08-offline-y-sincronizacion.md` | Guía de campo con endpoints/curl para PECOSAs, entregas y fotos offline. |
| `docs/manual/07-reportes.md` | Reportes OND RIDA nuevos (evidencias, offline-sync, rehabilitación). |
| `docs/manual/04-necesidades.md` | Catálogo rehab actualizado: 24 insumos/servicios y campos `id_articulo`/`es_stock`. |
| `docs/MOTOR_APROBACION_RIDA.md` | Lista OND actualizada con nuevos reportes y sección DGPR previa. |
| `APROBACIONES_RIDA.md` | Nota v2.77.0: cierre AH requiere foto; acta opcional. |
| `AYUDA_HUMANITARIA_BACKEND.md` | Recepción/evidencia/cierre actualizados. |
| `doc_rida.md` | Gaps RIDA/almacenes/offline/reportes actualizados. |
| `cambios_replicacion/INSTRUCCIONES.md` | Índice del paquete. |

## 4. Migraciones

### Aplicación en dev

```bash
psql "$DATABASE_URL" -v ON_ERROR_STOP=1 -f database/migrations/v2.77.0_entrega_evidencia_offline.sql
psql "$DATABASE_URL" -v ON_ERROR_STOP=1 -f database/migrations/v2.78.0_pecosa_rehabilitacion.sql
```

Ambas se aplicaron y se probaron 2 veces en dev.

- `v2.77.0` segunda pasada: NOTICEs por objetos existentes y `COMMIT` OK.
- `v2.78.0` segunda pasada: NOTICEs por columnas/índices existentes y `COMMIT` OK.

### Espejos

```bash
diff -q database/migrations/v2.77.0_entrega_evidencia_offline.sql despliegue/migraciones/v2.77.0_entrega_evidencia_offline.sql
diff -q database/migrations/v2.78.0_pecosa_rehabilitacion.sql despliegue/migraciones/v2.78.0_pecosa_rehabilitacion.sql
```

## 5. BD — objetos creados/alterados

### `rida.acta_entrega` (nueva)

| Columna | Tipo | Reglas |
|---|---|---|
| `id_acta_entrega` | BIGSERIAL | PK |
| `id_entrega` | INTEGER | NOT NULL FK `rida.entrega` |
| `id_solicitud` | INTEGER | NOT NULL FK `rida.solicitud` |
| `id_documento` | BIGINT | NULL FK `repositorio.documentos` |
| `firmas` | JSONB | NULL, array declarativo |
| `observaciones` | TEXT | NULL |
| `fecha` | TIMESTAMP | NOT NULL default NOW |
| `id_usuario_registra` | INTEGER | NULL FK `usuarios.usuario` |
| `fuente` | VARCHAR(10) | CHECK `ONLINE/OFFLINE` |
| `fecha_creacion` | TIMESTAMP | NOT NULL |
| `fecha_modificacion` | TIMESTAMP | NOT NULL |

Índices:

- `idx_acta_entrega_entrega`
- `idx_acta_entrega_solicitud`
- `idx_acta_entrega_fecha`

Trigger: `trg_acta_entrega_mod` → `rida.fn_update_fecha_modificacion`.

### `rida.entrega_beneficiario` (alterada)

Nuevas columnas:

| Columna | Tipo | Reglas |
|---|---|---|
| `local_uuid` | UUID | NOT NULL default `gen_random_uuid()`; UNIQUE |
| `fuente` | VARCHAR(10) | NOT NULL default ONLINE; CHECK ONLINE/OFFLINE |
| `hora_dispositivo` | TIMESTAMP | NOT NULL; backfill desde `fecha_hora_entrega`/`fecha_creacion` |
| `hora_servidor` | TIMESTAMP | NOT NULL default NOW |
| `lat` | NUMERIC(9,6) | NULL |
| `lon` | NUMERIC(9,6) | NULL |
| `precision_m` | NUMERIC(8,2) | NULL |
| `dispositivo_id` | VARCHAR(100) | NULL |

Nuevos FK:

- `id_acta_entrega` → `rida.acta_entrega`
- `id_usuario_entrega` → `usuarios.usuario`
- `id_usuario_recibe_distinto` → `usuarios.usuario`
- `id_documento_lista_firmada` → `repositorio.documentos`

CHECKs:

- `chk_entrega_beneficiario_fuente`
- `chk_entrega_beneficiario_metodo_verificacion`: `CI_DIGITAL`, `CI_FISICO`,
  `FOTO_CI`, `OTRO`.

Índices:

- `entrega_beneficiario_local_uuid_key` (constraint)
- `uq_entrega_beneficiario_local_uuid`
- `idx_entrega_beneficiario_dispositivo`

### `rida.entrega_evidencia` (nueva)

| Columna | Tipo | Reglas |
|---|---|---|
| `id_entrega_evidencia` | BIGSERIAL | PK |
| `local_uuid_evidencia` | UUID | NOT NULL UNIQUE |
| `local_uuid_entrega` | UUID | NULL; vincula entrega offline aún no sincronizada |
| `id_entrega_beneficiario` | BIGINT | NULL FK `rida.entrega_beneficiario` ON DELETE CASCADE |
| `id_entrega` | BIGINT | NULL FK `rida.entrega` |
| `id_acta_entrega` | BIGINT | NULL FK `rida.acta_entrega` |
| `id_documento_servidor` | BIGINT | NULL FK `repositorio.documentos` |
| `tipo_evidencia` | VARCHAR(30) | CHECK `FOTO_ENTREGA`, `FOTO_IDENTIFICACION`, `FOTO_BENEFICIARIO`, `FIRMA_DIGITAL`, `FIRMA_PUNTO_DIGITAL`, `OTRO` |
| `archivo_nombre` | VARCHAR(255) | NOT NULL |
| `archivo_tipo_mime` | VARCHAR(80) | NOT NULL |
| `archivo_tamano_bytes` | BIGINT | NULL o >0 |
| `archivo_hash_sha256` | VARCHAR(64) | NOT NULL |
| `ruta_local` | TEXT | NULL |
| `lat` | NUMERIC(9,6) | NULL |
| `lon` | NUMERIC(9,6) | NULL |
| `precision_m` | NUMERIC(8,2) | NULL |
| `hora_dispositivo` | TIMESTAMP | NULL (obligatorio en fotos por servicio) |
| `hora_servidor` | TIMESTAMP | NOT NULL default NOW |
| `fuente` | VARCHAR(10) | CHECK ONLINE/OFFLINE |
| `dispositivo_id` | VARCHAR(100) | NULL |
| `id_usuario_captura` | INTEGER | NULL FK usuarios |
| `sync_status` | VARCHAR(15) | CHECK PENDIENTE/SUBIENDO/SINCRONIZADO/ERROR |
| `intentos_sincronizacion` | INTEGER | default 0 |
| `ultimo_error` | TEXT | NULL |
| `sincronizado_en` | TIMESTAMP | NULL |
| `es_principal` | BOOLEAN | default TRUE |
| `fecha_captura` | TIMESTAMP | default NOW |
| `fecha_creacion/modificacion` | TIMESTAMP | defaults |
| `observaciones` | TEXT | NULL |

Índices:

- `idx_entrega_evidencia_eb`
- `idx_entrega_evidencia_entrega`
- `idx_entrega_evidencia_local_entrega`
- `idx_entrega_evidencia_sync_status`
- `idx_entrega_evidencia_dispositivo`
- `idx_entrega_evidencia_fecha`

Trigger: `trg_entrega_evidencia_mod`.

### `rida.v_entrega_evidencia_cumplimiento` (nueva)

Columnas observadas:

- `id_entrega_beneficiario`
- `local_uuid`
- `id_entrega`
- `id_acta_entrega`
- `fuente`
- `dispositivo_id`
- `tipo_entrega`
- `id_solicitud`
- `id_evento_rida`
- `solicitud_etapa`
- `id_municipio`
- `id_departamento`
- `id_familia`
- `evidencias_totales`
- `fotos_validas`
- `cumple_evidencia`

Regla de `cumple_evidencia`:

```sql
bool_or(
    ev.tipo_evidencia IN ('FOTO_ENTREGA', 'FOTO_IDENTIFICACION')
    AND ev.id_documento_servidor IS NOT NULL
    AND ev.sync_status = 'SINCRONIZADO'
    AND ev.hora_dispositivo IS NOT NULL
    AND ev.lat IS NOT NULL
    AND ev.lon IS NOT NULL
)
```

### `rida.cat_insumo_rehabilitacion` (alterada)

| Columna | Tipo | Reglas |
|---|---|---|
| `id_articulo` | BIGINT | NULL FK `rida.cat_articulo` ON DELETE SET NULL |
| `es_stock` | BOOLEAN | NOT NULL; `false` para códigos `VIA-%`, nombres `alquiler%` o tipo `4` |

Índices:

- `idx_cat_insumo_rehabilitacion_articulo`
- `idx_cat_insumo_rehabilitacion_stock`

### `rida.v_insumo_rehabilitacion_stock` (nueva)

Expone insumo + tipo + artículo vinculado + `controla_lote`/`controla_vencimiento`
para futuras APIs de rehabilitación.

## 6. APIs y esquemas

### Endpoints nuevos

| Método | Ruta | Auth | Notas |
|---|---|---|---|
| GET | `/api/v2/almacenes/salidas/{id_entrega}/entregas-beneficiario` | JWT | Lista entregas con cumplimiento; `limit/skip/todos/q/evidencia=completa|incompleta`. |
| POST | `/api/v2/almacenes/entregas/{id_entrega_beneficiario}/evidencia` | JWT | Multipart imagen/PDF; `local_uuid_evidencia` opcional; genera documento. |
| POST | `/api/v2/almacenes/evidencias/offline` | JWT | Multipart idempotente por `local_uuid_evidencia`; campos geo/hora. |
| POST | `/api/v2/almacenes/entregas/sync/push` | JWT | Lote de entregas idempotentes por `local_uuid`. |
| GET | `/api/v2/almacenes/entregas/sync/pull` | JWT | PECOSAs despachadas AH/rehab con pendientes. Exención `sync/pull` en skill GET. |
| GET | `/api/v2/ond/rida/evidencias` | JWT/sin token (OND abierto en dev) | Listado dinámico paginado. |
| GET | `/api/v2/ond/rida/offline-sync` | JWT/sin token (OND abierto en dev) | Listado dinámico paginado. |
| GET | `/api/v2/ond/rida/rehabilitacion` | JWT/sin token (OND abierto en dev) | Listado dinámico paginado. |

### Endpoints modificados

| Método | Ruta | Cambio |
|---|---|---|
| POST | `/api/v2/almacenes/{id_almacen}/salidas` | `PECOSACreate.tipo` opcional; deriva por modalidad de `id_solicitud`. |
| POST | `/api/v2/almacenes/salidas/{id_entrega}/entregar-beneficiario` | Valida familia/evento/CI, `local_uuid`, acta nullable; respuesta con `creado`, `evidencias_vinculadas`. |
| POST | `/api/v2/almacenes/{id_almacen}/salidas/{id_entrega}/cerrar` | AH bloquea cierre si no hay entregas o falta evidencia foto. |
| POST | `/api/v2/ayuda-humanitaria/expedientes/{id_solicitud}/acta-recepcion` | Crea `rida.acta_entrega` y vincula entregas; acta/firmas/documento opcionales. |
| POST | `/api/v2/ayuda-humanitaria/expedientes/{id_solicitud}/cerrar` | Valida evidencia, autoaprueba `entrega` si hace falta, idempotente si ya `CERRADA`. |
| GET | `/api/v2/ond/rida/kpi` | Agrega `entregas_familia`, `entregas_con_evidencia`, `entregas_sin_evidencia`, `entregas_offline`, `entregas_con_acta`, `evidencias_pendientes_sync`, `pecosas_rehabilitacion`. |

### Sample PECOSA rehabilitación

Request:

```json
{
  "id_solicitud": 112,
  "fecha_salida": "2026-11-28",
  "nombre_quien_recibe": "Municipio",
  "motivo": "prueba rehabilitacion",
  "detalle": [{"id_articulo": 15, "cantidad": 1}]
}
```

`POST /api/v2/almacenes/2/salidas` devolvió:

```json
{
  "success": true,
  "data": {"id_entrega": 4, "nro_orden": "PECOSA-2026-000001"}
}
```

Verificación BD observada:

```text
id_entrega | tipo
4          | INSUMOS_REHABILITACION
```

### Sample sync entrega offline

`POST /api/v2/almacenes/entregas/sync/push`:

```json
{
  "dispositivo_id": "TEST-OFFLINE-1",
  "entregas": [{
    "id_entrega": 4,
    "id_familia": 35,
    "codigo_familia": "seed15-fam-7",
    "ci_jefe_familia": "4455667",
    "nombre_jefe_familia": "Natividad Choque",
    "metodo_verificacion": "CI_FISICO",
    "local_uuid": "b80a4947-6272-4909-a8f2-c79100f19a5c",
    "hora_dispositivo": "2026-11-28T04:00:00",
    "lat": -16.5,
    "lon": -68.15,
    "precision_m": 8,
    "detalle": [{"id_articulo": 15, "cantidad": 1}]
  }]
}
```

Primera respuesta observada:

```json
{"creados":1,"existentes":0,"evidencias_vinculadas":0,"errores":[]}
```

Segunda pasada (retry):

```json
{"creados":0,"existentes":1,"evidencias_vinculadas":0,"errores":[]}
```

### Sample evidencia offline

`POST /api/v2/almacenes/evidencias/offline` multipart:

```text
archivo=@foto.png
tipo_evidencia=FOTO_ENTREGA
local_uuid_evidencia=0455c6a1-f899-44f3-9d62-bc85a0f64d6f
local_uuid_entrega=b80a4947-6272-4909-a8f2-c79100f19a5c
id_entrega=4
lat=-16.5
lon=-68.15
precision_m=8
hora_dispositivo=2026-11-28T04:00:05
dispositivo_id=TEST-OFFLINE-1
```

Respuesta observada:

```json
{
  "id_entrega_evidencia": 1,
  "id_documento_servidor": 388,
  "local_uuid_evidencia": "0455c6a1-f899-44f3-9d62-bc85a0f64d6f",
  "creado": true,
  "sync_status": "SINCRONIZADO",
  "path": "/uploads/almacenes/entregas/070101/evidencia_f32704c29c194e3493ecda7df4edf3e5.png"
}
```

Retry mismo `local_uuid_evidencia` observada:

```json
{"id_entrega_evidencia":1,"creado":false,"sync_status":"SINCRONIZADO"}
```

### Cierre AH observado

`POST /api/v2/ayuda-humanitaria/expedientes/105/cerrar` con PECOSA sin entregas
respondió 409:

```json
{"detail":"No hay entregas por familia registradas para cerrar el expediente"}
```

Tras entrega + foto, respondió 200 y `data.etapa=CERRADA`.

### Contratos que NO cambian

- No se cambió login/JWT.
- No se cambió repositorio general ni AGETIC.
- No se cambió el motor de rehabilitación: solo rol DGPR previo v2.76.0.
- No se cambió EDAN.

## 7. Config/entorno

- No hay variables nuevas.
- Evidencia se guarda bajo `settings.UPLOAD_DIR/almacenes/entregas/{codigo_ine}/`.
- Tamaño máximo actual: 10 MB.

## 8. Servicios/procesos

- API local reiniciada para cargar código nuevo (`uvicorn api.main:app`, 3 workers).
- No hay systemd nuevo.
- El frontend debe descartar caché de rutas OpenAPI/endpoints nuevos.

## 9. Replicación en el gemelo

0. Respaldo de seguridad:

```bash
bash despliegue/scripts/generar_dump.sh
ls -lh despliegue/dump/
```

1. `git pull` del paquete o copiar archivos listados.
2. Verificar espejos:

```bash
diff -q database/migrations/v2.77.0_entrega_evidencia_offline.sql despliegue/migraciones/v2.77.0_entrega_evidencia_offline.sql
diff -q database/migrations/v2.78.0_pecosa_rehabilitacion.sql despliegue/migraciones/v2.78.0_pecosa_rehabilitacion.sql
```

3. Aplicar migraciones en orden:

```bash
psql "$DATABASE_URL" -v ON_ERROR_STOP=1 -f database/migrations/v2.77.0_entrega_evidencia_offline.sql
psql "$DATABASE_URL" -v ON_ERROR_STOP=1 -f database/migrations/v2.78.0_pecosa_rehabilitacion.sql
```

4. Reiniciar API.
5. Verificar §10.

## 10. Verificación en dev

### SQL

```sql
SELECT column_name
FROM information_schema.columns
WHERE table_schema='rida' AND table_name='entrega_evidencia'
ORDER BY ordinal_position;

SELECT id_entrega_beneficiario, fuente, id_acta_entrega, solicitud_etapa,
       fotos_validas, cumple_evidencia
FROM rida.v_entrega_evidencia_cumplimiento
ORDER BY id_entrega_beneficiario DESC;

SELECT es_stock, count(*)
FROM rida.cat_insumo_rehabilitacion
GROUP BY es_stock ORDER BY es_stock;
```

Resultados observados:

- `v_entrega_evidencia_cumplimiento` con 2 entregas:
  - `id_entrega_beneficiario=2`: fuente OFFLINE, fotos_validas=1, cumple=true;
  - `id_entrega_beneficiario=3`: fuente OFFLINE, id_acta_entrega=2, etapa CERRADA, fotos_validas=1, cumple=true.
- `cat_insumo_rehabilitacion`: 19 `es_stock=true`, 5 `es_stock=false`.

### API

```bash
curl -H "Authorization: Bearer $TOKEN" \
  http://localhost:8000/api/v2/almacenes/entregas/sync/pull?limit=10

curl -H "Authorization: Bearer $TOKEN" \
  http://localhost:8000/api/v2/almacenes/salidas/4/entregas-beneficiario?todos=true

curl -H "Authorization: Bearer $TOKEN" \
  http://localhost:8000/api/v2/ond/rida/kpi

curl -H "Authorization: Bearer $TOKEN" \
  http://localhost:8000/api/v2/ond/rida/evidencias?todos=true

curl -H "Authorization: Bearer $TOKEN" \
  http://localhost:8000/api/v2/ond/rida/offline-sync?todos=true

curl -H "Authorization: Bearer $TOKEN" \
  http://localhost:8000/api/v2/ond/rida/rehabilitacion?todos=true
```

Observados:

- Todos HTTP 200.
- KPI con `entregas_familia=2`, `entregas_con_evidencia=2`,
  `entregas_sin_evidencia=0`, `entregas_offline=2`, `pecosas_rehabilitacion=1`.
- Evidencias listado:
  - entrega 5 AH `con_acta=true`;
  - entrega 4 rehab `cumple_evidencia=true`.
- Rehabilitación listado:
  - PECOSA 4 `INSUMOS_REHABILITACION`, etapa `EN_APROBACION`, 1 entrega con
    evidencia.
- Offline-sync listado:
  - 2 evidencias `SINCRONIZADO` con `id_documento_servidor` 388 y 389.
- Flujo evidencia antes de entrega observado:
  - `POST /almacenes/evidencias/offline` con `local_uuid_entrega` inexistente
    respondió `sync_status=PENDIENTE`;
  - `POST /almacenes/entregas/sync/push` con el mismo `local_uuid` respondió
    `evidencias_vinculadas: 1`;
  - la evidencia pasó a `SINCRONIZADO` con `id_entrega_beneficiario` vinculado.

## 11. Notas / pendientes

- La API actual de sync de entregas **no** es incremental con watermark/ack;
  sigue el patrón por lote idempotente simple.
- No hay endpoint PUT de entrega offline por defecto; reenviar con mismo
  `local_uuid` no duplica pero no actualiza cantidades. Para edición, falta diseño
  de reglas de corrección.
- `cerrar_pecosa` AH bloquea cierre de PECOSA sin entregas/evidencia; para rehab
  no exige familia porque puede entregar a municipio/obra.
- `registrar_acta` puede registrar acta con `id_documento` nulo; si se sube, valida
  existencia en repositorio.
- El tipo de artículo para PECOSA rehab aún requiere mapeo manual de
  `cat_insumo_rehabilitacion.id_articulo`; no se crearon artículos nuevos de stock.
- Dump regenerado en dev: `despliegue/dump/db_sinagersat_20261128_044303.sql`
  (ignorado por Git por `despliegue/dump/.gitignore`; sirve como paquete local/gemelo).
- Rollback:

```sql
BEGIN;
DROP VIEW IF EXISTS rida.v_insumo_rehabilitacion_stock;
ALTER TABLE rida.cat_insumo_rehabilitacion
    DROP CONSTRAINT IF EXISTS cat_insumo_rehabilitacion_id_articulo_fkey;
ALTER TABLE rida.cat_insumo_rehabilitacion
    DROP COLUMN IF EXISTS id_articulo,
    DROP COLUMN IF EXISTS es_stock;

DROP VIEW IF EXISTS rida.v_entrega_evidencia_cumplimiento;
DROP TABLE IF EXISTS rida.entrega_evidencia;
ALTER TABLE rida.entrega_beneficiario
    DROP CONSTRAINT IF EXISTS entrega_beneficiario_id_acta_entrega_fkey,
    DROP CONSTRAINT IF EXISTS entrega_beneficiario_id_usuario_entrega_fkey,
    DROP CONSTRAINT IF EXISTS entrega_beneficiario_id_usuario_recibe_distinto_fkey,
    DROP CONSTRAINT IF EXISTS entrega_beneficiario_id_documento_lista_firmada_fkey,
    DROP CONSTRAINT IF EXISTS chk_entrega_beneficiario_metodo_verificacion,
    DROP CONSTRAINT IF EXISTS chk_entrega_beneficiario_fuente,
    DROP CONSTRAINT IF EXISTS entrega_beneficiario_local_uuid_key,
    DROP COLUMN IF EXISTS local_uuid,
    DROP COLUMN IF EXISTS fuente,
    DROP COLUMN IF EXISTS hora_dispositivo,
    DROP COLUMN IF EXISTS hora_servidor,
    DROP COLUMN IF EXISTS lat,
    DROP COLUMN IF EXISTS lon,
    DROP COLUMN IF EXISTS precision_m,
    DROP COLUMN IF EXISTS dispositivo_id;
DROP TABLE IF EXISTS rida.acta_entrega;
DELETE FROM repositorio.tipo_documento WHERE codigo='evidencia_entrega';
COMMIT;
```
