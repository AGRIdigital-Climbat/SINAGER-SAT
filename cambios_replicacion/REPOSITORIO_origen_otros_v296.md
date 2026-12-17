# REPOSITORIO — origen `OTROS` (otros documentos) — v2.95.0

> **Nota de numeración:** la serie de handoffs ya tenía un `v295` (BD, descarga pública de declaratorias). Este cambio usa **migración v2.95.0** y se registra como handoff `v296` para evitar colisión de nombre.

## 1. Contexto
- **Esquemas/módulos:** `repositorio` (tabla `repositorio.documentos`) + API `api/repositorio/*` (v2, prefijo `/api/v2/repositorio`).
- **Rama:** `feature/todos-cambios-v292-registrados-gemelo-20261214` (HEAD base `6ad1e72`). Cambios en working tree, **sin commit** al momento de este handoff.
- **Fecha:** 2026-12-17.
- **Relacionado (contexto, no modificado):** v2.65.0 (`database/migrations/v2.65.0_repositorio_origen_doc_precedente.sql`) definió `origen` EDAN|RIDA|DOC_PRECEDENTE y la 3ª vía de subida; v2.93/v2.94/v2.95(declaratorias) tocaron catálogo/OND/descarga pública (intactos).

## 2. Objetivo y decisiones
- Agregar una 4ª opción de origen **`OTROS`** (“otros documentos”) al repositorio, además de `EDAN`, `RIDA`, `DOC_PRECEDENTE`.
- **Decisiones (confirmadas con el usuario):**
  - (a) Código de origen: `OTROS`.
  - (b) Mismo comportamiento que `DOC_PRECEDENTE`: respaldo general **sin** `id_edan`/`id_evento_rida`, vinculado a geografía (`id_departamento/id_provincia/id_municipio`) y al usuario que sube (`id_usuario_subio`), visible en vista nacional por filtros, agrupado por `codigo_documento`. Regla dueño+72h para editar/eliminar aplica igual. **El cliente NO está obligado a cargar `codigo_documento`**: si falta, el sistema lo genera.
  - (c) Se sube por el **mismo** endpoint `POST /api/v2/repositorio/documentos` agregando el campo `origen=OTROS` (compatible; default preservado).
  - (d) Prefijo `codigo_documento` autogenerado para OTROS: **`OTROS-{codigo_ine}-{YYYY}-{sec:05d}`** (DOC_PRECEDENTE mantiene `RES-...`).
- **No se hace / no cambia:** no se renombra `DOC_PRECEDENTE`; no se tocan contratos EDAN/RIDA; no se cambia la secuencia `repositorio.codigo_documento_seq` (se reutiliza); la descarga pública nueva (`/api/v2/publico/repositorio/documentos/{id}/descargar`) sigue limitada a los 4 tipos de declaratoria — **OTROS NO es descarga pública**; no hay migración de datos (solo constraint/metadata).

## 3. Archivos
### NUEVOS
- `database/migrations/v2.95.0_repositorio_origen_otros.sql` — migración idempotente: amplía dominio de `origen` a OTROS y la regla de vínculos (OTROS = sin id_edan/id_evento_rida).
- `despliegue/migraciones/v2.95.0_repositorio_origen_otros.sql` — copia espejo **idéntica** (verificado `diff -q`).
- `cambios_replicacion/REPOSITORIO_origen_otros_v295.md` — este handoff.

### MODIFICADOS
- `api/repositorio/service.py`:
  - cabecera origen actualizada a `EDAN/RIDA/DOC_PRECEDENTE/OTROS` (comentario + `_ORIGEN_SQL` doc).
  - `resolver_destino_documento(...)`: docstring menciona DOC_PRECEDENTE/OTROS (lógica sin cambio; EDAN/RIDA igual).
  - `generar_codigo_documento(db, id_municipio, origen='DOC_PRECEDENTE')` → nuevo parámetro `origen`; prefijo `OTROS` si `origen=='OTROS'` else `RES`; formato `OTROS-{codigo_ine}-{YYYY}-{sec:05d}` / `RES-{codigo_ine}-{YYYY}-{sec:05d}` (reusa `repositorio.codigo_documento_seq`).
  - `upload_documento(...)`: docstring origen incluye OTROS (firma/función sin cambio).
  - `list_documentos_filtrados(...)` / `list_documentos_by_codigo(...)`: docstrings incluyen OTROS.
  - `_GRUPO_KEY_SQL`: agrupa por `codigo_documento` cuando origen IN (`DOC_PRECEDENTE`,`OTROS`) (antes solo DOC_PRECEDENTE).
  - `list_documentos_grupos(...)`: docstring + `codigo_documento` del grupo usa `IN ('DOC_PRECEDENTE','OTROS')`.
  - `repositorio_todo(...)`: docstring incluye OTROS; itera secciones `("EDAN","RIDA","DOC_PRECEDENTE","OTROS")` (4ª sección).
