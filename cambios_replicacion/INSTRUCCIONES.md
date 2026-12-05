# Paquete de replicación (handoff) — toda la BD y todas las APIs

> **Propósito.** Carpeta general para documentar y replicar **cualquier cambio** del
> proyecto en otro servidor (servidor limpio/clon). Aplica a **toda la base de datos**
> (todos los esquemas: `shared`, `edan`, `rida`, `sinb`, `rea`, `usuarios`, `repositorio`,
> etc.) y a **todas las APIs/módulos** (no solo EDAN ni hogares/censo).
>
> **Cómo usar esta carpeta (convención):** por cada cambio replicable crear/actualizar
> un `.md` con objetivo, decisiones, archivos (nuevos/modificados), migración
> (`database/migrations/` + **espejo** `despliegue/migraciones/`), BD (esquema/tablas/
> columnas), APIs y esquemas (escritura/lectura), pasos de replicación y verificación
> (SQL/curl). Registrar/actualizar su entrada en el **Índice** de abajo. (Ver skill
> `.opencode/skills/documentar-cambios-replicacion/SKILL.md`.)
>
> **Nota:** la carpeta se llamó antes `cambios_hogares_censo2024/` (renombrada a
> `cambios_replicacion/` para reflejar alcance general). El contenido histórico de
> hogares/censo se conserva en §A.

---

## Índice de cambios documentados

