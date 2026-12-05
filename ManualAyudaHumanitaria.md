# Manual operativo — Ayuda Humanitaria (RIDA / SISRADE)

**Sistema:** SINAGER-SAT / RIDA  
**Módulo:** Ayuda Humanitaria (modalidad `AYUDA_HUMANITARIA`, workflow BD `rida.workflow_definicion.codigo='AYUDA_HUMANITARIA'`)  
**Tipo:** Manual por rol (qué hace cada rol en cada paso)  
**Fuente de verdad operativa:** motor de aprobaciones en BD (`rida.workflow_nivel` + `rida.workflow_definicion`) ejecutado por `api/motor_aprobacion/service.py` y expuesto por `/api/v2/ayuda-humanitaria/*`.  
**Marco legal de referencia:** Ley N° 602 de Gestión de Riesgos (14/11/2014) y DS N° 2342 (29/04/2015). Este manual describe la operación del sistema alineada a ese marco; no sustituye normativa ni protocolos sectoriales.

---

## 1. Base legal y alcance (Ley 602 / DS 2342)

- **Ley 602, Art. 5**: la gestión de riesgos incluye **respuesta** (reacción inmediata para salvar vidas y disminuir pérdidas; nivel central y ETA realizan acciones humanitarias) y **rehabilitación** (reposición de servicios básicos/medios de vida y reparación inicial de daños, en paralelo o posterior a la respuesta). La **preparación** incluye organizar recursos/acciones para la atención. La atención se integra a la planificación y se realiza con evaluación del evento.
- **Ley 602, Arts. 3, 7-8, 12-13, 15, 17** (SISRADE): competencia concurrente de nivel central y entidades territoriales autónomas (ETA). CONARADE/COEN (nivel central, VIDECI como Secretaría Técnica y líder operativo del COEN) coordina la respuesta; CODERADE/COED (departamental) y COMURADE/COEM (municipal) coordinan en su territorio. El municipio atiende con su capacidad y escala al departamento/nación cuando la magnitud lo exige.
- **DS 2342** (referencial operativo): COEN coordina operaciones, establece necesidades (EDAN/evaluación de daños), procura parámetros humanitarios y coordina equipo humanitario (Art. 19). ETA planifican/operan en su territorio, coordinan EDAN/Evaluación de Daños y Análisis de Necesidades, estandarizan centros de acopio/almacenes y registran información en SINAGER-SAT (Arts. 18, 32). La entrega de ayuda humanitaria requiere control, acta/evidencia y trazabilidad.
- **Alcance del módulo:** gestiona el expediente de Ayuda Humanitaria (solicitud RIDA modalidad Ayuda Humanitaria) desde su envío hasta el cierre, con motor secuencial, gates (controles) bloqueantes, bitácora y evidencia.

---

## 2. Conceptos que el sistema usa (reales)

| Concepto | Definición operativa |
|---|---|
| Expediente | La `rida.solicitud` de Ayuda Humanitaria (no es una tabla aparte). |
| Etapa (`solicitud.etapa`) | Estado de la solicitud. El motor AH parte en `ENVIADA` y mueve por anclas/gates (`EN_APROBACION`, `APROBADA`, `AUTORIZADA`, `DESPACHADA`, `ENTREGADA`, `CERRADA`; `RECHAZADA` es terminal). |
| Motor de aprobación | Cadena secuencial de 7 niveles en BD. Cada nivel tiene estado: `pendiente`, `aprobado`, `observado`, `espera_correccion`. |
| Gate | Condición bloqueante verificada por backend antes de dejar aprobar/avanzar (checklist, cálculo operativo, orden de despacho, despacho con descuento de stock, acta). |
| Alcance | `nacional` = no restringe por territorio (salvo rol/permiso); `departamento` = el usuario debe tener el mismo departamento de la solicitud. Admin/superadmin (1,2) tienen bypass. |
| Devolución | Se devuelve al **nivel anterior** (queda `observado` con motivo ≥ 10 caracteres) y el nivel actual queda `espera_correccion`; la etapa retrocede a la `etapa_exigida` del nivel observado. |
| Rechazo | Terminal (`RECHAZADA`), solo desde `ENVIADA` o `EN_APROBACION`. |

---

## 3. Prerrequisito real (antes de iniciar el motor)

