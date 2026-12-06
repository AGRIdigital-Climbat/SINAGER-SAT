# `rida` / ayuda humanitaria — Motor UNICO v2.85.0 (kits geográficos + reportes por RIDA/localidad)

> **Reemplaza el uso operativo de los motores v2.57 y v2.61** (archivos, tablas y
> endpoints eliminados). Guía de uso: `MOTOR_ASIGNACION_NECESIDADES.md` (raíz).
> Se aplica SOBRE el paquete v2.84.0 (debe estar previamente en el gemelo).

## 1. Contexto

- **Esquemas y módulos afectados**: `rida` (tablas nuevas y DROP), `api/ayuda_humanitaria`
  (reescrito), `api/almacenes` (despachar_pecosa marca plan), `api/motor_aprobacion`
  (gate nuevo), `api/rida/necesidades` (quita `id_regla_necesidad`),
  `api/rida/solicitudes` (`_tiene_calculo_persistido` lee plan).
- **Rama**: `actualizaciones`. Base del paquete v2.84: `b73f8a6`.
- **Fecha**: 2026-12-05.
- **Dependencias**: v2.84.0 (tablas `cat_kit`, `plan_asignacion*`, `solicitud_apoyo*`,
  `parametro_prioridad`, `necesidad.id_kit/personas_base/regla_calculo`).
- **v2.85.1** (hotfix sin migración, se aplica sobre v2.85.0): sync unificado
  de necesidades en `POST /rida/empadronamiento/sync` + campo `prioridad_por_perfil`
  en `POST /kits/calcular-necesidades`.

## 2. Objetivo y decisiones

**Objetivo**: un solo motor, con 2 etapas y 2 reportes. Fuente de verdad =
`rida.necesidad`, que a su vez **se genera** desde `cat_kit` × empadronamiento
(familias + integrantes con condiciones). Kits geográficos: un altiplano no
recibe lo mismo que un chaco. Salida encabezada por **RIDA → localidad →
{artículo, perfil vulnerable, prioridad}**.

**Decisiones acordadas**:

1. **A3** en alcance de kits: `MUNICIPAL | DEPARTAMENTAL | ZONA | NACIONAL` + FKs.
2. `cat_kit_detalle.unidad_base ∈ {POR_FAMILIA, POR_PERSONA}` (énfasis familia;
   `cantidad_base` sustituye `cantidad_por_persona`). Migración conserva
   filas v2.84 como `unidad_base='POR_PERSONA'`.
3. **Rol 6 UGR Municipal** puede crear/editar/borrar **sólo** `MUNICIPAL` de su
   municipio (403 si intenta otro alcance u otro municipio). Roles 1/2 sin
   restricción. Roles 3/9/14 ven su departamento.
4. **Un solo motor**: se borran `motor.py`, `motor_necesidades.py`, las tablas
   `regla_calculo_kit`, `detalle_parametro_kit`, `regla_calculo_version`,
   `ejecucion_calculo`, `ejecucion_calculo_detalle`, `regla_necesidad`,
   `solicitud_articulo` y todos sus endpoints. `necesidad.fuente` se queda con
   `IN ('manual','motor')` (sin `'motor_kit'`).
5. **Sin reserva** (conservado de v2.84). `almacen_stock` baja solo con
   `SALIDA` de PECOSA despachada (trigger actual intacto).
6. **Prioridad** manda en el orden; score de vulnerabilidad (Ley 602 art.5.7)
   **desempata y resalta**, no reemplaza la prioridad. Los 8 perfiles
   vulnerables vienen siempre en el reporte (aunque sean 0), con `resaltar`.
7. **Gate** de workflow `AYUDA_HUMANITARIA.nivel='determinacion'` cambia a
   `plan_asignacion_vigente`.
8. **Reportes**: `GET /reportes/que-se-necesita/{id_evento_rida}` (Etapa 1,
   sin stock) y `GET /reportes/que-puedo-entregar/{id_evento_rida}` (Etapa 2,
   con `municipio` dedicado + `brecha_por_nivel` + `nivel_almacen`
   MUNICIPAL/DEPARTAMENTAL/NACIONAL).
9. **Todos los GET son solo lectura** (confirmado). Persistencia solo en
   `POST /kits/calcular-necesidades {persistir_en_necesidad:true}`,
   `POST /expedientes/{id}/asignacion/confirmar` y CRUD de catálogo.

## 3. Archivos

### NUEVOS

- `database/migrations/v2.85.0_motor_unico_reportes.sql` — ALTER `cat_kit` (alcance
  geográfico + FKs + CHECK coherencia), ALTER `cat_kit_detalle` (cantidad_base +
  unidad_base + UNIQUE nuevo + DROP `cantidad_por_persona`), CREATE
  `cat_zona_geografica` y `cat_zona_municipio` con 6 zonas semilla, ALTER
  `necesidad` (DROP `id_regla_necesidad`, CHECK motor→id_kit, UNIQUE nuevo),
  ALTER `plan_asignacion_detalle` ADD `perfil_vulnerables jsonb`, DROP tablas
  obsoletas, UPDATE `workflow_nivel` gate `calculo_operativo` →
  `plan_asignacion_vigente`.
- `despliegue/migraciones/v2.85.0_motor_unico_reportes.sql` — espejo textual
  idéntico (`diff -q` OK).
- `cambios_replicacion/RIDA_motor_unico_reportes_v2_85.md` — este documento.

### MODIFICADOS

- `api/ayuda_humanitaria/motor_asignacion.py` — **reescrito**. Tres funciones
  principales:
  - `calcular_necesidades_desde_kits(db, *, id_evento_rida, id_municipio=None, id_departamento=None, id_edan_localidad=None, id_categoria_ayuda=None, id_kit_forzado=None, resolucion_kit='AUTOMATICA', prioridad_por_defecto=2, con_desglose_personas=False)`
  - `persistir_necesidades_kit(db, resultado, *, forzar_manual=False, id_usuario=None)`
  - `ejecutar_asignacion(db, *, id_solicitud, id_evento_rida, filtros, con_desglose_personas=False)` — reformatea la salida: `rida` + `municipio` + `por_localidad` (con `por_articulo`, `por_perfil_vulnerable`, `por_prioridad`, `familias`) + `consolidado` + `solicitudes_apoyo` + `brecha_por_nivel` + `totales`. Helpers:
    `resolver_kit_aplicable`, `_stock_disponible`, `_almacenes_por_nivel`,
    `contar_por_condicion`, `score_vulnerabilidad_familia`.
