# ARQUITECTURA DEL BACKEND
# SISTEMA DE GESTIÓN DE SOLICITUDES DE RESPUESTA INMEDIATA – UMEE

**Documento:** Arquitectura técnica del backend  
**Sistema:** Gestión de Solicitudes de Respuesta Inmediata – UMEE  
**Versión:** 1.0  
**Estado:** Propuesta técnica para validación institucional  
**Fecha:** Noviembre de 2026

---

# 1. INTRODUCCIÓN

El presente documento establece la propuesta de arquitectura técnica del backend para el Sistema de Gestión de Solicitudes de Respuesta Inmediata de la Unidad Militar de Emergencias (UMEE).

El sistema tiene como finalidad digitalizar, administrar, controlar y realizar el seguimiento integral de las solicitudes de respuesta inmediata, desde su recepción hasta la entrega de los bienes, distribución a las unidades militares y presentación del descargo correspondiente.

La solución permitirá gestionar de manera estructurada los requerimientos, informes técnicos, evaluaciones de factibilidad, autorizaciones, disponibilidad de suministros, movimientos de almacén, transporte, distribución y documentación de respaldo.

La arquitectura contempla un backend centralizado que administrará las reglas de negocio, los procesos institucionales, los permisos de los usuarios, la documentación y la trazabilidad de todas las operaciones.

# 2. CONTEXTO GENERAL DEL PROCESO

El proceso institucional se origina a partir de un evento adverso que genera la necesidad de atención y respuesta.

El contexto general contempla los siguientes componentes:

1. **Evento adverso:** ocurrencia de un fenómeno o situación que genera daños, necesidades o afectaciones.
2. **EDAN:** sistema utilizado para registrar y evaluar los daños y necesidades.
3. **RIDA:** sistema que administra las solicitudes derivadas de la atención de emergencias.
4. **UMEE:** sistema encargado de gestionar el proceso de respuesta inmediata, desde la recepción de la solicitud hasta la distribución y el descargo.

Dentro de RIDA existen diferentes tipos de solicitudes, entre ellas:

- Solicitud de ayuda humanitaria.
- Solicitud de respuesta inmediata.

El presente documento se concentra exclusivamente en el proceso de **Solicitud de Respuesta Inmediata de la UMEE**.

EDAN y RIDA se consideran sistemas externos. No forman parte del desarrollo interno de este backend ni se contempla modificar sus funcionalidades o estructuras de datos.

# 3. OBJETIVO DEL SISTEMA

## 3.1. Objetivo general

Desarrollar un backend que permita gestionar integralmente el proceso de Solicitud de Respuesta Inmediata de la UMEE, automatizando el flujo administrativo, técnico, logístico y operativo, desde la recepción de la solicitud proveniente de RIDA hasta la distribución de los suministros y el cierre mediante el descargo documental.

## 3.2. Objetivos específicos

- Registrar y administrar las solicitudes de respuesta inmediata recibidas desde RIDA.
- Gestionar los requerimientos y necesidades asociados a cada solicitud.
- Administrar los informes de necesidades y factibilidad.
- Controlar las revisiones, observaciones, aprobaciones y autorizaciones.
- Gestionar la disponibilidad y asignación de suministros.
- Registrar las solicitudes de salida y los movimientos de almacén.
- Administrar la logística y el transporte de los suministros.
- Registrar las entregas a la UMEE y las distribuciones a las unidades militares.
- Gestionar los documentos de descargo y cierre.
- Mantener un historial de auditoría de todas las operaciones.
- Generar reportes de seguimiento, gestión y resultados.

# 4. ALCANCE DEL BACKEND

El backend será responsable de administrar el proceso completo de respuesta inmediata.

## 4.1. Funcionalidades incluidas

| Módulo | Funcionalidad |
|---|---|
| Recepción de solicitudes | Recibir solicitudes provenientes de RIDA. |
| Gestión de solicitudes | Administrar datos generales y estado de cada solicitud. |
| Requerimientos | Registrar artículos, cantidades y necesidades solicitadas. |
| Informe de necesidades | Elaborar y gestionar informes técnicos de necesidades. |
| Factibilidad | Registrar evaluaciones de factibilidad departamental. |
| Gestión documental | Administrar expedientes, documentos y versiones. |
| Workflow | Controlar etapas, tareas, transiciones y responsables. |
| Aprobaciones | Registrar revisiones, autorizaciones y decisiones. |
| Suministros | Gestionar la disposición y asignación de suministros. |
| Almacenes | Controlar existencias, reservas y movimientos. |
| Logística | Administrar transporte y planificación de entregas. |
| Distribución | Registrar entregas a UMEE y distribución a unidades militares. |
| Descargo | Administrar documentación de respaldo y cierre. |
| Auditoría | Registrar operaciones y cambios realizados. |
| Reportes | Generar información de seguimiento y resultados. |

## 4.2. Funcionalidades fuera del alcance

No forman parte de este desarrollo:

- Modificación del sistema EDAN.
- Modificación del sistema RIDA.
- Administración del registro de eventos adversos.
- Administración del registro original de daños y necesidades.
- Gestión de solicitudes de ayuda humanitaria que no correspondan al proceso de respuesta inmediata.
- Reemplazo de los sistemas institucionales externos.

La integración con RIDA se limita a la recepción y consulta de los datos necesarios para iniciar el proceso de UMEE.

# 5. ARQUITECTURA TECNOLÓGICA PROPUESTA

Se propone implementar una arquitectura de tipo **monolito modular**, que permita desarrollar los componentes de manera organizada, mantener una lógica de negocio centralizada y facilitar futuras ampliaciones.

Esta arquitectura evita la complejidad inicial de implementar múltiples microservicios, pero mantiene una separación clara entre los módulos funcionales.

## 5.1. Tecnologías propuestas

| Componente | Tecnología |
|---|---|
| Backend | PHP 8.3 o superior |
| Framework | Laravel |
| Frontend | Vue.js |
| Base de datos | PostgreSQL 15 o superior |
| Servidor web | Nginx |
| Sistema operativo | Ubuntu Server 24.04 LTS |
| API | REST API |
| Formato de intercambio | JSON |
| Autenticación | Laravel Sanctum o mecanismo institucional equivalente |
| Documentación API | OpenAPI / Swagger |
| Contenedores | Docker |
| Procesamiento en segundo plano | Laravel Queues |
| Caché y colas opcionales | Redis |
| Almacenamiento documental | Almacenamiento privado de archivos |

