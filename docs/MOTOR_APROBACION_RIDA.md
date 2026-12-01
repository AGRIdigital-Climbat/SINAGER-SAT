# Motor de aprobación RIDA — híbrido (guía de uso web)

## 1. Concepto

Un **núcleo común** ejecuta la aprobación para todos los botones:

- crear filas por nivel
- aprobar / devolver secuencialmente
- derivar `estado_global`
- sincronizar `etapa` de `rida.solicitud`
- registrar bitácora
- validar rol, alcance y observación

Cada botón solo declara su **workflow** (niveles, roles, alcance, etapas, gate).

Workflows iniciales:

- `RESPUESTA_INMEDIATA`
- `AYUDA_HUMANITARIA`
- `REHABILITACION_INSUMOS`

El motor **solo aprueba**. No calcula kits, no calcula necesidades y no genera dispatch/acta.

---

## 2. Endpoints

Base: `/api/v2/rida/{motor}`

Motores válidos:

- `respuesta-inmediata`
- `ayuda-humanitaria`
- `rehabilitacion-insumos`

### 2.1 Iniciar motor

```http
POST /api/v2/rida/{motor}/expedientes/{id_solicitud}/iniciar
```

Requisitos:

- solicitud en etapa `ENVIADA`
- scope del usuario

Respuesta:

```json
{
  "success": true,
  "message": "Motor iniciado",
  "data": {
    "id_solicitud": 105,
    "motor": "AYUDA_HUMANITARIA",
    "etapa": "EN_APROBACION",
    "cadena": ["evaluacion", "determinacion", "..."],
    "estado_global": "EVALUACION",
    "aprobaciones": {
      "evaluacion": {
        "nivel": "evaluacion",
        "orden": 1,
        "estado": "pendiente",
        "observacion": null,
        "por": null,
        "fecha": null,
        "roles": [3, 9],
        "alcance": "nacional",
        "puede_aprobar": true,
        "puede_devolver": false,
        "es_mio": true
      }
    }
  }
}
```

### 2.2 Obtener aprobación

```http
GET /api/v2/rida/{motor}/expedientes/{id_solicitud}/aprobacion
```

### 2.3 Aprobar o devolver

```http
PUT /api/v2/rida/{motor}/expedientes/{id_solicitud}/aprobacion/{nivel}
Content-Type: application/json
```

Body:

```json
{
  "aprobado": true,
  "observacion": "ok"
}
```

Devolver:

```json
{
  "aprobado": false,
  "observacion": "Motivo con al menos 10 caracteres"
}
```

### 2.4 Rechazar

```http
POST /api/v2/rida/{motor}/expedientes/{id_solicitud}/rechazar
Content-Type: application/json
```

Body:

```json
{
  "aprobado": false,
  "observacion": "Motivo del rechazo"
}
```

---

## 3. Tipos de respuesta

### `WorkflowAprobacionResponse`

```json
{
  "id_solicitud": 105,
  "motor": "AYUDA_HUMANITARIA",
  "etapa": "EN_APROBACION",
  "cadena": ["evaluacion", "determinacion", "autorizacion", "almacen", "despacho", "entrega", "cierre"],
  "estado_global": "EVALUACION",
  "aprobaciones": {
    "evaluacion": {
      "nivel": "evaluacion",
      "orden": 1,
      "estado": "pendiente",
      "observacion": null,
      "por": null,
      "fecha": null,
      "roles": [3, 9],
      "alcance": "nacional",
      "puede_aprobar": true,
      "puede_devolver": false,
      "es_mio": true
    }
  }
}
```

Estados por nivel:

- `pendiente`
- `aprobado`
- `observado`
- `espera_correccion`

`estado_global` derivado:

- primer `observado` → `OBSERVADA`
- primer no aprobado → badge del nivel
- todos aprobados → `CERRADA`

---

## 4. Uso típico

1. Crear solicitud:

```http
POST /api/v2/rida/solicitudes
```

2. Iniciar motor:

```http
POST /api/v2/rida/ayuda-humanitaria/expedientes/{id}/iniciar
```

3. Aprobar nivel:

```http
PUT /api/v2/rida/ayuda-humanitaria/expedientes/{id}/aprobacion/evaluacion
```

4. Devolver:

```http
PUT /api/v2/rida/ayuda-humanitaria/expedientes/{id}/aprobacion/determinacion
```

5. Rechazar:

```http
POST /api/v2/rida/ayuda-humanitaria/expedientes/{id}/rechazar
```

---

## 5. Personalización

El superadmin (roles 1/2) puede reconfigurar workflows.

Tablas:

- `rida.workflow_definicion`
- `rida.workflow_nivel`
- `rida.workflow_aprobacion`

Campos personalizables por nivel:

- `nivel`
- `orden`
- `roles`
- `alcance`
- `etapa_exigida`
- `etapa_resultante`
- `gate_code`

Ejemplo: crear motor con 4 niveles.

```sql
INSERT INTO rida.workflow_definicion (codigo, nombre, id_modalidad)
VALUES ('MOTOR_RAPIDO', 'Motor rápido', 2);

INSERT INTO rida.workflow_nivel (id_workflow, nivel, orden, roles, alcance, etapa_exigida, etapa_resultante)
SELECT id_workflow, 'validacion', 1, ARRAY[9], 'departamental', 'EN_APROBACION', 'EN_APROBACION'
FROM rida.workflow_definicion WHERE codigo='MOTOR_RAPIDO';
```

---

## 6. Observaciones

- El campo de observación en rechazo/devolución es `observacion` en `workflow_aprobacion`.
- Bitácora registra `observaciones`.
- Documentos se gestionan por `rida/solicitudes/{id}/documentos`.
- Desde v2.79.0, los `gate_code` se validan en el motor para los casos críticos
  (`checklist_instancia_1`, `calculo_operativo`, `orden_despacho`,
  `despacho_registrado`, `acta_recepcion`, `pecosa_creada`, `carpeta_descargo`,
  `necesidades_persistidas`, `requerimiento_umee`, `factibilidad_umee`). Los
  roles 1/2 pueden saltar el gate por supervisión.
- UMEE ahora tiene puente operativo:
  `POST /api/v2/rida/umee/expedientes/{id}/enviar`, que valida checklist y
  inicia `RESPUESTA_INMEDIATA`.
- Rehabilitación e insumos tiene endpoints operativos:
  `GET .../expedientes/{id}/operacion`, `POST .../pecosa`,
  `POST .../maquinaria`, `POST .../entrega-municipio`, `POST .../descargo`.
- EDAN no se modificó.

---

## 7. Bandeja de procesos y seguimiento

Base: `/api/v2/rida/procesos` (tag Swagger: `RIDA > Procesos (bandeja)`).

### 7.1 Bandeja unificada

```http
GET /api/v2/rida/procesos
GET /api/v2/rida/procesos/panel
GET /api/v2/rida/procesos/mis-pendientes
```

`/panel` es la vista recomendada para el tablero operativo: totales por evento,
pendientes reales, bloqueados y acciones recomendadas. `/mis-pendientes` solo
devuelve `ACCIONABLE`, `BLOQUEADO` u `OBSERVADO`; ya no incluye `POR_INICIAR`.

