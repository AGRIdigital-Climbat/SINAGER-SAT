# OND — Aprobado 3/5 por defecto + catálogo declaratoria de emergencia (v2.88.0)

## 1. Contexto
- **Esquemas BD afectados:** `ond` (vista), `repositorio` (catálogo) y lecturas de `edan`, `rida`, `shared`.
- **Módulos/API:** `api/ond/*`, `api/edan/service.py` (filtro `id_estados`), catálogo consumido por `api/repositorio/router.py`.
- **Rama:** `release/terminado`.
- **Commits:** checkpoint previo `27c6ad2` (“chore: checkpoint antes de cambios OND…”). **Los cambios de este paquete están en working tree, sin commit final** (ver §11).
- **Fecha:** 2026-12-12.
- **Dump asociado:** `despliegue/dump/db_sinagersat_20261212_131144.sql` (418 MB, incluye catálogo y vista).

## 2. Objetivo y decisiones
1. Unificar en toda la API OND el criterio legal **EDAN aprobado = `id_estado IN (3, 5)`** (3 = Aprobado, 5 = Aprobado ajuste), reutilizando el parámetro existente `incluir_historico`:
   - `false` (default): solo EDAN aprobados 3/5.
   - `true`: histórico completo (pendientes, observados, rechazados, huérfanos, sin EDAN/legacy).
2. Agregar al catálogo `repositorio.tipo_documento` el tipo **`declaratoria_emergencia`** y hacer que `ond.v_declaratorias` rastree el EDAN/estado, incluyendo declaratorias ligadas a un evento RIDA.
3. Decisiones confirmadas por el usuario:
   - **No crear un parámetro nuevo**; usar `incluir_historico`.
   - **Aprobado = 3 y 5 juntos**.
   - Aplicar el switch también a `stock`, `cortes` y `auditoría` por uniformidad.
   - El catálogo se consume vía `GET /api/v2/repositorio/tipos`; **basta la fila semilla**, no se requiere cambio de código en el endpoint.
4. Decisiones rechazadas / sin cambio:
   - No se agrega `id_estados` como query param público en OND (solo se usa interno en `/edanes`).
   - `GET /api/v2/repositorio/tipos` no se modifica: ya lista `repositorio.tipo_documento`.
   - `docs/MOTOR_APROBACION_RIDA.md` no cambia (el motor no se toca).

## 3. Archivos
### NUEVOS
- `database/migrations/v2.88.0_ond_declaratoria_emergencia.sql`: agrega el tipo de documento y redefine `ond.v_declaratorias` con rastreo EDAN/RIDA.
- `despliegue/migraciones/v2.88.0_ond_declaratoria_emergencia.sql`: **espejo textual idéntico** (`diff -q` OK).
- `cambios_replicacion/OND_incluir_historico_declaratoria_v288.md`: este handoff.

### MODIFICADOS
- `api/ond/service.py` →
  - `_apply_legal` (usa `IN (3,5)`).
  - `_decl_where` (nuevo `incluir_historico`; condiciones por EDAN 3/5).
  - `_rida_where` (`IN (3,5)`).
  - Nuevo helper `_evento_aprobado_exists`.
  - `indicadores`, `por_departamento`, `por_municipio`, `por_evento`, `declaratorias`, `atenciones_resumen`, `atenciones_entregas`, `solicitudes_pendientes`, `trazabilidad`, `situacion_nacional`, `proyeccion_riesgo`, `auditoria_inconsistentes`.
  - `cortes`, `rida_stock` (parámetro no-op).
  - `rida_apoyos` (deja de forzar histórico), `ond_rida_apoyos_externos`, `rida_evidencias`, `rida_offline_sync`, `rida_rehabilitacion`, `rida_maquinaria`, `rida_operacion`.
- `api/ond/router.py` → endpoints indicados en §6.1; agrega `incluir_historico` y lo pasa al service. `/edanes` y `/edanes/detallado` usan `f["id_estados"] = [3,5]`.
- `api/edan/service.py` → `_filters` soporta `id_estados` (`id_estado = ANY(:id_estados)`).
- `OND_COBERTURA_REQUERIMIENTO.md` → regla legal actualizada (3/5 y alcance del switch).
- `doc_rida.md` → nota de default 3/5 en reportes OND.
- `cambios_replicacion/INSTRUCCIONES.md` → fila índice `AS`.

