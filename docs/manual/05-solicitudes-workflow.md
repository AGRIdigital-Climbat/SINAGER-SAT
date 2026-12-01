# 05 · Solicitudes y workflow

> El **expediente** que atraviesa las etapas y los **7 niveles** de aprobación.
> Prefijo: `/api/v2/rida/solicitudes` · Escritura: roles **1, 2, 6, 7**

## 1. Conceptos

| Concepto | Definición |
|---|---|
| **Solicitud** | Expediente de ayuda/rehabilitación creado **desde un evento RIDA** |
| **Modalidad** | Tipo de trámite (4 posibilidades) |
| **Etapa** | Posición actual en el flujo |
| **Requisito** | Paso del checklist; puede ser documento o hito de aprobación |
| **Instancia** | Nivel al que pertenece el requisito (1 local, 2 departamental, 3 nacional) |
| **Bitácora** | Historial de cada transición (quién, cuándo, desde/hacia) |

**Una solicitud = un evento + una modalidad.**

## 2. Las 4 modalidades

`GET /api/v2/rida/solicitudes/cat-modalidades`

| id | código | Nombre |
|---|---|---|
| 1 | `AYUDA_HUMANITARIA` | Ayuda humanitaria |
| 2 | `RESPUESTA_RAPIDA_UMEE` | Respuesta rápida UMEE |
| 3 | `REHABILITACION_INSUMOS` | Rehabilitación — insumos |
| 4 | `REHABILITACION_RECONSTRUCCION` | Rehabilitación — reconstrucción (inactiva: fuera del alcance operativo v2.79.0) |

## 3. Etapas y transiciones (v2.60.0)

`GET /api/v2/rida/solicitudes/cat-etapas` devuelve **solo las etapas activas**.

```
POST ──► ENVIADA ──► EN_APROBACION ──► APROBADA ──► AUTORIZADA ──► DESPACHADA ──► ENTREGADA ──► CERRADA
             └──────────┴──► RECHAZADA
```

| Transición | Quién la mueve | Acción |
|---|---|---|
| `POST` → `ENVIADA` | Creador | `POST /rida/solicitudes` |
| `ENVIADA` → `EN_APROBACION` | Rol habilitado por bandeja | `POST /rida/procesos/{id}/iniciar` o `POST /rida/{motor}/expedientes/{id}/iniciar` |
| `ENVIADA` / `EN_APROBACION` → `RECHAZADA` | Revisor | `POST /rida/solicitudes/{id}/rechazar` |
| `APROBADA` → `AUTORIZADA` | Rol del nivel en el motor | `PUT /rida/{motor}/expedientes/{id}/aprobacion/{nivel}` |
| `AUTORIZADA` → `DESPACHADA` | VIDECI/Almacén según motor | `POST /almacenes/salidas/{id_entrega}/despachar` + aprobar nivel |

## 4. Niveles de aprobación

La máquina vigente es el **motor híbrido** montado por modalidad:

```text
/api/v2/rida/ayuda-humanitaria
/api/v2/rida/respuesta-inmediata
/api/v2/rida/rehabilitacion-insumos
```

Acciones:

```http
GET /api/v2/rida/{motor}/expedientes/{id_solicitud}/aprobacion
PUT /api/v2/rida/{motor}/expedientes/{id_solicitud}/aprobacion/{nivel}
POST /api/v2/rida/{motor}/expedientes/{id_solicitud}/rechazar
```

Body de `PUT`:

```json
{
  "aprobado": true,
  "observacion": "opcional; obligatoria al devolver"
}
```

Cadena AH actual:

| Nivel | Roles | Etapa exigida | Etapa tras aprobar |
|---|---:|---|---|
| `evaluacion` | 3, 9 | `EN_APROBACION` | `EN_APROBACION` |
| `determinacion` | 3, 9 | `EN_APROBACION` | `EN_APROBACION` |
| `autorizacion` | 3, 9 | `EN_APROBACION` | `APROBADA` |
| `almacen` | 14, 3, 9 | `APROBADA` | `AUTORIZADA` |
| `despacho` | 14, 9 | `AUTORIZADA` | `DESPACHADA` |
| `entrega` | 6, 3, 9 | `DESPACHADA` | `ENTREGADA` |
| `cierre` | 3, 9 | `ENTREGADA` | `CERRADA` |

