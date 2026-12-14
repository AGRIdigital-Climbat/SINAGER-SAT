# Resumen de cambios — SINAGERSAT BaseData (v2.92)

**Rama:** `feature/todos-cambios-v292-registrados-gemelo-20261214`  
**Commits:** `8af7de6` (registro EDAN/RIDA/docs) · `81c826f` (docs INSTRUCCIONES) · `c3a7e5c` (rol 1 aprueba/rechaza solo propias v2) · `8c33d21` (API auditoría FM GET) · `248c0be` (firma AGETIC proxy/revalidación)  
**Fecha:** 2026-12-14  
**Repositorio:** https://github.com/AGRIdigital-Climbat/SINAGER-SAT

Este documento resume **todos los cambios** realizados en este hilo para su replicación en el servidor gemelo y su publicación en la web.

---

## 1. Módulo EDAN — Localidades y daños agrícolas

### 1.1 Rol 1 (superadmin) en localidades EDAN

El rol 1 (`superadmin`) tiene permisos diferenciados en localidades EDAN:

| Acción | Rol 1 | Rol 6 | Rol 7 |
|---|---|---|---|
| Ver / listar todas las localidades | ✅ Sí (lectura global) | ✅ Sí (municipio) | ✅ Sí (municipio) |
| Crear localidad (`POST /localidades/documento`) | ✅ Sí | ✅ Sí | ✅ Sí |
| Editar localidad propia | ✅ Sí | ✅ Sí | ✅ Sí |
| Editar cualquier localidad (fuerza mayor, `/formularios/completo`) | ✅ Sí (auditada) | ❌ No | ❌ No |
| Eliminar localidad | Solo la propia | Solo la propia | Sí |
| Consolidar localidades propias | ✅ Sí | ✅ Cualquier aprobada | ❌ No |
| `consolidar_auto` | ❌ No | ✅ Sí | ❌ No |
| Subir fotos (`POST /fotografias`) | ✅ Sí (solo propia) | ✅ Sí | ✅ Sí |
| Borrar localidad / fotos (DELETE) | ❌ No | Solo propia / 6/7 | Sí |

**Nota:** `ROLES_LOCALES` quedó en `(6, 7)` para lectura y rutas legacy. El acceso de escritura de rol 1 se implementa vía `_ESCRITURA = require_rol(1, 6, 7)` en:
- `POST /api/v2/edan/localidades/documento` (`api/edan/router_v2.py`)
- `POST /api/v2/edan/formularios/completo` (`api/edan/router_v2_nuevas.py`)
- `PUT /api/v2/edan/formularios/completo` (`api/edan/router_v2_nuevas.py`)
- `POST /api/v2/edan/fotografias` (`api/edan/router_v2_nuevas.py`)

El service `_check_acceso(escribir=True)` permite rol 1 (fuerza mayor, sin restricción de propiedad) y mantiene la restricción de propiedad solo para roles 6/7. Al crear, rol 1 queda como `id_usuario` del token.

**Archivos modificados:**
- `api/edan/router.py` — `ROLES_LOCALES = (6, 7)`, `ROLES_EDAN_CREA = (1, 6)`, sync `uid=None` para rol 1 (lectura global)
- `api/edan/router_v2.py` — `ROLES_LOCALES = (6, 7)`, `POST /localidades/documento` usa `require_rol(1, 6, 7)`
- `api/edan/router_v2_edan.py` — `ROLES_LOCALES = (6, 7)`, `ROLES_EDAN_CREA = (1, 2, 3, 4, 5, 9)`
- `api/edan/router_v2_localidades.py` — `ROLES_LOCALES = (6, 7)`
- `api/edan/router_v2_nuevas.py` — `_ESCRITURA = require_rol(1, 6, 7)`; `POST/PUT /formularios/completo` y `POST /fotografias` usan `_ESCRITURA`
- `api/edan/service.py` — `ROLES_PROPIOS = (6, 7)`, `update_localidad()` 403 si rol 1 edita ajena (salvo fuerza mayor), `consolidar()` verifica propiedad rol 1, `list_edans_sync`/`list_localidades_sync` aceptan `id_usuario=None`
- `api/edan/service_v2_nuevas.py` — `ROLES_LOCALES = (6, 7)`, `ROLES_ESCRITURA = (1, 6, 7)`, `_check_acceso` permite escritura 1/6/7 con propiedad solo 6/7, `upsert_formulario` fuerza `id_usuario=token` para rol 1, `_aplicar_completo` con `preservar_ausentes`/`auditar` para fuerza mayor, `_registrar_fuerza_mayor`, `_validar_rol1_sin_borrado`

