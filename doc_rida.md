# RIDA — Documentación consolidada (un solo documento)

> **Alcance:** RIDA integral (empadronamiento, eventos, necesidades, solicitudes/workflow, ayuda humanitaria, respuesta rápida UMEE, rehabilitación e insumos, almacenes, reportes OND).  
> **Excluido explícitamente:** Rehabilitación-Reconstrucción (modalidad 4 / `REHABILITACION_RECONSTRUCCION`).  
> **Fuente:** código `api/`, migraciones `database/migrations`, documentación dispersa del repo.  
> **Ruta:** `/home/prosuco/SINAGERSAT/BaseData/doc_rida.md`

---

## 1. Qué es RIDA

RIDA (Registro de Información de Daños y Afectaciones) es el módulo downstream del **EDAN**: solo nace de un EDAN aprobado (estado 3/5). Cubre el ciclo completo desde el evento adverso hasta la entrega/descargo: empadronamiento de familias, necesidades, solicitudes de atención, aprobaciones, ayuda humanitaria, respuesta rápida UMEE, rehabilitación con insumos, logística de almacenes y reportes.

- Stack: clientes (web institucional, app Flutter, Swagger) → **FastAPI** (`api/main.py`) con Bearer JWT → **PostgreSQL 16 + PostGIS**.
- API: `/api/v1` (legacy) y `/api/v2` (recomendada). Todos los routers RIDA van bajo `/api/v2`.
- Esquemas BD relevantes: `shared`, `usuarios`, `edan`, `rida`, `repositorio`, `sinb`, `ond`.
- Un único esquema `rida` (no los 12 propuestos originalmente): ~35+ tablas.

---

## 2. Arquitectura y módulos

Módulos registrados en `api/main.py` (V2_ROUTERS) relacionados con RIDA:

| Router key | Prefijo montado | Archivo | Rol |
|---|---|---|---|
| `rida_empadronamiento` | `/api/v2/rida/empadronamiento` | `api/rida/router.py` | Empadronamiento (formularios, familias, integrantes, ubicaciones, sync, búsqueda) |
| `rida_eventos` | `/api/v2/rida` | `api/rida/router_eventos.py` | Eventos RIDA padre (habilitar/cerrar/atender/deshabilitar) |
| `rida_necesidades` | `/api/v2/rida/necesidades` | `api/rida/necesidades/router.py` | Necesidades y catálogos |
| `rida_solicitudes` | `/api/v2/rida/solicitudes` | `api/rida/solicitudes/router.py` | Solicitudes + motor de aprobación genérico |
| `ayuda_humanitaria` | `/api/v2/ayuda-humanitaria` | `api/ayuda_humanitaria/router.py` | Work Queue VIDECI (pasos 4–9), motores de cálculo |
| `umee` | `/api/v2/rida/umee` | `api/umee/router.py` | Respuesta rápida UMEE |
| `almacenes` | `/api/v2/almacenes` | `api/almacenes/router.py` | Almacenes, stock, NEA/PECOSA, entregas y sync offline (registrado en `main.py`) |
| `ond` | `/api/v2/ond` | `api/ond/router.py` | Observatorio / reportes (lectura) |
| `repositorio` | `/api/v2/repositorio` | `api/repositorio/router.py` | Documentos PDF (incl. RIDA) |

Auth: `module_permiso("RIDA")` (JWT). Roles de escritura RIDA: `1,2,6,7` (admin 1/2 bypass). Gestión de eventos: `1,2,5,6,9`. Configuración de cadenas de aprobación: `1,2`.

---

## 3. Base de datos — esquema `rida`

### 3.1 Tablas base (v2.17.0, 27 iniciales; hoy ~35+)

**Catálogos (18):** `cat_modalidad`, `cat_categoria_ayuda`, `cat_articulo`, `cat_unidad_medida`, `cat_condicion_hogar`, `cat_parentesco`, `cat_tipo_discapacidad`, `cat_enfermedad_cronica`, `cat_sector`, `cat_almacen`, `cat_unidad_militar`, `cat_requisito`, `cat_estado_formulario`, `cat_estado_evento`, `cat_etapa_solicitud`, `cat_tipo_albergue`, `cat_tipo_rehabilitacion`, `cat_insumo_rehabilitacion` (+ `cat_estado_rida` en ayuda humanitaria).

