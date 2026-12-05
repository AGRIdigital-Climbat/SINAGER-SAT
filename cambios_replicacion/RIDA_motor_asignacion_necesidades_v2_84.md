# `rida` / ayuda humanitaria — Motor de Asignación por Necesidades v2.84.0

> Documento de handoff para replicar en el servidor gemelo. Referencia del uso:
> `MOTOR_ASIGNACION_NECESIDADES.md` (raíz del repo).

## 1. Contexto

- **Esquema(s) y módulo(s):** `rida` (tablas nuevas + ALTER a `rida.necesidad`),
  APIs en `api/ayuda_humanitaria` (nuevo grupo Swagger `RIDA > Asignación por
  Necesidades (v2.84)`), corrección en `api/almacenes` (cobertura).
- **Rama / commit base:** rama `actualizaciones`, base `28e3d72`.
- **Fecha:** 2026-12-05.

## 2. Objetivo y decisiones

**Objetivo.** Reemplazar en el flujo operativo el motor de kits por población
(`regla_calculo_kit` / `motor.py` v2.57–v2.61) con un motor **need-driven**
alineado a **Ley 602 Art. 5** (prioridad + vulnerables) y **DS 2342 Art. 19,
32.h, 61, 63, 67**: asignación contra stock real, por familia, priorizando
`necesidad.prioridad` (1 alta primero) con desempate por score de
vulnerabilidad desde empadronamiento; escalamiento multinivel
(MUNICIPAL→DEPARTAMENTAL→NACIONAL→OTRA_INSTANCIA); trazabilidad end-to-end;
reportes por localidad, consolidado para PECOSA y plan de abastecimiento con
logística (kg, m³, camiones estimados).

**Decisiones acordadas:**

- Fuente de verdad: `rida.necesidad` (registrada por familia en empadronamiento).
  No se autogenera demanda; `motor_necesidades` queda como pre-cargador opcional.
- **Sin reserva de stock.** `almacen_stock` solo baja al despachar
  (`SALIDA`/trigger). No se introdujo tabla de reserva (decisión explícita del
  usuario).
- Kit = **BOM por persona** (catálogo `cat_kit`/`cat_kit_detalle`). Opcional para
  el cálculo; la necesidad sigue apuntando a `cat_articulo`.
- Vulnerabilidad **refuerza** la prioridad (no la reemplaza): pesos configurables
  en `rida.parametro_prioridad` (semilla v2.84 con gestante/NNA/discapacidad/
  adulto mayor/lactante/enfermedad/NNA6-17/jefatura femenina).
- Multinivel: cada faltante genera `rida.solicitud_apoyo` al nivel inmediato
  superior, con detalle consolidado por artículo/destino.
- **Deprecado en uso operativo** (no eliminado): `motor.py`, `regla_calculo_kit`,
  `detalle_parametro_kit`, endpoints `/motor-calculo`, `/motor-calculo/preview`,
  `/reglas-calculo`, `/calculos`. Quedan para histórico/solo lectura; el workflow
  "determinacion" ya no debe apoyarse en ellos.
- Se corrigió `cobertura_necesidades_rida` (scopar stock por almacén o
  territorio + filtro opcional por prioridad). Se conservó el contrato del
  endpoint, sólo se agregaron parámetros opcionales.

## 3. Archivos

### NUEVOS

- `database/migrations/v2.84.0_asignacion_necesidades_kits.sql` — tablas del
  motor (`cat_kit`, `cat_kit_detalle`, `parametro_prioridad`,
  `plan_asignacion`, `plan_asignacion_detalle`, `solicitud_apoyo`,
  `solicitud_apoyo_detalle`), ALTER a `rida.necesidad` (`id_kit`,
  `personas_base`, `regla_calculo`), `UNIQUE(uuid_necesidad)` y semillas de
  `parametro_prioridad`.
- `despliegue/migraciones/v2.84.0_asignacion_necesidades_kits.sql` — espejo
  textual idéntico (verificado con `diff -q`).
- `api/ayuda_humanitaria/motor_asignacion.py` — motor puro (sin ORM write).
  Expone `ejecutar_asignacion(db, *, id_solicitud, id_evento_rida, filtros)`,
  `calcular_personas_base`, `score_vulnerabilidad_familia`.