Cadena Respuesta Inmediata/UMEE:

| Nivel | Roles |
|---|---:|
| `validacion` | 9 |
| `conformacion` | 3, 9 |
| `requerimiento` | 3, 9 |
| `factibilidad` | 3, 9 |
| `autorizacion` | 15, 16 |
| `suministro` | 17 |
| `entrega` | 6 |
| `cierre` | 3 |

Cadena Rehabilitación e insumos:

| Nivel | Roles |
|---|---:|
| `validacion` | 9 |
| `viceministro` | 15 |
| `dgpr` | 19 |
| `revision` | 15 |
| `suministro` | 17 |
| `despacho` | 9 |
| `entrega` | 6 |
| `descargo` | 3, 9 |

**Gates funcionales (v2.79.0):** el motor valida `gate_code` para los niveles
críticos, salvo roles 1/2 que pueden saltar por supervisión:

- `checklist_instancia_1`: documentos válidos de instancia 1.
- `calculo_operativo`: cálculo AH publicado.
- `necesidades_persistidas`: necesidades del evento.
- `orden_despacho`: existe PECOSA/orden AH.
- `despacho_registrado` / `dispatch_registrado`: PECOSA despachada con stock.
- `acta_recepcion`: acta de recepción/entrega.
- `pecosa_creada`: PECOSA rehab creada.
- `carpeta_descargo`: acta/descargo rehab.

> **Alcance operativo:** desde v2.79.0 la Reconstrucción (`REHABILITACION_RECONSTRUCCION`)
> queda fuera del flujo operativo y la modalidad aparece inactiva en catálogos.

## 5. Checklist del flujo completo

- [ ] 1. Crear la solicitud desde un evento (`POST /rida/solicitudes`).
- [ ] 2. Subir los documentos de la instancia 1 (`POST /rida/solicitudes/{id}/documentos`).
- [ ] 3. Iniciar motor desde la bandeja (`POST /rida/procesos/{id}/iniciar`).
- [ ] 4. Ver cadena activa con `GET /rida/{motor}/expedientes/{id}/aprobacion`.
- [ ] 5. Aprobar/devolver niveles con `PUT /rida/{motor}/expedientes/{id}/aprobacion/{nivel}`.
- [ ] 6. En AH, generar orden/PECOSA, despachar, registrar entregas/fotos y cerrar.
- [ ] 7. En UMEE, enviar el expediente, crear PECOSA `EQUIPAMIENTO_UMEE`, despachar y cerrar.
- [ ] 8. En Rehab, crear PECOSA `INSUMOS_REHABILITACION`, registrar maquinaria, acta de entrega al municipio y descargo.

## 6. Crear la solicitud

`POST /api/v2/rida/solicitudes` → **201**

```json
{
  "id_evento_rida": 15,
  "id_modalidad": 1,
  "observaciones": "Inundación del 28/09, 12 familias afectadas"
}
```

Se crea en etapa **`ENVIADA`** (no hay `BORRADOR`). `id_municipio` e
`id_departamento` se heredan del evento y el **motor de aprobaciones arranca de
inmediato**.

```bash
curl -X POST -H "Authorization: Bearer $TOKEN" -H "Content-Type: application/json" \
  -d '{"id_evento_rida": 15, "id_modalidad": 1}' \
  http://localhost:8000/api/v2/rida/solicitudes
```

## 7. Listar y consultar

`GET /api/v2/rida/solicitudes` con filtros (`etapa`, `id_modalidad`, `modalidad`, geografía, fechas, paginación).

| Endpoint | Contenido |
|---|---|
| `GET /{id}` | Detalle completo |
| `PUT /{id}` | Modificar modalidad / observaciones (solo en `ENVIADA`) |
| `DELETE /{id}` | Eliminar (solo en `ENVIADA` y sin niveles aprobados) |
| `GET /{id}/bitacora` | Historial de transiciones |
| `GET /{id}/checklist` | Requisitos con su estado |

## 8. Requisitos y documentos

