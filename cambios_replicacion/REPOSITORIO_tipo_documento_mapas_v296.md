# REPOSITORIO — catálogo “Mapas” (tipo `mapas`, PDF) — v2.96.0

## 1. Contexto
- **Esquema/módulo:** `repositorio` (catálogo `repositorio.tipo_documento`) + API v2 `api/repositorio/*` (`/api/v2/repositorio/tipos`, subidas `/edan/{id}/documentos`, `/rida/eventos/{id}/documentos`, `/documentos`).
- **Rama:** `feature/todos-cambios-v292-registrados-gemelo-20261214` (HEAD base `6ad1e72`). Working tree, **sin commit** al redactar este handoff.
- **Fecha:** 2026-12-17.
- **Relacionado (NO se toca):** v2.65.0 (origen DOC_PRECEDENTE), v2.93.0 (declaratorias municipales/departamentales), v2.94.0 (OND `v_declaratorias` tipo cols), v2.95.0 (descarga pública declaratorias + `origen` OTROS — handoff BD/BE). Este cambio solo **agrega 1 fila** al catálogo.

## 2. Objetivo y decisiones
- Agregar un tipo **“Mapas”** al catálogo `repositorio.tipo_documento` para poder subir mapas / planos georreferenciados en PDF al repositorio.
- **Decisiones (confirmadas):**
  - (a) `codigo = 'mapas'`, `nombre = 'Mapas'` (plural, consistente con `declaratorias`, `informes`...).
  - (b) `requiere_versionado = FALSE` (un mapa por subida; sin versionado).
  - (c) `orden = 34` (después del último tipo real y antes de `otro`=99).
  - (d) `extensiones_permitidas = 'pdf'`, `tamano_maximo_bytes = 52428800` (50 MB, default del resto de tipos).
  - (e) `activo = TRUE` (visible en `GET /api/v2/repositorio/tipos?include_inactive=false`).
  - (f) **No se hardcodea** `id_tipo_documento` (deja al `nextval` de la secuencia; en origen quedó **81**, en el gemelo será otro — el `id` NO es contract, solo el `codigo`).
- **No se hace / NO cambia:** no se toca `ond.v_declaratorias` (un mapa **no** es declaratoria y no debe aparecer en `/api/v2/ond/declaratorias`); no se tocan endpoints de subida ni de listado; no se alteran `chk_documentos_origen*`; no se cambia `extensiones_permitidas` del resto; `publico/repositorio/documentos/{id}/descargar` sigue solo declaratorias (los mapas **no** se sirven público).

## 3. Archivos
### NUEVOS
- `database/migrations/v2.96.0_repositorio_tipo_documento_mapas.sql` — migración idempotente (`INSERT ... ON CONFLICT (codigo) DO UPDATE ...`).
- `despliegue/migraciones/v2.96.0_repositorio_tipo_documento_mapas.sql` — **espejo idéntico** (`diff -q` sin salida).
- `cambios_replicacion/REPOSITORIO_tipo_documento_mapas_v296.md` — este handoff.

### MODIFICADOS
- `cambios_replicacion/INSTRUCCIONES.md` — nueva fila **BF** en la tabla índice + nota de alineación.

### FUERA DEL REPO
- **Ningún cambio** en `.env`, systemd, `requirements.txt`, `/uploads/`. No hace falta reiniciar la API (solo datos del catálogo; `service.listar_tipos` lee en vivo `repositorio.tipo_documento`).

## 4. Migración
- **Nombre exacto:** `database/migrations/v2.96.0_repositorio_tipo_documento_mapas.sql`
- **Espejo:** `despliegue/migraciones/v2.96.0_repositorio_tipo_documento_mapas.sql` → **verificado `diff -q` = sin salida**.
- **Idempotencia:** `INSERT ... ON CONFLICT (codigo) DO UPDATE SET nombre, descripcion, orden, requiere_versionado, extensiones_permitidas, tamano_maximo_bytes, activo = EXCLUDED.*` + `BEGIN..COMMIT`. `codigo` es UNIQUE por `tipo_documento_codigo_key`. 2ª pasada sin error (observado).
- **Aplicación en origen (2x, exitosa):**
  ```bash
  cd /home/prosuco/SINAGERSAT/BaseData
  set -a; . ./.env; set +a
  psql "$DATABASE_URL" -v ON_ERROR_STOP=1 -f database/migrations/v2.96.0_repositorio_tipo_documento_mapas.sql
  # Repetir la misma línea: segunda pasada → mismo `INSERT 0 1` + `IDEMPOTENT OK v2.96.0...`
  ```
  Salida (observada, ambas pasadas): `BEGIN / INSERT 0 1 / COMMENT / COMMIT / IDEMPOTENT OK v2.96.0 repositorio tipo_documento Mapas (codigo=mapas)`.
