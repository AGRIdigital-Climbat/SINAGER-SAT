# EDAN_auditoria_fuerza_mayor_api_v292.md

## 1. Contexto
- Esquema/módulo: `edan` (localidades EDAN). Tabla fuente: `edan.edan_localidades_edicion_fuerza_mayor` (v2.90.0).
- Rama: `feature/todos-cambios-v292-registrados-gemelo-20261214`.
- Sin migración: reutiliza la tabla y columnas ya creadas por `v2.90.0_edan_localidad_edicion_fuerza_mayor.sql`.
- Predecesores: [EDAN_rol1_edita_completo_v292.md](EDAN_rol1_edita_completo_v292.md), [EDAN_localidad_fuerza_mayor_v292.md](EDAN_localidad_fuerza_mayor_v292.md).
- Fecha: 2026-12-14.

## 2. Objetivo y decisiones
- Objetivo: exponer una API GET para consultar el historial de ediciones de fuerza mayor de rol 1 sobre localidades ajenas, con el detalle de **qué cambió exactamente** (campo/ruta, valor antes, valor después) calculado al vuelo desde los JSONB ya guardados en la tabla.
- Decisiones acordadas:
  - **Acceso**: todos los usuarios autenticados con permiso EDAN; **sin filtro por jurisdicción** (rol 6/7/8/5/9/2/1 ven las 6+ ediciones completas). Se cumple el `module_permiso("EDAN")` del router; no se añade `require_rol` ni `_scope_lectura`.
  - **Cobertura**: solo ediciones ya registradas (fuerza mayor rol 1 sobre localidad ajena). Las ediciones propias de rol 1/6/7 no se auditan aquí.
  - **Diff al vuelo**: `cambios_detallados` se calcula en la respuesta comparando `valores_anteriores` vs `valores_nuevos`; sin migración ni columna nueva. Se ignoran campos de sistema (`uuid_registro`, `fecha_modificacion`, `version`, `id_edan_localidad`, `pendiente_actualizacion`, etc.).
  - **No modificar PUT**: `PUT /formularios/completo` queda intacto; la auditoría no cambia respuestas ni escritura.
  - **Sin filtro de scope**: el listado no aplica `_scope_lectura` ni `_check_acceso`.

## 3. Archivos
### MODIFICADOS
- `api/edan/schemas_v2_nuevas.py`:
  - Nuevas clases `CambioDetalladoOut`, `EditorFuerzaMayorOut`, `EdicionFuerzaMayorOut`, `EdicionFuerzaMayorDetalleOut`.
- `api/edan/service_v2_nuevas.py`:
  - `_IGNORAR_DIFF`: set de campos que nunca se reportan en `cambios_detallados` (extiende `_SISTEMA`).
  - `_fila_sinn_ignorar(fila)`: helper que filtra un dict de fila excluyendo `_IGNORAR_DIFF`.
  - `_diff_valores(antes, despues)`: recorre cabecera y secciones (lista/dict), empareja filas 1:N por `uuid_registro`, emite `{ruta, tipo, antes, despues}`; ignora campos internos.
  - `_row_a_item(row, detalle)`: convierte una fila SQL en el dict de respuesta (parsea `campos_editados` a lista, calcula `cambios_detallados`, optionally incluye JSON crudo).
  - `_SEL_BASE`: SELECT reutilizable para ambas consultas.
  - `listar_ediciones_fuerza_mayor(db, uuid_edan_localidad, id_edan_localidad, id_usuario_editor, fecha_desde, fecha_hasta, campo, skip, limit, todos)`: COUNT + SELECT con filtros; orden `fecha_edicion DESC, id_edicion_fuerza_mayor DESC`.
  - `obtener_edicion_fuerza_mayor(db, id_edicion)`: SELECT de un ítem + `valores_anteriores`/`valores_nuevos`; 404 si no existe.
- `api/edan/router_v2_nuevas.py`:
  - Imports nuevos: `DataItemResponse`, `DataListResponse`, `EdicionFuerzaMayorOut`, `EdicionFuerzaMayorDetalleOut`.
  - `TAG_AUD = "EDAN > Auditoría Fuerza Mayor"` (tag jerárquico para Swagger).
  - `GET /edan/fuerza-mayor/ediciones`: `response_model=DataListResponse[EdicionFuerzaMayorOut]`, `limit/skip/todos` + 6 filtros.
  - `GET /edan/fuerza-mayor/ediciones/{id_edicion_fuerza_mayor}`: `response_model=DataItemResponse[EdicionFuerzaMayorDetalleOut]`, incluye JSON crudo.
  - Ambas rutas van **antes del catch-all `GET /{ref}`** para no ser capturadas.

### NUEVOS (documentación)
- `cambios_replicacion/EDAN_auditoria_fuerza_mayor_api_v292.md`: este handoff.

## 4. Migraciones
- **Sin migración nueva.** La API lee `edan.edan_localidades_edicion_fuerza_mayor` (tabla de la migración `v2.90.0`, ya aplicada en dev 2x). El gemelo necesita que `v2.90.0` esté aplicada.

## 5. Verificación
- `python -m py_compile api/edan/schemas_v2_nuevas.py api/edan/service_v2_nuevas.py api/edan/router_v2_nuevas.py api/main.py` → OK.
- Servicio `sinagersat-api.service` reiniciado; `active (running)`, 3 workers.
- `openapi.v2.json` expone ambas rutas (`/api/v2/edan/fuerza-mayor/ediciones` y `/ediciones/{id}`).
- Curl verificado:
  - `GET /ediciones?limit=2` → `total=6`, 2 ítems, `cambios_detallados` correcto (ej. `cabecera.total_poblacion_afectada: 350→320`).
  - `GET /ediciones?uuid_edan_localidad=bee3e546-…` → `total=1`.
  - `GET /ediciones?id_usuario_editor=2` → `total=6`.
  - `GET /ediciones?fecha_desde=2026-12-14` → `total=1`, solo id=17.
  - `GET /ediciones?campo=proteccion` → `total=2`.
  - `GET /ediciones?todos=true` → `items=6` (sin paginación).
  - `GET /ediciones/17` → 200 con `valores_anteriores` y `valores_nuevos` en detalle.
  - `GET /ediciones/9999` → 404.
  - Sin token → 401.
  - Rol 7 → `success=True`, `total=6` (mismos registros; sin filtro de scope).
  - Rol 6 → `success=True`, `total=6`.
