# REPOSITORIO_firma_digital_agetic_v292.md

## 1. Contexto
- Esquema/módulo: `repositorio` + módulo `api/firma_digital/` (AGETIC/Firma Digital).
- Rama: `feature/todos-cambios-v292-registrados-gemelo-20261214`.
- Fecha: 2026-12-14.
- Detonante: un PDF firmado con AGETIC aparecía sin firma o no se revalidaba. Pruebas locales mostraron que el servicio de API en systemd no tiene salida directa a `validar.firmadigital.bo` y fallaba con `AGETIC no disponible: All connection attempts failed`; el shell sí puede porque exporta `HTTPS_PROXY=http://10.10.0.11:3128`.

## 2. Objetivo y decisiones
- Objetivo: que la validación de firmas AGETIC funcione desde la API/systemd y que el repositorio expona campos derivados de firma en todas las lecturas, incluyendo `/documentos/todo`.
- Decisiones:
  - Se agrega `AGETIC_PROXY_URL` como configuración dedicada al proxy de AGETIC. No se fuerza proxy global para toda la API; `httpx` del módulo firma digital usa este valor si está definido.
  - Se mantiene `AGETIC_BASE_URL=https://validar.firmadigital.bo/backend` como destino oficial AGETIC.
  - Se robustece `validar_pdf_url()` con manejo de errores de conexión/HTTP para devolver `502` en lugar de stack trace.
  - Se normaliza el resultado de AGETIC agregando:
    - `firma_valida_real`: true si AGETIC reportó una firma con integridad, cadena de confianza, vigencia y revocación aceptables.
    - `firma_estado`: `firma_valida | firma_invalida | sin_firma | error_validacion | sin_validacion`.
  - Se conservan los campos legacy por compatibilidad:
    - `firma_validada`: significa "AGETIC respondió / proceso completado", no "firma válida".
    - `tiene_firma_digital`: significa `cantidad_firmas > 0`.
  - Se agrega `POST /api/v2/repositorio/documentos/{id_documento}/validar` que revalida un documento guardado y **sí persiste** `tiene_firma_digital`, `resultado_firma` y `fecha_validacion_firma`. Esto permite corregir PDFs que quedaron sin firma por un fallo temporal de AGETIC/proxy.
  - `GET /api/v2/repositorio/documentos/todo` ahora anida documentos con `cantidad_firmas`, `firma_validada`, `firma_valida_real`, `firma_estado` y `fecha_validacion_firma`.
  - No hay migración de esquema: los campos salen derivados del JSONB `repositorio.documentos.resultado_firma`.

## 3. Archivos modificados
### Código
- `api/config.py`:
  - Añade `AGETIC_PROXY_URL: str = os.getenv("AGETIC_PROXY_URL", "")`.
- `api/firma_digital/service.py`:
  - Añade `_agetic_client()` que usa `settings.AGETIC_PROXY_URL` como proxy httpx.
  - `validar_pdf()` y `validar_pdf_url()` usan `_agetic_client()`.
  - `validar_pdf_url()` captura `httpx.HTTPError` y devuelve 502.
  - Añade normalización de resultado: `_firma_individual_valida()`, `_estado_firma()`, `firma_valida_real`, `firma_estado` en `_transformar()`.
- `api/firma_digital/router.py`:
  - `POST /api/v2/firma-digital/documento/{id_documento}/validar` expone `firma_valida_real` y `firma_estado` en `data`, además de `validacion`.
- `api/repositorio/service.py`:
  - `actualizar_resultado_firma()`: UPDATE de `tiene_firma_digital`, `resultado_firma`, `fecha_validacion_firma`.
  - Añade SQL derivado:
    - `_FIRMAS_EXIBE_VALIDA_EXISTS`
    - `_FIRMA_VALIDA_REAL_SQL`
    - `_FIRMA_ESTADO_SQL`
  - `_SELECT_DOCS` ahora devuelve `firma_valida_real` y `firma_estado` en todas las lecturas de documentos.
  - `repositorio_todo()` ahora incluye en cada documento anidado:
    - `cantidad_firmas`
    - `firma_validada`
    - `firma_valida_real`
    - `firma_estado`
    - `fecha_validacion_firma`
- `api/repositorio/router.py`:
  - `_resultado_firma_error()` unifica errores persistidos con `firma_valida_real=false` y `firma_estado=error_validacion`.
  - `POST /api/v2/repositorio/documentos/{id_documento}/validar`: revalida PDF del repositorio y guarda resultado.
  - En `GET /api/v2/repositorio/documentos` documenta los nuevos campos derivados en `_CAMPOS_FIRMA` y ejemplo plano.
- `api/repositorio/schemas.py`:
  - `DocumentoResponse` agrega `firma_valida_real: bool = False` y `firma_estado: str | None`.

### Configuración / despliegue
- `.env` local (no versionado): `AGETIC_PROXY_URL=http://10.10.0.11:3128`.
- `.env.example`:
  - Añade bloque `AGETIC_BASE_URL`, `AGETIC_TIMEOUT`, `AGETIC_MAX_SIZE_MB`, `AGETIC_PROXY_URL`.