| # | Esquema(s) / módulo | Cambio | Documento | Migración | Estado / rama |
|---|---|---|---|---|---|
| A | `shared` / Censo 2024 (hogares) | Hogares oficiales INE (`hogares`, `personas_por_hogar`, `hogares_ine`, `/censo/manzanos/por-nombre`) + análisis NULLs + verificación | §A abajo · [ANALISIS_NULLS.md](ANALISIS_NULLS.md) · [INFORME_CASOS_EXTREMOS_PPH.md](INFORME_CASOS_EXTREMOS_PPH.md) | `v2.17.0_shared_censo2024_hogares.sql` (+ espejo despliegue) | docs+datos base `8a30496` (rama `feature/censo2024-hogares`); artefactos v2.17+script en `56e6ed4`; cambios API/shared originales listados en §A.3.2 |
| B | `edan` / EDAN localidades | `observacion_estado` (motivo de rechazo, 422 al rechazar, conserva anterior, expuesto en lecturas/3 PUT estado + 2 PUT genéricos) | [EDAN_observacion_estado.md](EDAN_observacion_estado.md) | `v2.64.0_edan_localidades_observacion_estado.sql` (+ espejo) | código+migración+doc `8f992f7` (`feature/edan-observacion-estado`, pushed) |
| C | `shared` / Censo 2024 (`por-nombre`) | Cap `personas_por_hogar` > 20 en `GET /censo/manzanos/por-nombre` → promedio oficial del municipio; acceso directo por unidad mantiene valor real (106 casos) | [INFORME_CASOS_EXTREMOS_PPH.md](INFORME_CASOS_EXTREMOS_PPH.md) | — (sin migración) | `e928ff9` + alineación `56e6ed4` (`feature/censo2024-pph-extremos`, pushed) |
| D | `rida` / solicitudes | Shim compat v2.60.0: `POST /revisar|validar|observar|corregir` traducen al motor de 7 niveles/AH (sin reabrir etapas retiradas; `observar` motivo≥10→422, `corregir`→409) | [RIDA_shim_compat_solicitudes_v260.md](RIDA_shim_compat_solicitudes_v260.md) | — (sin migración; usa motor existente) | `c9974fb` (rama `migraciones`, **pusheado**) |
| E | `rida` / ayuda humanitaria (necesidades) | Motor de necesidades v2.61.0 (`regla_necesidad`, `necesidad.fuente/id_regla_necesidad`, endpoints reglas/motor) — alineación documental | [RIDA_motor_necesidades_v261.md](RIDA_motor_necesidades_v261.md) · `PROPUESTA_MOTOR_CALCULO_NECESIDADES.md` (raíz) | **Ya existe**: `v2.61.0_motor_necesidades.sql` + espejo `despliegue/migraciones/` (idempotente; si aplicada se ignora) | rama `migraciones` (doc alineada; API/motor ya en repo) |
| F | `shared` / censo (docs/deps) | Alineación indicadores `por-nombre`/hogares, README script hogares y dependencia `pyarrow>=15` | [SHARED_censo_docs_dependencias.md](SHARED_censo_docs_dependencias.md) | — (v2.17.0 ya existe) | rama `migraciones` |
| G | `repositorio` / documentos | 3ª subida **DOC_PRECEDENTE** (respaldo municipal, `POST /repositorio/documentos`, mismos campos, origen por ruta, `observaciones` libre) + consulta general vista nacional EDAN/RIDA/DOC_PRECEDENTE con filtros geográficos y paginación; editar/eliminar DOC_PRECEDENTE solo dueño y ≤72h (403), no aplica a EDAN/RIDA | [REPOSITORIO_doc_precedente_v265.md](REPOSITORIO_doc_precedente_v265.md) · [mi_repositorio.md](../mi_repositorio.md) (guía de uso) | `v2.65.0_repositorio_origen_doc_precedente.sql` (+ espejo) **aplicada en dev 2026-11-17** | `c1bfbd7` + `438c019` (rama `migraciones`, pushed); **ojo:** el guard dueño/72h quedó fuera de `438c019` (script de edición falló) → se corrigió y verificó en el commit siguiente de esta rama (15 casos en §7.1) |
| H | `motor_ia` / servicio `services.motoria_embeddings` | Worker de embeddings (:8001, **1 worker**) con **cache persistente** `EMBEDDINGS_LOCAL_CACHE_DIR` + precarga del modelo ONNX en la instalación + reintento de descarga si `HF_HUB_OFFLINE=1`; reactiva RAG/búsqueda (el servicio estaba caído por modelo en `/tmp`). Decisión operativa: 1 worker para evitar consumo de memoria; cache en `~/.cache/motoria-embeddings` | [MOTORIA_embeddings_worker.md](MOTORIA_embeddings_worker.md) | — (sin migración) | rama `migraciones` (código + `despliegue/scripts/05_instalar_servicios.sh`); unidad systemd y cache fuera del repo (documentadas). **Pendiente:** proveedor LLM externo en `motor_ia.proveedores_llm` (vacío → `/motor-ia/chat` responde 400/“No hay proveedores externos”) |
| I | `publico` / api `api/publico` | **Grupo de APIs PÚBLICAS de métricas** (solo `/api/v2/publico`, 19 GET sin auth ni filtros): KPIs globales; EDAN por ambito `consolidado|local` con series anuales/mensuales **desde el inicio rellenas en 0**, tipos mas recurrentes, estados, ranking por departamento, sectores (`imp_*`); repositorio por ano/origen/tipo (nunca rutas de archivo); **usuarios solo conteos** (rol/cargo/geografia/totales, sin datos personales); censo 2024 nacional/dpto/prov/municipio con `personas_por_hogar` integer (semantica oficial `hogares_ine`); MotorIA; geo. Todo respaldado en 22 vistas del esquema SQL nuevo `publico` | [PUBLICO_metricas_v266.md](PUBLICO_metricas_v266.md) · [mi_metricas_publicas.md](../mi_metricas_publicas.md) (guia front) | `v2.66.0_publico_metricas.sql` (+ espejo; `DROP VIEW IF EXISTS`+`CREATE VIEW`, aplicada 3x idempotente en dev) | rama `migraciones` (commits de este paquete); dump gemelo regenerado `despliegue/dump/db_sinagersat_20261117_024316.sql` (incluye esquema publico). Verificado 19/19=200, protegidos siguen 401, v1 no expone publico |
| J | `repositorio` (+`publico`) / documentos | `codigo_documento` varchar(64) **no único** = clave de rastreo/expediente de DOC_PRECEDENTE (equivalente a id_edan/id_evento_rida): la 3ª subida lo acepta (normaliza a MAYÚSCULAS) o lo **autogenera** `RES-{codigo_ine}-{YYYY}-{seq}` (secuencia nueva); filtro en `GET /documentos`+`/filtrar`, ruta nueva `GET /documentos/codigo/{código}`, PUT lo reasigna (guard dueño/72h intacto); métrica pública `expedientes` en `v_repo_resumen`. **EDAN/RIDA sin cambios** (código NULL); APIs nuevas **no públicas** | [REPOSITORIO_codigo_documento_v267.md](REPOSITORIO_codigo_documento_v267.md) · [mi_repositorio.md](../mi_repositorio.md) | `v2.67.0_repositorio_codigo_documento.sql` (+ espejo; aplicada 2x idempotente) | rama `migraciones`; verificado end-to-end con agrupación real y limpieza total |
| K | `repositorio` / api | El **mismo** `GET /api/v2/repositorio/documentos` ahora agupa **por defecto** (`modo=agrupado`): un grupo por expediente con `total_documentos` — RIDA por `id_evento_rida` (se mantiene RIDA aunque herede `id_edan`), EDAN por `id_edan`, DOC_PRECEDENTE por `codigo_documento`; `total`=nº de grupos; ; cada grupo incluye `documentos_compartidos`+`comparte_con` (copias idénticas cross-grupo por `hash_sha256` exacto, sin APIs nuevas, siempre activo); **`clave` = código real del grupo (codigo_edan / evento.codigo / codigo_documento; sin ED-/EV-; `etiqueta` eliminada por duplicada)**, filtro `codigo_grupo` y `GET /documentos/codigo/{código:path}` para cualquier tipo; **nueva `GET /documentos/todo`**: las 3 secciones (EDAN/RIDA/DOC_PRECEDENTE) con grupos y documentos anidados, obedeciendo todos los filtros + `limite_documentos` regla **id_edan gana**: el filtro `id_edan` (plano y agrupado, y /filtrar) solo empareja origen EDAN, los RIDA heredados quedan fuera; `/edan/{id}/documentos` intacto; drill-down con `?modo=plano&id_...` o `?modo=plano&codigo_documento=`; `modo=plano` conserva la lista clásica; `/filtrar` y `/buscar` sin cambios | [REPOSITORIO_get_agrupado.md](REPOSITORIO_get_agrupado.md) · [mi_repositorio.md](../mi_repositorio.md) §2 | — (sin migración) | rama `migraciones`; probado con los 4 docs reales (2 EDAN + 2 RIDA) y 2 de ensayo agrupados y luego eliminados; API reiniciada, 4 workers OK |

