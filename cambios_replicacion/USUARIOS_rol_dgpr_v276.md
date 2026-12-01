# RIDA/USUARIOS — Rol DGPR v2.76.0

## 1. Contexto

- Esquemas afectados: `usuarios`, `rida`.
- Módulos afectados: roles/permisos de usuarios; motor de aprobación híbrido de
  rehabilitación e insumos.
- Rama: `migraciones`.
- Base Git antes del cambio: `6835835`.
- Fecha: 2026-11-28.
- Cambio solicitado: "crea rol" para la Dirección General de Prevención y
  Reconstrucción (DGPR) dentro del flujo de rehabilitación e insumos.

## 2. Objetivo y decisiones

**Objetivo.** Crear el rol nacional `DGPR`, asignarle permisos RIDA y renombrar el
nivel del workflow `REHABILITACION_INSUMOS` que antes era `dgea` al nuevo nivel
`dgpr` con rol `19`.

Decisiones tomadas:

1. El nombre del rol es exactamente `DGPR`.
2. El rol es **nuevo** (id observado `19`); no se renombra ni se reemplaza al rol
   `16 DGEA`.
3. Permisos: `RIDA:CREATE`, `RIDA:READ`, `RIDA:UPDATE`.
4. **No** se asigna `RIDA:DELETE`; queda consistente con roles 15, 16 y 17.
5. El rol `19 DGPR` sustituye al rol 16/DGEA únicamente en el nivel nacional de
   rehabilitación e insumos: `dgea` → `dgpr`.
6. No se cambian usuarios existentes. Las cuentas de DGPR deberán asignarse después
   con `PUT /api/v2/usuarios/{id}` o `POST /api/v2/usuarios/`.
7. Dump final actualizado tras v2.77/v2.78:
   `despliegue/dump/db_sinagersat_20261128_044303.sql`
   (ignorado por Git por `despliegue/dump/.gitignore`; sirve como paquete local/gemelo).
8. No se modificó Python ni API; solo se aplicó la migración, se documentó y se
   ajustaron docs.

## 3. Archivos

### Nuevos

| Archivo | Contenido |
|---|---|
| `database/migrations/v2.76.0_rol_dgpr.sql` | Creación idempotente del rol `DGPR`, permisos RIDA y renombrado del nivel `dgea` → `dgpr` en el workflow `REHABILITACION_INSUMOS`. |
| `despliegue/migraciones/v2.76.0_rol_dgpr.sql` | Copia espejo exacta de la migración para el script/gemelo. |
| `cambios_replicacion/USUARIOS_rol_dgpr_v276.md` | Este handoff. |

### Modificados

| Archivo | Cambio |
|---|---|
| `docs/manual/01-acceso-y-roles.md` | Tabla de roles: se agrega `19 | DGPR`; rol 16 se describe como visador de `autorizacion` de respuesta inmediata; rol 15 pasa a `revision` en la observación rehabilitación. |
| `docs/manual/05-solicitudes-workflow.md` | Referencias de nivel `dgea` en el flujo de rehabilitación se actualizan a `dgpr` / rol 19; ejemplo curl a `.../aprobacion/dgpr`. |
| `docs/02-autenticacion-y-roles.md` | Tabla de roles y matriz de ejemplo agregan rol `19 DGPR`; nivel `dgpr` sustituye `dgea` en el ejemplo. |
| `docs/MOTOR_APROBACION_RIDA.md` | Nueva sección web-doc sobre rol DGPR, cadena de `REHABILITACION_INSUMOS`, endpoints y compatibilidad con `dgea`. |
| `doc_rida.md` | Nota en el resumen de motor RIDA sobre la cadena actual de rehabilitación e insumos con nivel `dgpr` / rol 19. |
| `APROBACIONES_RIDA.md` | Nota de v2.76.0 separando la cadena de rehabilitación (`dgpr`/rol 19) del flujo canónico legado (`dgea`/rol 16). |
| `cambios_replicacion/INSTRUCCIONES.md` | Fila índice para este cambio. |

## 4. Migraciones

