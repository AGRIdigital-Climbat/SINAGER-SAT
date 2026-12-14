# EDAN_localidad_fuerza_mayor_v292.md

> **Actualización 2026-12-14:** la implementación final de la edición de fuerza mayor para rol 1 es `PUT /api/v2/edan/formularios/completo` (ver [`EDAN_rol1_edita_completo_v292.md`](EDAN_rol1_edita_completo_v292.md)). El `PUT /{id}/localidades/{id_localidad}` legacy queda restringido a roles 6/7 en el working tree actual; las referencias a rol 1 en este documento son el histórico de la primera implementación.

## 1. Contexto
- Esquema/módulo: `edan` (localidades EDAN). Tablas: `edan.edan_localidades`, `edan.edan`, `edan.edan_localidades_edicion_fuerza_mayor`.
- Rama: `release/terminado`. Estado: working tree (sin commit final; checkpoint previo `27c6ad2`). Fecha: 2026-12-12.
- Migración aplicada en dev: `v2.90.0_edan_localidad_edicion_fuerza_mayor.sql` (2 pasadas, idempotente).
- Endpoint final de fuerza mayor para rol 1: `PUT /api/v2/edan/formularios/completo` (documento completo). El `PUT /{id}/localidades/{id_localidad}` legacy queda restringido a roles 6/7 en el working tree actual.

## 2. Objetivo y decisiones
- Objetivo: permitir que rol 1 (`superadmin`) edite CUALQUIER localidad EDAN (no solo la propia) por fuerza mayor, con registro completo de auditoría: quién editó, cuándo, qué campos cambiaron, valores antes y después.
- Decisiones acordadas con el usuario:
  - Agregar 4 columnas a `edan.edan_localidades`: `edicion_fuerza_mayor` (bool), `id_usuario_editor_fuerza_mayor` (FK), `fecha_edicion_fuerza_mayor` (timestamp), `campos_editados_fuerza_mayor` (text).
  - Crear tabla de auditoría `edan.edan_localidades_edicion_fuerza_mayor` con valores antes/después en JSONB.
  - El flag `edicion_fuerza_mayor=true` indica al cliente que hubo edición de fuerza mayor; los campos cambiados están en `campos_editados_fuerza_mayor`. Si es `false`, el cliente ignora los campos de fuerza mayor.
  - Rol 1 puede editar cualquier localidad (propia o ajena). Rol 6 y 7 solo editan las suyas propias (sin fuerza mayor).
  - Si la localidad editada está consolidada (`id_edan` no nulo), los totales del EDAN padre (`total_poblacion_afectada`, `total_familias_afectadas`, `total_familias_damnificadas`) se recalculan automáticamente sumando sus localidades.
  - Solo los campos que realmente cambian (valor diferente al actual) se registran como "editados".
  - Rol 1 no usa `consolidar_auto` (eso solo lo hace rol 6).
- Rechazado: no agregar tabla de auditoría (se consideró insuficiente porque el cliente necesita saber qué campos cambiaron y los valores antes/después).

## 3. Archivos
### NUEVOS
- `database/migrations/v2.90.0_edan_localidad_edicion_fuerza_mayor.sql`: migración idempotente (agrega 4 columnas + tabla de auditoría + índices).
- `despliegue/migraciones/v2.90.0_edan_localidad_edicion_fuerza_mayor.sql`: espejo textual idéntico (`diff -q` OK).
- `cambios_replicacion/EDAN_localidad_fuerza_mayor_v292.md`: este handoff.

### MODIFICADOS
- `api/edan/schemas.py`:
  - `LocalidadCreate`: agrega `edicion_fuerza_mayor` (bool, default False), `id_usuario_editor_fuerza_mayor` (int|None), `fecha_edicion_fuerza_mayor` (str|None), `campos_editados_fuerza_mayor` (list[str]|None) — solo salida, rellenados por el servidor.
- `api/edan/service.py`:
  - `_build_localidad()`: agrega los 4 campos de fuerza mayor al dict de salida.
  - `update_localidad()`: nueva firma `(db, id_localidad, data, _user)`. Detecta fuerza mayor (rol 1 editando localidad ajena). Captura valores antes/después de los campos que cambian. Ejecuta UPDATE dinámico (solo los campos que se envían). Si es fuerza mayor: inserta en tabla de auditoría, actualiza las 4 columnas de fuerza mayor en la localidad. Si la localidad está consolidada, recalcula totales del EDAN padre mediante `_recalcular_totales_edan()`.
  - `_recalcular_totales_edan()`: nueva función que suma las localidades de un EDAN y actualiza los totales del cabecera.
