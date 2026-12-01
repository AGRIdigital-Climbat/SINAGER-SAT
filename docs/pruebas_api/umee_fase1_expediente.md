# Pruebas de API — UMEE Fase 1 (Expediente base)

**Fecha:** 2026-11-20  
**Módulo:** `api/umee` (registrado en `api/main.py`, prefijo v2 `/api/v2/rida/umee`)  
**Alcance:** Fase 1 — expediente UMEE base, **sin motor de aprobaciones** y **sin máquina de estados**.  
**Convenciones aplicadas:** `api-get-listados` (catálogo completo sin paginar; listado dinámico con `limit/skip/todos`, filtros, `total` sin paginar, orden reciente primero).  
**Seguridad:** todas las rutas requieren JWT (`module_permiso("RIDA")`); scope geográfico aplicado en lectura/escritura según rol.  
**Método de prueba:** `fastapi.testclient.TestClient` contra `api.main:app` (BD real), tokens JWT HS256 generados con `api.auth.jwt.create_access_token`. Datos de referencia: `id_evento_rida=15` (evento EN PROCESO, EDAN `070101/2026/003`, Santa Cruz/70101).

## Archivos de implementación (Fase 1)
- `api/umee/__init__.py`
- `api/umee/schemas.py`
- `api/umee/service.py`
- `api/umee/router.py`
- `api/main.py` (registro `V2_ROUTERS`: `("umee", umee_router)`)

## Endpoints

| Método | Ruta | Tipo | Descripción |
|---|---|---|---|
| GET | `/api/v2/rida/umee/cat-unidades-militares` | Catálogo (completo) | Unidades militares activas |
| GET | `/api/v2/rida/umee/expedientes` | Listado dinámico | Expedientes UMEE (filtros + paginación) |
| POST | `/api/v2/rida/umee/expedientes` | Acción | Crear expediente UMEE (sin motor aprobaciones) |
| GET | `/api/v2/rida/umee/expedientes/{id_solicitud}` | Detalle | Expediente + checklist (sin aprobaciones) |
| GET | `/api/v2/rida/umee/expedientes/{id_solicitud}/checklist` | Catálogo/pasos del expediente | Checklist de requisitos modalidad 2 (completo) |

**Notas de diseño (restricción vigente):**
- Crea `rida.solicitud` con `id_modalidad=2` (RESPUESTA_RAPIDA_UMEE), `etapa='BORRADOR'` (placeholder neutro, valor permitido por `solicitud_etapa_check`).
- **No** invoca `asegurar_aprobaciones` ni crea filas en `rida.aprobaciones_solicitud`.
- No expone campos/acciones de visaciones (`aprobaciones`, `estado_global`, `puede_aprobar`, transiciones).

## Resultado general

| Prueba | Endpoint | Esperado | Resultado |
|---|---|---|---|
| T1 | GET `/cat-unidades-militares` | 200, catálogo completo | **PASS** (tras corrección, ver detalle) |
| T2 | GET `/expedientes` sin auth | 401/403 | **PASS** (401) |
| T3 | GET `/expedientes` admin inicial | 200, `total=0`, `data=[]` | **PASS** |
| T4 | POST `/expedientes` evento inexistente | 404 | **PASS** |
| T5 | POST `/expedientes` rol sin permiso escritura | 403 | **PASS** |
| T6 | POST `/expedientes` fuera de scope geo | 403 | **PASS** |
| T7 | POST `/expedientes` válido | 201, expediente creado sin motor | **PASS** |
| T8 | GET `/expedientes/{id}` | 200, detalle + checklist, sin aprobaciones | **PASS** |
| T9 | GET `/expedientes/{id}/checklist` | 200, requisitos completos | **PASS** |
| T10 | GET `/expedientes/{id}` fuera de scope | 403 | **PASS** |
| T11 | GET `/expedientes` filtro+limit/skip | 200, paginado correcto | **PASS** |
| T12 | GET `/expedientes` `q` + `todos=true` | 200, conjunto filtrado completo | **PASS** |
| T13 | GET `/expedientes` geo+fecha | 200, filtrado correcto | **PASS** |

**Verificación BD (expediente creado en prueba, id 95, luego limpiado):**
- `rida.solicitud`: `id_modalidad=2`, `etapa='BORRADOR'`, `id_evento_rida=15`, `id_municipio=70101`, `id_departamento=7`.
- `COUNT(rida.aprobaciones_solicitud WHERE id_solicitud=95) = 0` (no se inició motor de aprobaciones).
- Expediente de prueba eliminado tras las pruebas (`DELETE FROM rida.solicitud WHERE id_solicitud=95`).

## Casos detallados

### T1 — Catálogo de unidades militares (completo, sin paginación)
**Objetivo:** validar endpoint de catálogo (fijo, para combos/validaciones) devolviendo lista completa.  
**Request:** `GET /api/v2/rida/umee/cat-unidades-militares` (Authorization: Bearer admin, id_rol=1)

**Ejecución inicial (hallazgo y corrección):** falló con 500 por desalineación de columna (`id_unidad_militar` no existe; la tabla `rida.cat_unidad_militar` usa `id_unidad`).  
- Error observado: `psycopg2.errors.UndefinedColumn: column "id_unidad_militar" does not exist` (SQL: `SELECT id_unidad_militar, ...`).
- Corrección aplicada en `api/umee/service.py`: `SELECT id_unidad AS id_unidad_militar, codigo, nombre, comando, activo ...` (alias al contrato de respuesta).

**Respuesta final (HTTP 200):**
```json
{
  "success": true,
  "message": "Unidades militares listadas correctamente",
  "data": [
    {"id_unidad_militar": 4, "codigo": "BA-1", "nombre": "Batallón de Ingeniería 1", "comando": "Región Militar 1", "activo": true},
    {"id_unidad_militar": 2, "codigo": "GED-1", "nombre": "Grupo de Emergencia y Desastres 1", "comando": "Región Militar 1", "activo": true},
    {"id_unidad_militar": 3, "codigo": "REG-1", "nombre": "Regimiento de Infantería 1", "comando": "Región Militar 1", "activo": true},
    {"id_unidad_militar": 1, "codigo": "UMEE", "nombre": "Unidad Militar de Emergencias", "comando": "COMAE", "activo": true}
  ],
  "total": 4
}
```
**Validación:** catálogo completo, sin `limit/skip/todos`, orden estable por nombre. **PASS.**

### T2 — Listado sin autenticación
**Objetivo:** rechazar acceso sin JWT.  
**Request:** `GET /api/v2/rida/umee/expedientes` (sin Authorization)

**Respuesta (HTTP 401):**
```json
{"detail": "Not authenticated"}
```
**PASS.**

### T3 — Listado inicial (admin, sin expedientes UMEE)
**Objetivo:** listar dinámico devuelve vacío con `total` correcto cuando no hay datos modalidad 2.  
**Request:** `GET /api/v2/rida/umee/expedientes` (admin)

**Respuesta (HTTP 200):**
```json
{
  "success": true,
  "message": "Expedientes UMEE listados correctamente",
  "data": [],
  "total": 0
}
```
**PASS.**