| L | `rida` / empadronamiento (familia, integrante, ubicacion_familia, necesidad) | UUID offline independiente (`uuid_familia|uuid_integrante|uuid_ubicacion|uuid_necesidad`) para sync idempotente post-habilitacion (formulario anclado a `id_edan_localidad`, online); conserva `*_off` visible; upsert/vinculos por uuid en APIs/sync + guia web | [RIDA_uuid_offline_empadronamiento_v268.md](RIDA_uuid_offline_empadronamiento_v268.md) · [docs/rida_empadronamiento_offline_uuid_web.md](../docs/rida_empadronamiento_offline_uuid_web.md) | `v2.68.0_rida_uuid_offline_empadronamiento.sql` (+ espejo) | rama `migraciones` (base `7df17f0`); paquete en working tree (sin commit al redactar); migración aplicada en dev (uuid_* presentes), py_compile OK, espejo diff OK |
| M | `edan` / importación Excel | API `POST /api/v2/edan/importar-excel` (multipart, simular/importar) compatible con `BaseDatosEdanFuente.xlsx` (hoja `BD GENERAL`), homologación embebida, fallback geográfico por nombres, 1 padre + 1 hijo por fila; `num_localidades` informativo por comas de `LUGAR` en GET detallado; respuesta con `omitidas_detalle` | [EDAN_importacion_excel_api.md](EDAN_importacion_excel_api.md) | sin migración nueva (reutiliza `procedencia/origen_id/id_importacion`) | rama `migraciones` (working tree) |
| N | `edan` / motor de aprobaciones | Reorden cadena a `ugr → videci → alcalde → dgr`, renombre `videcid → videci`, aprobador informativo roles 1/2, CHECK/trigger actualizados | [EDAN_aprobaciones_videci_reorden_v269.md](EDAN_aprobaciones_videci_reorden_v269.md) | `v2.69.0_edan_aprobaciones_videci.sql` (+ espejo) | working tree (sin commit); migración aplicada en dev; API reiniciada 3 workers |
| O | `ond` (+`edan`,`rida`,`repositorio`,`shared`) / OND reportes | APIs GET `/api/v2/ond/*` (afectación, declaratorias, atenciones, situación nacional, proyección, auditoría, cortes) sobre EDAN (incl. excel_legacy), repositorio y RIDA; tabla `ond.corte_publicado` + vista `ond.v_declaratorias` | [OND_reportes_v270.md](OND_reportes_v270.md) | `v2.70.0_ond_reportes.sql` (+ espejo) | working tree (sin commit); migración aplicada en dev; APIs abiertas sin token; import OK |
| AC | `repositorio` + archivos | Limpieza total de documentos RIDA: borrados todos `origen='RIDA'`/vinculados a eventos RIDA y carpetas `uploads/rida`, `uploads/almacenes/entregas`; conservados documentos EDAN | [RIDA_limpieza_documentos_v282.md](RIDA_limpieza_documentos_v282.md) | sin migración schema | working tree (sin commit); verificado count=0 en BD y archivos; backup local en `/tmp/opencode/backup_rida_docs_20261129_004153`; dump final `db_sinagersat_20261129_004443.sql` |
| AD | `edan` / EDAN padre (v2) | Listado completo de EDANs en modo `detallado|compacto` con filtros (cantidad, skip, todos, fechas, geo, evento, `imp_*`, `tiene_agricultura/pecuario`) + alias `GET /api/v2/edan/detallado`; sin migración | [EDAN_listado_detallado_filtros.md](EDAN_listado_detallado_filtros.md) | — (sin migración) | working tree (sin commit); API reiniciada 3 workers; verificado `total=73`, filtros OK |
| AE | `repositorio`/`rida`/`almacenes` / uploads | Fix de permisos: chown de `uploads/rida|almacenes|repositorio/municipal` (root→prosuco) + hardening 403 en `save_upload_file`/`save_documento_pdf`/`_guardar_evidencia_file` + deploy pre-crea/chown subdirs | [UPLOADS_permisos_root.md](UPLOADS_permisos_root.md) | — (sin migración) | working tree (sin commit); `find uploads -user root`=0; API reiniciada 3 workers |
| AF | `ond` / reportes | Nuevos endpoints públicos `GET /api/v2/ond/edanes` (modo detallado|compacto) y `/edanes/detallado` que reutilizan el listado EDAN para drill-down; filtros OND + `incluir_historico`; sin migración | [OND_edanes_detallado.md](OND_edanes_detallado.md) | — (sin migración) | working tree (sin commit); verificado total=68 sin token; API reiniciada 3 workers |
| AG | `motor_ia` / auth | `GET/POST /llm/modo`, `GET /llm/uso/resumen` y CRUD/probar proveedores públicos (sin X-API-Key) por frontend; escrituras docs/tipos/grupos/verificacion pasan a **JWT admin/superadmin** | [MOTORIA_llm_y_proveedores_publicos.md](MOTORIA_llm_y_proveedores_publicos.md) | — (sin migración) | working tree (sin commit), rama `actualizaciones` (2026-12-03); py_compile OK |
| AH | `rida`/`almacenes`/`shared` / entradas+donaciones | Kardex 500 corregido (CAST bind SQLAlchemy + filtros validados), alcance escritura (rol 1 solo lectura, UGR municipio), delete almacén bloqueado con datos, reportes stock/movimientos/donaciones; NEA con `id_proveedor/id_evento_rida/id_solicitud`, maestro `rida.proveedor`, snapshot unidad/kg/m3 en detalle, DONACION exige donante+evento | [RIDA_almacenes_entradas_donaciones_trazabilidad_v281.md](RIDA_almacenes_entradas_donaciones_trazabilidad_v281.md) | `v2.81.0_almacen_entrada_trazabilidad_donaciones.sql` (+ espejo) | working tree (sin commit); py_compile OK; API reiniciada 3 workers; migración v2.81.0 aplicada en dev; hotfix P0 `e.motivo`+filtros+409/alcance y v2.82.0 TRANSFERENCIA aplicados; hotfix ev.fecha_evento->edan.edan en entradas/reportes donaciones (verificado UGRSCZ); DELETE almacén físico solo si vacío (409 si tiene datos); volumen opcional (m3) expuesto en stock/kardex/resumen/reportes |
| AI | `rida`/`api.ayuda_humanitaria` / ayuda humanitaria | Manual por rol alineado a Ley 602/DS 2342 y workflow BD real (7 niveles, gates, alcances); backend AH delega a `api.motor_aprobacion` (elimina referencia legada a `rida.aprobacion_cadena_ayuda`), sin cambio de contrato/API; prerequisito real ENVIADA+checklist+`/iniciar` | [RIDA_ayuda_humanitaria_manual_motor_ley602_20261205.md](RIDA_ayuda_humanitaria_manual_motor_ley602_20261205.md) | — (sin migración) | working tree (sin commit); py_compile OK; API reiniciada; `GET /api/v2/ayuda-humanitaria/aprobacion/cadena` verificado 200 con 7 niveles; OpenAPI lista rutas AH |
| AK | `rida` / ayuda humanitaria — motor asignación por necesidades | **Reemplazo operativo** del motor población×kit (`motor.py`/`regla_calculo_kit`, pasa a solo lectura). Nuevo motor **need-driven** alineado a Ley 602 art.5 + DS 2342: orden `prioridad ASC` (1 alta) → `score_vulnerabilidad DESC` desde empadronamiento (gestante/NNA/adulto mayor/discapacidad/lactante/enfermedad/jefatura femenina, pesos en `rida.parametro_prioridad`); asignación contra `almacen_stock` **sin reserva**; multinivel `MUNICIPAL→DEPARTAMENTAL→NACIONAL→OTRA_INSTANCIA` generando `solicitud_apoyo` automática por faltante; trazabilidad end-to-end (`plan_asignacion` + `plan_asignacion_detalle` + FK a necesidad/familia/artículo/almacén/entrega); `cat_kit`+`cat_kit_detalle` (BOM por persona, opcional) con condiciones; 21 endpoints nuevos bajo tag Swagger `RIDA > Asignación por Necesidades (v2.84)` (kits CRUD, parámetros CRUD, preview/confirmar planes, listado de planes, consolidado/localidades/faltantes por plan, solicitudes de apoyo list/put, `plan-abastecimiento` con estimación logística y pasos). **Modificado** `cobertura_necesidades_rida` para scope por almacén/territorio y desglose opcional por prioridad; **modificado** `despachar_pecosa` rama no-lote (usa `cantidad` tomada real). Contrato viejo intacto en `motor-calculo*`/`reglas-calculo*` (deprecated). | [RIDA_motor_asignacion_necesidades_v2_84.md](RIDA_motor_asignacion_necesidades_v2_84.md) · [`MOTOR_ASIGNACION_NECESIDADES.md`](../MOTOR_ASIGNACION_NECESIDADES.md) (guía de uso) | `v2.84.0_asignacion_necesidades_kits.sql` (+ espejo; idempotente 2x) | rama `actualizaciones`; migración aplicada en dev 2x; API reiniciada (active, 3 workers); OpenAPI expone 21 rutas nuevas bajo `TAG_ASIGN`; E2E curl: preview/confirmar/anular + consolidado + localidades + faltantes + solicitudes de apoyo + plan-abastecimiento + cobertura con `desglosar_prioridad` y `id_almacen` verificados con evento 15, solicitud 2, rol 6 (UGRSCZ); 403 rol 6 en `POST/PUT/DELETE /kits` y `/parametros-prioridad` (roles 1/2); `GET /kits/{id}/calcular-familia/{id_familia}` 6 integrantes→3 artículos correctos |
| AD | `edan` / EDAN padre (v2) | Listado completo de EDANs en modo `detallado|compacto` con filtros (cantidad, skip, todos, fechas, geo, evento, `imp_*`, `tiene_agricultura/pecuario`) + alias `GET /api/v2/edan/detallado`; sin migración | [EDAN_listado_detallado_filtros.md](EDAN_listado_detallado_filtros.md) | — (sin migración) | working tree (sin commit); API reiniciada 3 workers; verificado `total=73`, filtros OK |
| AE | `repositorio`/`rida`/`almacenes` / uploads | Fix de permisos: chown de `uploads/rida|almacenes|repositorio/municipal` (root→prosuco) + hardening 403 en `save_upload_file`/`save_documento_pdf`/`_guardar_evidencia_file` + deploy pre-crea/chown subdirs | [UPLOADS_permisos_root.md](UPLOADS_permisos_root.md) | — (sin migración) | working tree (sin commit); `find uploads -user root`=0; API reiniciada 3 workers |
| AF | `ond` / reportes | Nuevos endpoints públicos `GET /api/v2/ond/edanes` (modo detallado|compacto) y `/edanes/detallado` que reutilizan el listado EDAN para drill-down; filtros OND + `incluir_historico`; sin migración | [OND_edanes_detallado.md](OND_edanes_detallado.md) | — (sin migración) | working tree (sin commit); verificado total=68 sin token; API reiniciada 3 workers |
| AG | `motor_ia` / auth | `GET/POST /llm/modo`, `GET /llm/uso/resumen` y CRUD/probar proveedores públicos (sin X-API-Key) por frontend; escrituras docs/tipos/grupos/verificacion pasan a **JWT admin/superadmin** | [MOTORIA_llm_y_proveedores_publicos.md](MOTORIA_llm_y_proveedores_publicos.md) | — (sin migración) | working tree (sin commit), rama `actualizaciones` (2026-12-03); py_compile OK |
| AB | `rida` + `procesos` + `almacenes` + `docs` / bandeja y reset | Nuevo panel operativo `/rida/procesos/panel`, vistas `pendientes/bloqueados/por_iniciar/seguimiento/historial`, mis-pendientes estrictos, clasificación `categoria/accion/faltante`, scope roles 6/7/14, fix 500 bandeja vacía, reset solo modalidades AH/UMEE/Rehab conservando eventos/empadronamiento/catálogos | [RIDA_bandeja_panel_reset_modalidades_v281.md](RIDA_bandeja_panel_reset_modalidades_v281.md) | sin migración schema; script `scripts/reset_rida_modalidades.sql` | working tree (sin commit); API reiniciada; bandeja vacía verificada; compatibilidad con roles 3/9/14/15/19/6 probada; usuarios temporales eliminados |
| AA | `rida` + `api/ayuda_humanitaria` + docs | Fix datos legacy `workflow_aprobacion.dgea` → `dgpr`; nuevo catálogo `GET /ayuda-humanitaria/aprobacion/cadena`; matriz de roles/pruebas por endpoint en MD web; OND sigue público | [RIDA_dgpr_workflow_aprobacion_v280.md](RIDA_dgpr_workflow_aprobacion_v280.md) | `v2.80.0_workflow_aprobacion_dgpr.sql` (+ espejo) | working tree (sin commit); migración aplicada 2x; API reiniciada; pruebas con roles 14/19 y rol 15/9 observadas; dump final actual `db_sinagersat_20261129_004443.sql` |
| Z | `rida` + `almacenes` + `ond` / operación AH-UMEE-Rehab | Stock al despachar, PECOSAs `GENERADA`, list/get NEA/PECOSA, actas municipio/descargo, maquinaria simple, UMEE puente workflow, bandeja iniciar, gates motor, cobertura fix, OND operacion/maquinaria, reconstrucción inactiva, OND sigue público | [RIDA_operatividad_ah_umee_rehab_v279.md](RIDA_operatividad_ah_umee_rehab_v279.md) | `v2.79.0_almacen_despacho_operativo.sql` (+ espejo) | working tree (sin commit); migración aplicada 2x; API reiniciada; E2E AH/UMEE/Rehab verificado; docs MOTOR con flujos por botón; OND sigue público |
| Y | `rida` + `repositorio` / almacenes+AYUDA+OND | Evidencia offline por entrega/familia (`local_uuid`), tabla `rida.entrega_evidencia`, `rida.acta_entrega`, cierre AH con foto, PECOSA `INSUMOS_REHABILITACION`, reportes OND de evidencias/offline/rehabilitación | [RIDA_evidencia_offline_pecosa_rehab_v277.md](RIDA_evidencia_offline_pecosa_rehab_v277.md) | `v2.77.0_entrega_evidencia_offline.sql`, `v2.78.0_pecosa_rehabilitacion.sql` (+ espejos) | working tree (sin commit); migraciones aplicadas 2x; API reiniciada; verificado sync/evidencia/OND; dump final actual `db_sinagersat_20261129_004443.sql` |
| X | `usuarios` + `rida` / rol DGPR | Rol 19 `DGPR` con `RIDA:CREATE/READ/UPDATE` y nivel `dgpr` (rol 19) en workflow `REHABILITACION_INSUMOS` (sustituye `dgea` solo en rehabilitación) | [USUARIOS_rol_dgpr_v276.md](USUARIOS_rol_dgpr_v276.md) | `v2.76.0_rol_dgpr.sql` (+ espejo) | working tree (sin commit); migración aplicada 2x idempotente en dev; verificado SQL/curl con solicitud 112; dump final actual `db_sinagersat_20261129_004443.sql` |
| W | `rida` / donantes y apoyo externo | Catálogo de donantes y ayuda externa directa, reportes OND | [RIDA_donantes_apoyo_externo_v273.md](RIDA_donantes_apoyo_externo_v273.md) | `v2.73.0_rida_apoyo_externo_donantes.sql` (+ espejo) | working tree (sin commit) |
| V | `ond` / reportes RIDA | KPI, solicitudes, procesos, stock, cobertura, trazabilidad, beneficiarios y apoyos RIDA | [OND_rida_reportes_v275.md](OND_rida_reportes_v275.md) | sin migración | working tree (sin commit) |
| U | `rida` / revisión final APIs v2 | Estados terminales, mis-pendientes, rechazo delegado, bitácora documentos | [RIDA_revision_final_apis_v274.md](RIDA_revision_final_apis_v274.md) | sin migración | working tree (sin commit) |
| T | `rida` / almacenes operación y catálogo residual | Activación de almacenes, rol 14, stock al despachar, kardex ENTRADA, HABILITAR inactivo | [RIDA_almacenes_operacion_catalogo_v273.md](RIDA_almacenes_operacion_catalogo_v273.md) | sin migración (SQL directo documentado) | working tree (sin commit) |
| S | `rida` / bitácora y bandeja de procesos | Bandeja unificada de 3 motores, seguimiento DHL/FedEx y bitácora enriquecida | [RIDA_bandeja_procesos_bitacora_v272.md](RIDA_bandeja_procesos_bitacora_v272.md) | `v2.72.0_rida_bitacora_proceso.sql` (+ espejo) | working tree (sin commit) |
| R | `rida` / formulario_rida | Eliminación de `id_estado` y `cat_estado_formulario`; estado global solo en `evento_rida` | [RIDA_formulario_quitar_estado_v271.md](RIDA_formulario_quitar_estado_v271.md) | `v2.71.0_formulario_rida_quitar_estado.sql` (+ espejo) | working tree (sin commit) |
| Q | `rida` / motor de aprobación híbrido | Motor común + workflows configurables (respuesta inmediata, ayuda humanitaria, rehabilitación e insumos); elimina motores anteriores | [RIDA_motor_aprobacion_hibrido_v270.md](RIDA_motor_aprobacion_hibrido_v270.md) | `v2.70.0_workflow_motor_rida.sql` (+ espejo) | working tree (sin commit) |
| P | `rida` / UMEE (expedientes respuesta rápida) | 26 endpoints `/api/v2/rida/umee/*` (expedientes, checklist, documentos PDF, comandos, requerimientos, solicitudes de salida, disponibilidad, entregas) sobre tablas RIDA/almacenes existentes; auth `module_permiso("RIDA")`, roles escritura (1,2,5,6,7,8,9); scope geográfico por rol | [RIDA_umee_expedientes.md](RIDA_umee_expedientes.md) | sin migración nueva (reutiliza tablas RIDA/almacenes) | working tree (sin commit); código en `api/umee/*` montado en `api/main.py`; py_compile OK |