### FUERA DEL REPO
- `/etc/systemd/system/sinagersat-api.service` → **sin cambios de contenido**; se reinicia para recargar código. Contenido exacto relevante:
  ```ini
  [Service]
  Type=simple
  User=prosuco
  Group=prosuco
  WorkingDirectory=/home/prosuco/SINAGERSAT/BaseData
  ExecStart=/home/prosuco/SINAGERSAT/BaseData/venv/bin/uvicorn api.main:app --host 0.0.0.0 --port 8000 --workers 3
  Restart=on-failure
  RestartSec=10
  StartLimitBurst=3
  StartLimitIntervalSec=60
  Environment=PATH=/home/prosuco/SINAGERSAT/BaseData/venv/bin:/usr/bin:/bin
  EnvironmentFile=/home/prosuco/SINAGERSAT/BaseData/.env
  ```
- `despliegue/dump/db_sinagersat_20261212_131144.sql` → dump regenerado (418 MB); el script conserva solo los 3 más recientes y eliminó `db_sinagersat_20261128_225204.sql`.

## 4. Migraciones
- **Archivo exacto:** `database/migrations/v2.88.0_ond_declaratoria_emergencia.sql`.
- **Espejo:** `despliegue/migraciones/v2.88.0_ond_declaratoria_emergencia.sql`; verificado con `diff -q` → idéntico.
- **Idempotencia:** `BEGIN; INSERT ... ON CONFLICT (codigo) DO NOTHING; CREATE OR REPLACE VIEW ...; COMMIT;`.
- **Segunda pasada probada:** `INSERT 0 0` + `CREATE VIEW` sin error.
- **Aplicación exacta:**
  ```bash
  set -a; source .env; set +a
  psql "$DATABASE_URL" -v ON_ERROR_STOP=1 -f database/migrations/v2.88.0_ond_declaratoria_emergencia.sql
  ```
- **Orden:** después de `v2.70.0_ond_reportes.sql` (creó la vista) y de las migraciones que crean `repositorio.tipo_documento`, `repositorio.documentos`, `rida.evento_rida`, `edan.edan` y `edan.estado_edan` (todas ya existentes en el gemelo actual).

## 5. BD — objetos creados/alterados
### 5.1 `repositorio.tipo_documento` — fila nueva
DDL de la tabla (relevante; tipos/defaults reales):

| columna | tipo | nulo | default |
|---|---|---|---|
| `id_tipo_documento` | integer | NO | `nextval('repositorio.tipo_documento_id_tipo_documento_seq')` |
| `codigo` | varchar | NO | — |
| `nombre` | varchar | NO | — |
| `descripcion` | text | Sí | — |
| `orden` | integer | Sí | `0` |
| `activo` | boolean | Sí | `true` |
| `requiere_versionado` | boolean | Sí | `false` |
| `extensiones_permitidas` | varchar | Sí | `'pdf'` |
| `tamano_maximo_bytes` | integer | Sí | `52428800` |

Fila insertada:

| columna | valor |
|---|---|
| `id_tipo_documento` | `75` en origen (autogenerado; no hardcodear en el gemelo) |
| `codigo` | `declaratoria_emergencia` |
| `nombre` | `Declaratoria de emergencia` |
| `descripcion` | `Declaratoria de emergencia emitida por la autoridad competente (Gobierno Municipal, COE/COMURADE)` |
| `orden` | `9` |
| `requiere_versionado` | `TRUE` |
| `extensiones_permitidas` | `pdf` |
| `tamano_maximo_bytes` | `52428800` (50 MB) |
| `activo` | `true` (default) |

Semántica: el tipo se ofrece en el catálogo del repositorio para subir PDFs de declaratoria; no crea documentos por sí mismo.

> **Ojo:** `declaratoria_desastre` **ya existía** (tipo id `18`, orden `10`) desde migraciones previas. Este cambio **no lo crea**, pero sí lo incluye explícitamente en el filtro de `ond.v_declaratorias`, por lo que OND muestra **ambos** tipos: `declaratoria_desastre` (ya hubiera documentos o no) y `declaratoria_emergencia` (nuevo). También se conserva `ley_municipal` en el filtro histórico.

### 5.2 `ond.v_declaratorias` — vista redefinida
Columnas expuestas (23, mismo orden previo + 4 nuevas al final):