Filtros principales: `motor`, `estado`, `vista`, `id_modalidad`, `id_evento_rida`, `id_municipio`, `id_departamento`, `etapa`, `q`, `skip`, `limit`, `todos`.

`vista` acepta: `todas`, `pendientes`, `bloqueados`, `por_iniciar`, `seguimiento`, `historial`.

Campos clave de `ProcesoBandejaResponse`:

- `motor`, `nombre_motor`
- `etapa`, `estado_global`
- `categoria`, `accion`, `faltante`
- `nivel_actual`
- `roles_responsables`
- `asignado_id`, `asignado_nombre`
- `dias_en_estado`
- `fecha_ultimo_evento`
- `documentos_total`, `documentos_validos`, `ultimo_documento`
- `tiene_motor`, `motor_iniciado`, `puede_iniciar`

`mis-pendientes` devuelve solo procesos que requieren atención del rol del usuario
(`ACCIONABLE`, `BLOQUEADO` u `OBSERVADO`), con scope geográfico real.

### 7.2 Detalle y seguimiento

```http
GET /api/v2/rida/procesos/{id_solicitud}
GET /api/v2/rida/procesos/{id_solicitud}/seguimiento
```

`ProcesoSeguimientoResponse` incluye:

- resumen del proceso (`estado_global`, `nivel_actual`, `dias_en_estado`)
- `niveles`: cadena completa con estado, rol, alcance, `puede_aprobar`, `puede_devolver`
- `documentos`: documentos de la solicitud
- `timeline`: eventos de `rida.bitacora` ordenados por fecha
- `proximo_paso`: siguiente nivel esperado

### 7.3 Bitácora enriquecida

`GET /api/v2/rida/solicitudes/{id_solicitud}/bitacora` y el seguimiento usan los campos:

- `motor`, `id_workflow`, `nivel`
- `tipo_evento`
- `metadata`
- `usuario_nombre`, `usuario_rol_nombre`

La bitácora registra motor, aprobaciones, devoluciones, rechazos, documentos y acciones operativas de ayuda humanitaria.

### 7.4 Uso típico

1. Crear solicitud: `POST /api/v2/rida/solicitudes`
2. Iniciar motor correspondiente.
3. Consultar bandeja: `GET /api/v2/rida/procesos` o `mis-pendientes`.
4. Revisar seguimiento: `GET /api/v2/rida/procesos/{id}/seguimiento`.
5. Aprobar/devolver/rechazar por motor.
6. Subir documentos y verificar eventos en la bitácora.

---

## 8. Revisión final de APIs RIDA (v2, working tree)

Correcciones aplicadas:

- `estado_global` ahora refleja `RECHAZADA` y `CERRADA` en solicitudes y procesos.
- `GET /api/v2/rida/procesos/mis-pendientes` excluye procesos terminales.
- `GET /api/v2/rida/procesos?estado=RECHAZADA` funciona correctamente.
- `POST /api/v2/rida/solicitudes/{id}/rechazar` delega al motor correspondiente cuando existe workflow.
- Bitácora de documentos registra eventos con `id_usuario` nullable.

Cuándo usar:

- Usar `estado_global` para badges y filtros de bandeja.
- Usar `mis-pendientes` solo para trabajo accionable; no incluye rechazados/cerrados.
- Usar el rechazo por motor (`/api/v2/rida/{motor}/expedientes/{id}/rechazar`) cuando el flujo ya inició el motor.
- Usar el rechazo legacy de solicitudes solo como compatibilidad; ahora delega al motor.
- Consultar `seguimiento` para auditoría completa, incluyendo documentos.

---

## 9. Reportes OND sobre RIDA

Base: `/api/v2/ond/rida/*` (tag Swagger: `OND > Reportes`).

Endpoints:

- `GET /ond/rida/kpi`: KPI consolidado.
- `GET /ond/rida/solicitudes`: reporte paginado de solicitudes RIDA.
- `GET /ond/rida/procesos`: resumen por motor/etapa/estado global.
- `GET /ond/rida/stock`: stock por almacén/artículo/lote.
- `GET /ond/rida/cobertura`: familias registradas vs atendidas por municipio/departamento.
- `GET /ond/rida/trazabilidad`: trazabilidad de familias registradas vs atendidas.
- `GET /ond/rida/beneficiarios`: familias beneficiarias con personas, jefe, geo y apoyos.
- `GET /ond/rida/apoyos?agrupar_por=familia|persona|comunidad|municipio|departamento`: cantidad de apoyos.
- `GET /ond/rida/evidencias`: entregas por familia con cumplimiento de foto obligatoria (v2.77.0).
- `GET /ond/rida/offline-sync`: estado de sincronización de evidencias offline por dispositivo/status (v2.77.0).
- `GET /ond/rida/rehabilitacion`: PECOSAs y entregas de rehabilitación e insumos (v2.78.0).
- `GET /ond/rida/operacion`: resumen operativo por municipio/motor con PECOSAs, evidencia, maquinaria y actas (v2.79.0).
- `GET /ond/rida/maquinaria`: control simple de maquinaria de rehabilitación (v2.79.0).
- `GET /ond/rida/donantes` y `GET /ond/rida/apoyos-externos`: apoyo externo/donantes.

Filtros comunes:

- `desde`, `hasta`
- `id_departamento`, `id_municipio`
- `id_tipo_evento`
- `id_modalidad`
- `motor`
- `etapa`
- `incluir_historico`
- `limit`, `skip`, `todos`
- `agrupar_por` (solo apoyos)

Notas:

- Solo lectura.
- KPI, cobertura, trazabilidad, solicitudes y procesos filtran por fecha del evento.
- Apoyos filtran por fecha de entrega.
- `mis-pendientes` y bandeja RIDA siguen en `/api/v2/rida/procesos`.

---

## 10. Rol DGPR y nivel `dgpr` en rehabilitación (v2.76.0)

Desde v2.76.0 existe el rol nacional **DGPR** (`Dirección General de Prevención y
Reconstrucción`) para el workflow `REHABILITACION_INSUMOS`.

Rol creado:

| id | nombre | permisos | uso |
|---:|---|---|---|
| 19 | `DGPR` | `RIDA:CREATE`, `RIDA:READ`, `RIDA:UPDATE` | Visado nacional de rehabilitación e insumos |

Cadena observada en `REHABILITACION_INSUMOS`:

```text
validacion → viceministro → dgpr → revision → suministro → despacho → entrega → descargo
```

Roles:

```json
{
  "validacion": [9],
  "viceministro": [15],
  "dgpr": [19],
  "revision": [15],
  "suministro": [17],
  "despacho": [9],
  "entrega": [6],
  "descargo": [3, 9]
}
```

Endpoints afectados (leen la cadena desde `rida.workflow_nivel`):

```http
POST /api/v2/rida/rehabilitacion-insumos/expedientes/{id_solicitud}/iniciar
GET  /api/v2/rida/rehabilitacion-insumos/expedientes/{id_solicitud}/aprobacion
PUT  /api/v2/rida/rehabilitacion-insumos/expedientes/{id_solicitud}/aprobacion/dgpr
```

Importante:

- El nivel anterior `dgea` ya no pertenece a `REHABILITACION_INSUMOS`; usar `dgpr`.
- El rol `16 DGEA` se conserva en BD y sigue apareciendo en `RESPUESTA_INMEDIATA.autorizacion`.
- Este cambio no asigna usuarios al rol 19; se hace luego por la API de usuarios.