**Empadronamiento (4):** `formulario_rida`, `familia`, `integrante`, `ubicacion_familia` (nombre real en BD; en código a veces `ubicacion`).

**Eventos (1):** `evento_rida` (padre, 1:1 con `edan.edan`).

**Necesidades (1 + motor):** `necesidad`, `regla_necesidad`.

**Solicitudes/workflow (5):** `solicitud`, `solicitud_documento`, `bitacora`, `aprobacion_cadena`, `aprobaciones_solicitud`.

**Ayuda humanitaria (8):** `cat_estado_rida`, `aprobacion_cadena_ayuda`, `aprobaciones_ayuda_humanitaria`, `solicitud_evaluacion`, `regla_calculo_kit`, `detalle_parametro_kit`, `regla_calculo_version`, `ejecucion_calculo`, `ejecucion_calculo_detalle`, `solicitud_articulo`. (`cat_regla_calculo` eliminado.)

**Logística/ejecución (9):** `comando_incidente`, `requerimiento_umee`, `proveedor`, `proforma`, `contratacion`, `proyecto`, `entrega`, `entrega_detalle`, `entrega_beneficiario`.

**Almacenes (rida):** `almacen`, `almacen_entrada`, `almacen_entrada_detalle`, `almacen_movimiento` (kardex inmutable), `almacen_stock` (+trigger), `almacen_solicitud`, `almacen_solicitud_detalle`, `almacen_entrega_evidencia_offline`.

### 3.2 Relaciones clave

- `formulario_rida.id_edan_localidad → edan.edan_localidades` (UNIQUE cuando no null).
- `evento_rida.id_edan → edan.edan` (UNIQUE).
- `solicitud.id_formulario → formulario_rida`; `solicitud.id_modalidad → cat_modalidad`.
- `solicitud.id_evento_rida` vincula al evento RIDA (usado por OND y UMEE).
- `repositorio.documentos.id_solicitud_rida → rida.solicitud` (adaptador para PDF RIDA).

### 3.3 Offline

- `id_familia_off`, `id_integrante_off`, `id_ubicacion_off`, `id_necesidad_off` (códigos legibles, compat).
- v2.68.0: UUIDs inmutables `uuid_familia`, `uuid_integrante`, `uuid_ubicacion`, `uuid_necesidad` (UNIQUE, NOT NULL) como llave de idempotencia para sync. Formulario no tiene UUID (anclado a `id_edan_localidad`).
- Dedup de personas: índice único sobre documento+nombre+apellido+fecha nacimiento.

### 3.4 Migraciones RIDA (orden relevante)

| Migración | Aporte |
|---|---|
| v2.17.0 | Esquema `rida` inicial (27 tablas, catálogos, semillas, permisos) |
| v2.18.0 | Estructura formulario RIDA |
| v2.22.0 | Documentos RIDA (`solicitud_documento`) |
| v2.23.0 | Necesidad-artículo (cantidad opcional) |
| v2.24.0 | Evento RIDA padre/hijo (cat_estado_evento, 1:1 con EDAN) |
| v2.36.0 | Máquina de aprobaciones de solicitudes (`aprobacion_cadena`, `aprobaciones_solicitud`) |
| v2.40.0 | Semántica habilitar/deshabilitar/cerrar del evento RIDA |
| v2.41.0 | Solicitud-evento |
| v2.46.0 | Código propio del evento RIDA (suffix `-R`) |
| v2.47.0 | Necesidad sin formulario |
| v2.48.0 | Documentos por evento |
| v2.55.0 | Ayuda humanitaria (work queue VIDECI, pasos 4–9, motores) |
| v2.61.0 | Motor de necesidades (`regla_necesidad`, fuente manual/motor) |
| v2.62.0 / .1 / .2 / .3 | Almacenes (almacen, NEA, kardex, stock, PECOSA, beneficiarios, estados) |
| v2.68.0 | UUID offline para empadronamiento |
| v2.69.0 | Aprobaciones VIDECI (EDAN) |
| v2.91.0 | Catálogo de tipo de documento de identidad (`cat_tipo_documento_identidad`) + FK/sync en integrante |

