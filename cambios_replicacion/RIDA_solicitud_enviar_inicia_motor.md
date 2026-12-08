# RIDA — Enviar solicitud e iniciar motor automáticamente (3 modalidades)

## 1. Contexto
- Esquema/módulo: `rida` / `api.rida.solicitudes` (+ usa `api.motor_aprobacion`).
- Rama/commit base: `actualizaciones` @ `28e3d72` (2026-12-05). Cambio en working tree (sin commit al redactar).
- Fecha: 2026-12-05.

## 2. Objetivo y decisiones
- Al confirmar el modal frontend “Crear, subir y enviar” / “Subir documentos y enviar” (3 modalidades: Ayuda Humanitaria, Respuesta Inmediata/UMEE, Rehabilitación-Insumos) el motor debe iniciar **automáticamente** en la primera fase, sin pasar por la bandeja.
- Decisión: centralizar en un endpoint nuevo de solicitudes `POST /api/v2/rida/solicitudes/{id_solicitud}/enviar` que (a) valida checklist instancia 1 completo, (b) normaliza a `ENVIADA`, (c) inicia el motor por modalidad. Idempotente si ya está en flujo.
- No se inicia desde bandeja: el inicio ocurre al “enviar”. `crear_solicitud` sigue creando en `ENVIADA` pero NO inicia motor (contrato previo se mantiene).
- Mapeo motor por modalidad (existente, `api.motor_aprobacion.service.MODALIDAD_MOTOR`): 1=`AYUDA_HUMANITARIA`, 2=`RESPUESTA_INMEDIATA`, 3=`REHABILITACION_INSUMOS`. Modalidad sin motor → 409.
- **Documentos opcionales al inicio y durante aprobación (todas las modalidades):** no se exige checklist instancia 1 ni al enviar/iniciar ni al aprobar nivel 1. El control/validación de documentos lo realiza el frontend (se suben en partes por modal).
- Idempotencia: si etapa en (`EN_APROBACION`,`APROBADA`,`AUTORIZADA`,`DESPACHADA`,`ENTREGADA`,`CERRADA`) NO reinicia (no borra filas) y devuelve aprobación actual + `enviado:false`. `RECHAZADA` → 409. Solo envía desde `ENVIADA`/`BORRADOR`.
- Sin migración de BD. Sin cambio de contratos existentes.

## 3. Archivos
### NUEVOS
- (ninguno)

### MODIFICADOS
- `api/rida/solicitudes/service.py` — agrega `enviar_solicitud(db, id_solicitud, user, observaciones=None)`: valida scope (`validar_scope_solicitud`), resuelve motor (`motor_aprobacion.service.motor_code_por_modalidad`), idempotencia por etapa, **sin exigir checklist** (docs opcionales, control front), normaliza `BORRADOR→ENVIADA`, registra bitácora (`registrar_evento` acción `ENVIAR_SOLICITUD`, tipo `SOLICITUD_ENVIADA`, estado `ENVIADA`) y llama `motor_service.iniciar_motor(...)` (que pasa a `EN_APROBACION` y crea `rida.workflow_aprobacion`). Devuelve `{solicitud, aprobacion, enviado}`.
- `api/rida/solicitudes/router.py` — agrega endpoint `POST /{id_solicitud}/enviar` (`enviar_solicitud`, body `TransicionRequest|None` opcional, respuesta `DataItemResponse[dict]`, tag `RIDA > Solicitudes`). Ubicado antes de `/rechazar`. `POST /{id_solicitud}/documentos` acepta `id_tipo_documento` opcional (Form) y tolera que el front envíe `id_requisito`=id_tipo (ej. 74 Formulario RIDA) resolviendo el requisito de la modalidad por tipo.
- `api/rida/solicitudes/service.py` — `subir_documento_v2` tolera `id_requisito=None`/requisito de otra modalidad cuando hay `id_tipo_documento` explícito (no bloquea).
- `api/umee/service.py` — `enviar_expediente()`: se elimina el bloqueo por checklist instancia 1 (docs opcionales, control front).
- `api/motor_aprobacion/service.py` — `gate_estado()`: gate `checklist_instancia_1` pasa como no bloqueante (`return True,None`) para no restringir aprobación nivel 1 en los 3 workflows; el control lo hace el front.

### FUERA DEL REPO
- No aplica.

## 4. Migraciones
- `database/migrations/v2.83.0_rida_cat_requisito_formulario_rida.sql` + espejo idéntico `despliegue/migraciones/` (`diff -q` OK). Idempotente (`NOT EXISTS` por modalidad+tipo 74). Aplicada en dev.
- (Cambio de código previo sin migración.)

## 5. BD — objetos
- `rida.cat_requisito`: se insertan filas (una por modalidad 1-4, si falta) para “Formulario RIDA” (`id_tipo_documento=74`, `instancia=1`, `es_documento=TRUE`, `activo=TRUE`, `orden=max+1`). Sin alterar tablas/constraints.
- Usa existentes: `rida.solicitud`, `rida.solicitud_documento`, `rida.workflow_aprobacion`, `rida.bitacora`, `rida.workflow_definicion/nivel`, `repositorio.tipo_documento` (74).