## 11. Operatividad v2.79.0

- **Stock**: la PECOSA nace `GENERADA` y solo descuenta stock al llamar
  `POST /api/v2/almacenes/salidas/{id_entrega}/despachar`.
- **AH**: `/orden-despacho` usa almacenes y es idempotente; `/despachar` ejecuta
  el movimiento real de stock.
- **UMEE**: nuevo `POST /api/v2/rida/umee/expedientes/{id}/enviar` para que el
  expediente UMEE entre al motor `RESPUESTA_INMEDIATA`.
- **Rehab**: nuevos endpoints de operación para PECOSA, maquinaria simple,
  entrega municipio y descargo.
- **Gates**: `gate_code` ya condiciona varios niveles en `motor_aprobacion`;
  roles 1/2 pueden saltar por supervisión.

## 12. Flujo operativo por botón (guía web)

Esta sección describe **cómo debería comportarse cada botón principal de RIDA**
en la web: qué secuencia sigue, qué API llama, qué valida y qué debería ver el
usuario. No es solo el motor de aprobación: incluye AH, UMEE, Rehabilitación,
Almacenes, Bandeja y OND.

Las **3 modalidades operativas** de este alcance son:

1. `AYUDA_HUMANITARIA`
2. `RESPUESTA_RAPIDA_UMEE`
3. `REHABILITACION_INSUMOS`

Almacenes, Bandeja y OND no son modalidades adicionales; son **módulos de soporte**
que consumen o muestran la información de esas 3 modalidades. `REHABILITACION_RECONSTRUCCION`
queda excluida por decisión.

### 12.1 Mapa global de botones

```mermaid
flowchart LR
    EDAN["EDAN aprobado"] --> EVENTO["Evento RIDA"]
    EVENTO --> EMP["Empadronamiento"]
    EMP --> NEC["Necesidades"]
    NEC --> SOL["Solicitud"]
    SOL --> AH["Botón: Ayuda Humanitaria"]
    SOL --> UMEE["Botón: Respuesta Rápida UMEE"]
    SOL --> REH["Botón: Rehabilitación e Insumos"]
    AH --> ALM["Almacenes / PECOSA"]
    UMEE --> ALM
    REH --> ALM
    REH --> MAQ["Maquinaria simple"]
    ALM --> EVID["Entrega + foto/evidencia"]
    EVID --> CIERRE["Cierre / descargo"]
    CIERRE --> OND["OND / reporte"]
```

> La Reconstrucción (`REHABILITACION_RECONSTRUCCION`) está **fuera del alcance
> operativo** y queda inactiva en catálogos.

---

### 12.2 Botón: Ayuda Humanitaria

**Objetivo.** Atender familias damnificadas con kits/artículos desde almacenes,
de modo trazable y con respaldo visual mínimo de entrega.

```mermaid
stateDiagram-v2
    [*] --> ENVIADA: Crear solicitud AH
    ENVIADA --> EN_APROBACION: Iniciar motor
    EN_APROBACION --> EN_APROBACION: Evaluación / determinación
    EN_APROBACION --> APROBADA: Autorizar
    APROBADA --> AUTORIZADA: Orden / PECOSA GENERADA
    AUTORIZADA --> DESPACHADA: Despachar y descontar stock
    DESPACHADA --> ENTREGADA: Entregas por familia + foto
    ENTREGADA --> CERRADA: Acta opcional + cerrar
    CERRADA --> [*]
    ENVIADA --> RECHAZADA: Rechazar
    EN_APROBACION --> RECHAZADA: Rechazar
```

**Roles clave**

| Paso | Roles |
|---|---:|
| Iniciar motor | 1, 2, 6, 7, 9 |
| Evaluación / determinación | 3, 9 |
| Autorizar | 3, 9 |
| Orden / almacén | 14, 3, 9 |
| Despacho | 14, 9 |
| Entrega | 6, 3, 9 |
| Cierre | 3, 9 |

**Endpoint catálogo de cadena AH**

```bash
curl "$BASE/ayuda-humanitaria/aprobacion/cadena" \
  -H "Authorization: Bearer $TOKEN"
```

Devuelve los niveles del workflow real con roles, alcance, etapas y gate:

```json
{
  "motor": "AYUDA_HUMANITARIA",
  "niveles": [
    {"codigo": "almacen", "roles": [14, 3, 9], "gate_code": "orden_despacho"}
  ]
}
```

**Secuencia API recomendada**

Base: `BASE=http://localhost:8000/api/v2`

```bash
export TOKEN=...
BASE=http://localhost:8000/api/v2
ID=106  # ejemplo AH
```

1. **Iniciar motor desde la bandeja**

```bash
curl -X POST "$BASE/rida/procesos/$ID/iniciar" \
  -H "Authorization: Bearer $TOKEN"
```

Resultado esperado:

```json
{
  "etapa": "EN_APROBACION",
  "cadena": [
    "evaluacion",
    "determinacion",
    "autorizacion",
    "almacen",
    "despacho",
    "entrega",
    "cierre"
  ],
  "estado_global": "EVALUACION"
}
```

2. **Registrar evaluación nacional**

```bash
curl -X POST "$BASE/ayuda-humanitaria/expedientes/$ID/evaluacion" \
  -H "Authorization: Bearer $TOKEN" \
  -H "Content-Type: application/json" \
  -d '{"observaciones":"Evaluación técnica completada"}'
```

3. **Previsualizar cálculo de kits**

```bash
curl -X POST "$BASE/ayuda-humanitaria/calculos" \
  -H "Authorization: Bearer $TOKEN" \
  -H "Content-Type: application/json" \
  -d '{"id_solicitud":106,"modo":"previsualizacion"}'
```

4. **Ejecutar cálculo operativo**

```bash
curl -X POST "$BASE/ayuda-humanitaria/calculos" \
  -H "Authorization: Bearer $TOKEN" \
  -H "Content-Type: application/json" \
  -d '{"id_solicitud":106,"modo":"operativo"}'
```

5. **Autorizar**

```bash
curl -X POST "$BASE/ayuda-humanitaria/expedientes/$ID/autorizar" \
  -H "Authorization: Bearer $TOKEN" \
  -H "Content-Type: application/json" \
  -d '{}'
```

6. **Generar orden/PECOSA**

```bash
curl -X POST "$BASE/ayuda-humanitaria/expedientes/$ID/orden-despacho" \
  -H "Authorization: Bearer $TOKEN" \
  -H "Content-Type: application/json" \
  -d '{
    "id_almacen": 2,
    "fecha_salida": "2026-11-28",
    "nombre_quien_recibe": "UGR Municipio",
    "serie": [{"id_articulo": 15, "cantidad": 1}],
    "observaciones": "Orden para familias priorizadas"
  }'
```

Resultado esperado:

```json
{
  "pecosa": {
    "id_entrega": 9,
    "nro_orden": "PECOSA-2026-000009",
    "tipo": "AYUDA_HUMANITARIA",
    "estado": "AUTORIZADA",
    "estado_despacho": "GENERADA"
  }
}
```

7. **Preparar despacho**

