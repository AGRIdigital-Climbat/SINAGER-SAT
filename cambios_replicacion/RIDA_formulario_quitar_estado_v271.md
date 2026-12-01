# RIDA — Eliminación de `formulario_rida.id_estado` (v2.71.0)

## 1. Contexto
- Esquema: `rida`.
- Módulo: `api/rida`.
- Migración: `database/migrations/v2.71.0_formulario_rida_quitar_estado.sql` (espejo idéntico en `despliegue/migraciones/`).
- Fecha: 2026-11-27.
- Rama: working tree (sin commit).

## 2. Objetivo y decisiones
- El estado global de la habilitación RIDA vive solo en `rida.evento_rida.id_estado`.
- Se elimina `rida.formulario_rida.id_estado` y `rida.cat_estado_formulario`.
- El empadronamiento ya no maneja estados por formulario.
- Cierre de habilitación sigue siendo manual vía `POST /rida/evento/{id}/cerrar`.

## 3. Archivos
### NUEVOS
- `database/migrations/v2.71.0_formulario_rida_quitar_estado.sql`
- `despliegue/migraciones/v2.71.0_formulario_rida_quitar_estado.sql`

### MODIFICADOS
- `api/rida/router.py` — eliminado endpoint `cat-estado-formulario` y filtro `id_estado` en listados.
- `api/rida/schemas.py` — eliminados `CatEstadoFormularioResponse` e `id_estado` en `FormularioRidaCreate/Update/Response`.
- `api/rida/service.py` — SQL, creación, actualización, habilitación y reportes sin `id_estado` ni join a `cat_estado_formulario`.

## 4. Migraciones
- Archivo exacto: `database/migrations/v2.71.0_formulario_rida_quitar_estado.sql`.
- Espejo idéntico verificado con `diff -q`.
- Idempotente: `DROP COLUMN IF EXISTS`, `DROP TABLE IF EXISTS`.
- Comando: `psql "$DATABASE_URL" -v ON_ERROR_STOP=1 -f database/migrations/v2.71.0_formulario_rida_quitar_estado.sql`.

## 5. BD
- Columna eliminada: `rida.formulario_rida.id_estado`.
- Tabla eliminada: `rida.cat_estado_formulario`.
- Estado global único: `rida.evento_rida.id_estado`.

## 6. APIs
- Eliminado: `GET /api/v2/rida/empadronamiento/cat-estado-formulario`.
- `GET /api/v2/rida/empadronamiento/formularios` ya no acepta `id_estado`.
- `GET /api/v2/rida/empadronamiento/formularios/mis` ya no acepta `id_estado`.
- `POST/PUT /api/v2/rida/empadronamiento/formularios` ya no aceptan `id_estado`.
- Estado global se consulta por evento: `GET /api/v2/rida/eventos/{id}`.

## 7. Verificación
SQL:
```sql
SELECT to_regclass('rida.cat_estado_formulario'); -- NULL
SELECT column_name FROM information_schema.columns WHERE table_schema='rida' AND table_name='formulario_rida' AND column_name='id_estado'; -- 0 filas
```
curl:
```bash
curl http://host/api/v2/rida/empadronamiento/formularios -H "Authorization: Bearer $TOKEN"
```

## 8. Replicación
1. Backup.
2. `git pull`.
3. Migración `v2.71.0`.
4. Reiniciar API.
5. Verificar SQL/curl.

## 9. Notas
- EDAN no se modificó.
- El estado de habilitación es manual y vive en `evento_rida`.