- `despliegue/scripts/04_configurar_env.sh`:
  - Añade el bloque AGETIC en el `.env` generado.
  - Cambia la nota final a `AGETIC_PROXY_URL` cuando el servidor sale por proxy corporativo.
- `despliegue/docs/01_requisitos_sistema.md`:
  - Anota que si la red corporativa exige proxy, definir `AGETIC_PROXY_URL=http://HOST:PORT`.
- `despliegue/docs/02_despliegue_desde_cero.md`:
  - Añade `AGETIC_PROXY_URL` a la lista de variables a editar.
- `INFORME_PROXY_VALIDACION_AGETIC.md`:
  - Corrige rutas documentadas de `/api/v1/firma-digital` a `/api/v2/firma-digital`.
  - Documenta `AGETIC_PROXY_URL` y los nuevos campos normalizados.
- `docs/01-componentes-y-arquitectura.md`:
  - Anota que firma digital usa `AGETIC_PROXY_URL` si la API debe salir por proxy corporativo.
- `EDAN_ESQUEMA_BD.md`:
  - Actualiza sección 11.7 con endpoints v2 reales, proxy y campos derivados.
- `mi_repositorio.md`:
  - Ejemplos actualizados con `firma_valida_real` y `firma_estado`.

## 4. Base de datos
### Tabla
- `repositorio.documentos`
- Columnas usadas por firma digital:
  - `tiene_firma_digital boolean`
  - `resultado_firma jsonb`
  - `fecha_validacion_firma timestamp`
- Migración dependiente ya existente: `v2.11.0_firma_digital.sql`.

### Campos derivados ahora expuestos por API
- `cantidad_firmas`: derivado de `resultado_firma->>'cantidad_firmas'`.
- `firma_validada`: derivado de `resultado_firma->>'finalizado'`.
- `firma_valida_real`: derivado de `resultado_firma->>'firma_valida_real'` o analizando `resultado_firma->'firmas'`.
- `firma_estado`: derivado de `resultado_firma->>'firma_estado'` o cálculo por `finalizado`, `cantidad_firmas` y contenido de `firmas`.
- `fecha_validacion_firma`: columna existente.

### Criterio actual de firma válida
Para una firma individual se considera válida si:
1. `detalleValidacion` está presente y estos campos son `EXITO` o equivalentes:
   - `documentoValidacion`
   - `cadenaConfianzaValidacion`
   - `periodoValidezValidacion`
   - `revocacionValidacion`
2. Si no hay `detalleValidacion`, se exigen flags explícitos:
   - `noModificado=true`
   - `cadenaConfianza=true`
   - `firmadoDuranteVigencia=true`
   - `certificado.revocado` vacío o "no revocado"

`timeStamp=false` NO invalida la firma; AGETIC puede validar correctamente sin sello de tiempo, como en el caso probado.

## 5. APIs exactas
### Firma digital
| Método | Ruta | Auth | Body / path | Salida |
|---|---|---|---|---|
| POST | `/api/v2/firma-digital/validar-pdf` | JWT + `REPOSITORIO` | `{pdfFirmadoBase64, contrasenia?}` | `SuccessResponse.data` con `finalizado`, `tipoRespuesta`, `mensaje`, `codigoHash`, `firmas`, `cantidad_firmas`, `firma_valida_real`, `firma_estado` |
| POST | `/api/v2/firma-digital/validar-pdf-url` | JWT + `REPOSITORIO` | `{urlArchivoFirmado}` | igual que `validar-pdf`; errores de conexión ahora 502 |
| POST | `/api/v2/firma-digital/documento/{id_documento}/validar` | JWT + `REPOSITORIO` | path `id_documento`; sin body | `SuccessResponse.data` con `id_documento`, `cantidad_firmas`, `firma_validada`, `firma_valida_real`, `firma_estado`, `tiene_firma_digital`, `guardado_en_bd: false`, `validacion` |
| POST | `/api/v2/repositorio/documentos/{id_documento}/validar` | JWT + `REPOSITORIO` | path `id_documento`; sin body | Revalida y guarda. Devuelve documento completo con `firma_valida_real` y `firma_estado` |

### Repositorio affected
- `GET /api/v2/repositorio/documentos?modo=plano`
- `GET /api/v2/repositorio/documentos/filtrar`
- `GET /api/v2/repositorio/documentos/buscar`
- `GET /api/v2/repositorio/documentos/{id_documento}`
- `GET /api/v2/repositorio/edan/{id_edan}/documentos`
- `GET /api/v2/repositorio/rida/eventos/{id_evento_rida}/documentos`
- `GET /api/v2/repositorio/documentos/codigo/{codigo_documento}`
- `GET /api/v2/repositorio/documentos/todo`

Respuesta de documentos ahora incluye campos firma:
```json
{
  "id_documento": 19,
  "nombre_documento": "firmaprueba",
  "tiene_firma_digital": true,
  "cantidad_firmas": 1,
  "firma_validada": true,
  "firma_valida_real": true,
  "firma_estado": "firma_valida",
  "fecha_validacion_firma": "2026-09-10T20:47:03.477375"
}
```