## A. Detalle histórico — Hogares del Censo 2024 (`shared`)

> **Qué es.** Dato oficial de **hogares** del CPV-2024 incorporado al módulo Censo 2024
> (equivalente censal de “familias”; NO se divide población/viviendas). Registro completo
> para replicar en servidor limpio.
>
> Fecha base: **2026-11-14**. Ver también: [ANALISIS_NULLS.md](ANALISIS_NULLS.md) (NULLs) y
> [INFORME_CASOS_EXTREMOS_PPH.md](INFORME_CASOS_EXTREMOS_PPH.md) (ratios extremos por unidad,
> regla `por-nombre`).

### A.1 Decisiones tomadas (cerradas)

1. **Dato = "hogares" del INE** (viviendas particulares ocupadas con personas presentes,
   `viv_tipo_presentes` de la ficha). El CPV-2024 no publica "familias por comunidad".
2. **NO** se divide población/viviendas.
3. **Cobertura oficial**: sin ficha INE → `hogares = NULL` (no estimado). Agregados exponen
   `unidades_con_hogares`.
4. **Municipio = fichas + tabulado INE** (cuadro 19, 343 municipios) en
   `shared.censo2024_hogares_municipio`.
5. **`personas_por_hogar` = redondeo normal** (3,5→4; 3,2→3). En agregados base preferente
   `hogares_ine` (343/343); si no, población cubierta y `hogares` de unidades.