Las versiones definitivas deberán establecerse durante la implementación, considerando compatibilidad, soporte y políticas institucionales.

## 5.2. Diagrama general de arquitectura

```mermaid
flowchart TB
    subgraph EXT["SISTEMAS EXTERNOS"]
        EDAN["EDAN"]
        RIDA["RIDA"]
    end

    subgraph FRONT["CAPA DE PRESENTACIÓN"]
        WEB["Aplicación Web Vue.js"]
        USERS["Usuarios institucionales"]
    end

    subgraph BACK["BACKEND UMEE - LARAVEL"]
        API["API REST"]
        AUTH["Autenticación y permisos"]
        WF["Motor de Workflow"]
        SOL["Gestión de solicitudes"]
        REQ["Requerimientos e informes"]
        DOC["Gestión documental"]
        APR["Aprobaciones"]
        INV["Inventario y almacenes"]
        LOG["Logística y transporte"]
        DIS["Distribución"]
        DES["Descargo y cierre"]
        AUD["Auditoría y reportes"]
    end

    subgraph DATA["CAPA DE DATOS"]
        DB[("PostgreSQL")]
        FILES[("Almacenamiento documental")]
    end

    EDAN -. "Origen del contexto" .-> RIDA
    RIDA -->|"Solicitud de respuesta inmediata"| API
    USERS --> WEB
    WEB --> API

    API --> AUTH
    API --> SOL
    API --> WF
    API --> REQ
    API --> DOC
    API --> APR
    API --> INV
    API --> LOG
    API --> DIS
    API --> DES
    API --> AUD

    SOL --> DB
    WF --> DB
    REQ --> DB
    APR --> DB
    INV --> DB
    LOG --> DB
    DIS --> DB
    DES --> DB
    AUD --> DB
    DOC --> FILES
    DOC --> DB
```

# 6. ARQUITECTURA FUNCIONAL POR MÓDULOS

## 6.1. Módulo de recepción de solicitudes

Este módulo permitirá recibir solicitudes de respuesta inmediata provenientes de RIDA.

La solicitud recibida será registrada en UMEE con un identificador interno y una referencia al identificador original de RIDA.

### Información principal

- Identificador interno de solicitud.
- Identificador de solicitud de RIDA.
- Sistema de origen.
- Fecha de recepción.
- Departamento.
- Municipio.
- Localidad o comunidad.
- Descripción de la emergencia.
- Datos generales del requerimiento.
- Documentación adjunta.
- Estado inicial.

### Reglas de negocio

1. Cada solicitud debe tener una referencia única al registro de origen.
2. No se permitirá registrar dos veces la misma solicitud externa.
3. La solicitud deberá pasar por una validación inicial.
4. Se registrará la fecha y hora de recepción.
5. Se conservará la información original recibida.
6. Toda modificación posterior deberá quedar registrada en auditoría.

## 6.2. Módulo de gestión de requerimientos

Permitirá administrar los bienes, artículos, cantidades y necesidades asociados a una solicitud.

### Información de cada requerimiento

- Artículo solicitado.
- Categoría.
- Unidad de medida.
- Cantidad requerida.
- Cantidad aprobada.
- Cantidad disponible.
- Cantidad asignada.
- Observaciones.
- Prioridad.
- Estado del requerimiento.

### Reglas de negocio

- Un requerimiento podrá contener varios artículos.
- Cada artículo deberá estar asociado a un catálogo institucional.
- Las cantidades deberán ser numéricas y mayores que cero.
- Se deberá diferenciar cantidad solicitada, aprobada, reservada y entregada.
- Se permitirá registrar modificaciones justificadas.
- Las modificaciones deberán conservar su historial.

## 6.3. Módulo de informe de necesidades

Permitirá elaborar, registrar y administrar los informes técnicos de necesidades.

El informe deberá estar relacionado con una solicitud de respuesta inmediata y podrá contener varios artículos o requerimientos.

### Información del informe

- Número de informe.
- Solicitud asociada.
- Fecha de elaboración.
- Unidad responsable.
- Responsable de elaboración.
- Descripción de necesidades.
- Detalle de artículos.
- Cantidades.
- Justificación técnica.
- Documentos adjuntos.
- Estado del informe.

### Funcionalidades

- Crear informe.
- Editar borrador.
- Enviar a revisión.
- Registrar observaciones.
- Subsanar observaciones.
- Aprobar o rechazar según atribuciones.
- Generar versión PDF.
- Consultar versiones anteriores.

## 6.4. Módulo de factibilidad departamental

Permitirá registrar la evaluación de factibilidad de atención de la solicitud.

### Información

- Solicitud asociada.
- Departamento.
- Unidad evaluadora.
- Responsable.
- Fecha de evaluación.
- Disponibilidad de recursos.
- Capacidad de atención.
- Condiciones logísticas.
- Evaluación técnica.
- Resultado.
- Observaciones.
- Documentación de respaldo.

### Resultados posibles

- Factible.
- Factible parcialmente.
- No factible.
- Pendiente de información.

Los resultados son propuestos y deberán adecuarse a los criterios institucionales.

## 6.5. Módulo de workflow y gestión de procesos

Este módulo será el núcleo del backend.

Su función será administrar el flujo de trabajo de cada solicitud, controlando las etapas, tareas, responsables, transiciones y decisiones.

### Responsabilidades

- Crear una instancia de proceso para cada solicitud.
- Controlar la etapa actual.
- Asignar tareas a usuarios o unidades.
- Validar permisos.
- Verificar requisitos documentales.
- Registrar observaciones.
- Permitir subsanaciones.
- Controlar aprobaciones.
- Registrar fechas y tiempos de atención.
- Mantener el historial de estados.

### Estados propuestos