1. Existe el evento RIDA y la solicitud de modalidad **Ayuda Humanitaria**.
2. La solicitud está en etapa **`ENVIADA`** (v2.60.0: no existe BORRADOR/revisar/validar previo en este flujo).
3. El **checklist de instancia 1** está completo: todos los requisitos documentales de la modalidad (`cat_requisito`, instancia 1, `es_documento=true`) tienen documento válido (`solicitud_documento.valido=true`).
4. Se inicia el motor: `POST /api/v2/ayuda-humanitaria/expedientes/{id_solicitud}/iniciar`.

Si falta el checklist, el backend responde **409** (“El inicio del motor exige el checklist de instancia 1 completo…”). No se “valida la solicitud” en un paso aparte: el control de ingreso es el checklist + inicio de motor.

---

## 4. Flujo real de 7 niveles (fuente: BD workflow)

| # | Nivel (código) | Responsable (roles BD) | Alcance | Etapa exigida → resultante | Gate bloqueante | Resultado |
|---|---|---|---|---|---|---|
| 1 | Evaluación (`evaluacion`) | **3 VIDECI Regional, 9 VIDECI Departamental** | nacional | `EN_APROBACION → EN_APROBACION` | `checklist_instancia_1` | Evaluación técnica registrada y aprobada. |
| 2 | Determinación (`determinacion`) | **3, 9** | nacional | `EN_APROBACION → EN_APROBACION` | `calculo_operativo` (ejecución de cálculo de necesidades/artículos **persistida**) | Necesidades/artículos determinados (motor de cálculo + ajuste justificado si corresponde). |
| 3 | Autorización (`autorizacion`) | **3, 9** | nacional | `EN_APROBACION → APROBADA` | — | Solicitud autorizada para preparación logística. |
| 4 | Almacén / preparación de orden (`almacen`) | **14 Almacén, 3, 9** | departamental | `APROBADA → AUTORIZADA` | `orden_despacho` (existe entrega/PECOSA de AH) | Orden de despacho/PECOSA preparada. |
| 5 | Despacho (`despacho`) | **14, 9** | departamental | `AUTORIZADA → DESPACHADA` | `despacho_registrado` (entrega `DESPACHADA` + movimiento SALIDA en `almacen_movimiento` referencia PECOSA) | Salida física/logística registrada y stock descontado. |
| 6 | Entrega / acta de recepción (`entrega`) | **6 UGR Municipio, 3, 9** | departamental | `DESPACHADA → ENTREGADA` | `acta_recepcion` (acta de entrega/recepción registrada) | Recepción confirmada con evidencia/acta. |
| 7 | Cierre (`cierre`) | **3, 9** | nacional | `ENTREGADA → CERRADA` | — | Expediente cerrado con trazabilidad completa. |

**Reglas del motor (backend):**
- **Secuencial:** no se aprueba un nivel si el anterior no está `aprobado`.
- **Devolución:** solo desde nivel > 1; motivo obligatorio (≥ 10 caracteres). Efecto: nivel anterior → `observado` (con motivo); nivel actual → `espera_correccion`; etapa vuelve a la exigida por el nivel observado. Al re-aprobar el nivel observado, el siguiente vuelve a `pendiente`.
- **Rechazo:** `POST /rida/{motor}/expedientes/{id}/rechazar` (o acción equivalente) solo en `ENVIADA`/`EN_APROBACION`; deja `RECHAZADA`.
- **Alcance departamental:** para niveles con alcance `departamento`, el `id_departamento` del usuario debe coincidir con el de la solicitud (roles 5/9/14 tienen alcance territorial en scope; admins 1,2 bypass).
- **Trazabilidad:** cada acción registra bitácora/evento (`workflow_aprobacion`, bitácora RIDA/motor).

---

## 5. Matriz por rol (quién participa y quién no)

### 5.1 Roles que SÍ participan en el motor AH

| Rol (id) | Participación en motor | Alcance efectivo |
|---|---|---|
| 1 Superadmin | Bypass total (puede cualquier nivel). Uso excepcional/auditable. | global |
| 2 Admin | Bypass total (puede cualquier nivel). Uso excepcional/auditable. | global |
| 3 VIDECI Regional | Aprueba niveles 1,2,3,4,6,7 (y puede intervenir donde el workflow lo permita). | nacional (y bypass de alcance por rol admin no aplica; 3 es nacional por nivel) |
| 6 UGR Municipio | Aprueba/ejecuta nivel **6 Entrega** (confirmación recepción territorial). | departamental por validación de alcance; además su gestión operativa es municipal |
| 9 VIDECI Departamental | Aprueba niveles 1,2,3,4,5,6,7 según workflow. | nacional en niveles nacionales; departamental en 4,5,6 (debe ser su departamento) |
| 14 Almacén | Ejecuta niveles **4 Almacén** y **5 Despacho**. | departamental (su departamento) |