`GET /api/v2/rida/solicitudes/cat-requisitos` — checklist por modalidad.

| Campo | Significado |
|---|---|
| `orden` | Posición en el checklist |
| `nombre_paso` | Nombre del requisito |
| `es_documento` | Si requiere subir un PDF |
| `es_hito_aprobacion` | Si es un hito de firma/aprobación |
| `instancia` | 1 local · 2 departamental · 3 nacional |

**Subir un documento:** `POST /api/v2/rida/solicitudes/{id}/documentos` (multipart, PDF)

- Solo en etapa **`ENVIADA`**.
- Debe corresponder a un requisito `es_documento=true` de la modalidad.
- Al subir una nueva versión, la anterior queda `valido = false`.

| Endpoint | Uso |
|---|---|
| `GET /{id}/documentos` | Listar documentos subidos |
| `DELETE /{id}/documentos/{id_doc}` | Quitar un documento |

## 9. Ejemplo guiado: cadena de visaciones (v2.60.0)

> **Modalidad Ayuda Humanitaria:** este ejemplo NO aplica a la modalidad 1. Su
> motor de 7 niveles se abre con
> `POST /api/v2/ayuda-humanitaria/expedientes/{id}/iniciar` (desde `ENVIADA`) y
> su cálculo de kits con `POST /api/v2/ayuda-humanitaria/calculos` (ver §9.1 y
> `ARQUITECTURA_AYUDA_HUMANITARIA.md` §6).

```bash
ID=7   # id_solicitud devuelto al crear

# 1. Subir requisitos de instancia 1
curl -X POST -H "Authorization: Bearer $TOKEN" \
  -F "file=@informe_tecnico.pdf;type=application/pdf" \
  -F "id_requisito=1" -F "fecha_documento=2026-10-29" \
  -F "nombre_documento=Informe técnico" \
  http://localhost:8000/api/v2/rida/solicitudes/$ID/documentos

# 2. Iniciar motor desde bandeja
curl -X POST -H "Authorization: Bearer $TOKEN" \
  .../procesos/$ID/iniciar

# 3. Recorrer la cadena del motor (secuencia estricta, JSON)
# Motor ejemplo: REHABILITACION_INSUMOS
curl -X PUT -H "Authorization: Bearer $TOKEN" -H "Content-Type: application/json" \
  -d '{"aprobado":true,"observacion":"validacion"}' \
  .../rehabilitacion-insumos/expedientes/$ID/aprobacion/validacion

curl -X PUT -H "Authorization: Bearer $TOKEN" -H "Content-Type: application/json" \
  -d '{"aprobado":true,"observacion":"viceministro"}' \
  .../rehabilitacion-insumos/expedientes/$ID/aprobacion/viceministro

curl -X PUT -H "Authorization: Bearer $TOKEN" -H "Content-Type: application/json" \
  -d '{"aprobado":true,"observacion":"dgpr"}' \
  .../rehabilitacion-insumos/expedientes/$ID/aprobacion/dgpr

curl -X PUT -H "Authorization: Bearer $TOKEN" -H "Content-Type: application/json" \
  -d '{"aprobado":true,"observacion":"revision"}' \
  .../rehabilitacion-insumos/expedientes/$ID/aprobacion/revision

curl -X PUT -H "Authorization: Bearer $TOKEN" -H "Content-Type: application/json" \
  -d '{"aprobado":true,"observacion":"suministro"}' \
  .../rehabilitacion-insumos/expedientes/$ID/aprobacion/suministro

curl -X PUT -H "Authorization: Bearer $TOKEN" -H "Content-Type: application/json" \
  -d '{"aprobado":true,"observacion":"despacho"}' \
  .../rehabilitacion-insumos/expedientes/$ID/aprobacion/despacho

curl -X PUT -H "Authorization: Bearer $TOKEN" -H "Content-Type: application/json" \
  -d '{"aprobado":true,"observacion":"entrega"}' \
  .../rehabilitacion-insumos/expedientes/$ID/aprobacion/entrega

curl -X PUT -H "Authorization: Bearer $TOKEN" -H "Content-Type: application/json" \
  -d '{"aprobado":true,"observacion":"descargo"}' \
  .../rehabilitacion-insumos/expedientes/$ID/aprobacion/descargo

# 3. Revisar la trazabilidad
curl -H "Authorization: Bearer $TOKEN" .../bitacora
```