| Estado | Descripción |
|---|---|
| RECIBIDA | Solicitud recibida desde RIDA. |
| EN_VALIDACION | Revisión de información inicial. |
| EN_INFORME_NECESIDADES | Elaboración del informe de necesidades. |
| EN_FACTIBILIDAD | Evaluación de factibilidad departamental. |
| EN_REVISION_VICEMINISTRO | Expediente remitido para revisión. |
| EN_AUTORIZACION | Proceso de autorización correspondiente. |
| EN_APROBACION_DGEA | Evaluación o aprobación de DGEA. |
| EN_REVISION_RESPUESTA | Revisión de la Unidad de Respuesta. |
| EN_DISPOSICION_SUMINISTROS | Evaluación y disposición de suministros. |
| EN_SOLICITUD_SALIDA | Elaboración de solicitud de salida de almacén. |
| EN_AUTORIZACION_SALIDA | Revisión y autorización de salida. |
| EN_DESPACHO | Preparación y salida de bienes. |
| EN_ENTREGA_UMEE | Entrega formal a UMEE. |
| EN_DISTRIBUCION | Distribución a unidades militares. |
| EN_DESCARGO | Presentación y revisión del descargo. |
| CERRADA | Proceso finalizado. |
| OBSERVADA | Proceso con observaciones pendientes. |
| RECHAZADA | Proceso rechazado con justificación. |
| ANULADA | Proceso anulado mediante autorización. |

Estos estados son una propuesta técnica. El flujo definitivo deberá validarse con el procedimiento institucional aprobado.

### Diagrama del workflow propuesto

```mermaid
flowchart TD
    A["Recepción de solicitud desde RIDA"]
    B["Validación inicial"]
    C["Elaboración del informe de necesidades"]
    D["Evaluación de factibilidad departamental"]
    E["Remisión del expediente al Viceministro"]
    F["Autorización del Viceministro"]
    G["Aprobación de DGEA"]
    H["Revisión de la Unidad de Respuesta"]
    I["Disposición de suministros y transporte"]
    J["Solicitud de salida de almacén"]
    K["Autorización de salida"]
    L["Salida de bienes"]
    M["Entrega formal a UMEE"]
    N["Distribución a unidades militares"]
    O["Presentación del descargo"]
    P["Validación documental"]
    Q["Cierre del proceso"]

    A --> B --> C --> D --> E --> F --> G --> H --> I --> J --> K --> L --> M --> N --> O --> P --> Q

    B -. "Observaciones" .-> A
    C -. "Subsanación" .-> C
    D -. "Subsanación" .-> D
    F -. "No autorizado" .-> B
    G -. "Observaciones" .-> C
    H -. "Observaciones" .-> C
    P -. "Descargo observado" .-> O
```

El diagrama representa una secuencia de referencia. Las rutas de devolución, rechazo, autorización y subsanación deberán configurarse según las competencias y procedimientos oficiales.

## 6.6. Módulo de aprobaciones y autorizaciones

Este módulo permitirá registrar las decisiones administrativas y técnicas realizadas durante el proceso.

### Funcionalidades

- Registrar aprobación.
- Registrar autorización.
- Registrar rechazo.
- Registrar observación.
- Registrar devolución para subsanación.
- Adjuntar documentación de respaldo.
- Registrar usuario responsable.
- Registrar fecha y hora.
- Consultar historial de decisiones.

### Información de una decisión

- Solicitud.
- Etapa del proceso.
- Tipo de decisión.
- Usuario responsable.
- Unidad responsable.
- Fecha.
- Observación o justificación.
- Documento asociado.
- Resultado.

Una aprobación registrada en el sistema no equivale automáticamente a una firma digital institucional. Cuando se requiera firma digital, deberá integrarse el mecanismo oficialmente autorizado.

## 6.7. Módulo de gestión documental

Permitirá administrar el expediente digital de cada solicitud.

### Tipos de documentos previstos

- Solicitud de respuesta inmediata.
- Informe de necesidades.
- Informe de factibilidad.
- Informes técnicos.
- Notas de remisión.
- Autorizaciones.
- Aprobaciones.
- Solicitudes de salida de almacén.
- Actas de entrega.
- Comprobantes de distribución.
- Documentos de transporte.
- Documentación de descargo.

### Funcionalidades

- Cargar documentos.
- Descargar documentos.
- Clasificar por tipo.
- Relacionar documentos con etapas.
- Registrar versiones.
- Consultar historial.
- Validar documentos obligatorios.
- Restringir acceso por permisos.
- Registrar quién cargó o modificó un documento.

Los documentos deberán almacenarse en un repositorio privado. La base de datos almacenará sus metadatos y la ubicación controlada del archivo.

## 6.8. Módulo de suministros y almacenes

Este módulo permitirá gestionar la disponibilidad, reserva, asignación y salida de los artículos necesarios para atender la solicitud.

### Funcionalidades

- Consultar existencias.
- Consultar disponibilidad.
- Registrar reservas.
- Asignar artículos a una solicitud.
- Generar solicitudes de salida.
- Registrar autorizaciones.
- Registrar salidas de almacén.
- Consultar movimientos.
- Controlar entregas parciales.
- Generar reportes de existencias.

### Estados de los movimientos

- Pendiente.
- Solicitado.
- Autorizado.
- Reservado.
- Despachado.
- Entregado.
- Anulado.
- Revertido.

### Reglas de negocio

1. No se permitirá generar una salida sin autorización válida.
2. Las existencias no podrán ser negativas, salvo que exista una política institucional expresa que establezca otra regla.
3. Cada salida deberá generar un movimiento de inventario.
4. Los movimientos confirmados no deberán eliminarse físicamente.
5. Las correcciones deberán realizarse mediante movimientos de reversión.
6. Se deberá mantener la relación entre solicitud, artículo, almacén y movimiento.
7. Se deberá permitir la entrega parcial cuando corresponda.
8. Se registrarán las cantidades solicitadas, aprobadas, reservadas, despachadas y recibidas.

## 6.9. Módulo de logística y transporte

Permitirá gestionar la planificación y disposición del transporte requerido para movilizar los suministros.

### Información

- Solicitud asociada.
- Tipo de transporte.
- Vehículo.
- Responsable.
- Conductor.
- Fecha de salida.
- Destino.
- Ruta.
- Cantidad transportada.
- Observaciones.
- Documentación de respaldo.

### Funcionalidades

- Registrar requerimiento de transporte.
- Asignar vehículo.
- Registrar responsable.
- Planificar salida.
- Registrar despacho.
- Registrar llegada.
- Registrar incidencias.
- Adjuntar documentación.

## 6.10. Módulo de entrega formal a UMEE

Permitirá registrar la recepción formal de los bienes por parte de UMEE.