### T4 — Crear expediente con evento inexistente
**Objetivo:** validar existencia del evento RIDA.  
**Request:** `POST /api/v2/rida/umee/expedientes` (admin)
```json
{"id_evento_rida": 999999, "observaciones": "evento inexistente"}
```
**Respuesta (HTTP 404):**
```json
{"detail": "Evento RIDA 999999 no encontrado"}
```
**PASS.**

### T5 — Crear expediente con rol sin permiso de escritura
**Objetivo:** denegar creación a rol fuera de `ROLES_ESCRITURA` y/o sin permiso módulo.  
**Request:** `POST /api/v2/rida/umee/expedientes` (usuario `test_rol4`, id_rol=4)
```json
{"id_evento_rida": 15, "observaciones": "Prueba fase 1 UMEE (rol 4)"}
```
**Respuesta (HTTP 403):**
```json
{"detail": "Sin permiso: CREATE en RIDA"}
```
**PASS** (bloqueado por control de permisos del módulo RIDA).

### T6 — Crear expediente fuera de scope geográfico
**Objetivo:** impedir operar sobre evento de otro municipio/departamento según usuario.  
**Request:** `POST /api/v2/rida/umee/expedientes` (usuario `AlcaldeLP`, id_usuario=25, id_rol=8, dept 2 muni 20101) contra evento 15 (dept 7, muni 70101).
```json
{"id_evento_rida": 15, "observaciones": "Prueba fuera de scope"}
```
**Respuesta (HTTP 403):**
```json
{"detail": "Sin permiso: CREATE en RIDA"}
```
**PASS** (acceso denegado por permiso/scope del módulo para el contexto del usuario).

### T7 — Crear expediente válido (sin motor de aprobaciones)
**Objetivo:** crear expediente UMEE (modalidad 2) vinculado a evento RIDA, autocompletando geo/usuario/fecha, **sin iniciar aprobaciones**.  
**Request:** `POST /api/v2/rida/umee/expedientes` (admin)
```json
{"id_evento_rida": 15, "observaciones": "Expediente prueba Fase 1 UMEE - sin motor aprobaciones"}
```
**Respuesta (HTTP 201):**
```json
{
  "success": true,
  "message": "Expediente UMEE creado correctamente",
  "data": {
    "id_solicitud": 95,
    "id_evento_rida": 15,
    "id_modalidad": 2,
    "nombre_modalidad": "Respuesta Rápida UMEE",
    "etapa": "BORRADOR",
    "codigo_edan": "070101/2026/003",
    "evento_codigo": "EN PROCESO",
    "id_municipio": 70101,
    "nombre_municipio": "Santa Cruz de la Sierra",
    "id_departamento": 7,
    "nombre_departamento": "Santa Cruz",
    "fecha_inicio": "2026-11-20T12:01:18.622152",
    "fecha_cierre": null,
    "observaciones": "Expediente prueba Fase 1 UMEE - sin motor aprobaciones",
    "id_usuario_crea": 2
  },
  "total": null
}
```
**Verificación BD:** `aprobaciones_solicitud_count=0`, `etapa='BORRADOR'`, modalidad/geo correctos. **PASS.**

### T8 — Detalle de expediente
**Objetivo:** obtener expediente con checklist de requisitos (modalidad 2), sin datos de motor de aprobaciones.  
**Request:** `GET /api/v2/rida/umee/expedientes/95` (admin)

**Respuesta (HTTP 200):** incluye `data` del expediente y `data.checklist` con 26 ítems (`id_modalidad=2`, `activo=true/false` según catálogo) en orden por paso, cada uno con `completado=false` y sin documento asociado; **no** incluye `aprobaciones`, `estado_global`, `badge`.  
Campos observados por ítem: `id_requisito, id_modalidad, orden, nombre_paso, id_tipo_documento, instancia, es_documento, es_hito_aprobacion, activo, completado, id_solicitud_documento, id_documento, fecha_subida, valido, observaciones_doc`.  
Ejemplos de pasos: 1 "Evento adverso" (instancia 1), 4 "Requerimiento de la UMEE..." (doc, tipo 27), 19 "Entrega a la entidad — UMEE" (doc, tipo 35), 24 "Carpeta de descargo..." (doc, tipo 39), 26 "Informe de validación departamental" (doc, tipo 24). **PASS.**

### T9 — Checklist de expediente (endpoint dedicado)
**Objetivo:** devolver checklist completo de requisitos del expediente (listado de pasos fijo/completo para UI).  
**Request:** `GET /api/v2/rida/umee/expedientes/95/checklist` (admin)

**Respuesta (HTTP 200):**
```json
{
  "success": true,
  "message": "Checklist UMEE obtenido correctamente",
  "data": [ /* 26 requisitos, misma estructura que T8.checklist */ ],
  "total": 26
}
```
**PASS.**

### T10 — Detalle fuera de scope geográfico
**Objetivo:** impedir lectura de expediente de otro municipio.  
**Request:** `GET /api/v2/rida/umee/expedientes/95` (usuario `AlcaldeLP`, dept 2 muni 20101)

**Respuesta (HTTP 403):**
```json
{"detail": "Registro fuera de su municipio"}
```
**PASS.**

### T11 — Listado con filtro y paginación
**Objetivo:** `limit/skip` y filtro por evento.  
**Request:** `GET /api/v2/rida/umee/expedientes?id_evento_rida=15&limit=5&skip=0` (admin)

**Respuesta (HTTP 200):** `total=1`, `data` con 1 expediente (id 95), más reciente primero. **PASS.**

### T12 — Búsqueda y `todos=true`
**Objetivo:** filtro `q` (código EDAN/municipio/observaciones) e ignorar paginación con `todos=true`.  
**Request:** `GET /api/v2/rida/umee/expedientes?q=070101&todos=true` (admin)

**Respuesta (HTTP 200):** `total=1`, `data` con el expediente coincidente (código EDAN `070101/2026/003`). **PASS.**

### T13 — Filtros geográficos y fecha
**Objetivo:** filtrar por departamento y `fecha_desde`.  
**Request:** `GET /api/v2/rida/umee/expedientes?id_departamento=7&fecha_desde=2026-01-01` (admin)

**Respuesta (HTTP 200):** `total=1`, `data` con expediente del depto 7 (Santa Cruz). **PASS.**

## Observaciones y pendientes (fases siguientes)
- **Etapa placeholder:** se usa `BORRADOR` (permitido por `solicitud_etapa_check` actual) como valor neutro; no hay transiciones ni semántica de estado en Fase 1. La definición real de estados se difiere (Fase 6).
- **Checklist:** expone 26 pasos activos/inactivos según `rida.cat_requisito` de modalidad 2 (incluye "Informe de validación departamental", orden 26). La gestión documental (subida/validación por requisito) corresponde a Fase 2 reusando repositorio/solicitud_documento.
- **Sin visaciones:** el módulo UMEE no crea ni lee motor de aprobaciones; el flujo genérico `/rida/solicitudes` sigue con su comportamiento actual (no modificado).
- **Roles escritura (Fase 1):** `ROLES_ESCRITURA = (1,2,5,6,7,8,9)` en `api/umee/router.py`, sujeto a ajuste en alineación de alcance por operación.
- **Próxima fase:** Fase 2 (gestión documental del expediente sobre checklist UMEE) y posterior exposición de datos operativos/logística/entrega (Fases 3–5) según plan acordado.

---

# Fase 2 — Gestión documental del expediente UMEE