---

## 4. Flujos de negocio

### 4.1 Evento → Formulario → Empadronamiento

1. EDAN aprobado (estado 3/5) → candidato en `GET /edan-aprobados`.
2. `POST /evento/{id_edan}/habilitar` crea `evento_rida` (código = `codigo_edan + '-R'`) + un `formulario_rida` (PENDIENTE) por localidad del EDAN.
3. Estados del evento: `HABILITADO` → `EN PROCESO` (auto al primer registro) → `ATENDIDO` → `CERRADO`. También `DESHABILITAR` (borrado físico si no hay familias/necesidades/solicitudes y no está cerrado).
4. Formulario 1:N familia 1:N integrante; ubicaciones por familia.

### 4.2 Solicitud → Aprobación (motor genérico)

- `solicitud` = expediente central (formulario + modalidad + etapa + geo).
- 4 modalidades: `AYUDA_HUMANITARIA`, `RESPUESTA_RAPIDA_UMEE`, `REHABILITACION_INSUMOS`, `REHABILITACION_RECONSTRUCCION` (excluida del foco).
- Cadena canónica (default): `validacion → viceministro → dgea → revision_articulos → suministro → despacho → entrega` (configurable por modalidad en `aprobacion_cadena`; AH usa cadena propia).
- Rehabilitación e insumos (v2.76.0): usa motor `REHABILITACION_INSUMOS` con cadena `validacion → viceministro → dgpr → revision → suministro → despacho → entrega → descargo`; el nivel `dgpr` corresponde al rol 19 `DGPR` (RIDA:CREATE/READ/UPDATE).
- Etapas: `ENVIADA → EN_APROBACION → APROBADA → AUTORIZADA → DESPACHADA → ENTREGADA → CERRADA` (y `RECHAZADA`).
- Acople motor↔etapa: `validacion` → ENVIADA→EN_APROBACION; `revision_articulos` → APROBADA; `suministro` → AUTORIZADA; `despacho` → DESPACHADA; `entrega` → ENTREGADA→CERRADA.
- Devolución: nivel anterior `observado`, actual `espera_correccion`, reversa de etapa. Motivo ≥10 chars.

### 4.3 Ayuda humanitaria (Work Queue VIDECI, pasos 4–9)

Flujo:
```
POST /rida/solicitudes  → ENVIADA
POST /ayuda-humanitaria/expedientes/{id}/iniciar  (ENVIADA → EN_APROBACION, 7 filas de aprobación)
POST /evaluacion            (paso 4)
POST /motor-calculo[/preview]  (paso 5, kits)
PUT  /aprobacion/{nivel}    (secuencial; devolución observado/espera_correccion)
POST /orden-despacho        (paso 7: crea rida.entrega + aprueba almacen)
POST /preparar → /despachar (estado_despacho + aprueba despacho)
POST /acta-recepcion        (paso 8)
POST /cerrar                (paso 9 → CERRADA)
POST /rechazar              (terminal → RECHAZADA)
```

- El expediente ES la `rida.solicitud`; el estado de pasos 4–9 se **deriva** (no se almacena); `solicitud.etapa` solo cambia en 3 anclas (EN_APROBACION / RECHAZADA / CERRADA).
- Motor de cálculo por KITS: fórmulas como datos (`regla_calculo_kit` + `detalle_parametro_kit`), CRUD vía API, vista previa sin persistir, suma por artículo, versionado inmutable (v2.58.0) e historial de ejecuciones.
- Motor de necesidades (v2.61.0): reglas en `regla_necesidad` (condiciones JSONB), cálculo por familia con techo, persiste en `rida.necesidad` (`fuente='motor'`), reemplaza las manuales de las categorías que cubre.