### Información de entrega

- Solicitud.
- Almacén de origen.
- Unidad receptora.
- Fecha de entrega.
- Responsable de entrega.
- Responsable de recepción.
- Detalle de artículos.
- Cantidades entregadas.
- Observaciones.
- Acta de entrega.
- Firmas o constancias correspondientes.

La recepción deberá permitir registrar diferencias entre las cantidades despachadas y las efectivamente recibidas.

## 6.11. Módulo de distribución a unidades militares

Permitirá registrar la distribución de los suministros desde UMEE hacia las unidades militares correspondientes.

### Información

- Solicitud asociada.
- Unidad militar receptora.
- Ubicación.
- Responsable de distribución.
- Fecha de distribución.
- Artículos.
- Cantidades.
- Acta o comprobante.
- Observaciones.
- Evidencia documental.

### Funcionalidades

- Registrar unidades militares.
- Asignar suministros.
- Registrar entregas parciales.
- Generar actas.
- Adjuntar comprobantes.
- Registrar recepción.
- Consultar historial de distribución.

## 6.12. Módulo de descargo y cierre

Este módulo permitirá gestionar la documentación que respalda la utilización y distribución de los suministros.

### Documentación prevista

- Actas de entrega.
- Comprobantes de recepción.
- Listados de distribución.
- Informes de ejecución.
- Documentación de respaldo.
- Fotografías u otras evidencias, si corresponde.
- Informe final de descargo.

### Funcionalidades

- Crear expediente de descargo.
- Adjuntar documentos.
- Validar documentos obligatorios.
- Registrar observaciones.
- Solicitar subsanación.
- Aprobar el descargo.
- Generar informe final.
- Cerrar la solicitud.

### Condiciones para el cierre

El proceso podrá cerrarse cuando:

1. Se hayan completado las etapas obligatorias.
2. Se hayan registrado las entregas correspondientes.
3. Se hayan registrado las distribuciones.
4. Se hayan presentado los documentos de descargo requeridos.
5. Se hayan resuelto las observaciones.
6. Se haya registrado la aprobación final correspondiente.

Los requisitos exactos de cierre deberán ser definidos por la institución.

## 6.13. Módulo de auditoría y reportes

Permitirá realizar el seguimiento y control de las operaciones.

### Auditoría

Se registrará:

- Usuario.
- Acción realizada.
- Módulo.
- Registro afectado.
- Fecha y hora.
- Dirección IP, cuando corresponda.
- Datos anteriores.
- Datos posteriores.
- Motivo del cambio, cuando aplique.

### Reportes

- Solicitudes recibidas.
- Solicitudes por departamento.
- Solicitudes por estado.
- Solicitudes pendientes.
- Tiempo de atención por etapa.
- Informes de necesidades.
- Informes de factibilidad.
- Aprobaciones y autorizaciones.
- Suministros asignados.
- Movimientos de almacén.
- Entregas realizadas.
- Distribuciones por unidad militar.
- Descargos pendientes.
- Solicitudes cerradas.

# 7. MODELO DE BASE DE DATOS

Se propone utilizar PostgreSQL como motor de base de datos relacional.

La estructura se organizará en esquemas o dominios funcionales para facilitar el mantenimiento y la separación lógica de la información.

## 7.1. Esquema de seguridad y usuarios

| Tabla | Descripción |
|---|---|
| auth.usuarios | Usuarios del sistema. |
| auth.roles | Roles institucionales. |
| auth.permisos | Permisos por funcionalidad. |
| auth.usuario_roles | Relación usuarios y roles. |
| auth.rol_permisos | Relación roles y permisos. |
| auth.unidades | Unidades institucionales. |
| auth.usuario_unidades | Unidades asignadas a usuarios. |

## 7.2. Esquema de catálogos

| Tabla | Descripción |
|---|---|
| core.departamentos | Departamentos. |
| core.municipios | Municipios. |
| core.localidades | Localidades y comunidades. |
| core.unidades_militares | Unidades militares. |
| core.categorias_articulo | Categorías de artículos. |
| core.articulos | Catálogo de artículos. |
| core.unidades_medida | Unidades de medida. |
| core.tipos_documento | Catálogo de documentos. |
| core.tipos_transporte | Tipos de transporte. |

## 7.3. Esquema de solicitudes

| Tabla | Descripción |
|---|---|
| solicitud.solicitudes | Datos principales de las solicitudes UMEE. |
| solicitud.solicitud_origen | Referencia a la solicitud externa de RIDA. |
| solicitud.requerimientos | Requerimientos asociados. |
| solicitud.requerimiento_detalle | Artículos y cantidades solicitadas. |
| solicitud.informes_necesidad | Informes de necesidades. |
| solicitud.informe_necesidad_detalle | Detalle de artículos y cantidades. |
| solicitud.informes_factibilidad | Informes de factibilidad. |
| solicitud.factibilidad_detalle | Evaluaciones y observaciones. |

## 7.4. Esquema de workflow

| Tabla | Descripción |
|---|---|
| workflow.procesos | Definición de procesos. |
| workflow.etapas | Etapas del proceso. |
| workflow.transiciones | Transiciones permitidas. |
| workflow.instancias | Procesos iniciados por solicitud. |
| workflow.tareas | Tareas asignadas. |
| workflow.decisiones | Decisiones registradas. |
| workflow.historial_estados | Historial de estados. |
| workflow.responsables | Responsables asignados. |

## 7.5. Esquema documental

| Tabla | Descripción |
|---|---|
| documental.expedientes | Expedientes digitales. |
| documental.documentos | Metadatos de documentos. |
| documental.documento_versiones | Versiones de documentos. |
| documental.documento_relaciones | Relaciones entre documentos y procesos. |
| documental.firmas | Información de firmas o constancias. |

## 7.6. Esquema de inventario

| Tabla | Descripción |
|---|---|
| inventario.almacenes | Almacenes institucionales. |
| inventario.ubicaciones | Ubicaciones dentro de almacenes. |
| inventario.existencias | Existencias por artículo y almacén. |
| inventario.reservas | Reservas de artículos. |
| inventario.movimientos | Movimientos de inventario. |
| inventario.movimiento_detalle | Detalle de artículos y cantidades. |
| inventario.solicitudes_salida | Solicitudes de salida. |
| inventario.autorizaciones_salida | Autorizaciones de salida. |
| inventario.salidas | Salidas confirmadas de almacén. |

