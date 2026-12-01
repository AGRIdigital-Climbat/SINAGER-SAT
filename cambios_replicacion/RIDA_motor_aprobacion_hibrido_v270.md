# RIDA — Motor de aprobación híbrido (v2.70.0)

## 1. Contexto
- Esquema: `rida` (tablas nuevas `workflow_definicion`, `workflow_nivel`, `workflow_aprobacion`).
- Módulos: `api/motor_aprobacion`, `api/respuesta_inmediata`, `api/ayuda_humanitaria`, `api/rehabilitacion_insumos`, `api/rida/solicitudes`.
- Migración: `database/migrations/v2.70.0_workflow_motor_rida.sql` (espejo idéntico en `despliegue/migraciones/`).
- Fecha: 2026-11-27.
- Rama: working tree (sin commit al redactar).

## 2. Objetivo y decisiones
- Reconstruir limpio los motores de aprobación RIDA (no EDAN).
- Motor híbrido: núcleo común + workflows configurables por superadmin.
- Sin multi-firma: un nivel = un rol responsable.
- Motor solo aprobación: no calcula kits/necesidades ni genera dispatch/acta.
- UMEE comandos/requerimientos quedan fuera del motor.
- Workflows iniciales: respuesta inmediata, ayuda humanitaria, rehabilitación e insumos.

## 3. Archivos
### NUEVOS
- `api/motor_aprobacion/__init__.py`
- `api/motor_aprobacion/service.py`
- `api/motor_aprobacion/schemas.py`
- `api/motor_aprobacion/router_factory.py`
- `api/respuesta_inmediata/router.py`
- `api/rehabilitacion_insumos/router.py`
- `api/ayuda_humanitaria/motor_router.py`
- `database/migrations/v2.70.0_workflow_motor_rida.sql`
- `despliegue/migraciones/v2.70.0_workflow_motor_rida.sql`

### MODIFICADOS
- `api/main.py` — imports y registro de routers.
- `api/ayuda_humanitaria/router.py` — approval endpoints ahora usan motor común.
- `api/rida/solicitudes/router.py` — eliminados endpoints cat-cadena-aprobacion, aprobacion GET/PUT y legacy shims.
- `api/rida/solicitudes/service.py` — `obtener_solicitud` y `eliminar_solicitud` usan `workflow_aprobacion`.

## 4. Migraciones
- Archivo exacto: `database/migrations/v2.70.0_workflow_motor_rida.sql`.
- Espejo idéntico: `despliegue/migraciones/v2.70.0_workflow_motor_rida.sql` (`diff -q` OK).
- Idempotente: `CREATE TABLE IF NOT EXISTS`, `ON CONFLICT`, `DROP TABLE IF EXISTS`.
- Comando: `psql "$DATABASE_URL" -v ON_ERROR_STOP=1 -f database/migrations/v2.70.0_workflow_motor_rida.sql`.

## 5. BD
Tablas nuevas:
- `rida.workflow_definicion`: `id_workflow`, `codigo` (unique), `nombre`, `id_modalidad`, `activo`, `fecha_creacion`.
- `rida.workflow_nivel`: `id_workflow_nivel`, `id_workflow` FK, `nivel`, `orden`, `roles` int[], `alcance`, `etapa_exigida`, `etapa_resultante`, `docs_requeridos` int[], `gate_code`, `activo`; unique `(id_workflow, nivel)`.
- `rida.workflow_aprobacion`: `id_aprobacion`, `id_solicitud` FK, `id_workflow` FK, `nivel`, `estado` check, `observacion`, `por`, `fecha`, `id_usuario_devolucion`, `fecha_devolucion`; unique `(id_solicitud, nivel)`.
- Índices: `idx_workflow_aprobacion_solicitud`, `idx_workflow_nivel_workflow`.

Tablas eliminadas:
- `rida.aprobaciones_solicitud`
- `rida.aprobacion_cadena`
- `rida.aprobaciones_ayuda_humanitaria`
- `rida.aprobacion_cadena_ayuda`

## 6. APIs
Nuevos endpoints:
- `POST /api/v2/rida/respuesta-inmediata/expedientes/{id_solicitud}/iniciar`
- `GET /api/v2/rida/respuesta-inmediata/expedientes/{id_solicitud}/aprobacion`
- `PUT /api/v2/rida/respuesta-inmediata/expedientes/{id_solicitud}/aprobacion/{nivel}`
- `POST /api/v2/rida/respuesta-inmediata/expedientes/{id_solicitud}/rechazar`
- Mismos 4 para `/api/v2/rida/ayuda-humanitaria/...`
- Mismos 4 para `/api/v2/rida/rehabilitacion-insumos/...`

Ayuda humanitaria legacy (`/api/v2/ayuda-humanitaria`) mantiene operación (kits, dispatch, acta) pero approval ahora usa motor común.

## 7. Verificación
SQL:
```sql
SELECT count(*) FROM rida.workflow_definicion; -- 3
SELECT count(*) FROM rida.workflow_nivel; -- 23
SELECT to_regclass('rida.aprobaciones_solicitud'); -- NULL
```
curl (con token):
```bash
curl -X POST http://host/api/v2/rida/ayuda-humanitaria/expedientes/25/iniciar -H "Authorization: Bearer $TOKEN"
curl http://host/api/v2/rida/ayuda-humanitaria/expedientes/25/aprobacion -H "Authorization: Bearer $TOKEN"
```

## 8. Replicación
1. Backup: `bash despliegue/scripts/generar_dump.sh`.
2. `git pull`.
3. `pip install -r requirements.txt`.
4. Migración: `psql "$DATABASE_URL" -v ON_ERROR_STOP=1 -f database/migrations/v2.70.0_workflow_motor_rida.sql`.
5. Reiniciar API.
6. Verificar SQL/curl.

## 9. Notas
- EDAN no se tocó.
- UMEE comandos/requerimientos quedan fuera del motor.
- Motor solo aprobación; cálculos y dispatch siguen en módulos operativos.
- Compatibilidad: endpoints legacy de aprobación RIDA eliminados; frontend debe migrar a los nuevos endpoints.
SQL
echo done