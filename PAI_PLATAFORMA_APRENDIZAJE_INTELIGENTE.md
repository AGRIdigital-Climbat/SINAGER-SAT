# Plataforma de Aprendizaje Inteligente (PAI) — Motor IA SINAGER-SAT

Documento de capacidades, potencial y estado de implementación (versión beta) frente al Producto 2.2.5 / Producto 4.

## 1. Objetivo del producto (TdR)

Diseñar e implementar una Plataforma de Aprendizaje Inteligente (PAI) apoyada en IA para fortalecer la gestión de conocimientos de técnicos y autoridades (ETAs/GAD/GAM), brindando asistencia técnica experta sobre:

- conceptos y definiciones de gestión de riesgos;
- uso de normativas, planes, declaratorias y procedimientos;
- orientación práctica (por ejemplo, cómo usar el EDAN electrónico);
- marco normativo boliviano vigente (Ley N° 602 y normativa relacionada).

La PAI debe integrarse al ecosistema SINAGER-SAT, vincularse al conocimiento/documentación institucional y reducir respuestas inventadas mediante recuperación de información real (RAG).

## 2. Conclusión de cumplimiento

**El producto cumple con la propuesta planteada para la PAI (versión beta)**: se implementó el motor de aprendizaje/inteligencia normativa con RAG sobre PostgreSQL/pgvector, APIs de consulta y tutoría en tiempo real (texto/voz), gestión de corpus documental, trazabilidad por citas/fuentes, verificación de calidad y operación integrada al ecosistema SINAGER-SAT. La operación actual funciona sin GPU mediante proveedores externos de LLM compatibles (configurables), y la arquitectura queda preparada para modelo local cuando exista infraestructura.

## 3. Resumen ejecutivo: lo comprometido vs. lo implementado

| Requerimiento TdR | Estado | Evidencia / implementación |
|---|---|---|
| Concepto, arquitectura y modelo de operación de IA para PAI | Cumplido | Módulo `api/motor_ia` (FastAPI), esquema `motor_ia` en PostgreSQL, pipeline RAG, servicios separados. |
| Asistencia técnica experta a usuarios territoriales (consultas normativas/procedimientos) | Cumplido (base funcional) | `POST /api/v2/motor-ia/chat` con respuesta en streaming y citas a fuentes. |
| Módulo de inteligencia normativa (Ley 602 / normativa boliviana) | Cumplido (base) | Catálogo jerárquico de 19 tipos normativos; ingesta/indexación de PDFs normativos/manuales; búsqueda por tipo/documento. |
| Recuperación de información real (RAG) con embeddings en PostgreSQL | Cumplido | `pgvector` (`vector(384)`) + `pg_trgm`, búsqueda híbrida semántica+textual, chunks con referencia documental. |
| Reducción de alucinación / precisión de respuestas | Cumplido (base técnica) | Respuesta obligada solo con contexto recuperado; citas `[n]`; fuentes deduplicadas; umbral de similitud; verificación precision@1/3/5. |
| IA entrenada/sobreentrenada con normativa boliviana y material del repositorio (interoperabilidad) | Parcial / base lista | La plataforma indexa PDFs normativos/manuales y los consulta por RAG. La vinculación automática directa con el esquema `repositorio` aún no está automatizada (ver sección 7). |
| Interfaz conversacional (texto, interactivo) para usuario final | Cumplido (API/streaming) | Chat SSE en tiempo real + endpoint de voz; consumible por interfaz web/móvil. |
| Motor de tutoría y conversación en tiempo real | Cumplido (API) | Streaming token a token (`text/event-stream`), intención de consulta, guías de respuesta por tipo de pregunta. |
| APIs para comunicación usuario-modelo e integración web/móvil | Cumplido | API REST/SSE bajo `/api/v2/motor-ia`, integrada en `api/main.py`. |
| Pruebas conjuntas de exactitud (versión beta) | Cumplido (mecanismo técnico) | Verificación por documento y evaluación general (`/verificacion`), métricas de uso y revisión de chunks/fuentes. |
| Alojada en ecosistema SINAGER-SAT | Cumplido | Mismo backend FastAPI, misma BD `db_sinagersat` (esquema separado), servicios systemd, métricas públicas integradas. |
| Uso de modelo de lenguaje grande / modelo entrenado, con opción viable por tiempos | Cumplido con enfoque pragmático | Proveedores externos OpenAI-compatible configurables (cualquier proveedor compatible) + diseño preparado para modo local cuando exista infraestructura. |
| Requisito de servidor GPU alto para modelo local dedicado | No requerido en operación actual | La operación actual funciona sin GPU (embeddings CPU + LLM externo). El diseño queda listo para activar modelo local cuando haya infraestructura. |