6. **`GET /censo/manzanos/por-nombre`**: agrupado por (municipio, nombre) respetando
   jerarquía `id_departamento → id_provincia → id_municipio` (2.942 grupos, 100% manzanos).
   Exento de paginación (skill `api-get-listados`, regla 3).

### A.2 Fuentes (oficiales, verificables)

| Fuente | URL | Archivo | SHA-256 |
|---|---|---|---|
| Ficha por unidad (52k) | https://github.com/lab-tecnosocial/censosbo/releases/download/data-fichas-v1.0.0/ficha.parquet | `datos/ficha.parquet` | `500637b5bbde…aaeb7d6d3a` |
| Tabulado "Vivienda y hogar" (INE) | https://nube.ine.gob.bo/index.php/s/6H760RRaNemfydX/download | `datos/tabulado_vivienda_hogar.xlsx` | `3a88e42a5657…0f4e7ddac8f2` |

Hogares por unidad = `viv_tipo_presentes` = Σ(`hogar_unipersonal,pareja,monoparental,
nuclear,extendido,compuesto,otro,sinjefe`). Hogares por municipio = cuadro 19, columna 2024.

> Copias en `cambios_replicacion/datos/` (`git add -f`). El cargador busca en
> `cambios_replicacion/datos/` → `datos_censo2024/fuentes/` → descarga.
> `datos/verificacion_microdata_ine.json` = fixture de regresión (§A.7), no dato de carga.

