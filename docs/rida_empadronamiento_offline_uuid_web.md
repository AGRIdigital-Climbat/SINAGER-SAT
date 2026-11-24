# RIDA empadronamiento (web, APIs v2): UUID offline independiente del código visible

> **Audiencia:** frontend web (y móvil) que consume APIs RIDA.  
> **Cambios de servidor:** migración `v2.68.0_rida_uuid_offline_empadronamiento.sql` + API (`api/rida/*`, `api/rida/necesidades/*`). El formulario **sigue anclado a EDAN** (`id_edan_localidad`).

## 1. Regla de negocio (flujo online/offline)
1. **Habilitación = online obligatorio (con internet).** Se crea/obtiene el formulario RIDA asociado a la localidad EDAN (`id_edan_localidad`, UNIQUE). Sin habilitación no hay `id_formulario` válido para empadronar.
2. **Post-habilitación = online u offline.** Registro/edición de **familias, integrantes, ubicaciones y necesidades** debe funcionar sin internet y sincronizar después.

**Requisito web/app:** tras habilitar, descargar y cachear localmente el/los formularios habilitados de la localidad/EDAN (`id_formulario`, `id_edan_localidad`, `id_edan`, estado) y catálogos necesarios antes de operar sin conexión.

## 2. Identidad dual (no se migra/elimina el código visible)
Por cada entidad sincronizable se agregan **dos identificadores** (patrón EDAN):

| Entidad (tabla) | ID servidor (PK) | UUID estable sync (NUEVO, técnico) | Código visible (se conserva) | Vínculo padre |
|---|---:|---|---|---|
| Formulario (`rida.formulario_rida`) | `id_formulario` | — (anclado) | — | `id_edan_localidad` (UNIQUE, online) |
| Familia (`rida.familia`) | `id_familia` | `uuid_familia` | `id_familia_off` | `id_formulario`, `id_edan_localidad` |
| Integrante (`rida.integrante`) | `id_integrante` | `uuid_integrante` | `id_integrante_off` | `id_familia` |
| Ubicación (`rida.ubicacion_familia`) | `id_ubicacion_familia` | `uuid_ubicacion` | `id_ubicacion_off` | `id_familia` |
| Necesidad (`rida.necesidad`) | `id_necesidad` | `uuid_necesidad` | `id_necesidad_off` | `id_familia` (formulario derivado) |

- `uuid_*`: **tipo UUID, UNIQUE, NOT NULL, inmutable** en BD. Es la **clave de idempotencia/sync**. El cliente lo genera **una sola vez** al crear el registro local y **nunca lo regenera** (ni en reintentos). Reintentar el mismo UUID no duplica.
- `*_off`: **código legible para UI** (el “código bonito”), se conserva y sigue aceptándose por compatibilidad. Ya no es la garantía de unicidad de sync.
- El formulario no recibe UUID propio: su ancla offline es `id_edan_localidad` resuelto en habilitación.

## 3. Contrato de APIs (cambios aditivos)

**Envelopes** (sin cambio): `SuccessResponse` `{success,message,data,total?}` / `DataItemResponse` / `DataListResponse` / `MessageResponse`. Auth: JWT + `module_permiso("RIDA")`; escritura roles `(1,2,6,7)` según endpoint.

### 3.1 Empadronamiento (`/api/v2/rida/empadronamiento`)
- **POST `/formularios`** (201): body `FormularioRidaCreate {id_edan_localidad, id_edan?, id_estado?}`. Requiere EDAN aprobado; `id_edan_localidad` UNIQUE. **Online**.
- **GET `/formularios`, `/formularios/mis`, `/formularios/{id}`**: respuesta `FormularioRidaResponse` (incluye `id_formulario`, `id_edan_localidad`, `familias[]` anidadas). Cachear tras habilitar.
- **Familias** — `POST /formularios/{id_formulario}/familias` (201), `PUT /familias/{id_familia}`, `GET`:
  - Request acepta `uuid_familia` (recomendado) + `id_familia_off` (legible/compat) + campos (`id_edan_localidad`, `id_necesidad`, `observacion`). `id_formulario` por ruta o payload.
  - Response `FamiliaResponse` incluye `id_familia`, **`uuid_familia`**, `id_familia_off`, `id_formulario`, `id_edan_localidad`, timestamps, `integrantes[]`, `ubicaciones[]`.
  - Create/upsert idempotente por `uuid_familia` (preferido) o `id_familia_off` (compat).