| # | columna | fuente / semántica |
|---|---|---|
| 1 | `id_documento` | `repositorio.documentos.id_documento` |
| 2 | `id_departamento` | `repositorio.documentos.id_departamento` |
| 3 | `departamento` | `shared.departamento.nombre` |
| 4 | `id_provincia` | `repositorio.documentos.id_provincia` |
| 5 | `provincia` | `shared.provincia.nombre` |
| 6 | `id_municipio` | `repositorio.documentos.id_municipio` |
| 7 | `municipio` | `shared.municipio.nombre` |
| 8 | `codigo_ine_municipio` | `shared.municipio.codigo_ine` |
| 9 | `fecha_promulgacion` | `repositorio.documentos.fecha_documento` |
| 10 | `nombre_documento` | `repositorio.documentos.nombre_documento` |
| 11 | `codigo_documento` | `repositorio.documentos.codigo_documento` |
| 12 | `id_edan` | **efectivo**: `COALESCE(d.id_edan, ev.id_edan)` (directo o heredado del evento RIDA) |
| 13 | `id_evento_rida` | `repositorio.documentos.id_evento_rida` |
| 14 | `id_tipo_evento` | `edan.edan.id_tipo_evento` del EDAN efectivo |
| 15 | `evento` | `edan.tipo_evento.nombre` |
| 16 | `nivel` | `municipal` si hay `id_municipio`; si no `departamental` |
| 17 | `tipo` | `desastre` si el código de tipo contiene `desastre`; si no `emergencia` |
| 18 | `multievento` | `nombre_documento` contiene ` y ` o `,` |
| 19 | `activo` | `repositorio.documentos.activo` |
| 20 | `origen` | **nueva**; `repositorio.documentos.origen` (ejemplo observado: `EDAN`) |
| 21 | `codigo_edan` | **nueva**; `edan.edan.codigo_edan` del EDAN efectivo |
| 22 | `id_estado` | **nueva**; `edan.edan.id_estado` del EDAN efectivo |
| 23 | `estado_edan` | **nueva**; `edan.estado_edan.nombre` |

Filtro de la vista: `d.activo = TRUE` y tipos `('ley_municipal','declaratoria_desastre','declaratoria_emergencia')` o código/nombre con `%declaratoria%`. **La vista NO filtra por estado**; el filtro 3/5 se aplica en el servicio para que `incluir_historico=true` muestre todo.

## 6. APIs y esquemas
### 6.1 Endpoints OND modificados
- **Router/archivo:** `api/ond/router.py` (`APIRouter(prefix="/ond", tags=["OND > Reportes"])`, montado en `/api/v2`).
- **Auth:** **ninguna** (público; sin `Depends(get_current_user)` ni API key; OpenAPI sin `security`). Responde 200 sin token.
- **Content-type:** `application/json` (GET, sin body).
- **Envelope:** `SuccessResponse` = `{"success": bool, "message": str, "data": Any, "total": int|null}`.

Parámetros comunes:
- `incluir_historico`: boolean, default `false`.
- `limit`: integer, default `100`, `ge=1`, `le=500` (en `/edanes` y `/edanes/detallado`, default `50`).
- `skip`: integer, default `0`, `ge=0`.
- `todos`: boolean, default `false`.
- Fechas `desde`/`hasta`: string `YYYY-MM-DD`, default `null`.
- IDs (`id_departamento`, `id_municipio`, `id_tipo_evento`, etc.): integer, default `null`.