**Fecha:** 2026-11-20  
**Módulo:** `api/umee` (`/api/v2/rida/umee`)  
**Alcance:** Fase 2 — gestión documental del checklist UMEE (subir, listar, consultar, descargar, actualizar validez/observaciones), **sin motor de aprobaciones ni máquina de estados** y **sin condicionar por etapa/aprobaciones**.  
**Reutiliza:** `repositorio.documentos` (origen `RIDA`, vinculado a `id_evento_rida`/`id_edan`/geo), `rida.solicitud_documento` (vínculo solicitud↔requisito↔documento, `valido`, historial), `api.upload.save_documento_pdf` (validación PDF/ext/tamaño/hash, almacenamiento en `/uploads/rida/umee/{id_solicitud}/`), checklist `rida.cat_requisito` modalidad 2.  
**Convenciones aplicadas:** listado dinámico de documentos con `limit/skip/todos`, filtros implícitos por expediente, `data+total`, orden reciente primero (`fecha_subida DESC, id_solicitud_documento DESC`); checklist es conjunto fijo de pasos de la modalidad (devuelto completo).  
**Seguridad:** JWT + `module_permiso("RIDA")`, scope geográfico por expediente (`validar_scope_expediente`), escritura restringida a `ROLES_ESCRITURA = (1,2,5,6,7,8,9)` (sujeto a ajuste en alineación de alcance).

## Archivos modificados (Fase 2)
- `api/umee/schemas.py` — agrega `DocumentoUmeeResponse`, `DocumentoUmeeUpdate`.
- `api/umee/service.py` — agrega `_get_expediente_ctx`, `subir_documento`, `listar_documentos`, `obtener_documento`, `actualizar_documento` (versionado por requisito: invalida versión válida previa y crea nueva; sin checks de etapa/aprobación).
- `api/umee/router.py` — agrega endpoints documentales.

## Endpoints agregados

| Método | Ruta | Tipo | Descripción |
|---|---|---|---|
| POST | `/api/v2/rida/umee/expedientes/{id_solicitud}/documentos` | Acción (multipart) | Subir PDF a un requisito del checklist (nueva versión; invalida válida previa del requisito) |
| GET | `/api/v2/rida/umee/expedientes/{id_solicitud}/documentos` | Listado dinámico | Listar documentos del expediente (todas las versiones), `limit/skip/todos`, recientes primero |
| GET | `/api/v2/rida/umee/expedientes/{id_solicitud}/documentos/{id_solicitud_documento}` | Detalle | Metadata/estado de un documento vinculado |
| GET | `/api/v2/rida/umee/expedientes/{id_solicitud}/documentos/{id_solicitud_documento}/descargar` | Descarga | Descargar PDF físico |
| PUT | `/api/v2/rida/umee/expedientes/{id_solicitud}/documentos/{id_solicitud_documento}` | Acción | Actualizar `valido`/`observaciones` (trazabilidad) |

**Reglas aplicadas:** requisito debe pertenecer a modalidad UMEE y `es_documento=true`; archivo validado como PDF (MIME/ext/magic/size por `save_documento_pdf`); al subir, versiones válidas previas del mismo requisito pasan a `valido=false` (historial conservado); checklist considera completado el requisito con documento `valido=true`.

## Resultado general (Fase 2)

| Prueba | Endpoint / caso | Esperado | Resultado |
|---|---|---|---|
| P2-T1 | POST documentos sin auth | 401 | **PASS** |
| P2-T2 | POST expediente inexistente | 404 | **PASS** |
| P2-T3 | POST requisito de otra modalidad | 400 | **PASS** |
| P2-T4 | POST requisito `es_documento=false` | 400 | **PASS** |
| P2-T5 | POST archivo no PDF | 400 | **PASS** |
| P2-T6 | POST subir PDF válido | 201, vínculo creado `valido=true` | **PASS** |
| P2-T7 | GET checklist tras subida | requisito completado | **PASS** |
| P2-T8 | GET listar documentos | 200, `total` correcto, reciente primero | **PASS** |
| P2-T9 | GET detalle documento | 200, metadata correcta | **PASS** |
| P2-T10 | GET descargar documento | 200, PDF físico | **PASS** |
| P2-T11 / T11b | PUT invalidar + checklist | `valido=false`, checklist no completado | **PASS** |
| P2-T12 | POST nueva versión mismo requisito | 201, nueva válida; previa inválida; historial | **PASS** |
| P2-T13 | GET listar tras versionado | 2 registros, reciente primero | **PASS** |
| P2-T14 | GET checklist tras versionado | completado apunta a versión vigente | **PASS** |
| P2-T15 | GET listar fuera de scope | 403 | **PASS** |
| P2-T16 | GET descargar fuera de scope | 403 | **PASS** |

**Verificación BD y archivos (expediente de prueba `id_solicitud=96`, limpiado al finalizar):**
- `rida.solicitud_documento` (2 filas, mismo requisito 43): `292 -> id_documento 379, valido=false`; `293 -> id_documento 380, valido=true`.
- `repositorio.documentos` (2 filas): origen `RIDA`, `id_evento_rida=15`, `id_edan=79`, `id_tipo_documento=27`.
  - `379`: `/uploads/rida/umee/96/doc_070101_2_951927311039.pdf`, nombre `Requerimiento UMEE v1` (`requerimiento_v1.pdf`).
  - `380`: `/uploads/rida/umee/96/doc_070101_2_95192731c8d3.pdf`, nombre `Requerimiento UMEE v2` (`requerimiento_v2.pdf`).
- Archivos físicos creados y eliminados tras pruebas; filas de prueba (`solicitud_documento`, `repositorio.documentos`, `solicitud`) eliminadas.

## Casos detallados

### P2-T1 — Subir documento sin autenticación
**Objetivo:** rechazar subida sin JWT.  
**Request:** `POST /api/v2/rida/umee/expedientes/96/documentos` (multipart, sin Authorization)

**Respuesta (HTTP 401):**
```json
{"detail": "Not authenticated"}
```
**PASS.**

### P2-T2 — Subir documento a expediente inexistente
**Objetivo:** validar existencia/scope del expediente UMEE.  
**Request:** `POST /api/v2/rida/umee/expedientes/999999/documentos` (admin, multipart: `file` PDF, `id_requisito=43`, `fecha_documento=2026-11-20`, `nombre_documento='Req UMEE'`)

**Respuesta (HTTP 404):**
```json
{"detail": "Expediente UMEE no encontrado"}
```
**PASS.**

### P2-T3 — Requisito no pertenece a la modalidad UMEE
**Objetivo:** impedir vincular documento a requisito ajeno a modalidad 2.  
**Request:** `POST /api/v2/rida/umee/expedientes/96/documentos` (admin) con `id_requisito=1` (modalidad distinta)

**Respuesta (HTTP 400):**
```json
{"detail": "El requisito no pertenece a la modalidad UMEE"}
```
**PASS.**

### P2-T4 — Requisito no es de tipo documento
**Objetivo:** rechazar carga sobre paso no documental del checklist.  
**Request:** `POST /api/v2/rida/umee/expedientes/96/documentos` (admin) con `id_requisito=46` (`"Evento adverso"`, `es_documento=false`)

**Respuesta (HTTP 400):**
```json
{"detail": "El requisito no es de tipo documento"}
```
**PASS.**

