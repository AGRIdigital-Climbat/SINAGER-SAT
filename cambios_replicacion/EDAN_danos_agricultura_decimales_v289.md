# EDAN_danos_agricultura_decimales_v289.md

## 1. Contexto
- Esquema: `edan`. Tabla: `edan.edan_localidades_danos_agricultura`.
- Módulo: EDAN localidades / daños a agricultura.
- Rama: `release/terminado`. Estado: working tree (sin commit final; checkpoint previo `27c6ad2`). Fecha: 2026-12-12.
- Migración aplicada en dev: `v2.89.0_edan_danos_agricultura_decimales.sql` (2 pasadas, idempotente).

## 2. Objetivo y decisiones
- Objetivo: permitir valores decimales (1 decimal) en las hectáreas de daños agrícolas, ya que los reportes de campo a veces usan fracciones de hectárea.
- Decisiones acordadas con el usuario:
  - Columnas `hectareas_afectadas` y `hectareas_perdidas` pasan de `integer` a `numeric(10,1)` (1 decimal, hasta ~99,999,999.9 ha).
  - Migración idempotente: solo altera si la columna sigue siendo `integer`; 2ª pasada sin error.
  - No se toca `animales_afectados`/`animales_muertos` (pecuario sigue entero).
  - No se pierde dato existente: `USING columna::numeric(10,1)`.
  - Se prefiere `numeric(10,1)` sobre `numeric(12,1)` por ser suficiente y más limpio.
- Rechazado: mantener `integer` y redondear en API (perdería precisión); usar `numeric(12,1)` (sobredimensionado).

## 3. Archivos
### NUEVOS
- `database/migrations/v2.89.0_edan_danos_agricultura_decimales.sql`: migración idempotente `integer -> numeric(10,1)`.
- `despliegue/migraciones/v2.89.0_edan_danos_agricultura_decimales.sql`: espejo textual idéntico (`diff -q` OK).
- `cambios_replicacion/EDAN_danos_agricultura_decimales_v289.md`: este handoff.

### MODIFICADOS
- `api/edan/schemas.py`: `DanoAgricultura.hectareas_afectadas` y `hectareas_perdidas` de `int` a `float` con `ge=0` (hereda `DanoAgriculturaDoc`). `ReporteAgriculturaItem` ya era `float` (sin cambios).
- `api/edan/router.py`: endpoint `POST /api/v{1,2}/edan/localidades/{id_localidad}/danos-agricultura/con-foto` — `hectareas_afectadas: float = Form(0.0)`, `hectareas_perdidas: float = Form(0.0)`.
- `api/edan/router_v2_localidades.py`: endpoint `POST /api/v{1,2}/edan/localidades/{id_localidad}/danos-agricultura/con-foto` (v2) — igual que arriba.
- `api/edan/service.py`: `create_dano_agricultura` recibe `float` y hace INSERT por bind params (funciona con `numeric`). `reporte_agricultura` ya usa `SUM()` y `ReporteAgriculturaItem` es `float` (sin cambios de código).
- `api/edan/service_importar.py`: importación Excel pasa `has_afec`/`has_perd` directamente (ya numéricas del Excel).
- `cambios_replicacion/INSTRUCCIONES.md`: fila `AU` agregada; mapa de commits y nota de working tree actualizados.

### FUERA DEL REPO
- `/etc/systemd/system/sinagersat-api.service`: sin cambio de contenido. Se reinició tras deploy (`systemctl restart sinagersat-api`; estado `active`, 3 workers, puerto 8000).

## 4. Migraciones
- Archivo: `database/migrations/v2.89.0_edan_danos_agricultura_decimales.sql`.
- Espejo: `despliegue/migraciones/v2.89.0_edan_danos_agricultura_decimales.sql` (idéntico, verificado con `diff -q`).
- Idempotencia: bloque `DO $$` que verifica `data_type = 'integer'` antes de `ALTER COLUMN ... TYPE numeric(10,1)`. Probado 2 pasadas: `BEGIN / DO / COMMIT` ambas veces sin error.
- Comando aplicación: `psql "$DATABASE_URL" -v ON_ERROR_STOP=1 -f database/migrations/v2.89.0_edan_danos_agricultura_decimales.sql`.
- Orden relativo: aplicar tras v2.88.0 y antes de cualquier v2.90.0.

## 5. BD — objetos creados/alterados
- Tabla `edan.edan_localidades_danos_agricultura`:
  - Columna `hectareas_afectadas`: `integer` → `numeric(10,1)`, `NOT NULL DEFAULT 0`.
  - Columna `hectareas_perdidas`: `integer` → `numeric(10,1)`, `NOT NULL DEFAULT 0`.
- No se crean ni eliminan tablas, vistas, índices, constraints ni triggers.
- Comentario de columna: no se añade comentario nuevo.

