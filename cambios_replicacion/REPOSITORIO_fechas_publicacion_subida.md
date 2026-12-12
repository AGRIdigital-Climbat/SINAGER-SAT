# REPOSITORIO_fechas_publicacion_subida.md

## 1. Contexto
- Esquema/módulo: `repositorio` (BD `repositorio.documentos`) y lectura derivada en `ond` (`/api/v2/ond/declaratorias`).
- Rama: `release/terminado`. Estado: working tree (sin commit final; checkpoint previo `27c6ad2`). Fecha: 2026-12-12.
- No hay migración nueva ni cambio de esquema BD. Es un cambio de contrato de API y de nombre semántico sobre columnas existentes.

## 2. Objetivo y decisiones
- Objetivo: que el repositorio tenga dos fechas claras en todas sus APIs:
  1. `fecha_subida`: registrada siempre por el servidor al subir (`DEFAULT now()` en BD; el cliente nunca la envía).
  2. `fecha_publicacion`: fecha que el cliente envía al subir un documento; se guarda en la columna existente `repositorio.documentos.fecha_documento`.
- Decisiones acordadas con el usuario:
  - **Opción A (sin migración)**: no se crea ni renombra columna en BD. `fecha_publicacion` es el nombre de API; por dentro se mapea a `fecha_documento`. `fecha_documento` se conserva como alias legacy para no romper clientes.
  - No se acepta `fecha_subida` desde el cliente en ninguna ruta de subida.
  - Se aplica a todas las APIs de repositorio (`/api/v1/repositorio/*` y `/api/v2/repositorio/*`) y se expone también en OND declaratorias.
  - Rechazado: agregar columna nueva `fecha_publicacion` en BD (evitaría 3 fechas y migración/backfill innecesaria).

## 3. Archivos
### NUEVOS
- `cambios_replicacion/REPOSITORIO_fechas_publicacion_subida.md`: este handoff.

### MODIFICADOS
- `api/repositorio/schemas.py`:
  - `DocumentoCreate`: agrega `fecha_publicacion: date`; `fecha_documento` pasa a `Optional[date]` legacy.
  - `DocumentoResponse`: agrega `fecha_publicacion: Optional[date]`; `fecha_documento` documentado como legacy.
  - `DocumentoGrupoResponse`: agrega `fecha_publicacion_max: Optional[date]`; `fecha_documento_max` documentado como legacy.
- `api/repositorio/service.py`:
  - `_SELECT_DOCS`: agrega `d.fecha_documento AS fecha_publicacion` para que detalle/listado devuelvan ambas fechas.
  - `_aplicar_filtros_documentos`: agrega parámetros `fecha_publicacion_desde`/`fecha_publicacion_hasta` mapeados a `d.fecha_documento`.
  - `list_documentos_filtrados`, `list_documentos_grupos`, `repositorio_todo`: aceptan los nuevos filtros de fecha de publicación y `repositorio_todo` selecciona `d.fecha_documento AS fecha_publicacion` en documentos anidados.
  - `list_documentos_grupos`: agrega `max(d.fecha_documento) AS fecha_publicacion_max`.
- `api/repositorio/router.py`:
  - Nuevo helper `_resolver_fecha_publicacion(fecha_publicacion, fecha_documento)`: prioriza `fecha_publicacion`, fallback legacy `fecha_documento`, valida `YYYY-MM-DD` y lanza `422` si falta o es inválida.
  - `POST /api/v{1,2}/repositorio/edan/{id_edan}/documentos`, `/rida/eventos/{id_evento_rida}/documentos`, `/documentos`: aceptan `fecha_publicacion` (preferido) y `fecha_documento` (legacy); pasan la fecha resuelta a `service.upload_documento`.
  - `GET /repositorio/documentos`, `/documentos/todo`, `/documentos/filtrar`: agregan `fecha_publicacion_desde`/`fecha_publicacion_hasta`.
  - Respuestas de detalle/grupo/todo incluyen `fecha_publicacion`, `fecha_documento` (legacy) y `fecha_subida`.
- `api/ond/service.py`:
  - `declaratorias()`: respuesta agrega `"fecha_publicacion"` con el mismo valor de `fecha_promulgacion`; se conserva `fecha_promulgacion` por compatibilidad.