- `api/ayuda_humanitaria/service.py`:
  - Quitados: `ejecutar_motor_calculo`, `_persistir_agregados`, `_ultima_version`,
    `_registrar_ejecucion`, `actualizar_articulo`, todo el bloque de
    `regla_calculo_kit` (crear/listar/actualizar/eliminar/validar/simular/
    publicar/listar_versiones/get_regla), todo `ejecucion_calculo` (crear/listar/
    obtener/get_detalle), todo `regla_necesidad` (crear/listar/actualizar/
    eliminar/get/_condiciones_json/_validar_regla_necesidad),
    `preview_motor_necesidades`, `ejecutar_motor_necesidades`, `_familias_evento`,
    `motor`, `motor_necesidades`.
  - Modificados: `listar_articulos` (lee `plan_asignacion_detalle` vigente en
    lugar de `solicitud_articulo`), `_derivados.tiene_motor` (misma fuente),
    `listar_kits` (filtros `alcance/municipio/departamento/zona`, orden
    fecha_creacion DESC), `crear_kit`/`actualizar_kit` (valores geográficos,
    `unidad_base`, `cantidad_base`, `prioridad_resolucion` + validación de
    alcance + scope de rol 6), `calcular_necesidad_kit_familia` (soporta
    POR_FAMILIA y POR_PERSONA), `obtener_kit` (JOIN municipios/departamentos/zona).
  - Nuevos:
    `desactivar_kit`, `listar_municipios_donde_aplica_kit`,
    `_validar_kit_geo_alcance`, `_validar_scope_kit_usuario`,
    `_validar_scope_evento_rida`,
    `_paginar_lista`, `_paginar_reporte`,
    `calcular_necesidades_desde_kits`,
    `listar_zonas_geograficas`, `obtener_zona`, `crear_zona_geografica`,
    `actualizar_zona_geografica`, `desactivar_zona_geografica`,
    `listar_municipios_de_zona`, `asociar_municipios_zona`,
    `desasociar_municipio_zona`,
    `_resumen_municipio_evento`, `_aplicar_nivel_almacen`,
    `reporte_que_se_necesita`, `reporte_que_puedo_entregar`,
    `reporte_localidades_paginadas`.
  - Añade `import math` al top.
- `api/ayuda_humanitaria/router.py`:
  - Tag `TAG_ASIGN = "RIDA > Asignación por Necesidades (v2.85)"`.
  - Imports desde `.schemas`: se quitaron `MotorCalculoRequest`, `Regla*`,
    `Calculo*`, `Simulacion*`, `Publicar*`, `ArticuloUpdate`, `ReglaNecesidad*`,
    `MotorNecesidades*`; se agregaron `CalcularNecesidadesRequest`,
    `ZonaGeograficaCreate`, `ZonaGeograficaUpdate`, `ReporteQuery`.
  - **Rutas eliminadas**: `/reglas-calculo`, `/reglas-calculo/{id}`,
    `/reglas-calculo/{id}/validar|simular|publicar|versiones`,
    `/reglas-necesidad`, `/reglas-necesidad/{id}`,
    `/calculos`, `/calculos/{id}`, `/calculos/{id}/detalle`,
    `/expedientes/{id}/motor-calculo[/preview]`,
    `/expedientes/{id}/motor-necesidades[/preview]`,
    `/expedientes/{id}/articulos/{id_articulo}`.
  - **Rutas nuevas** (todas bajo `TAG_ASIGN`, prefijo `/api/v2/ayuda-humanitaria`):
    `POST /kits/calcular-necesidades`,
    `GET /kits/{id_kit}/aplicable-municipios`,
    `DELETE /kits/{id_kit}`,
    `GET /zonas-geograficas`, `POST /zonas-geograficas`,
    `GET /zonas-geograficas/{id}/municipios`,
    `POST /zonas-geograficas/{id}/municipios`,
    `PUT /zonas-geograficas/{id}`, `DELETE /zonas-geograficas/{id}`,
    `DELETE /zonas-geograficas/{id}/municipios/{id_municipio}`,
    `GET /reportes/que-se-necesita/{id_evento_rida}`,
    `GET /reportes/que-puedo-entregar/{id_evento_rida}`,
    `GET /reportes/rida/{id_evento_rida}/localidades`.
  - Ajuste `GET /kits`: `alcance`, `municipio`, `departamento`, `zona`,
    `objetivo`, `q`, `activo`, `limit`, `skip`, `todos`.
  - Ajuste `POST/PUT /kits`: sin `Depends(require_rol(1,2))` a secas (la
    validación pasa a `service._validar_scope_kit_usuario` para permitir rol 6
    MUNICIPAL propio). Se conserva `Depends(require_rol(1,2))` en rutas
    `/zonas-geograficas*` y `/parametros-prioridad*`.
- `api/ayuda_humanitaria/schemas.py`:
  - **Borrados**: `MotorCalculoRequest`, `ReglaCalculoKit*`, `SimulacionRegla*`,
    `PublicarReglaRequest`, `ReglaVersionResponse`, `Calculo*`,
    `ReglaNecesidad*`, `MotorNecesidades*`, `ArticuloUpdate`.
  - **Modificados**: `KitDetalleCreate` (ADD `cantidad_base`, `unidad_base`,
    `condicion` con `Literal`), `KitCreate`/`KitUpdate` (ADD `alcance`,
    `id_municipio`, `id_departamento`, `id_zona`, `id_tipo_evento`,
    `prioridad_resolucion`), `AsignacionRequest` (ADD `id_departamento`,
    `nivel_almacen`, `con_desglose_personas`, `incluir_familias`,
    `limit_familias`, `limit_articulos`, `todos`).
  - **Nuevos**: `CalcularNecesidadesRequest`, `ReporteQuery`,
    `ZonaGeograficaCreate`, `ZonaGeograficaUpdate`.
- `api/ayuda_humanitaria/motor.py` — **ELIMINADO**.
- `api/ayuda_humanitaria/motor_necesidades.py` — **ELIMINADO**.
- `api/almacenes/service.py` (`despachar_pecosa`): reemplaza el UPDATE a
  `rida.solicitud_articulo.cantidad_atendida_acumulada` por un UPDATE masivo
  que marca `plan_asignacion_detalle.estado_linea='DESPACHADA'` e
  `id_entrega` cuando el despacho viene ligado a una solicitud con plan vigente.