### 5.2 Roles que NO aprueban niveles AH (pero pueden tener funciones en el proceso)

| Rol (id) | Función en el proceso AH | ¿Aprueba nivel AH? |
|---|---|---|
| 4 UGR Sectores | Registro/seguimiento territorial según permisos RIDA; apoyo al levantamiento. | No |
| 5 DGR Gobernación | Coordinación departamental/GAD (COED) y seguimiento; scope departamental en otros módulos. | No |
| 7 Responsable Local | Apoyo operativo local/registro según permisos. | No |
| 8 Alcalde | Autoridad GAM: firma/declara emergencia y respalda solicitud/actas (documental). No opera el motor. | No |
| 12 Usuario recolector | Captura/registro de datos en campo según asignación. | No |
| 13 Observador local | Seguimiento/observación. | No |
| 15 Viceministro | Autoridad nacional; supervisión. No está en cadena AH actual. | No |
| 16 DGEA | Gestión técnica nacional. No está en cadena AH actual. | No |
| 17 Gestión de Suministro | Gestión de suministros; coordinación logística institucional (fuera de cadena AH actual). | No |
| 18 Sistemas | Soporte técnico/configuración. | No (salvo admin) |
| 19 DGPR | Gestión/programación; no está en cadena AH actual. | No |

> Si la norma interna exige visto bueno adicional (p. ej. Viceministro/Gestión de Suministro), se debe **configurar el workflow en BD** (rol existente) y actualizar este manual; no crear roles duplicados.

---

## 6. Qué hace cada rol en cada paso (detallado)

### Paso 0 — Preparación y envío (pre-motor)

**Objetivo:** dejar la solicitud lista para iniciar el motor.

| Rol | Qué hace | Acción en sistema | Evidencia / control |
|---|---|---|---|
| 6 UGR Municipio (principal) | Registra evento/empadronamiento y crea solicitud de Ayuda Humanitaria; carga documentos de instancia 1; envía solicitud. | Módulos RIDA (evento/familias/necesidades/solicitud/documentos). Solicitud queda `ENVIADA`. | Formulario completo, documentos válidos (checklist instancia 1). |
| 4 UGR Sectores / 7 Responsable Local / 12 Recolector | Apoyan levantamiento de datos y carga operativa según permisos. | Captura RIDA. | Datos consistentes con campo. |
| 8 Alcalde | Respalda solicitud/gestión municipal (firma documental/acta según formato GAM). | Documentos adjuntos al expediente. | Nota/solicitud firmada, documentación municipal. |
| 3 / 9 VIDECI | Verifica que el expediente esté completo para iniciar; no “valida” en paso aparte: el control es el checklist. | Revisa expediente/documentos. | Checklist instancia 1 completo. |
| 5 DGR Gobernación | Coordina apoyo departamental cuando la capacidad municipal se supera (Ley 602). | Seguimiento/gestión. | Comunicación/coordinación COED. |
| 1/2/18 Sistemas | Soporte, permisos, correcciones administrativas. | Administración. | Bitácora. |

**Gate para iniciar:** checklist instancia 1 completo + etapa `ENVIADA`.  
**API:** `POST /api/v2/ayuda-humanitaria/expedientes/{id_solicitud}/iniciar`.

---

### Paso 1 — Evaluación (`evaluacion`) — EN_APROBACION

**Gate:** `checklist_instancia_1`. **Alcance:** nacional. **Responsables:** 3, 9.