### 4.4 Almacenes (NEA / PECOSA / kardex)

- PECOSA nace `GENERADA`/`AUTORIZADA` y **no descuenta stock**.
- `POST /almacenes/salidas/{id_entrega}/despachar` valida stock, crea movimientos
  `SALIDA`, actualiza stock y marca `DESPACHADA`.
- `crear_pecosa` con `despachar:true` hace ambos pasos en una sola llamada.
- Entrega a beneficiario posterior **sin nuevos movimientos**; exige PECOSA
  `DESPACHADA`.
- Kardex inmutable como fuente de verdad; stock = proyección vía trigger.
- NEA (entrada) → movimientos ENTRADA (+) → stock.
- Conteo físico → ajustes AJUSTE (+/-) trazables.
- Cruce con RIDA: `GET /cobertura/necesidades-rida` (necesidad + familia + stock).

### 4.5 Respuesta rápida UMEE

- Modalidad 2 (`RESPUESTA_RAPIDA_UMEE`) es un expediente operativo sobre
  `rida.solicitud` y `rida.entrega`.
- Cubre: datos base, checklist documental, comandos de incidente, requerimientos
  UMEE, disponibilidad de stock, solicitudes de salida, entregas y distribución.
- `POST /rida/umee/expedientes/{id}/enviar` valida checklist de instancia 1, pasa
  `BORRADOR/ENVIADA → EN_APROBACION` e inicia el motor `RESPUESTA_INMEDIATA`.
- Reusa almacenes: PECOSA tipo `EQUIPAMIENTO_UMEE`, despacho con stock real.

### 4.6 Rehabilitación e insumos (modalidad 3)

- `REHABILITACION_INSUMOS`: entrega de insumos de rehabilitación a municipios,
  comunidades o servicios esenciales; la maquinaria se registra de forma simple.
- Catálogos: `cat_tipo_rehabilitacion`, `cat_insumo_rehabilitacion` con
  `id_articulo` opcional y `es_stock`.
- API operativa nueva:
  - `GET /rida/rehabilitacion-insumos/expedientes/{id}/operacion`
  - `POST /rida/rehabilitacion-insumos/expedientes/{id}/pecosa`
  - `POST /rida/rehabilitacion-insumos/expedientes/{id}/maquinaria`
  - `POST /rida/rehabilitacion-insumos/expedientes/{id}/entrega-municipio`
  - `POST /rida/rehabilitacion-insumos/expedientes/{id}/descargo`
- Reconstrucción (`REHABILITACION_RECONSTRUCCION`) queda **fuera del alcance
  operativo** y se marca inactiva en catálogo.

---

## 5. Endpoints (resumen)

### 5.1 Eventos RIDA (`/api/v2/rida`)

- `GET /evento/cat-estado-evento`
- `GET /eventos`, `GET /edan-aprobados`
- `GET /evento/{id_evento_rida}`, `/localidades`
- `GET /evento/{identificador}/reporte`, `/integrantes`
- `POST /evento/{id_edan}/habilitar`
- `POST /evento/{id_evento_rida}/atender`, `/cerrar`, `/deshabilitar`

### 5.2 Empadronamiento (`/api/v2/rida/empadronamiento`)

Catálogos: `GET /cat-tipo-albergue`, `/cat-estado-formulario`, `/cat-parentesco`, `/cat-tipo-discapacidad`, `/cat-tipo-documento-identidad`.

Formularios: `GET /formularios`, `/mis`, `/{id}`; `POST`, `PUT`, `DELETE`.  
Familias: `GET /formularios/{id}/familias`, `/familias/{id}`; `POST /formularios/{id}/familias`, `PUT/DELETE /familias/{id}`.  
Integrantes: `GET /familias/{id}/integrantes`, `/integrantes/{id}`; `POST/PUT/DELETE`.  
Ubicaciones: `GET /familias/{id}/ubicaciones`, `/ubicaciones/{id}`; `POST/PUT/DELETE`.  
Sync/búsqueda: `POST /sync`; `GET /personas/buscar`.