- `cambios_replicacion/RIDA_motor_asignacion_necesidades_v2_84.md` — este
  documento.
- `MOTOR_ASIGNACION_NECESIDADES.md` (raíz) — guía operativa de las APIs nuevas
  (flujo, endpoints, ejemplos curl, reglas).

### MODIFICADOS

- `api/ayuda_humanitaria/router.py`:
  - Añadido `TAG_ASIGN = "RIDA > Asignación por Necesidades (v2.84)"`.
  - Import `AsignacionRequest, KitCreate, KitUpdate` desde `schemas`.
  - **Nuevas rutas** (todas bajo `TAG_ASIGN`, prefijo `/api/v2/ayuda-humanitaria`):
    `GET /kits`, `POST /kits`, `GET /kits/{id}`, `PUT /kits/{id}`,
    `POST /kits/{id}/calcular-familia/{id_familia}`,
    `GET /parametros-prioridad`, `POST /parametros-prioridad`,
    `PUT /parametros-prioridad/{id}`, `DELETE /parametros-prioridad/{id}`,
    `POST /expedientes/{id_solicitud}/asignacion/preview`,
    `POST /expedientes/{id_solicitud}/asignacion/confirmar`,
    `GET /expedientes/{id_solicitud}/asignacion/planes`,
    `GET /asignacion/planes/{id_plan}`,
    `DELETE /asignacion/planes/{id_plan}`,
    `GET /asignacion/planes/{id_plan}/consolidado`,
    `GET /asignacion/planes/{id_plan}/localidades`,
    `GET /asignacion/planes/{id_plan}/faltantes`,
    `GET /asignacion/solicitudes-apoyo`,
    `PUT /asignacion/solicitudes-apoyo/{id}`,
    `POST /expedientes/{id_solicitud}/plan-abastecimiento`.
  - `GET /kits` y `GET /asignacion/solicitudes-apoyo` siguen el skill
    `api-get-listados` (`limit/skip/todos`, filtros, ORDER DESC, total sin
    paginar). `GET /parametros-prioridad` es **catálogo**: completo, sin
    paginación.
  - Las rutas de config (`POST/PUT/DELETE /kits`, `POST/PUT/DELETE
    /parametros-prioridad`) usan `dependencies=[Depends(require_rol(1,2)))]`.

- `api/ayuda_humanitaria/service.py`:
  - Import `motor_asignacion`.
  - Nuevas funciones: `_get_evento_rida_de_solicitud`, `listar_kits`
    (paginada), `obtener_kit`, `crear_kit`, `actualizar_kit`,
    `calcular_necesidad_kit_familia`, `preview_asignacion_necesidades`,
    `confirmar_asignacion_necesidades`, `_persistir_plan`,
    `listar_planes_asignacion` (paginada), `obtener_plan_asignacion`,
    `anular_plan_asignacion`, `plan_consolidado`, `plan_por_localidad`,
    `plan_faltantes`, `listar_solicitudes_apoyo` (paginada),
    `actualizar_solicitud_apoyo`, `listar_parametros_prioridad` (catálogo
    completo), `crear_parametro_prioridad` (upsert),
    `actualizar_parametro_prioridad`, `desactivar_parametro_prioridad`,
    `plan_abastecimiento_rida`.
  - **No se tocaron** `ejecutar_motor_calculo`, `agrupar_calculados`,
    `preview_motor_necesidades`, `ejecutar_motor_necesidades` (quedan intactos
    para histórico).

- `api/ayuda_humanitaria/schemas.py`: añadidos `KitDetalleCreate`, `KitCreate`,
  `KitUpdate`, `AsignacionRequest`.

- `api/almacenes/service.py` (`cobertura_necesidades_rida`):
  - Nuevo filtro `id_almacen` (scope stock a ese almacén) y `desglosar_prioridad`
    (añade `n.prioridad` al GROUP BY/SELECT y ORDER por prioridad).
  - `disponible_total` se calcula con scope: si hay `id_almacen` usa ese, si no
    y hay `id_municipio`/departamento de usuario/param, usa `al.id_municipio`
    o `al.id_departamento`. Se corrigió el JOIN a `rida.almacen` (columna
    `estado = 'ACTIVO'`, no `activo = TRUE`).