### A.3 Cambios por archivo (lista exacta)

#### A.3.1 Nuevos
| Archivo | Qué contiene |
|---|---|
| `database/migrations/v2.17.0_shared_censo2024_hogares.sql` | Migración idempotente: `hogares` (NULL o ≥0) en `shared.manzanos` y `shared.comunidades` (+ COMMENT) y tabla `shared.censo2024_hogares_municipio (id_municipio PK/FK → shared.municipio, hogares NOT NULL ≥0, fuente, actualizado_en)` |
| `despliegue/migraciones/v2.17.0_shared_censo2024_hogares.sql` | **Copia textual** (obligatoria para `actualizar.sh`) |
| `scripts/cargar_hogares_censo2024.py` | Cargador `--simular`/`--importar`, idempotente, Fase A (pyarrow) y B (openpyxl), cruce/cobertura |
| `cambios_replicacion/INSTRUCCIONES.md` | Este índice/paquete |
| `cambios_replicacion/ANALISIS_NULLS.md` | Análisis de NULLs de `hogares` |
| `cambios_replicacion/INFORME_CASOS_EXTREMOS_PPH.md` | 106 unidades ratio >20 y regla `por-nombre` (promedio municipal) |
| `cambios_replicacion/EDAN_observacion_estado.md` | Cambio EDAN v2.64.0 |
| `cambios_replicacion/datos/*` | Fuentes + fixture verificación (`git add -f`) |