- **Integrantes** — `POST /familias/{id_familia}/integrantes` (201), `PUT/GET/DELETE /integrantes/{id}`:
  - Request acepta `uuid_integrante` + `id_integrante_off` + datos persona/vulnerabilidad (`sexo M/F`, `fecha_nacimiento`, `tipo_documento/numero_documento`, `id_parentesco`, `es_jefe`, `gestante_semanas 0..45`, `lactante_meses 0..36`, `id_discapacidad`, `id_enfermedad`, `telefono`, `nombre`, `apellido`).
  - Response incluye `id_integrante`, **`uuid_integrante`**, `id_familia`, **`uuid_familia`**, `id_integrante_off`, nombres de catálogos, timestamps.
  - **Anti-duplicado persona (regla de negocio, distinta de sync):** índice/validación `idx_integrante_unico_persona` (tipo+num doc, nombre, apellido, fecha_nac) puede rechazar (400) si es la *misma persona* aunque el UUID difiera.
- **Ubicaciones** — `POST /familias/{id_familia}/ubicaciones` (201), `PUT/GET/DELETE /ubicaciones/{id}`:
  - Request acepta `uuid_ubicacion` + `id_ubicacion_off` + `coordenada_lat/lon`, `id_cat_tipo_albergue`.
  - Response incluye `id_ubicacion_familia`, **`uuid_ubicacion`**, `id_ubicacion_off`, `id_familia`, coords, tipo, timestamps.
- **Sync batch** — `POST /empadronamiento/sync` (lote, nunca falla completo):
  - Body `EmpadronamientoSyncIn {formularios[], familias[], integrantes[], ubicaciones[]}`.
  - Claves idempotentes: `uuid_familia|uuid_integrante|uuid_ubicacion` (preferidas) y/o `*_off` (compat). Formulario por `id_edan_localidad`.
  - Vínculos en payload: `IntegranteNested/UbicacionFamiliaNested` aceptan `uuid_familia` (preferido) o `id_familia_off` para resolver `id_familia`; familias pueden llegar con `id_edan_localidad` para resolver `id_formulario`.
  - Orden de procesamiento: **formularios → familias → integrantes → ubicaciones**.
  - Respuesta `data`: `{formularios[], familias[], integrantes[], ubicaciones[], errores[]}`. Cada ítem aplicado incluye `aplicado`, `data` y mapeos **uuid/off → id servidor** (`uuid_familia/id_familia`, `uuid_integrante/id_integrante`, `uuid_ubicacion/id_ubicacion_familia`). `errores[]`: `{tipo,id,aplicado:false,detalle}`. **Reintento del mismo UUID es seguro** (no duplica).

### 3.2 Necesidades (`/api/v2/rida/necesidades`)
- **POST** `/formularios/{id}/necesidades` o `/familias/{id}/necesidades` (201), `PUT/GET/DELETE /necesidades/{id}`:
  - Request `NecesidadCreate`: `uuid_necesidad` + `id_necesidad_off` + `id_familia` (obligatorio), `id_categoria_ayuda`, `id_articulo?`, `cantidad?`, `prioridad 1-3`, `estado bool` (`id_formulario` solo validación, no se persiste).
  - Response `NecesidadResponse` incluye `id_necesidad`, **`uuid_necesidad`**, `id_familia`, **`uuid_familia`**, `id_formulario` (derivado), `id_necesidad_off`, `fuente (manual|motor)`, `id_regla`, `unidad_de_medida` (del artículo), geo/localidad derivada, timestamps.