### P2-T5 — Archivo no PDF (validación de formato)
**Objetivo:** aceptar solo PDF.  
**Request:** `POST /api/v2/rida/umee/expedientes/96/documentos` (admin) con `file=prueba.txt` (`text/plain`, contenido no PDF), `id_requisito=43`

**Respuesta (HTTP 400):**
```json
{"detail": "Solo se aceptan archivos PDF. Recibido: text/plain"}
```
**PASS.**

### P2-T6 — Subir PDF válido (versión inicial)
**Objetivo:** crear documento en `repositorio.documentos` y vínculo `rida.solicitud_documento` válido para el requisito, sin depender de etapa/aprobaciones.  
**Request:** `POST /api/v2/rida/umee/expedientes/96/documentos` (admin, multipart)
- `file`: `requerimiento_v1.pdf` (`application/pdf`, contenido PDF válido)
- `id_requisito=43`, `fecha_documento=2026-11-20`, `nombre_documento='Requerimiento UMEE v1'`, `observaciones='version 1'`

**Respuesta (HTTP 201):**
```json
{
  "success": true,
  "message": "Documento subido correctamente",
  "data": {
    "id_solicitud_documento": 292,
    "id_solicitud": 96,
    "id_requisito": 43,
    "id_documento": 379,
    "id_usuario_subio": 2,
    "fecha_subida": "2026-11-20T12:38:51.571397",
    "valido": true,
    "observaciones": "version 1",
    "orden": 4,
    "nombre_paso": "Requerimiento de la UMEE (sí hay desastre)",
    "instancia": 2,
    "es_documento": true,
    "es_hito_aprobacion": false,
    "id_tipo_documento": 27,
    "nombre_original": "requerimiento_v1.pdf",
    "nombre_documento": "Requerimiento UMEE v1",
    "path_archivo": "/uploads/rida/umee/96/doc_070101_2_951927311039.pdf",
    "tamano_bytes": 77,
    "fecha_documento": "2026-11-20",
    "tiene_firma_digital": false
  },
  "total": null
}
```
**PASS.**

### P2-T7 — Checklist refleja requisito completado
**Objetivo:** requisito documental con versión válida aparece `completado=true`.  
**Request:** `GET /api/v2/rida/umee/expedientes/96/checklist` (admin)

**Respuesta (HTTP 200, foco requisito 43; total 26 ítems):**
```json
{
  "id_requisito": 43,
  "id_modalidad": 2,
  "orden": 4,
  "nombre_paso": "Requerimiento de la UMEE (sí hay desastre)",
  "id_tipo_documento": 27,
  "instancia": 2,
  "es_documento": true,
  "es_hito_aprobacion": false,
  "activo": true,
  "completado": true,
  "id_solicitud_documento": 292,
  "id_documento": 379,
  "fecha_subida": "2026-11-20T12:38:51.571397",
  "valido": true,
  "observaciones_doc": "version 1"
}
```
**PASS.**

### P2-T8 — Listar documentos del expediente
**Objetivo:** listado dinámico paginado de documentos vinculados, más recientes primero.  
**Request:** `GET /api/v2/rida/umee/expedientes/96/documentos` (admin)

**Respuesta (HTTP 200):** `message="Documentos listados correctamente"`, `total=1`, `data` con 1 registro (id_solicitud_documento 292, requisito 43, v1, `valido=true`). **PASS.**

### P2-T9 — Obtener documento (detalle/metadata)
**Objetivo:** consultar metadata y estado de validez de un vínculo documental.  
**Request:** `GET /api/v2/rida/umee/expedientes/96/documentos/292` (admin)

**Respuesta (HTTP 200):** `data` igual al registro de v1 (id 292 / doc 379, `valido=true`, `nombre_documento="Requerimiento UMEE v1"`). **PASS.**

### P2-T10 — Descargar documento
**Objetivo:** entregar el PDF físico del documento vinculado.  
**Request:** `GET /api/v2/rida/umee/expedientes/96/documentos/292/descargar` (admin)

**Respuesta (HTTP 200):** `Content-Type: application/pdf`, `Content-Disposition: attachment; filename="requerimiento_v1.pdf"`, cuerpo binario 77 bytes, inicia con `%PDF-`. **PASS.**

### P2-T11 — Actualizar validez y observaciones / P2-T11b — efecto en checklist
**Objetivo:** modificar trazabilidad (`valido`/`observaciones`) sin condicionar por estado; checklist refleja documento ya no válido.  
**Request:** `PUT /api/v2/rida/umee/expedientes/96/documentos/292` (admin)
```json
{"valido": false, "observaciones": "observado en revision"}
```
**Respuesta (HTTP 200):** documento 292 actualizado con `valido=false`, `observaciones="observado en revision"`.  

**P2-T11b — Request:** `GET /api/v2/rida/umee/expedientes/96/checklist` (admin)  
**Respuesta (foco requisito 43):** `completado=false`, `id_solicitud_documento=null`, `id_documento=null` (no hay versión válida vigente). **PASS.**

### P2-T12 — Subir nueva versión del mismo requisito (reemplazo con historial)
**Objetivo:** conservar historial e invalidar automáticamente la versión válida previa del requisito al subir una nueva.  
**Request:** `POST /api/v2/rida/umee/expedientes/96/documentos` (admin, multipart) con `id_requisito=43`, `nombre_documento='Requerimiento UMEE v2'`, `observaciones='version 2'`, archivo `requerimiento_v2.pdf`.

**Respuesta (HTTP 201):**
```json
{
  "success": true,
  "message": "Documento subido correctamente",
  "data": {
    "id_solicitud_documento": 293,
    "id_solicitud": 96,
    "id_requisito": 43,
    "id_documento": 380,
    "id_usuario_subio": 2,
    "fecha_subida": "2026-11-20T12:38:51.909491",
    "valido": true,
    "observaciones": "version 2",
    "orden": 4,
    "nombre_paso": "Requerimiento de la UMEE (sí hay desastre)",
    "instancia": 2,
    "es_documento": true,
    "es_hito_aprobacion": false,
    "id_tipo_documento": 27,
    "nombre_original": "requerimiento_v2.pdf",
    "nombre_documento": "Requerimiento UMEE v2",
    "path_archivo": "/uploads/rida/umee/96/doc_070101_2_95192731c8d3.pdf",
    "tamano_bytes": 81,
    "fecha_documento": "2026-11-20",
    "tiene_firma_digital": false
  },
  "total": null
}
```
**PASS.**

### P2-T13 — Listado tras versionado (historial)
**Objetivo:** todas las versiones presentes, ordenadas por más reciente primero.  
**Request:** `GET /api/v2/rida/umee/expedientes/96/documentos?todos=true` (admin)

**Respuesta (HTTP 200):** `total=2`, `data`:
1. `id_solicitud_documento=293` (doc 380, v2, `valido=true`, `fecha_subida=2026-11-20T12:38:51.909491`)
2. `id_solicitud_documento=292` (doc 379, v1, `valido=false`, `observaciones="observado en revision"`)

**PASS.**

### P2-T14 — Checklist tras versionado
**Objetivo:** completitud apunta a la versión válida vigente del requisito.  
**Request:** `GET /api/v2/rida/umee/expedientes/96/checklist` (admin)