- `api/almacenes/router.py`: sin cambio en esta v2.85.
- `api/rida/necesidades/service.py`: dos `SELECT` exponían
  `n.id_regla_necesidad as id_regla` → quedan como `NULL::int AS id_regla`
  (columna eliminada). Dos `fields.append("id_regla_necesidad = NULL")`
  en el update se quitaron.
- `api/rida/solicitudes/service.py`: `_tiene_calculo_persistido` consulta
  ahora `rida.plan_asignacion WHERE id_solicitud=:id AND modo='confirmado'
  AND estado='vigente'` (antes `rida.ejecucion_calculo modo='operativo'`).
- `api/motor_aprobacion/service.py`: nuevo case `plan_asignacion_vigente`
  en `_validar_gate` (y también mantiene el case legacy `calculo_operativo`
  apuntando a la nueva tabla para compatibilidad).
- `MOTOR_ASIGNACION_NECESIDADES.md` (raíz): reescrito, describe el motor
  único v2.85, salida por RIDA→localidad y los 2 reportes con ejemplos curl.

### FUERA DEL REPO

- Servicio systemd `sinagersat-api.service`: sin cambios en el unit; reiniciado
  tras la migración. `ExecStart` y workers intactos (3 workers en 8000).

## 4. Migración

- **Nombre exacto**: `database/migrations/v2.85.0_motor_unico_reportes.sql`.
- **Espejo**: `despliegue/migraciones/v2.85.0_motor_unico_reportes.sql`
  (`diff -q` OK).
- **Aplicación** (`psql "$DATABASE_URL" -v ON_ERROR_STOP=1 -f ...`). Orden
  relativo: **después** de `v2.84.0_asignacion_necesidades_kits.sql`
  (depende de `cat_kit_detalle.id_kit_detalle`, `cat_kit.objetivo`, `necesidad.id_kit`).
- **Idempotencia**: `ADD COLUMN IF NOT EXISTS`, `DO $$` con chequeo de
  constraint/índice/columna antes de ALTER/DROP, `ON CONFLICT DO NOTHING` en
  semillas. **Aplicada 2x** sin error en dev.
- **Efectos verificados**:
  - `to_regclass('rida.regla_calculo_kit')` = NULL
  - `to_regclass('rida.regla_calculo_version')` = NULL
  - `to_regclass('rida.ejecucion_calculo(_detalle)')` = NULL
  - `to_regclass('rida.regla_necesidad')` = NULL
  - `to_regclass('rida.solicitud_articulo')` = NULL
  - `to_regclass('rida.cat_zona_geografica')` = 'rida.cat_zona_geografica'
  - `to_regclass('rida.cat_zona_municipio')` = 'rida.cat_zona_municipio'
  - `SELECT count(*) FROM rida.cat_zona_geografica` = 6
  - `SELECT gate_code FROM rida.workflow_nivel WHERE nivel='determinacion' AND
    id_workflow=(AYUDA_HUMANITARIA)` = `plan_asignacion_vigente`
  - `rida.necesidad.id_regla_necesidad` = columna no existe

## 5. BD — objetos creados/alterados

### Nuevas tablas

- **`rida.cat_zona_geografica`**: `id_zona serial PK`, `codigo varchar(30) UNIQUE`,
  `nombre varchar(80)`, `descripcion text`, `altitud_media_m integer CHECK >=0`,
  `activo bool DEFAULT TRUE`, `fecha_creacion timestamp DEFAULT NOW()`.
  Semillas: ALTIPLANO (3700), VALLES (2500), CHACO (300), AMAZONIA (200),
  LLANOS_ORIENTALES (250), SUBANDINO (1500).
- **`rida.cat_zona_municipio`**: `id_zona int FK CASCADE`, `id_municipio int FK
  CASCADE`, `PRIMARY KEY (id_zona, id_municipio)`. Sin semillas (se puebla por API).

### Columnas alteradas

- `rida.cat_kit`:
  - `id_municipio integer NULL REFERENCES shared.municipio(id) ON DELETE SET NULL`
  - `id_departamento integer NULL REFERENCES shared.departamento(id) ON DELETE SET NULL`
  - `id_zona integer NULL REFERENCES rida.cat_zona_geografica(id_zona) ON DELETE SET NULL`
  - `alcance varchar(20) NOT NULL DEFAULT 'NACIONAL'`
    CHECK `IN ('MUNICIPAL','DEPARTAMENTAL','ZONA','NACIONAL')`
  - `prioridad_resolucion smallint NOT NULL DEFAULT 100`
  - `id_tipo_evento integer NULL` (sin FK)
  - Constraint `cat_kit_alcance_coherente`:
    `(MUNICIPAL AND id_municipio NOT NULL) OR
     (DEPARTAMENTAL AND id_departamento NOT NULL) OR
     (ZONA AND id_zona NOT NULL) OR
     (NACIONAL AND los 3 NULL)`.
  - Índice `idx_kit_resolucion (alcance, id_municipio, id_departamento, id_zona,
    activo, prioridad_resolucion)`.
- `rida.cat_kit_detalle`:
  - `cantidad_base numeric(12,3) NOT NULL DEFAULT 0` CHECK `>=0`
    (migración desde `cantidad_por_persona`)
  - `unidad_base varchar(15) NOT NULL DEFAULT 'POR_FAMILIA'`
    CHECK `IN ('POR_PERSONA','POR_FAMILIA')` (semilla migrada `POR_PERSONA`)
  - `DROP COLUMN cantidad_por_persona`
  - `DROP CONSTRAINT uq_cat_kit_detalle` (era `(id_kit, id_articulo, condicion)`)
  - `CREATE UNIQUE INDEX uq_cat_kit_detalle (id_kit, id_articulo, condicion, unidad_base)`
- `rida.necesidad`:
  - `DROP CONSTRAINT necesidad_id_regla_necesidad_fkey`
  - `DROP INDEX idx_necesidad_id_regla_necesidad`
  - `DROP COLUMN id_regla_necesidad`
  - `DROP INDEX uq_necesidad_motor_familia_articulo` (era `(id_familia, id_articulo)
    WHERE fuente='motor'`)
  - `CREATE UNIQUE INDEX uq_necesidad_motor_familia_articulo
    ON rida.necesidad(id_familia, id_articulo, COALESCE(id_kit, -1))
    WHERE fuente='motor' AND id_articulo IS NOT NULL`
  - Constraint `chk_motor_requires_kit CHECK (fuente <> 'motor' OR id_kit IS NOT NULL)`
