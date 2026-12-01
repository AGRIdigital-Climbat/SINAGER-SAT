# RIDA — Donantes y apoyo externo (instituciones/ONG) (v2.73.0)

## 1. Objetivo
Registrar ayuda externa de instituciones/ONG y otros donantes, tanto si ingresa a almacén como si se entrega directamente, sin modificar empadronamiento ni necesidades. Incluye catálogo de donantes y reportes OND.

## 2. Archivos
### NUEVOS
- `database/migrations/v2.73.0_rida_apoyo_externo_donantes.sql`
- `despliegue/migraciones/v2.73.0_rida_apoyo_externo_donantes.sql`
- `api/rida/donantes/__init__.py`, `schemas.py`, `service.py`, `router.py`
- `api/rida/apoyos_externos/__init__.py`, `schemas.py`, `service.py`, `router.py`
- `cambios_replicacion/RIDA_donantes_apoyo_externo_v273.md`

### MODIFICADOS
- `api/main.py`
- `api/ond/router.py`
- `api/ond/service.py`
- `doc_rida.md`
- `cambios_replicacion/INSTRUCCIONES.md`

## 3. Migración
- Archivo exacto: `database/migrations/v2.73.0_rida_apoyo_externo_donantes.sql`.
- Espejo idéntico verificado.
- Idempotente: `ADD COLUMN IF NOT EXISTS`, `CREATE TABLE IF NOT EXISTS`, `CREATE INDEX IF NOT EXISTS`.
- Comando:
```bash
psql "$DATABASE_URL" -v ON_ERROR_STOP=1 -f database/migrations/v2.73.0_rida_apoyo_externo_donantes.sql
```

## 4. BD
- `rida.proveedor`: columna nueva `tipo_donante` con check `INSTITUCION, ONG, GOBIERNO, EMPRESA, OTRO`.
- Nueva tabla `rida.apoyo_externo` con donante, evento/solicitud, geo, familia/persona, artículo, cantidad, unidad, peso/volumen/valor, fecha, documento, observaciones y auditoría.
- Índices por proveedor, evento, solicitud, geo, familia, fecha.

## 5. APIs RIDA
- `/api/v2/rida/donantes`: CRUD de donantes.
- `/api/v2/rida/apoyos-externos`: CRUD de ayuda externa directa.

## 6. APIs OND
- `/api/v2/ond/rida/donantes`: reporte por donante.
- `/api/v2/ond/rida/apoyos-externos`: reporte paginado de apoyos externos.

## 7. Cuándo usar
- Ayuda física que entra a almacén: NEA tipo `DONACION` en `/api/v2/almacenes/{id}/entradas`.
- Ayuda directa sin pasar por almacén: `/api/v2/rida/apoyos-externos`.
- Reportes por donante/cantidad/volumen: `/api/v2/ond/rida/donantes` y `/apoyos-externos`.
- Catálogo de donantes: `/api/v2/rida/donantes`.

## 8. Verificación
- `py_compile` OK.
- `import api.main` OK.
- CRUD donante/apoyo externo y reportes OND probados con TestClient: 200/201.
- API reiniciada.

## 9. Notas
- No se modificó empadronamiento ni registro de necesidades.
- La ayuda directa no altera stock.
- Si la ayuda directa luego se recibe físicamente, crear NEA tipo `DONACION` y vincular `id_almacen_entrada`.