- `api/edan/router.py`:
  - `PUT /{id}/localidades/{id_localidad}`: pasa `_user` a `service.update_localidad()`.
- `cambios_replicacion/INSTRUCCIONES.md`: fila `AX` agregada, mapa de commits y nota de working tree actualizados.

### FUERA DEL REPO
- `/etc/systemd/system/sinagersat-api.service`: sin cambio de contenido. Se reinició tras deploy (`systemctl restart sinagersat-api`; estado `active`, 3 workers, puerto 8000).

## 4. Migraciones
- Archivo: `database/migrations/v2.90.0_edan_localidad_edicion_fuerza_mayor.sql`.
- Espejo: `despliegue/migraciones/v2.90.0_edan_localidad_edicion_fuerza_mayor.sql` (idéntico, verificado con `diff -q`).
- Idempotencia: bloque `DO $$` que verifica existencia de columnas antes de `ALTER COLUMN`; `CREATE TABLE IF NOT EXISTS` y `CREATE INDEX IF NOT EXISTS` para la tabla de auditoría. Probado 2 pasadas: `BEGIN / DO / COMMIT` ambas veces sin error (NOTICE de "already exists" en 2ª pasada es esperado).
- Comando aplicación: `psql "$DATABASE_URL" -v ON_ERROR_STOP=1 -f database/migrations/v2.90.0_edan_localidad_edicion_fuerza_mayor.sql`.
- Orden relativo: aplicar tras v2.89.0 y antes de cualquier v2.91.0.

## 5. BD — objetos creados/alterados
- Tabla `edan.edan_localidades`:
  - Columna `edicion_fuerza_mayor`: boolean, NOT NULL, default `false`.
  - Columna `id_usuario_editor_fuerza_mayor`: integer, nullable, FK a `usuarios.usuario(id_usuario)`.
  - Columna `fecha_edicion_fuerza_mayor`: timestamp without time zone, nullable.
  - Columna `campos_editados_fuerza_mayor`: text, nullable.
- Tabla nueva `edan.edan_localidades_edicion_fuerza_mayor`:
  - `id_edicion_fuerza_mayor` serial PK.
  - `id_edan_localidad` integer NOT NULL, FK a `edan.edan_localidades(id_edan_localidad)` ON DELETE CASCADE.
  - `id_usuario_editor` integer NOT NULL, FK a `usuarios.usuario(id_usuario)`.
  - `fecha_edicion` timestamp without time zone NOT NULL DEFAULT now().
  - `campos_editados` text NOT NULL.
  - `valores_anteriores` jsonb nullable.
  - `valores_nuevos` jsonb nullable.
- Índices: `idx_edicion_fuerza_mayor_localidad`, `idx_edicion_fuerza_mayor_usuario`, `idx_edicion_fuerza_mayor_fecha`.

## 6. APIs y esquemas
### Endpoint tocado (histórico legacy)
| Método | Ruta | Auth | Cambio |
|---|---|---|---|
| PUT | `/api/v{1,2}/edan/{id}/localidades/{id_localidad}` | JWT `get_current_user` + `module_permiso("EDAN")` + `ROLES_LOCALES` (6,7 en el working tree actual) | **Histórico:** la primera implementación apuntó a este PUT; la ruta final para rol 1 es `PUT /api/v2/edan/formularios/completo` (ver `EDAN_rol1_edita_completo_v292.md`). |

### Envelope de respuesta (ejemplo)
```json
{
  "success": true,
  "message": "EDAN localidad actualizada correctamente",
  "data": {
    "id_edan_localidad": 123,
    "localidad": "Comunidad Nueva",
    "total_poblacion_afectada": 2,
    "total_familias_damnificadas": 2,
    "edicion_fuerza_mayor": true,
    "id_usuario_editor_fuerza_mayor": 1,
    "fecha_edicion_fuerza_mayor": "2026-12-12T15:30:00",
    "campos_editados_fuerza_mayor": ["total_poblacion_afectada", "total_familias_damnificadas"]
  }
}
```

Si no es fuerza mayor, `edicion_fuerza_mayor=false` y los demás campos son null.

### Códigos de error
- `403`: rol 6 o 7 intenta editar localidad ajena (sin cambios, comportamiento previo).
- `404`: localidad no encontrada.
- `422`: rechazo de estado sin `observacion_estado` (comportamiento previo).
- `401`: token ausente/inválido.