- `api/almacenes/router.py` (ruta `GET /cobertura/necesidades-rida`): añadidos
  parámetros `id_almacen: int` y `desglosar_prioridad: bool` (defaults `None`
  y `False`). Contrato viejo intacto: mismos campos, ahora también pueden
  venir `prioridad` por fila cuando `desglosar_prioridad=true`.

### FUERA DEL REPO

- Servicio systemd `sinagersat-api.service`: reiniciado 3 veces durante el
  desarrollo. `ExecStart` y workers sin cambios (`uvicorn api.main:app
  --host 0.0.0.0 --port 8000 --workers 3`). No se modificó.

## 4. Migración

- **Nombre exacto:** `database/migrations/v2.84.0_asignacion_necesidades_kits.sql`.
- **Espejo:** `despliegue/migraciones/v2.84.0_asignacion_necesidades_kits.sql`
  (`diff -q` OK).
- **Idempotencia:** `IF NOT EXISTS` en `CREATE TABLE/INDEX`, `ON CONFLICT DO
  NOTHING` en semillas, `ADD COLUMN IF NOT EXISTS` en ALTER, bloques `DO $$`
  con chequeos previos para constraints. **Aplicada 2 veces en dev** sin
  error.
- **Comando:** `psql "$DATABASE_URL" -v ON_ERROR_STOP=1 -f database/migrations/v2.84.0_asignacion_necesidades_kits.sql`.
- **Orden relativo:** después de `v2.83.0_rida_cat_requisito_formulario_rida.sql`
  y antes de cualquier migración futura.

## 5. BD — objetos creados/alterados

### Nuevas tablas

- **`rida.cat_kit`**: `id_kit serial PK`, `codigo varchar(40)` UNIQUE
  (`uq_cat_kit_codigo`), `nombre varchar(150)`, `id_categoria_ayuda int FK NULL`,
  `objetivo varchar(20) DEFAULT 'POR_PERSONA'` (`POR_PERSONA|POR_FAMILIA`),
  `version int DEFAULT 1`, `base_normativa varchar(250)`, `activo bool DEFAULT
  TRUE`, `fecha_creacion/fecha_modificacion timestamp NOT NULL DEFAULT NOW()`.
- **`rida.cat_kit_detalle`**: `id_kit_detalle serial PK`, `id_kit int NOT NULL
  FK CASCADE`, `id_articulo int NOT NULL FK RESTRICT`, `cantidad_por_persona
  numeric(12,3) NOT NULL CHECK >=0`, `unidad varchar(30)`, `condicion varchar(30)
  NOT NULL DEFAULT 'TODOS'` (CHECK IN `TODOS|GESTANTE|LACTANTE|NNA_0_5|NNA_6_12|
  ADULTO_MAYOR|DISCAPACIDAD|SEXO_F|SEXO_M`), `activo bool DEFAULT TRUE`, UNIQUE
  `(id_kit, id_articulo, condicion)` (`uq_cat_kit_detalle`).
- **`rida.parametro_prioridad`**: `id_parametro serial PK`, `clave varchar(50)`
  UNIQUE (`uq_parametro_prioridad_clave`), `descripcion varchar(200)`, `peso int
  NOT NULL DEFAULT 0`, `activo bool DEFAULT TRUE`, `fecha_creacion timestamp`.
  Semilla: `GESTANTE=30, NNA_0_5=25, DISCAPACIDAD=25, ADULTO_MAYOR=20,
  LACTANTE=15, ENFERMEDAD_CRONICA=15, NNA_6_17=10, JEFE_HOGAR_FEM=10`.
- **`rida.plan_asignacion`**: `id_plan uuid PK DEFAULT gen_random_uuid()`,
  `id_solicitud bigint NOT NULL FK CASCADE`, `id_evento_rida int FK SET NULL`,
  `modo varchar(20)` (`preview|confirmado`), `estado varchar(20) DEFAULT
  'vigente'` (`vigente|reemplazado|anulado`), `alcance jsonb DEFAULT '{}'`,
  `total_necesidades int`, `total_familias int`, `total_requerido
  numeric(14,3)`, `total_asignado numeric(14,3)`, `total_faltante numeric(14,3)`,
  `id_usuario int FK NULL`, `fecha_creacion timestamp`. Índices
  `idx_plan_asig_solicitud`, `idx_plan_asig_evento`.