| Método | Ruta completa | Filtro 3/5 aplicado en | Parámetros extra (además de `incluir_historico` y paginación) |
|---|---|---|---|
| GET | `/api/v2/ond/afectacion/indicadores` | `edan.edan` | `id_tipo_evento`, `desde`, `hasta`, `id_departamento`, `id_municipio`, `procedencia` |
| GET | `/api/v2/ond/afectacion/por-departamento` | `edan.edan` | idem indicadores |
| GET | `/api/v2/ond/afectacion/por-municipio` | `edan.edan` | idem indicadores |
| GET | `/api/v2/ond/afectacion/por-evento` | `edan.edan` | idem indicadores |
| GET | `/api/v2/ond/declaratorias` | repositorio + EDAN directo/RIDA | `id_tipo_evento`, `desde`, `hasta`, `nivel`, `tipo`, `id_departamento`, `id_municipio` |
| GET | `/api/v2/ond/atenciones/resumen` | EDAN del evento RIDA | `desde`, `hasta`, `id_departamento`, `id_tipo_evento` |
| GET | `/api/v2/ond/atenciones/entregas` | EDAN del evento RIDA | `desde`, `hasta`, `id_departamento`, `id_municipio`, `id_tipo_evento` |
| GET | `/api/v2/ond/atenciones/solicitudes-pendientes` | EDAN del evento RIDA | `hasta`, `id_departamento` |
| GET | `/api/v2/ond/atenciones/trazabilidad` | EDAN del evento RIDA | `id_tipo_evento`, `desde`, `hasta` |
| GET | `/api/v2/ond/situacion-nacional` | `edan.edan` + declaratorias | `fecha_corte` |
| GET | `/api/v2/ond/proyeccion-riesgo` | `edan.edan` | `id_tipo_evento`, `trimestre` |
| GET | `/api/v2/ond/auditoria/inconsistentes` | `edan.edan` | `id_tipo_evento`, `desde`, `hasta` |
| GET | `/api/v2/ond/cortes` | **no-op** (sin vínculo EDAN) | `id_tipo_evento`, `desde`, `hasta` |
| GET | `/api/v2/ond/rida/kpi` | EDAN del evento RIDA | `desde`, `hasta`, `id_departamento`, `id_municipio`, `id_tipo_evento`, `id_modalidad`, `motor`, `etapa` |
| GET | `/api/v2/ond/rida/solicitudes` | EDAN del evento RIDA | idem `rida/kpi` |
| GET | `/api/v2/ond/rida/procesos` | EDAN del evento RIDA | idem `rida/kpi` |
| GET | `/api/v2/ond/rida/stock` | **no-op** (sin vínculo EDAN) | `id_almacen`, `id_articulo`, `id_departamento`, `id_municipio` |
| GET | `/api/v2/ond/rida/cobertura` | EDAN del evento RIDA | idem `rida/kpi` |
| GET | `/api/v2/ond/rida/trazabilidad` | EDAN del evento RIDA | idem `rida/kpi` |
| GET | `/api/v2/ond/rida/beneficiarios` | EDAN del evento RIDA | idem `rida/kpi` |
| GET | `/api/v2/ond/rida/apoyos` | EDAN del evento RIDA | idem `rida/kpi` + `agrupar_por` (string: `familia|persona|comunidad|municipio|departamento`) |
| GET | `/api/v2/ond/rida/donantes` | EDAN del evento RIDA | `desde`, `hasta`, `id_departamento`, `id_municipio`, `id_tipo_evento`, `motor`, `etapa` |
| GET | `/api/v2/ond/rida/apoyos-externos` | EDAN del evento RIDA | `id_proveedor`, `id_evento_rida`, `id_solicitud`, `id_departamento`, `id_municipio`, `id_familia`, `id_articulo`, `desde`, `hasta` |
| GET | `/api/v2/ond/rida/evidencias` | EDAN del evento RIDA | `desde`, `hasta`, `id_departamento`, `id_municipio`, `id_solicitud`, `id_evento_rida`, `tipo_entrega`, `fuente`, `dispositivo_id`, `evidencia` |
| GET | `/api/v2/ond/rida/offline-sync` | EDAN del evento RIDA | `desde`, `hasta`, `id_departamento`, `id_municipio`, `id_entrega`, `sync_status`, `fuente`, `dispositivo_id` |
| GET | `/api/v2/ond/rida/rehabilitacion` | EDAN del evento RIDA | `desde`, `hasta`, `id_departamento`, `id_municipio`, `id_solicitud`, `id_evento_rida`, `id_modalidad`, `etapa` |
| GET | `/api/v2/ond/rida/operacion` | EDAN del evento RIDA | `desde`, `hasta`, `id_departamento`, `id_municipio`, `id_tipo_evento`, `motor` |
| GET | `/api/v2/ond/rida/maquinaria` | EDAN del evento RIDA | `desde`, `hasta`, `id_departamento`, `id_municipio`, `id_evento_rida`, `id_solicitud` |
| GET | `/api/v2/ond/edanes` | `edan.edan` (`id_estados=[3,5]`) | `id_tipo_evento`, `desde`, `hasta`, `id_departamento`, `id_municipio`, `procedencia`, `limite` (`limit`), `modo` (`detallado|compacto`) |
| GET | `/api/v2/ond/edanes/detallado` | `edan.edan` (`id_estados=[3,5]`) | idem `/edanes` sin `modo` |

