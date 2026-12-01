# RIDA — Operatividad AH/UMEE/Rehab y OND v2.79.0

## 1. Contexto

- Esquemas afectados: `rida`, `usuarios`, `shared` (lectura), `repositorio` (lectura).
- Módulos afectados: `api/almacenes`, `api/ayuda_humanitaria`, `api/umee`,
  `api/rehabilitacion_insumos`, `api/rida/procesos`, `api/rida/solicitudes`,
  `api/motor_aprobacion`, `api/ond`.
- Rama: `migraciones`.
- Base Git anterior del paquete: `6835835`.
- Fecha: 2026-11-28.
- Alcance pedido: avanzar operativamente, **ignorando Reconstrucción**, con:
  - stock descontado al despachar;
  - AH end-to-end funcional;
  - UMEE puente al workflow `RESPUESTA_INMEDIATA`;
  - Rehabilitación e insumos con maquinaria simple y entrega/descargo al municipio;
  - OND público, solo aumentando APIs.

## 2. Objetivo y decisiones

1. **Stock en despacho, no en entrega**: crear PECOSA no mueve stock;
   `/despachar` valida, crea movimientos `SALIDA` y actualiza stock.
2. **PECOSA nace `GENERADA`**: `estado='AUTORIZADA'`,
   `estado_despacho='GENERADA'`.
3. **PECOSA puede despacharse desde almacenes**: `despachar:true` o endpoint
   dedicado.
4. **AH**: `/orden-despacho` ahora es idempotente si ya existe PECOSA y usa el
   almacén operativo `rida.almacen`.
5. **AH cierre**: ya exige entrega por familia con foto sincronizada.
6. **UMEE**: nuevo `POST /rida/umee/expedientes/{id}/enviar` para pasar
   `BORRADOR → ENVIADA` e iniciar `RESPUESTA_INMEDIATA`.
7. **Rehab**: endpoints propios operativos para PECOSA, maquinaria simple,
   acta de entrega al municipio y acta/descargo.
8. **Maquinaria simple**: tabla nueva `rida.entrega_maquinaria`; sin partes
   diarios, sin combustible, sin mantenimiento, sin sincronización offline de
   partes.
9. **Reconstrucción fuera**: `rida.cat_modalidad` de
   `REHABILITACION_RECONSTRUCCION` queda `activo=false`; endpoints de PECOSA
   rechazan esa modalidad.
11. **OND**: no se cambia auth; se mantienen rutas actuales públicas y se
    aumentan endpoints nuevos.
12. **Catálogo**: `REHABILITACION_INSUMOS` se describe como entrega a
    municipios/comunidades; `REHABILITACION_RECONSTRUCCION` queda `activo=false`.
13. **Correcciones**:
    - `POST /rida/solicitudes/{id}/rechazar` tenía import `..motor_aprobacion`
      mal resuelto.
    - AH `/orden-despacho` guardaba `accion` de 21 chars en bitácora con límite 20;
      se amplían columnas de `rida.bitacora`.
    - `_obt_entrega_contexto` no devolvía `estado_despacho`, lo que bloqueaba
      entregas por familia.
    - `crear_nea` y `crear_pecosa` antiguos faltaban `id_entrega` en movimientos.
    - `GET /almacenes/cobertura/necesidades-rida` usaba `f.id_municipio` y
      `s.id_formulario_rida`, columnas inexistentes.

## 3. Archivos

### Nuevos

| Archivo | Contenido |
|---|---|
| `database/migrations/v2.79.0_almacen_despacho_operativo.sql` | FK `rida.entrega.id_almacen` a `rida.almacen`, campos de actas, tabla `rida.entrega_maquinaria`, roles AH, reconstrucción inactiva, ampliación de bitácora. |
| `despliegue/migraciones/v2.79.0_almacen_despacho_operativo.sql` | Espejo textual de la migración. |
| `api/rehabilitacion_insumos/schemas.py` | Esquemas de operación rehab. |
| `api/rehabilitacion_insumos/service.py` | Operación rehab: expediente, PECOSA, maquinaria, entrega municipio, descargo. |
| `cambios_replicacion/RIDA_operatividad_ah_umee_rehab_v279.md` | Este handoff. |

### Modificados