### Contratos que NO cambian
- Rol 6 y 7: sin modificaciones en su alcance (solo editan localidades propias, sin fuerza mayor).
- `consolidar_auto()`: solo rol 6.
- `deshacer_consolidacion()`: solo el creador (ya verificado).
- Todas las demás APIs de EDAN sin cambios.

## 7. Config/entorno
- No hay variables de `.env` nuevas ni cambios en `requirements.txt`.

## 8. Servicios/procesos
- Unidad: `sinagersat-api.service` (`User=prosuco`, 3 workers, puerto 8000, `EnvironmentFile=.env`).
- Comando tras deploy: `sudo systemctl restart sinagersat-api`; `systemctl is-active sinagersat-api` → `active`.

## 9. Replicación en el gemelo
0. Respaldo antes de tocar nada: `bash despliegue/scripts/generar_dump.sh` y verificar que quedó en `despliegue/dump/`.
1. `git pull release/terminado` (o aplicar los archivos listados en §3).
2. `pip install -r requirements.txt` si aplica (no hay nuevas dependencias).
3. Migración en orden exacto: `psql "$DATABASE_URL" -v ON_ERROR_STOP=1 -f database/migrations/v2.90.0_edan_localidad_edicion_fuerza_mayor.sql` (idempotente; 2ª pasada sin error).
4. No hay recarga de config adicional.
5. Reiniciar API: `sudo systemctl restart sinagersat-api`; verificar `active`.
6. No hay precargas de modelos/datos.

## 10. Verificación
### SQL (origen, resultados reales 2026-12-12)
```sql
-- Verificar columnas agregadas
SELECT column_name, data_type, is_nullable, column_default
FROM information_schema.columns
WHERE table_schema='edan' AND table_name='edan_localidades'
  AND column_name IN ('edicion_fuerza_mayor','id_usuario_editor_fuerza_mayor','fecha_edicion_fuerza_mayor','campos_editados_fuerza_mayor')
ORDER BY column_name;

-- Ver tabla de auditoría
\d edan.edan_localidades_edicion_fuerza_mayor

-- Rol 1 edita localidad ajena (ejemplo): total_poblacion_afectada de 3 a 2
UPDATE edan.edan_localidades SET total_poblacion_afectada = 2, fecha_modificacion = NOW()
WHERE id_edan_localidad = 456 AND id_usuario != 1;

-- Verificar flag y campos
SELECT id_edan_localidad, edicion_fuerza_mayor, id_usuario_editor_fuerza_mayor,
       fecha_edicion_fuerza_mayor, campos_editados_fuerza_mayor
FROM edan.edan_localidades WHERE id_edan_localidad = 456;

-- Ver auditoría
SELECT * FROM edan.edan_localidades_edicion_fuerza_mayor ORDER BY fecha_edicion DESC LIMIT 5;

-- Verificar recálculo de EDAN padre
SELECT id_edan, total_poblacion_afectada, total_familias_damnificadas
FROM edan.edan WHERE id_edan = (SELECT id_edan FROM edan.edan_localidades WHERE id_edan_localidad = 456);
```

### curl
La verificación de fuerza mayor de rol 1 se hace por `PUT /api/v2/edan/formularios/completo`; ver el flujo E2E y los resultados observados en [`EDAN_rol1_edita_completo_v292.md`](EDAN_rol1_edita_completo_v292.md) §10.
- Rol 6/7 edita localidad propia por el PUT legacy → `200` (sin fuerza mayor).
- Rol 6/7 edita localidad ajena por el PUT legacy → `403`.

### Regresión
- Rol 1 editando su propia localidad: `edicion_fuerza_mayor=false` (no se considera fuerza mayor si es propia).
- Rol 6 y 7: comportamiento idéntico al previo al cambio.
- Endpoints protegidos siguen exigiendo auth (`401` sin token).

## 11. Notas
- No hay dump nuevo por falta de cambio de datos de referencia (solo estructura); el dump actual `db_sinagersat_20261212_131144.sql` sigue vigente como línea base. Regenerar si el gemelo requiere dump post-cambio.
- Pendiente explícito: commit final del working tree (paquetes AS, AT, AU, AV, AW y AX) según indique el usuario.
- Si en el futuro se quiere deshabilitar la fuerza mayor para rol 1 por `/completo`, revertir `ROLES_ESCRITURA` a `(6, 7)` y eliminar `es_fm`/`_validar_rol1_sin_borrado`/`_registrar_fuerza_mayor` en `api/edan/service_v2_nuevas.py`.
- El recálculo del EDAN padre ocurre en la fase final de `_aplicar_completo` (misma transacción final que la auditoría).