## 7.7. Esquema de logística

| Tabla | Descripción |
|---|---|
| logistica.disposiciones | Disposiciones de suministros y transporte. |
| logistica.planes_transporte | Planificación de transporte. |
| logistica.vehiculos | Vehículos disponibles. |
| logistica.transportistas | Responsables de transporte. |
| logistica.despachos | Registro de despachos. |

## 7.8. Esquema de distribución

| Tabla | Descripción |
|---|---|
| distribucion.entregas_umee | Entregas formales a UMEE. |
| distribucion.entrega_detalle | Artículos entregados. |
| distribucion.distribuciones | Distribuciones a unidades militares. |
| distribucion.distribucion_detalle | Detalle de artículos distribuidos. |
| distribucion.recepciones | Constancias de recepción. |

## 7.9. Esquema de descargo

| Tabla | Descripción |
|---|---|
| descargo.expedientes | Expedientes de descargo. |
| descargo.documentos | Documentación de descargo. |
| descargo.revisiones | Revisiones documentales. |
| descargo.observaciones | Observaciones realizadas. |
| descargo.aprobaciones | Aprobaciones de descargo. |
| descargo.cierres | Registro de cierre del proceso. |

## 7.10. Esquema de auditoría

| Tabla | Descripción |
|---|---|
| auditoria.eventos | Registro de acciones del sistema. |
| auditoria.cambios | Cambios realizados sobre registros. |
| auditoria.notificaciones | Historial de notificaciones. |

# 8. RELACIONES PRINCIPALES DE LA BASE DE DATOS

Las relaciones principales se estructurarán de la siguiente manera:

- Una solicitud puede contener varios requerimientos.
- Un requerimiento puede contener varios artículos.
- Una solicitud puede tener varios informes de necesidades.
- Una solicitud puede tener varios informes de factibilidad.
- Una solicitud genera una instancia de workflow.
- Una instancia de workflow contiene varias etapas y tareas.
- Una etapa puede tener varias decisiones.
- Una solicitud puede tener un expediente documental.
- Un expediente puede contener varios documentos.
- Un documento puede tener diferentes versiones.
- Una solicitud puede generar varias reservas de inventario.
- Una solicitud puede generar varias solicitudes de salida.
- Una salida puede contener varios artículos.
- Una solicitud puede tener varias entregas.
- Una entrega puede contener varios artículos.
- Una solicitud puede generar varias distribuciones.
- Una distribución puede estar dirigida a una unidad militar.
- Una solicitud puede tener un expediente de descargo.
- Un expediente de descargo puede contener varias revisiones y observaciones.

## 8.1. Diagrama entidad-relación conceptual

```mermaid
erDiagram
    SOLICITUDES ||--o{ REQUERIMIENTOS : contiene
    REQUERIMIENTOS ||--o{ REQUERIMIENTO_DETALLE : incluye
    ARTICULOS ||--o{ REQUERIMIENTO_DETALLE : corresponde

    SOLICITUDES ||--o{ INFORMES_NECESIDAD : genera
    SOLICITUDES ||--o{ INFORMES_FACTIBILIDAD : genera

    SOLICITUDES ||--|| INSTANCIAS_WORKFLOW : inicia
    INSTANCIAS_WORKFLOW ||--o{ TAREAS : contiene
    INSTANCIAS_WORKFLOW ||--o{ HISTORIAL_ESTADOS : registra
    TAREAS ||--o{ DECISIONES : genera

    SOLICITUDES ||--o| EXPEDIENTES : tiene
    EXPEDIENTES ||--o{ DOCUMENTOS : contiene
    DOCUMENTOS ||--o{ DOCUMENTO_VERSIONES : versiona

    SOLICITUDES ||--o{ RESERVAS : genera
    ALMACENES ||--o{ EXISTENCIAS : mantiene
    ARTICULOS ||--o{ EXISTENCIAS : identifica
    SOLICITUDES ||--o{ SOLICITUDES_SALIDA : genera
    SOLICITUDES_SALIDA ||--o| SALIDAS : confirma

    SOLICITUDES ||--o{ ENTREGAS_UMEE : genera
    ENTREGAS_UMEE ||--o{ ENTREGA_DETALLE : incluye

    SOLICITUDES ||--o{ DISTRIBUCIONES : genera
    DISTRIBUCIONES ||--o{ DISTRIBUCION_DETALLE : incluye
    UNIDADES_MILITARES ||--o{ DISTRIBUCIONES : recibe

    SOLICITUDES ||--o| EXPEDIENTES_DESCARGO : tiene
    EXPEDIENTES_DESCARGO ||--o{ REVISIONES_DESCARGO : registra
```

Este modelo es conceptual. Antes de implementar se deberán definir las claves primarias, foráneas, restricciones, cardinalidades y reglas de integridad de cada tabla.

# 9. INTEGRACIÓN CON RIDA

La integración con RIDA tendrá como finalidad recibir la información de las solicitudes de respuesta inmediata que deban ser gestionadas por UMEE.

No se contempla replicar la base de datos de RIDA ni modificar sus procesos internos.

## 9.1. Modelo de integración

```mermaid
sequenceDiagram
    participant R as RIDA
    participant API as API UMEE
    participant DB as PostgreSQL UMEE
    participant WF as Workflow UMEE

    R->>API: Enviar solicitud de respuesta inmediata
    API->>API: Validar autenticación y estructura
    API->>DB: Verificar identificador externo
    DB-->>API: Resultado de validación
    API->>DB: Registrar solicitud UMEE
    API->>WF: Iniciar proceso
    WF->>DB: Registrar etapa inicial
    API-->>R: Confirmación de recepción
```

## 9.2. Datos mínimos de integración

Se propone recibir:

- ID de solicitud en RIDA.
- Fecha de solicitud.
- Tipo de solicitud.
- Descripción.
- Departamento.
- Municipio.
- Localidad.
- Datos del requerimiento.
- Referencias a documentos.
- Información de contacto institucional, cuando corresponda.

El contrato definitivo deberá ser acordado con el equipo responsable de RIDA.

## 9.3. Ejemplo de payload JSON

El siguiente ejemplo es ilustrativo y deberá adecuarse al contrato real de integración:

