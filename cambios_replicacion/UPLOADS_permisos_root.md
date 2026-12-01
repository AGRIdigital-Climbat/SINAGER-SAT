# Uploads — permisos de filesystem (root vs prosuco)

## 1. Contexto
- Módulos: `api/upload.py`, `api/almacenes/service.py`, `api/repositorio/router.py`,
  `api/rida/solicitudes/router.py`, `api/umee/router.py`.
- Servicio: `sinagersat-api.service` corre como `User=prosuco` (puerto 8000).
- Base HEAD: working tree (sin commit).

## 2. Objetivo y decisiones
- Varios directorios de upload (`uploads/rida/*`, `uploads/almacenes/*`,
  `uploads/repositorio/municipal/*`) quedaron propiedad de `root:root` (creados por
  un proceso root). Al subir archivos la API (prosuco) lanzaba `PermissionError`
  → 500 genérico.
- Fix operativo: `chown -R prosuco:prosuco` de esas rutas.
- Hardening de código: las creaciones/escrituras de archivo ahora capturan
  `PermissionError/OSError` y devuelven 403 con `detail` descriptivo en vez de 500.
- Deploy: `desplegar_todo.sh` pre-crea y chownea todos los subdirectorios de upload.

## 3. Archivos
- MODIFICADOS:
  - `api/upload.py` → `save_upload_file` y `save_documento_pdf`: `mkdir` y
    `open/write` envueltos en try/except → HTTPException 403.
  - `api/almacenes/service.py` → `_guardar_evidencia_file`: `mkdir` y
    `write_bytes` envueltos → Exception con mensaje descriptivo.
- `api/firma_digital/service.py` → `validar_pdf`: captura `httpx.HTTPError` y
  lanza HTTPException 502 (antes ConnectError no capturada → 500).
  - `deploy/desplegar_todo.sh` → step 8 crea/chownea `uploads/edan/documentos`,
    `uploads/rida/{documentos,solicitudes,umee}`, `uploads/almacenes/entregas`,
    `uploads/repositorio/municipal`.
- FUERA DEL REPO: `uploads/rida`, `uploads/almacenes`, `uploads/repositorio/municipal`
  (chown aplicado).

## 4. Migraciones
- No aplica.

## 5. BD
- No aplica.

## 6. APIs
- Endpoints afectados indirectamente (subida de archivos):
  - `POST /api/v2/upload` (imágenes)
  - `POST /api/v2/repositorio/edan/{id_edan}/documentos`
  - `POST /api/v2/repositorio/rida/eventos/{id_evento_rida}/documentos`
  - `POST /api/v2/repositorio/documentos` (DOC_PRECEDENTE)
  - `POST /api/v2/rida/solicitudes/{id}/documentos/{req}` (via save_documento_pdf)
  - `POST /api/v2/rida/umee/.../documentos` (via save_documento_pdf)
  - `POST /api/v2/almacenes/.../evidencia` (via _guardar_evidencia_file)
- Antes: PermissionError → 500 genérico. Ahora: 403 con detail descriptivo
  (si vuelve a ocurrir por permisos).

## 7. Config/entorno
- No aplica.

## 8. Servicios/procesos
- `sinagersat-api.service` reiniciado tras el fix; estado `active`, 3 workers.

## 9. Replicación en el gemelo
1. `git pull` (estos cambios).
2. `sudo chown -R prosuco:prosuco uploads/rida uploads/almacenes uploads/repositorio/municipal`
   (y cualquier otra ruta root-owned bajo uploads).
3. `sudo systemctl restart sinagersat-api.service`.
4. Verificar `find uploads -user root` vacío y subida de prueba 201.

## 10. Verificación
- `find uploads -user root` → 0.
- Subida de PDF a `/api/v2/repositorio/rida/eventos/15/documentos` → 201 (probado tras chown).
- `py_compile` de `api/upload.py` y `api/almacenes/service.py` OK.
- Subida de prueba a `/api/v2/repositorio/rida/eventos/15/documentos` → 201 (doc 396,
  luego eliminado); firma AGETIC no disponible se registra en `resultado_firma`
  sin abortar la subida.

## 11. Notas
- El JWT no estaba involucrado; el 500 era por filesystem.
- Si en el gemelo las carpetas se crean como root (p. ej. por un script root),
  el chown del paso 9 corrige; el hardening evita 500 y devuelve 403 claro.