- Migración: `database/migrations/v2.76.0_rol_dgpr.sql`
- Espejo: `despliegue/migraciones/v2.76.0_rol_dgpr.sql`
- Verificación de espejo: `diff -q database/migrations/v2.76.0_rol_dgpr.sql despliegue/migraciones/v2.76.0_rol_dgpr.sql` (sin salida = idéntico).
- Idempotencia:
  - `INSERT ... ON CONFLICT (nombre) DO NOTHING` para `usuarios.rol.nombre='DGPR'`.
  - `INSERT ... ON CONFLICT (id_rol, id_aplicacion, id_accion) DO NOTHING` para
    `usuarios.permiso`.
  - Bloque `DO $$` que solo renombra `dgea` a `dgpr` si `dgpr` no existe; si ya
    existe, refresca `roles = ARRAY[id DGPR]`.
- Aplicación local:

```bash
psql "$DATABASE_URL" -v ON_ERROR_STOP=1 -f database/migrations/v2.76.0_rol_dgpr.sql
```

- Resultado observado primera pasada:

```text
BEGIN
INSERT 0 1
INSERT 0 3
DO
COMMIT
```

- Segunda pasada local:

```text
BEGIN
INSERT 0 0
INSERT 0 0
DO
COMMIT
```

## 5. BD — objetos creados/alterados

### `usuarios.rol`

Nueva fila:

| id_rol | nombre | descripcion |
|---:|---|---|
| 19 | `DGPR` | `Direccion General de Prevencion y Reconstruccion: aprobacion nacional de rehabilitacion e insumos` |

No se altera la estructura de la tabla.

### `usuarios.permiso`

Nuevas filas:

| id_permiso | id_rol | aplicacion | accion |
|---:|---:|---|---|
| 260 | 19 | `RIDA` | `CREATE` |
| 261 | 19 | `RIDA` | `READ` |
| 262 | 19 | `RIDA` | `UPDATE` |

No se asignó `RIDA:DELETE`.

### `rida.workflow_nivel`

Fila alterada para workflow `REHABILITACION_INSUMOS` (`id_workflow=4`):

| id_workflow_nivel | nivel nuevo | orden | roles | alcance | etapa_exigida | etapa_resultante | gate_code |
|---:|---|---:|---|---|---|---|---|
| 24 | `dgpr` | 3 | `{19}` | `nacional` | `EN_APROBACION` | `EN_APROBACION` | vacío |

Cadena observada tras la migración:

```text
validacion {9}
viceministro {15}
dgpr {19}
revision {15}
suministro {17}
despacho {9}
entrega {6}
descargo {3,9}
```

## 6. APIs y esquemas

No hay endpoints nuevos ni cambios de código. Los endpoints existentes cambian su
respuesta porque leen BD.

### Endpoints afectados por datos

| Método | Ruta | Auth | Cambio |
|---|---|---|---|
| GET | `/api/v2/usuarios/roles` | JWT / catálogo usuarios | Incluye ahora el rol 19 `DGPR` cuando el módulo `SISTEMA` o catálogo abierto lo permite. |
| GET | `/api/v2/usuarios/roles/19` | JWT / catálogo usuarios | Retorna `DGPR` con permisos RIDA CREATE/READ/UPDATE. |
| GET | `/api/v2/usuarios/permisos/rol/19` | JWT / catálogo usuarios | Retorna permisos agrupados por aplicación. |
| POST | `/api/v2/rida/rehabilitacion-insumos/expedientes/{id_solicitud}/iniciar` | `module_permiso("RIDA")` | Si inicia el motor, crea `workflow_aprobacion` con nivel `dgpr`, no `dgea`. |
| GET | `/api/v2/rida/rehabilitacion-insumos/expedientes/{id_solicitud}/aprobacion` | `module_permiso("RIDA")` | La cadena incluye `dgpr` en orden 3, con roles `[19]`. |
| PUT | `/api/v2/rida/rehabilitacion-insumos/expedientes/{id_solicitud}/aprobacion/dgpr` | `module_permiso("RIDA")` | Nivel accionable por rol 19 o por superadmin/admin (1,2). |
| PUT | `/api/v2/rida/rehabilitacion-insumos/expedientes/{id_solicitud}/aprobacion/dgea` | `module_permiso("RIDA")` | Ahora devuelve 400 para `REHABILITACION_INSUMOS`: "Nivel no pertenece al workflow". |

Body de `PUT .../aprobacion/dgpr`:

```json
{
  "aprobado": true,
  "observacion": "opcional"
}
```