- `rida.plan_asignacion_detalle`:
  - `perfil_vulnerables jsonb NOT NULL DEFAULT '[]'::jsonb`

### Tablas eliminadas

- `rida.solicitud_articulo`
- `rida.regla_calculo_kit`, `rida.detalle_parametro_kit`,
  `rida.regla_calculo_version`
- `rida.ejecucion_calculo`, `rida.ejecucion_calculo_detalle`
- `rida.regla_necesidad`

### Workflow

- `UPDATE rida.workflow_nivel SET gate_code='plan_asignacion_vigente' WHERE
  gate_code='calculo_operativo'` (sólo nivel `determinacion` de `AYUDA_HUMANITARIA`
  tenía ese gate_code en dev).

### NO se tocó

- `almacen_stock`, `almacen_movimiento`, `fn_almacen_stock_update`, trigger.
- `entrega`, `entrega_detalle`, `entrega_beneficiario`, `acta_entrega`.
- `solicitud`, `cat_modalidad.tiene_motor_calculo` (queda como flag informativo).
- `familia`, `integrante`, `ubicacion_familia`, `necesidad.uuid_necesidad`.
- `cat_articulo`, `cat_categoria_ayuda`, `cat_unidad_medida`.

## 6. APIs y esquemas

### 6.1 Nuevas rutas

Prefijo `/api/v2/ayuda-humanitaria`. Auth `module_permiso("RIDA")` + JWT
`get_current_user`. Tag OpenAPI `RIDA > Asignación por Necesidades (v2.85)`.

| Método | Ruta | Auth extra | Body / Query |
|---|---|---|---|
| POST | `/kits/calcular-necesidades` | scope + RIDA.CREATE si persiste | `CalcularNecesidadesRequest` |
| GET | `/kits/{id_kit}/aplicable-municipios` | RIDA.READ | – |
| DELETE | `/kits/{id_kit}` | 1/2 global; 6 si MUNICIPAL propio | – (lógico) |
| GET | `/zonas-geograficas` | RIDA.READ (catálogo completo) | `solo_activos: bool=false` |
| GET | `/zonas-geograficas/{id_zona}/municipios` | RIDA.READ | – |
| POST | `/zonas-geograficas` | 1/2 | `ZonaGeograficaCreate` |
| PUT | `/zonas-geograficas/{id_zona}` | 1/2 | `ZonaGeograficaUpdate` |
| DELETE | `/zonas-geograficas/{id_zona}` | 1/2 | – (lógico) |
| POST | `/zonas-geograficas/{id_zona}/municipios` | 1/2 | `{id_municipios:[int]}` |
| DELETE | `/zonas-geograficas/{id_zona}/municipios/{id_municipio}` | 1/2 | – |
| GET | `/reportes/que-se-necesita/{id_evento_rida}` | RIDA.READ + scope | Query: `municipio, id_edan_localidad, id_categoria_ayuda, prioridad, con_desglose_personas, incluir_familias, limit_familias, limit_articulos, todos` |
| GET | `/reportes/que-puedo-entregar/{id_evento_rida}` | RIDA.READ + scope | Query: `municipio, departamento, id_edan_localidad, id_categoria_ayuda, prioridad, nivel_almacen ∈ {MUNICIPAL,DEPARTAMENTAL,NACIONAL}, con_desglose_personas, incluir_familias, limit_familias, limit_articulos, todos` |
| GET | `/reportes/rida/{id_evento_rida}/localidades` | RIDA.READ + scope | Query: `limit, skip, todos, municipio, prioridad, con_resumen_articulos` |

### 6.2 Rutas modificadas

- `GET /kits` — **nuevos query params** (contrato viejo intacto):
  `alcance`, `municipio`, `departamento`, `zona` además de los anteriores.
  Orden: `fecha_creacion DESC`.
- `POST /kits` — body `KitCreate` ampliado. Roles: 1/2 global, **6 MUNICIPAL propio**.
  403/422 con mensajes literales en la tabla §10.
- `PUT /kits/{id_kit}` — igual, 403 si rol 6 intenta ajeno.
- `POST /expedientes/{id}/asignacion/preview` y `/confirmar` — body
  `AsignacionRequest` ampliado (`nivel_almacen`, `limit_*`, `todos`,
  `incluir_familias`, `con_desglose_personas`). Salida reformateada.

### 6.3 Rutas ELIMINADAS (404)

`/reglas-calculo*`, `/reglas-necesidad*`, `/calculos*`,
`/expedientes/{id}/motor-calculo*`, `/expedientes/{id}/motor-necesidades*`,
`/expedientes/{id}/articulos/{id_articulo}`.

### 6.4 Ejemplo de respuesta real (dev 2026-12-05)

`POST /kits/calcular-necesidades {"id_evento_rida":15}` (dry_run):

```json
{
  "success": true, "message": "Necesidades calculadas",
  "data": {
    "rida": {"id_evento_rida":15,"codigo":"070101/2026/003-R",
             "municipio":"Santa Cruz de la Sierra","departamento":"Santa Cruz"},
    "parametros": {"resolucion_kit":"AUTOMATICA","prioridad_por_defecto":2, ...},
    "totales": {"familias":8,"personas":27,"requerido":52.0,
                "perfiles_vulnerables_familias": {"GESTANTE":2,"LACTANTE":5,
                    "NNA_0_5":5,"NNA_6_17":5,"ADULTO_MAYOR":2,
                    "DISCAPACIDAD":4,"ENFERMEDAD_CRONICA":3,"JEFE_HOGAR_FEM":3}},
    "por_localidad": [{"localidad":"Comunidad San Miguel",
                       "totales_localidad":{"familias":2,"personas":11,"requerido":19.0},
                       "por_articulo":[...], "por_perfil_vulnerable":[...],
                       "por_prioridad":[...], "familias":[...]}],
    "alertas":[], "persistidas": null
  }
}
```

`GET /reportes/que-puedo-entregar/15` (sin `nivel_almacen`):