### 5.3 Necesidades (`/api/v2/rida/necesidades`)

Catálogos CRUD: `/cat-categorias`, `/cat-unidades-medida`, `/cat-articulos`, `/cat-tipos-rehabilitacion`, `/cat-insumos-rehabilitacion`.

Necesidades: `GET /formularios/{id}/necesidades`, `/familias/{id}/necesidades`, `/necesidades/{id}`; `POST` (formulario/familia), `PUT/DELETE /necesidades/{id}`; `POST /sync`.

### 5.4 Solicitudes (`/api/v2/rida/solicitudes`)

Catálogos: `GET /cat-modalidades`, `/cat-requisitos`, `/cat-etapas`, `/cat-cadena-aprobacion`; `PUT /cat-cadena-aprobacion/{id_modalidad}`.

Solicitudes: `POST ""`, `GET ""`, `GET/PUT/DELETE /{id}`; `GET /{id}/checklist`; documentos `POST/GET/DELETE`; `GET /{id}/bitacora`; aprobación `GET/PUT /{id}/aprobacion`, `/aprobacion/{nivel}`; `POST /{id}/rechazar`; shims `revisar/validar/observar/corregir`.

### 5.5 Ayuda humanitaria (`/api/v2/ayuda-humanitaria`)

Catálogos: `GET /estados`, `GET /aprobacion/cadena`; reglas de kit `GET/POST /reglas-calculo` (+ validar/simular/publicar/versiones); reglas de necesidad `GET/POST /reglas-necesidad`.

Cálculos: `POST/GET /calculos`, `GET /calculos/{id}`, `/detalle`.

Work queue: `GET /expedientes`; `POST /expedientes/{id}/iniciar`; `GET /expedientes/{id}`.  
Pasos: `/evaluacion`, `/motor-calculo[/preview]`, `/motor-necesidades[/preview]`, `/autorizar`, `/rechazar`, `/orden-despacho` (GET/POST), `/preparar`, `/despachar`, `/acta-recepcion`, `/cerrar`.  
Aprobación: `GET/PUT /expedientes/{id}/aprobacion`, `PUT /aprobacion/{nivel}`.  
Artículos: `PUT /expedientes/{id}/articulos/{id_articulo}`.

### 5.6 UMEE (`/api/v2/rida/umee`)

- `GET /cat-unidades-militares`
- Expedientes: `GET/POST /expedientes`, `GET /expedientes/{id}`, `/checklist`
- Documentos: `POST/GET /expedientes/{id}/documentos`, `GET/PUT .../{id_sd}`, descarga
- Comandos: `GET/POST /expedientes/{id}/comandos`, `GET/PUT .../{id_comando}`
- Requerimientos: `GET/POST /expedientes/{id}/requerimientos`, `GET/PUT .../{id_req}`
- Logística: `GET /expedientes/{id}/disponibilidad`; `GET/POST /expedientes/{id}/solicitudes-salida`; `GET .../{id_sol_salida}`
- Entregas: `GET/POST /expedientes/{id}/entregas`, `GET .../{id_entrega}`, `PUT .../{id_entrega}`, `PUT .../detalle/{id_detalle}`

### 5.7 Rehabilitación e insumos (`/api/v2/rida/rehabilitacion-insumos`)

- Motor: `POST .../expedientes/{id}/iniciar`, `GET .../aprobacion`,
  `PUT .../aprobacion/{nivel}`, `POST .../rechazar`.
- Operación:
  - `GET .../expedientes/{id}/operacion`
  - `POST .../expedientes/{id}/pecosa`
  - `POST .../expedientes/{id}/maquinaria`
  - `POST .../expedientes/{id}/entrega-municipio`
  - `POST .../expedientes/{id}/descargo`

### 5.8 Almacenes (`/api/v2/almacenes`)