**Handoff:** `cambios_replicacion/EDAN_localidad_rol1_crear_editar_consolidar_v291.md` y `cambios_replicacion/EDAN_rol1_edita_completo_v292.md`

---

### 1.2 Daños agrícolas con hectáreas decimales

Las columnas `hectareas_afectadas` y `hectareas_perdidas` de `edan.edan_localidades_danos_agricultura` pasaron de `integer` a `numeric(10,1)` (1 decimal).

**Archivos modificados:**
- `api/edan/schemas.py` — `DanoAgricultura.hectareas_afectadas/perdidas` → `float`
- `api/edan/router.py` — Form fields `float = Form(0.0)`
- `api/edan/router_v2_localidades.py` — Form fields `float = Form(0.0)`

**Migración:** `database/migrations/v2.89.0_edan_danos_agricultura_decimales.sql` (idempotente)  
**Espejo:** `despliegue/migraciones/v2.89.0_edan_danos_agricultura_decimales.sql`

**Handoff:** `cambios_replicacion/EDAN_danos_agricultura_decimales_v289.md`

---

### 1.3 Edición de fuerza mayor en localidades EDAN (rol 1) — auditoría

El rol 1 puede editar **cualquier** localidad EDAN (no solo la propia) por "fuerza mayor" vía `PUT /api/v2/edan/formularios/completo`. Queda registrado:

| Campo en `edan.edan_localidades` | Tipo | Significado |
|---|---|---|
| `edicion_fuerza_mayor` | boolean | Flag: ¿hubo edición de fuerza mayor? |
| `id_usuario_editor_fuerza_mayor` | integer | FK a `usuarios.usuario` (quien editó) |
| `fecha_edicion_fuerza_mayor` | timestamp | Cuándo ocurrió |
| `campos_editados_fuerza_mayor` | text | Campos cambiados |

**Tabla de auditoría:** `edan.edan_localidades_edicion_fuerza_mayor` con `valores_anteriores` y `valores_nuevos` (jsonb).

**Recálculo automático:** Si la localidad está consolidada, los totales del EDAN padre (`total_poblacion_afectada`, `total_familias_afectadas`, `total_familias_damnificadas`) se recalculan sumando sus localidades.

**Reglas de rol 1 en fuerza mayor:**
- Solo upserts (no borra filas/viviendas ausentes ni marca fotos).
- 400 si intenta `imp_*=false` con filas existentes.
- No-op: `hubo_cambios=false`, cero escrituras y cero auditorías.
- Auditoría solo cuando edita localidad ajena (fuerza mayor real).

**Roles 6/7:** sin cambios (solo lo propio, reemplazo exacto, sin FM).  
**Fotos y DELETE:** siguen solo 6/7 (`_SOLO_67`); rol 1 recibe **403**.

**Migración:** `database/migrations/v2.90.0_edan_localidad_edicion_fuerza_mayor.sql` (idempotente)  
**Espejo:** `despliegue/migraciones/v2.90.0_edan_localidad_edicion_fuerza_mayor.sql`

**Handoff:** `cambios_replicacion/EDAN_localidad_fuerza_mayor_v292.md` y `cambios_replicacion/EDAN_rol1_edita_completo_v292.md`

---

### 1.4 API de auditoría de fuerza mayor (solo lectura)

Nuevos endpoints GET para consultar **exactamente qué cambió** el rol 1 al editar por fuerza mayor, leyendo la tabla `edan.edan_localidades_edicion_fuerza_mayor` (v2.90.0):