```json
{
  "rida": {...},
  "municipio": {"municipio":"Santa Cruz de la Sierra",
                "almacenes_propios":[{"nombre":"Almacen UGR","n_articulos":3,"n_unidades":35}],
                "almacenes_departamento":[{"nombre":"Almacén departamental Santa Cruz", ...}],
                "almacen_nacional":{"nombre":"Almacén Central VIDECI", ...}},
  "totales":{"requerido":112.0,"asignado":44.0,"asignado_municipal":35.0,
             "asignado_departamental":9.0,"asignado_nacional":0.0,"faltante":68.0,
             "cobertura_pct":39.29,"cobertura_pct_municipal":31.25},
  "brecha_por_nivel":{"solo_municipio":{...}, "municipal_mas_depto":{...},
                       "hasta_nacional":{...}, "con_otras_instancias":{...}},
  "por_localidad":[...], "consolidado":[...], "solicitudes_apoyo":[...],
  "plan_vigente":{"id_plan":"320a...","estado":"vigente"}
}
```

Con `?nivel_almacen=MUNICIPAL`: `asignable=35.0, faltante=77.0, cobertura_pct=31.25`.

### 6.5 Errores observados (curl real)

| HTTP | Detail | Cuándo |
|---|---|---|
| 401 | `Not authenticated` | Sin token |
| 403 | `Rol 6 solo puede crear/editar kits de alcance MUNICIPAL` | POST /kits con `alcance='DEPARTAMENTAL'` como rol 6 |
| 403 | `Rol 6 solo puede crear/editar kits de su municipio` | POST /kits MUNICIPAL id_municipio ≠ usuario |
| 403 | `Rol 6 no puede modificar kits de otro municipio` | PUT /kits/{id} ajeno |
| 404 | `Evento RIDA no encontrado` | GET /reportes/que-se-necesita/999 |
| 404 | `Kit no encontrado` | GET/PUT/DELETE /kits/{id} inexistente |
| 404 | `Zona no encontrada` | GET/PUT/DELETE /zonas-geograficas/{id} inexistente |
| 404 | `La ruta no existe` | GET /reglas-calculo, /calculos, /motor-calculo, /motor-necesidades, /reglas-necesidad, /articulos/{id_articulo} |
| 422 | `alcance MUNICIPAL exige id_municipio` | POST /kits inconsistente |
| 422 | `Se requiere id_evento_rida o id_solicitud` | POST /kits/calcular-necesidades sin scope |
| 409 | `Ya existe un kit con codigo X` | POST /kits duplicado |

## 7. Config / entorno

Sin variables de `.env` nuevas. Sin cambios en `requirements.txt`.

## 8. Servicios / procesos

- `sinagersat-api.service`: reiniciado tras la migración y tras cada hotfix.
  Unit sin cambios (`--workers 3 --host 0.0.0.0 --port 8000`). Tras el despliegue
  del paquete debe quedar `active (running)` y `/health` → `{"status":"ok"}`.

## 9. Replicación en el gemelo (pasos exactos)

0. **Respaldo** antes de tocar: `bash despliegue/scripts/generar_dump.sh` → confirmar
   `despliegue/dump/db_sinagersat_*.sql` presente.
1. `git pull origin actualizaciones` (incluye v2.84.0 + v2.85.0).
2. Aplicar migraciones en orden estricto:
   ```
   psql "$DATABASE_URL" -v ON_ERROR_STOP=1 -f database/migrations/v2.84.0_asignacion_necesidades_kits.sql
   psql "$DATABASE_URL" -v ON_ERROR_STOP=1 -f database/migrations/v2.85.0_motor_unico_reportes.sql
   ```
3. Verificar (SQL esperado):
   ```sql
   SELECT to_regclass('rida.cat_kit'), to_regclass('rida.cat_kit_detalle'),
          to_regclass('rida.cat_zona_geografica'),
          to_regclass('rida.cat_zona_municipio'),
          to_regclass('rida.parametro_prioridad'),
          to_regclass('rida.plan_asignacion'),
          to_regclass('rida.plan_asignacion_detalle'),
          to_regclass('rida.solicitud_apoyo');   -- 8 no nulos
   SELECT count(*) FROM rida.cat_zona_geografica;                -- 6
   SELECT gate_code FROM rida.workflow_nivel wn
   JOIN rida.workflow_definicion wd ON wd.id_workflow=wn.id_workflow
   WHERE wd.codigo='AYUDA_HUMANITARIA' AND wn.nivel='determinacion';
   -- plan_asignacion_vigente
   SELECT column_name FROM information_schema.columns
   WHERE table_schema='rida' AND table_name='necesidad'
     AND column_name='id_regla_necesidad';                        -- 0 filas
   SELECT to_regclass('rida.regla_calculo_kit') IS NULL,
          to_regclass('rida.regla_necesidad')   IS NULL,
          to_regclass('rida.solicitud_articulo') IS NULL,
          to_regclass('rida.ejecucion_calculo') IS NULL;         -- 4 x true
   ```
4. `sudo systemctl restart sinagersat-api.service && sleep 5 &&
   curl -s http://localhost:8000/health`
5. Poblar **zonas-municipios** según criterio VIDECI local:
   ```bash
   curl -X POST -H "Authorization: Bearer $TOKEN" \
     -H "Content-Type: application/json" \
     -d '{"id_municipios":[<ids de municipios del altiplano>]}' \
     http://localhost:8000/api/v2/ayuda-humanitaria/zonas-geograficas/<ALTIPLANO>/municipios
   ```
   (Repetir para AMAZONÍA, CHACO, VALLES, SUBANDINO, LLANOS_ORIENTALES.)
6. **Re-ejecutar** las corridas de pruebas v2.85 (ver §10) y comparar con el
   servidor origen.

## 10. Verificación (resultados observados en el servidor origen)

Fecha 2026-12-05 22:32 UTC, rol 6 UGRSCZ, evento 15, solicitud 2:

- `POST /kits/calcular-necesidades {id_evento_rida:15}` → **familias 8,
  personas 27, requerido 52**, 3 localidades (Barrio Nueva Jerusalén 23,
  Comunidad San Miguel 17, Zona Los Pinos 12), alertas vacías.
- `POST /kits/calcular-necesidades {id_evento_rida:15, persistir_en_necesidad:true}`
  → **`persistidas: 24`** (filas `fuente='motor'` creadas/actualizadas).
- `POST /kits {alcance:'DEPARTAMENTAL'}` rol 6 → **403**.
- `POST /kits {alcance:'MUNICIPAL', id_municipio:70101}` rol 6 → **201**.
- `PUT /kits/3` (kit ajeno) rol 6 → **403**.
- `GET /kits/4/aplicable-municipios` → 1 fila (Santa Cruz de la Sierra).
- `GET /reportes/que-se-necesita/15` → mismo formato que calcular-necesidades,
  `data.totales.requerido=52.0`, 3 localidades.