- **`rida.plan_asignacion_detalle`**: `id_plan_detalle bigserial PK`, `id_plan
  uuid NOT NULL FK CASCADE`, `id_necesidad int FK SET NULL`, `id_familia int FK
  SET NULL`, `id_edan_localidad int` (sin FK, EDAN es cross-schema),
  `localidad varchar(200)`, `id_articulo int NOT NULL FK`, `id_kit int FK SET
  NULL`, `prioridad_necesidad smallint`, `score_vulnerabilidad int DEFAULT 0`,
  `personas_base int`, `requerido/atendido_previo/brecha/asignado/faltante
  numeric(14,3) DEFAULT 0`, `id_almacen int FK SET NULL`, `nivel_origen
  varchar(30) DEFAULT 'MUNICIPAL'` (CHECK `MUNICIPAL|DEPARTAMENTAL|NACIONAL|
  OTRA_INSTANCIA|SIN_COBERTURA`), `estado_linea varchar(20) DEFAULT 'PENDIENTE'`
  (CHECK `PENDIENTE|ASIGNADA|PARCIAL|FALTANTE|EN_DESPACHO|DESPACHADA|ENTREGADA|
  ANULADA`), `id_entrega int FK SET NULL`, `id_entrega_detalle int FK SET NULL`
  → `rida.entrega_detalle(id_detalle)`, `motivo_faltante text`,
  `fecha_creacion timestamp`. Índices por `id_plan`, `id_necesidad`,
  `id_familia`, `id_edan_localidad`, `prioridad_necesidad`.
- **`rida.solicitud_apoyo`**: `id_solicitud_apoyo bigserial PK`, `id_plan uuid FK
  SET NULL`, `id_solicitud bigint FK SET NULL`, `id_evento_rida int FK SET NULL`,
  `nivel_origen varchar(30) NOT NULL`, `nivel_destino varchar(30) NOT NULL`,
  `id_departamento_origen int`, `id_municipio_origen int`, `estado varchar(20)
  DEFAULT 'PENDIENTE'` (CHECK `PENDIENTE|ENVIADA|ATENDIDA|RECHAZADA|CANCELADA`),
  `motivo text`, `id_usuario int FK NULL`, `fecha_creacion timestamp`,
  `fecha_atencion timestamp`. Índice `idx_sol_apoyo_plan`.
- **`rida.solicitud_apoyo_detalle`**: `id_detalle bigserial PK`,
  `id_solicitud_apoyo bigint NOT NULL FK CASCADE`, `id_articulo int NOT NULL FK`,
  `cantidad_faltante numeric(14,3) DEFAULT 0`, `prioridad_maxima smallint`,
  `familias_afectadas int DEFAULT 0`, `localidad_resumen text`.

### Columnas alteradas en `rida.necesidad`

- `id_kit integer REFERENCES rida.cat_kit(id_kit) ON DELETE SET NULL` (nuevo).
- `personas_base integer` (nuevo, nº de integrantes elegibles usado para
  calcular).
- `regla_calculo varchar(80)` (nuevo, código de regla de origen si aplica).
- `uq_necesidad_uuid UNIQUE (uuid_necesidad) WHERE uuid_necesidad IS NOT NULL`
  (nuevo, refuerza idempotencia de sync offline).

### NO alteradas / no tocadas

- `rida.regla_calculo_kit`, `rida.detalle_parametro_kit`,
  `rida.ejecucion_calculo(_detalle)`, `rida.regla_necesidad`,
  `rida.solicitud_articulo`, `rida.almacen_stock`, `rida.almacen_movimiento`,
  `rida.entrega`, `rida.entrega_detalle`, `rida.entrega_beneficiario`,
  `rida.acta_entrega`. Sin cambios.

## 6. APIs y esquemas

Prefijo: `/api/v2/ayuda-humanitaria` (montado en `api/main.py`). Autenticación:
`Depends(module_permiso("RIDA"))` heredado del router + `get_current_user`.
**Nuevos** (tag `RIDA > Asignación por Necesidades (v2.84)`):