| Endpoint | Descripción |
|---|---|
| `GET /api/v2/edan/fuerza-mayor/ediciones` | Listado con `limit` (1-500) / `skip` / `todos=true` + filtros `uuid_edan_localidad`, `id_edan_localidad`, `id_usuario_editor`, `fecha_desde`, `fecha_hasta`, `campo` (ILIKE). Orden: más recientes primero. |
| `GET /api/v2/edan/fuerza-mayor/ediciones/{id_edicion_fuerza_mayor}` | Detalle: agrega `valores_anteriores` y `valores_nuevos` (JSON crudo). 404 si no existe. |

Cada ítem incluye `cambios_detallados[]`: `{ruta, tipo (modificado/agregado/eliminado), antes, despues}` calculado **al vuelo** comparando los JSONB, ignorando campos de sistema (`uuid_registro`, `fecha_modificacion`, `pendiente_actualizacion`, ids internos, etc.).

**Acceso:** cualquier usuario autenticado con permiso EDAN; **sin filtro por jurisdicción** (decisión del usuario). No se requiere rol específico.

**Sin migración.** No se toca `PUT /formularios/completo` (la escritura y su auditoría quedan igual).

**Archivos modificados:**
- `api/edan/schemas_v2_nuevas.py` — `CambioDetalladoOut`, `EditorFuerzaMayorOut`, `EdicionFuerzaMayorOut`, `EdicionFuerzaMayorDetalleOut`
- `api/edan/service_v2_nuevas.py` — `_IGNORAR_DIFF`, `_diff_valores`, `_row_a_item`, `_SEL_BASE`, `listar_ediciones_fuerza_mayor`, `obtener_edicion_fuerza_mayor`
- `api/edan/router_v2_nuevas.py` — `TAG_AUD`, 2 GET `/edan/fuerza-mayor/ediciones*` (antes del catch-all `/{ref}`), imports `DataListResponse`/`DataItemResponse`

**Handoff:** `cambios_replicacion/EDAN_auditoria_fuerza_mayor_api_v292.md`

---

## 2. Módulo Usuarios — Rol admin (2) igual que superadmin (1)

El rol 2 (`admin`) ahora tiene **bypass total de permisos** como el rol 1, salvo una excepción de seguridad:

| Escenario | Rol 1 (superadmin) | Rol 2 (admin) |
|---|---|---|
| Acceso a cualquier módulo | ✅ Total | ✅ Total (bypass) |
| Respuesta de permisos | `"full_access"` | `"full_access"` |
| Crear usuario con `id_rol=1` | ✅ Sí | ❌ No (403) |
| Promover a usuario a `id_rol=1` | ✅ Sí | ❌ No (403) |
| Importar usuarios con `id_rol=1` | ✅ Sí | ❌ No (fila rechazada) |

**Archivos modificados:**
- `api/auth/permisos.py` — `module_permiso` y `permiso_required` aceptan `(1, 2)`
- `api/auth/service.py` — `_get_permisos_response` retorna `"full_access"` para rol 2
- `api/usuarios/router.py` — `_tiene_permiso_sistema` acepta `(1, 2)`; validación de crear admin solo superadmin en `crear_usuario`, `importar_usuarios`, `administrar_cuenta`
- `api/usuarios/service.py` — `importar_usuarios_excel` rechaza filas con `id_rol=1` si el importador no es rol 1

**Sin migración** (cambio de código de control de acceso).

**Handoff:** `cambios_replicacion/USUARIOS_rol_admin_igualdad_superadmin_v290.md`

---

## 3. Módulo Repositorio — Fecha de subida y fecha de publicación

La API de repositorio ahora diferencia claramente:

| Campo | Origen | Descripción |
|---|---|---|
| `fecha_subida` | Servidor (`DEFAULT now()`) | Fecha/hora de carga al sistema, nunca aceptada del cliente |
| `fecha_publicacion` | Cliente (YYYY-MM-DD) | Fecha de publicación del documento (mapeada a `fecha_documento` en BD) |