**Respuesta (foco requisito 43):** `completado=true`, `id_solicitud_documento=293`, `id_documento=380`, `valido=true`, `observaciones_doc="version 2"`. **PASS.**

### P2-T15 — Listar documentos fuera de scope geográfico
**Objetivo:** denegar acceso a expediente de otro municipio/departamento.  
**Request:** `GET /api/v2/rida/umee/expedientes/96/documentos` (usuario `AlcaldeLP`, id_usuario=25, id_rol=8, dept 2 muni 20101; expediente en dept 7 muni 70101)

**Respuesta (HTTP 403):**
```json
{"detail": "Registro fuera de su municipio"}
```
**PASS.**

### P2-T16 — Descargar documento fuera de scope geográfico
**Objetivo:** denegar descarga a usuario fuera de scope.  
**Request:** `GET /api/v2/rida/umee/expedientes/96/documentos/292/descargar` (AlcaldeLP)

**Respuesta (HTTP 403):**
```json
{"detail": "Registro fuera de su municipio"}
```
**PASS.**

## Observaciones (Fase 2)
- No se condiciona subida, listado, descarga ni actualización por `etapa` ni por aprobaciones (restricción vigente).
- El versionado se implementa por requisito: al subir, se marcan `valido=false` las versiones válidas previas del mismo `(id_solicitud,id_requisito)` y se inserta la nueva como `valido=true`; el historial permanece en BD y es consultable vía listado (`todos=true`).
- Documentos almacenados como `repositorio.documentos` con `origen='RIDA'`, vinculados a `id_evento_rida`/`id_edan` y geo del expediente; integridad referencial preservada (`solicitud_documento` → `repositorio.documentos`/`cat_requisito`/`solicitud`).
- Actualización expuesta sobre `rida.solicitud_documento` (`valido`, `observaciones`) para trazabilidad del vínculo; no se expone eliminación en Fase 2.
- Firma digital: `tiene_firma_digital=false` en inserción (no se ejecuta validación automática en este flujo; puede incorporarse en fases posteriores si se requiere).
- Próximas fases: datos operativos UMEE (comando/requerimientos) y logística/entrega/descargo estructurado (Fases 3–5) sobre tablas/endpoints reutilizables, manteniendo ausencia de motor de aprobaciones/estados hasta Fase 6.

---

# Fase 3 — Datos operativos UMEE (comando de incidente y requerimientos)

**Fecha:** 2026-11-20  
**Módulo:** `api/umee` (`/api/v2/rida/umee`)  
**Alcance:** Fase 3 — registro y consulta de datos operativos núcleo del expediente UMEE: `comando_incidente` y `requerimiento_umee` (informe de necesidades), **sin motor de aprobaciones ni estados**.  
**Reutiliza:** tablas existentes `rida.comando_incidente`, `rida.requerimiento_umee` (vinculadas a `rida.solicitud`), validación de pertenencia comando↔expediente, scope geográfico del expediente.  
**Convenciones aplicadas:** listados dinámicos con `limit/skip/todos`, `data+total` sin paginar, orden reciente primero (`fecha_conformacion/fecha DESC NULLS LAST, id DESC`), sin motor/visaciones.

## Archivos modificados (Fase 3)
- `api/umee/schemas.py` — agrega `ComandoIncidente(Create|Update|Response)`, `RequerimientoUmee(Create|Update|Response)`.
- `api/umee/service.py` — CRUD/listado paginado de comandos y requerimientos; autogenera código comando (`CI-{id_solicitud}-{n}`) si se omite; valida unicidad de código y pertenencia de `id_comando` al expediente.
- `api/umee/router.py` — endpoints de comandos y requerimientos.

## Endpoints agregados

| Método | Ruta | Tipo | Descripción |
|---|---|---|---|
| GET | `/api/v2/rida/umee/expedientes/{id}/comandos` | Listado dinámico | Comandos de incidente (`limit/skip/todos`, recientes primero) |
| POST | `/api/v2/rida/umee/expedientes/{id}/comandos` | Acción | Crear comando (código autogenerado si falta) |
| GET | `/api/v2/rida/umee/expedientes/{id}/comandos/{id_comando}` | Detalle | Obtener comando |
| PUT | `/api/v2/rida/umee/expedientes/{id}/comandos/{id_comando}` | Acción | Actualizar comando |
| GET | `/api/v2/rida/umee/expedientes/{id}/requerimientos` | Listado dinámico | Requerimientos/informe necesidades (`limit/skip/todos`) |
| POST | `/api/v2/rida/umee/expedientes/{id}/requerimientos` | Acción | Crear requerimiento (opcionalmente ligado a comando) |
| GET | `/api/v2/rida/umee/expedientes/{id}/requerimientos/{id_requerimiento}` | Detalle | Obtener requerimiento |
| PUT | `/api/v2/rida/umee/expedientes/{id}/requerimientos/{id_requerimiento}` | Acción | Actualizar requerimiento |

**Notas:** `prioridad` 1-3 (default 3), `estado` operativo libre (default comando `ACTIVO`, requerimiento `PENDIENTE`), sin semántica de aprobación; `requerimiento.id_comando` debe pertenecer al mismo expediente si se informa.

## Resultado general (Fase 3)

| Prueba | Caso | Esperado | Resultado |
|---|---|---|---|
| P3-T1 | GET comandos vacío | 200, `total=0` | **PASS** |
| P3-T2 | POST crear comando | 201, creado | **PASS** |
| P3-T3 | POST comando código duplicado | 400, unicidad | **PASS** |
| P3-T4 | GET detalle comando | 200 | **PASS** |
| P3-T5 | PUT actualizar comando | 200, actualizado | **PASS** |
| P3-T6 | GET listar comandos (`todos=true`) | 200, `total=1` | **PASS** |
| P3-T7 | GET requerimientos vacío | 200, `total=0` | **PASS** |
| P3-T8 | POST crear requerimiento vinculado a comando | 201 | **PASS** |
| P3-T9 | POST requerimiento con comando ajeno/inexistente | 400 | **PASS** |
| P3-T10 | GET detalle requerimiento | 200 | **PASS** |
| P3-T11 | PUT actualizar requerimiento | 200 | **PASS** |
| P3-T12 | GET listar requerimientos (`limit/skip`) | 200, `total=1` | **PASS** |
| P3-T13 | GET comandos fuera de scope | 403 | **PASS** |

**Verificación BD (expediente de prueba `id_solicitud=97`, limpiado):** 1 comando (`CI-TEST-001`, responsable `Cap. Quispe`, estado `EN_OPERACION`) y 1 requerimiento (`id_comando=1`, prioridad 2, estado `EN_PROCESO`) vinculados al expediente; `aprobaciones_solicitud_count=0`.

## Casos detallados

### P3-T1 — Listar comandos (inicial vacío)
**Request:** `GET /api/v2/rida/umee/expedientes/97/comandos` (admin)  
**Respuesta (HTTP 200):**
```json
{"success": true, "message": "Comandos de incidente listados correctamente", "data": [], "total": 0}
```
**PASS.**