- **Orden relativo:** tras `v2.93.0` (declaratorias) y `v2.95.0` (origen OTROS). No depende de `v2.94.0`.

## 5. BD — objetos creados/alterados (nombres exactos)
### `repositorio.tipo_documento` (INSERT 1 fila, sin ALTER)
Fila resultante en origen (verificado SQL):
| id_tipo_documento | codigo | nombre | descripcion | orden | requiere_versionado | extensiones_permitidas | tamano_maximo_bytes | activo |
|---:|---|---|---|---:|:---:|---|---:|:---:|
| **81** | `mapas` | `Mapas` | `Mapas o planos georreferenciados en PDF` | 34 | f | `pdf` | 52428800 | t |

- **`id_tipo_documento` = 81** en origen; el **gemelo autogenerará el suyo** (nextval de `repositorio.tipo_documento_id_tipo_documento_seq`). **No force el id** — la API y la web se guían por `codigo`.
- Constraints que se respetan: `tipo_documento_pkey` (id), `tipo_documento_codigo_key` (unique codigo → base del `ON CONFLICT`).
- `COMMENT ON COLUMN repositorio.tipo_documento.codigo` actualizado para mencionar “mapas” (v2.96.0).
- **No se alteran** columnas, índices, otras filas, ni constraints de la tabla.
- **FK dependientes** (`repositorio.documentos.id_tipo_documento`, `rida.cat_requisito.id_tipo_documento`, `rida.solicitud_documento.id_tipo_documento`) siguen válidas: el nuevo id no las toca.
- **No cambia** `ond.v_declaratorias` (su `WHERE` no incluye el codigo `mapas`). Los mapas **no** aparecen en `/api/v2/ond/declaratorias`.

## 6. APIs y esquemas

### Endpoints **tocados** (todos por la aparición de la nueva fila; **sin cambio de código**)

| Método | Ruta | Auth | Cambio observable |
|---|---|---|---|
| GET | `/api/v2/repositorio/tipos?include_inactive=false` | JWT | Ahora incluye `{codigo:"mapas",nombre:"Mapas",...}` en `data`. |
| GET | `/api/v2/repositorio/tipos/{id_tipo}` | JWT | Con `id_tipo=81` devuelve la fila “Mapas”. |
| POST | `/api/v2/repositorio/edan/{id_edan}/documentos` | JWT | Acepta `id_tipo_documento=81` → `data.tipo_codigo="mapas"`. |
| POST | `/api/v2/repositorio/rida/eventos/{id_evento_rida}/documentos` | JWT | idem. |
| POST | `/api/v2/repositorio/documentos` | JWT | idem (con `origen=DOC_PRECEDENTE` u `OTROS`). |
| PUT | `/api/v2/repositorio/tipos/81` | JWT (permiso tipo admin, ya existente) | Permite editar nombre/descr/orden/activo sin migrar (ya existe). |
| DELETE | `/api/v2/repositorio/tipos/81` | JWT | Soft-delete (activo=false) via el endpoint; NO usar en gemelo salvo rollback. |
| GET | `/api/v2/repositorio/documentos`, `/filtrar`, `/buscar`, `/todo` | JWT | Filtro `id_tipo_documento=81` lista los mapas subidos. |

**Contratos que NO cambian:** forma de respuesta, `SuccessResponse` envelope, campo `tipo_codigo/tipo_nombre` ya existía (solo toma el nuevo valor). Ninguna ruta nueva, ninguna columna nueva, ningún endpoint nuevo. `ond.v_declaratorias` sigue sin incluir mapa (correcto). `GET /api/v2/repositorio/documentos/{id}/descargar` sigue autenticado. El endpoint público de descarga (`/api/v2/publico/.../descargar`) **NO** sirve mapas (gate por los 4 tipos de declaratoria intacto).

### Ejemplo JSON real (verificado 2026-12-17 en origen, `GET /api/v2/repositorio/tipos?include_inactive=false`)
```json
{"success":true,"message":"...","total":33,"data":[ ...,
  {"id_tipo_documento":81,"codigo":"mapas","nombre":"Mapas",
   "descripcion":"Mapas o planos georreferenciados en PDF",
   "orden":34,"activo":true,"requiere_versionado":false,
   "extensiones_permitidas":"pdf","tamano_maximo_bytes":52428800}, ...]}
```