**APIs afectadas:** `POST /documentos`, `POST /edan/{id}/documentos`, `POST /rida/eventos/{id}/documentos`, `GET /documentos`, `GET /documentos/todo`, `GET /documentos/filtrar`, `GET /documentos/{id}`.

**Filtros nuevos:** `fecha_publicacion_desde` / `fecha_publicacion_hasta`.

**OND declaratorias:** `/api/v2/ond/declaratorias` ahora devuelve `fecha_publicacion` (mapeado desde `fecha_promulgacion`).

**Archivos modificados:**
- `api/repositorio/schemas.py` — `DocumentoCreate`, `DocumentoResponse`, `DocumentoGrupoResponse`
- `api/repositorio/service.py` — alias `fecha_documento AS fecha_publicacion`, filtros `fecha_publicacion_desde/hasta`
- `api/repositorio/router.py` — 3 endpoints de subida aceptan `fecha_publicacion` (preferido) + `fecha_documento` (legacy)
- `api/ond/service.py` — respuesta `declaratorias` incluye `fecha_publicacion`

**Sin migración** (usa columna existente `fecha_documento`).

**Handoff:** `cambios_replicacion/REPOSITORIO_fechas_publicacion_subida.md`

---

### 3.1 Firma digital AGETIC — proxy y campos de firma

Se corrigió la validación de firma digital de AGETIC para entornos donde la API/systemd no tiene salida directa a `validar.firmadigital.bo` y necesita proxy corporativo.

**Cambio de código:**
- `api/config.py`: nueva variable `AGETIC_PROXY_URL`.
- `api/firma_digital/service.py`: el cliente httpx de AGETIC usa `AGETIC_PROXY_URL` si está definido; `validar_pdf_url()` ahora captura errores de conexión y devuelve 502.
- Se normaliza la respuesta AGETIC agregando `firma_valida_real` y `firma_estado` (`firma_valida`, `firma_invalida`, `sin_firma`, `error_validacion`, `sin_validacion`).
- `api/repositorio/service.py` y schemas: las lecturas de documentos exponen `cantidad_firmas`, `firma_validada`, `firma_valida_real`, `firma_estado` y `fecha_validacion_firma`, incluyendo `GET /api/v2/repositorio/documentos/todo`.

**Endpoints:**
- `POST /api/v2/firma-digital/validar-pdf`
- `POST /api/v2/firma-digital/validar-pdf-url`
- `POST /api/v2/firma-digital/documento/{id_documento}/validar` (sin guardar)
- `POST /api/v2/repositorio/documentos/{id_documento}/validar` (revalida y guarda resultado)

**Sin migración nueva.** Reutiliza `repositorio.documentos.resultado_firma` creado por `v2.11.0_firma_digital.sql`.

**Datos dev revalidados:** id_documento 18, 19, 398, 399, 400, 401, 402, 403 y 404. Resultado importante: `19` es firma válida (`firma_valida_real=true`); `18` tiene campos `/Sig` pero placeholder vacío, AGETIC reporta 0 firmas; otros PDFs probados no tienen firma válida.

**Handoff:** `cambios_replicacion/REPOSITORIO_firma_digital_agetic_v292.md`

---

## 4. Módulo OND — Declaratorias y criterio aprobado 3/5

### 4.1 Catálogo "Declaratoria de emergencia"

Nuevo tipo de documento en `repositorio.tipo_documento`:
- `codigo`: `declaratoria_emergencia`
- `nombre`: `Declaratoria de emergencia`
- `orden`: 9
- `activo`: true

También se incluye en la vista `ond.v_declaratorias` junto a `declaratoria_desastre` (ya existente, id 18) y `ley_municipal` (id 4).

### 4.2 Criterio aprobado = id_estado IN (3, 5)

En toda la API OND, el criterio por defecto para considerar un EDAN "aprobado" es `id_estado IN (3, 5)`. Se reutiliza el parámetro `incluir_historico`:
- `false` = solo aprobados (3, 5)
- `true` = histórico completo

