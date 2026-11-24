# UMEE — Expedientes de respuesta rápida (RIDA)

> **Esquema(s):** `rida` (tablas existentes: `evento_rida`, `solicitud`, `solicitud_documento`, `comando_incidente`, `requerimiento_umee`, `entrega`, `entrega_detalle`, `cat_unidad_militar`, `cat_modalidad`, `cat_articulo`, `cat_requisito`, `cat_estado_evento`, `almacen`, `almacen_stock`, `almacen_solicitud`, `almacen_solicitud_detalle`).  
> **Módulo API:** `api/umee` (`router.py`, `schemas.py`, `service.py`) montado en `api/main.py` como `umee` en `V2_ROUTERS`.  
> **Rama/commit:** `migraciones` (working tree, base `7df17f0`); paquete sin commit al redactar.  
> **Migración:** ninguna nueva — reutiliza tablas creadas por migraciones previas (`v2.x` hasta `v2.70.0`).  
> **Auth:** `module_permiso("RIDA")` (JWT). Roles de escritura: `(1,2,5,6,7,8,9)`.

---

## 1. Objetivo
Expedientes UMEE (modalidad Respuesta Rápida) sobre un evento RIDA: creación/listado con scope geográfico por rol, checklist de requisitos, documentos (PDF), comandos/incidentes, requerimientos, solicitudes de salida, disponibilidad, entregas y detalle de entrega. Integración con almacenes (stock/solicitudes/entregas) y catálogos RIDA.

## 2. Archivos
- **NUEVOS:** `api/umee/__init__.py`, `api/umee/router.py`, `api/umee/schemas.py`, `api/umee/service.py`.
- **MODIFICADOS:** `api/main.py` (import `umee_router`, entrada `("umee", umee_router)` en `V2_ROUTERS`).
- **FUERA DEL REPO:** ninguno.
- **DOCS:** `ArquitecturaBackendRIDAUMEE.md` (raíz), `docs/pruebas_api/umee_fase1_expediente.md`.

## 3. BD — objetos usados (sin cambios de esquema)
Tablas `rida.*` ya existentes (creadas por migraciones previas). UMEE solo las consume/actualiza datos. No se crean columnas ni vistas nuevas. Verificar que las migraciones hasta `v2.70.0` estén aplicadas antes de replicar.

## 4. APIs y esquemas
Prefijo completo: `/api/v2/rida/umee`. Content-Type JSON salvo carga de documentos (`multipart/form-data`). Envelope estándar: `success`, `message`, `data`, `total`.