| Archivo | Cambio |
|---|---|
| `api/almacenes/schemas.py` | `PECOSACreate.despachar`; actas, maquinaria, sync lote. |
| `api/almacenes/service.py` | `crear_pecosa` GENERADA sin stock; `despachar_pecosa`; listar/obtener PECOSA; listar/obtener NEA; crear actas; maquinaria; `entregar_beneficiario` exige DESPACHADA; corrige `cobertura_necesidades_rida`. |
| `api/almacenes/router.py` | Nuevas rutas: `GET /almacenes/entradas`, `GET /almacenes/entradas/{id}`, `GET /almacenes/salidas`, `GET /almacenes/solicitudes/{id}/pecosas`, `GET /almacenes/salidas/{id_entrega}`, `POST /almacenes/salidas/{id_entrega}/despachar`, `POST .../acta-municipio`, `POST .../descargo`, `POST /almacenes/solicitudes/{id}/maquinaria`. Rutas estáticas se registran antes de `/{id_almacen}` para que FastAPI no las capture. |
| `api/ayuda_humanitaria/schemas.py` | `OrdenDespachoCreate` con `fecha_salida` y `nombre_quien_recibe`; import `date`. |
| `api/ayuda_humanitaria/service.py` | Orden idempotente usando almacén operativo, despacho con stock, roles reales, cierre con evidencia, respuesta AH compatible con `AprobacionesAyudaResponse`. |
| `api/ayuda_humanitaria/router.py` | `/iniciar` devuelve esquema validado. |
| `api/umee/schemas.py` | `ExpedienteUmeeEnviarRequest`. |
| `api/umee/service.py` | `validar_scope_expediente` incluye etapa; `enviar_expediente` con checklist y motor. |
| `api/umee/router.py` | `POST /rida/umee/expedientes/{id}/enviar`. |
| `api/rehabilitacion_insumos/router.py` | Monta motor genérico + endpoints operativos. |
| `api/rida/solicitudes/router.py` | Corrige import de motor para rechazar. |
| `api/rida/procesos/schemas.py` | `puede_iniciar`. |
| `api/rida/procesos/service.py` | ENVIADA/BORRADOR aparece como `INICIAR_MOTOR`. |
| `api/rida/procesos/router.py` | `POST /rida/procesos/{id}/iniciar`. |
| `api/motor_aprobacion/service.py` | `_validar_gate` operativo. |
| `api/ond/service.py` | `rida_operacion`, `rida_maquinaria`, métricas rehab. |
| `api/ond/router.py` | `GET /ond/rida/operacion`, `GET /ond/rida/maquinaria`. |
| `docs/MOTOR_APROBACION_RIDA.md` | Nueva sección 12: flujo operativo por botón con ejemplos, API calls y esquemas visuales para AH, UMEE y Rehabilitación e Insumos, aclarando que son las 3 modalidades operativas; Almacenes/Bandeja/OND son soporte. |
| `docs/manual/01-acceso-y-roles.md`, `docs/manual/05-solicitudes-workflow.md`, `docs/manual/07-reportes.md`, `docs/02-autenticacion-y-roles.md`, `doc_rida.md`, `APROBACIONES_RIDA.md`, `AYUDA_HUMANITARIA_BACKEND.md` | Actualización de rutas, roles AH, gates, stock al despacho, UMEE enviar, operación rehab y OND nuevos. |

## 4. Migraciones

```bash
psql "$DATABASE_URL" -v ON_ERROR_STOP=1 -f database/migrations/v2.79.0_almacen_despacho_operativo.sql
psql "$DATABASE_URL" -v ON_ERROR_STOP=1 -f database/migrations/v2.79.0_almacen_despacho_operativo.sql
```

Aplicada dos veces en dev. Segunda pasada con NOTICEs de objetos existentes y
`COMMIT`.

Espejo verificado:

```bash
diff -q database/migrations/v2.79.0_almacen_despacho_operativo.sql despliegue/migraciones/v2.79.0_almacen_despacho_operativo.sql
```

## 5. BD — objetos creados/alterados

### `rida.entrega`

- FK `id_almacen` alterada de `rida.cat_almacen` a `rida.almacen`.
- Índice nuevo `idx_entrega_id_almacen`.
- Nuevas PECOSAs se crean con:
  - `estado='AUTORIZADA'`
  - `estado_despacho='GENERADA'`
  - sin `almacen_movimiento`
  - `entrega_detalle.cantidad_despachada=0`.

### `rida.acta_entrega`

Columnas nuevas:

- `tipo VARCHAR(35) NOT NULL DEFAULT 'ACTA_ENTREGA'`
  - CHECK: `ACTA_ENTREGA`, `ACTA_ENTREGA_MUNICIPIO`, `ACTA_DESCARGO`, `ACTA_RECEPCION_UMEE`.