### Ejemplo subida (verificado real): `POST /api/v2/repositorio/documentos` con `id_tipo_documento=81`, `origen=OTROS`, `file` = PDF 586 B
```json
{"success":true,"message":"Documento subido correctamente","data":{
  "id_documento":409,"id_tipo_documento":81,"tipo_codigo":"mapas","tipo_nombre":"Mapas",
  "origen":"OTROS","codigo_documento":"OTROS-010101-2026-00008",
  "fecha_publicacion":"2026-12-17", ...}}
```
**HTTP 201**. Se **borró después** (`DELETE /documentos/409/hard` → 200 `{"message":"Documento eliminado permanentemente"}`, y `/uploads/repositorio/municipal/10101/...` vacío; verificado `SELECT ... WHERE nombre_documento='TEST MAPA'` → `count=0`).

### Errores conocidos
- `404` al `GET /tipos/{id}` inexistente o `include_inactive=false` con fila soft-deleted (sin cambio de comportamiento).
- `400/422` en subida si `id_tipo_documento` no existe o `activo=false` (ya validado por JOIN, sin código nuevo).
- No aplica `403` nuevo: el catálogo no es de escritura por municipio.

## 7. Config / entorno
- Ninguna variable `.env` afectada.
- Sin cambios en `requirements.txt`.
- Sin secretos nuevos.

## 8. Servicios / procesos
- `sinagersat-api.service`: **NO reiniciado** (solo fila BD nueva). `systemctl status` sigue `active` con MainPID 28691 (3 workers), puerto 8000. La API lee el catálogo por SQL en vivo.

## 9. Replicación en el gemelo (pasos)
0. **Respaldo antes de tocar nada** (si no lo hiciste ya en BD/BE):
   ```bash
   cd /home/prosuco/SINAGERSAT/BaseData
   bash despliegue/scripts/generar_dump.sh   # → despliegue/dump/db_sinagersat_<TS>.sql
   ls -lh despliegue/dump/
   ```
1. **Código:** `git pull` rama `feature/todos-cambios-v292-registrados-gemelo-20261214` y/o copiar manualmente:
   - `database/migrations/v2.96.0_repositorio_tipo_documento_mapas.sql`
   - `despliegue/migraciones/v2.96.0_repositorio_tipo_documento_mapas.sql`
   - `cambios_replicacion/REPOSITORIO_tipo_documento_mapas_v296.md`
   - `cambios_replicacion/INSTRUCCIONES.md` (fila BF)
   Verificar espejo: `diff -q database/migrations/v2.96.0_repositorio_tipo_documento_mapas.sql despliegue/migraciones/v2.96.0_repositorio_tipo_documento_mapas.sql` (sin salida).
2. **Migrar (1x basta; 2x seguro):**
   ```bash
   set -a; . ./.env; set +a
   psql "$DATABASE_URL" -v ON_ERROR_STOP=1 -f database/migrations/v2.96.0_repositorio_tipo_documento_mapas.sql
   ```
   Salida esperada: `BEGIN / INSERT 0 1 / COMMENT / COMMIT / IDEMPOTENT OK v2.96.0 repositorio tipo_documento Mapas (codigo=mapas)`. El `id_tipo_documento` autogenerado en el gemelo puede NO ser 81 — **normal**, la API no depende del id numérico.
3. **Sin pip, sin .env, sin systemd, sin restart API.**
4. **Verificar (gemelo):** SQL + curl (ver §10).

## 10. Verificación

### SQL (gemelo)
```sql
SELECT id_tipo_documento, codigo, nombre, descripcion, orden,
       requiere_versionado, extensiones_permitidas, tamano_maximo_bytes, activo
FROM repositorio.tipo_documento WHERE codigo='mapas';
-- Espera: 1 fila con codigo='mapas', nombre='Mapas', descripcion='Mapas o planos georreferenciados en PDF',
--         orden=34, requiere_versionado=f, extensiones_permitidas='pdf', tamano_maximo_bytes=52428800, activo=t
SELECT count(*) FROM repositorio.tipo_documento WHERE codigo='mapas';  -- 1
```