Respuesta exitosa esperada (recorte):

```json
{
  "success": true,
  "message": "Accion registrada",
  "data": {
    "id_solicitud": 112,
    "motor": "REHABILITACION_INSUMOS",
    "etapa": "EN_APROBACION",
    "cadena": [
      "validacion",
      "viceministro",
      "dgpr",
      "revision",
      "suministro",
      "despacho",
      "entrega",
      "descargo"
    ],
    "estado_global": "DGPR",
    "aprobaciones": {
      "dgpr": {
        "nivel": "dgpr",
        "orden": 3,
        "estado": "aprobado",
        "roles": [19],
        "alcance": "nacional",
        "puede_aprobar": false,
        "puede_devolver": true,
        "es_mio": true
      }
    }
  }
}
```

Obs: el ejemplo de éxito no se ejecutó en datos reales para no avanzar una
solicitud viva.

Errores observados:

| Caso | Código | `detail` |
|---|---:|---|
| GET sin token | 401 | Token inválido/no autenticado |
| PUT dgpr sin `observacion` cuando `aprobado=false` | 422 | Error de validación en los datos enviados |
| PUT dgpr como nivel no accionable | 409 | `Secuencia estricta: no es el nivel accionable` |
| PUT nivel viejo `dgea` en workflow rehab | 400 | `Nivel no pertenece al workflow` |

### Contratos que NO cambian

- No se cambió `api/motor_aprobacion/router_factory.py`.
- No se cambió `api/usuarios/*`.
- No se cambió el esquema `usuarios.rol`, `usuarios.permiso` ni
  `rida.workflow_nivel`.
- No se asignaron usuarios al rol 19.
- No se tocó la cadena de ayuda humanitaria ni respuesta inmediata.

## 7. Config/entorno

No hay variables nuevas.

- Usa `DATABASE_URL` del `.env` para aplicar la migración.
- No cambió `requirements.txt`.

## 8. Servicios/procesos

No aplica reinicio de servicios por código. La API lee BD al consultar. Para el
frontend sí conviene descartar caché de cadena/roles porque el nivel `dgea` pasa a
`dgpr`.

## 9. Replicación en el gemelo

0. Respaldo de seguridad antes de tocar nada:

```bash
bash despliegue/scripts/generar_dump.sh
ls -lh despliegue/dump/
```

1. Traer el paquete:

```bash
git pull origin migraciones
```

(El cambio está sin commit al redactar; si no se commitea antes, aplicar manualmente
`database/migrations/v2.76.0_rol_dgpr.sql`, `despliegue/migraciones/v2.76.0_rol_dgpr.sql`,
los docs y este handoff.)

2. Verificar espejo:

```bash
diff -q database/migrations/v2.76.0_rol_dgpr.sql despliegue/migraciones/v2.76.0_rol_dgpr.sql
```

3. Aplicar migración:

```bash
psql "$DATABASE_URL" -v ON_ERROR_STOP=1 -f database/migrations/v2.76.0_rol_dgpr.sql
```

4. Aplicar segunda vez para probar idempotencia:

```bash
psql "$DATABASE_URL" -v ON_ERROR_STOP=1 -f database/migrations/v2.76.0_rol_dgpr.sql
```

5. Verificar con SQL y curl (§10).

## 10. Verificación

### SQL esperado en origen/gemelo

```sql
SELECT id_rol, nombre, descripcion
FROM usuarios.rol
WHERE nombre = 'DGPR';
```

Resultado observado:

```text
 19 | DGPR | Direccion General de Prevencion y Reconstruccion: aprobacion nacional de rehabilitacion e insumos
```

```sql
SELECT r.nombre, a.codigo AS aplicacion, ac.codigo AS accion
FROM usuarios.permiso p
JOIN usuarios.rol r ON r.id_rol = p.id_rol
JOIN usuarios.aplicacion a ON a.id_aplicacion = p.id_aplicacion
JOIN usuarios.accion ac ON ac.id_accion = p.id_accion
WHERE r.nombre = 'DGPR'
ORDER BY ac.codigo;
```

Resultado observado:

```text
DGPR | RIDA | CREATE
DGPR | RIDA | READ
DGPR | RIDA | UPDATE
```

