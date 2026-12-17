# BD — `repositorio`/`publico`/`ond` / descarga PDF pública solo para declaratorias (sin migración)

## 1. Contexto

- Módulos: `api/publico` (endpoint público nuevo), `api/ond` (URLs en respuesta), `api/repositorio` (servicio/endpoint auth existente sin cambios).
- Rama: `feature/todos-cambios-v292-registrados-gemelo-20261214`; base HEAD `6ad1e72`.
  Cambios en **working tree sin commit final** al redactar (2026-12-17).
- Origen verificado: `http://10.10.0.24:8000`, BD `db_sinagersat`.

## 2. Objetivo y decisiones

1. Exponer una descarga **pública (sin auth)** del PDF de documentos del repositorio, **idéntica** en respuesta al endpoint autenticado, pero **solo** para los 4 tipos de declaratoria creados/renombrados en BB:
   - `declaratoria_emergencia` (id 75 en origen)
   - `declaratoria_desastre` (id 18)
   - `declaratoria_emergencia_departamental` (id 77, autogenerado)
   - `declaratoria_desastre_departamental` (id 78, autogenerado)
2. Gateo por **`tipo_codigo`** (no por ID hardcodeado) para que funcione igual en el gemelo aunque los IDs difieran.
3. Cualquier otro tipo (ej. `ley_municipal`) o documento inexistente/inactivo → **404 genérico** (no revela existencia). Seguridad: queda descargable sin token cualquier documento activo de esos 4 tipos (enumerable por ID); alcance aceptado por el usuario.
4. El endpoint autenticado original **no cambia**. `/uploads` StaticFiles **no cambia**. No se expone metadata/listado público.

## 3. Archivos

### Nuevos
| Archivo | Contenido |
|---|---|
| `cambios_replicacion/REPOSITORIO_descarga_publica_declaratorias_v295.md` | Este handoff. |

### Modificados
| Archivo | Qué cambió |
|---|---|
| `api/publico/router.py` | Constante `DECLARATORIA_TIPOS_PUBLICOS` (4 códigos). Nuevo `GET /repositorio/documentos/{id_documento}/descargar` (público, sin auth): valida activo + tipo permitido, resuelve `UPLOAD_DIR/path_archivo`, devuelve `FileResponse(application/pdf, filename=nombre_original)`; 404 en cualquier otro caso. Imports `Path`, `HTTPException`, `FileResponse`, `settings`, `repositorio_service`. |
| `api/ond/service.py` | `DECLARATORIA_TIPOS_PUBLICOS = set(DECLARATORIA_TIPOS_CODIGOS)`. `_doc_urls(id_documento, tipo_codigo=None)`: si el tipo es de los 4 → `url_descarga` apunta a `/api/v2/publico/repositorio/documentos/{id}/descargar`; si no, mantiene `/api/v2/repositorio/documentos/{id}/descargar` (auth). `url_detalle` sigue siempre auth. `declaratorias()` pasa `tipo_documento_codigo`. |

### Fuera del repo
No aplica.

## 4. Migraciones
Sin migración.

## 5. BD
Sin cambios de esquema/datos. Lee `repositorio.documentos` + `tipo_codigo` vía `repositorio.service.get_documento` existente.

## 6. APIs y esquemas

| Método + ruta completa | Auth | Parámetros | Respuesta |
|---|---|---|---|
| `GET /api/v2/publico/repositorio/documentos/{id_documento}/descargar` | **Ninguna (público)** | `id_documento` path int | `200 application/pdf` (`Content-Disposition` filename original). `404 {"detail":"Documento no encontrado o inactivo"}` si no existe/inactivo/no es de los 4 tipos; `404 {"detail":"Archivo no encontrado en servidor"}` si falta el archivo. |
| `GET /api/v2/repositorio/documentos/{id_documento}/descargar` | JWT `get_current_user` (v1 además permiso módulo REPOSITORIO) | igual | **SIN CAMBIOS** (mismo contrato/behaviour). |
| `GET /api/v2/ond/declaratorias` | público | (sin cambio) | **SIN CAMBIOS** de forma; solo el valor de `data[].documento.url_descarga`: público para los 4 tipos, auth para otros. `url_detalle` sigue auth. |

Ejemplos reales (2026-12-17, origen):
- `GET /api/v2/publico/repositorio/documentos/399/descargar` (399=`declaratoria_desastre`) → **200** `application/pdf` (body `%PDF-...`).
- `GET /api/v2/publico/repositorio/documentos/404/descargar` (404=`ley_municipal`, no permitido) → **404** `{"detail":"Documento no encontrado o inactivo"}`.
- `GET /api/v2/publico/repositorio/documentos/999999/descargar` → **404** `{"detail":"Documento no encontrado o inactivo"}`.
- `GET /api/v2/repositorio/documentos/399/descargar` sin token → **401** `{"detail":"Not authenticated"}`; con Bearer → **200** `application/pdf`.
- `GET /api/v2/ond/declaratorias?todos=true` → item 399 (`declaratoria_desastre`) `url_descarga=/api/v2/publico/repositorio/documentos/399/descargar`; item 404 (`ley_municipal`) `url_descarga=/api/v2/repositorio/documentos/404/descargar`.

## 7. Config/entorno
Sin cambios.

## 8. Servicios/procesos
Cambio de código Python → requiere reinicio API. Ejecutado: `systemctl restart sinagersat-api.service` → **active**, 3 workers. `motoria-embeddings` active (no tocado).

## 9. Replicación en el gemelo

0. Respaldo previo: `bash despliegue/scripts/generar_dump.sh`.
1. `git pull` de la rama/commit con este cambio (y con BB/BC).
2. (sin pip/migración)
3. `systemctl restart sinagersat-api.service` y confirmar `active` + 3 workers.

## 10. Verificación

```bash
# público permitido (tipo declaratoria)
curl -sS -o /tmp/a.pdf -w '%{http_code} %{content_type}\n' http://HOST:8000/api/v2/publico/repositorio/documentos/399/descargar
# 200 application/pdf

# público NO permitido (otro tipo) / inexistente
curl -sS http://HOST:8000/api/v2/publico/repositorio/documentos/404/descargar   # 404
curl -sS http://HOST:8000/api/v2/publico/repositorio/documentos/999999/descargar # 404

# endpoint auth intacto
curl -sS -o /dev/null -w '%{http_code}\n' http://HOST:8000/api/v2/repositorio/documentos/399/descargar           # 401
curl -sS -o /dev/null -w '%{http_code}\n' -H "Authorization: Bearer $T" http://HOST:8000/api/v2/repositorio/documentos/399/descargar  # 200

# OND apunta a URL pública solo para los 4
curl -sS http://HOST:8000/api/v2/ond/declaratorias?todos=true | jq '.data[].documento'
```

## 11. Notas
- Descarga pública = sin token para cualquiera que conozca el `id_documento` **y** el doc sea de uno de los 4 tipos; otros tipos permanecen detrás de JWT.
- `url_detalle` (metadata) permanece autenticado por diseño (no se pidió público).
- Rollback: revertir los dos archivos y reiniciar API.