- `GET/POST /almacenes`, `GET/PUT/DELETE /almacenes/{id}`
- Exit requests: `POST/GET /almacenes/{id}/solicitudes-salida`, `POST .../aprobar|rechazar`
- Cobertura: `GET /almacenes/cobertura/necesidades-rida`
- NEA: `POST /almacenes/{id}/entradas`, `GET /almacenes/entradas`, `GET /almacenes/entradas/{id}`.
- PECOSA: `POST /almacenes/{id}/salidas` con `tipo` opcional, `GET /almacenes/solicitudes/{id}/pecosas`, `GET /almacenes/salidas/{id}`, `POST /almacenes/salidas/{id}/despachar`, `GET .../{id_entrega}/pendiente-entregar`, `POST .../cerrar`.
- Actas operación: `POST /almacenes/salidas/{id_entrega}/acta-municipio`, `POST /almacenes/salidas/{id_entrega}/descargo`.
- Maquinaria rehab: `POST /almacenes/solicitudes/{id}/maquinaria`.
- Beneficiario: `POST /almacenes/salidas/{entrega}/entregar-beneficiario`, `GET /salidas/{entrega}/entregas-beneficiario`
- Evidencia: `POST /almacenes/entregas/{id_entrega_beneficiario}/evidencia`, `POST /almacenes/evidencias/offline`
- Sync offline: `GET /almacenes/entregas/sync/pull`, `POST /almacenes/entregas/sync/push`
- Stock/kardex: `GET /almacenes/{id}/stock`, `/kardex`

### 5.8 OND (`/api/v2/ond`) — solo lectura

- Afectación: `/afectacion/indicadores`, `/por-departamento`, `/por-municipio`, `/por-evento`
- Declaratorias: `/declaratorias`
- Atenciones: `/atenciones/resumen`, `/entregas`, `/solicitudes-pendientes`, `/trazabilidad`
- Consolidado: `/situacion-nacional`, `/proyeccion-riesgo`, `/auditoria/inconsistentes`, `/cortes`

---

## 6. Roles y permisos

- Rol 1/2 admin bypass total.
- Escritura RIDA: roles 1,2,6,7.
- Gestión de eventos: 1,2,5,6,9.
- Configuración de cadenas: 1,2.
- Ayuda humanitaria: niveles 3 y 9 (mismas funciones); admin bypass.
- Almacenes: por rol+geografía (1,2 nacional; 5,9 departamental; 6 municipal; 14 operador; 8 solo lectura). Nunca por `creado_por`.
- Geo scope: 6/7 propios; 8 municipal; 5/9 departamental; 1–4 nacional. Aplicado en service layer.

---

## 7. Offline y sincronización

Principios: trabajo sin red con IDs `*_off`; sync por lotes; fallos parciales reportados; LWW en conflictos; roles 6/7 sesiones largas.

Sync endpoints:
- Empadronamiento: `POST /rida/empadronamiento/sync`
- Necesidades: `POST /rida/necesidades/sync`
- EDAN localidades/EDAN: `POST /edan/localidades/sync`, `POST /edan/sync`
- Pull: `GET .../sync/pull?fecha_desde=...&limit≤1000`

Respuesta de lote: por item `aplicado`, mapeo off→server, `errores[]` `{tipo,id,detalle}`. Reintentar mismo UUID = idempotente. Resolución: formularios → familias → integrantes/ubicaciones. Conflictos: servidor más nuevo → `aplicado:false, conflicto:true, data:<versión servidor>`.

Modelo UUID web (v2.68.0): habilitación es online-only (formulario anclado a `id_edan_localidad` UNIQUE). Post-habilitación soporta offline. UUIDs inmutables como llave de idempotencia; `*_off` se conserva como código legible. Preferir `uuid_*` en clientes nuevos. Aún falta: pull incremental con watermark/ack, LWW por timestamp, tombstones propagables.

---

## 8. Integraciones cross-módulo

