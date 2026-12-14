# EDAN_rol1_edita_completo_v292.md

## 1. Contexto
- Esquema/módulo: `edan` (localidades EDAN) + API v2 nuevas (`api/edan/service_v2_nuevas.py`, `api/edan/router_v2_nuevas.py`).
- Endpoint objetivo: `PUT /api/v2/edan/formularios/completo` (documento completo, uuid en el cuerpo).
- Tablas usadas: `edan.edan_localidades`, `edan.edan`, `edan.edan_localidades_edicion_fuerza_mayor` y las 14 tablas de sección.
- Rama actual: `feature/todos-cambios-v292-20261212` (base `5056099`); destino de merge: `release/terminado`. Estado: working tree (sin commit final). Fecha: 2026-12-14.
- Migración: **no hay migración nueva**. Se reutiliza `v2.90.0_edan_localidad_edicion_fuerza_mayor.sql` (ya aplicada en dev 2 pasadas, idempotente). Ver `EDAN_localidad_fuerza_mayor_v292.md` para el detalle de columnas/tabla.
- Extiende la fuerza mayor inicial (que estaba en la API legacy) a la API completa, que es la que usan la web y la app. La API legacy **no se modifica en este cambio**.

## 2. Objetivo y decisiones
- Objetivo: que el rol 1 (`superadmin`) pueda editar **cualquier** localidad EDAN a través de `PUT /api/v2/edan/formularios/completo`, igual que el UGR/Responsable Local (6/7) editan las suyas, pero con auditoría de fuerza mayor y **sin poder borrar** filas, viviendas ni fotos.
- Decisiones acordadas con el usuario:
  - `PUT /api/v2/edan/formularios/completo` acepta roles **1, 6 y 7** (`_ESCRITURA`).
  - Rol 1 editando una localidad **ajena** (`id_usuario` distinto al del token) = **fuerza mayor**:
    - Solo hace **upserts**; las filas/viviendas que no vienen en el payload **NO se purgan** y las fotos **NO se marcan como borradas**.
    - Si el payload trae `imp_* = false` y la tabla ya tiene filas, responde **400** con mensaje explícito; no borra.
    - Se audita en `edan.edan_localidades_edicion_fuerza_mayor` y se actualizan las 4 columnas de fuerza mayor de la localidad.
    - Si la localidad está consolidada (`id_edan` no nulo), se recalculan los totales del EDAN padre.
  - Rol 1 editando una localidad **propia**: sin auditoría (`edicion_fuerza_mayor=false`), mismo comportamiento de edición de contenido.
  - Roles 6/7: **sin cambios**. Solo pueden editar lo propio; el documento sigue siendo reemplazo exacto (borra filas/viviendas ausentes) y no genera fuerza mayor.
  - No-op: si el documento es equivalente a lo almacenado, `hubo_cambios=false`, `cambios=[]`, `edicion_fuerza_mayor=false` y **cero escrituras/auditorías**.
  - Fotos: `POST /fotografias` y `DELETE /fotografias/{uuid}` siguen solo 6/7 (`_SOLO_67`); rol 1 recibe **403**. El endpoint `/completo` nunca sube ni borra fotos.
  - DELETE de formulario, sección, vivienda y foto siguen solo 6/7; rol 1 recibe **403**.
  - Auditoría en el **commit final** de `_aplicar_completo` (Opción A aprobada), sin refactor de commits por fila. Se documenta la ventana de atomicidad parcial (ver §11).
- Rechazado: permitir que rol 1 borre filas/fotos por `/completo`; refactorizar los upserts por sección para una única transacción total.

## 3. Archivos
### NUEVOS
- `cambios_replicacion/EDAN_rol1_edita_completo_v292.md`: este handoff.