### 9.1 Flujo de Ayuda Humanitaria y motor de cálculo

```bash
# A. Abrir el motor AH (7 niveles) — requiere ENVIADA + checklist instancia 1
curl -X POST -H "Authorization: Bearer $TOKEN" \
  http://localhost:8000/api/v2/ayuda-humanitaria/expedientes/$ID/iniciar

# B. Calcular los kits de la modalidad (una vez en EN_APROBACION)
#    previsualización (no persiste):
curl -X POST -H "Authorization: Bearer $TOKEN" -H "Content-Type: application/json" \
  -d '{"id_solicitud": '$ID'}' \
  http://localhost:8000/api/v2/ayuda-humanitaria/calculos

#    operativo (persiste solicitud_articulo + historial):
curl -X POST -H "Authorization: Bearer $TOKEN" -H "Content-Type: application/json" \
  -d '{"id_solicitud": '$ID', "modo": "operativo"}' \
  http://localhost:8000/api/v2/ayuda-humanitaria/calculos

# C. Historial de ejecuciones (más recientes primero)
curl -H "Authorization: Bearer $TOKEN" \
  "http://localhost:8000/api/v2/ayuda-humanitaria/calculos?id_solicitud=$ID&limit=10"
```

Las reglas (kits) del motor tienen ciclo de vida `borrador → publicada`
(publicación con `{"confirmar": true}`; editar una publicada la devuelve a
borrador). Contrato completo: `ARQUITECTURA_AYUDA_HUMANITARIA.md` §6.6-6.7 ·
`AYUDA_HUMANITARIA_BACKEND.md` §5.6.

## 10. Diagrama del flujo

```mermaid
stateDiagram-v2
    [*] --> ENVIADA: POST solicitud
    ENVIADA --> EN_APROBACION: iniciar motor
    ENVIADA --> RECHAZADA: rechazar
    EN_APROBACION --> EN_APROBACION: aprobar niveles intermedios
    EN_APROBACION --> APROBADA: autorizacion (AH) o revision (Rehab)
    APROBADA --> AUTORIZADA: almacen + despacho
    AUTORIZADA --> DESPACHADA: PECOSA despachada con stock
    DESPACHADA --> ENTREGADA: acta/entrega según motor
    ENTREGADA --> CERRADA: cierre
    CERRADA --> [*]
    RECHAZADA --> [*]
```

## 11. Errores frecuentes

| Error | Causa | Solución |
|---|---|---|
| `400 Nivel no pertenece al workflow` | Tu modalidad no tiene ese nivel | Ver `GET /rida/{motor}/expedientes/{id}/aprobacion` |
| `403 Rol sin permiso para este nivel` | Tu rol no visa ese nivel | Ver §4 |
| `403 Solicitud fuera de su municipio/departamento` | La solicitud no está en tu jurisdicción | Revisa el municipio/departamento de la solicitud |
| `409 Secuencia estricta: no es el nivel accionable` | Fuera de turno | Aprueba el primer nivel no aprobado |
| `409 Etapa no valida para este nivel` | La etapa no es la que exige el nivel | Ver §4 |
| `409 Gate no cumplido` | Falta requisito operativo del nivel | Sube checklist/ejecuta cálculo/crea PECOSA/despacha/actúa según §4 |
| `409 Falta un cálculo operativo` | Modalidad con motor en `determinacion` | Ejecuta `POST /ayuda-humanitaria/calculos` en modo operativo |
| `409 La PECOSA debe estar DESPACHADA antes de registrar entregas por familia` | PECOSA `GENERADA` sin despacho | Ejecuta `POST /almacenes/salidas/{id}/despachar` |
| `422` al aprobar/devolver | Falta `aprobado`, o la `observacion`/`motivo` al devolver tiene menos de 10 caracteres | Ver §4 |

---

**Anterior:** [04 · Necesidades](04-necesidades.md) · **Siguiente:** [06 · Indicadores](06-indicadores.md)