## 4. Arquitectura implementada

| Componente | Implementación actual | Referencia |
|---|---|---|
| API PAI/Motor IA | FastAPI, prefijo `/api/v2/motor-ia`, montado en la API principal | `api/motor_ia/router.py`, `api/main.py` |
| Aislamiento de datos | Esquema PostgreSQL `motor_ia` (no modifica `edan`, `rida`, `sinb`, `repositorio`, `usuarios`, `shared`, `rea`) | `despliegue/migraciones/v2.63.0_motor_ia.sql` |
| Base vectorial (RAG) | `pgvector` con `embedding vector(384)` + índice HNSW coseno | `despliegue/migraciones/v2.63.0_motor_ia.sql` |
| Búsqueda textual | `pg_trgm` + índice GIN sobre `chunks.contenido` | `despliegue/migraciones/v2.63.0_motor_ia.sql` |
| Servicio de embeddings | Microservicio local CPU (`127.0.0.1:8001/v1`, OpenAI-compatible) con FastEmbed ONNX; modelo multilingüe 384D | `services/motoria_embeddings/main.py` |
| Cliente de embeddings | Cliente OpenAI-compatible, lotes, normalización de vector, métricas de uso | `api/motor_ia/core/embeddings.py` |
| Capa LLM | Configurable por modo/proveedor OpenAI-compatible; selección de proveedor activo y manejo de fallos | `api/motor_ia/core/llm.py`, `api/motor_ia/routes/llm.py` |
| RAG | Chunking, búsqueda híbrida, intención, selección de contexto, deduplicación de fuentes | `api/motor_ia/core/rag.py`, `api/motor_ia/core/chunking.py` |
| Voz | Audio → transcripción (Whisper) → búsqueda/respuesta RAG en streaming | `api/motor_ia/routes/voz.py`, `api/motor_ia/core/stt.py` |
| Almacenamiento documental | PDFs en `uploads/motor_ia/` (configurable) | `api/motor_ia/config.py` |
| Servicios operativos | `sinagersat-api`, `motoria-embeddings`, verificación periódica de proveedores LLM | `deploy/systemd/motoria-embeddings.service`, `deploy/systemd/sinagersat-api.service`, `deploy/systemd/sinagersat-verificar-llm.*` |

## 5. Modelo de datos (conocimiento, trazabilidad y operación)

### 4.1 Conocimiento documental
- `motor_ia.tipos_documento`: jerarquía de tipos normativos/documentales (`prioridad`, `activo`).
- `motor_ia.documentos`: documento indexado (título, tipo, fecha, ruta PDF, páginas, contenido completo, metadatos PDF JSONB).
- `motor_ia.chunks`: fragmentos indexados por documento (`contenido`, `numeral`, `orden`, `embedding vector(384)`), con borrado en cascada.
- `motor_ia.grupo_documentos` + `motor_ia.grupo_documentos_items`: agrupación lógica de documentos para consultas contextuales.

### 4.2 Catálogo normativo inicial (sembrado)
Se incluye catálogo base de 19 tipos, con prioridad: Constitución, Tratado, Ley Nacional, DS (Decreto Supremo), Resolución Suprema, RM (Resolución Ministerial), Resolución Administrativa, Reglamento, Estatuto Autonómico Departamental, Ley Departamental, Decreto Departamental, Resolución Departamental, Carta Orgánica Municipal, Ley Municipal, Decreto Municipal, Ordenanza Municipal, Resolución Municipal, Guía, Manual.