### FUERA DEL REPO
- `/etc/systemd/system/sinagersat-api.service`: sin cambio de contenido. Se reinició la unidad tras deploy (`systemctl restart sinagersat-api`; estado `active`, 3 workers, puerto 8000).

## 4. Migraciones
- **Sin migración nueva.** No hay archivo en `database/migrations/` ni espejo en `despliegue/migraciones/`.
- No se alteran objetos de BD: `repositorio.documentos.fecha_documento` (date) sigue siendo la fecha de publicación/documento; `repositorio.documentos.fecha_subida` (timestamp, `DEFAULT now()`) sigue siendo la fecha de subida del servidor.

## 5. BD — objetos creados/alterados
- No se crean ni alteran tablas, columnas, vistas, índices ni constraints.
- Semántica documentada:
  - `repositorio.documentos.fecha_documento` = fecha de publicación del documento (enviada por el cliente).
  - `repositorio.documentos.fecha_subida` = fecha/hora de subida al servidor (automática, `DEFAULT now()`).
  - Vistas afectadas indirectamente por alias en consultas: `ond.v_declaratorias` no se redefine; solo la API de OND agrega el campo `fecha_publicacion` desde `fecha_promulgacion`.

## 6. APIs y esquemas
### Endpoints tocados (mismo código en `/api/v1/repositorio/*` y `/api/v2/repositorio/*`)
| Método | Ruta | Auth | Parámetros clave | Respuesta |
|---|---|---|---|---|
| POST | `/repositorio/edan/{id_edan}/documentos` | JWT `get_current_user`; v1 además `module_permiso("REPOSITORIO")` | `file`, `fecha_publicacion` (opcional/preferido), `fecha_documento` (legacy), `nombre_documento`, `id_tipo_documento`, geografía | `201 SuccessResponse` con `data` del documento (incluye `fecha_publicacion`, `fecha_documento`, `fecha_subida`) |
| POST | `/repositorio/rida/eventos/{id_evento_rida}/documentos` | igual | igual | igual |
| POST | `/repositorio/documentos` | igual | igual + `codigo_documento` opcional | igual |
| GET | `/repositorio/documentos` | igual | `limit/skip/todos`, `fecha_publicacion_desde/hasta`, `fecha_desde/hasta`, geografía, tipo, q, etc. | `SuccessResponse` con `data` y `total`; grupos con `fecha_publicacion_max` |
| GET | `/repositorio/documentos/todo` | igual | mismos filtros + `limite_documentos` | `DataItemResponse` con secciones EDAN/RIDA/DOC_PRECEDENTE; documentos anidados con `fecha_publicacion` |
| GET | `/repositorio/documentos/codigo/{codigo_grupo}` | igual | `limit/skip/todos` | `DataListResponse[DocumentoResponse]` con `fecha_publicacion` |
| GET | `/repositorio/documentos/filtrar` | igual | `fecha_publicacion_desde/hasta` + legacy | `DataListResponse[DocumentoResponse]` |
| GET | `/repositorio/documentos/edan/{id_edan}` | igual | sin filtros de fecha nuevos (mantiene contrato) | `DataListResponse[DocumentoResponse]` con `fecha_publicacion` |
| GET | `/repositorio/documentos/rida/eventos/{id_evento_rida}` | igual | sin filtros de fecha nuevos (mantiene contrato) | `DataListResponse[DocumentoResponse]` con `fecha_publicacion` |
| GET | `/repositorio/documentos/{id_documento}` | igual | — | `DataItemResponse` con `fecha_publicacion`, `fecha_documento`, `fecha_subida` |
| GET | `/api/v2/ond/declaratorias` | Público (sin token) | `desde/hasta` etc. | `SuccessResponse` con `fecha_publicacion` y `fecha_promulgacion` |