```json
{
  "sistema_origen": "RIDA",
  "id_solicitud_origen": "RIDA-2026-000125",
  "tipo_solicitud": "RESPUESTA_INMEDIATA",
  "fecha_solicitud": "2026-11-19T10:30:00-04:00",
  "ubicacion": {
    "departamento": "La Paz",
    "municipio": "Municipio de ejemplo",
    "localidad": "Comunidad de ejemplo"
  },
  "descripcion": "Solicitud de respuesta inmediata",
  "requerimientos": [
    {
      "codigo_articulo": "ART-001",
      "nombre": "Artículo de ejemplo",
      "cantidad": 100,
      "unidad_medida": "UNIDAD"
    }
  ],
  "documentos": []
}
```

## 9.4. Respuesta de recepción

```json
{
  "success": true,
  "message": "Solicitud recibida correctamente",
  "data": {
    "id_solicitud_umee": 125,
    "id_solicitud_origen": "RIDA-2026-000125",
    "estado": "RECIBIDA",
    "fecha_recepcion": "2026-11-19T10:35:00-04:00"
  }
}
```

## 9.5. Reglas de integración

- Utilizar HTTPS.
- Implementar autenticación entre sistemas.
- Validar la estructura del mensaje.
- Validar campos obligatorios.
- Evitar duplicidad mediante una restricción única sobre sistema de origen e identificador externo.
- Implementar mecanismos de reintento controlado.
- Registrar errores de integración.
- Mantener trazabilidad de los mensajes recibidos.
- No almacenar credenciales en el código fuente.

# 10. DISEÑO DE API REST

La API será la interfaz principal de comunicación entre el frontend y el backend.

Se propone organizar los endpoints por módulos y utilizar versionado.

Prefijo:

```text
/api/v1/
```

## 10.1. Autenticación

| Método | Endpoint | Descripción |
|---|---|---|
| POST | /auth/login | Iniciar sesión. |
| POST | /auth/logout | Cerrar sesión. |
| GET | /auth/me | Consultar usuario autenticado. |

## 10.2. Solicitudes

| Método | Endpoint | Descripción |
|---|---|---|
| GET | /solicitudes | Listar solicitudes. |
| POST | /solicitudes | Registrar solicitud interna, si corresponde. |
| GET | /solicitudes/{id} | Consultar solicitud. |
| PUT | /solicitudes/{id} | Actualizar datos permitidos. |
| GET | /solicitudes/{id}/historial | Consultar historial. |
| GET | /solicitudes/{id}/requerimientos | Consultar requerimientos. |

## 10.3. Informes de necesidades

| Método | Endpoint | Descripción |
|---|---|---|
| GET | /informes-necesidad | Listar informes. |
| POST | /informes-necesidad | Crear informe. |
| GET | /informes-necesidad/{id} | Consultar informe. |
| PUT | /informes-necesidad/{id} | Actualizar borrador. |
| POST | /informes-necesidad/{id}/enviar | Enviar a revisión. |
| POST | /informes-necesidad/{id}/observar | Registrar observación. |

## 10.4. Factibilidad

| Método | Endpoint | Descripción |
|---|---|---|
| GET | /factibilidades | Listar evaluaciones. |
| POST | /factibilidades | Registrar evaluación. |
| GET | /factibilidades/{id} | Consultar evaluación. |
| POST | /factibilidades/{id}/resolver | Registrar resultado. |

## 10.5. Workflow

| Método | Endpoint | Descripción |
|---|---|---|
| GET | /workflow/solicitudes/{id} | Consultar proceso. |
| GET | /workflow/solicitudes/{id}/tareas | Consultar tareas. |
| POST | /workflow/tareas/{id}/asignar | Asignar tarea. |
| POST | /workflow/tareas/{id}/completar | Completar tarea. |
| POST | /workflow/tareas/{id}/observar | Registrar observación. |
| POST | /workflow/tareas/{id}/aprobar | Aprobar etapa. |
| POST | /workflow/tareas/{id}/rechazar | Rechazar etapa. |

## 10.6. Documentos

| Método | Endpoint | Descripción |
|---|---|---|
| GET | /documentos | Listar documentos. |
| POST | /documentos | Cargar documento. |
| GET | /documentos/{id} | Consultar metadatos. |
| GET | /documentos/{id}/descargar | Descargar documento. |
| POST | /documentos/{id}/versiones | Crear versión. |

## 10.7. Inventario

| Método | Endpoint | Descripción |
|---|---|---|
| GET | /almacenes | Listar almacenes. |
| GET | /almacenes/{id}/existencias | Consultar existencias. |
| POST | /reservas | Crear reserva. |
| GET | /reservas | Listar reservas. |
| POST | /solicitudes-salida | Crear solicitud de salida. |
| POST | /solicitudes-salida/{id}/autorizar | Autorizar salida. |
| POST | /salidas | Confirmar salida. |
| GET | /movimientos | Consultar movimientos. |

## 10.8. Logística y distribución

| Método | Endpoint | Descripción |
|---|---|---|
| POST | /transportes | Registrar transporte. |
| GET | /transportes | Consultar transportes. |
| POST | /entregas-umee | Registrar entrega. |
| GET | /entregas-umee | Consultar entregas. |
| POST | /distribuciones | Registrar distribución. |
| GET | /distribuciones | Consultar distribuciones. |
| POST | /distribuciones/{id}/recepcion | Registrar recepción. |

## 10.9. Descargo

| Método | Endpoint | Descripción |
|---|---|---|
| GET | /descargos | Listar expedientes. |
| POST | /descargos | Crear expediente. |
| GET | /descargos/{id} | Consultar expediente. |
| POST | /descargos/{id}/documentos | Adjuntar documentación. |
| POST | /descargos/{id}/observar | Registrar observaciones. |
| POST | /descargos/{id}/aprobar | Aprobar descargo. |
| POST | /descargos/{id}/cerrar | Cerrar proceso. |

Los endpoints son una propuesta inicial. La implementación deberá definir los contratos de entrada y salida, códigos HTTP, validaciones, políticas de autorización y respuestas de error.

# 11. ROLES Y PERMISOS

El sistema deberá implementar control de acceso basado en roles (RBAC).

Los roles siguientes son referenciales. No representan una asignación definitiva de competencias institucionales.