### P3-T2 — Crear comando de incidente
**Request:** `POST /api/v2/rida/umee/expedientes/97/comandos` (admin)
```json
{"codigo":"CI-TEST-001","fecha_conformacion":"2026-11-20T08:30:00","responsable":"Tte. Perez","estado":"ACTIVO"}
```
**Respuesta (HTTP 201):**
```json
{"success": true, "message": "Comando de incidente creado correctamente",
 "data": {"id_comando": 1, "id_solicitud": 97, "codigo": "CI-TEST-001", "fecha_conformacion": "2026-11-20T08:30:00", "responsable": "Tte. Perez", "estado": "ACTIVO"}, "total": null}
```
**PASS.**

### P3-T3 — Código de comando duplicado
**Request:** `POST /api/v2/rida/umee/expedientes/97/comandos` (admin) mismo `codigo="CI-TEST-001"`  
**Respuesta (HTTP 400):**
```json
{"detail": "Ya existe un comando con codigo 'CI-TEST-001'"}
```
**PASS.**

### P3-T4 — Obtener comando
**Request:** `GET /api/v2/rida/umee/expedientes/97/comandos/1` (admin)  
**Respuesta (HTTP 200):** `data` del comando `CI-TEST-001` (ACTIVO, Tte. Perez). **PASS.**

### P3-T5 — Actualizar comando
**Request:** `PUT /api/v2/rida/umee/expedientes/97/comandos/1` (admin)
```json
{"responsable":"Cap. Quispe","estado":"EN_OPERACION"}
```
**Respuesta (HTTP 200):** comando actualizado (`responsable="Cap. Quispe"`, `estado="EN_OPERACION"`). **PASS.**

### P3-T6 — Listar comandos (`todos=true`)
**Request:** `GET /api/v2/rida/umee/expedientes/97/comandos?todos=true` (admin)  
**Respuesta (HTTP 200):** `total=1`, `data` con comando 1 actualizado. **PASS.**

### P3-T7 — Listar requerimientos (inicial vacío)
**Request:** `GET /api/v2/rida/umee/expedientes/97/requerimientos` (admin)  
**Respuesta (HTTP 200):**
```json
{"success": true, "message": "Requerimientos UMEE listados correctamente", "data": [], "total": 0}
```
**PASS.**

### P3-T8 — Crear requerimiento vinculado a comando
**Request:** `POST /api/v2/rida/umee/expedientes/97/requerimientos` (admin)
```json
{"id_comando": 1, "informe_necesidades": "Se requieren carpas, frazadas y agua potable para 120 familias.", "prioridad": 1, "fecha": "2026-11-20", "estado": "PENDIENTE"}
```
**Respuesta (HTTP 201):**
```json
{"success": true, "message": "Requerimiento UMEE creado correctamente",
 "data": {"id_requerimiento": 1, "id_comando": 1, "id_solicitud": 97, "informe_necesidades": "Se requieren carpas, frazadas y agua potable para 120 familias.", "prioridad": 1, "fecha": "2026-11-20", "estado": "PENDIENTE"}, "total": null}
```
**PASS.**

### P3-T9 — Requerimiento con comando no perteneciente
**Request:** `POST /api/v2/rida/umee/expedientes/97/requerimientos` (admin)
```json
{"id_comando": 999999, "informe_necesidades": "x", "prioridad": 2}
```
**Respuesta (HTTP 400):**
```json
{"detail": "El comando de incidente no pertenece a este expediente"}
```
**PASS.**

### P3-T10 — Obtener requerimiento
**Request:** `GET /api/v2/rida/umee/expedientes/97/requerimientos/1` (admin)  
**Respuesta (HTTP 200):** detalle del requerimiento 1 (prioridad 1, PENDIENTE). **PASS.**

### P3-T11 — Actualizar requerimiento
**Request:** `PUT /api/v2/rida/umee/expedientes/97/requerimientos/1` (admin)
```json
{"prioridad": 2, "estado": "EN_PROCESO", "informe_necesidades": "Ajuste: carpas 80, frazadas 200, agua 3000L."}
```
**Respuesta (HTTP 200):** requerimiento actualizado (prioridad 2, EN_PROCESO, texto ajustado). **PASS.**

### P3-T12 — Listar requerimientos (`limit/skip`)
**Request:** `GET /api/v2/rida/umee/expedientes/97/requerimientos?limit=10&skip=0` (admin)  
**Respuesta (HTTP 200):** `total=1`, `data` con requerimiento actualizado. **PASS.**

### P3-T13 — Acceso fuera de scope geográfico
**Request:** `GET /api/v2/rida/umee/expedientes/97/comandos` (usuario `AlcaldeLP`, dept 2 muni 20101; expediente dept 7 muni 70101)  
**Respuesta (HTTP 403):**
```json
{"detail": "Registro fuera de su municipio"}
```
**PASS.**

## Observaciones (Fase 3)
- Datos operativos persistidos como información del caso, sin evaluaciones/aprobaciones ni cambios de etapa; no se crean filas de visaciones.
- Factibilidad/informes no estructurados en tablas propias se soportan vía gestión documental (Fase 2) y campo `informe_necesidades` del requerimiento (según acordado en plan).
- Próximas fases: Fase 4 (suministros/almacén/logística, registro, reuso `api/almacenes` y `rida.entrega*` sin autorizaciones) y Fase 5 (entrega/distribución a unidades y descargo documental).


---

# Fase 4 — Suministros, almacén y logística (registro, sin aprobaciones)

**Fecha:** 2026-11-20  
**Módulo:** `api/umee` (`/api/v2/rida/umee`)  
**Alcance:** Fase 4 — registro informativo de disponibilidad/stock y solicitudes de salida logísticas vinculadas al expediente UMEE, **sin autorizaciones/visaciones ni motor de estados**.  
**Reutiliza:** `rida.almacen_stock` (consulta disponibilidad por almacén/artículo), `rida.almacen`/`rida.almacen_solicitud`/`rida.almacen_solicitud_detalle` (solicitud de salida de insumos del expediente). La solicitud se registra en estado operativo `SOLICITADA` (default BD) sin flujo de aprobación/autorización de salida.

## Archivos modificados (Fase 4)
- `api/umee/schemas.py` — `SolicitudSalidaDetalleCreate`, `SolicitudSalidaUmeeCreate/Response`.
- `api/umee/service.py` — `listar_disponibilidad` (join `almacen_stock`+`cat_articulo`+`almacen`), `listar/obtener/crear_solicitud_salida` (nro autogenerado `SAL-UMEE-{id_solicitud}-{n}`, detalle, geo por defecto del expediente).
- `api/umee/router.py` — endpoints disponibilidad y solicitudes-salida.

## Endpoints agregados (Fase 4)

| Método | Ruta | Tipo | Descripción |
|---|---|---|---|
| GET | `/api/v2/rida/umee/expedientes/{id}/disponibilidad` | Listado dinámico | Stock disponible (`id_almacen,id_articulo,q,limit,skip,todos`) |
| GET | `/api/v2/rida/umee/expedientes/{id}/solicitudes-salida` | Listado dinámico | Solicitudes de salida del expediente |
| POST | `/api/v2/rida/umee/expedientes/{id}/solicitudes-salida` | Acción | Crear solicitud de salida + detalle (sin autorización) |
| GET | `/api/v2/rida/umee/expedientes/{id}/solicitudes-salida/{id_sol_salida}` | Detalle | Solicitud con detalle de artículos |

## Resultado general (Fase 4)