| Rol | Qué hace en este paso | Qué NO hace |
|---|---|---|
| **3 VIDECI Regional** | Revisa expediente (evento, municipio, población, documentos). Confirma que checklist instancia 1 está completo. Registra evaluación técnica (técnico/observaciones) y aprueba el nivel. Si falta información, devuelve con observación clara (≥10 chars). | No inventa datos; no aprueba sin evidencia mínima. |
| **9 VIDECI Departamental** | Igual que rol 3 dentro de la evaluación técnica nacional/operativa: revisa, registra evaluación y aprueba o devuelve. Puede aportar contexto territorial/COED. | No omite observación al devolver. |
| **6 UGR Municipio** | Atiende observaciones si se devuelve: corrige documentos/datos y avisa. | No aprueba este nivel. |
| **14 Almacén** | Sin acción. Espera autorización posterior. | No aprueba. |
| **8 Alcalde / 5 DGR / 4,7,12,13** | Soporte de información/gestión territorial si se solicita. | No aprueba. |
| **1/2** | Solo soporte excepcional/auditable. | Evitar uso rutinario. |

**API:** `POST /api/v2/ayuda-humanitaria/expedientes/{id}/evaluacion` (guarda evaluación) y/o `PUT /api/v2/ayuda-humanitaria/expedientes/{id}/aprobacion/evaluacion` con `{"aprobado":true|false,"observacion":"..."}`.

---

### Paso 2 — Determinación de necesidades y artículos (`determinacion`) — EN_APROBACION

**Gate:** `calculo_operativo` (debe existir ejecución de cálculo operativa persistida). **Alcance:** nacional. **Responsables:** 3, 9.

| Rol | Qué hace en este paso | Qué NO hace |
|---|---|---|
| **3 VIDECI Regional** | Ejecuta/valida el cálculo de necesidades (motor kits/reglas). Revisa consolidado por familia/localidad y cantidades. Ajusta manualmente solo con justificación (queda trazado). Confirma persistencia del cálculo operativo y aprueba el nivel. | No cerrar cálculo sin revisión técnica. |
| **9 VIDECI Departamental** | Ejecuta/revisa cálculo, verifica coherencia con EDAN/territorio, ajusta con justificación y aprueba/devuelve. | No modificar sin sustento. |
| **6 UGR Municipio** | Aclara datos de población/familias si hay observación. | No aprueba ni altera reglas del motor. |
| **14 Almacén** | Revisa disponibilidad referencial (anticipación logística), sin aprobar nivel. | No aprueba. |
| **Otros** | Sin acción en motor. | No aprueba. |

**API:** `POST /api/v2/ayuda-humanitaria/expedientes/{id}/motor-calculo/preview` (sin persistir), `POST /api/v2/ayuda-humanitaria/expedientes/{id}/motor-calculo` o `POST /api/v2/ayuda-humanitaria/calculos` modo `operativo` (persiste, cumple gate), `PUT /api/v2/ayuda-humanitaria/expedientes/{id}/articulos/{id_articulo}` (ajuste manual), `PUT .../aprobacion/determinacion`.

---

### Paso 3 — Autorización (`autorizacion`) — EN_APROBACION → APROBADA

**Gate:** ninguno adicional (pero depende de secuencia). **Alcance:** nacional. **Responsables:** 3, 9.

| Rol | Qué hace en este paso | Qué NO hace |
|---|---|---|
| **3 VIDECI Regional** | Verifica determinación, sustento y coherencia del expediente. Autoriza para logística/despacho o devuelve con motivo. | No autorizar con cálculo/documentación inconsistente. |
| **9 VIDECI Departamental** | Revisa y autoriza/devuelve en el marco de su competencia operativa (workflow lo permite). | No saltarse observaciones previas. |
| **6 UGR Municipio** | Da seguimiento; atiende correcciones si devuelve. | No autoriza. |
| **14 Almacén** | Prepara logística solo después de autorizada. | No autoriza. |
| **5 DGR / 8 Alcalde** | Coordinación institucional si aplica. | No autoriza en motor. |

**API:** `POST /api/v2/ayuda-humanitaria/expedientes/{id}/autorizar` (atajo) o `PUT .../aprobacion/autorizacion`.

---

### Paso 4 — Almacén / preparación de orden (`almacen`) — APROBADA → AUTORIZADA

**Gate:** `orden_despacho` (debe existir entrega/PECOSA de Ayuda Humanitaria). **Alcance:** departamental. **Responsables:** 14, 3, 9.