### Envelope de respuesta (ejemplo recortado)
Subida:
```json
{
  "success": true,
  "message": "Documento subido correctamente",
  "data": {
    "id_documento": 405,
    "fecha_publicacion": "2026-12-12",
    "fecha_documento": "2026-12-12",
    "fecha_subida": "2026-12-12T14:15:00",
    "tipo_codigo": "declaratoria_emergencia",
    "tipo_nombre": "Declaratoria de emergencia"
  }
}
```
Listado agrupado (grupo):
```json
{
  "success": true,
  "message": "Grupos de documentos listados",
  "total": 3,
  "data": [
    {
      "clave": "070101/2026/003",
      "total_documentos": 3,
      "fecha_publicacion_max": "2026-12-10",
      "fecha_documento_max": "2026-12-10",
      "fecha_subida_max": "2026-12-10T19:57:56"
    }
  ]
}
```
OND declaratorias:
```json
{
  "success": true,
  "message": "Declaratorias listadas",
  "data": [
    {
      "id_documento": 399,
      "tipo": "desastre",
      "fecha_publicacion": "2026-12-05",
      "fecha_promulgacion": "2026-12-05"
    }
  ]
}
```

### Códigos de error
- `422`: no se envía `fecha_publicacion` ni `fecha_documento` (`detail`: "Debe enviar fecha_publicacion...") o formato inválido (`detail`: "fecha_publicacion/fecha_documento debe ser YYYY-MM-DD").
- `401`: token ausente/inválido.
- `403`: sin permiso módulo REPOSITORIO (v1) o rol insuficiente.
- `404`: EDAN/evento RIDA/documento no encontrado.
- `400`: tipo de documento no válido o inactivo al subir.

### Contratos que NO cambian
- `fecha_documento`, `fecha_subida`, `fecha_documento_max`, `fecha_subida_max` siguen presentes.
- Estructura de envelope `SuccessResponse(message, data, total)`.
- Paginación `limit/skip/todos` y orden recientes primero según cada endpoint existente.

## 7. Config/entorno
- No hay variables de `.env` nuevas. `fecha_subida` usa `DEFAULT now()` de la tabla; no depende de variable de entorno.
- No hay cambios en `requirements.txt`.

## 8. Servicios/procesos
- Unidad: `sinagersat-api.service` (`User=prosuco`, 3 workers, puerto 8000, `EnvironmentFile=.env`).
- Comando tras deploy: `sudo systemctl restart sinagersat-api`; verificar `systemctl is-active sinagersat-api` → `active`.

## 9. Replicación en el gemelo
0. Respaldo antes de tocar nada: `bash despliegue/scripts/generar_dump.sh` y verificar que quedó en `despliegue/dump/` (no hay cambio de BD, pero es línea base).
1. `git pull release/terminado` (o aplicar los archivos modificados listados en §3).
2. No hay migraciones que aplicar.
3. No hay `pip install` nuevo.
4. Reiniciar API: `sudo systemctl restart sinagersat-api`; `systemctl is-active sinagersat-api` → `active`.
5. No hay precargas de modelos/datos.

## 10. Verificación
### SQL (origen)
```sql
SELECT id_documento, fecha_documento AS fecha_publicacion, fecha_subida
FROM repositorio.documentos
ORDER BY id_documento DESC
LIMIT 5;
```
Esperado: cada documento activo tiene `fecha_publicacion` (fecha enviada al subir) y `fecha_subida` con hora del servidor.

### curl (ejemplos; usar `$TOKEN` válido)
- POST sin fecha: `curl -s -o /dev/null -w "%{http_code}" -H "Authorization: Bearer $TOKEN" -F file=@f.pdf http://127.0.0.1:8000/api/v2/repositorio/documentos ...` → `422`.
- POST con `fecha_publicacion=2026-12-12` → `201`; BD guarda `fecha_documento=2026-12-12` y `fecha_subida=now()`.
- GET `.../documentos?fecha_publicacion_desde=2026-12-01&fecha_publicacion_hasta=2026-12-31` → `200`.
- GET `/api/v2/ond/declaratorias` → `200` y cada ítem incluye `fecha_publicacion`.

### Regresión
- Endpoints protegidos siguen exigiendo auth.
- Clientes antiguos que envían `fecha_documento` siguen funcionando (legacy).
- `fecha_subida` nunca se acepta del cliente.

## 11. Notas
- No hay dump nuevo por falta de cambio de BD; el dump actual `db_sinagersat_20261212_131144.sql` sigue vigente como línea base.
- Pendiente explícito: commit final del working tree (paquetes AS y AT) según indique el usuario.
- Si en el futuro se quiere columna física `fecha_publicacion` en BD, requeriría migración, backfill `fecha_publicacion = fecha_documento` y actualizar todos los consumidores (no incluido aquí).