- `api/repositorio/router.py`:
  - `POST /api/v2/repositorio/documentos` (`subir_documento_municipal`): nuevo form `origen: Literal['DOC_PRECEDENTE','OTROS']='DOC_PRECEDENTE'` (default preserva compat); `codigo_documento` opcional (autogenera con prefijo según origen); `destino['origen']=origen`; summary/description actualizados.
  - Filtros `origen` ampliados a `Literal["EDAN","RIDA","DOC_PRECEDENTE","OTROS"]` en `GET /documentos` (listado/modo agrupado), `GET /documentos/todo`, `GET /documentos/filtrar`, `GET /documentos/buscar`; descripciones de `codigo_grupo`/texto mencionan OTROS.
  - `_validar_permiso_doc_precedente(doc,_user)`: aplica a `DOC_PRECEDENTE` **y** `OTROS` (dueño + 72h); `DIAS_MAX_DOC_RESPALDO=3`; mensajes incluyen el origen real. (Nombre de función conservado por compatibilidad interna.)
  - Descripciones PUT/DELETE/DELETE-hard actualizadas a “DOC_PRECEDENTE/OTROS”.
- `api/repositorio/schemas.py`: descripciones de `codigo_documento`, `origen`, `tipo`, `clave`/`codigo_grupo` actualizadas para incluir `OTROS` (`EDAN | RIDA | DOC_PRECEDENTE | OTROS`).
- `cambios_replicacion/INSTRUCCIONES.md`: fila índice + nota de este cambio.

### FUERA DEL REPO
- Reinicio de servicio (no es archivo en repo): `sudo systemctl restart sinagersat-api.service`. Ningún cambio en `/etc/systemd/system/sinagersat-api.service` ni en `.env`.

## 4. Migraciones
- **Archivo (nombre exacto):** `database/migrations/v2.95.0_repositorio_origen_otros.sql`
- **Espejo:** `despliegue/migraciones/v2.95.0_repositorio_origen_otros.sql` — **idéntico** (`diff -q` sin salida).
- **Idempotencia:** `DROP CONSTRAINT IF EXISTS` + `ADD CONSTRAINT` con nombres fijos, dentro de `BEGIN..COMMIT`. Reaplicable (2ª pasada sin error). No hace DDL condicional por catálogo más allá de los DROP IF EXISTS (los nombres de constraint son fijos).
- **Prueba:** aplicada 2 veces en origen sobre `db_sinagersat` → ambas `IDEMPOTENT OK v2.95.0 repositorio origen OTROS`.
- **Aplicación (gemelo):**
  ```bash
  cd /home/prosuco/SINAGERSAT/BaseData
  set -a; source .env; set +a
  psql "$DATABASE_URL" -v ON_ERROR_STOP=1 -f database/migrations/v2.95.0_repositorio_origen_otros.sql
  # (idempotente; puede re-ejecutarse)
  ```
- **Orden:** después de v2.65.0 (que creó `chk_documentos_origen`/`chk_documentos_origen_vinculos` y la columna `origen`). Compatible con v2.93/v2.94 previas. No depende de v2.90+.

## 5. BD — objetos creados/alterados (nombres exactos)
### `repositorio.documentos` (ALTER, sin columnas nuevas)
- **Constraint `chk_documentos_origen`** (recreado): `CHECK (origen IN ('EDAN','RIDA','DOC_PRECEDENTE','OTROS'))`.
- **Constraint `chk_documentos_origen_vinculos`** (recreado):
  - `origen='RIDA' AND id_evento_rida IS NOT NULL`
  - `OR origen='EDAN' AND id_evento_rida IS NULL` (id_edan puede ser NULL por legado)
  - `OR origen='DOC_PRECEDENTE' AND id_evento_rida IS NULL AND id_edan IS NULL`
  - `OR origen='OTROS' AND id_evento_rida IS NULL AND id_edan IS NULL`