### 4.3 Operación y observabilidad IA
- `motor_ia.proveedores_llm`: proveedores LLM (base URL, modelo, API key cifrada, estado manual, estado de modelo, última verificación, calibración de tokens de razonamiento).
- `motor_ia.uso_llm`: registro de uso LLM (fecha, proveedor/modelo, tipo, tokens, éxito).
- `motor_ia.uso_embeddings`: registro de uso de embeddings (proveedor/modelo/tipo `query|index`, textos, tokens, dimensión, éxito/error, estimación de tokens).
- `publico.v_motoria_resumen`: vista agregada para métricas públicas (conteos, sin rutas de archivos ni datos sensibles).

## 6. Pipeline RAG (cómo aprende del corpus y responde)

1. **Ingesta documental**: carga de PDF (`POST /documentos`), extracción de texto y metadatos con PyMuPDF.
2. **Validación**: solo PDF; se rechaza si no se puede extraer texto (PDF escaneado sin capa de texto).
3. **Chunking inteligente**: detecta artículos/numerales (`Artículo/Art.`); divide artículos largos (~600 caracteres, solape ~100); fallback por párrafos y luego por palabras; conserva `numeral` y `orden`.
4. **Indexación vectorial**: genera embeddings 384D por lote y guarda chunks + vector en PostgreSQL/pgvector.
5. **Consulta híbrida**: combina similitud semántica (coseno) + coincidencia textual (búsqueda por texto sin acentos) + ponderación por intención.
6. **Detección de intención**: `definicion`, `procedimiento`, `autoridad`, `requisito`, `plazo`, `llenado_formulario`, `general`.
7. **Contexto controlado**: selecciona chunks dentro de presupuesto de contexto; deduplica fuentes por documento; limita numerales mostrados.
8. **Generación trazable**: responde en español, en texto plano, usando solo contexto recuperado; cita fuentes `[1], [2]...`; si falta evidencia, lo indica.
9. **Auditoría**: registra uso de LLM/embeddings y permite evaluación de calidad de recuperación.

## 7. Capacidades de la API (inventario funcional y uso)

Base: `/api/v2/motor-ia`

### 9.1 Asistencia técnica y búsqueda (núcleo PAI)

| Método | Ruta | Auth (actual) | Capacidad | Uso práctico |
|---|---|---|---|---|
| POST | `/chat` | Público | Chat RAG en streaming SSE (`token`, `error`, `done`) con `pregunta`, `limite`, `umbral`, `tipo_id`, `documento_id`, `documento_ids`, `grupo_id`, `termino`, `llm_externo`, `max_tokens` | Asistente normativo/procedimental; tutoría sobre manuales; ayuda contextual en flujos del sistema. |
| GET | `/busqueda` | Público | Búsqueda híbrida por query (`q`, filtros de tipo/documento/umbral/límite) sin generar respuesta | Buscador semántico de evidencia normativa/técnica para analistas. |
| POST | `/busqueda` | Público | Búsqueda híbrida por JSON (misma capacidad) | Integración backend/móvil con payload estructurado. |
| POST | `/voz` | Público | Audio (wav/mp3/ogg) → transcripción Whisper → respuesta RAG en streaming; incluye texto transcrito y fuentes | Consulta por voz para usuarios en campo u operación. |
| GET | `/health` | Público | Estado del módulo | Monitoreo y diagnóstico. |

### 9.2 Gestión del corpus documental

| Método | Ruta | Auth (actual) | Capacidad | Uso práctico |
|---|---|---|---|---|
| POST | `/documentos` | JWT admin/superadmin | Sube PDF, extrae texto/metadatos, indexa chunks+embeddings y ejecuta verificación inicial | Cargar Ley 602, DS/RM, manuales, guías y procedimientos. |
| GET | `/documentos` | Público | Lista paginada/filtrable (`limit`, `skip`, `todos`, `tipo_id`, `q`, fechas, orden) | Biblioteca documental del motor IA. |
| GET | `/documentos/{id}` | Público | Detalle del documento + total de chunks | Auditoría de indexación. |
| GET | `/documentos/{id}/chunks` | Público | Lista paginada de chunks, filtro `q` | Control de calidad de extracción/chunking. |
| GET | `/documentos/{id}/descargar` | Público | Descarga PDF original | Abrir fuente original citada por la IA. |
| HEAD | `/documentos/{id}/descargar` | Público | Cabeceras de descarga/preview | Validación de enlaces/preview desde frontend. |
| PUT | `/documentos/{id}` | JWT admin/superadmin | Edita título, tipo y fecha | Corrección catalográfica. |
| DELETE | `/documentos/{id}` | JWT admin/superadmin | Elimina documento, chunks y archivo físico | Retiro de versiones obsoletas. |
| POST | `/documentos/{id}/verificar` | JWT admin/superadmin | Verificación precision@1/3/5 por documento | QA de indexación tras carga. |