```bash
curl -X POST "$BASE/ayuda-humanitaria/expedientes/$ID/preparar" \
  -H "Authorization: Bearer $TOKEN" \
  -H "Content-Type: application/json" \
  -d '{"estado":"PREPARADA"}'
```

8. **Despachar y descontar stock**

```bash
curl -X POST "$BASE/ayuda-humanitaria/expedientes/$ID/despachar" \
  -H "Authorization: Bearer $TOKEN" \
  -H "Content-Type: application/json" \
  -d '{"transporte":"Volqueta","placa":"123AAA"}'
```

Resultado esperado:

```json
{
  "despacho": {
    "despachado": true,
    "estado": "DESPACHADA",
    "movimientos_creados": 1
  },
  "aprobacion": {
    "estado_global": "ENTREGA"
  }
}
```

9. **Registrar entregas por familia, online o offline**

```bash
curl -X POST "$BASE/almacenes/entregas/sync/push" \
  -H "Authorization: Bearer $TOKEN" \
  -H "Content-Type: application/json" \
  -d '{
    "dispositivo_id": "MUNO-TEST",
    "entregas": [{
      "id_entrega": 9,
      "id_familia": 35,
      "codigo_familia": "seed15-fam-7",
      "ci_jefe_familia": "4455667",
      "nombre_jefe_familia": "Natividad Choque",
      "metodo_verificacion": "CI_FISICO",
      "local_uuid": "c69482d5-2543-49e1-b3c7-68c7d3c6268c",
      "hora_dispositivo": "2026-11-28T04:55:00",
      "lat": -16.5,
      "lon": -68.15,
      "detalle": [{"id_articulo": 15, "cantidad": 1}]
    }]
  }'
```

10. **Subir evidencia foto**

```bash
curl -X POST "$BASE/almacenes/evidencias/offline" \
  -H "Authorization: Bearer $TOKEN" \
  -F "archivo=@foto_entrega.jpg" \
  -F "tipo_evidencia=FOTO_ENTREGA" \
  -F "local_uuid_evidencia=2a4e77d1-d733-4908-a5b6-7d8f4373990e" \
  -F "local_uuid_entrega=c69482d5-2543-49e1-b3c7-68c7d3c6268c" \
  -F "id_entrega=9" \
  -F "lat=-16.5" \
  -F "lon=-68.15" \
  -F "hora_dispositivo=2026-11-28T04:55:10"
```

11. **Acta opcional**

```bash
curl -X POST "$BASE/ayuda-humanitaria/expedientes/$ID/acta-recepcion" \
  -H "Authorization: Bearer $TOKEN" \
  -H "Content-Type: application/json" \
  -d '{"id_documento": null, "firmas": [], "observaciones": "Acta declarativa opcional"}'
```

12. **Cerrar expediente**

```bash
curl -X POST "$BASE/ayuda-humanitaria/expedientes/$ID/cerrar" \
  -H "Authorization: Bearer $TOKEN" \
  -H "Content-Type: application/json" \
  -d '{"observaciones":"Cierre con evidencia foto verificada"}'
```

**Reglas funcionales AH**

- `cerrar` exige al menos una `entrega_beneficiario`.
- Cada entrega por familia necesita una foto sincronizada:
  `FOTO_ENTREGA` o `FOTO_IDENTIFICACION`, con lat/lon/hora.
- No se exige firma digital del beneficiario.
- `acta-recepcion` es opcional y las firmas son declarativas.
- Si la PECOSA está `GENERADA`, no se pueden registrar entregas por familia;
  primero se debe despachar.

---

### 12.3 Botón: Respuesta Rápida UMEE

**Objetivo.** Coordinar respuesta inmediata con unidades militares/logística,
manteniendo checklist documental, comandos, requerimientos, disponibilidad y
entregas de equipamiento.

```mermaid
flowchart LR
    UM["Evento + unidad"] --> EXP["Expediente UMEE"]
    EXP --> DOC["Checklist documental"]
    DOC --> CMD["Comando incidente"]
    CMD --> REQ["Requerimientos"]
    REQ --> DISP["Disponibilidad"]
    DISP --> SOLSAL["Solicitud salida"]
    SOLSAL --> ENV["Enviar a aprobación"]
    ENV --> MOTOR["Motor Respuesta Inmediata"]
    MOTOR --> PECOSA["PECOSA EQUIPAMIENTO_UMEE"]
    PECOSA --> DESP["Despacho con stock"]
    DESP --> CIER["Cierre"]
```

**Roles clave**

| Nivel RI | Roles |
|---|---:|
| `validacion` | 9 |
| `conformacion` | 3, 9 |
| `requerimiento` | 3, 9 |
| `factibilidad` | 3, 9 |
| `autorizacion` | 15, 16 |
| `suministro` | 17 |
| `entrega` | 6 |
| `cierre` | 3 |

**Secuencia API recomendada**

1. Crear expediente UMEE

```bash
curl -X POST "$BASE/rida/umee/expedientes" \
  -H "Authorization: Bearer $TOKEN" \
  -H "Content-Type: application/json" \
  -d '{"id_evento_rida":15,"observaciones":"Evento de prueba UMEE"}'
```

2. Ver checklist

```bash
curl "$BASE/rida/umee/expedientes/103/checklist" \
  -H "Authorization: Bearer $TOKEN"
```

3. Subir documentos

```bash
curl -X POST "$BASE/rida/umee/expedientes/103/documentos" \
  -H "Authorization: Bearer $TOKEN" \
  -F "file=@informe_umee.pdf" \
  -F "id_requisito=1" \
  -F "fecha_documento=2026-11-28" \
  -F "nombre_documento=Informe UMEE"
```

4. Registrar comando de incidente

```bash
curl -X POST "$BASE/rida/umee/expedientes/103/comandos" \
  -H "Authorization: Bearer $TOKEN" \
  -H "Content-Type: application/json" \
  -d '{
    "fecha_conformacion": "2026-11-28T08:00:00",
    "responsable": "Comando de incidente",
    "estado": "conformado"
  }'
```

5. Registrar requerimientos

```bash
curl -X POST "$BASE/rida/umee/expedientes/103/requerimientos" \
  -H "Authorization: Bearer $TOKEN" \
  -H "Content-Type: application/json" \
  -d '{
    "informe_necesidades": "Equipamiento inicial para atención",
    "prioridad": 1,
    "fecha": "2026-11-28",
    "estado": "registrado"
  }'
```

6. Consultar disponibilidad

```bash
curl "$BASE/rida/umee/expedientes/103/disponibilidad" \
  -H "Authorization: Bearer $TOKEN"
```

7. Crear solicitud de salida UMEE (registro operativo)

```bash
curl -X POST "$BASE/rida/umee/expedientes/103/solicitudes-salida" \
  -H "Authorization: Bearer $TOKEN" \
  -H "Content-Type: application/json" \
  -d '{
    "id_almacen": 2,
    "tipo": "DESPACHO",
    "motivo": "Equipamiento respuesta rápida",
    "detalle": [{"id_articulo":15,"cantidad_solicitada":1}]
  }'
```

8. Enviar a motor

```bash
curl -X POST "$BASE/rida/umee/expedientes/103/enviar" \
  -H "Authorization: Bearer $TOKEN" \
  -H "Content-Type: application/json" \
  -d '{"observaciones":"Envío al workflow de respuesta inmediata"}'
```

