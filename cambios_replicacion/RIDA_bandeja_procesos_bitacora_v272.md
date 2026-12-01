# RIDA — Bandeja de procesos unificada y bitácora enriquecida (v2.72.0)

## 1. Objetivo
Agregar una bandeja unificada para los 3 motores RIDA (`RESPUESTA_INMEDIATA`, `AYUDA_HUMANITARIA`, `REHABILITACION_INSUMOS`) y un seguimiento tipo DHL/FedEx basado en `rida.bitacora`, incluyendo acciones operativas y documentos. No se modifica EDAN.

## 2. Decisiones
- Una sola bandeja unificada por ser procesos del mismo RIDA padre.
- `mis-pendientes` deriva los procesos accionables por rol/alcance del usuario.
- El seguimiento muestra timeline completo, niveles, documentos y siguiente paso.
- No se crean notificaciones persistentes con leído/no leído; el estado se deriva.
- La bitácora se enriquece con `motor`, `id_workflow`, `nivel`, `tipo_evento` y `metadata`.
- Se mantienen `/rida/solicitudes` para CRUD/documentos/bitácora y se agrega `/rida/procesos` para bandeja/seguimiento.
- El `estado_global` de `/rida/solicitudes` se calcula con el workflow real de la modalidad.

## 3. Archivos
### NUEVOS
- `database/migrations/v2.72.0_rida_bitacora_proceso.sql`
- `despliegue/migraciones/v2.72.0_rida_bitacora_proceso.sql`
- `api/rida/procesos/__init__.py`
- `api/rida/procesos/schemas.py`
- `api/rida/procesos/service.py`
- `api/rida/procesos/router.py`
- `cambios_replicacion/RIDA_bandeja_procesos_bitacora_v272.md`

### MODIFICADOS
- `api/main.py`
- `api/motor_aprobacion/service.py`
- `api/rida/solicitudes/service.py`
- `api/rida/solicitudes/schemas.py`
- `api/ayuda_humanitaria/service.py`
- `docs/MOTOR_APROBACION_RIDA.md`
- `cambios_replicacion/INSTRUCCIONES.md`

## 4. Migración
- Archivo exacto: `database/migrations/v2.72.0_rida_bitacora_proceso.sql`.
- Espejo idéntico verificado con `diff -q`.
- Idempotente: `ADD COLUMN IF NOT EXISTS`, `CREATE INDEX IF NOT EXISTS`.
- Comando:
```bash
psql "$DATABASE_URL" -v ON_ERROR_STOP=1 -f database/migrations/v2.72.0_rida_bitacora_proceso.sql
```

## 5. Objetos de BD
- Tabla modificada: `rida.bitacora`.
- Columnas nuevas:
  - `motor VARCHAR(50)`
  - `id_workflow INTEGER REFERENCES rida.workflow_definicion(id_workflow)`
  - `nivel VARCHAR(50)`
  - `tipo_evento VARCHAR(50)`
  - `metadata JSONB NOT NULL DEFAULT '{}'::jsonb`
- Índices nuevos:
  - `idx_bitacora_motor`
  - `idx_bitacora_workflow`
  - `idx_bitacora_nivel`
  - `idx_bitacora_fecha_desc`
- Backfill aplicado para filas históricas de `motor` e `id_workflow`.

## 6. APIs
Base general: `/api/v2/rida/procesos` (tag Swagger: `RIDA > Procesos (bandeja)`).

### 6.1 Bandeja
```http
GET /api/v2/rida/procesos
GET /api/v2/rida/procesos/mis-pendientes
```
Filtros: `motor`, `estado`, `id_modalidad`, `id_evento_rida`, `id_municipio`, `id_departamento`, `etapa`, `q`, `skip`, `limit`, `todos`.

### 6.2 Detalle y seguimiento
```http
GET /api/v2/rida/procesos/{id_solicitud}
GET /api/v2/rida/procesos/{id_solicitud}/seguimiento
```

### 6.3 Bitácora enriquecida
```http
GET /api/v2/rida/solicitudes/{id_solicitud}/bitacora
```
Campos nuevos: `motor`, `id_workflow`, `nivel`, `tipo_evento`, `metadata`, `usuario_nombre`, `usuario_rol_nombre`.

## 7. Variables de entorno
- `DATABASE_URL=postgresql://sinagersat:12345678@127.0.0.1:5432/db_sinagersat`
- No se agregan variables nuevas.

## 8. Servicios / workers
- Reiniciar servicio API principal (FastAPI/Uvicorn) después de `git pull`.
- No se agregan workers nuevos.
- Si existe worker de embeddings o tareas asíncronas, reiniciar solo si el despliegue lo requiere; esta migración no depende de ellos.

## 9. Pasos de replicación ordenados
1. Backup de BD.
2. `git pull` de la rama con los cambios.
3. Ejecutar migración `v2.72.0`.
4. Verificar espejo en `despliegue/migraciones/`.
5. Reiniciar API.
6. Ejecutar pruebas de importación y endpoints.

## 10. Idempotencia y rollback
- La migración es idempotente.
- Rollback de código: revertir commit/changes.
- Rollback de BD no es automático; si se requiere, dropear columnas/índices manualmente después de validar que no hay dependencias.

## 11. Verificación
SQL:
```sql
SELECT column_name
FROM information_schema.columns
WHERE table_schema='rida' AND table_name='bitacora'
  AND column_name IN ('motor','id_workflow','nivel','tipo_evento','metadata');

SELECT COUNT(*) FROM rida.bitacora WHERE motor IS NOT NULL;
```

curl:
```bash
curl http://host/api/v2/rida/procesos -H "Authorization: Bearer $TOKEN"
curl http://host/api/v2/rida/procesos/105/seguimiento -H "Authorization: Bearer $TOKEN"
```

## 12. Notas
- EDAN no se modificó.
- Las operaciones de ayuda humanitaria ahora registran eventos en la bitácora.
- La subida/eliminación de documentos registra eventos en la bitácora.