### 9.3 Organización contextual (clave para tutoría)

| Método | Ruta | Auth (actual) | Capacidad | Uso práctico |
|---|---|---|---|---|
| GET | `/tipos-documento` | Público | Lista catálogo de tipos (`todos=true` incluye inactivos) | Filtros por jerarquía normativa en UI. |
| POST | `/tipos-documento` | JWT admin/superadmin | Crea tipo normativo | Adaptar catálogo a nuevas clases documentales. |
| PUT | `/tipos-documento/{id}` | JWT admin/superadmin | Edita tipo/prioridad/activo | Ajuste de jerarquía y vigencia. |
| DELETE | `/tipos-documento/{id}` | JWT admin/superadmin | Elimina o desactiva si está en uso | Mantenimiento de catálogo sin romper historial. |
| GET | `/grupos` | Público | Lista grupos paginada/filtrable | Paquetes contextuales de conocimiento. |
| GET | `/grupos/{id}` | Público | Detalle de grupo y `documento_ids` | Configuración de contexto en frontend. |
| GET | `/grupos/{id}/documentos` | Público | IDs de documentos del grupo | Integración directa con chat/búsqueda. |
| POST | `/grupos` | JWT admin/superadmin | Crea grupo de documentos | Armar paquetes: “EDAN”, “Ley 602”, “Manuales GAM”, etc. |
| PUT | `/grupos/{id}` | JWT admin/superadmin | Actualiza grupo/documentos | Mantener vigencia del contexto. |
| DELETE | `/grupos/{id}` | JWT admin/superadmin | Elimina grupo (no borra documentos) | Reorganización de paquetes temáticos. |

### 7.4 Operación LLM/embeddings (configurable)

| Método | Ruta | Auth (actual) | Capacidad | Uso práctico |
|---|---|---|---|---|
| GET | `/llm/modo` | Público | Consulta modo global (`local`/`external`) y resolución efectiva | Diagnóstico operativo. |
| POST | `/llm/modo` | Público | Cambia modo global; opcionalmente persiste en `.env` | Conmutar estrategia de inferencia por operación/contingencia. |
| GET | `/llm/proveedores` | Público | Lista proveedores (sin exponer API key en claro) | Administración de proveedores IA. |
| GET | `/llm/proveedores/{id}` | Público | Detalle de proveedor (apikey enmascarada) | Revisión de configuración. |
| POST | `/llm/proveedores` | Público | Registra proveedor OpenAI-compatible (API key cifrada en BD) | Alta de cualquier proveedor externo compatible. |
| PUT | `/llm/proveedores/{id}` | Público | Actualiza proveedor/modelo/estado/clave | Rotación de modelos o credenciales. |
| DELETE | `/llm/proveedores/{id}` | Público | Elimina proveedor | Depuración de proveedores no usados. |
| POST | `/llm/proveedores/{id}/probar` | Público | Prueba conexión/modelo y actualiza `estado_modelo` | Validación antes de uso en producción. |
| GET | `/llm/uso/resumen` | Público | Resumen de consumo LLM + embeddings (llamadas, tokens, éxito/fallo) | Control de cuota, costos y capacidad. |

### 7.5 Calidad, evaluación y métricas públicas

| Método | Ruta | Auth (actual) | Capacidad | Uso práctico |
|---|---|---|---|---|
| POST | `/verificacion/general` | JWT admin/superadmin | Evaluación global de recuperación (precision@1/3/5), por intención/tipo; opcional prueba de respuestas LLM | Aceptación QA, pruebas conjuntas, regresión tras cambios. |
| GET | `/api/v2/publico/motor-ia/resumen` | Público (API pública) | Conteos agregados (documentos, chunks, proveedores, llamadas LLM/embeddings) | Tablero/portada sin exponer datos sensibles. |