Aplica a: declaratorias, proyección de riesgo, auditoría, cortes, stock, operación, y todos los reportes RIDA a través de trazabilidad a EDAN.

**Archivos modificados:**
- `api/ond/service.py` — `_apply_legal`, `_rida_where`, `_decl_where`, reportes
- `api/ond/router.py` — `/edanes` y `/edanes/detallado` usan `id_estados=[3,5]`

**Migración:** `database/migrations/v2.88.0_ond_declaratoria_emergencia.sql` (idempotente, aplica catálogo + redefine vista `ond.v_declaratorias`)  
**Espejo:** `despliegue/migraciones/v2.88.0_ond_declaratoria_emergencia.sql`

**Handoff:** `cambios_replicacion/OND_incluir_historico_declaratoria_v288.md`

---

## 5. Módulo RIDA — Catálogo de tipo de documento de identidad (v2.91.0)

Nuevo catálogo `rida.cat_tipo_documento_identidad` con claves `CARNET` y `CERTIFICADO`, más FK `integrante.id_tipo_documento_identidad` sincronizada con el texto `tipo_documento` por trigger (alias `CI` → `CARNET`).

**Base de datos:**
- Tabla `rida.cat_tipo_documento_identidad` (`id_tipo_documento_identidad` SERIAL PK, `codigo` VARCHAR(30) UNIQUE NOT NULL, `nombre` VARCHAR(100) NOT NULL, `orden` INTEGER, `activo` BOOLEAN DEFAULT TRUE)
- FK `integrante.id_tipo_documento_identidad` → `rida.cat_tipo_documento_identidad`
- Trigger `trg_integrante_tipo_documento_identidad` / función `rida.fn_sync_integrante_tipo_documento_identidad` mantiene sincronizada FK ↔ `tipo_documento`
- Semilla: `CARNET` (Carnet de Identidad), `CERTIFICADO` (Certificado de Nacimiento)

**APIs:**
- `GET /api/v2/rida/empadronamiento/cat-tipo-documento-identidad` — lista completa (activos)
- `POST/PUT /api/v2/rida/empadronamiento/integrantes` — aceptan `id_tipo_documento_identidad` o `tipo_documento` (si ambos, manda el id)
- `GET /api/v2/rida/empadronamiento/buscar-personas` — filtros `tipo_documento` y `id_tipo_documento_identidad`
- Respuesta de integrantes incluye `tipo_documento_nombre` y `id_tipo_documento_identidad`

**Archivos modificados:**
- `api/rida/router.py` — endpoint `GET /cat-tipo-documento-identidad`; `buscar_personas` acepta `id_tipo_documento_identidad`
- `api/rida/schemas.py` — `CatTipoDocumentoIdentidadResponse`; `IntegranteBase`/`IntegranteCreate`/`IntegranteUpdate`/`IntegranteResponse`/`IntegranteReporteItem` con `id_tipo_documento_identidad` y `tipo_documento_nombre`
- `api/rida/service.py` — `catalogo_tipos_documento_identidad()`, `_resolver_tipo_documento_identidad()`, `_validar_integrante`, `crear_integrante`, `actualizar_integrante`, `buscar_personas`, `get_evento_integrantes`, `SQL_INTEGRANTE`, `_SQL_INTEGRANTES_POR_EVENTO`
- `Documentacion-Base-Datos-RIDA.md` — sección `cat_tipo_documento_identidad` y `integrante.id_tipo_documento_identidad`
- `doc_rida.md` — catálogo nuevo y manual
- `docs/manual/02-empadronamiento.md` — ejemplo y tabla de campos

**Migración:** `database/migrations/v2.91.0_rida_cat_tipo_documento_identidad.sql` (idempotente, 2x aplicada)  
**Espejo:** `despliegue/migraciones/v2.91.0_rida_cat_tipo_documento_identidad.sql`  
**Datos:** `datos/catalogos_rida_kit_requisito_20261208.sql` (backfill 40/40 integrantes)

**Handoff:** `cambios_replicacion/RIDA_cat_tipo_documento_identidad_v291.md`