## 6. Pasos para replicar en gemelo
1. Clonar/pull la rama:
   ```bash
   git checkout feature/todos-cambios-v292-registrados-gemelo-20261214
   git pull origin feature/todos-cambios-v292-registrados-gemelo-20261214
   ```
2. Verificar que exista la migración de firma (si nunca se aplicó):
   ```bash
   psql "$DATABASE_URL" -v ON_ERROR_STOP=1 -f database/migrations/v2.11.0_firma_digital.sql
   ```
   Es idempotente y ya está en `despliegue/migraciones/`.
3. En `.env` del gemelo agregar:
   ```bash
   AGETIC_BASE_URL=https://validar.firmadigital.bo/backend
   AGETIC_TIMEOUT=60
   AGETIC_MAX_SIZE_MB=20
   AGETIC_PROXY_URL=http://HOST_PROXY:PUERTO
   ```
   En esta red local usada durante pruebas: `http://10.10.0.11:3128`.
4. Reiniciar API:
   ```bash
   sudo systemctl daemon-reload
   sudo systemctl restart sinagersat-api.service
   systemctl is-active sinagersat-api.service
   ```
5. Verificar conectividad desde el proceso/servicio, no solo desde shell interactivo.

## 7. Datos revalidados en dev
- Se revalidaron documentos existentes con `resultado_firma IS NULL`, `finalizado=false` o `cantidad_firmas=0` usando `POST /api/v2/repositorio/documentos/{id_documento}/validar`.
- Resultados observados tras la revalidación:
  - `id_documento=19` (`firmaprueba.pdf`): `firma_valida_real=true`, `firma_estado=firma_valida`, `cantidad_firmas=1`.
  - `id_documento=18` (`Receipt-2511-1331_firmado.pdf`): `firma_valida_real=false`, `firma_estado=sin_firma`, `cantidad_firmas=0`. Este PDF tiene campos `/Sig` pero con `ByteRange [ ]` y `Contents <>`, por lo que AGETIC no lo reconoce como firmado.
  - `id_documento=401`, `403`, `404`: pasaron de `error_validacion` a `sin_firma` (AGETIC ya accesible por proxy y sin firmas detectadas).
  - `id_documento=398`, `399`: pasaron de `sin_validacion` a `sin_firma`.
  - `id_documento=400`: queda `error_validacion`; archivo de 45 bytes no es un PDF utilizable.

## 8. Pruebas ejecutadas en dev
- `python -m py_compile api/firma_digital/service.py api/firma_digital/router.py api/repositorio/service.py api/repositorio/router.py api/repositorio/schemas.py api/config.py` → OK.
- Servicio `sinagersat-api.service` reiniciado, `active`.
- Diagnóstico de red:
  - Shell con `HTTPS_PROXY` → `GET https://validar.firmadigital.bo/backend/configuraciones` = 200.
  - Sin proxy / API systemd antes del fix → fallo: `All connection attempts failed`.
- `POST /api/v2/firma-digital/documento/19/validar` con PDF firmado:
  - Antes: 502.
  - Después: 200.
  - `cantidad_firmas=1`, `firma_valida_real=true`, `firma_estado=firma_valida`.
- `POST /api/v2/firma-digital/validar-pdf` con `firmaprueba.pdf`:
  - 200 con `firma_valida_real=true`, `firma_estado=firma_valida`.
- `POST /api/v2/firma-digital/validar-pdf-url`:
  - URL no http/https → 400.
  - URL inexistente → 200 con `finalizado=false`, `firma_estado=error_validacion` (respuesta de AGETIC).
- `POST /api/v2/repositorio/documentos/19/validar`:
  - 200 y guarda resultado: `firma_valida_real=true`, `firma_estado=firma_valida`.
- `GET /api/v2/repositorio/documentos/todo?origen=EDAN&id_edan=79`:
  - `id_documento=19`: `cantidad_firmas=1`, `firma_valida_real=true`, `firma_estado=firma_valida`.
  - `id_documento=18`: `cantidad_firmas=0`, `firma_valida_real=false`, `firma_estado=sin_firma`.
- `GET /api/v2/repositorio/documentos?modo=plano&id_edan=79`:
  - incluye los nuevos campos.
- `GET /api/v2/repositorio/documentos/filtrar?origen=EDAN&id_edan=79`:
  - incluye los nuevos campos.
- `GET /api/v2/repositorio/documentos/buscar?q=firma`:
  - incluye los nuevos campos.
- OpenAPI:
  - `DocumentoResponse` expone `firma_valida_real` y `firma_estado`.
  - Rutas firma permanecen `/api/v2/firma-digital/...`.

## 9. Notas para el frontend
- Para pintar "Firma válida", usar `firma_valida_real` o `firma_estado=firma_valida`.
- No usar `firma_validada` como prueba de validez criptográfica: ese campo significa que AGETIC respondió.
- Para mostrar detalle de certificados/ECI/vigencia, usar `resultado_firma` del detalle `/documentos/{id}` o revalidar con `POST /firma-digital/documento/{id_documento}/validar`.