- **Comentarios actualizados:**
  - `repositorio.documentos.origen`: "Origen del documento (asignado por la API según la ruta de subida): EDAN, RIDA, DOC_PRECEDENTE (respaldo municipal) u OTROS (otros documentos). DOC_PRECEDENTE y OTROS no llevan id_edan/id_evento_rida y se vinculan a geografía y usuario que sube."
  - `repositorio.documentos.codigo_documento`: aclara que aplica a DOC_PRECEDENTE y OTROS; autogenerado `RES-...` (DOC_PRECEDENTE) / `OTROS-...` (OTROS).
  - tabla `repositorio.documentos`: incluye OTROS en la enumeración.
- **Sin cambio:** columnas, índices, secuencia `repositorio.codigo_documento_seq` (reutilizada), FKs, resto de constraints.

## 6. APIs y esquemas

### Endpoints tocados (todos bajo `/api/v2/repositorio`, tag según router: `Repositorio - Documentos` / `Repositorio - Documentos (consultas)`; auth JWT `get_current_user` donde ya aplicaba)
| Método | Ruta | Auth | Cambio |
|---|---|---|---|
| POST | `/api/v2/repositorio/documentos` | JWT | Acepta `origen` form (`DOC_PRECEDENTE`\|`OTROS`, default `DOC_PRECEDENTE`). `codigo_documento` se autogenera si falta con prefijo según origen. |
| GET | `/api/v2/repositorio/documentos` | JWT | filtro `origen` acepta `OTROS` (lista/agrupado). |
| GET | `/api/v2/repositorio/documentos/todo` | JWT | incluye sección `OTROS`; filtro `origen` acepta `OTROS`. |
| GET | `/api/v2/repositorio/documentos/filtrar` | JWT | filtro `origen` acepta `OTROS`. |
| GET | `/api/v2/repositorio/documentos/buscar` | JWT | filtro `origen` acepta `OTROS`. |
| PUT | `/api/v2/repositorio/documentos/{id_documento}` | JWT | regla dueño+72h ahora aplica también a `OTROS`. |
| DELETE | `/api/v2/repositorio/documentos/{id_documento}` | JWT | idem. |
| DELETE | `/api/v2/repositorio/documentos/{id_documento}/hard` | JWT | idem. |

### Detalle clave — `POST /api/v2/repositorio/documentos` (multipart/form-data)
Campos (además de los existentes): 
- `origen` (form, opcional, default `DOC_PRECEDENTE`): `DOC_PRECEDENTE` | `OTROS`. **Compatibilidad:** omitirlo = `DOC_PRECEDENTE` (comportamiento anterior).
- `codigo_documento` (form, opcional, máx 64): si falta, se autogenera `RES-{codigo_ine}-{YYYY}-{sec:05d}` (DOC_PRECEDENTE) u `OTROS-{codigo_ine}-{YYYY}-{sec:05d}` (OTROS). Si se envía, se normaliza a MAYÚSCULAS y se usa tal cual (agrupa expediente; no único).
- resto sin cambio: `file` (PDF), `id_tipo_documento`, `id_departamento`, `id_provincia`, `id_municipio`, `fecha_publicacion` (YYYY-MM-DD, preferido) / `fecha_documento` (legacy), `nombre_documento`, `observaciones`.

Respuesta 201 (envelope `SuccessResponse`): `data` incluye `origen` (`OTROS`/`DOC_PRECEDENTE`), `codigo_documento` (autogenerado o el enviado), `fecha_publicacion`, `fecha_subida`, `id_usuario_subio`, etc. (sin cambios de forma; solo nuevos valores posibles de `origen`).

**Ejemplo real (origen OTROS, código autogenerado) — observado 2026-12-17:**
```json
{"success":true,"message":"Documento subido correctamente","data":{
  "id_documento":406,"origen":"OTROS","codigo_documento":"OTROS-010101-2026-00006",
  "id_edan":null,"id_evento_rida":null,"id_municipio":10101,"id_departamento":1,"id_provincia":101,
  "id_tipo_documento":1,"nombre_documento":"TEST OTROS AUTO","nombre_original":"test_doc.pdf",
  "fecha_publicacion":"2026-12-17","fecha_documento":"2026-12-17","fecha_subida":"2026-12-17T16:07:07.446215",
  "id_usuario_subio":2,"activo":true, "...":"(resto campos documento iguales a antes)"}}
```
(Documento de prueba creado y luego eliminado; ver Verificación.)

**Ejemplo real (sin `origen`, default) — observado 2026-12-17:** `origen="DOC_PRECEDENTE"`, `codigo_documento="RES-010101-2026-00007"` (regresión OK).