| Método | Ruta | Auth extra | Body / Query | Devuelve |
|---|---|---|---|---|
| GET | `/kits` | rol cualquier con RIDA.READ | `limit(≤500),skip,todos,id_categoria_ayuda,objetivo,q,activo` | `data:[{...kit, categoria, detalles:[...]}], total` |
| POST | `/kits` | roles **1/2** | `KitCreate` | `data: kit` (201; 409 si código existe) |
| GET | `/kits/{id_kit}` | RIDA.READ | – | `data: kit con detalles` |
| PUT | `/kits/{id_kit}` | roles **1/2** | `KitUpdate` (reemplaza detalles) | `data: kit` |
| POST | `/kits/{id_kit}/calcular-familia/{id_familia}` | RIDA.READ | – | `{kit,objetivo,personas_base_familia,detalle:[{articulo,condicion,cantidad_por_persona,personas_elegibles,cantidad_sugerida}]}` |
| GET | `/parametros-prioridad` | RIDA.READ | `solo_activos:bool=False` (catálogo → **sin paginar**) | `data:[{clave,descripcion,peso,activo}], total=len(data)` |
| POST | `/parametros-prioridad` | roles **1/2** | `{clave,descripcion?,peso,activo?}` | `data: param` (upsert por clave) |
| PUT | `/parametros-prioridad/{id_parametro}` | roles **1/2** | al menos uno de `descripcion/peso/activo` | `data: param` |
| DELETE | `/parametros-prioridad/{id_parametro}` | roles **1/2** | – | borrado lógico (`activo=FALSE`) |
| POST | `/expedientes/{id_solicitud}/asignacion/preview` | RIDA.READ + scope | `AsignacionRequest` (todos opcionales) | `{modo:'preview',parametros,totales,consolidado,por_localidad,solicitudes_apoyo,detalle}` |
| POST | `/expedientes/{id_solicitud}/asignacion/confirmar` | RIDA.UPDATE + scope | `AsignacionRequest` | lo del preview + `{id_plan UUID, modo:'confirmado'}`; planes previos pasan a `reemplazado`; genera `solicitud_apoyo` PENDIENTE |
| GET | `/expedientes/{id_solicitud}/asignacion/planes` | RIDA.READ + scope | `limit(≤500),skip,todos,modo,estado,fecha_desde,fecha_hasta` | `data:[{...plan, usuario}], total` |
| GET | `/asignacion/planes/{id_plan}` | RIDA.READ | – | `{...plan, detalle:[...], solicitudes_apoyo:[{...,detalle:[...]}]}` |
| DELETE | `/asignacion/planes/{id_plan}` | RIDA.UPDATE | – | `{...plan, estado:'anulado'}`; apoyos PENDIENTE→CANCELADA |
| GET | `/asignacion/planes/{id_plan}/consolidado` | RIDA.READ | – | `data:[{articulo,unidad,almacen,nivel_origen,requerido,asignado,faltante,familias,localidades,peso_total_kg,volumen_total_m3,prioridad_maxima}]` |
| GET | `/asignacion/planes/{id_plan}/localidades` | RIDA.READ | – | `data:[{id_edan_localidad,localidad,familias,personas_base,requerido,asignado,faltante,peso_kg,volumen_m3,prioridad_maxima,score_max}]` |
| GET | `/asignacion/planes/{id_plan}/faltantes` | RIDA.READ | – | sólo líneas con `faltante > 0` |
| GET | `/asignacion/solicitudes-apoyo` | RIDA.READ | `limit,skip,todos,id_plan,id_evento_rida,id_solicitud,estado,nivel_origen,nivel_destino,fecha_desde,fecha_hasta` | `data:[{...apoyo, codigo_rida, solicitante, n_articulos, cantidad_total, detalle:[{articulo,unidad_de_medida,cantidad_faltante,prioridad_maxima,familias_afectadas,localidad_resumen}]}], total` |
| PUT | `/asignacion/solicitudes-apoyo/{id}` | RIDA.UPDATE | `{estado}` (uno de `PENDIENTE/ENVIADA/ATENDIDA/RECHAZADA/CANCELADA`) | `data: solicitud_apoyo` |
| POST | `/expedientes/{id_solicitud}/plan-abastecimiento` | RIDA.READ + scope | `AsignacionRequest` | `{evento, parametros, totales, consolidado, por_localidad, solicitudes_apoyo, detalle, estimacion_logistica:{peso_total_kg, volumen_total_m3, camiones_estimados_por_peso_3_5t, camiones_estimados_por_volumen_20m3, camiones_estimados_recomendados, familias_total, nota}, pasos_operativos:[...]}` |

### Cobertura (modificada, contrato compatible)

