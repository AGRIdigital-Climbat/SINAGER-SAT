# BB — `repositorio` + `ond` / declaratorias municipales y departamentales (v2.93.0)

## 1. Contexto

- Esquemas/módulos: `repositorio` (catálogo `tipo_documento`), `ond` (vista `v_declaratorias`).
- Rama: `feature/todos-cambios-v292-registrados-gemelo-20261214`; base HEAD `6ad1e72`.
  Cambios en **working tree sin commit final** al redactar (2026-12-17).
- Origen verificado: API `http://10.10.0.24:8000`, BD `db_sinagersat` (PostgreSQL 16.16).

## 2. Objetivo y decisiones

El catálogo tenía solo `declaratoria_emergencia` (id 75) y `declaratoria_desastre` (id 18),
nombrados sin el nivel aunque su descripción decía «Gobierno Municipal». Se decide:

1. **Renombrar solo `nombre`/`descripción** de esos dos tipos a «... municipal».
   Los **`codigo` NO cambian** (`declaratoria_emergencia`, `declaratoria_desastre`) para no
   romper filtros, seeds ni contratos existentes.
2. **Agregar** `declaratoria_emergencia_departamental` y `declaratoria_desastre_departamental`
   con nombres «Declaratoria de emergencia/desastre departamental».
3. **Ajustar `ond.v_declaratorias`**: `nivel='departamental'` también cuando el `codigo` del
   tipo es uno de los dos nuevos, aunque el documento tenga `id_municipio` (antes el nivel
   salía solo de la geografía). `tipo` sigue derivado de `codigo ILIKE '%desastre%'`.
4. `ley_municipal` (id 4, «Ley Municipal») **queda intacto**: es un tipo distinto (ley), con
   documentos reales asociados.
5. **Sin cambios** en `api/` ni en `rida.cat_requisito`: el paso «Declaratoria de desastre
   del municipio» sigue enlazado al código `declaratoria_desastre` (sin «_municipal»).

## 3. Archivos

### Nuevos

| Archivo | Contenido |
|---|---|
| `database/migrations/v2.93.0_repositorio_declaratorias_departamentales.sql` | 2 UPDATE + 2 INSERT `ON CONFLICT DO NOTHING` + `CREATE OR REPLACE VIEW ond.v_declaratorias`, dentro de `BEGIN..COMMIT`. |
| `despliegue/migraciones/v2.93.0_repositorio_declaratorias_departamentales.sql` | **Copia textual idéntica** (obligatoria para `actualizar.sh`); verificado con `diff -q` → sin diferencias. |
| `cambios_replicacion/REPOSITORIO_declaratorias_municipales_departamentales_v293.md` | Este handoff. |

### Modificados

| Archivo | Qué cambió |
|---|---|
| `cambios_replicacion/INSTRUCCIONES.md` | Nueva fila `BB` en el índice y línea en el mapa de commits (working tree). |
| `EDAN_ESQUEMA_BD.md` | §6.2: catálogo de `repositorio.tipo_documento` actualizado a **36 filas / 32 activas** con los 4 tipos de declaratoria. |

### Fuera del repo

| Archivo | Contenido |
|---|---|
| `/tmp/opencode/backup_pre_v293_20261217_170859.sql` | `pg_dump -Fc` de seguridad **antes** de tocar nada (116 MB). No viaja al gemelo. |
| `despliegue/dump/db_sinagersat_20261217_171056.sql` | Dump regenerado **después** de la migración (418 MB, `*.sql` ignorado por git). Es el paquete que viaja; contiene los 4 tipos en `COPY repositorio.tipo_documento` (líneas 13177-13180). |

## 4. Migraciones

- Nombre exacto: **`v2.93.0_repositorio_declaratorias_departamentales.sql`**
  (`database/migrations/` y espejo `despliegue/migraciones/`).
- Idempotencia: `UPDATE` por `codigo` (2ª pasada actualiza las mismas filas), `INSERT ... ON
  CONFLICT (codigo) DO NOTHING`, `CREATE OR REPLACE VIEW`. Probada **2 veces** en origen:
  1ª `UPDATE 1 / UPDATE 1 / INSERT 0 2 / CREATE VIEW`, 2ª `UPDATE 1 / UPDATE 1 / INSERT 0 0 /
  CREATE VIEW`, ambas con `COMMIT` y `ON_ERROR_STOP=1`, sin errores.
- Orden: después de `v2.91.0_rida_cat_tipo_documento_identidad.sql` (última migración del
  paquete). No hay `v2.92.0*.sql` en el repo.
- Aplicación exacta:

```bash
psql "$DATABASE_URL" -v ON_ERROR_STOP=1 -f database/migrations/v2.93.0_repositorio_declaratorias_departamentales.sql
# o: bash despliegue/scripts/actualizar.sh   (aplica todos los espejos en orden)
```

## 5. BD — objetos creados/alterados

**`repositorio.tipo_documento`** (9 columnas: `id_tipo_documento serial PK`, `codigo varchar(50) UQ NN`,
`nombre varchar(100) NN`, `descripcion text`, `orden int DEFAULT 0`, `activo bool DEFAULT true`,
`requiere_versionado bool DEFAULT false`, `extensiones_permitidas varchar(50) DEFAULT 'pdf'`,
`tamano_maximo_bytes int DEFAULT 52428800`). Sin DDL nuevo: **4 filas** afectadas.

| id (origen) | codigo | nombre | descripcion | orden | activo | requiere_versionado |
|---|---|---|---|---|---|---|
| 75 | `declaratoria_emergencia` | Declaratoria de emergencia municipal | Declaratoria de emergencia emitida por la autoridad competente del Gobierno Municipal (COE/COMURADE) | 9 | t | t |
| 18 | `declaratoria_desastre` | Declaratoria de desastre municipal | Declaratoria de desastre emitida por la autoridad competente del Gobierno Municipal (COE/COMURADE) | 10 | t | f |
| **77** | `declaratoria_emergencia_departamental` | Declaratoria de emergencia departamental | Declaratoria de emergencia emitida por la autoridad competente del nivel departamental | 9 | t | t |
| **78** | `declaratoria_desastre_departamental` | Declaratoria de desastre departamental | Declaratoria de desastre emitida por la autoridad competente del nivel departamental | 10 | t | f |

> Los ids **77/78 son autogenerados en origen**: en el gemelo **no hardcodear**; el `ON CONFLICT
> (codigo) DO NOTHING` garantiza el mismo resultado aunque la secuencia esté en otro valor.
> `orden` repetido (9, 9, 10, 10) es intencional: agrupa cada par municipal/departamental en el
> `ORDER BY orden, nombre` del endpoint. `extensiones_permitidas='pdf'`, `tamano_maximo_bytes=52428800`.

**`ond.v_declaratorias`** — `CREATE OR REPLACE VIEW`, mismas 23 columnas y mismo orden que en
v2.88.0 (no se puede cambiar la firma de la vista): `id_documento, id_departamento, departamento,
id_provincia, provincia, id_municipio, municipio, codigo_ine_municipio, fecha_promulgacion,
nombre_documento, codigo_documento, id_edan, id_evento_rida, id_tipo_evento, evento, nivel, tipo,
multievento, activo, origen, codigo_edan, id_estado, estado_edan`.

Semántica de columnas derivadas (real observada vía `pg_get_viewdef`):

- `nivel` = `'departamental'` si `td.codigo IN ('declaratoria_emergencia_departamental',
  'declaratoria_desastre_departamental')` **o** `d.id_municipio IS NULL`; si no, `'municipal'`.
- `tipo` = `'desastre'` si `td.codigo ILIKE '%desastre%'`, si no `'emergencia'` (los 4 códigos
  se clasifican solos).
- `id_edan` = `COALESCE(d.id_edan, ev.id_edan)`; `origen` = `d.origen` (`EDAN`/`RIDA`/
  `DOC_PRECEDENTE`); `estado_edan` = `edan.estado_edan.nombre`; `multievento` = el nombre
  contiene `' y '` o `','`.
- Filtro `WHERE d.activo = TRUE AND (td.codigo IN ('ley_municipal','declaratoria_desastre',
  'declaratoria_emergencia','declaratoria_emergencia_departamental',
  'declaratoria_desastre_departamental') OR td.codigo ILIKE '%declaratoria%' OR td.nombre ILIKE
  '%declaratoria%')`. El `ILIKE` ya incluía los nuevos códigos; se amplía el `IN` para que el
  contrato explícito quede completo.
- **La vista NO filtra por estado EDAN**: el filtro `id_estado IN (3,5)` sigue en
  `api/ond/service.py` (`incluir_historico=false`).

## 6. APIs y esquemas

| Método + ruta completa | Auth | Parámetros | Response | Tag / archivo |
|---|---|---|---|---|
| `GET /api/v2/repositorio/tipos` | JWT `get_current_user` ( Bearer) | `include_inactive: bool = False` | `DataListResponse[TipoDocumentoResponse]` → `SuccessResponse` | `Repositorio > Catálogo` · `api/repositorio/router.py:58-69` |
| `GET /api/v2/ond/declaratorias` | **Sin auth** (público) | `id_tipo_evento, desde, hasta, nivel (departamental\|municipal), tipo (emergencia\|desastre), id_departamento, id_municipio, limit=100 (1..500), skip=0, todos=false, incluir_historico=false` | `SuccessResponse` con `data[]` y `total` | `OND > Reportes` · `api/ond/router.py:111-132` |

Envelope real observado en `GET /api/v2/repositorio/tipos?include_inactive=false` (HTTP 200,
`total=32`, antes del cambio `total=30`) — recorte con los 4 tipos:

```json
{"success":true,"message":"Tipos de documento listados","total":32,"data":[
 {"id_tipo_documento":77,"codigo":"declaratoria_emergencia_departamental","nombre":"Declaratoria de emergencia departamental","descripcion":"Declaratoria de emergencia emitida por la autoridad competente del nivel departamental","orden":9,"activo":true,"requiere_versionado":true,"extensiones_permitidas":"pdf","tamano_maximo_bytes":52428800},
 {"id_tipo_documento":75,"codigo":"declaratoria_emergencia","nombre":"Declaratoria de emergencia municipal","descripcion":"Declaratoria de emergencia emitida por la autoridad competente del Gobierno Municipal (COE/COMURADE)","orden":9,"activo":true,"requiere_versionado":true,"extensiones_permitidas":"pdf","tamano_maximo_bytes":52428800},
 {"id_tipo_documento":78,"codigo":"declaratoria_desastre_departamental","nombre":"Declaratoria de desastre departamental","descripcion":"Declaratoria de desastre emitida por la autoridad competente del nivel departamental","orden":10,"activo":true,"requiere_versionado":false,"extensiones_permitidas":"pdf","tamano_maximo_bytes":52428800},
 {"id_tipo_documento":18,"codigo":"declaratoria_desastre","nombre":"Declaratoria de desastre municipal","descripcion":"Declaratoria de desastre emitida por la autoridad competente del Gobierno Municipal (COE/COMURADE)","orden":10,"activo":true,"requiere_versionado":false,"extensiones_permitidas":"pdf","tamano_maximo_bytes":52428800}
]}
```

`GET /api/v2/ond/declaratorias?nivel=departamental&tipo=desastre&todos=true` → HTTP 200,
`{"success":true,"message":"Declaratorias listadas","data":[],"total":0}` (no hay aún documentos
con tipos departamentales; **PENDIENTE** verificar con un documento real subido).

Errores observados: `401 {"detail":"Not authenticated"}` al llamar `/repositorio/tipos` sin token;
`401 {"detail":"Token inválido o expirado"}` con token malformado/expirado. `404
{"detail":"Tipo de documento no encontrado"}` en `/tipos/{id}` según `router.py:82` (no
reproducido en esta pasada). **Contratos que NO cambian**: firma de todos los endpoints de
`repositorio` y `ond`, esquemas Pydantic, respuesta de `/tipos/{id}`, CRUD de tipos y documentos.

## 7. Config/entorno

Sin variables nuevas ni cambios en `.env`, `.env.example` ni `requirements.txt`. Se reutiliza
`DATABASE_URL` existente para aplicar la migración.

## 8. Servicios/procesos

Sin unidades systemd, workers ni puertos nuevos, y sin cambios en código Python. A petición se
ejecutó `systemctl restart sinagersat-api.service` (2026-12-17): quedó **active** con
`MainPID=22455` y **3 workers**; `motoria-embeddings.service` sigue **active** (no se tocó).
Tras el reinicio `/repositorio/tipos` → 200/`total=32` y `/ond/declaratorias` → 200/`total=0`.
Estado esperado en el gemelo: API activa en `:8000` con 3 workers, sin cambios de configuración.

## 9. Replicación en el gemelo (pasos numerados)

0. **Respaldo ANTES de tocar nada**:
   `bash despliegue/scripts/generar_dump.sh` → verificar que aparece
   `despliegue/dump/db_sinagersat_<TS>.sql`. En origen se hizo además `pg_dump -Fc` a `/tmp/opencode/`.
1. `git pull` de la rama `feature/todos-cambios-v292-registrados-gemelo-20261214` (o aplicar el
   commit que contenga este paquete, cuando se haga).
2. `pip install -r requirements.txt` — **no aplica** (sin dependencias nuevas).
3. Migraciones en orden; esta es la última:
   `psql "$DATABASE_URL" -v ON_ERROR_STOP=1 -f despliegue/migraciones/v2.93.0_repositorio_declaratorias_departamentales.sql`
   Salida esperada: `BEGIN / UPDATE 1 / UPDATE 1 / INSERT 0 2 / CREATE VIEW / COMMIT`.
   Ejecutar una 2ª vez: `INSERT 0 0`, sin errores.
4. Recargar servicios: **no aplica** (sin cambios de código/systemd/.env).
5. Reiniciar API: **no obligatorio** (solo cambio de vista), pero en origen se hizo igualmente:
   `systemctl restart sinagersat-api.service` → `active`, 3 workers, endpoints 200. Comando
   alternativo del repo: `./stop.sh && ./start_api.sh`; esperar `active` y `:8000` escuchando.
6. Precargas: **no aplica**. No importar el dump completo si ya se aplicó la migración; si se
   restaura el dump `db_sinagersat_20261217_171056.sql`, **no ejecutar** la migración después
   (los tipos ya vienen incluidos; el `ON CONFLICT` la haría inofensiva de todos modos).

## 10. Verificación (resultados reales observados en origen, 2026-12-17)

SQL:

```sql
SELECT id_tipo_documento, codigo, nombre, descripcion, orden, activo, requiere_versionado
FROM repositorio.tipo_documento WHERE codigo LIKE 'declaratoria%' ORDER BY orden, nombre;
-- 4 filas: 77 emergencia_departamental, 75 emergencia (municipal),
--         78 desastre_departamental, 18 desastre (municipal)
SELECT count(*) FROM repositorio.tipo_documento;             -- 36 (antes 34)
SELECT to_regclass('ond.v_declaratorias');                   -- ond.v_declaratorias
```

Simulación de `nivel` con `id_municipio` **no nulo** para los 4 códigos (sin insertar datos):

```sql
SELECT td.codigo,
       CASE WHEN td.codigo IN ('declaratoria_emergencia_departamental',
                               'declaratoria_desastre_departamental')
                 OR v.id_municipio IS NULL THEN 'departamental' ELSE 'municipal' END AS nivel