### GET listados
- `origen` query acepta ahora `OTROS`. `GET /documentos/todo` devuelve `data` con claves `EDAN`, `RIDA`, `DOC_PRECEDENTE`, `OTROS` (cada una `{total_grupos,total_documentos,documentos_listados,truncateda,grupos:[...]}`; grupo con `tipo/clave/codigo_documento/total_documentos/documentos` como antes). **Ejemplo real (filtrado `origen=OTROS`)**: `keys=['EDAN','RIDA','DOC_PRECEDENTE','OTROS']`, sección OTROS `total_grupos=1,total_documentos=1`, grupo `clave='OTROS-010101-2026-00006' tipo='OTROS'`.
- `GET /documentos?origen=OTROS&cantidad=5` → 200, `total` coherente, items con `origen='OTROS'` y `codigo_documento` `OTROS-...`.

### Errores / validaciones relevantes
- `400/422` existentes de subida (tipo/geo/PDF/fecha inválida) sin cambio.
- Constraint BD (no expuesto como 400 amable, sino error de integridad si se insertara directo): `chk_documentos_origen_vinculos` rechaza `OTROS` con `id_edan` o `id_evento_rida` no nulos (observado en origen como SQLSTATE `23514`, mensaje `new row for relation "documentos" violates check constraint "chk_documentos_origen_vinculos"`). Por la API normal no ocurre porque la 3ª vía fuerza `id_edan/id_evento_rida=None`.
- `403` (dueño/72h) ahora aplica a DOC_PRECEDENTE y OTROS: `"Solo el usuario que subió el documento puede editarlo o eliminarlo"` / `"No se puede editar ni eliminar: han pasado más de 3 días desde la subida"` (textos existentes, conservados). No aplica a EDAN/RIDA.

### Contratos que NO cambian
- EDAN (`/edan/{id}/documentos`, `/rida/...`) intactos. Subida DOC_PRECEDENTE sin `origen` idéntica a antes (default + prefijo `RES-`).
- Respuestas de documentos conservan la misma forma; solo se amplía el dominio de `origen` y aparece la sección `OTROS` en `/todo`.
- Descarga pública declaratorias (`/api/v2/publico/repositorio/documentos/{id}/descargar`) sin cambio (solo 4 tipos declaratoria).

## 7. Config / entorno
- Ninguna variable `.env` nueva. Sin cambios en `requirements.txt`.
- Secretos: no se registran; el token usado en pruebas se generó localmente y no se persiste.

## 8. Servicios / procesos
- **`sinagersat-api.service`** (systemd): reiniciado para cargar el código Python. Estado post-reinicio (observado): `active`, `MainPID 28691` (luego workers 28693/28694/28695), `uvicorn api.main:app --host 0.0.0.0 --port 8000 --workers 3`, `User=prosuco`.
- No se tocaron `sinagersat-embeddings.service` ni `motoria-embeddings.service` ni nginx.

## 9. Replicación en el gemelo (pasos)
0. **Respaldo antes de tocar nada:**
   ```bash
   cd /home/prosuco/SINAGERSAT/BaseData
   bash despliegue/scripts/generar_dump.sh
   ls -lh despliegue/dump/
   ```
1. **Código:** llevar los archivos de la sección 3 (migración + espejo + `api/repositorio/{service,router,schemas}.py`). (`git pull` de la rama cuando se commitee/pushee; a la fecha del handoff está sin commit.)
2. **Migración (idempotente, 1 vez suficiente; 2ª segura):**
   ```bash
   set -a; source .env; set +a
   psql "$DATABASE_URL" -v ON_ERROR_STOP=1 -f database/migrations/v2.95.0_repositorio_origen_otros.sql
   ```
   Salida esperada: `IDEMPOTENT OK v2.95.0 repositorio origen OTROS`.
3. **Reiniciar API:**
   ```bash
   sudo systemctl restart sinagersat-api.service
   systemctl is-active sinagersat-api.service   # active
   ```
4. (Sin cambios de .env, sin pip, sin systemd unit, sin precarga.)

## 10. Verificación

### SQL
```sql
-- constraints
SELECT conname, pg_get_constraintdef(c.oid)
FROM pg_constraint c JOIN pg_class t ON t.oid=c.conrelid JOIN pg_namespace n ON n.oid=t.relnamespace
WHERE n.nspname='repositorio' AND t.relname='documentos'
  AND conname IN ('chk_documentos_origen','chk_documentos_origen_vinculos');
-- espera: origen permite OTROS; vinculos permite OTROS con id_evento_rida NULL e id_edan NULL
```