- `id_municipio INTEGER NULL REFERENCES shared.municipio(id)`
- `nombre_recibe VARCHAR(150) NULL`
- `cargo_recibe VARCHAR(100) NULL`
- `ci_recibe VARCHAR(20) NULL`
- `lat NUMERIC(9,6) NULL`
- `lon NUMERIC(9,6) NULL`
- `hora_dispositivo TIMESTAMP NULL`

Índices:

- `idx_acta_entrega_tipo`
- `idx_acta_entrega_municipio`

### `rida.v_entrega_evidencia_cumplimiento`

Recree la vista y agrega:

- `id_acta_entrega`
- `acta_tipo`
- `fuente`
- `dispositivo_id`
- `solicitud_etapa`
- `id_municipio`
- `id_departamento`

### `rida.entrega_maquinaria` (nueva)

| Columna | Tipo | Reglas |
|---|---|---|
| `id_entrega_maquinaria` | BIGSERIAL | PK |
| `local_uuid` | UUID | UNIQUE NOT NULL default `gen_random_uuid()` |
| `id_solicitud` | INTEGER | NOT NULL FK `rida.solicitud` |
| `id_entrega` | BIGINT | NULL FK `rida.entrega` |
| `id_insumo_rehabilitacion` | INTEGER | NULL FK `rida.cat_insumo_rehabilitacion` |
| `tipo_maquinaria` | VARCHAR(80) | NULL |
| `placa` | VARCHAR(30) | NULL |
| `operador_nombre` | VARCHAR(150) | NULL |
| `operador_ci` | VARCHAR(20) | NULL |
| `cantidad_horas` | NUMERIC(12,2) | NOT NULL ≥0 |
| `cantidad_dias` | NUMERIC(12,2) | NULL ≥0 |
| `fecha_desde`/`fecha_hasta` | TIMESTAMP | NULL |
| `lat`/`lon` | NUMERIC | NULL |
| `fuente` | VARCHAR(10) | CHECK ONLINE/OFFLINE |
| `dispositivo_id` | VARCHAR(100) | NULL |
| `observaciones` | TEXT | NULL |
| `id_usuario_crea`/`modifica` | INTEGER | FK usuarios |
| `fecha_creacion`/`modificacion` | TIMESTAMP | default NOW |

Índices: `idx_maquinaria_solicitud`, `idx_maquinaria_entrega`,
`idx_maquinaria_insumo`, `idx_maquinaria_fecha`, `idx_maquinaria_dispositivo`.

### `rida.bitacora`

Ampliadas:

- `accion VARCHAR(80)`
- `tipo_evento VARCHAR(80)`
- `estado_resultante VARCHAR(40)`
- `nivel VARCHAR(80)`

### Workflows

AH roles actualizados:

```text
evaluacion     {3,9}
determinacion  {3,9}
autorizacion   {3,9}
almacen        {14,3,9}
despacho       {14,9}
entrega        {6,3,9}
cierre         {3,9}
```

Reconstrucción:

```text
rida.cat_modalidad.codigo='REHABILITACION_RECONSTRUCCION' activo=false
```

## 6. APIs y esquemas

### Almacenes

| Método | Ruta | Cambio |
|---|---|---|
| POST | `/api/v2/almacenes/{id_almacen}/salidas` | Crea PECOSA `GENERADA`; con `despachar:true` la despacha y mueve stock. |
| GET | `/api/v2/almacenes/entradas` | Listado paginado de NEA por almacén/fecha/tipo. |
| GET | `/api/v2/almacenes/entradas/{id_entrada}` | Detalle de NEA con detalle. |
| GET | `/api/v2/almacenes/salidas` | Listado paginado de PECOSAs con filtros. |
| GET | `/api/v2/almacenes/solicitudes/{id_solicitud}/pecosas` | Listado paginado de PECOSAs por solicitud. |
| GET | `/api/v2/almacenes/salidas/{id_entrega}` | Detalle: PECOSA, detalle, movimientos, entregas, maquinaria, actas. |
| POST | `/api/v2/almacenes/salidas/{id_entrega}/despachar` | Valida stock, crea SALIDA, marca DESPACHADA. |
| POST | `/api/v2/almacenes/salidas/{id_entrega}/acta-municipio` | Acta `ACTA_ENTREGA_MUNICIPIO`; marca entrega. |
| POST | `/api/v2/almacenes/salidas/{id_entrega}/descargo` | Acta `ACTA_DESCARGO`. |
| POST | `/api/v2/almacenes/solicitudes/{id_solicitud}/maquinaria` | Alta simple de maquinaria/horas. |