Resultado esperado:

```json
{
  "solicitud": {"id_solicitud": 103},
  "aprobacion": {"etapa": "EN_APROBACION"},
  "enviado": true
}
```

9. Aprobar niveles del motor

```bash
for nivel in conformacion requerimiento factibilidad autorizacion suministro entrega; do
  curl -X PUT "$BASE/rida/respuesta-inmediata/expedientes/103/aprobacion/$nivel" \
    -H "Authorization: Bearer $TOKEN" \
    -H "Content-Type: application/json" \
    -d "{\"aprobado\":true,\"observacion\":\"$nivel test\"}"
done
```

10. Crear PECOSA `EQUIPAMIENTO_UMEE` con despacho

```bash
curl -X POST "$BASE/almacenes/2/salidas" \
  -H "Authorization: Bearer $TOKEN" \
  -H "Content-Type: application/json" \
  -d '{
    "id_solicitud": 103,
    "fecha_salida": "2026-11-28",
    "nombre_quien_recibe": "Unidad Militar",
    "motivo": "Equipamiento UMEE",
    "despachar": true,
    "detalle": [{"id_articulo": 15, "cantidad": 1}]
  }'
```

11. Cerrar nivel `cierre`

```bash
curl -X PUT "$BASE/rida/respuesta-inmediata/expedientes/103/aprobacion/cierre" \
  -H "Authorization: Bearer $TOKEN" \
  -H "Content-Type: application/json" \
  -d '{"aprobado":true,"observacion":"Cierre operativo UMEE"}'
```

**Reglas funcionales UMEE**

- Un expediente UMEE puede vivir primero como registro en `BORRADOR`.
- Para entrar al motor debe llamar a `/enviar`, no basta con crear el expediente.
- `/enviar` exige checklist de instancia 1 completo.
- La PECOSA puede crearse con `/almacenes/{id}/salidas` o con el módulo UMEE,
  pero si se necesita stock real y despacho funcional se recomienda `/almacenes`.
- `entrega` y `cierre` deben quedar respaldados por PECOSA despachada.

---

### 12.4 Botón: Rehabilitación e Insumos

**Objetivo.** Restituir servicios básicos, acceso vial y medios de vida con
insumos/maquinaria entregados a municipios/comunidades, y cerrar con descargo.

```mermaid
stateDiagram-v2
    [*] --> ENVIADA: Crear solicitud Rehab
    ENVIADA --> EN_APROBACION: Iniciar motor
    EN_APROBACION --> EN_APROBACION: validacion / viceministro / dgpr / revision
    EN_APROBACION --> APROBADA: revision
    APROBADA --> AUTORIZADA: suministro
    AUTORIZADA --> DESPACHADA: PECOSA + despacho
    DESPACHADA --> ENTREGADA: acta entrega municipio
    ENTREGADA --> CERRADA: acta/descargo + aprobar descargo
    CERRADA --> [*]
```

**Roles clave**

| Nivel Rehab | Roles |
|---|---:|
| `validacion` | 9 |
| `viceministro` | 15 |
| `dgpr` | 19 |
| `revision` | 15 |
| `suministro` | 17 |
| `despacho` | 9 |
| `entrega` | 6 |
| `descargo` | 3, 9 |

**Secuencia API recomendada**

1. Ver expediente operativo

```bash
curl "$BASE/rida/rehabilitacion-insumos/expedientes/112/operacion" \
  -H "Authorization: Bearer $TOKEN"
```

Resultado útil:

```json
{
  "solicitud": {"id_solicitud":112,"etapa":"EN_APROBACION"},
  "pecosas": [
    {"id_entrega":7,"tipo":"INSUMOS_REHABILITACION","estado_despacho":"DESPACHADA"}
  ],
  "maquinaria": [{"cantidad_horas":12,"cantidad_dias":2}],
  "actas": [{"tipo":"ACTA_ENTREGA_MUNICIPIO"},{"tipo":"ACTA_DESCARGO"}],
  "pendientes": []
}
```

2. Iniciar motor

```bash
curl -X POST "$BASE/rida/rehabilitacion-insumos/expedientes/112/iniciar" \
  -H "Authorization: Bearer $TOKEN"
```

3. Aprobar niveles iniciales

```bash
for nivel in validacion viceministro dgpr revision suministro; do
  curl -X PUT "$BASE/rida/rehabilitacion-insumos/expedientes/112/aprobacion/$nivel" \
    -H "Authorization: Bearer $TOKEN" \
    -H "Content-Type: application/json" \
    -d "{\"aprobado\":true,\"observacion\":\"$nivel aprobado\"}"
done
```

4. Crear PECOSA de rehabilitación

```bash
curl -X POST "$BASE/rida/rehabilitacion-insumos/expedientes/112/pecosa" \
  -H "Authorization: Bearer $TOKEN" \
  -H "Content-Type: application/json" \
  -d '{
    "id_almacen": 2,
    "fecha_salida": "2026-11-28",
    "nombre_quien_recibe": "Municipio Santa Cruz",
    "motivo": "Insumos para restitución de vía",
    "despachar": false,
    "detalle": [{"id_articulo": 15, "cantidad": 2}]
  }'
```

5. Registrar maquinaria simple

```bash
curl -X POST "$BASE/rida/rehabilitacion-insumos/expedientes/112/maquinaria" \
  -H "Authorization: Bearer $TOKEN" \
  -H "Content-Type: application/json" \
  -d '{
    "id_entrega": 7,
    "id_insumo_rehabilitacion": 20,
    "tipo_maquinaria": "Motoniveladora",
    "placa": "TRX-123",
    "operador_nombre": "Juan Perez",
    "operador_ci": "8889990",
    "cantidad_horas": 12,
    "cantidad_dias": 2,
    "fecha_desde": "2026-11-28T06:00:00",
    "fecha_hasta": "2026-11-28T18:00:00",
    "lat": -17.8,
    "lon": -63.1,
    "observaciones": "Apertura de vía"
  }'
```

6. Despachar PECOSA

```bash
curl -X POST "$BASE/almacenes/salidas/7/despachar" \
  -H "Authorization: Bearer $TOKEN" \
  -H "Content-Type: application/json" \
  -d '{"transporte":"Volqueta","placa":"123AAA"}'
```

7. Registrar acta de entrega al municipio

```bash
curl -X POST "$BASE/rida/rehabilitacion-insumos/expedientes/112/entrega-municipio" \
  -H "Authorization: Bearer $TOKEN" \
  -H "Content-Type: application/json" \
  -d '{
    "id_entrega": 7,
    "nombre_recibe": "Alcalde Municipal",
    "cargo_recibe": "Alcalde",
    "ci_recibe": "1112223",
    "lat": -17.8,
    "lon": -63.1,
    "hora_dispositivo": "2026-11-28T12:00:00",
    "observaciones": "Entrega directa al municipio"
  }'
```

8. Aprobar nivel `entrega`

```bash
curl -X PUT "$BASE/rida/rehabilitacion-insumos/expedientes/112/aprobacion/entrega" \
  -H "Authorization: Bearer $TOKEN" \
  -H "Content-Type: application/json" \
  -d '{"aprobado":true,"observacion":"Entrega municipal confirmada"}'
```

9. Registrar descargo