- **EDAN**: gate de aprobación (estado 3/5); `edan.edan_localidades` genera formularios; geo scope compartido.
- **Repositorio**: PDFs vinculados a `rida.solicitud` vía `id_solicitud_rida`; upload helpers.
- **Almacenes**: consume `rida.solicitud`, `rida.entrega`, `rida.entrega_detalle`, `rida.entrega_beneficiario`, `rida.necesidad`, `rida.familia`, `rida.formulario_rida`; stock en `rida.almacen_stock` con trigger.
- **UMEE**: modalidad 2 reusa RIDA solicitudes y almacenes.
- **OND**: lee entregas/solicitudes/eventos para reportes; no lee stock.
- **Usuarios/Shared**: `usuarios.usuario`, `usuarios.rol`, `shared.departamento/provincia/municipio`.
- **Firma digital / AGETIC**: proxy para PDFs firmados (repositorio).

---

## 9. Gaps y pendientes (priorizados, excluye reconstrucción)

1. **Almacenes**: módulo registrado y operativo para NEA/PECOSA, stock, kardex,
   entregas por familia, evidencia offline v2.77.0, PECOSA list/get, NEA
   list/get y despacho con descuento de stock v2.79.0. Faltan conteos físicos.
2. **API logística**: UMEE tiene puente workflow v2.79.0 y PECOSA
   `EQUIPAMIENTO_UMEE`; rehabilitación tiene API operativa con maquinaria simple.
   Reconstrucción queda fuera de alcance.
3. **Workflow configurable**: motor híbrido v2.70.0 con `rida.workflow_nivel`;
   rehabilitación usa rol 19 `DGPR` (v2.76.0); gates críticos ya se validan
   parcialmente en `motor_aprobacion.service._validar_gate` (admin bypass).
4. **Stock/OND**: OND tiene KPI, stock, cobertura, trazabilidad, beneficiarios,
   evidencias, offline-sync, rehabilitación, operación y maquinaria (v2.77-v2.79).
   Falta exportación tabular.
5. **Desfase de fechas/pesos**: `entrega_detalle` puede traer cantidad, pero
   peso/valor no siempre se captura; el KPI suma 0 si no se alimentó.
6. **Ayuda humanitaria**: motor secuencial activo; `/orden-despacho` es idempotente
   y usa almacenes; cierre bloquea si no hay al menos una entrega por familia con
   foto geolocalizada; acta/firmas opcionales.
7. **UMEE**: workflow motorizado y puente `enviar`; cierre puede validar
   despacho; evidencia offline por familia aún no está integrada en UMEE.
8. **Offline**: entregas por familia (`local_uuid`) y evidencias
  (`local_uuid_evidencia`) sí se sincronizan. Persisten gaps: sync comitea por
  ítem, sin rollback de lote y sin pull incremental/LWW/tombstones completos.
9. **Catálogos RIDA**: inconsistencias (categoría sin auto-código; delete sin guard FK; shapes no estándar en rehab; count frágil; `validar_geografia_jerarquica` asume longitudes fijas).
10. **Reportes**: OND RIDA es solo JSON; falta exportación xlsx/pdf y cron.
11. **Monitoreo/analítica/interoperabilidad**: no implementado (sin tablas de indicadores de proyecto ni vistas materializadas; solo `sinb.vw_alertas_ndvi`).
12. **Índices offline faltantes**: `id_familia_off`, `id_integrante_off`, `id_ubicacion_off` sin índice.
13. **Catálogo residual**: `cat_estado_evento` contiene registro `HABILITAR` (depurar). Esquema `rea` (4 tablas) sin router.
14. **Frontend** fuera del repo; propuesta no implementada.

---

## 10. Índice de fuentes

Documentación dispersa consolidada:
- `Arquitectura_RIDA.md`
- `Documentacion-Base-Datos-RIDA.md`
- `APROBACIONES_RIDA.md`
- `Empadronamiento.md`
- `RehabilitacionReconstruccion.md` (excluido del foco, solo referencia)
- `ARQUITECTURA_AYUDA_HUMANITARIA.md`
- `AYUDA_HUMANITARIA_BACKEND.md`
- `ARQUITECTURA_ALMACENES.md`
- `DOCUMENTACION_ALMACENES.md`
- `SEGUIMIENTO_ALMACENES_RIDA.md`
- `PREGUNTAS_ALINEACION_ALMACENES.md`, `RESPUESTAS_ALMACEN.md`
- `PROPUESTA_MOTOR_CALCULO_NECESIDADES.md`
- `docs/manual/02-empadronamiento.md` … `05-solicitudes-workflow.md`
- `docs/rida_empadronamiento_offline_uuid_web.md`
- `cambios_replicacion/RIDA_*`