#### A.3.2 Modificados (solo se agregan campos/resúmenes; nada se elimina)
| Archivo | Qué cambió |
|---|---|
| `requirements.txt` | + `pyarrow>=15` |
| `api/shared/schemas.py` | `_UnidadCensoBase`/Create/Update: +`hogares`; responses: +`personas_por_hogar`; resúmenes: +`hogares,unidades_con_hogares,hogares_ine,personas_por_hogar`; **nuevo** `ManzanosPorNombreResponse` |
| `api/shared/service.py` | CRUD/queries/GeoJSON con `hogares` y `personas_por_hogar` (redondeo normal); resúmenes con `hogares_ine`; `get_manzanos_por_nombre()` + `_personas_por_hogar()` (+ cap >20 → promedio municipal en `por-nombre`) |
| `api/shared/router.py` | summaries/docstrings y **nuevo** `GET /censo/manzanos/por-nombre` |
| `DOCUMENTACION_SINB.md`, `docs/04-indicadores-y-reportes.md`, `docs/manual/06-indicadores.md`, `README.md`, `datos_censo2024/documentacion/README_censo2024.md` | Campos/endpoints/fuentes v2.17.0 y nota extremos |

### A.4 Replicación en servidor limpio
```bash
# 0) Prerrequisitos: migraciones previas (hasta v2.16.0) y shared.manzanos/comunidades cargadas.
# 1) Código + datos (este paquete/rama).
git pull
pip install -r requirements.txt   # incluye pyarrow
# 2) Fuentes: en cambios_replicacion/datos/ o dejar que el script las descargue.
# 3) Migración (idempotente)
psql "$DATABASE_URL" -v ON_ERROR_STOP=1 -f database/migrations/v2.17.0_shared_censo2024_hogares.sql
#    (o despliegue/scripts/actualizar.sh)
# 4) Carga y verificación
python3 scripts/cargar_hogares_censo2024.py            # --simular
python3 scripts/cargar_hogares_censo2024.py --importar
# 5) Reiniciar API si aplica: ./stop.sh && ./start_api.sh
```