```bash
curl -X POST "$BASE/rida/rehabilitacion-insumos/expedientes/112/descargo" \
  -H "Authorization: Bearer $TOKEN" \
  -H "Content-Type: application/json" \
  -d '{
    "id_entrega": 7,
    "nombre_recibe": "Municipio",
    "lat": -17.8,
    "lon": -63.1,
    "hora_dispositivo": "2026-11-28T13:00:00",
    "observaciones": "Descargo municipal"
  }'
```

10. Aprobar nivel `descargo`

```bash
curl -X PUT "$BASE/rida/rehabilitacion-insumos/expedientes/112/aprobacion/descargo" \
  -H "Authorization: Bearer $TOKEN" \
  -H "Content-Type: application/json" \
  -d '{"aprobado":true,"observacion":"Cierre VIDECI"}'
```

**Reglas funcionales Rehab**

- La PECOSA puede ser de insumos físicos con stock.
- La maquinaria se registra como control simple: horas, días, placa, operador,
  coordenadas y observaciones.
- No se requiere `entrega_beneficiario` por familia; la entrega puede ser al
  municipio.
- Para avanzar a `descargo`, la operación debe mostrar `pendientes=[]`.
- Reconstrucción no entra en este botón.

---

### 12.5 Botón: Almacenes

**Objetivo.** Dar soporte logístico real a los otros botones: entrada de stock,
PECOSAs, despacho, entregas, actas y evidencia.

```mermaid
stateDiagram-v2
    [*] --> NEA: Entrada stock
    NEA --> Stock: trigger kardex
    Stock --> PECOSA: Crear salida GENERADA
    PECOSA --> Prepara: EN_PREPARACION / PREPARADA
    Prepara --> Despachada: POST /despachar
    Despachada --> Entregada: familias / municipio
    Entregada --> Actas: actas / descargos
    Actas --> Cerrada: cerrar PECOSA
    Cerrada --> [*]
```

**APIs principales**

| Acción | Endpoint |
|---|---|
| Listar almacenes | `GET /api/v2/almacenes` |
| NEA alta | `POST /api/v2/almacenes/{id_almacen}/entradas` |
| Listar NEA | `GET /api/v2/almacenes/entradas` |
| Detalle NEA | `GET /api/v2/almacenes/entradas/{id_entrada}` |
| Stock | `GET /api/v2/almacenes/{id_almacen}/stock` |
| Kardex | `GET /api/v2/almacenes/{id_almacen}/kardex` |
| Crear PECOSA | `POST /api/v2/almacenes/{id_almacen}/salidas` |
| Listar PECOSAs | `GET /api/v2/almacenes/salidas` |
| PECOSAs por solicitud | `GET /api/v2/almacenes/solicitudes/{id_solicitud}/pecosas` |
| Detalle PECOSA | `GET /api/v2/almacenes/salidas/{id_entrega}` |
| Despachar | `POST /api/v2/almacenes/salidas/{id_entrega}/despachar` |
| Pendiente entregar | `GET /api/v2/almacenes/{id_almacen}/salidas/{id_entrega}/pendiente-entregar` |
| Cerrar PECOSA | `POST /api/v2/almacenes/{id_almacen}/salidas/{id_entrega}/cerrar` |

**Reglas funcionales Almacenes**

- `crear_pecosa` genera una PECOSA `GENERADA`, sin mover stock.
- `despachar_pecosa` valida stock, crea movimientos `SALIDA` y marca `DESPACHADA`.
- `entregar_beneficiario` solo es posible si la PECOSA ya está `DESPACHADA`.
- Cobertura RIDA usa necesidades + stock.

---

### 12.6 Botón: Bandeja / Mis pendientes

**Objetivo.** Que cada rol vea qué debe accionar hoy y pueda iniciar o avanzar
el expediente.

```mermaid
sequenceDiagram
    participant U as Usuario
    participant B as Bandeja
    participant M as Motor
    participant A as Almacenes
    U->>B: GET /rida/procesos/mis-pendientes
    B-->>U: procesos con nivel_actual
    alt etapa ENVIADA/BORRADOR
        U->>B: POST /rida/procesos/{id}/iniciar
        B->>M: iniciar motor
        M-->>B: aprobaciones
    else nivel accionable
        U->>B: PUT /rida/{motor}/expedientes/{id}/aprobacion/{nivel}
        B->>M: validar secuencia/gate/rol
        M-->>B: nuevo estado
    end
```

**APIs**

```http
GET /api/v2/rida/procesos
GET /api/v2/rida/procesos/mis-pendientes
POST /api/v2/rida/procesos/{id_solicitud}/iniciar
GET /api/v2/rida/procesos/{id_solicitud}/seguimiento
```

**Campos visuales esperados**

| Campo | Uso en UI |
|---|---|
| `nivel_actual` | Nombre del botón/estado actual |
| `roles_responsables` | Mostrar acciones solo si el rol coincide |
| `puede_iniciar` | Habilita botón "Iniciar" |
| `estado_global` | Badge principal |
| `dias_en_estado` | Antigüedad/prioridad |
| `documentos_validos` | Ayuda para gates documentales |

---

### 12.7 Botón: OND / Reportes

**Objetivo.** Consultar avance operativo sin entrar a cada expediente.

```mermaid
flowchart LR
    SOL["Solicitudes"] --> KPI["OND KPI"]
    ALM["Almacenes"] --> KPI
    EVID["Evidencias"] --> KPI
    MAQ["Maquinaria"] --> KPI
    ACT["Actas/descargos"] --> KPI
    KPI --> REP["Reporte público"]
```

**Endpoints relevantes**

| Botón/reporte | Endpoint |
|---|---|
| KPI RIDA | `GET /api/v2/ond/rida/kpi` |
| Solicitudes | `GET /api/v2/ond/rida/solicitudes` |
| Procesos | `GET /api/v2/ond/rida/procesos` |
| Cobertura | `GET /api/v2/ond/rida/cobertura` |
| Evidencias | `GET /api/v2/ond/rida/evidencias` |
| Offline sync | `GET /api/v2/ond/rida/offline-sync` |
| Rehabilitación | `GET /api/v2/ond/rida/rehabilitacion` |
| Operación | `GET /api/v2/ond/rida/operacion` |
| Maquinaria | `GET /api/v2/ond/rida/maquinaria` |

**Ejemplo**

```bash
curl "$BASE/ond/rida/operacion?todos=true"
```

Salida resumida esperada:

```json
{
  "municipio": "Santa Cruz de la Sierra",
  "modalidad_codigo": "REHABILITACION_INSUMOS",
  "pecosas_rehab": 2,
  "pecosas_despachadas": 2,
  "controles_maquinaria": 2,
  "horas_maquinaria": 12,
  "actas_entrega": 1,
  "actas_descargo": 1
}
```

---

### 12.8 Errores que la UI debería esperar