Migraciones: `database/migrations/v2.17.0` … `v2.69.0` (ver sección 3.4).  
Código: `api/rida`, `api/ayuda_humanitaria`, `api/umee`, `api/almacenes`, `api/ond`, `api/repositorio`, `api/edan` (integración).

---

## 11. Nota de uso

Este documento es la **única fuente consolidada** de RIDA. Para cambios nuevos, mantener sincronizado con código/migraciones y, si aplica, documentar en `cambios_replicacion/` (handoff al servidor gemelo). Reconstrucción queda fuera de alcance por decisión del usuario.

## Bandeja de procesos y seguimiento (v2.72.0)

- Bandeja unificada: `GET /api/v2/rida/procesos`
- Mis pendientes por rol: `GET /api/v2/rida/procesos/mis-pendientes`
- Detalle: `GET /api/v2/rida/procesos/{id_solicitud}`
- Seguimiento DHL/FedEx: `GET /api/v2/rida/procesos/{id_solicitud}/seguimiento`
- Bitácora enriquecida con `motor`, `nivel`, `tipo_evento`, `metadata`, actor y rol.
- Documentos y acciones operativas de ayuda registran eventos en la bitácora.

## Cambios aplicados en working tree (v2.73)

- Almacenes registrado en `api/main.py`.
- Kardex corregido: `ENTRAGEN` → `ENTRADA`.
- Rol 14 habilitado en `almacen` y `despacho` de ayuda humanitaria.
- Despacho acumula `cantidad_atendida_acumulada` por artículo.
- `cat_estado_evento.HABILITAR` desactivado.
- Shims de compatibilidad `api/common` y `api/core` agregados.
- Handoff: `cambios_replicacion/RIDA_almacenes_operacion_catalogo_v273.md`.

Quedan pendientes: exportaciones xlsx/PDF/cron, monitoreo/analítica, sync offline avanzado con watermark/ack/tombstones, control de maquinaria detallado (partes diarios, combustible, horómetro), reconstrucción (fuera de alcance). No se tocó empadronamiento ni registro de necesidades.

## OND reportes sobre RIDA (v2.77/v2.78/v2.79)

Endpoints `/api/v2/ond/rida/*`:
- `kpi`
- `solicitudes`
- `procesos`
- `stock`
- `cobertura`
- `trazabilidad`
- `beneficiarios`
- `evidencias`
- `offline-sync`
- `rehabilitacion`
- `operacion`
- `maquinaria`
- `apoyos?agrupar_por=familia|persona|comunidad|municipio|departamento`

Formato OND: filtros comunes, `incluir_historico`, paginación, `SuccessResponse`. Solo lectura. Por defecto solo EDAN aprobados (`id_estado IN (3,5)`); `incluir_historico=true` muestra pendientes/observados/sin EDAN. KPI/cobertura/trazabilidad/solicitudes filtran por fecha del evento; apoyos por fecha de entrega; `operacion` resume PECOSAs, maquinaria, actas y evidencia por municipio/motor.

## Donantes y apoyo externo (v2.73)

- Catálogo: `GET/POST/PUT/DELETE /api/v2/rida/donantes`
- Ayuda directa: `GET/POST/PUT/DELETE /api/v2/rida/apoyos-externos`
- Reportes OND: `GET /api/v2/ond/rida/donantes`, `GET /api/v2/ond/rida/apoyos-externos`
- Ayuda física a almacén: NEA tipo `DONACION` en `/api/v2/almacenes/{id}/entradas`
- Ayuda directa no altera stock; puede vincularse a `id_almacen_entrada` si luego se recibe físicamente.