---

## 6. Migraciones de base de datos

| Versión | Archivo | Espejo | Idempotente | Descripción |
|---|---|---|---|---|
| v2.88.0 | `database/migrations/v2.88.0_ond_declaratoria_emergencia.sql` | ✅ | Sí | Catálogo declaratoria_emergencia + vista ond.v_declaratorias |
| v2.89.0 | `database/migrations/v2.89.0_edan_danos_agricultura_decimales.sql` | ✅ | Sí | hectáreas integer → numeric(10,1) |
| v2.90.0 | `database/migrations/v2.90.0_edan_localidad_edicion_fuerza_mayor.sql` | ✅ | Sí | 4 columnas fuerza mayor + tabla de auditoría |
| v2.91.0 | `database/migrations/v2.91.0_rida_cat_tipo_documento_identidad.sql` | ✅ | Sí | cat_tipo_documento_identidad + FK/sync integrante |

**Espejos:** todos en `despliegue/migraciones/` y textuales idénticos (`diff -q` OK).

**Comando de aplicación:**
```bash
psql "$DATABASE_URL" -v ON_ERROR_STOP=1 -f database/migrations/v2.88.0_ond_declaratoria_emergencia.sql
psql "$DATABASE_URL" -v ON_ERROR_STOP=1 -f database/migrations/v2.89.0_edan_danos_agricultura_decimales.sql
psql "$DATABASE_URL" -v ON_ERROR_STOP=1 -f database/migrations/v2.90.0_edan_localidad_edicion_fuerza_mayor.sql
psql "$DATABASE_URL" -v ON_ERROR_STOP=1 -f database/migrations/v2.91.0_rida_cat_tipo_documento_identidad.sql
```

---

## 7. Documentación y replicación (cambios_replicacion/)

| Handoff | Contenido | Migración |
|---|---|---|
| `OND_incluir_historico_declaratoria_v288.md` | OND 3/5 + catálogo declaratoria | v2.88.0 |
| `EDAN_danos_agricultura_decimales_v289.md` | Hectáreas decimales | v2.89.0 |
| `USUARIOS_rol_admin_igualdad_superadmin_v290.md` | Rol admin = superadmin | Sin migración |
| `EDAN_localidad_rol1_crear_editar_consolidar_v291.md` | Rol 1 localidades | Sin migración |
| `EDAN_localidad_fuerza_mayor_v292.md` | Edición fuerza mayor + auditoría (histórico legacy) | v2.90.0 |
| `EDAN_rol1_edita_completo_v292.md` | Rol 1 edita cualquier localidad por `/formularios/completo` (no borra, audita) | v2.90.0 |
| `REPOSITORIO_fechas_publicacion_subida.md` | Fecha subida/publicación | Sin migración |
| `RIDA_cat_tipo_documento_identidad_v291.md` | Catálogo tipo documento identidad + FK integrante | v2.91.0 |
| `EDAN_auditoria_fuerza_mayor_api_v292.md` | API GET auditoría fuerza mayor (diff al vuelo) | Sin migración |
| `REPOSITORIO_firma_digital_agetic_v292.md` | Proxy AGETIC + campos normalizados de firma en repositorio | Sin migración nueva |

**Índice actualizado:** `cambios_replicacion/INSTRUCCIONES.md` con filas AS, AT, AU, AV, AW, AX, AY, AZ y BA.

---

## 8. Instrucciones de despliegue en servidor gemelo