| Rol propuesto | Responsabilidad funcional |
|---|---|
| Administrador del sistema | Configuración, usuarios y catálogos. |
| Responsable de recepción | Recepción y validación inicial. |
| Responsable técnico | Elaboración y revisión de informes. |
| Responsable departamental | Evaluación de factibilidad. |
| Usuario de revisión | Revisión de expedientes. |
| Autoridad autorizadora | Registro de decisiones dentro de sus atribuciones. |
| Responsable de suministros | Disposición y asignación de suministros. |
| Responsable de almacén | Reservas y movimientos de inventario. |
| Responsable de logística | Transporte y despacho. |
| Responsable UMEE | Recepción y control de distribución. |
| Responsable de distribución | Entrega a unidades militares. |
| Responsable de descargo | Revisión y presentación de descargos. |
| Auditor | Consulta de registros e historial. |

## 11.1. Principios de permisos

- Cada usuario tendrá uno o varios roles.
- Los roles determinarán las operaciones permitidas.
- Las decisiones estarán restringidas a usuarios autorizados.
- Se deberá validar la unidad organizacional asignada.
- Las acciones sensibles deberán registrarse en auditoría.
- El acceso a documentos estará sujeto a permisos.

# 12. REGLAS DE NEGOCIO TRANSVERSALES

El backend deberá centralizar las reglas de negocio para evitar que sean implementadas de manera independiente en el frontend.

## 12.1. Integridad de solicitudes

- Una solicitud debe tener un identificador único.
- La referencia externa no debe duplicarse.
- Una solicitud debe mantener su historial.
- Los cambios sensibles deben estar justificados.

## 12.2. Control de workflow

- No se permitirá avanzar a una etapa si no se cumplen sus requisitos.
- Las transiciones deberán estar definidas.
- Las decisiones deberán ser realizadas por usuarios autorizados.
- Las observaciones deberán indicar el motivo.
- Toda devolución deberá conservar el historial.
- El cierre deberá validar los requisitos obligatorios.

## 12.3. Control documental

- Los documentos deben estar relacionados con una solicitud.
- Se deberá conservar el historial de versiones.
- Los documentos obligatorios deberán validarse por etapa.
- Los archivos deberán almacenarse de forma privada.
- Se deberán restringir las descargas según los permisos.

## 12.4. Control de inventario

- Las salidas deberán estar autorizadas.
- Las cantidades deberán validarse.
- Cada movimiento deberá quedar registrado.
- Las correcciones deberán conservar trazabilidad.
- Las reservas deberán evitar comprometer dos veces la misma existencia disponible.

## 12.5. Control de distribución

- Cada entrega deberá estar asociada a una solicitud.
- Cada distribución deberá identificar la unidad receptora.
- Se deberán registrar cantidades efectivamente entregadas.
- Las diferencias deberán documentarse.
- Se deberá conservar la constancia de recepción.

# 13. SEGURIDAD DEL SISTEMA

La seguridad deberá contemplarse desde el diseño.

## 13.1. Autenticación

- Autenticación de usuarios.
- Gestión segura de sesiones o tokens.
- Políticas de contraseñas.
- Cierre de sesiones.
- Protección contra intentos reiterados de acceso.

## 13.2. Autorización

- Control por roles y permisos.
- Validación de permisos en backend.
- Restricción de operaciones sensibles.
- Separación de funciones.
- Control de acceso por unidad organizacional.

## 13.3. Protección de información

- HTTPS obligatorio.
- Cifrado de credenciales.
- Validación de archivos.
- Restricción de tipos y tamaños de archivos.
- Almacenamiento privado de documentos.
- Protección contra inyección SQL.
- Protección contra ataques de tipo CSRF y XSS, según el mecanismo de autenticación utilizado.

## 13.4. Auditoría

Se deberán registrar las operaciones relevantes, especialmente:

- Cambios de estado.
- Aprobaciones.
- Autorizaciones.
- Rechazos.
- Modificaciones de requerimientos.
- Movimientos de inventario.
- Entregas.
- Distribuciones.
- Cierres.

# 14. INFRAESTRUCTURA Y DESPLIEGUE

Se propone desplegar el backend en un servidor institucional con Ubuntu Server 24.04 LTS.

## 14.1. Componentes de infraestructura

| Componente | Función |
|---|---|
| Nginx | Servidor web y proxy inverso. |
| PHP-FPM | Ejecución de Laravel. |
| Laravel | Lógica de negocio y API. |
| PostgreSQL | Persistencia de datos. |
| Redis | Caché y colas, si se requiere. |
| Docker | Gestión de contenedores. |
| Almacenamiento privado | Archivos y documentos. |
| Servicio de respaldos | Copias de seguridad. |

## 14.2. Diagrama de despliegue

```mermaid
flowchart TB
    CLIENT["Usuarios institucionales"]
    RIDA["Sistema RIDA"]

    subgraph SERVER["SERVIDOR UMEE - UBUNTU SERVER 24.04"]
        NGINX["Nginx"]
        PHP["PHP-FPM"]
        LARAVEL["Laravel API"]
        REDIS["Redis opcional"]
        DB[("PostgreSQL")]
        STORAGE[("Repositorio documental")]
        BACKUP["Servicio de respaldos"]
    end

    CLIENT --> NGINX
    RIDA --> NGINX
    NGINX --> PHP
    PHP --> LARAVEL
    LARAVEL --> DB
    LARAVEL --> STORAGE
    LARAVEL --> REDIS
    DB --> BACKUP
    STORAGE --> BACKUP
```

## 14.3. Ambientes

Se recomienda disponer de los siguientes ambientes:

- Desarrollo.
- Pruebas.
- Producción.

Cada ambiente deberá manejar sus propias variables de configuración y credenciales.

# 15. RESPALDO Y RECUPERACIÓN

El sistema deberá implementar una estrategia de respaldo que contemple:

- Copias de seguridad de PostgreSQL.
- Copias de documentos.
- Respaldo de configuraciones.
- Verificación periódica de integridad.
- Almacenamiento separado de los respaldos.
- Pruebas de restauración.
- Definición de períodos de retención.

Los períodos de respaldo y recuperación deberán establecerse de acuerdo con las políticas institucionales.

# 16. PRUEBAS Y VALIDACIÓN