FROM repositorio.tipo_documento td CROSS JOIN (VALUES (1::int)) v(id_municipio)
WHERE td.codigo LIKE 'declaratoria%' ORDER BY td.codigo;
-- declaratoria_desastre                 | municipal
-- declaratoria_desastre_departamental   | departamental
-- declaratoria_emergencia               | municipal
-- declaratoria_emergencia_departamental | departamental
```

curl (token de admin del enunciado; la API OND es pública):

```bash
curl -X GET 'http://10.10.0.24:8000/api/v2/repositorio/tipos?include_inactive=false' \
  -H 'accept: */*' -H 'Authorization: Bearer <TOKEN>'
# HTTP 200 · success=true · total=32 · los 4 tipos con los nombres mostrados en §6

curl 'http://10.10.0.24:8000/api/v2/ond/declaratorias?nivel=departamental&tipo=desastre&todos=true'
# HTTP 200 · success=true · total=0 · data=[]

curl 'http://10.10.0.24:8000/api/v2/repositorio/tipos?include_inactive=false'
# HTTP 401 · {"detail":"Not authenticated"}  (regresión de auth intacta)
```

Regresión confirmada: `diff -q` de las 2 copias de la migración sin salida; 2 pasadas de la
migración sin error; dump nuevo contiene las 4 filas; los tipos legacy y los demás endpoints
sin cambios.

## 11. Notas

- Compatibilidad: los `codigo` municipales no se tocan, por lo que `rida.cat_requisito` (que
  referencia `declaratoria_desastre`), los filtros guardados por código y el handoff AS siguen
  válidos. Solo cambia lo que el usuario ve en `nombre`/`descripción`.
- Los documentos ya existentes con `id_tipo_documento` 18/75 no cambian de `nivel`: siguen
  clasificados por geografía (típicamente municipal). El nuevo `nivel` por tipo aplica solo a
  los documentos que se suban con los códigos departamentales.
- **PENDIENTE**: no hay aún documentos con tipos departamentales en origen; la clasificación
  `nivel='departamental'` en `/ond/declaratorias` se validó con la expresión SQL de la vista,
  no con un documento real.
- Rollback preciso (solo si no hay documentos que referencien los ids nuevos): `DELETE FROM
  repositorio.tipo_documento WHERE codigo IN ('declaratoria_emergencia_departamental',
  'declaratoria_desastre_departamental');` + restaurar nombres/descripciones originales
  (`'Declaratoria de emergencia'` / `'Declaratoria de desastre'`, descripciones del handoff AS)
  + recrear la vista con la definición de `v2.88.0_ond_declaratoria_emergencia.sql:20-57`.