```bash
# 0) Respaldo antes de tocar nada
bash despliegue/scripts/generar_dump.sh

# 1) Obtener el código
git checkout feature/todos-cambios-v292-registrados-gemelo-20261214
git pull origin feature/todos-cambios-v292-registrados-gemelo-20261214

# 2) Configurar AGETIC si la red exige proxy (firma digital)
# En .env del gemelo:
# AGETIC_BASE_URL=https://validar.firmadigital.bo/backend
# AGETIC_TIMEOUT=60
# AGETIC_MAX_SIZE_MB=20
# AGETIC_PROXY_URL=http://HOST_PROXY:PUERTO

# 3) Instalar dependencias (si aplica)
pip install -r requirements.txt

# 4) Aplicar migraciones en orden exacto
psql "$DATABASE_URL" -v ON_ERROR_STOP=1 -f database/migrations/v2.88.0_ond_declaratoria_emergencia.sql
psql "$DATABASE_URL" -v ON_ERROR_STOP=1 -f database/migrations/v2.89.0_edan_danos_agricultura_decimales.sql
psql "$DATABASE_URL" -v ON_ERROR_STOP=1 -f database/migrations/v2.90.0_edan_localidad_edicion_fuerza_mayor.sql
psql "$DATABASE_URL" -v ON_ERROR_STOP=1 -f database/migrations/v2.91.0_rida_cat_tipo_documento_identidad.sql

# 5) Reiniciar API
sudo systemctl restart sinagersat-api
sudo systemctl is-active sinagersat-api  # debe devolver active

# 6) No hay precargas de modelos/datos adicionales
```

---

## 9. Verificación rápida post-despliegue

| Prueba | Comando/URL | Resultado esperado |
|---|---|---|
| API activa | `systemctl is-active sinagersat-api` | `active` |
| OND declaratorias | `GET /api/v2/ond/declaratorias` | 200, incluye `fecha_publicacion` |
| Repositorio tipos | `GET /api/v2/repositorio/tipos` | 200, incluye `declaratoria_emergencia` |
| EDAN localidad rol 1 | `GET /api/v2/edan/formularios/{uuid}/completo` con rol 1 | 200, ve cualquier localidad |
| EDAN fuerza mayor | `PUT /api/v2/edan/formularios/completo` con rol 1 y localidad ajena | 200, `edicion_fuerza_mayor: true` + auditoría; no-op = `false` sin auditoría |
| EDAN rol 1 no borra | `PUT /completo` con `imp_*=false` sobre sección con filas | 400 |
| EDAN fotos/DELETE rol 1 | `POST /fotografias` o `DELETE /formularios/{uuid}` con rol 1 | 200 (POST, propia) / 403 (DELETE) |
| EDAN hectáreas | `POST` daño agrícola con `1.5` ha | BD almacena `1.5`, no trunca a `1` |
| RIDA catálogo doc | `GET /api/v2/rida/empadronamiento/cat-tipo-documento-identidad` | 200, CARNET y CERTIFICADO |
| RIDA integrante FK | `POST` integrante con `id_tipo_documento_identidad=1` | 201, `tipo_documento=CARNET` |
| Auditoría FM listado | `GET /api/v2/edan/fuerza-mayor/ediciones?limit=2` con JWT EDAN | 200, `total` = ediciones FM, `cambios_detallados` con antes/después |
| Auditoría FM detalle | `GET /api/v2/edan/fuerza-mayor/ediciones/{id}` | 200 con `valores_anteriores`/`valores_nuevos`; id inexistente → 404; sin token → 401 |
| Firma AGETIC proxy | `curl -I https://validar.firmadigital.bo/backend/configuraciones` desde contexto del servicio | 200 si hay salida directa/proxy configurado |
| Firma AGETIC PDF firmado | `POST /api/v2/firma-digital/documento/{id_documento}/validar` | 200, `firma_valida_real=true`, `firma_estado=firma_valida` en PDF firmado válido |
| Repositorio firma campos | `GET /api/v2/repositorio/documentos/todo?origen=EDAN&id_edan=79` | 200, documentos anidados incluyen `cantidad_firmas`, `firma_validada`, `firma_valida_real`, `firma_estado` |

---

## 10. Pendiente explícito

Los cambios están en la rama `feature/todos-cambios-v292-registrados-gemelo-20261214` y **no se ha hecho merge a `release/terminado`**. Para fusionar:

```bash
git checkout release/terminado
git merge feature/todos-cambios-v292-registrados-gemelo-20261214
git push origin release/terminado
```

---

*Documento generado como resumen de todos los cambios del hilo para replicación en servidor gemelo y publicación web.*