## 6. APIs y esquemas
### Endpoints tocados
| Método | Ruta | Auth | Parámetros clave | Respuesta |
|---|---|---|---|---|
| POST | `/api/v{1,2}/edan/localidades/{id_localidad}/danos-agricultura/con-foto` | JWT + módulo EDAN/roles locales | `file`, `tipo_cultivo`, `id_cultivo`, `hectareas_afectadas` (float), `hectareas_perdidas` (float), `necesidades_inmediatas`, `observaciones`, `coordenada_lat/lon`, `id_seccion` | `201` con fila creada (incluye hectáreas decimales) |
| GET | `/api/v{1,2}/edan/localidades/{id_localidad}/danos-agricultura` | JWT + módulo EDAN | `limit/skip/todos`, filtros | lista con `hectareas_afectadas`/`hectareas_perdidas` decimales |
| GET | `/api/v{1,2}/edan/reportes/agricultura` | JWT + módulo EDAN | filtros EDAN/fecha | totales `hectareas_afectadas`/`hectareas_perdidas` como `float` |

### Contrato Pydantic
- `DanoAgricultura.hectareas_afectadas`: `float = Field(0.0, ge=0)`.
- `DanoAgricultura.hectareas_perdidas`: `float = Field(0.0, ge=0)`.
- `DanoAgriculturaDoc` hereda ambos.
- `ReporteAgriculturaItem.hectareas_afectadas/perdidas`: ya `float = 0`.

### Códigos de error
- `422`: `hectareas_afectadas` o `hectareas_perdidas` negativo (`ge=0`) o no numérico.
- `401`/`403`: auth/permiso EDAN.
- `404`: localidad no encontrada.

### Contratos que NO cambian
- `id_dano_agricultura`, `tipo_cultivo`, `id_cultivo`, `necesidades_inmediatas`, `observaciones`, `fotografía`, coordenadas.
- Estructura de reporte de agricultura (solo los totales de hectáreas ahora pueden tener decimales).

## 7. Config/entorno
- No hay variables de `.env` nuevas ni cambios en `requirements.txt`.

## 8. Servicios/procesos
- Unidad: `sinagersat-api.service` (`User=prosuco`, 3 workers, puerto 8000, `EnvironmentFile=.env`).
- Comando tras deploy: `sudo systemctl restart sinagersat-api`; `systemctl is-active sinagersat-api` → `active`.

## 9. Replicación en el gemelo
0. Respaldo antes de tocar nada: `bash despliegue/scripts/generar_dump.sh` y verificar que quedó en `despliegue/dump/`.
1. `git pull release/terminado` (o aplicar los archivos listados en §3).
2. `pip install -r requirements.txt` si aplica (no hay nuevas dependencias).
3. Migración en orden exacto: `psql "$DATABASE_URL" -v ON_ERROR_STOP=1 -f database/migrations/v2.89.0_edan_danos_agricultura_decimales.sql` (idempotente; 2ª pasada sin error).
4. No hay recarga de config adicional.
5. Reiniciar API: `sudo systemctl restart sinagersat-api`; verificar `active`.
6. No hay precargas de modelos/datos.

## 10. Verificación
### SQL (origen, resultados reales 2026-12-12)
```sql
SELECT column_name, data_type, numeric_precision, numeric_scale
FROM information_schema.columns
WHERE table_schema='edan' AND table_name='edan_localidades_danos_agricultura'
  AND column_name IN ('hectareas_afectadas','hectareas_perdidas');
-- hectareas_afectadas | numeric | 10 | 1
-- hectareas_perdidas  | numeric | 10 | 1

INSERT INTO edan.edan_localidades_danos_agricultura
  (id_edan_localidad, tipo_cultivo, hectareas_afectadas, hectareas_perdidas, id_seccion)
VALUES (1, 'PRUEBA-DECIMAL', 1.5, 0.8, 'DEC-TEST-1')
RETURNING id_dano_agricultura, hectareas_afectadas, hectareas_perdidas;
-- id_dano_agricultura | 1.5 | 0.8  (no troncado)

-- limpiar prueba:
DELETE FROM edan.edan_localidades_danos_agricultura WHERE id_seccion = 'DEC-TEST-1';
```

### curl
- POST `.../danos-agricultura/con-foto` con `hectareas_afectadas=1.5` → `201`; BD almacena `1.5` (no `1`).
- GET `.../edan/reportes/agricultura` → totales con decimales.

### Regresión
- Valores enteros existentes se leen como `50.0` / `20.0` (no rompen frontend que espere número).
- Endpoints protegidos siguen exigiendo auth.

## 11. Notas
- Dump actual `db_sinagersat_20261212_131144.sql` sigue como línea base; regenerar si el gemelo requiere dump post-cambio (opcional, sin cambio de datos de referencia aparte de la alteración de tipo).
- Pendiente explícito: commit final del working tree (paquetes AS, AT y AU) según indique el usuario.
- Si en el futuro se requieren más de 1 decimal, nueva migración a `numeric(10,2)` o superior.