### MODIFICADOS
- `api/edan/service_v2_nuevas.py`:
  - `ROLES_LOCALES = (6, 7)` y `ROLES_ESCRITURA = (1, 6, 7)` (líneas 393-394).
  - `_check_acceso()` (línea 450): la propiedad (`id_usuario`) solo se exige a roles 6/7; rol 1 pasa siempre en escritura.
  - `upsert_formulario()` (línea 505): si el usuario es rol 1, `eff_uid` se fuerza al usuario del token (evita suplantar `id_usuario` en el payload).
  - `_aplicar_completo()` (línea 1062): nuevos parámetros `preservar_ausentes: bool = False` y `auditar=None`; con `preservar_ausentes=True` no purga filas/viviendas/extras ni marca fotos; recalcula totales del EDAN padre si `id_edan` no es nulo; ejecuta `auditar(db, id_loc)` antes de `db.commit()`.
  - `_validar_rol1_sin_borrado()` (línea 1236): valida que rol 1 no desactive con `imp_*=false` una sección que ya tiene filas (400).
  - `_registrar_fuerza_mayor()` (línea 1254): inserta la auditoría JSONB (antes/después de cabecera y secciones) y actualiza las 4 columnas de fuerza mayor.
  - `put_formulario_completo()` (línea 1347): calcula `es_fm = rol 1 and dueño != usuario`; valida no-borrado; toma snapshot `antes`; pasa `preservar_ausentes=es_fm`; define callback de auditoría; agrega flags de FM a la respuesta.
  - `_diff_completo()` (línea 1414), `_diff_seccion_filas()` (línea 1457) y `_diff_hijas()` (línea 1517): aceptan `preservar_ausentes`; ignoran filas/viviendas ausentes para rol 1 (no cuentan como cambio porque no se borran).
- `api/edan/router_v2_nuevas.py`:
  - `_ESCRITURA = [Depends(require_rol(*svc.ROLES_ESCRITURA))]`.
  - `POST /formularios/completo` y `PUT /formularios/completo` usan `_ESCRITURA` (roles 1/6/7).
  - Sin cambios en `_SOLO_67`: `POST/DELETE /fotografias`, DELETE de formulario/sección/vivienda y upserts por sección siguen solo 6/7.
- `cambios_replicacion/INSTRUCCIONES.md`: fila `AX` actualizada para apuntar a este handoff.
- `RESUMEN_CAMBIOS_V292.md`: nueva sección 1.4.
- `cambios_replicacion/EDAN_localidad_fuerza_mayor_v292.md`: nota de que la ruta final para rol 1 es `/formularios/completo` y que el PUT legacy de localidad queda restringido a 6/7.

### FUERA DEL REPO
- `/etc/systemd/system/sinagersat-api.service`: sin cambio de contenido. Se reinició la API (`sudo -n systemctl restart sinagersat-api`; estado `active`, 3 workers, puerto 8000).

## 4. Migraciones
- **No hay migración nueva.**
- Se reutiliza `database/migrations/v2.90.0_edan_localidad_edicion_fuerza_mayor.sql` y su espejo `despliegue/migraciones/v2.90.0_edan_localidad_edicion_fuerza_mayor.sql` (idénticos, `diff -q` OK).
- Idempotencia ya probada (2 pasadas sin error). Si el gemelo ya la aplicó, no hay que volver a ejecutarla.
- Si no la aplicó:
  ```bash
  psql "$DATABASE_URL" -v ON_ERROR_STOP=1 \
    -f database/migrations/v2.90.0_edan_localidad_edicion_fuerza_mayor.sql
  ```

## 5. BD — objetos usados (sin cambios nuevos en este paquete)
- `edan.edan_localidades`:
  - `edicion_fuerza_mayor` boolean NOT NULL default false.
  - `id_usuario_editor_fuerza_mayor` integer NULL (FK `usuarios.usuario(id_usuario)`).
  - `fecha_edicion_fuerza_mayor` timestamp NULL.
  - `campos_editados_fuerza_mayor` text NULL.
- `edan.edan_localidades_edicion_fuerza_mayor`:
  - `id_edicion_fuerza_mayor` serial PK.
  - `id_edan_localidad` integer NOT NULL (FK ON DELETE CASCADE).
  - `id_usuario_editor` integer NOT NULL (FK).
  - `fecha_edicion` timestamp NOT NULL default now().
  - `campos_editados` text NOT NULL.
  - `valores_anteriores` jsonb NULL.
  - `valores_nuevos` jsonb NULL.
- Índices: `idx_edicion_fuerza_mayor_localidad`, `idx_edicion_fuerza_mayor_usuario`, `idx_edicion_fuerza_mayor_fecha`.
- `edan.edan`: totales `total_poblacion_afectada`, `total_familias_afectadas`, `total_familias_damnificadas` (recalculados con `service_viejo._recalcular_totales_edan`).

## 6. APIs y esquemas
### Endpoints tocados
| Método | Ruta | Auth | Cambio |
|---|---|---|---|
| PUT | `/api/v2/edan/formularios/completo` | JWT `get_current_user` + `module_permiso("EDAN")` + `require_rol(1,6,7)` (`_ESCRITURA`) | Rol 1 edita cualquier localidad. Si es ajena: no borra, audita fuerza mayor y devuelve flags FM. Rol 1 propia y roles 6/7: sin FM. |
| POST | `/api/v2/edan/formularios/completo` | JWT + `module_permiso("EDAN")` + `_ESCRITURA` | Sin cambio funcional; ya permitía 1/6/7. |