### A.5 Verificación rápida
```sql
SELECT count(*) FROM shared.censo2024_hogares_municipio; -- 343
SELECT sum(hogares) FROM shared.censo2024_hogares_municipio; -- 3623711
SELECT count(*) FROM shared.manzanos WHERE hogares IS NOT NULL; -- 134386
SELECT count(*) FROM shared.comunidades WHERE hogares IS NOT NULL; -- 16344
```
API: `GET /manzanos?limit=1` → `hogares`/`personas_por_hogar`; `GET /censo/poblacion/nacional` → `hogares_ine:3623711`, `personas_por_hogar:3`; `GET /censo/manzanos/por-nombre?id_municipio=20101` → 20 grupos, "NUESTRA SEÑORA DE LA PAZ" manzanos 8444, hogares 199674, `personas_por_hogar: 2`.

### A.6 Notas
- `hogares=NULL` ≠ 0 (sin ficha; ver [ANALISIS_NULLS.md](ANALISIS_NULLS.md)). `hogares` (suma unidades) vs `hogares_ine` (tabulado, exacto) — ratios usan `hogares_ine`.
- **Extremos >20 por unidad** (viviendas colectivas): valor real en acceso directo/listado; en `por-nombre` se reemplaza por promedio municipal — ver [INFORME_CASOS_EXTREMOS_PPH.md](INFORME_CASOS_EXTREMOS_PPH.md).
- Cobertura fichas 91,7%. Tabulado: se lee columna 2024 (cuadro 19); el script aborta si no cuadra (343 y suma = total Bolivia).
- Migraciones en doble ubicación (`database/migrations/` y `despliegue/migraciones/`). `por-nombre` exento de paginación.

### A.7 Verificación cruzada (resumen)
Microdata INE (413 MB, sha verificado) = 343/343 hogares/viviendas/población exactos vs BD; tabulado cuadro 19 = cuadro 6 (343/343) y reproduce promedio 3,0725767. Discrepancias documentadas: D1 (NULLs, reserva estadística, ver ANALISIS_NULLS.md), D2 (numerador incluye colectivos/calle → difiere ±1 en 28/343; nacional redondea igual), D3–D6 según registro original. Fixture: `datos/verificacion_microdata_ine.json`.

---

*Última alineación de este índice: 2026-12-03 (añade AG: motor_ia llm modo/uso resumen públicos sin X-API-Key, temporal por frontend). Paquete L–P y cambios posteriores en working tree, pendiente de commit/push según corresponda.*