`GET /api/v2/almacenes/cobertura/necesidades-rida`
- Añadidos `id_almacen:int=NULL` (scopar stock) y `desglosar_prioridad:bool=False`.
- `disponible_total` ya no suma todo el stock nacional: respeta almacén /
  municipio / departamento (según lo que pase por params o el scope del
  usuario).

### Ejemplo real capturado (dev, 2026-12-05, rol 6)

`POST /expedientes/2/asignacion/preview`:
```json
{
  "modo": "preview",
  "totales": {"lineas":21,"familias":7,"requerido":67.0,"asignado":38.0,
              "faltante":22.0,"cobertura_pct":56.72,
              "peso_total_kg":0.0,"volumen_total_m3":0.0},
  "por_localidad": [
    {"id_edan_localidad":325644,"localidad":"Barrio Nueva Jerusalén",
     "familias":3,"personas_base":11,"requerido":19.0,"asignado":6.0,
     "faltante":13.0,"prioridad_maxima":1},
    {"id_edan_localidad":325645,"localidad":"Zona Los Pinos",
     "familias":2,"personas_base":6,"requerido":19.0,"asignado":9.0,
     "faltante":5.0,"prioridad_maxima":1},
    {"id_edan_localidad":325643,"localidad":"Comunidad San Miguel",
     "familias":2,"personas_base":9,"requerido":29.0,"asignado":23.0,
     "faltante":4.0,"prioridad_maxima":1}
  ],
  "solicitudes_apoyo": [
    {"nivel_origen":"MUNICIPAL","nivel_destino":"DEPARTAMENTAL",
     "id_articulo":26,"articulo":"Frazada","cantidad_faltante":3.0,
     "prioridad_maxima":1,"localidades":["Zona Los Pinos"],"familias_afectadas":1}
  ],
  "detalle": [
    {"id_necesidad":40,"id_familia":29,"localidad":"Comunidad San Miguel",
     "articulo":"Fideo","prioridad_necesidad":1,"score_vulnerabilidad":140,
     "personas_base":6,"requerido":10.0,"asignado":10.0,"faltante":0.0,
     "almacen":"Almacen UGR","nivel_origen":"MUNICIPAL","estado_linea":"ASIGNADA"}
  ]
}
```

`GET /asignacion/solicitudes-apoyo?estado=PENDIENTE` → `{total:20, data:[...10
apoyos del plan + 10 previos...]}`.

`PUT /asignacion/solicitudes-apoyo/16 {"estado":"ENVIADA"}` → `data.estado=
ENVIADA`.

### Códigos de error observados (dev, curl real)

| HTTP | Detail literal | Cuándo |
|---|---|---|
| 403 | `Rol 6 no autorizado. Roles permitidos: (1, 2)` | POST/PUT/DELETE `/kits` o `/parametros-prioridad` con rol ≠ 1/2 |
| 404 | `Kit no encontrado` | `GET/PUT /kits/{id}` id inexistente |
| 404 | `Solicitud no encontrada` | `_sol_or_404` (ruta del expediente) |
| 404 | `Plan de asignación no encontrado` | `GET/DELETE /asignacion/planes/{id}` id inválido |
| 404 | `Solicitud de apoyo no encontrada` | PUT apoyo id inexistente |
| 409 | `Ya existe un kit con codigo <C>` | POST /kits duplicado |
| 409 | `Plan ya no está vigente (estado=reemplazado)` | DELETE /asignacion/planes/{id} |
| 422 | `Nada que actualizar` | PUT /parametros-prioridad/{id} body vacío |
| 422 | `estado requerido` | PUT apoyo sin `estado` |
| 422 | `estado inválido` | apoyo estado fuera del enum |
| 401 | `Token inválido o expirado` | Sin sesión |

### Contratos que NO cambian

- `POST /expedientes/{id}/motor-calculo[/preview]` (deprecated pero no roto).
- `GET/POST/PUT/DELETE /reglas-calculo[...]` (deprecated pero no roto).
- `POST /expedientes/{id}/motor-necesidades[/preview]`.
- `GET /api/v2/almacenes/reportes/*` y toda la ruta de NEA/PECOSA/entrega.
- Workflow `AYUDA_HUMANITARIA` (`api/motor_aprobacion`).

## 7. Config / entorno