### Contratos que NO cambian
- `POST /api/v2/edan/formularios/completo`: creación exacta (409 si el uuid ya existe), roles 1/6/7.
- `PUT /api/v2/edan/formularios/{uuid}`: solo 6/7 (`_SOLO_67`).
- `POST /api/v2/edan/fotografias` y `DELETE /api/v2/edan/fotografias/{uuid}`: solo 6/7; rol 1 → 403.
- `DELETE /api/v2/edan/formularios/{uuid}`: solo 6/7; rol 1 → 403 con `detail="Rol 1 no autorizado. Roles permitidos: (6, 7)"`.
- Upserts/DEletes por sección y vivienda (`/formularios/{uuid}/secciones/...`): solo 6/7 (regla sin cambio; la API sigue igual).
- Roles 6/7 en `/completo`: reemplazo exacto y ownership; 403 si la localidad es ajena (`detail="El formulario pertenece a otro usuario"`).
- `GET /api/v2/edan/formularios/{uuid}/completo`: sin cambios de contrato; rol 1 ve cualquier localidad.

### Sincronización (estados / watermark) — cambio aplicado
- Cualquier **edición aplicada** con efecto real vía `PUT /api/v2/edan/formularios/completo` (cabecera, secciones 1:1/1:N, viviendas, activación de sección con filas, purgas/reemplazos cuando `preservar_ausentes=false`, etc.) hace que la transacción final actualice `edan.edan_localidades.fecha_modificacion` mediante `service_viejo._bump_localidad_fecha(...)` (marca `pendiente_actualizacion`, propaga al EDAN si aplica). **No-op** (`hubo_cambios=false`) no hace bump.
- Motivo operativo: `GET /api/v2/edan/formularios/estados` usa `fecha_modificacion` para `tiene_cambios` frente a `fecha_modificacion_desde`; así los roles **6/7** que usan el flujo estados + completo ven el cambio y pueden descargar `GET /formularios/{uuid}/completo` para reemplazar. Editar solo tablas hijas (secciones/viviendas) sin este bump dejaba `tiene_cambios` falso aunque los datos cambiaran.

### Envelope de respuesta — PUT con fuerza mayor (ejemplo real recortado)
```json
{
  "success": true,
  "message": "Documento actualizado",
  "data": {
    "hubo_cambios": true,
    "cambios": ["cabecera"],
    "aplicados": 1,
    "conflictos": 0,
    "errores": 0,
    "edicion_fuerza_mayor": true,
    "id_usuario_editor_fuerza_mayor": 2,
    "fecha_edicion_fuerza_mayor": "2026-12-14T01:31:00-04:00",
    "campos_editados_fuerza_mayor": "cabecera.localidad",
    "formulario": {
      "cabecera": {
        "id_edan_localidad": 343832,
        "uuid_edan_localidad": "6342fee9-dc71-4a82-910b-17c4d3b04898",
        "localidad": "TEST_HTTP_FM_EDIT",
        "edicion_fuerza_mayor": true,
        "id_usuario_editor_fuerza_mayor": 2,
        "campos_editados_fuerza_mayor": "cabecera.localidad"
      },
      "danos_viales": []
    }
  }
}
```

### Envelope — no-op (rol 1, documento sin cambios)
```json
{
  "success": true,
  "message": "Documento sin cambios",
  "data": {
    "hubo_cambios": false,
    "cambios": [],
    "aplicados": 0,
    "conflictos": 0,
    "errores": 0,
    "edicion_fuerza_mayor": false,
    "formulario": { "cabecera": { "...": "..." } }
  }
}
```

### Envelope — PUT con sección nueva (ejemplo real recortado)
```json
{
  "success": true,
  "message": "Documento actualizado",
  "data": {
    "hubo_cambios": true,
    "cambios": ["danos_viales"],
    "edicion_fuerza_mayor": true,
    "campos_editados_fuerza_mayor": "cabecera.grup_infraestructura,cabecera.imp_danos_viales,danos_viales",
    "formulario": {
      "cabecera": { "imp_danos_viales": true, "grup_infraestructura": true },
      "danos_viales": [ { "uuid_registro": "a11d4c02-...", "tramo": "test-http", "via": true } ]
    }
  }
}
```

### Códigos de error (observados)
- `400` — rol 1 intenta desactivar una sección con filas:
  `detail = "El rol 1 no puede desactivar la sección 'danos_viales' porque tiene 1 fila(s): solo puede editar contenido. Para borrar use una cuenta con rol 6 o 7 (UGR/Responsable Local)."`