### curl (con JWT admin)
```bash
# OTROS auto-código
curl -s -w "\n%{http_code}" -X POST "http://localhost:8000/api/v2/repositorio/documentos" \
  -H "Authorization: Bearer $TOKEN" \
  -F "file=@/tmp/test.pdf;type=application/pdf" -F id_tipo_documento=1 \
  -F id_departamento=1 -F id_provincia=101 -F id_municipio=10101 \
  -F origen=OTROS -F fecha_publicacion=2026-12-17 -F nombre_documento=PRUEBA_OTROS
# -> 201, data.origen=="OTROS", data.codigo_documento ~ ^OTROS-010101-2026-\d{5}$

# default (sin origen) = DOC_PRECEDENTE (regresión)
# (mismo POST sin -F origen=...) -> 201, origen=="DOC_PRECEDENTE", codigo_documento ~ ^RES-010101-...

# listado/todo
curl -s -H "Authorization: Bearer $TOKEN" "http://localhost:8000/api/v2/repositorio/documentos?origen=OTROS&cantidad=5"  # 200, solo OTROS
curl -s -H "Authorization: Bearer $TOKEN" "http://localhost:8000/api/v2/repositorio/documentos/todo?origen=OTROS&limite_documentos=10" # 200, keys incluyen OTROS
```

### Resultados reales observados (origen, 2026-12-17)
- Migración 2x: `IDEMPOTENT OK v2.95.0 repositorio origen OTROS`.
- Constraints (pg_get_constraintdef): `chk_documentos_origen` admite `EDAN,RIDA,DOC_PRECEDENTE,OTROS`; `chk_documentos_origen_vinculos` admite `OTROS` solo con `id_evento_rida IS NULL AND id_edan IS NULL`.
- `POST .../documentos` con `origen=OTROS` (sin codigo): **201**, `id_documento=406`, `origen="OTROS"`, `codigo_documento="OTROS-010101-2026-00006"`, `fecha_publicacion="2026-12-17"`.
- `POST .../documentos` sin `origen`: **201**, `id_documento=407`, `origen="DOC_PRECEDENTE"`, `codigo_documento="RES-010101-2026-00007"` (regresión OK).
- `GET .../documentos?origen=OTROS&cantidad=5`: **200**, `total=1`, item OTROS.
- `GET .../documentos/todo?origen=OTROS&limite_documentos=10`: **200**, `keys=['EDAN','RIDA','DOC_PRECEDENTE','OTROS']`, OTROS `total_grupos=1 total_documentos=1`, grupo `OTROS-010101-2026-00006`.
- INSERT SQL directo de OTROS con `id_evento_rida` NOT NULL: rechazado, **SQLSTATE 23514** `chk_documentos_origen_vinculos` (esperado).
- Regresión: compilación `py_compile` OK (`api/repositorio/service.py router.py schemas.py`). No se tocaron rutas EDAN/RIDA.
- **Limpieza de pruebas:** los 2 documentos de prueba (406 OTROS, 407 DOC_PRECEDENTE) fueron **eliminados de BD** y sus PDFs borrados de disco (`/uploads/repositorio/municipal/10101/doc_010101_2_975380274254.pdf`, `...975380383416.pdf`); `/tmp/opencode/test_doc.pdf` borrado. No quedan residuos de prueba.
- API: `sinagersat-api.service` **active**, `MainPID 28691`, 3 workers.

## 11. Notas / rollback
- **Compatibilidad:** aditivo. Clientes viejos que POSTean sin `origen` siguen creando `DOC_PRECEDENTE` con prefijo `RES-`. `/documentos/todo` gana la clave `OTROS` (aditivo).
- **Límite conocido:** `GET /api/v2/repositorio/municipios/{id}/documentos` (router v1/municipio) no recibe `origen` form porque sube por la 3ª vía genérica (`POST /documentos`); usar `POST /documentos` con `origen=OTROS`. (Consistente con cómo se sube DOC_PRECEDENTE hoy.)
- **Rollback (si hiciera falta):** (1) revertir código; (2) solo si NO existen filas `origen='OTROS'`: `ALTER TABLE repositorio.documentos DROP CONSTRAINT IF EXISTS chk_documentos_origen_vinculos; ALTER TABLE repositorio.documentos DROP CONSTRAINT IF EXISTS chk_documentos_origen;` y recrear las constraints de v2.65.0 (sin OTROS). Si ya hay filas OTROS, migrarlas/reasignarlas antes de apretar el constraint. (3) reiniciar API.
- **Pendiente:** commitear/pushear cuando se solicite. No se regeneró dump en este cambio (sin cambio de datos persistentes; solo DDL de constraint) — regenerar con `bash despliegue/scripts/generar_dump.sh` si se desea paquete completo.