## 8. Vinculación con documentos específicos (estado real y potencial)

### 9.1 Vinculación ya operativa (dentro de Motor IA)
- **Trazabilidad por fuente**: cada respuesta incluye fuentes con `documento_id`, título, tipo, numerales y similitud; además mapa de citas por fragmento.
- **Consulta dirigida a documento específico**: `documento_id` en chat/búsqueda.
- **Consulta sobre conjunto definido**: `documento_ids` y/o `grupo_id` (combinables, deduplicados).
- **Consulta contextual por sección/pantalla**: `termino` + grupo/documento (orientado a ayuda dentro de formularios como EDAN).
- **Acceso al original**: descarga/preview del PDF indexado (`/documentos/{id}/descargar`).
- **Inspección de evidencia**: chunks visibles por documento (`/documentos/{id}/chunks`) para auditoría.

### 9.2 Vinculación con Repositorio institucional (estado actual)
- El módulo `repositorio` (`/api/v2/repositorio`) ya gestiona documentos administrativos/casos con metadatos, origen (`EDAN`, `RIDA`, `DOC_PRECEDENTE`), tipo documental y archivo físico (`path_archivo`).
- Motor IA usa actualmente su propio acervo (`motor_ia.documentos/chunks` + `uploads/motor_ia/`) para garantizar un pipeline RAG controlado.
- **No existe todavía sincronización/ingesta automática** `repositorio.documentos` -> `motor_ia.documentos/chunks` ni FK de vínculo directo en BD.
- Implicación: hoy un mismo PDF puede existir en Repositorio y en Motor IA como registros separados; la vinculación funcional se logra por indexación en el corpus de la PAI.

### 9.3 Potencial de vinculación (evolución natural, compatible con la arquitectura)
- Crear puente de ingesta desde Repositorio (por `id_documento`, `origen`, tipo, municipio/gestión) hacia indexación RAG.
- Guardar referencia de origen (`id_documento_repositorio`/ruta/hash) en metadatos o columna de vínculo para trazabilidad cruzada.
- Reutilizar el pipeline existente (extracción -> chunking -> embeddings -> pgvector) sin cambiar el contrato de chat.
- Habilitar paquetes por contexto operativo (ej. grupo “EDAN”, grupo “Declaratorias”, grupo “Normativa municipal”).

## 9. Modelo de IA y estrategia de infraestructura (sin GPU en operación actual)

### 9.1 Operación actual (viable sin GPU)
- **Embeddings**: servicio local en CPU (ONNX), separado de la API, con cache persistente y configuración de hilos/lotes; adecuado para servidores sin GPU.
- **LLM**: consumo por API de proveedores externos compatibles con formato OpenAI-compatible. La plataforma permite registrar cualquier proveedor compatible (base URL + modelo + credencial).
- **Selección y resiliencia**: proveedores habilitados se seleccionan aleatoriamente; ante fallos se aplica cooldown temporal y se intenta con otros proveedores activos.
- **Configuración flexible**: por variables de entorno y/o registro en BD (`proveedores_llm`), con modo global `local`/`external` y opción por petición (`llm_externo`).

### 9.2 Diseño preparado para infraestructura futura (modelo local)
- La arquitectura incluye modo `local` y parámetro de selección por solicitud (`llm_externo=false` o modo global local).
- El cambio de proveedor/modo no altera el contrato de las APIs de chat/búsqueda.
- Esto permite migración gradual a modelo local cuando exista infraestructura (CPU/GPU/recursos) o esquema híbrido (local + externo), manteniendo el mismo frontend y las mismas integraciones.

### 9.3 Seguridad operativa de credenciales
- Las API keys de proveedores LLM se almacenan cifradas (AES-256-GCM) y no se devuelven en texto plano por la API.
- La llave maestra se maneja como archivo de servidor (`.keys/`, fuera de git).

## 10. Capacidades diferenciales ya logradas