- `403` — rol 6/7 edita localidad ajena:
  `{"detail":"El formulario pertenece a otro usuario"}`
- `403` — rol 1 en DELETE de formulario/foto/sección/vivienda:
  `{"detail":"Rol 1 no autorizado. Roles permitidos: (6, 7)"}`
- `404` — uuid inexistente en `PUT /completo` (mensaje existente de la API).
- `401` — token ausente/inválido.
- `409` — `POST /completo` con uuid ya existente (sin cambio).

## 7. Config/entorno
- No hay variables `.env` nuevas ni cambios en `requirements.txt`.

## 8. Servicios/procesos
- Unidad: `sinagersat-api.service` (`User=prosuco`, 3 workers, puerto 8000).
- Tras desplegar: `sudo -n systemctl restart sinagersat-api`; `systemctl is-active sinagersat-api` → `active`.

## 9. Replicación en el gemelo
0. Respaldo antes de tocar nada: `bash despliegue/scripts/generar_dump.sh` y verificar que quedó en `despliegue/dump/`.
1. `git pull release/terminado` (o aplicar los archivos de §3).
2. `pip install -r requirements.txt` si aplica (no hay dependencias nuevas).
3. Migración: si `v2.90.0` no está aplicada, ejecutarla (idempotente); si ya está, omitir.
4. No hay recarga de configuración adicional.
5. Reiniciar API: `sudo -n systemctl restart sinagersat-api`; verificar `active`.
6. No hay precargas de modelos/datos.

## 10. Verificación
### SQL
```sql
-- Columnas y tabla de auditoría (deben existir)
SELECT column_name, data_type
FROM information_schema.columns
WHERE table_schema='edan' AND table_name='edan_localidades'
  AND column_name IN ('edicion_fuerza_mayor','id_usuario_editor_fuerza_mayor',
                      'fecha_edicion_fuerza_mayor','campos_editados_fuerza_mayor');

SELECT to_regclass('edan.edan_localidades_edicion_fuerza_mayor');

-- Después de un PUT FM de prueba: auditoría y flags
SELECT id_edan_localidad, id_usuario_editor, campos_editados,
       valores_anteriores, valores_nuevos
FROM edan.edan_localidades_edicion_fuerza_mayor
WHERE id_edan_localidad = <ID_LOCALIDAD>
ORDER BY id_edicion_fuerza_mayor DESC LIMIT 1;

SELECT edicion_fuerza_mayor, id_usuario_editor_fuerza_mayor,
       fecha_edicion_fuerza_mayor, campos_editados_fuerza_mayor
FROM edan.edan_localidades WHERE id_edan_localidad = <ID_LOCALIDAD>;

-- Si está consolidada: totales del padre recalculados
SELECT id_edan, total_poblacion_afectada, total_familias_afectadas,
       total_familias_damnificadas
FROM edan.edan WHERE id_edan = <ID_EDAN_PADRE>;
```

### curl (flujo E2E observado 2026-12-14)
> Usar una localidad temporal; al final borrarla con SQL (cascade). Tokens: rol 1 = usuario 2; rol 6 = usuario 28; rol 7 = usuario 30 (ajustar a usuarios reales del gemelo).

1. Crear localidad temporal como rol 7 (o usar una existente):
```bash
curl -s -X POST "http://127.0.0.1:8000/api/v2/edan/formularios/completo" \
  -H "Authorization: Bearer $TOKEN_ROL7" -H "Content-Type: application/json" \
  --data @/tmp/opencode/post_new.json
```
Resultado observado: `200`; localidad `343832`, uuid `6342fee9-dc71-4a82-910b-17c4d3b04898`, owner 30, `edicion_fuerza_mayor=false`.

2. GET como rol 1 y preparar payload cambiando `cabecera.localidad`:
```bash
curl -s -H "Authorization: Bearer $TOKEN_ROL1" \
  "http://127.0.0.1:8000/api/v2/edan/formularios/6342fee9-dc71-4a82-910b-17c4d3b04898/completo?comprimido=false" \
  -o /tmp/get.json
jq '.data | .cabecera.localidad = "TEST_HTTP_FM_EDIT"' /tmp/get.json > /tmp/put.json
```
Resultado observado: GET `200`.