```sql
SELECT wd.codigo, wn.nivel, wn.orden, wn.roles, wn.alcance
FROM rida.workflow_definicion wd
JOIN rida.workflow_nivel wn ON wn.id_workflow = wd.id_workflow
WHERE wd.codigo = 'REHABILITACION_INSUMOS'
ORDER BY wn.orden;
```

Resultado observado:

```text
REHABILITACION_INSUMOS | validacion   | 1 | {9}   | departamental
REHABILITACION_INSUMOS | viceministro | 2 | {15}  | nacional
REHABILITACION_INSUMOS | dgpr         | 3 | {19}  | nacional
REHABILITACION_INSUMOS | revision     | 4 | {15}  | nacional
REHABILITACION_INSUMOS | suministro   | 5 | {17}  | nacional
REHABILITACION_INSUMOS | despacho     | 6 | {9}   | departamental
REHABILITACION_INSUMOS | entrega      | 7 | {6}   | municipal
REHABILITACION_INSUMOS | descargo     | 8 | {3,9} | nacional
```

### curl observado en local

Token usado: admin local (rol 1, bypass).

```bash
bash despliegue/scripts/... # no; en este repo se usó:
bash scripts/get_sinb_token.sh
TOKEN=$(cat /tmp/sinb_token)
```

```bash
curl -H "Authorization: Bearer $TOKEN" \
  http://localhost:8000/api/v2/usuarios/roles/19
```

HTTP 200 con:

```json
{
  "id_rol": 19,
  "nombre": "DGPR",
  "permisos": {"RIDA": ["CREATE", "READ", "UPDATE"]}
}
```

```bash
curl -s -H "Authorization: Bearer $TOKEN" \
  http://localhost:8000/api/v2/rida/rehabilitacion-insumos/expedientes/112/aprobacion
```

HTTP 200 con `"dgpr"` en `cadena` y `roles: [19]`.

```bash
curl -s -o /dev/null -w '%{http_code}\n' \
  http://localhost:8000/api/v2/rida/rehabilitacion-insumos/expedientes/112/aprobacion
```

HTTP esperado sin token: `401`.

```bash
curl -s -w '\nHTTP:%{http_code}\n' -X PUT -H "Authorization: Bearer $TOKEN" \
  -H 'Content-Type: application/json' \
  -d '{"aprobado":false,"observacion":"no corresponde todavia"}' \
  http://localhost:8000/api/v2/rida/rehabilitacion-insumos/expedientes/112/aprobacion/dgpr
```

HTTP observado: `409`; detail:
`Secuencia estricta: no es el nivel accionable`.

```bash
curl -s -w '\nHTTP:%{http_code}\n' -X PUT -H "Authorization: Bearer $TOKEN" \
  -H 'Content-Type: application/json' \
  -d '{"aprobado":true}' \
  http://localhost:8000/api/v2/rida/rehabilitacion-insumos/expedientes/112/aprobacion/dgea
```

HTTP observado: `400`; detail: `Nivel no pertenece al workflow`.

## 11. Notas

- Compatibilidad: el nivel viejo `dgea` ya no pertenece a
  `REHABILITACION_INSUMOS`. El frontend no debe esperar `dgea` en ese motor.
- Limitación pendiente: `api/rida/solicitudes/service.py` mantiene una matriz
  legada con `dgea`/rol 16 para el motor canónico antiguo; el flujo
  `REHABILITACION_INSUMOS` ya usa `rida.workflow_nivel`, por eso responde `dgpr`
  y rol 19. No se cambió esa matriz en este paquete.
- Rol 16 DGEA se conserva en BD y sigue siendo válido para
  `RESPUESTA_INMEDIATA.autorizacion` (`roles {15,16}`).
- Limitación pendiente: aún no hay usuarios asignados al rol 19.
- Limitación pendiente: los endpoints del motor rehabilitación siguen sin validar
  `gate_code`; este cambio solo define rol/nivel, no gates.
- Rollback manual:

```sql
BEGIN;
UPDATE rida.workflow_nivel
SET nivel='dgea', roles=ARRAY[16]
WHERE id_workflow=4 AND nivel='dgpr';

DELETE FROM usuarios.permiso WHERE id_rol=19;
DELETE FROM usuarios.rol WHERE id_rol=19 AND nombre='DGPR';
COMMIT;
```

Solo si nadie más ha quedado apuntando a rol 19 o nivel `dgpr`.