Ejemplo:

```bash
curl -s -X POST http://localhost:8000/api/v2/almacenes/2/salidas \
  -H "Authorization: Bearer $TOKEN" \
  -H "Content-Type: application/json" \
  -d '{
    "id_solicitud": 103,
    "fecha_salida": "2026-11-28",
    "nombre_quien_recibe": "Unidad Militar",
    "motivo": "prueba respuesta",
    "despachar": true,
    "detalle": [{"id_articulo": 15, "cantidad": 1}]
  }'
```

Respuesta observada:

```json
{
  "id_entrega": 10,
  "nro_orden": "PECOSA-2026-000010",
  "tipo": "EQUIPAMIENTO_UMEE",
  "estado": "AUTORIZADA",
  "estado_despacho": "GENERADA",
  "despacho": {
    "despachado": true,
    "estado": "DESPACHADA",
    "movimientos_creados": 1
  }
}
```

### Ayuda humanitaria

- `POST /api/v2/ayuda-humanitaria/expedientes/{id}/orden-despacho`
  - idempotente si ya existe PECOSA;
  - si existe y `almacen` pendiente y etapa `APROBADA`, aprueba `almacen`;
  - si no existe, crea PECOSA `GENERADA` vía almacenes.
- `POST /api/v2/ayuda-humanitaria/expedientes/{id}/despachar`
  - llama `despachar_pecosa`;
  - aprueba `despacho` con usuario real.
- `POST /api/v2/ayuda-humanitaria/expedientes/{id}/cerrar`
  - idempotente si ya `CERRADA`;
  - requiere evidencia foto por familia.

### UMEE

| Método | Ruta | Descripción |
|---|---|---|
| POST | `/api/v2/rida/umee/expedientes/{id}/enviar` | Envía `BORRADOR/ENVIADA → EN_APROBACION` e inicia `RESPUESTA_INMEDIATA`. |

Regla: exige checklist instancia 1 UMEE completo.

Respuesta observada:

- `POST /enviar` sin checklist: `409`.
- `POST /enviar` sobre 103 ya en motor: `201`, `enviado=false`, etapa
  `EN_APROBACION`.

### Rehabilitación e insumos

| Método | Ruta | Descripción |
|---|---|---|
| GET | `/api/v2/rida/rehabilitacion-insumos/expedientes/{id}/operacion` | Resumen operativo completo. |
| POST | `/api/v2/rida/rehabilitacion-insumos/expedientes/{id}/pecosa` | Crea PECOSA `INSUMOS_REHABILITACION`. |
| POST | `/api/v2/rida/rehabilitacion-insumos/expedientes/{id}/maquinaria` | Registra horas/días maquinaria. |
| POST | `/api/v2/rida/rehabilitacion-insumos/expedientes/{id}/entrega-municipio` | Acta entrega municipio. |
| POST | `/api/v2/rida/rehabilitacion-insumos/expedientes/{id}/descargo` | Acta descargo. |

### Procesos/bandeja

| Método | Ruta | Cambio |
|---|---|---|
| GET | `/api/v2/rida/procesos/mis-pendientes` | Incluye `ENVIADA/BORRADOR` como `nivel_actual=INICIAR_MOTOR`. |
| POST | `/api/v2/rida/procesos/{id_solicitud}/iniciar` | Inicia motor desde bandeja; si UMEE en BORRADOR llama `enviar_expediente`. |

### OND

| Método | Ruta | Cambio |
|---|---|---|
| GET | `/api/v2/ond/rida/kpi` | Agrega métricas AH/rehab/maquinaria/actas. |
| GET | `/api/v2/ond/rida/rehabilitacion` | Reporte PECOSAs rehab. |
| GET | `/api/v2/ond/rida/operacion` | Resumen operativo por municipio/motor. |
| GET | `/api/v2/ond/rida/maquinaria` | Listado de maquinaria registrada. |

OND no cambió de autenticación: sigue público como estaba.

## 7. Verificación observada

### AH E2E

Solicitud `106`:

- iniciar motor desde bandeja: `200`.
- evaluación: `200`.
- determinación: `200`.
- autorizar: `200`, etapa `APROBADA`.
- orden: `201`, PECOSA `9` `GENERADA`.
- despacho: `200`, etapa `ENTREGA`.
- sync entrega familia `35`: `creados=1`.
- evidencia offline `FOTO_IDENTIFICACION`: `SINCRONIZADO`.
- cerrar: `200`, etapa `CERRADA`.