### 6.2 Endpoint del catálogo (nuevo tipo visible)
| Método | Ruta completa | Auth | Respuesta |
|---|---|---|---|
| GET | `/api/v2/repositorio/tipos` | JWT `Depends(get_current_user)` (sin `module_permiso` en v2) | `DataListResponse[TipoDocumentoResponse]`: `{success, message, data:[{id_tipo_documento, codigo, nombre, descripcion, orden, activo, requiere_versionado, extensiones_permitidas, tamano_maximo_bytes}], total}` |

- Query: `include_inactive` boolean default `false` (si `true`, incluye `activo=FALSE`).
- Router: `api/repositorio/router.py` (`create_repositorio_router`, `TAG_CATALOGO = "Repositorio > Catálogo"`), montado en `/api/v2`.
- El nuevo registro aparece por `orden=9` y `activo=true`.

### 6.3 Errores observados
- `GET /api/v2/ond/declaratorias?limit=0` → **422**:
  ```json
  {"detail":[{"type":"greater_than_equal","loc":["query","limit"],"msg":"Input should be greater than or equal to 1","input":"0","ctx":{"ge":1}}]}
  ```
- `GET /api/v2/ond/declaratorias?incluir_historico=abc` → **422**:
  ```json
  {"detail":[{"type":"bool_parsing","loc":["query","incluir_historico"],"msg":"Input should be a valid boolean, unable to interpret input","input":"abc"}]}
  ```
- `GET /api/v2/repositorio/tipos` sin token → **401** (auth JWT requerida).

### 6.4 Contratos que NO cambian
- Firma/estructura base de todos los endpoints OND (siguen públicos, mismas rutas, mismo envelope `SuccessResponse`).
- `SuccessResponse` no cambia (`success`, `message`, `data`, `total`).
- Esquema `TipoDocumentoResponse` no cambia.
- No se alteran endpoints de escritura ni el motor de aprobación RIDA.

### 6.5 Ejemplo de respuesta (`GET /api/v2/ond/declaratorias?limit=1`)
```json
{
  "success": true,
  "message": "Declaratorias listadas",
  "data": [{
    "id_documento": 404,
    "nivel": "municipal",
    "tipo": "emergencia",
    "numero_ley_decreto": "Manual_Operativo_EDAN_RIDA",
    "fecha_promulgacion": "2026-12-09",
    "departamento": {"id": 2, "codigo_ine": null, "nombre": "La Paz"},
    "municipio": {"id": 21002, "codigo_ine": "021002", "nombre": "Quime"},
    "codigo_ine": "021002",
    "evento": {"id": 17, "nombre": "Lluvias intensas"},
    "multievento": false,
    "id_edan": 17110,
    "id_evento_rida": null,
    "codigo_edan": "021002/2026/002",
    "id_estado": 3,
    "estado_edan": "Aprobado",
    "origen": "EDAN",
    "fuente": "Repositorio (OND)"
  }],
  "total": 2
}
```

## 7. Config/entorno
- **Sin variables nuevas** en `.env`.
- **Sin cambios** en `requirements.txt`; `psycopg2-binary>=2.9` ya soporta `= ANY(:lista)`.
- Variables existentes usadas: `DATABASE_URL` (API/psql), `.env` cargado por systemd (`EnvironmentFile`).

## 8. Servicios/procesos
- Unidad: **`sinagersat-api.service`** (`/etc/systemd/system/sinagersat-api.service`).
- `User=prosuco`, `Group=prosuco`, `WorkingDirectory=/home/prosuco/SINAGERSAT/BaseData`.
- `ExecStart=.../venv/bin/uvicorn api.main:app --host 0.0.0.0 --port 8000 --workers 3`.
- Puerto: `8000`. Workers: `3`.
- Comando de recarga (no requiere `daemon-reload` porque la unidad no cambia):
  ```bash
  sudo systemctl restart sinagersat-api
  systemctl is-active sinagersat-api   # esperado: active
  ss -ltnp | grep ':8000'              # esperado: LISTEN en 0.0.0.0:8000
  ```

## 9. Replicación en el gemelo (orden exacto)
0. **Respaldo de seguridad ANTES de tocar nada** (roles/grants) y dump del paquete:
   ```bash
   pg_dumpall -g > /tmp/security_before_v288.sql
   bash despliegue/scripts/generar_dump.sh
   ls -lh despliegue/dump/   # confirmar el .sql nuevo
   ```