3. PUT como rol 1 (fuerza mayor):
```bash
curl -s -X PUT "http://127.0.0.1:8000/api/v2/edan/formularios/completo" \
  -H "Authorization: Bearer $TOKEN_ROL1" -H "Content-Type: application/json" \
  --data @/tmp/put.json | jq '.data | {hubo_cambios,cambios,edicion_fuerza_mayor,campos_editados_fuerza_mayor}'
```
Resultado observado: `200`; `hubo_cambios=true`, `cambios=["cabecera"]`, `fm=true`, `campos="cabecera.localidad"`; auditoría insertada con `id_usuario_editor=2`.

4. PUT no-op (mismo documento):
```bash
curl -s -H "Authorization: Bearer $TOKEN_ROL1" \
  "http://127.0.0.1:8000/api/v2/edan/formularios/6342fee9-dc71-4a82-910b-17c4d3b04898/completo?comprimido=false" \
  -o /tmp/get2.json
jq '.data' /tmp/get2.json > /tmp/noop.json
curl -s -X PUT "http://127.0.0.1:8000/api/v2/edan/formularios/completo" \
  -H "Authorization: Bearer $TOKEN_ROL1" -H "Content-Type: application/json" \
  --data @/tmp/noop.json | jq '.data | {hubo_cambios,cambios,edicion_fuerza_mayor}'
```
Resultado observado: `200`; `hubo_cambios=false`, `cambios=[]`, `fm=false`; nº de auditorías sin cambio.

5. PUT como rol 6 no dueño:
```bash
curl -s -o /tmp/r6.json -w "%{http_code}\n" -X PUT \
  "http://127.0.0.1:8000/api/v2/edan/formularios/completo" \
  -H "Authorization: Bearer $TOKEN_ROL6" -H "Content-Type: application/json" \
  --data @/tmp/noop.json
cat /tmp/r6.json
```
Resultado observado: `403`; `{"detail":"El formulario pertenece a otro usuario"}`.

6. DELETE como rol 1:
```bash
curl -s -o /tmp/del.json -w "%{http_code}\n" -X DELETE \
  "http://127.0.0.1:8000/api/v2/edan/formularios/6342fee9-dc71-4a82-910b-17c4d3b04898" \
  -H "Authorization: Bearer $TOKEN_ROL1"
cat /tmp/del.json
```
Resultado observado: `403`; `{"detail":"Rol 1 no autorizado. Roles permitidos: (6, 7)"}`.

7. Sección nueva (rol 1): activar `imp_danos_viales=true` y enviar 1 fila en `danos_viales[]`.
Resultado observado: `200`; `cambios=["danos_viales"]`, `fm=true`, `campos="cabecera.grup_infraestructura,cabecera.imp_danos_viales,danos_viales"`; auditoría con `valores_anteriores.secciones.danos_viales=[]` y `valores_nuevos.secciones.danos_viales=[...]`.

8. Cleanup:
```sql
DELETE FROM edan.edan_localidades
WHERE uuid_edan_localidad = '6342fee9-dc71-4a82-910b-17c4d3b04898';
-- Verificar 0 en localidad, secciones, viviendas y auditoría (cascade)
```

### Regresión
- Rol 6/7 editan su propia localidad por `/completo`: `200`, sin FM, reemplazo exacto (filas ausentes se borran).
- Rol 6/7 editan localidad ajena: `403`.
- Rol 1 edita su propia localidad: `200`, `edicion_fuerza_mayor=false`.
- No-op de rol 1: cero escrituras y cero auditorías.
- `POST /fotografias` y `DELETE` con rol 1: `403`.
- Localidad consolidada: totales del EDAN padre actualizados en la misma transacción final; rollback de prueba restauró los valores (500→501 con auditoría, luego rollback a 500 y auditoría 0).
- Endpoints protegidos siguen exigiendo JWT (`401` sin token).

## 11. Notas
- **Atomicidad parcial (conocida):** los upserts por sección confirman por fila/transacción antes de la fase final; la purga, flags, recálculo y auditoría van en el commit final de `_aplicar_completo`. Si falla la fase final, las filas upsertadas pueden quedar aplicadas y la auditoría no; no se refactorizó (decisión Opción A). El no-op no escribe nada.
- No hay dump nuevo por ser cambio solo de código (la migración v2.90.0 ya estaba). Regenerar dump si el gemelo necesita línea base post-cambio.
- Rollback: revertir el código de `api/edan/service_v2_nuevas.py` y `api/edan/router_v2_nuevas.py`; las columnas/tabla de auditoría pueden quedarse (inofensivas) o eliminarse con la migración inversa si se desea.
- Pendiente explícito: commit final del working tree según indique el usuario.
- El `PUT` legacy `/{id}/localidades/{id_localidad}` queda restringido a roles 6/7; no usar para fuerza mayor de rol 1.