- **No** se añadieron variables de `.env` nuevas. No se tocó `requirements.txt`.

## 8. Servicios / procesos

- **`sinagersat-api.service`** — reiniciado 3x durante pruebas (post-migración,
  post-fix `codigo_expediente`, post-fix `desglosar_prioridad`). Sin cambios en
  el unit. Estado esperado tras replicar: `active (running)`, 3 workers
  escuchando en `0.0.0.0:8000`.

## 9. Replicación en el gemelo

0. **Respaldo:** `bash despliegue/scripts/generar_dump.sh` (o `pg_dump -Fc
   -U sinagersat db_sinagersat -f despliegue/dump/...`) y confirmar archivo en
   `despliegue/dump/`.
1. `git fetch origin actualizaciones && git pull --ff-only origin actualizaciones`
   (o `git cherry-pick <commit>` si sólo se quiere este paquete).
2. **Sin `pip install`**: no se añadieron dependencias.
3. Aplicar migración:
   ```bash
   psql "$DATABASE_URL" -v ON_ERROR_STOP=1 -f database/migrations/v2.84.0_asignacion_necesidades_kits.sql
   ```
   Confirmar salida con `NOTICE 'IDEMPOTENT OK v2.84.0 asignacion_necesidades_kits'` (implícito: no lanza error y crea las tablas). Repetir una 2ª vez → sin error.
4. `sudo systemctl restart sinagersat-api.service && sleep 5`.
5. Verificar `curl -s http://localhost:8000/health` → `{"status":"ok"}`.

## 10. Verificación (en el gemelo, post-replicación)

### SQL esperado

```sql
-- tablas nuevas presentes
SELECT to_regclass('rida.cat_kit'), to_regclass('rida.cat_kit_detalle'),
       to_regclass('rida.parametro_prioridad'),
       to_regclass('rida.plan_asignacion'), to_regclass('rida.plan_asignacion_detalle'),
       to_regclass('rida.solicitud_apoyo'), to_regclass('rida.solicitud_apoyo_detalle');
-- 7 valores no nulos

-- semillas
SELECT count(*) FROM rida.parametro_prioridad; -- 8 (una por clave Ley 602 art.5.7)

-- columnas en necesidad
SELECT column_name FROM information_schema.columns
WHERE table_schema='rida' AND table_name='necesidad'
  AND column_name IN ('id_kit','personas_base','regla_calculo'); -- 3 filas
```

### curl esperado (con token rol 1 o 2; ejemplo con admin rol 1)

```bash
BASE=http://localhost:8000/api/v2
TOKEN=$(curl -s -X POST -H "Content-Type: application/json" \
  -d '{"usuario":"admin","contrasena":"<PWD>"}' $BASE/auth/login | jq -r .data.access_token)
B="Authorization: Bearer $TOKEN"

curl -s -o /dev/null -w "%{http_code}\n" -H "$B" $BASE/ayuda-humanitaria/kits?todos=true
# 200
curl -s -H "$B" $BASE/ayuda-humanitaria/parametros-prioridad | jq '.data | length'
# 8 (mínimo)
curl -s -o /dev/null -w "%{http_code}\n" -H "$B" \
  "$BASE/ayuda-humanitaria/expedientes/2/asignacion/planes"
# 200
```

### Regresión (no deben romperse)

- `POST /expedientes/{id}/motor-calculo` sigue respondiendo (deprecated).
- `GET /almacenes/cobertura/necesidades-rida?id_evento_rida=...` sin parámetros
  nuevos responde como antes (sin campo `prioridad` en la salida).
- `GET /rida/necesidades/familias/{id}/necesidades` intacto.
- `POST /almacenes/{id}/entradas` y `/entregas` intactos.

### Resultados reales observados en el servidor origen (dev 2026-12-05)

- `POST /expedientes/2/asignacion/preview` (id_solicitud=2, id_evento_rida=15) →
  21 líneas, 7 familias, requerido 67.0, asignado 38.0, faltante 22.0, cobertura
  **56.72 %**.
- `POST /expedientes/2/asignacion/confirmar` → `id_plan` UUID persistido; 10
  `solicitud_apoyo` PENDIENTE generadas; plan anterior pasó a `reemplazado`.
- `GET /asignacion/solicitudes-apoyo?id_plan=<uuid>` → 10 filas con `detalle`
  (1 artículo por solicitud en este dataset).