## 6. APIs y esquemas
| Método | Ruta | Auth | Body | Respuesta |
|---|---|---|---|---|
| POST | `/api/v2/rida/solicitudes/{id_solicitud}/enviar` | JWT + `module_permiso("RIDA")` (dep del router) | JSON opcional `{"observaciones": string|null}` (reusa `TransicionRequest`) | `SuccessResponse`/DataItem: `data={solicitud, aprobacion, enviado:bool}`. `enviado=false` si ya estaba en flujo. **No exige documentos**. |

- `aprobacion`: estructura de `motor_aprobacion.service.obtener_aprobacion/iniciar_motor` (`WorkflowAprobacionResponse`-like: motor, etapa, cadena, estado_global, aprobaciones).
- Errores: 404 solicitud no encontrada; 403 scope; 409 modalidad sin motor / ya RECHAZADA / etapa no enviable; errores de `iniciar_motor` propagados. (Ya no hay 409 por checklist al enviar).
- Contratos existentes SIN cambio: `POST /rida/solicitudes` (crear), `POST /rida/solicitudes/{id}/documentos`, `GET /checklist`, `/iniciar` por motor, UMEE `/rida/umee/expedientes/{id}/enviar`.

**Flujo frontend (3 modales, las 3 modalidades):** 1) crear (si no existe) `POST /api/v2/rida/solicitudes` body `{"id_evento_rida":<id>,"id_modalidad":<1|2|3>}` → 2) subir los documentos disponibles (opcionales/parciales) `POST /api/v2/rida/solicitudes/{id}/documentos` multipart (`file`, `id_requisito`, `fecha_documento` YYYY-MM-DD, `nombre_documento`) → 3) `POST /api/v2/rida/solicitudes/{id}/enviar` body `{"observaciones":null}` → 4) navegar a detalle `/sinagersat/rida/evento/{id_evento}/...?...&solicitud={id}`. El paso 3 inicia el motor en 1ª fase aunque no se hayan subido todos los docs; el resto se sube durante la aprobación (control en front).

## 7. Config/entorno
- No aplica.

## 8. Servicios/procesos
- Reiniciar API para cargar código: `sudo systemctl restart sinagersat-api.service` (servicio `sinagersat-api`, uvicorn, 3 workers). Estado esperado: `active`.

## 9. Replicación en gemelo
0. Respaldo previo: `bash despliegue/scripts/generar_dump.sh` (o `pg_dump -Fc`).
1. `git pull` de la rama con estos 2 archivos.
2. (sin migraciones / sin pip extra).
3. `sudo systemctl restart sinagersat-api.service`.
4. Verificar endpoint en OpenAPI y smoke (abajo).

## 10. Verificación
- `python3 -m py_compile api/rida/solicitudes/service.py api/rida/solicitudes/router.py api/umee/service.py api/motor_aprobacion/service.py` → OK.
- `sudo systemctl restart sinagersat-api.service` → `active`.
- OpenAPI: `POST /api/v2/rida/solicitudes/{id_solicitud}/enviar` presente (200 al consultar `/openapi.json`).
- Smoke funcional esperado: crear solicitud → (docs opcionales) → POST enviar ⇒ 200, `enviado:true`, etapa `EN_APROBACION`, filas `rida.workflow_aprobacion` pendientes; repetir enviar ⇒ 200 `enviado:false` idempotente. (Ya no debe devolver 409 por checklist faltante).
- **Operación de datos de prueba (servidor origen, 2026-12-05):** se vaciaron procesos/docs de eventos RIDA 15 y 16 (NO 17) conservando empadronamiento: borradas solicitudes (1), solicitud_documento, workflow_aprobacion, bitacora, documentos repositorio de evento (4, archivos físicos eliminados de `uploads/rida/...`) y tablas hijas de entrega/cálculo relacionadas. Resultado: eventos 15/16 quedan con 0 solicitudes, 0 docs, familias 8/5 y necesidades 21/0 intactas. (Acción de datos, no esquema; no replicar en gemelo salvo que se pida limpieza equivalente.)

## 11. Notas / rollback
- `iniciar_motor` (motor_aprobacion) borra y recrea `workflow_aprobacion` y exige `ENVIADA`; por eso `enviar_solicitud` es idempotente y NO lo llama si ya avanzó.
- Control de completitud documental delegado al frontend (por pedido); backend no bloquea por checklist al enviar ni en gate de nivel 1.
- Rollback: revertir los 2 archivos y reiniciar API.
- Pendiente: adaptar frontend de los 3 modales al nuevo orden (crear→subir→enviar→navegar) y dejar de iniciar desde bandeja.


## Dump de datos (catálogos)
- `cambios_replicacion/datos/catalogos_rida_kit_requisito_20261208.sql` (data-only, column-inserts): respaldo de `rida.cat_kit`, `rida.cat_kit_detalle`, `rida.cat_requisito` (incluye Formulario RIDA tipo 74, modalidades 1-4) + reset de secuencias. Solo catálogos; tablas transaccionales NO. Fuente de verdad = migración v2.83.0.