- `GET /reportes/que-puedo-entregar/15` → `municipio.almacenes_propios[0].nombre=
  'Almacen UGR'`, `totales.asignado_municipal=35`, `totales.asignado_departamental=9`,
  `brecha_por_nivel.solo_municipio.cobertura_pct=31.25`,
  `brecha_por_nivel.hasta_nacional.cobertura_pct=39.29`.
- `?nivel_almacen=MUNICIPAL` → `brecha_por_nivel.desglose.DEPARTAMENTAL=null`,
  `NACIONAL=null`, `asignable=35`, `faltante=77`.
- `GET /reportes/rida/15/localidades?limit=2` → `total: 3, data: 2 filas`.
- Rutas obsoletas (`/reglas-calculo`, `/calculos`, `/motor-calculo*`,
  `/motor-necesidades*`, `/articulos/{id_articulo}`) → **404**.
- `GET /expedientes/2` → `tiene_motor: true` (lee plan vigente),
  `articulos[0].fuente='motor'`, `articulos[0].id_solicitud_articulo` viene de
  `plan_asignacion_detalle.id_plan_detalle` (alias).
- Gate workflow: UPDATE aplicado, `determinacion.gate_code='plan_asignacion_vigente'`.

## 11. Notas / Compatibilidad / Rollback

### Compatibilidad

- **Contratos no rompidos**: `GET /expedientes/{id}` sigue devolviendo
  `articulos[]` (ahora desde `plan_asignacion_detalle`). `tiene_motor` ahora
  significa "hay plan vigente".
- `rida.cat_modalidad.tiene_motor_calculo` queda como flag histórico
  (no se usa en v2.85; puede limpiarse en v2.86).
- `AlmacenesService.despachar_pecosa` ya no actualiza `solicitud_articulo`
  (no existe). Marca `plan_asignacion_detalle.estado_linea='DESPACHADA'` +
  `id_entrega` cuando el despacho viene ligado a una solicitud con plan vigente.
- Los **4** reportes/consultas existentes en `api/almacenes` (`kardex`, `stock`,
  `donaciones`, `movimientos`) siguen igual.

### Regresiones conocidas

- Al borrar `solicitud_articulo` **no se conserva histórico**. Si se quería el
  detalle de artículos por solicitud para auditoría antigua, hay que recuperarlo
  del dump previo (`despliegue/dump/...`).
- `PUT /expedientes/{id}/articulos/{id_articulo}` (manual sobre solicitud_articulo)
  ya no existe. El ajuste manual de cantidad se hace vía
  `PUT /rida/necesidades/necesidades/{id}` (cambia `fuente='manual'`).
- `POST /expedientes/{id}/motor-calculo` eliminado; la determinación de
  artículos ahora se hace `POST /expedientes/{id}/asignacion/preview → confirmar`.
- `POST /expedientes/{id}/motor-necesidades` eliminado; se reemplaza por
  `POST /kits/calcular-necesidades {persistir_en_necesidad:true}` (usa kit
  × empadronamiento, no reglas sueltas).

### Limitaciones

- `cat_zona_municipio` viene vacío tras la semilla: el gemelo debe poblarlo
  por API o por SQL antes de usar `alcance='ZONA'`.
- Si un municipio **no** tiene kit propio (MUNICIPAL/ZONA/DEPARTAMENTAL/NACIONAL)
  la respuesta marca `alerta SIN_KIT_CONFIGURADO` y la familia se excluye del
  cálculo (no se inventa demanda).
- Al persistir necesidades desde kit: si un artículo de un kit deja de estar
  presente en la nueva corrida, la fila `rida.necesidad` anterior queda
  huérfana hasta que el operador la elimine.
- `reporte_que_puedo_entregar` **no** reserva stock: es un "what-if". Si dos
  expedientes se confirman en paralelo sobre el mismo municipio, la asignación
  puede divergir del stock real al despachar (el trigger SALIDA falla y hay
  que re-planificar).

### Rollback

No se puede hacer "downgrade" seguro por los DROP de tablas. Volver a v2.84
implicaría:

1. `git revert HEAD~1..HEAD` del commit de código (sin tocar la migración).
2. **Restaurar el dump previo** (`despliegue/dump/db_sinagersat_*.sql` generado
   en §9.0) porque las tablas dropeadas no se recuperan.
3. Revertir el gate: `UPDATE rida.workflow_nivel SET gate_code='calculo_operativo'
   WHERE gate_code='plan_asignacion_vigente'`.

Por eso el dump previo **es obligatorio** antes de aplicar v2.85.0 en el gemelo.

### Pendientes explícitos

- PENDIENTE: `POST /expedientes/{id}/pecosa/desde-plan/{id_plan}` (generar
  PECOSA automáticamente desde `consolidado` por almacén).
- PENDIENTE: cerrar `necesidad.estado=true` al despachar si `brecha==0`.
- PENDIENTE: poblar `cat_zona_municipio` con los municipios oficiales.
- PENDIENTE: `reporte` paginado a nivel de línea/artículo (ahora está paginado
  en las sub-listas pero no a nivel global).
- PENDIENTE (v2.86): eliminar `rida.cat_modalidad.tiene_motor_calculo` y
  cualquier referencia residual.

---

## 12. v2.85.1 — sync unificado de necesidades + prioridad derivable

**Sin migración BD** (aprovecha columnas ya existentes de v2.84/v2.85.0:
`necesidad.prioridad CHECK IN (1,2,3)`, `necesidad.fuente IN ('manual','motor')`).

### Cambios de código

- **`api/rida/schemas.py:EmpadronamientoSyncIn`** — añadido campo opcional
  `necesidades: list = []`. `id_necesidad_off`, `uuid_necesidad`,
  `uuid_familia`, `id_familia_off`, `id_articulo`, `id_categoria_ayuda`,
  `cantidad`, `prioridad` (1..3, default 3), `estado`, `justificacion`.
- **`api/rida/service.py:sync_empadronamiento`** — después de procesar
  `familias/integrantes/ubicaciones`, itera `payload.get("necesidades")` y
  delega en `api.rida.necesidades.service.sync_necesidades` dentro de la MISMA
  transacción. Los errores se acumulan en `out["errores"]` con
  `{"tipo":"necesidad", ...}`. El bloque `out` añade clave `"necesidades": []`
  con las filas aplicadas.