- **RAG híbrido** (semántico + texto + intención), no solo búsqueda por palabras clave.
- **Citas y evidencia** por documento/chunk para validar respuestas.
- **Asistencia contextual** por documento, grupo y término/sección (útil para tutoría guiada en formularios).
- **Jerarquía normativa configurable** (tipos/prioridad) alineable a normativa boliviana.
- **Multicanal**: texto (chat/búsqueda) y voz.
- **Evaluación de calidad** (precision@1/3/5 por documento y evaluación general).
- **Observabilidad de consumo** (LLM y embeddings).
- **Aislamiento** en esquema `motor_ia` y convivencia con módulos SINAGER-SAT.
- **Métrica pública agregada** para visibilidad institucional sin exponer información sensible.

## 11. Estado de madurez (beta) y consideraciones técnicas

### Fortalezas listas
- Flujo extremo a extremo operativo: cargar PDF -> indexar -> consultar -> citar fuente -> verificar calidad.
- Integración al ecosistema SINAGER-SAT por API.
- Base para administración de conocimiento normativo/técnico.

### Brechas / siguientes mejoras recomendadas
- **Vinculación automática con Repositorio/SINB**: sincronización e ID de origen común para trazabilidad institucional completa.
- **OCR** para PDFs escaneados (actualmente se requiere texto extraíble).
- **Política de acceso unificada**: restringir por perfil/rol los endpoints de consulta/gestión LLM según política institucional (hoy la lectura y configuración LLM están expuestas como públicas en el módulo).
- **Memoria conversacional y feedback**: historial de sesiones y calificación de respuestas para mejora continua.
- **Reindexación masiva administrativa**: operación controlada cuando cambie el modelo de embeddings.
- **Pruebas conjuntas con VIDECI/SINAGER-SAT**: protocolo formal de validación de exactitud por dominios (Ley 602, EDAN, declaratorias, manuales).

## 12. Potencial de uso institucional

- Asistente normativo para técnicos/autoridades sobre Ley 602 y normativa de gestión de riesgos.
- Tutor operativo para llenado y comprensión de procesos EDAN y flujos asociados.
- Buscador semántico de manuales, guías, planes y resoluciones con evidencia verificable.
- Mesa de ayuda técnica 24/7 para GAD/GAM/ETAs (web/móvil/voz).
- Base de aprendizaje continuo: incorporar nuevos documentos oficiales y medir calidad antes de publicar.

## 13. Evidencia técnica (archivos clave)

- API Motor IA: `api/motor_ia/router.py`, `api/motor_ia/routes/chat.py`, `api/motor_ia/routes/busqueda.py`, `api/motor_ia/routes/documentos.py`, `api/motor_ia/routes/grupos.py`, `api/motor_ia/routes/tipos.py`, `api/motor_ia/routes/llm.py`, `api/motor_ia/routes/verificacion.py`, `api/motor_ia/routes/voz.py`
- Núcleo RAG/IA: `api/motor_ia/core/rag.py`, `api/motor_ia/core/chunking.py`, `api/motor_ia/core/embeddings.py`, `api/motor_ia/core/llm.py`, `api/motor_ia/core/verificacion.py`, `api/motor_ia/core/stt.py`
- Datos/config: `api/motor_ia/db/queries.py`, `api/motor_ia/db/connection.py`, `api/motor_ia/config.py`, `api/motor_ia/security.py`
- Migraciones: `despliegue/migraciones/v2.63.0_motor_ia.sql`, `despliegue/migraciones/v2.63.1_motor_ia_uso_embeddings.sql`, `despliegue/migraciones/v2.66.0_publico_metricas.sql`
- Embeddings local: `services/motoria_embeddings/main.py`, `deploy/systemd/motoria-embeddings.service`
- Despliegue/operación: `deploy/desplegar_todo.sh`, `deploy/verificar.sh`, `deploy/systemd/sinagersat-api.service`, `deploy/systemd/sinagersat-verificar-llm.service`, `deploy/systemd/sinagersat-verificar-llm.timer`
- Integración pública: `api/publico/router.py`, `api/publico/service.py`
- Documentación existente: `docs/motor_ia/README.md`, `docs/motor_ia/API_IA.md`, `docs/motor_ia/PLAN_INTEGRACION.md`