Se deberán realizar pruebas en los diferentes niveles de la aplicación.

## 16.1. Pruebas unitarias

Validarán las funciones individuales del backend.

Ejemplos:

- Registro de solicitudes.
- Validación de requerimientos.
- Cálculo de cantidades.
- Validación de permisos.
- Cambios de estado.
- Registro de movimientos.

## 16.2. Pruebas de integración

Validarán la comunicación entre módulos.

Ejemplos:

- Recepción de solicitud desde RIDA.
- Inicio automático del workflow.
- Relación entre solicitud y expediente.
- Integración entre inventario y salidas.
- Integración entre entregas y descargos.

## 16.3. Pruebas funcionales

Validarán el comportamiento del sistema desde la perspectiva del usuario.

Ejemplos:

- Crear una solicitud.
- Elaborar un informe.
- Registrar factibilidad.
- Aprobar una etapa.
- Solicitar salida de almacén.
- Registrar entrega.
- Registrar distribución.
- Presentar descargo.
- Cerrar una solicitud.

## 16.4. Pruebas de seguridad

Se deberán evaluar:

- Autenticación.
- Autorización.
- Acceso no permitido.
- Validación de archivos.
- Protección de datos.
- Auditoría.
- Seguridad de la API.

## 16.5. Pruebas de aceptación

Se realizarán con usuarios institucionales para validar que el sistema cumpla con los procedimientos y competencias definidos.

# 17. INDICADORES DE SEGUIMIENTO

El sistema podrá generar indicadores que permitan evaluar la gestión de las solicitudes.

| Indicador | Descripción |
|---|---|
| Solicitudes recibidas | Total de solicitudes registradas. |
| Solicitudes atendidas | Solicitudes que completaron el proceso. |
| Solicitudes pendientes | Solicitudes que continúan en gestión. |
| Tiempo de recepción | Tiempo entre envío y recepción en UMEE. |
| Tiempo de evaluación | Tiempo empleado en informes y factibilidad. |
| Tiempo de autorización | Tiempo transcurrido en etapas de autorización. |
| Tiempo de despacho | Tiempo entre autorización y salida de almacén. |
| Tiempo de distribución | Tiempo entre entrega a UMEE y distribución. |
| Descargos pendientes | Expedientes que aún no fueron cerrados. |
| Porcentaje de cierre | Proporción de solicitudes cerradas respecto al total. |

Los indicadores deberán calcularse considerando fechas y reglas de medición definidas institucionalmente.

# 18. CONSIDERACIONES PARA LA IMPLEMENTACIÓN

La implementación deberá realizarse de forma progresiva.

## Fase 1. Levantamiento y validación del proceso

- Confirmar el flujo institucional.
- Identificar responsables.
- Identificar atribuciones de aprobación.
- Definir documentos obligatorios.
- Validar estados y transiciones.
- Definir reglas de negocio.

## Fase 2. Diseño de base de datos

- Definir entidades.
- Establecer relaciones.
- Definir claves primarias y foráneas.
- Establecer restricciones.
- Diseñar índices.
- Validar el modelo con los responsables institucionales.

## Fase 3. Desarrollo del backend

- Configurar Laravel.
- Implementar autenticación.
- Implementar roles y permisos.
- Desarrollar módulos funcionales.
- Implementar workflow.
- Implementar gestión documental.
- Implementar inventario y distribución.
- Implementar descargo.

## Fase 4. Integración con RIDA

- Definir contrato de integración.
- Implementar endpoint de recepción.
- Configurar autenticación entre sistemas.
- Implementar validaciones.
- Realizar pruebas de integración.

## Fase 5. Desarrollo del frontend

- Construir panel principal.
- Implementar bandejas de tareas.
- Desarrollar formularios.
- Implementar visualización del workflow.
- Implementar gestión documental.
- Implementar reportes.

## Fase 6. Pruebas y puesta en producción

- Ejecutar pruebas unitarias.
- Ejecutar pruebas de integración.
- Ejecutar pruebas funcionales.
- Ejecutar pruebas de seguridad.
- Realizar validación institucional.
- Capacitar usuarios.
- Desplegar en producción.

# 19. ASPECTOS PENDIENTES DE VALIDACIÓN INSTITUCIONAL

Antes de iniciar el desarrollo definitivo deberán confirmarse los siguientes puntos:

1. La denominación oficial de las unidades y autoridades que intervienen.
2. El orden exacto de las etapas del procedimiento.
3. Las atribuciones de revisión, aprobación y autorización.
4. Los responsables de elaborar el informe de necesidades.
5. Los responsables de elaborar y aprobar la factibilidad.
6. Los documentos obligatorios en cada etapa.
7. Los criterios de priorización de solicitudes.
8. Las condiciones para declarar una solicitud factible o no factible.
9. Las reglas para la disposición de suministros.
10. Las competencias de los responsables de almacén.
11. Las condiciones para autorizar salidas.
12. La posibilidad de realizar entregas parciales.
13. Los procedimientos de transporte y recepción.
14. Las unidades militares que pueden recibir suministros.
15. Los documentos obligatorios para el descargo.
16. Las condiciones para aprobar el descargo.
17. Los mecanismos de firma y autorización institucional.
18. Los tiempos máximos de atención.
19. Los períodos de conservación documental.
20. El contrato técnico de integración con RIDA.

# 20. CONCLUSIÓN

La arquitectura propuesta establece una base técnica para desarrollar el Sistema de Gestión de Solicitudes de Respuesta Inmediata de la UMEE.

La solución contempla un backend modular que centraliza la administración de solicitudes, requerimientos, informes, factibilidad, workflow, aprobaciones, documentos, suministros, almacenes, logística, distribución y descargo.

La implementación permitirá mantener la trazabilidad integral de cada solicitud, conocer su estado, identificar a los responsables de cada etapa y disponer de información organizada para el seguimiento y control institucional.

La integración con RIDA permitirá recibir las solicitudes de respuesta inmediata sin modificar los sistemas externos, manteniendo la separación de responsabilidades entre las plataformas.

Finalmente, el flujo de trabajo, los roles, las competencias y las reglas de negocio deberán validarse con las unidades institucionales correspondientes antes de iniciar el desarrollo definitivo, de manera que el sistema refleje fielmente el procedimiento oficial de la UMEE.

---

**FIN DEL DOCUMENTO**