- **`api/ayuda_humanitaria/motor_asignacion.py:calcular_necesidades_desde_kits`** —
  nuevo parámetro `prioridad_por_perfil: dict[str, int] | None`. La prioridad de
  cada familia es `min(prioridad_por_defecto, min(prioridad_por_perfil[p] for p
  in perfiles_presentes))` — nunca sube por encima del default. Cada línea ahora
  lleva `"motivo_prioridad": "DEFAULT" | "DERIVADA_VULNERABLE"`.
- **`api/ayuda_humanitaria/service.py:calcular_necesidades_desde_kits`** (wrapper)
  y **`reporte_que_se_necesita`** — aceptan `prioridad_por_perfil` en el body/filtros.
- **`api/ayuda_humanitaria/schemas.py:CalcularNecesidadesRequest`** — añade
  `prioridad_por_perfil: dict[str, int] | None = None` con la descripción.
- **`api/ayuda_humanitaria/service.py:_persistir_plan`** — el INSERT en
  `plan_asignacion_detalle` ahora incluye `perfil_vulnerables CAST(:perf AS jsonb)`
  para trazabilidad (el array `[perfil1, perfil2, ...]` detectado en
  empadronamiento).
- **`api/ayuda_humanitaria/motor_asignacion.py:ejecutar_asignacion`** — el eje
  `por_perfil_vulnerable` del reporte 2 ahora cuenta también `personas` (unique
  por familia, no por línea), no sólo `familias`. Se apoya en
  `conteos_cache[fam]` que ya venía de la Etapa 1.

### APIs afectadas (contratos extendidos, no rotos)

| Método | Ruta | Cambio |
|---|---|---|
| POST | `/api/v2/rida/empadronamiento/sync` | Body: añade campo `necesidades: [...]`. Salida: `data.necesidades:[...]` |
| POST | `/api/v2/ayuda-humanitaria/kits/calcular-necesidades` | Body: `prioridad_por_perfil` opcional |
| GET | `/api/v2/ayuda-humanitaria/reportes/que-se-necesita/{id}` | Query: `prioridad_por_perfil` opcional (pasado como JSON string) |
| GET | `/api/v2/ayuda-humanitaria/reportes/que-puedo-entregar/{id}` | Salida: `por_localidad[].por_perfil_vulnerable[].personas` ya no es siempre 0 |

### Ejemplo real v2.85.1 (dev 2026-12-05 22:50)

Sync unificado (familias + integrantes + necesidades):

```bash
curl -X POST -H "Authorization: Bearer $TOKEN" -H "Content-Type: application/json" \
  -d '{
    "familias":[{"uuid_familia":"...", "id_familia_off":"FAM-UNIF-1",
                 "id_formulario":39, "id_edan_localidad":325643}],
    "integrantes":[{"uuid_integrante":"...", "id_integrante_off":"INT-1",
                    "uuid_familia":"...", "sexo":"F","gestante_semanas":32}],
    "necesidades":[{"uuid_necesidad":"...", "id_necesidad_off":"NEC-1",
                    "uuid_familia":"...","id_categoria_ayuda":12,"id_articulo":15,
                    "cantidad":20,"prioridad":1}]
  }' \
  http://localhost:8000/api/v2/rida/empadronamiento/sync
# data.familias[0].aplicado=true
# data.integrantes[0].aplicado=true
# data.necesidades[0]: {uuid_necesidad, id_necesidad_off:"NEC-1", id_necesidad:401,
#                        operacion:"CREATE"}
# data.errores: []
```

Derivación por perfil:

```bash
curl -X POST -H "Authorization: Bearer $TOKEN" -H "Content-Type: application/json" \
  -d '{"id_evento_rida":15,"resolucion_kit":"EXPLICITO","id_kit_forzado":3,
       "prioridad_por_perfil":{"GESTANTE":1,"NNA_0_5":1,"DISCAPACIDAD":1},
       "persistir_en_necesidad":true}' \
  http://localhost:8000/api/v2/ayuda-humanitaria/kits/calcular-necesidades
# antes: motor prioridad 2 x24
# despues: motor prioridad 1 x21, prioridad 2 x3
# manuales intactas: 6 alta, 8 media, 7 baja
```

### Replicación v2.85.1

1. `git pull origin actualizaciones` (incluye los commits v2.85.1; NO requiere
   migración).
2. `sudo systemctl restart sinagersat-api.service`.
3. Verificar:
   ```bash
   TOKEN=$(curl -s -X POST -H "Content-Type: application/json" \
     -d '{"usuario":"admin","contrasena":"..."}' \
     http://localhost:8000/api/v2/auth/login | jq -r .data.access_token)
   curl -s -X POST -H "Authorization: Bearer $TOKEN" \
     -H "Content-Type: application/json" \
     -d '{"id_evento_rida":15,"resolucion_kit":"EXPLICITO","id_kit_forzado":3,
          "prioridad_por_perfil":{"GESTANTE":1,"NNA_0_5":1}}' \
     http://localhost:8000/api/v2/ayuda-humanitaria/kits/calcular-necesidades \
     | jq '.data.totales | {familias,requerido,perfiles:.perfiles_vulnerables_familias}'
   ```
   Debe devolver `prioridad_por_perfil` en `parametros` y las localidades con
   `por_perfil_vulnerable[].personas` poblado.

### Notas v2.85.1

- **Sin migración**: todo se apoya en `necesidad.prioridad` (existe desde
  v2.17.0) y el CHECK `fuente IN ('manual','motor')` (v2.85.0).
- **Idempotencia del sync**: las necesidades del bloque se procesan con
  `sync_necesidades` (idempotente por `uuid_necesidad`). Segundo sync con
  mismo uuid → UPDATE, no CREATE duplicado.
- **Orden**: las familias del mismo lote están disponibles para las
  necesidades del mismo lote porque `sync_familia` corre antes y hace `commit`.
- **Prioridad manual no se toca**: si el UGR marcó `prioridad=1` en el sync y
  después el operador nacional ejecuta `calcular-necesidades
  {prioridad_por_perfil:{...}, persistir_en_necessity:true}`, la fila
  `fuente='manual'` se conserva intacta.

### Rollback v2.85.1

```bash
git revert HEAD  # o el hash correspondiente
sudo systemctl restart sinagersat-api.service
```

Sin migración: no toca BD, se revierte limpiamente.