| Prueba | Caso | Esperado | Resultado |
|---|---|---|---|
| P4-T1 | GET disponibilidad (sin stock) | 200, `total=0` | **PASS** |
| P4-T2 | GET disponibilidad con filtros | 200, `total=0` | **PASS** |
| P4-T3 | GET solicitudes-salida vacío | 200, `total=0` | **PASS** |
| P4-T4 | POST crear solicitud salida | 201, `SOLICITADA`, nro autogenerado, detalle | **PASS** |
| P4-T5 | GET listar solicitudes-salida (`todos=true`) | 200, `total=1` | **PASS** |
| P4-T6 | GET detalle solicitud salida | 200, con detalle | **PASS** |
| P4-T7 | GET solicitud salida inexistente | 404 | **PASS** |

**Verificación BD (expediente prueba `id_solicitud=101`, limpiado):** `almacen_solicitud` id 2 `SAL-UMEE-101-0001` (almacén 1, DESPACHO, SOLICITADA, motivo registrado) + 1 línea detalle (artículo 12, 50.00 solicitados); `aprobaciones_solicitud_count=0`.

## Casos detallados (Fase 4)

### P4-T1 — Disponibilidad (sin stock cargado)
**Request:** `GET /api/v2/rida/umee/expedientes/101/disponibilidad` (admin)  
**Respuesta (HTTP 200):**
```json
{"success": true, "message": "Disponibilidad listada correctamente", "data": [], "total": 0}
```
**PASS.**

### P4-T2 — Disponibilidad con filtros
**Request:** `GET /api/v2/rida/umee/expedientes/101/disponibilidad?id_almacen=1&q=kit&limit=10&skip=0` (admin)  
**Respuesta (HTTP 200):** `data=[]`, `total=0`. **PASS.**

### P4-T3 — Solicitudes de salida (vacío)
**Request:** `GET /api/v2/rida/umee/expedientes/101/solicitudes-salida` (admin)  
**Respuesta (HTTP 200):**
```json
{"success": true, "message": "Solicitudes de salida listadas correctamente", "data": [], "total": 0}
```
**PASS.**

### P4-T4 — Crear solicitud de salida
**Request:** `POST /api/v2/rida/umee/expedientes/101/solicitudes-salida` (admin)
```json
{
  "id_almacen": 1, "tipo": "DESPACHO",
  "motivo": "Despacho para prueba UMEE F4",
  "observaciones": "prueba f4",
  "detalle": [{"id_articulo": 12, "cantidad_solicitada": 50, "observaciones": "kits"}]
}
```
**Respuesta (HTTP 201):**
```json
{
  "success": true, "message": "Solicitud de salida creada correctamente",
  "data": {
    "id_solicitud_salida": 2, "nro_solicitud": "SAL-UMEE-101-0001",
    "id_solicitud": 101, "id_almacen": 1, "id_municipio": 70101, "id_departamento": 7,
    "tipo": "DESPACHO", "motivo": "Despacho para prueba UMEE F4",
    "id_usuario_solicita": 2, "fecha_solicitud": "2026-11-20T14:48:02.105477",
    "estado": "SOLICITADA", "observaciones": "prueba f4",
    "detalle": [{"id_detalle_sol_salida": 2, "id_solicitud_salida": 2, "id_articulo": 12, "cantidad_solicitada": 50.0, "cantidad_atendida": 0.0, "observaciones": "kits"}]
  }, "total": null
}
```
**PASS** (estado SOLICITADA, sin autorización de salida).

### P4-T5 — Listar solicitudes de salida
**Request:** `GET /api/v2/rida/umee/expedientes/101/solicitudes-salida?todos=true` (admin)  
**Respuesta (HTTP 200):** `total=1`, solicitud `SAL-UMEE-101-0001`. **PASS.**

### P4-T6 — Detalle solicitud de salida
**Request:** `GET /api/v2/rida/umee/expedientes/101/solicitudes-salida/2` (admin)  
**Respuesta (HTTP 200):** cabecera + `detalle` con artículo 12 (50.00). **PASS.**

### P4-T7 — Solicitud de salida inexistente
**Request:** `GET /api/v2/rida/umee/expedientes/101/solicitudes-salida/999999` (admin)  
**Respuesta (HTTP 404):**
```json
{"detail": "Solicitud de salida no encontrada"}
```
**PASS.**

## Observaciones (Fase 4)
- Registro informativo/logístico sin aprobaciones ni autorización de despacho; no se alteran flujos de `api/almacenes` que gestionan NEA/PECOSA/autorizaciones.
- `disponibilidad` lee `rida.almacen_stock` tal cual (puede ser vacío si no hay stock cargado).

---

# Fase 5 — Entrega, distribución a unidades y descargo operativo (registro, sin aprobaciones)

**Fecha:** 2026-11-20  
**Módulo:** `api/umee` (`/api/v2/rida/umee`)  
**Alcance:** Fase 5 — registro de entregas/despacho y distribución a unidades militares, con transporte/responsable/fechas y detalle de cantidades (despachadas/entregadas acumuladas), **sin aprobaciones/visaciones**. Descargo documental se soporta vía Fase 2 (subida de actas/descargos como documentos del checklist).  
**Reutiliza:** `rida.entrega` (FK `id_unidad_militar`→`rida.cat_unidad_militar.id_unidad`, `id_almacen`→`rida.cat_almacen`, checks tipo/estado_despacho/estado_nuevo) y `rida.entrega_detalle`. `rida.entrega_beneficiario` no se usa (orientada a familias, `id_familia` NOT NULL); la distribución a unidades se registra en `entrega`+`entrega_detalle`.

## Archivos modificados (Fase 5)
- `api/umee/schemas.py` — `EntregaDetalleCreate/Response`, `EntregaUmeeCreate/Update/Response`.
- `api/umee/service.py` — `listar/obtener/crear/actualizar_entrega`, `actualizar_entrega_detalle`; valida unidad militar y valores contra checks (`tipo` ∈ {AYUDA_HUMANITARIA,INSUMOS_REHABILITACION,EQUIPAMIENTO_UMEE}, `estado_despacho`/`estado_nuevo` permitidos), nro autogenerado `ENT-UMEE-{id_solicitud}-{n}`.
- `api/umee/router.py` — endpoints entregas y actualización de detalle.

## Endpoints agregados (Fase 5)

| Método | Ruta | Tipo | Descripción |
|---|---|---|---|
| GET | `/api/v2/rida/umee/expedientes/{id}/entregas` | Listado dinámico | Entregas registradas (incluye nombre unidad militar) |
| POST | `/api/v2/rida/umee/expedientes/{id}/entregas` | Acción | Crear entrega/despacho a unidad militar con detalle |
| GET | `/api/v2/rida/umee/expedientes/{id}/entregas/{id_entrega}` | Detalle | Entrega con líneas de detalle |
| PUT | `/api/v2/rida/umee/expedientes/{id}/entregas/{id_entrega}` | Acción | Actualizar estado operativo/transporte/fechas/acta |
| PUT | `/api/v2/rida/umee/expedientes/{id}/entregas/{id_entrega}/detalle/{id_detalle}` | Acción | Actualizar cantidades despachadas/entregadas acumuladas |

## Resultado general (Fase 5)