### curl (gemelo, JWT admin)
```bash
# Catálogo debe incluir "Mapas" (la web lo toma para el dropdown)
curl -s -H "Authorization: Bearer $TOKEN" \
  "http://localhost:8000/api/v2/repositorio/tipos?include_inactive=false" \
  | jq '.data[] | select(.codigo=="mapas")'
# -> { id_tipo_documento: <autogen>, codigo:"mapas", nombre:"Mapas", ... }  HTTP 200

# Upload mapa DOC_PRECEDENTE/OTROS (usando el id real del gemelo)
ID_MAPAS=$(...  del GET anterior .id_tipo_documento ...)
curl -s -w "%{http_code}" -X POST "http://localhost:8000/api/v2/repositorio/documentos" \
  -H "Authorization: Bearer $TOKEN" \
  -F "file=@/tmp/mapa_test.pdf;type=application/pdf" \
  -F "id_tipo_documento=$ID_MAPAS" \
  -F "id_departamento=1" -F "id_provincia=101" -F "id_municipio=<id_mun>" \
  -F "origen=OTROS" -F "fecha_publicacion=$(date +%F)" \
  -F "nombre_documento=PRUEBA_MAPA_GEMELO"
# -> 201; data.tipo_codigo=="mapas", data.tipo_nombre=="Mapas"

# Limpieza prueba
curl -s -X DELETE "http://localhost:8000/api/v2/repositorio/documentos/<id>/hard" \
  -H "Authorization: Bearer $TOKEN"
```

### Resultados reales observados en **origen** (2026-12-17)
- Migración 2x → `IDEMPOTENT OK v2.96.0 repositorio tipo_documento Mapas (codigo=mapas)`.
- `SELECT ... WHERE codigo='mapas'` → `id=81, orden=34, pdf, 50MB, f, t, 1 fila`.
- `GET /tipos?include_inactive=false` → **200**, `total=33`, incluye `{id_tipo_documento:81, codigo:"mapas", nombre:"Mapas", descripcion:"Mapas o planos georreferenciados en PDF", orden:34, activo:true, requiere_versionado:false, extensiones_permitidas:"pdf", tamano_maximo_bytes:52428800}`.
- Prueba `POST /documentos` con `id_tipo_documento=81, origen=OTROS, file=PDF` → **201**, `id_documento=409`, `tipo_codigo="mapas"`, `tipo_nombre="Mapas"`, `codigo_documento="OTROS-010101-2026-00008"`. **Limpieza:** `DELETE /documentos/409/hard` → 200; verificado `SELECT count WHERE nombre_documento='TEST MAPA'` → 0; `/uploads/repositorio/municipal/10101/` vacío.
- Sin cambios en `sinagersat-api.service` (MainPID 28691, active, 3 workers, puerto 8000).

## 11. Notas / rollback
- **Compatibilidad:** 100 % aditivo. Ningún tipo existente cambió. Los endpoints de subida no cambian firma. El catálogo `/tipos` suma una entrada (total 32→33). No impacta OND ni descarga pública.
- **Uso web (frontend):** agregar “Mapas” al dropdown leyendo `GET /tipos` y usar su `id_tipo_documento` al subir un mapa (no hardcodear 81, usar lo retornado por el catálogo; **la API ya devuelve el id**).
- **Límite conocido:** la subida valida `id_tipo_documento` activo; si alguien hace soft-delete (`PUT /tipos/81 {activo:false}`) los mapas existentes quedan orfanados en UI (no borra archivos). Rollback preferido: desactivar vía `DELETE /tipos/81` (soft) si es temporal.
- **Pendiente:** commitear/pushear cuando se solicite (working tree, junto a BB/BC/BD/BE). No se regeneró dump post-cambio (no altera datos sensibles; regenerar con `bash despliegue/scripts/generar_dump.sh` cuando se empaquete para gemelo, junto a los otros).
- **Rollback preciso (si hiciera falta):**
  ```sql
  BEGIN;
  -- Solo si NO hay documentos colgando de este tipo:
  --   SELECT count(*) FROM repositorio.documentos WHERE id_tipo_documento = (SELECT id_tipo_documento FROM repositorio.tipo_documento WHERE codigo='mapas');
  DELETE FROM repositorio.tipo_documento WHERE codigo='mapas';
  COMMIT;
  ```
  Alternativa blanda: `UPDATE repositorio.tipo_documento SET activo=FALSE WHERE codigo='mapas';` (sigue en BD, pero `/tipos?include_inactive=false` deja de devolverlo).