1. **Llevar el paquete de código**:
   - Rama `release/terminado`; checkpoint `27c6ad2` + cambios de este documento.
   - **PENDIENTE:** el commit final aún no existe; si el gemelo usa `git pull`, primero commitear/pushear el working tree (no incluido en `27c6ad2`). Si no, copiar los archivos de §3.
   ```bash
   git pull origin release/terminado   # cuando exista el commit final
   ```
2. **Dependencias** (solo si cambió `requirements.txt`; en este cambio **no aplica**):
   ```bash
   venv/bin/pip install -r requirements.txt
   ```
3. **Migración** (idempotente):
   ```bash
   set -a; source .env; set +a
   psql "$DATABASE_URL" -v ON_ERROR_STOP=1 -f database/migrations/v2.88.0_ond_declaratoria_emergencia.sql
   ```
4. **Sincronizar espejo** (si no vino por git):
   ```bash
   diff -q database/migrations/v2.88.0_ond_declaratoria_emergencia.sql \
           despliegue/migraciones/v2.88.0_ond_declaratoria_emergencia.sql
   ```
5. **Reiniciar API**:
   ```bash
   sudo systemctl restart sinagersat-api
   systemctl is-active sinagersat-api
   ```
6. **Precargas/datos**: no aplica (sin modelos ni seeds nuevos aparte del catálogo insertado por la migración).

## 10. Verificación
### 10.1 SQL (origen, resultados reales 2026-12-12)
```sql
SELECT id_tipo_documento, codigo, nombre, orden, activo
FROM repositorio.tipo_documento
WHERE codigo IN ('declaratoria_desastre','declaratoria_emergencia','ley_municipal')
ORDER BY orden, codigo;
-- 4  | ley_municipal           | Ley Municipal              | 4  | t
-- 75 | declaratoria_emergencia | Declaratoria de emergencia | 9  | t
-- 18 | declaratoria_desastre   | Declaratoria de desastre   | 10 | t

SELECT td.codigo, count(*) AS documentos
FROM repositorio.documentos d
JOIN repositorio.tipo_documento td ON td.id_tipo_documento = d.id_tipo_documento
WHERE td.codigo IN ('declaratoria_desastre','declaratoria_emergencia','ley_municipal')
GROUP BY td.codigo ORDER BY td.codigo;
-- declaratoria_desastre | 1
-- ley_municipal         | 1
-- (declaratoria_emergencia aún sin documentos en origen)

SELECT origen, tipo, count(*) FROM ond.v_declaratorias GROUP BY origen, tipo ORDER BY origen, tipo;
-- EDAN | emergencia | 1   (ley_municipal)
-- RIDA | desastre   | 1   (declaratoria_desastre heredada de evento RIDA)

SELECT column_name
FROM information_schema.columns
WHERE table_schema = 'ond' AND table_name = 'v_declaratorias'
ORDER BY ordinal_position;
-- 23 columnas; incluye origen, codigo_edan, id_estado, estado_edan

SELECT id_estado, count(*) FROM edan.edan GROUP BY id_estado ORDER BY id_estado;
-- 1 | 6   3 | 70

SELECT count(*) FROM edan.edan WHERE id_estado IN (3,5);
-- 70
```

### 10.2 curl OND (`incluir_historico=false` vs `true`, todos HTTP 200)
Comando usado por endpoint:
```bash
curl -s -o /tmp/r.json -w '%{http_code}\n' \
  "http://127.0.0.1:8000/api/v2/ond/<ruta>?limit=1&incluir_historico=<false|true>"
```