## 13. Control de cambios del paquete

| Fecha | Versión | Cambios |
|---|---|---|
| 2026-12-05 | v2.85.0 | Motor único (kit geográfico × empadronamiento), DROP motores viejos, zonas A3, gate `plan_asignacion_vigente`, reportes `que-se-necesita` / `que-puedo-entregar`. |
| 2026-12-05 | v2.85.1 | Sync unificado de necesidades en `POST /rida/empadronamiento/sync`; campo `prioridad_por_perfil` en `calcular-necesidades` (deriva prioridad sin pisar manual); `perfil_vulnerables` persistido en plan_asignacion_detalle; `personas` por perfil en reporte 2. |
| 2026-12-06 | v2.85.2 | **Bugfix aislamiento de modalidades**: `GET /ayuda-humanitaria/expedientes` fuerza `id_modalidad=1` por default (antes mezclaba UMEE/Rehabilitación). Escape `?todas_modalidades=true`. `_sol_or_404` lanza 409 si la solicitud no es AH (cubre todas las acciones: detalle, iniciar, asignación, orden, despacho, acta, cierre). 422 si el cliente manda `id_modalidad≠1`. Limpieza de planes UMEE/Rehab contaminados. Sin migración BD. |

## 14. v2.85.2 — aislamiento de modalidades (bugfix)

**Contexto**: al crear una respuesta inmediata (UMEE) aparecían **2 registros en
el Work Queue de Ayuda Humanitaria**. El listado `/ayuda-humanitaria/expedientes`
no filtraba por `id_modalidad` y devolvía UMEE (id_modalidad=2) y Rehabilitación
(id_modalidad=3/4) mezclados con Ayuda Humanitaria (id_modalidad=1). Peor aún,
las acciones AH operaban sobre solicitudes de otras modalidades (se confirmaron
planes de asignación AH sobre expedientes UMEE por error).

### Archivos tocados

- `api/ayuda_humanitaria/service.py`:
  - Constante nueva `MODALIDAD_AH = 1`.
  - `listar_expedientes`: fuerza `s.id_modalidad = MODALIDAD_AH` salvo
    `?todas_modalidades=true`. Si el cliente manda `id_modalidad` distinto de
    1 sin el escape, **422**.
  - `_sol_or_404`: parámetro `solo_ah: bool = True`. Si la solicitud no es
    `id_modalidad=1` lanza **409** con mensaje que indica la API correcta.
  - `get_expediente`, `listar_planes_asignacion`: ahora llaman a `_sol_or_404`
    para heredar la validación.
- `api/ayuda_humanitaria/router.py`:
  - Ruta `GET /expedientes`: nuevo query param `todas_modalidades: bool = False`
    y descripción actualizada (default `id_modalidad=1`).
  - `id_modalidad` marcado como deprecated en la descripción.

### Comportamiento esperado

| Llamada | Antes | Después v2.85.2 |
|---|---|---|
| `GET /ayuda-humanitaria/expedientes` | AH + UMEE + Rehab mezclados | Solo AH (id_modalidad=1) |
| `GET /ayuda-humanitaria/expedientes?todas_modalidades=true` | N/A | Todas (escape de auditoría) |
| `GET /ayuda-humanitaria/expedientes?id_modalidad=1` | Solo AH | Solo AH (idempotente) |
| `GET /ayuda-humanitaria/expedientes?id_modalidad=2` | Solo UMEE | **422** (no tiene sentido en AH) |
| `GET /ayuda-humanitaria/expedientes/{id_umee}` | 200 (devolvía datos UMEE) | **409** |
| `POST /ayuda-humanitaria/expedientes/{id_umee}/asignacion/confirmar` | 201 (creaba plan AH sobre UMEE) | **409** |
| `POST /ayuda-humanitaria/expedientes/{id_umee}/iniciar` | 200 (iniciaba workflow AH sobre UMEE) | **409** |
| `POST /ayuda-humanitaria/expedientes/{id_umee}/autorizar` | variable según rol | **409** |
| `GET /rida/umee/expedientes` | solo UMEE | sin cambio ✓ |
| `GET /rida/solicitudes?id_evento_rida=X` | todas las modalidades | sin cambio ✓ |
| `GET /rida/solicitudes?id_modalidad=3` | solo Rehab-Insumos | sin cambio ✓ |

### Limpieza de datos en dev (ejecutada)

```sql
UPDATE rida.plan_asignacion pa SET estado='anulado'
  FROM rida.solicitud s
 WHERE s.id_solicitud = pa.id_solicitud
   AND s.id_modalidad <> 1 AND pa.estado='vigente';
-- 1 fila afectada (plan 3f685a6a sobre solicitud UMEE 3)

UPDATE rida.solicitud_apoyo SET estado='CANCELADA'
 WHERE estado='PENDIENTE'
   AND id_plan IN (SELECT pa.id_plan FROM rida.plan_asignacion pa
                   JOIN rida.solicitud s ON s.id_solicitud=pa.id_solicitud
                   WHERE s.id_modalidad <> 1);
-- 14 apoyos cancelados (del mismo plan UMEE contaminado)
```

### Replicación en el gemelo (v2.85.2)

**Sin migración BD**. Basta con:

1. `git pull origin actualizaciones`
2. `sudo systemctl restart sinagersat-api.service`
3. Verificar:
   ```bash
   TOKEN=$(curl -s -X POST -H "Content-Type: application/json" \
     -d '{"usuario":"UGRSCZ","contrasena":"12345678"}' \
     http://localhost:8000/api/v2/auth/login | jq -r .data.access_token)
   B="Authorization: Bearer $TOKEN"
   # Solo AH (no debe aparecer modalidad 2):
   curl -s -H "$B" "http://localhost:8000/api/v2/ayuda-humanitaria/expedientes?todos=true" \
     | jq '[.data[]|.id_modalidad]|unique'  # [1]
   # 422 si se intenta otra modalidad sin escape:
   curl -s -o /dev/null -w "%{http_code}\n" -H "$B" \
     "http://localhost:8000/api/v2/ayuda-humanitaria/expedientes?id_modalidad=2"  # 422
   ```
4. Si hay planes sobre solicitudes no-AH (puede haber quedado de pruebas):
   ejecutar los UPDATEs de "Limpieza de datos en dev" arriba.

### Rollback

```bash
git revert HEAD   # revierte el commit v2.85.2
sudo systemctl restart sinagersat-api.service
```

Sin migración BD.