| Error | Cuándo aparece | Cómo mostrarlo |
|---|---|---|
| `401 Not authenticated` | Endpoint privado sin token | Redirigir a login |
| `403 Rol sin permiso para este nivel` | Usuario no puede visar ese nivel | Ocultar/deshabilitar botón |
| `409 Secuencia estricta: no es el nivel accionable` | Intento aprobar nivel fuera de orden | Mostrar primer nivel pendiente |
| `409 Etapa no valida para este nivel` | Etapa no coincide con workflow | Refrescar expediente |
| `409 Gate no cumplido` | Falta documento, PECOSA, despacho, acta, cálculo o evidencia | Enlace a paso/subir documento |
| `409 La PECOSA debe estar DESPACHADA antes de registrar entregas por familia` | Se intenta entregar antes de despachar | Abrir acción "Despachar" |
| `422 Lat/lon/hora requeridos para foto` | Evidencia foto sin geodato | Pedir GPS en el formulario |
| `422 El expediente UMEE exige checklist...` | UMEE enviado sin documentos mínimos | Abrir checklist |

---

### 12.9 Checklist de QA por botón

**AH**

- [ ] Inicia desde `ENVIADA` con `POST /rida/procesos/{id}/iniciar`.
- [ ] Evaluación/determinación/autorización avanzan etapa correctamente.
- [ ] Orden crea PECOSA `GENERADA`.
- [ ] Despacho crea movimiento `SALIDA` y baja `almacen_stock`.
- [ ] Entrega por familia solo es posible si PECOSA está `DESPACHADA`.
- [ ] Cierre falla sin foto sincronizada.
- [ ] Cierre funciona con una foto de entrega/identificación.
- [ ] Cierre es idempotente si ya está `CERRADA`.

**UMEE**

- [ ] Expediente puede crearse en `BORRADOR`.
- [ ] Checklist documental se registra.
- [ ] Comandos/requerimientos/solicitudes de salida quedan registrados.
- [ ] `/enviar` pasa a `EN_APROBACION`.
- [ ] `/enviar` es idempotente si ya está en motor.
- [ ] PECOSA `EQUIPAMIENTO_UMEE` puede despacharse.
- [ ] `cierre` puede aprobarse tras `entrega`.

**Rehab**

- [ ] `operacion` muestra PECOSA/maquinaria/actas/pendientes.
- [ ] PECOSA rehab no descuenta stock al crearla.
- [ ] `/despachar` descuenta stock.
- [ ] Maquinaria registra horas/días/placa/operador/geo.
- [ ] `entrega-municipio` crea `ACTA_ENTREGA_MUNICIPIO`.
- [ ] `descargo` crea `ACTA_DESCARGO`.
- [ ] `descargo` puede aprobarse cuando `pendientes=[]`.

**Almacenes**

- [ ] `/entradas` y `/entradas/{id}` responden.
- [ ] `/salidas` y `/salidas/{id}` responden.
- [ ] `/solicitudes/{id}/pecosas` responde.
- [ ] Kardex y stock concuerdan con movimientos.
- [ ] Evidencia offline sube documento y `sync_status`.

**OND**

- [ ] `kpi`, `evidencias`, `offline-sync`, `rehabilitacion`, `operacion` y
      `maquinaria` responden sin token.
- [ ] Ningún endpoint OND nuevo rompe el contrato `SuccessResponse`.

---

## 13. Matriz de acceso y pruebas por endpoint

### 13.1 Quién puede acceder

| Grupo de endpoints | Sin token | Roles que acceden | Regla real de backend |
|---|---:|---|---|
| `/api/v2/ond/rida/*` | **200** | Todos / anónimo | OND es público por decisión. No exponer PII nueva sin revisar. |
| `/api/v2/almacenes/*` | 401 | Todos con JWT; escritura depende de `module_permiso("RIDA")` y alcance | GET bypass por READ, pero datos geográficos deben validarse por servicio |
| `/api/v2/rida/procesos/*` | 401 | Todos con JWT; `mis-pendientes` filtra por rol | Scope: 8 municipio; 5/9/14 departamento; 1/2 nacional |
| `/api/v2/rida/rehabilitacion-insumos/expedientes/{id}/*` | 401 | Roles workflow: 9,15,19,17,6,3 | Motor valida rol por `workflow_nivel.roles` |
| `/api/v2/rida/respuesta-inmediata/expedientes/{id}/*` | 401 | Roles workflow: 9,3,15,16,17,6 | Motor valida rol + scope |
| `/api/v2/ayuda-humanitaria/expedientes/{id}/*` | 401 | Roles workflow: 3,9,14,6 | AH usa motor común y pasos con usuario real |
| `/api/v2/ayuda-humanitaria/aprobacion/cadena` | 401 | Todos con JWT | Catálogo público interno de cadena AH |

### 13.2 Roles por nivel (workflow actual)

**AH**

| Nivel | Roles que pueden aprobar |
|---|---:|
| `evaluacion` | 3, 9 |
| `determinacion` | 3, 9 |
| `autorizacion` | 3, 9 |
| `almacen` | 14, 3, 9 |
| `despacho` | 14, 9 |
| `entrega` | 6, 3, 9 |
| `cierre` | 3, 9 |

**Respuesta Inmediata**

| Nivel | Roles que pueden aprobar |
|---|---:|
| `validacion` | 9 |
| `conformacion` | 3, 9 |
| `requerimiento` | 3, 9 |
| `factibilidad` | 3, 9 |
| `autorizacion` | 15, 16 |
| `suministro` | 17 |
| `entrega` | 6 |
| `cierre` | 3 |

**Rehabilitación e Insumos**

| Nivel | Roles que pueden aprobar |
|---|---:|
| `validacion` | 9 |
| `viceministro` | 15 |
| `dgpr` | 19 |
| `revision` | 15 |
| `suministro` | 17 |
| `despacho` | 9 |
| `entrega` | 6 |
| `descargo` | 3, 9 |

### 13.3 Pruebas realizadas

| Prueba | Resultado observado |
|---|---|
| `GET /ond/rida/kpi` sin token | `200` |
| `GET /ond/rida/operacion` sin token | `200` |
| `GET /ond/rida/maquinaria` sin token | `200` |
| `GET /ond/rida/rehabilitacion` sin token | `200` |
| `GET /ond/rida/evidencias` sin token | `200` |
| `GET /ond/rida/offline-sync` sin token | `200` |
| `GET /rida/procesos` sin token | `401` |
| `GET /rida/procesos/mis-pendientes` sin token | `401` |
| `GET /almacenes` sin token | `401` |
| `GET /rida/rehabilitacion-insumos/expedientes/112/operacion` sin token | `401` |
| `GET /ayuda-humanitaria/aprobacion/cadena` sin token | `401` |
| `GET /ayuda-humanitaria/aprobacion/cadena` con roles 3/9/14/15/16/17/19 | `200` |
| `mis-pendientes` role 9 | muestra niveles donde rol 9 puede actuar |
| `mis-pendientes` role 15 | muestra `viceministro` rehab |
| `PUT dgpr` con rol 14 | `403` (rol no autorizado) |
| `PUT dgpr` con rol 19 | `200` tras migrar fila legada `dgea` a `dgpr` |
| `PUT despacho` con rol 9 sin PECOSA | `409 Gate no cumplido: falta PECOSA de rehabilitación` |
| `GET /almacenes/salidas` con rol 14 | `200` |
| `GET /almacenes/entradas` con rol 14 | `200` |
| `GET /almacenes/solicitudes/112/pecosas` con rol 14 | `200` |

### 13.4 Corrección detectada por prueba

La prueba de rol 19 detectó que existían filas legacy en
`rida.workflow_aprobacion.nivel='dgea'` para solicitudes rehabilitación ya
iniciadas. Se creó la migración:

```text
database/migrations/v2.80.0_workflow_aprobacion_dgpr.sql
```

Renombra esas filas a `dgpr` y deja idempotente la aprobación del nivel actual.

Para las pruebas se crearon usuarios temporales `TEST_R3`, `TEST_R9`, `TEST_R14`,
`TEST_R15`, `TEST_R16`, `TEST_R17` y `TEST_R19`; quedaron desactivados tras la
prueba.

## 14. Nueva bandeja operativa (panel)

La bandeja ya no debe interpretarse como una campana de notificaciones con todas
las solicitudes. Es un tablero operativo que responde:

1. **¿Qué expediente tengo que mover hoy yo?**
2. **¿Qué expedientes están bloqueados porque falta operación real?**
3. **¿Qué solicitudes aún no iniciaron motor?**

### 14.1 Categorías de bandeja

| Categoría | Significado | ¿Cuenta como pendiente? |
|---|---|---:|
| `POR_INICIAR` | Solicitud en `ENVIADA/BORRADOR` sin motor | No, pestaña aparte |
| `ACCIONABLE` | El rol del usuario puede aprobar el primer nivel porque etapa y gate están OK | Sí |
| `BLOQUEADO` | Es el turno del rol, pero falta checklist, PECOSA, despacho, foto o acta | Sí, como bloqueo |
| `OBSERVADO` | El expediente fue devuelto y necesita corrección | Sí |
| `SEGUIMIENTO` | Activo, pero corresponde a otro rol | No |
| `CERRADO` | Finalizado por workflow | No |
| `RECHAZADO` | Finalizado por rechazo | No |

### 14.2 Endpoint panel

```http
GET /api/v2/rida/procesos/panel
```

Ejemplo:

```bash
curl -H "Authorization: Bearer $TOKEN" \
  http://localhost:8000/api/v2/rida/procesos/panel
```

Respuesta esperada en dev tras limpiar modalidades:

```json
{
  "usuario_rol": 1,
  "alcance": {"tipo": "nacional"},
  "totales": {
    "ACCIONABLE": 0,
    "BLOQUEADO": 0,
    "OBSERVADO": 0,
    "POR_INICIAR": 0,
    "SEGUIMIENTO": 0,
    "CERRADO": 0,
    "RECHAZADO": 0
  },
  "mis_pendientes": 0,
  "eventos": [
    {
      "id_evento_rida": 16,
      "codigo": "070101/2026/002-R",
      "estado_evento": "HABILITADO",
      "municipio": "Santa Cruz de la Sierra",
      "solicitudes": 0,
      "pendientes": 0,
      "bloqueados": 0,
      "por_iniciar": 0
    },
    {
      "id_evento_rida": 15,
      "codigo": "070101/2026/003-R",
      "estado_evento": "EN PROCESO",
      "municipio": "Santa Cruz de la Sierra",
      "solicitudes": 0,
      "pendientes": 0,
      "bloqueados": 0,
      "por_iniciar": 0
    }
  ]
}
```

### 14.3 Vistas del listado

`GET /api/v2/rida/procesos` acepta `vista`:

```http
GET /api/v2/rida/procesos?vista=todas
GET /api/v2/rida/procesos?vista=pendientes
GET /api/v2/rida/procesos?vista=bloqueados
GET /api/v2/rida/procesos?vista=por_iniciar
GET /api/v2/rida/procesos?vista=seguimiento
GET /api/v2/rida/procesos?vista=historial
```

`GET /api/v2/rida/procesos/mis-pendientes` ahora devuelve solo:

```text
ACCIONABLE + BLOQUEADO + OBSERVADO
```

No devuelve `POR_INICIAR` ni `SEGUIMIENTO` para no contaminar la campana.

### 14.4 Compatibilidad por modalidad

**Ayuda Humanitaria**

| Primer nivel | Roles | Gate actual |
|---|---:|---|
| `evaluacion` | 3, 9 | `checklist_instancia_1` |

**Respuesta Rápida UMEE**

| Primer nivel | Roles | Gate actual |
|---|---:|---|
| `validacion` | 9 | `checklist_instancia_1` |

**Rehabilitación e Insumos**

| Primer nivel | Roles | Gate actual |
|---|---:|---|
| `validacion` | 9 | `checklist_instancia_1` |
| `viceministro` | 15 | sin gate |
| `dgpr` | 19 | sin gate |
| `revision` | 15 | `necesidades_persistidas` |
| `suministro` | 17 | sin gate |
| `despacho` | 9 | `pecosa_creada` |
| `entrega` | 6 | sin gate |
| `descargo` | 3, 9 | `carpeta_descargo` |

### 14.5 Alcance por rol

| Rol | Alcance en bandeja |
|---|---|
| 1, 2 | Nacional |
| 3 | Nacional, según nivel |
| 4 | Nacional de lectura general |
| 5 | Su departamento |
| 9 | Su departamento |
| 14 | Su departamento, acciones de almacén/despacho |
| 6, 7 | Su municipio si tiene municipio asignado; si no, departamento |
| 8 | Su municipio |
| 15, 16, 17, 19 | Nacional, según nivel |

### 14.6 Pruebas de compatibilidad realizadas

Con 3 solicitudes creadas una por modalidad sobre el evento 15:

| Usuario | `mis-pendientes` |
|---|---:|
| rol 3 | 1 AH bloqueado por checklist |
| rol 9 | 3 bloqueados: AH, UMEE y Rehab por checklist |
| rol 14 | 0 pendientes |
| rol 15 | 0 pendientes antes de `viceministro` |
| rol 19 | 0 pendientes antes de `dgpr` |
| rol 6 | 0 pendientes antes de `entrega` |

Después de aprobar en Rehab `validacion` y `viceministro`:

- rol 15 aprobó `viceministro`: `200`.
- rol 19 vio `dgpr` como `ACCIONABLE`: `1` expediente.

### 14.7 Limpieza de modalidades aplicada

Script ejecutado en dev:

```bash
psql "$DATABASE_URL" -v ON_ERROR_STOP=1 -f scripts/reset_rida_modalidades.sql
```

Conservó:

- 2 eventos RIDA;
- formularios;
- familias;
- integrantes;
- ubicaciones;
- necesidades;
- catálogos;
- usuarios.

Borrou:

- solicitudes AH/UMEE/Rehab;
- workflow_aprobacion;
- bitácora operativa;
- entregas;
- evidencia;
- actas;
- maquinaria;
- almacenes transaccionales de prueba (entradas, movimientos, stock);
- documentos vinculados a solicitudes/entregas/actas/evidencias de esas
  solicitudes, preservando documentos generales del evento.

Estado final en dev:

```text
solicitudes = 0
workflow_aprobacion = 0
entregas = 0
bitácora = 0
stock = 0
movimientos = 0
documentos_RIDA = 0
eventos = 2
familias = 8
necesidades = 21
bandeja = limpia
```

Además, tras esa limpieza inicial, se terminó de vaciar la carga documental RIDA:
se eliminaron los documentos `origen='RIDA'` o vinculados a `id_evento_rida`,
junto con `uploads/rida/*` y `uploads/almacenes/entregas/*`. Se conservaron los
documentos EDAN.