### UMEE E2E

Solicitud `103`:

- `POST /enviar`: idempotente, etapa `EN_APROBACION`.
- PECOSA `10` tipo `EQUIPAMIENTO_UMEE`, despachada con `movimientos_creados=1`.
- aprobaciones `conformacion`, `requerimiento`, `factibilidad`, `autorizacion`,
  `suministro`, `entrega`: `200`.
- cierre: `200`, etapa `CERRADA`.

### Rehab E2E

Solicitud `112`:

- PECOSA `7` `INSUMOS_REHABILITACION`:
  - crear: `AUTORIZADA/GENERADA`, stock sin descuento.
  - `/despachar`: `DESPACHADA`, movimiento `SALIDA`, stock baja.
- maquinaria:
  ```json
  {"id_entrega_maquinaria":1,"id_insumo_rehabilitacion":20,"cantidad_horas":12,"cantidad_dias":2}
  ```
- `entrega-municipio`: acta `3`.
- `descargo`: acta `4`.
- operación: `pendientes=[]`.

### OND

`GET /api/v2/ond/rida/operacion?todos=true` devolvió grupos AH/UMEE/Rehab con
métricas:

- AH: PECOSAs, entregas, actas, cerradas.
- UMEE: motor `RESPUESTA_INMEDIATA`.
- Rehab: `pecosas_rehab`, `horas_maquinaria`, `actas_descargo`.

`GET /api/v2/ond/rida/maquinaria?todos=true` devolvió 1 registro de
`VIA-002` para solicitud 112.

### Almacenes

- `GET /api/v2/almacenes/entradas?todos=true`: `HTTP 200`, 1 entrada NEA.
- `GET /api/v2/almacenes/entradas/3`: `HTTP 200`, 1 detalle.
- `GET /api/v2/almacenes/salidas?todos=true`: `HTTP 200`, 7 PECOSAs operativas.
- `GET /api/v2/almacenes/cobertura/necesidades-rida?id_municipio=70101`:
  `HTTP 200`, devuelve filas de cobertura.

## 8. Notas / pendientes

- No se implementó Reconstrucción; la modalidad queda inactiva en catálogo.
- Maquinaria es solo registro simple; no controla partes diarios, combustible,
  GPS por día, operador con offline ni validación horómetro.
- La API de bandeja sigue con filtrado/paginación en memoria para `motor`/`estado`
  derivado; operativo para volúmenes actuales, mejorable.
- OND sigue público como estaba, según decisión.
- Dump regenerado en dev: `despliegue/dump/db_sinagersat_20261128_062041.sql`
  (ignorado por Git por `despliegue/dump/.gitignore`; sirve como paquete local/gemelo).
- Rollback DB:

```sql
BEGIN;
ALTER TABLE rida.entrega DROP CONSTRAINT IF EXISTS entrega_id_almacen_fkey;
ALTER TABLE rida.entrega
    ADD CONSTRAINT entrega_id_almacen_fkey
    FOREIGN KEY (id_almacen) REFERENCES rida.cat_almacen(id_almacen);

DROP INDEX IF EXISTS rida.idx_entrega_id_almacen;
DROP VIEW IF EXISTS rida.v_entrega_evidencia_cumplimiento;
DROP TABLE IF EXISTS rida.entrega_maquinaria;
ALTER TABLE rida.acta_entrega
    DROP COLUMN IF EXISTS tipo,
    DROP COLUMN IF EXISTS id_municipio,
    DROP COLUMN IF EXISTS nombre_recibe,
    DROP COLUMN IF EXISTS cargo_recibe,
    DROP COLUMN IF EXISTS ci_recibe,
    DROP COLUMN IF EXISTS lat,
    DROP COLUMN IF EXISTS lon,
    DROP COLUMN IF EXISTS hora_dispositivo;
UPDATE rida.workflow_nivel wn
SET roles = ARRAY[3,9]
FROM rida.workflow_definicion wd
WHERE wn.id_workflow = wd.id_workflow
  AND wd.codigo = 'AYUDA_HUMANITARIA'
  AND wn.nivel IN ('almacen','despacho','entrega','cierre');
UPDATE rida.cat_modalidad SET activo = TRUE WHERE codigo = 'REHABILITACION_RECONSTRUCCION';
COMMIT;
```