- `DELETE /asignacion/planes/<uuid>` → estado `anulado`; apoyos PENDIENTE→
  CANCELADA.
- `GET /kits/{id_kit}/calcular-familia/{id_familia}` → para `id_kit=3, id_familia=29`
  devuelve `personas_base_familia=6`, 3 artículos con `cantidad_sugerida = 6/3/1.5`.
- Cobertura con `desglosar_prioridad=true&id_almacen=7` devuelve líneas con
  `prioridad=1,2,3` y `disponible_total` sólo del almacén 7 (municipal).
- API con `--workers 3`, 3 subprocess, puerto 8000, `Application startup
  complete` en journal.

## 11. Notas / pendientes / rollback

### Compatibilidad

- El workflow `AYUDA_HUMANITARIA` **no se modificó**. El nivel `determinacion`
  sigue sin gate estricto contra este motor. **Pendiente**: alinear el gate a
  "tiene plan vigente" (hoy el gate sigue leyendo `solicitud_articulo`, que el
  nuevo motor no alimenta). Por ahora, operación manual: confirmar el plan y
  luego crear el `solicitud_articulo` a mano si el flujo exige ese gate, o usar
  la PECOSA directamente desde el consolidado.
- **No se reserva stock** (decisión del usuario). Si dos solicitudes se
  confirman en paralelo pueden asignar el mismo stock; al despachar, la
  segunda fallará (trigger) y se re-planifica. A futuro: flag `compromiso` en
  `plan_asignacion` o tabla `stock_comprometido` (pendiente).

### Pendientes explícitos (marcados)

- PENDIENTE: endpoint `POST /expedientes/{id}/ordenes-despacho/generar-desde-plan`
  que cree PECOSA automáticamente desde `plan_asignacion.consolidado` por
  almacén. Hoy se arma leyendo el consolidado y llamando `POST
  /almacenes/{id_almacen}/entregas` con `serie`.
- PENDIENTE: cerrar `necesidad.estado=true` automáticamente cuando la brecha
  llegue a 0 tras el acta.
- PENDIENTE: gate "determinacion" del workflow → exigir `plan_asignacion`
  vigente.
- PENDIENTE: `cat_kit.cantidad_por_unidad` para unidades no-persona
  (`POR_FAMILIA`); hoy el motor sólo consume `cantidad_por_persona`.
- PENDIENTE: umbrales de camiones/volumen (hoy 3.5 t / 20 m³ hardcoded en
  `plan_abastecimiento_rida`).

### Limitaciones conocidas

- El score de vulnerabilidad usa los campos existentes del empadronamiento
  (gestante/lactante/edad/discapacidad/enfermedad/es_jefe+sexo). Si el
  formulario no carga `fecha_nacimiento`, el miembro no suma para NNA/adulto
  mayor.
- `entrega_beneficiario` es la fuente de `atendido_previo`. Si un despacho se
  registró pero el beneficiario no se individualizó (sin fila en
  `entrega_beneficiario`), el atendido no se descuenta → puede sobre-asignar.
- Cobertura con `id_almacen` no propaga el filtro al scope geográfico del
  usuario no-admin; se recomienda combinar `id_almacen` + `id_municipio` o
  `id_departamento` en usuarios regionales.

### Rollback

La migración no tiene `DROP`. Para revertir en gemelo:
```sql
DROP TABLE IF EXISTS rida.solicitud_apoyo_detalle CASCADE;
DROP TABLE IF EXISTS rida.solicitud_apoyo CASCADE;
DROP TABLE IF EXISTS rida.plan_asignacion_detalle CASCADE;
DROP TABLE IF EXISTS rida.plan_asignacion CASCADE;
DROP TABLE IF EXISTS rida.parametro_prioridad CASCADE;
DROP TABLE IF EXISTS rida.cat_kit_detalle CASCADE;
DROP TABLE IF EXISTS rida.cat_kit CASCADE;
ALTER TABLE rida.necesidad DROP COLUMN IF EXISTS id_kit,
  DROP COLUMN IF EXISTS personas_base,
  DROP COLUMN IF EXISTS regla_calculo;
DROP INDEX IF EXISTS rida.uq_necesidad_uuid;
```
Revertir código: `git revert` del commit correspondiente (no toca las
migraciones anteriores).