- **Sync batch** — `POST /necesidades/sync`:
  - Body `{necesidades:[{uuid_necesidad?, id_necesidad_off?, id_familia?, uuid_familia?, id_familia_off?, id_articulo?, id_categoria_ayuda?, cantidad?, prioridad?, estado?}]}`.
  - Idempotente por `uuid_necesidad` (preferido) o `id_necesidad_off`; resuelve familia por `uuid_familia` (preferido) → `id_familia_off` → `id_familia`.
  - Respuesta `data`: `{necesidades:[{uuid_necesidad,id_necesidad_off,id_necesidad,aplicado,operacion:CREATE|UPDATE}], errores:[{uuid_necesidad,id_necesidad_off,error,aplicado:false}]}`. No falla el lote completo.

## 4. Guía de implementación web (offline-first)
1. **Online (habilitación):** crear/consultar formulario por `id_edan_localidad`; persistir `id_formulario` + `id_edan_localidad` en store local.
2. **Crear offline:** por registro nuevo generar `crypto.randomUUID()` → asignar a `uuid_familia|uuid_integrante|uuid_ubicacion|uuid_necesidad` y conservarlo siempre. Mantener/mostrar `*_off` como código legible si la UX lo requiere (opcional). Vincular hijos por `uuid_familia` local.
3. **Cola local:** encolar operaciones pendientes (upsert por uuid). Al reconectar, enviar por batch respetando orden y dependencias (familia antes que integrante/ubicación/necesidad de esa familia).
4. **Reconciliación:** al recibir respuesta, guardar mapeo `uuid ↔ id_servidor` devuelto y marcar ítems aplicados; reintentar solo `errores[]` (mismo UUID → idempotente).
5. **No regenerar UUIDs** en reintento. **No depender** de `id_*` servidor para crear offline.
6. **Duplicados de persona:** distinguir “reintento del mismo registro” (mismo `uuid_integrante`, idempotente) de “misma persona distinta entrada” (puede chocar con validación de persona/`idx_integrante_unico_persona`).
7. **Edición/eliminación offline:** hoy la sync expuesta es upsert/push (y DELETE es por endpoints online). Para soporte completo tipo EDAN (LWW, borrados/tombstones, `sync/pull` incremental) se requiere la fase de convergencia indicada en §6.

## 5. Ejemplos (JSON)

**Crear familia (online u offline, idempotente):**
```json
POST /api/v2/rida/empadronamiento/formularios/{id_formulario}/familias
{
  "uuid_familia": "8f1b7f3a-6f5f-4d2b-9b1b-1e2d3c4b5a6f",
  "id_familia_off": "FAM-001",          // código visible opcional/compat
  "id_formulario": 123,
  "id_edan_localidad": 456,
  "observacion": "..."
}
```

**Sync batch empadronamiento:**
```json
POST /api/v2/rida/empadronamiento/sync
{
  "formularios": [],
  "familias": [{"uuid_familia":"...","id_familia_off":"FAM-001","id_edan_localidad":456}],
  "integrantes": [{"uuid_integrante":"...","uuid_familia":"...","id_familia_off":"FAM-001","nombre":"Ana","apellido":"P.","sexo":"F"}],
  "ubicaciones": [{"uuid_ubicacion":"...","uuid_familia":"...","coordenada_lat":-16.5,"coordenada_lon":-68.1}]
}
```

**Sync necesidades:**
```json
POST /api/v2/rida/necesidades/sync
{
  "necesidades": [
    {"uuid_necesidad":"...","uuid_familia":"...","id_categoria_ayuda":1,"id_articulo":10,"cantidad":2,"prioridad":1,"estado":false}
  ]
}
```

## 6. Limitaciones actuales y evolución recomendada
- **Aún sin convergencia completa tipo EDAN:** no hay `sync/pull` incremental ni watermark/ack, ni LWW/conflicto por ítem reportado, ni tombstones/borrado offline en RIDA. El push actual es upsert por UUID y sobrescribe el registro encontrado (sin resolver “gana el más reciente” por timestamp del dato). Plan siguiente: versionado/`fecha_modificacion` efectiva para LWW o conflicto, pull incremental y borrados propagables.
- **Formulario** sigue dependiendo de habilitación online por `id_edan_localidad` (decisión confirmada).
- **Compatibilidad:** `*_off` se mantiene para UI y clientes legados; preferir `uuid_*` en todo cliente nuevo.