| Método | Ruta | Auth | Descripción |
|---|---|---|---|
| GET | `/cat-unidades-militares` | JWT (RIDA) | Catálogo `rida.cat_unidad_militar` activo, completo (sin paginación). |
| GET | `/expedientes` | JWT (RIDA) | Listado paginado/filtrado (`limit`, `skip`, `todos`, `id_evento_rida`, `id_departamento`, `id_municipio`, `fecha_desde`, `fecha_hasta`, `q`). Scope geográfico por rol. |
| POST | `/expedientes` | JWT (RIDA, roles escritura) | Crear expediente UMEE. |
| GET | `/expedientes/{id_solicitud}` | JWT (RIDA) | Detalle del expediente. |
| GET | `/expedientes/{id_solicitud}/checklist` | JWT (RIDA) | Checklist de requisitos. |
| POST | `/expedientes/{id_solicitud}/documentos` | JWT (RIDA, roles escritura) | Subir documento PDF. |
| GET | `/expedientes/{id_solicitud}/documentos` | JWT (RIDA) | Listar documentos. |
| GET | `/expedientes/{id_solicitud}/documentos/{id_solicitud_documento}` | JWT (RIDA) | Detalle de documento. |
| GET | `/expedientes/{id_solicitud}/documentos/{id_solicitud_documento}/descargar` | JWT (RIDA) | Descargar PDF. |
| PUT | `/expedientes/{id_solicitud}/documentos/{id_solicitud_documento}` | JWT (RIDA, roles escritura) | Actualizar metadata de documento. |
| GET | `/expedientes/{id_solicitud}/comandos` | JWT (RIDA) | Listar comandos/incidentes. |
| POST | `/expedientes/{id_solicitud}/comandos` | JWT (RIDA, roles escritura) | Crear comando/incidente. |
| GET | `/expedientes/{id_solicitud}/comandos/{id_comando}` | JWT (RIDA) | Detalle comando. |
| PUT | `/expedientes/{id_solicitud}/comandos/{id_comando}` | JWT (RIDA, roles escritura) | Actualizar comando. |
| GET | `/expedientes/{id_solicitud}/requerimientos` | JWT (RIDA) | Listar requerimientos. |
| POST | `/expedientes/{id_solicitud}/requerimientos` | JWT (RIDA, roles escritura) | Crear requerimiento. |
| GET | `/expedientes/{id_solicitud}/requerimientos/{id_requerimiento}` | JWT (RIDA) | Detalle requerimiento. |
| PUT | `/expedientes/{id_solicitud}/requerimientos/{id_requerimiento}` | JWT (RIDA, roles escritura) | Actualizar requerimiento. |
| GET | `/expedientes/{id_solicitud}/disponibilidad` | JWT (RIDA) | Disponibilidad. |
| GET | `/expedientes/{id_solicitud}/solicitudes-salida` | JWT (RIDA) | Listar solicitudes de salida. |
| POST | `/expedientes/{id_solicitud}/solicitudes-salida` | JWT (RIDA, roles escritura) | Crear solicitud de salida. |
| GET | `/expedientes/{id_solicitud}/solicitudes-salida/{id_solicitud_salida}` | JWT (RIDA) | Detalle solicitud de salida. |
| GET | `/expedientes/{id_solicitud}/entregas` | JWT (RIDA) | Listar entregas. |
| POST | `/expedientes/{id_solicitud}/entregas` | JWT (RIDA, roles escritura) | Crear entrega. |
| GET | `/expedientes/{id_solicitud}/entregas/{id_entrega}` | JWT (RIDA) | Detalle entrega. |
| PUT | `/expedientes/{id_solicitud}/entregas/{id_entrega}` | JWT (RIDA, roles escritura) | Actualizar entrega. |
| PUT | `/expedientes/{id_solicitud}/entregas/{id_entrega}/detalle/{id_detalle}` | JWT (RIDA, roles escritura) | Actualizar detalle de entrega. |

Modelos Pydantic: `ExpedienteUmeeCreate/Response/DetalleResponse`, `DocumentoUmeeResponse/Update`, `ComandoIncidenteCreate/Update/Response`, `RequerimientoUmeeCreate/Update/Response`, `SolicitudSalidaUmeeCreate/Response` (+ detalle), `EntregaUmeeCreate/Update/Response` (+ detalle), `CatUnidadMilitarResponse`, `ChecklistItemResponse`, `EntregaDetalleCreate/Response`.

## 5. Config/entorno
Sin variables nuevas. Requiere las mismas que RIDA/almacenes. Uploads en `uploads/` (montado en `/uploads`).

## 6. Servicios/procesos
Sin unidades systemd nuevas. Corre bajo el mismo servicio `sinagersat-api` (FastAPI, 3 workers).

## 7. Replicación en el gemelo
1. `git pull migraciones` (incluye `api/umee/*` y `api/main.py`).
2. `pip install -r requirements.txt` (sin cambios).
3. Aplicar migraciones hasta `v2.70.0` (UMEE no añade migraciones nuevas).
4. Reiniciar API: `./stop.sh && ./start_api.sh` (o `systemctl restart sinagersat-api`).
5. Verificar que `/api/v2/rida/umee/expedientes` responde 401 sin token y 200 con token válido.

## 8. Verificación
- SQL: `SELECT to_regclass('rida.solicitud');` (y tablas relacionadas) no nulo.
- curl: `GET /api/v2/rida/umee/expedientes` con JWT → 200; sin JWT → 401.
- Regresión: endpoints RIDA existentes siguen funcionando.

## 9. Notas
- UMEE depende de la integridad de tablas RIDA/almacenes; no es independiente.
- Scope geográfico por rol se aplica en `service.py`; validar con usuarios de distintos roles en el gemelo.
- No incluye migración propia: si el gemelo no tiene las tablas RIDA/almacenes, primero aplicar migraciones previas.