| Endpoint | false | true |
|---|---|---|
| `/afectacion/indicadores` | 200 | 200 |
| `/afectacion/por-departamento` | 200 total 8 | 200 total 9 |
| `/afectacion/por-municipio` | 200 total 73 | 200 total 255 |
| `/afectacion/por-evento` | 200 total 11 | 200 total 26 |
| `/declaratorias` | 200 total 2 | 200 total 2 |
| `/atenciones/resumen` | 200 total 0 | 200 total 0 |
| `/atenciones/entregas` | 200 total 0 | 200 total 0 |
| `/atenciones/solicitudes-pendientes` | 200 total 4 | 200 total 4 |
| `/atenciones/trazabilidad` | 200 total 2 | 200 total 2 |
| `/situacion-nacional` | 200 | 200 |
| `/proyeccion-riesgo` | 200 total 33 | 200 total 103 |
| `/auditoria/inconsistentes` | 200 total 0 | 200 total 1 |
| `/cortes` | 200 total 0 | 200 total 0 (no-op) |
| `/rida/kpi` | 200 | 200 |
| `/rida/solicitudes` | 200 total 4 | 200 total 4 |
| `/rida/procesos` | 200 total 4 | 200 total 4 |
| `/rida/stock` | 200 total 5 | 200 total 5 (no-op) |
| `/rida/cobertura` | 200 total 1 | 200 total 1 |
| `/rida/trazabilidad` | 200 total 2 | 200 total 2 |
| `/rida/beneficiarios` | 200 total 16 | 200 total 16 |
| `/rida/apoyos` | 200 total 0 | 200 total 0 |
| `/rida/donantes` | 200 total 0 | 200 total 0 |
| `/rida/apoyos-externos` | 200 total 0 | 200 total 0 |
| `/rida/evidencias` | 200 total 0 | 200 total 0 |
| `/rida/offline-sync` | 200 total 0 | 200 total 0 |
| `/rida/rehabilitacion` | 200 total 0 | 200 total 0 |
| `/rida/operacion` | 200 total 3 | 200 total 3 |
| `/rida/maquinaria` | 200 total 0 | 200 total 0 |
| `/edanes` | 200 total 70 | 200 total 76 |
| `/edanes/detallado` | 200 total 70 | 200 total 76 |

Todos los cuerpos devolvieron `success: true`; `data` es lista u objeto según endpoint y `total` coincide con la columna. Ejemplo completo de cuerpo en §6.5.

### 10.3 Casos negativos / regresión
- `limit=0` → 422 (`greater_than_equal`, ver §6.3).
- `incluir_historico=abc` → 422 (`bool_parsing`, ver §6.3).
- `GET /api/v2/repositorio/tipos` sin token → 401 (sigue exigiendo JWT).
- Endpoints OND siguen sin token → 200.
- 403/404/409 no aplican a estos GET (no hay recurso por ID ni conflicto de escritura).

### 10.4 Otros chequeos
- `python3 -m py_compile api/ond/service.py api/ond/router.py api/edan/service.py` → OK.
- `diff -q` migración/espejo → OK.
- Migración aplicada 2 veces: `INSERT 0 1 / CREATE VIEW` y `INSERT 0 0 / CREATE VIEW`.
- API reiniciada con **3 workers**; puerto `8000` activo.
- Dump regenerado: `despliegue/dump/db_sinagersat_20261212_131144.sql` (418 MB), incluye `declaratoria_emergencia` y la nueva vista.

## 11. Notas / rollback
- `incluir_historico=true` restaura el comportamiento histórico completo.
- `stock` y `cortes` aceptan el parámetro por uniformidad del frontend, pero no cambian resultados (no tienen vínculo EDAN).
- `/rida/apoyos` ahora respeta el default 3/5 (antes forzaba histórico); el frontend debe enviar `incluir_historico=true` si necesita el comportamiento anterior.
- **PENDIENTE:** commit final del paquete en `release/terminado` (el checkpoint `27c6ad2` es previo y no contiene estos cambios). El gemelo no puede `git pull` hasta entonces.
- Correcciones durante la implementación (sin cambio de contrato): `rida_rehabilitacion` agrupó su `OR` con paréntesis para que el `AND EXISTS` no alterara la precedencia; `/edanes` pasó de `id_estado=3` a `id_estados=[3,5]`.
- Proceso en origen: el respaldo previo disponible era `despliegue/dump/db_sinagersat_20261129_004443.sql`; la migración se aplicó y luego se regeneró el dump `db_sinagersat_20261212_131144.sql`. En el gemelo se debe ejecutar el paso 0 (respaldo) **antes** de la migración.
- Sin cambios de esquema en `edan` ni `rida`; sin cambios en el motor de aprobación; sin cambios en la subida de documentos del repositorio (solo catálogo + vista de lectura).
- Rollback de código: `git revert` del commit final.
- Rollback de vista: restaurar el bloque `CREATE OR REPLACE VIEW ond.v_declaratorias` de `database/migrations/v2.70.0_ond_reportes.sql`.
- Rollback de catálogo (solo si ningún documento usa el tipo):
  ```sql
  DELETE FROM repositorio.tipo_documento WHERE codigo = 'declaratoria_emergencia';
  ```