| Rol | Qué hace en este paso | Qué NO hace |
|---|---|---|
| **14 Almacén** | Verifica stock, prepara orden de despacho/PECOSA (`rida.entrega` tipo AYUDA_HUMANITARIA + detalle), reserva/prepara ítems. Registra/valida orden para cumplir gate y aprueba nivel. | No despachar físicamente sin registro; no generar orden sin solicitud autorizada. |
| **9 VIDECI Departamental** | Supervisa preparación logística en su departamento, puede aprobar nivel según necesidad operativa. | No aprobar sin orden de despacho. |
| **3 VIDECI Regional** | Puede intervenir por alcance nacional del rol en workflow (soporte/supervisión). | No omitir control de stock/orden. |
| **6 UGR Municipio** | Coordina recepción futura y logística local. | No ejecuta almacén. |
| **5 DGR** | Coordinación logística departamental (COED). | No aprueba en motor. |

**API:** `POST /api/v2/ayuda-humanitaria/expedientes/{id}/orden-despacho`, `GET .../orden-despacho`, luego aprobar nivel `almacen`.

---

### Paso 5 — Despacho (`despacho`) — AUTORIZADA → DESPACHADA

**Gate:** `despacho_registrado` (entrega en `DESPACHADA` y existe movimiento de almacén `SALIDA` con referencia a la PECOSA). **Alcance:** departamental. **Responsables:** 14, 9.

| Rol | Qué hace en este paso | Qué NO hace |
|---|---|---|
| **14 Almacén** | Prepara físicamente, registra salida/despacho, confirma descuento de stock (movimiento SALIDA). Registra transporte/placa cuando corresponda. Aprueba nivel. | No marcar despachado sin salida real en almacén. |
| **9 VIDECI Departamental** | Supervisa y puede ejecutar/aprobar despacho en su departamento. Verifica trazabilidad logística. | No cerrar despacho sin evidencia de salida. |
| **3 VIDECI Regional** | Supervisión nacional; no es responsable primario del nivel (BD: 14,9). | No forzar despacho sin gate. |
| **6 UGR Municipio** | Prepara recepción en territorio (punto, personal, beneficiarios). | No confirma entrega antes de recepción real. |
| **8 Alcalde** | Coordinación local para recepción. | No opera almacén. |

**API:** `POST /api/v2/ayuda-humanitaria/expedientes/{id}/preparar`, `POST /api/v2/ayuda-humanitaria/expedientes/{id}/despachar`, aprobar nivel `despacho`.

---

### Paso 6 — Entrega / acta de recepción (`entrega`) — DESPACHADA → ENTREGADA

**Gate:** `acta_recepcion` (acta de entrega/recepción registrada). **Alcance:** departamental. **Responsables:** 6, 3, 9.

| Rol | Qué hace en este paso | Qué NO hace |
|---|---|---|
| **6 UGR Municipio** | Confirma recepción territorial de la ayuda humanitaria. Coordina entrega a beneficiarios/municipio, verifica cantidades recibidas, recoge/adjunta acta y evidencia (foto/lista firmada según corresponda). Registra acta de recepción. | No confirmar sin recepción efectiva; no omitir acta. |
| **9 VIDECI Departamental** | Acompaña/verifica entrega en territorio, puede registrar/aprobar nivel. Garantiza conformidad del acta. | No aprobar sin evidencia. |
| **3 VIDECI Regional** | Supervisión nacional; puede aprobar/validar cierre de entrega según necesidad. | No cerrar sin acta. |
| **14 Almacén** | Entrega soporte de despacho/PECOSA cuando se requiera. | No reemplaza confirmación territorial. |
| **8 Alcalde** | Firma recepción/acta como autoridad municipal cuando corresponda. | No reemplaza registro en sistema. |
| **5 DGR** | Coordinación COED si la emergencia es departamental. | No aprueba en motor. |

**API:** `POST /api/v2/ayuda-humanitaria/expedientes/{id}/acta-recepcion` (body: `firmas[]`, `id_documento?`, `observaciones?`), aprobar nivel `entrega`.

---

### Paso 7 — Cierre (`cierre`) — ENTREGADA → CERRADA

**Gate:** ninguno adicional (secuencia + evidencia previa). **Alcance:** nacional. **Responsables:** 3, 9.