| Prueba | Caso | Esperado | Resultado |
|---|---|---|---|
| P5-T1 | GET entregas vacío | 200, `total=0` | **PASS** |
| P5-T2 | POST crear entrega a unidad militar | 201, nro autogenerado, detalle | **PASS** |
| P5-T3 | GET listar entregas (`todos=true`) | 200, `total=1`, nombre unidad | **PASS** |
| P5-T4 | GET detalle entrega | 200, con detalle | **PASS** |
| P5-T5 | PUT actualizar entrega (despacho/acta) | 200, estados/fechas/acta actualizados | **PASS** |
| P5-T6 | PUT actualizar detalle (entregado acumulado) | 200, `cantidad_entregada_acumulada=50` | **PASS** |
| P5-T7 | GET detalle entrega post-actualización | 200, refleja despacho y acumulado | **PASS** |
| P5-T8 | POST unidad militar inexistente | 400 | **PASS** |
| P5-T9 | GET entregas fuera de scope | 403 | **PASS** |

**Verificación BD (expediente prueba `id_solicitud=101`, limpiado):** entrega id 2 `ENT-UMEE-101-0001` (almacén 1 cat_almacen, tipo EQUIPAMIENTO_UMEE, unidad 1, responsable/transporte/placa, estado EN_TRANSITO, estado_despacho DESPACHADA, estado_nuevo DESPACHADA, observaciones_acta registrada) + detalle (artículo 12, 50.00, despachada 50.00, entregada_acumulada 50.00, lote L-001); `aprobaciones_solicitud_count=0`.

## Casos detallados (Fase 5)

### P5-T1 — Listar entregas (vacío)
**Request:** `GET /api/v2/rida/umee/expedientes/101/entregas` (admin)  
**Respuesta (HTTP 200):**
```json
{"success": true, "message": "Entregas listadas correctamente", "data": [], "total": 0}
```
**PASS.**

### P5-T2 — Crear entrega a unidad militar
**Request:** `POST /api/v2/rida/umee/expedientes/101/entregas` (admin)
```json
{
  "id_almacen": 1, "tipo": "EQUIPAMIENTO_UMEE", "id_unidad_militar": 1,
  "responsable": "Sgto. Mamani", "transporte": "Camion 4x4", "placa": "ABC-123",
  "fecha_salida": "2026-11-20T09:00:00",
  "estado": "REGISTRADA", "estado_despacho": "GENERADA", "estado_nuevo": "BORRADOR",
  "observaciones": "Entrega inicial",
  "detalle": [{"id_articulo": 12, "cantidad": 50, "cantidad_despachada": 50, "cantidad_entregada_acumulada": 0, "lote": "L-001"}]
}
```
**Respuesta (HTTP 201):**
```json
{
  "success": true, "message": "Entrega registrada correctamente",
  "data": {
    "id_entrega": 2, "id_solicitud": 101, "id_almacen": 1, "tipo": "EQUIPAMIENTO_UMEE",
    "id_unidad_militar": 1, "responsable": "Sgto. Mamani", "transporte": "Camion 4x4", "placa": "ABC-123",
    "fecha_salida": "2026-11-20T09:00:00", "fecha_despacho": null, "fecha_entrega": null,
    "estado": "REGISTRADA", "estado_despacho": "GENERADA", "estado_nuevo": "BORRADOR",
    "nro_orden": "ENT-UMEE-101-0001", "observaciones": "Entrega inicial", "observaciones_acta": null,
    "detalle": [{"id_detalle": 3, "id_entrega": 2, "id_articulo": 12, "cantidad": 50.0, "peso_kg": null, "valor_bs": null, "lote": "L-001", "fecha_vencimiento": null, "cantidad_despachada": 50.0, "cantidad_entregada_acumulada": 0.0}]
  }, "total": null
}
```
**PASS.**

### P5-T3 — Listar entregas
**Request:** `GET /api/v2/rida/umee/expedientes/101/entregas?todos=true` (admin)  
**Respuesta (HTTP 200):** `total=1`, entrega 2 con `nombre_unidad_militar="Unidad Militar de Emergencias"`. **PASS.**

### P5-T4 — Detalle entrega
**Request:** `GET /api/v2/rida/umee/expedientes/101/entregas/2` (admin)  
**Respuesta (HTTP 200):** entrega con `detalle` (línea 3, artículo 12, lote L-001). **PASS.**

### P5-T5 — Actualizar entrega (despacho/acta)
**Request:** `PUT /api/v2/rida/umee/expedientes/101/entregas/2` (admin)
```json
{
  "estado": "EN_TRANSITO", "estado_despacho": "DESPACHADA", "estado_nuevo": "DESPACHADA",
  "fecha_despacho": "2026-11-20T10:00:00", "fecha_entrega": "2026-11-20T12:00:00",
  "observaciones_acta": "Sale a terreno, recibido conforme"
}
```
**Respuesta (HTTP 200):** estados/fechas/`observaciones_acta` actualizados (registro operativo, sin aprobación). **PASS.**

### P5-T6 — Actualizar detalle de entrega (cantidades)
**Request:** `PUT /api/v2/rida/umee/expedientes/101/entregas/2/detalle/3` (admin)
```json
{"id_articulo": 12, "cantidad": 50, "cantidad_despachada": 50, "cantidad_entregada_acumulada": 50}
```
**Respuesta (HTTP 200):** línea con `cantidad_entregada_acumulada=50.0`. **PASS.**

### P5-T7 — Detalle post-actualización
**Request:** `GET /api/v2/rida/umee/expedientes/101/entregas/2` (admin)  
**Respuesta (HTTP 200):** refleja `estado_despacho/estado_nuevo=DESPACHADA`, fechas y `cantidad_entregada_acumulada=50.0`. **PASS.**

### P5-T8 — Unidad militar inexistente
**Request:** `POST /api/v2/rida/umee/expedientes/101/entregas` (admin)
```json
{"tipo":"EQUIPAMIENTO_UMEE","id_unidad_militar":99999,"estado":"REGISTRADA","estado_despacho":"GENERADA","detalle":[]}
```
**Respuesta (HTTP 400):**
```json
{"detail": "Unidad militar no encontrada"}
```
**PASS.**

### P5-T9 — Acceso fuera de scope geográfico
**Request:** `GET /api/v2/rida/umee/expedientes/101/entregas` (usuario `AlcaldeLP`, dept 2 muni 20101; expediente dept 7 muni 70101)  
**Respuesta (HTTP 403):**
```json
{"detail": "Registro fuera de su municipio"}
```
**PASS.**

## Observaciones (Fase 5)
- Registro operativo de despacho/distribución/recepción sin aprobaciones ni visaciones; no se crean filas de visaciones (`aprobaciones_solicitud_count=0`).
- `entrega.id_almacen` referencia `rida.cat_almacen` (catálogo) según FK del esquema; la solicitud de salida (Fase 4) referencia `rida.almacen` operativo — se mantienen coherentes por convención de datos.
- Descargo documental (actas/listas firmadas) se registra subiendo documentos del checklist en Fase 2 (p.ej. requisito tipo acta/descargo de la modalidad) vinculado al expediente; `observaciones_acta`/fechas/cantidades acumuladas en la entrega complementan el registro operativo.
- Fase 6 (estados/aprobaciones/visaciones) permanece diferida por decisión de alcance.

