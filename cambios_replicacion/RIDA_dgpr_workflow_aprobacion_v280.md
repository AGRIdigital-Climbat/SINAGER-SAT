# RIDA — Fila legada `dgea` → `dgpr` en workflow_aprobacion v2.80.0

## 1. Contexto

- Esquema afectado: `rida`.
- Módulo: `motor_aprobacion`, workflow `REHABILITACION_INSUMOS`.
- Rama: `migraciones`.
- Fecha: 2026-11-28.
- Detonante: prueba de API con rol 19 DGPR aprobando `dgpr` devolvía 200 pero el
  estado no avanzaba.

## 2. Objetivo y decisiones

Renombrar en las instancias de workflow ya creadas el nivel antiguo `dgea` al
nivel actual `dgpr`, para que las solicitudes rehabilitación iniciadas antes de
v2.76.0 puedan ser aprobadas por el rol 19.

Decisiones:

1. No se rehacen las solicitudes; se migra `rida.workflow_aprobacion`.
2. Si ya existe una fila `dgpr` para la misma solicitud, se elimina primero la
   fila legacy `dgea` para respetar la constraint
   `(id_solicitud, id_workflow, nivel)`.
3. Migración idempotente y aplicada dos veces en dev.
4. OND no cambió; sigue público.

## 3. Archivos

### Nuevos

| Archivo | Contenido |
|---|---|
| `database/migrations/v2.80.0_workflow_aprobacion_dgpr.sql` | Fix de filas `dgea` → `dgpr`. |
| `despliegue/migraciones/v2.80.0_workflow_aprobacion_dgpr.sql` | Espejo textual. |
| `cambios_replicacion/RIDA_dgpr_workflow_aprobacion_v280.md` | Este handoff. |

### Modificados

| Archivo | Cambio |
|---|---|
| `api/ayuda_humanitaria/service.py` | Nuevo `listar_cadena_flujo()` para catálogo AH real. |
| `api/ayuda_humanitaria/router.py` | Nuevo `GET /ayuda-humanitaria/aprobacion/cadena`. |
| `docs/MOTOR_APROBACION_RIDA.md` | Sección 13: matriz de acceso por endpoint, roles por nivel y pruebas observadas. |
| `cambios_replicacion/INSTRUCCIONES.md` | Índice del fix. |

## 4. Migración

```bash
psql "$DATABASE_URL" -v ON_ERROR_STOP=1 -f database/migrations/v2.80.0_workflow_aprobacion_dgpr.sql
psql "$DATABASE_URL" -v ON_ERROR_STOP=1 -f database/migrations/v2.80.0_workflow_aprobacion_dgpr.sql
```

Espejo verificado:

```bash
diff -q database/migrations/v2.80.0_workflow_aprobacion_dgpr.sql despliegue/migraciones/v2.80.0_workflow_aprobacion_dgpr.sql
```

## 5. BD — objetos/valores alterados

- `rida.workflow_aprobacion.nivel`
  - Antes: `dgea` en `REHABILITACION_INSUMOS`.
  - Después: `dgpr`.
- No se alteran columnas ni constraints; solo se limpian/renombran filas
  legacy.

## 6. APIs afectadas

| Método | Ruta | Cambio |
|---|---|---|
| `PUT` | `/api/v2/rida/rehabilitacion-insumos/expedientes/{id_solicitud}/aprobacion/dgpr` | Ahora puede avanzar realmente en solicitudes creadas con nivel legacy `dgea`. |
| `GET` | `/api/v2/rida/rehabilitacion-insumos/expedientes/{id_solicitud}/aprobacion` | `dgpr` refleja el estado real de `workflow_aprobacion`. |
| `GET` | `/api/v2/ayuda-humanitaria/aprobacion/cadena` | Nuevo catálogo de cadena AH desde `workflow_nivel`. |

## 7. Verificación observada

SQL antes:

```text
104 dgea pendiente
112 dgea pendiente
```

SQL después:

```text
104 dgpr pendiente
112 dgpr pendiente
```

API:

- `PUT dgpr` con rol 14: `403`.
- `PUT dgpr` con rol 19: `200`.
- `PUT despacho` con rol 9 sin PECOSA: `409 Gate no cumplido: falta PECOSA de rehabilitación`.
- `GET /ayuda-humanitaria/aprobacion/cadena`: `200` con rol 19 y `401` sin token.
- `GET /ayuda-humanitaria/expedientes/108/aprobacion`:
  - rol 3: `puede_aprobar evaluacion=true`.
  - rol 9: `puede_aprobar evaluacion=true`.
  - rol 14: ninguna acción en nivel `evaluacion`.
- OND públicos sin token: `kpi`, `operacion`, `maquinaria`, `rehabilitacion`,
  `evidencias`, `offline-sync` devuelven `200`.
- Endpoints privados sin token devuelven `401`.

## 8. Notas

- Dump regenerado tras fix/pruebas: `despliegue/dump/db_sinagersat_20261128_142424.sql`.
- Para probar roles sin credenciales existentes se registraron usuarios temporales
  `TEST_R3`, `TEST_R9`, `TEST_R14`, `TEST_R15`, `TEST_R16`, `TEST_R17`,
  `TEST_R19`; luego quedaron `activo=false`.
- El fix es de datos legacy; el motor nuevo ya crea filas con `dgpr`.
- Para frontend: puede cachear `/ayuda-humanitaria/aprobacion/cadena` como catálogo
  de cadena AH.
- Rollback no se recomienda; si se necesita revertir datos, se debería volver a
  renombrar `dgpr` a `dgea`, pero dejaría rotas las aprobaciones DGPR.