| Rol | Qué hace en este paso | Qué NO hace |
|---|---|---|
| **3 VIDECI Regional** | Verifica cadena completa: evaluación, determinación/cálculo, autorización, orden/despacho, entrega/acta. Cierra expediente. | No cerrar con faltantes de acta o despacho. |
| **9 VIDECI Departamental** | Verifica completitud documental/logística y cierra según workflow. | No cerrar expediente observado/incompleto. |
| **6 UGR Municipio** | Conserva respaldo local y atiende post-entrega. | No cierra en motor. |
| **14 Almacén** | Conserva respaldo de salida/PECOSA. | No cierra. |
| **1/2** | Auditoría/soporte. | No cerrar sin sustento. |

**API:** `POST /api/v2/ayuda-humanitaria/expedientes/{id}/cerrar` o `PUT .../aprobacion/cierre`.

---

## 7. Reglas operativas (obligatorias)

1. **No saltar niveles.** El backend rechaza (409) si el nivel anterior no está aprobado.
2. **Devolver, no borrar.** Si falta información: devolver con observación específica (≥10 caracteres). Ej.: “Falta acta firmada por alcalde y foto de entrega”.
3. **Evidencia antes de aprobar.** No aprobar despacho sin salida registrada; no aprobar entrega sin acta; no aprobar determinación sin cálculo operativo persistido.
4. **Alcance departamental.** Almacén/despacho/entrega validan departamento del usuario vs solicitud.
5. **Trazabilidad.** Toda acción queda en bitácora/motor; usar observaciones claras.
6. **Rechazo terminal.** Solo ENVIADA/EN_APROBACION. Requiere motivo.
7. **Volumen/peso en almacén.** Los ingresos pueden registrar `volumen_unitario_m3`/peso (opcional) para logística; el stock/reportes muestran volumen estimado cuando hay catálogo.

---

## 8. APIs (referencia rápida para soporte/pruebas)

Base: `/api/v2/ayuda-humanitaria` (JWT requerido, permiso módulo RIDA).

| Acción | Método / Endpoint |
|---|---|
| Listar expedientes | `GET /expedientes` (filtros `estado,id_municipio,id_departamento,id_modalidad,tipo_evento,fecha_desde,fecha_hasta,q,limit,skip,todos`) |
| Detalle expediente | `GET /expedientes/{id_solicitud}` |
| Catálogo cadena real | `GET /aprobacion/cadena` |
| Estados/badges | `GET /estados` |
| Iniciar motor | `POST /expedientes/{id}/iniciar` |
| Ver aprobación | `GET /expedientes/{id}/aprobacion` |
| Aprobar/devolver nivel | `PUT /expedientes/{id}/aprobacion/{nivel}` body `{"aprobado":bool,"observacion":"..."}` |
| Evaluación | `POST /expedientes/{id}/evaluacion` |
| Cálculo preview | `POST /expedientes/{id}/motor-calculo/preview` o `POST /calculos` modo `previsualizacion` |
| Cálculo operativo | `POST /expedientes/{id}/motor-calculo` o `POST /calculos` modo `operativo` |
| Ajustar artículo | `PUT /expedientes/{id}/articulos/{id_articulo}` |
| Autorizar | `POST /expedientes/{id}/autorizar` |
| Rechazar | `POST /expedientes/{id}/rechazar` |
| Orden despacho | `POST /expedientes/{id}/orden-despacho`, `GET /expedientes/{id}/orden-despacho` |
| Preparar/despachar | `POST /expedientes/{id}/preparar`, `POST /expedientes/{id}/despachar` |
| Acta recepción | `POST /expedientes/{id}/acta-recepcion` |
| Cerrar | `POST /expedientes/{id}/cerrar` |

**Catálogos/config:** `GET/POST/PUT/DELETE /reglas-calculo`, `POST /reglas-calculo/{id}/validar|simular|publicar`, `GET /reglas-calculo/{id}/versiones`, `GET/POST/PUT/DELETE /reglas-necesidad`, `GET /calculos?id_solicitud=...`.

---

## 9. Control de cambios

| Fecha | Cambio | Responsable |
|---|---|---|
| 2026-05-13 | Versión inicial. | Equipo SINAGER-SAT |
| 2026-12-05 | Alineación total al motor real BD (`workflow_nivel` AYUDA_HUMANITARIA) y Ley 602/DS 2342. Se corrige prerequisito (ENVIADA + checklist instancia 1, no “validación por revisión”), se documentan 7 niveles con gates/alcances y se agrega matriz detallada por rol (qué hace cada rol en cada paso). | Equipo SINAGER-SAT |
