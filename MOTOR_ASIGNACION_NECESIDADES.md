# Motor de Asignación por Necesidades (v2.84.0)

> Guía operativa de las APIs nuevas: cómo se vinculan empadronamiento, necesidades,
> kits, asignación multinivel, PECOSA/entrega y trazabilidad. Sustituye en el flujo
> operativo al antiguo **motor de cálculo por kits** (`/motor-calculo*`,
> `regla_calculo_kit`), que queda histórico/solo lectura.
>
> Base: **Ley Nº 602, Art. 5** (atención prioritaria a gestantes, NNA, adultos
> mayores, personas con discapacidad/enfermedad) + **DS Nº 2342 Art. 19/32.h/61/63/67**
> (asistencia basada en EDAN, priorización por vulnerabilidad, almacenes,
> donación/transferencia trazable).

---

## 0. Qué cambia (y por qué)

| Antes (v2.57–v2.61)                                     | Ahora (v2.84)                                              |
|---------------------------------------------------------|------------------------------------------------------------|
| Motor evaluaba **población × kit** (`regla_calculo_kit`) | Motor evalúa **necesidad registrada × prioridad × stock**   |
| Salida: filas en `solicitud_articulo` (totales)         | Salida: `plan_asignacion` por familia + `solicitud_apoyo` por faltante |
| No miraba almacén ni territorio                          | Asignación multinivel: **Municipal → Departamental → Nacional → Otra Instancia** |
| No priorizaba                                            | Orden: `necesidad.prioridad ASC (1 alta primero)` → `score_vulnerabilidad DESC` |
| No había reserva ni escalado                             | **Sin reserva** (stock solo baja al despachar). Faltante dispara `solicitud_apoyo` automática |
| No había logística (peso/volumen/camión)                 | `plan-abastecimiento` devuelve estimación + pasos operativos + disgregación por localidad |

No se elimina nada del DB: `regla_calculo_kit`, `detalle_parametro_kit`,
`solicitud_articulo`, `ejecucion_calculo*` quedan como **solo lectura** para
auditar corridas históricas. El router nuevo **no** los toca.

---

## 1. Dónde encaja en el flujo VIDECI (7 niveles)

```
Paso 1-3  Recepción/Revisión/Validación EDAN (etapa ENVIADA)
   ↓
Paso 4  Evaluación Nacional  → nivel 'evaluacion'
   ↓
Paso 5  Determinación de ARTÍCULOS  → nivel 'determinacion'   ★ acá entra el motor ★
        - Antes: `POST /expedientes/{id}/motor-calculo`  (obsoleto en uso operativo)
        - Ahora: `POST /expedientes/{id}/asignacion/preview` y `/confirmar`
   ↓
Paso 6  Autorización  → nivel 'autorizacion'
   ↓
Paso 7  Almacén + Despacho  → niveles 'almacen' + 'despacho'
        - Generar PECOSA desde el plan confirmado
        - Despachar con FEFO (descontar stock real)
   ↓
Paso 8  Entrega/Acta  → nivel 'entrega'
   ↓
Paso 9  Cierre  → nivel 'cierre'
```

El motor **no** aprueba niveles; persiste el plan como insumo. La aprobación
sigue por `motor_aprobacion` (workflow `AYUDA_HUMANITARIA`).

---

## 2. Modelo de datos mínimo que introduce

```
rida.necesidad (EXISTENTE, fuente única de la demanda)
   ▲ id_familia (empadronamiento), id_articulo, cantidad, prioridad (1..3),
   ▲ estado (bool pendiente/completada), fuente (manual|motor)
   └─ + id_kit, personas_base, regla_calculo (v2.84: trazabilidad del cálculo)

rida.cat_kit + cat_kit_detalle             (BOM por persona, opcional)
   └─ condicion: TODOS | GESTANTE | LACTANTE | NNA_0_5 | ADULTO_MAYOR |
                 DISCAPACIDAD | SEXO_F/M | NNA_6_12

rida.parametro_prioridad                   (pesos de vulnerabilidad, Ley 602 art.5.7)

rida.plan_asignacion (cabecera)
   └─ id_plan UUID, id_solicitud, id_evento_rida, modo preview|confirmado,
      estado vigente|reemplazado|anulado, totales, id_usuario, fecha_creacion

rida.plan_asignacion_detalle (línea trazable por familia+necesidad+artículo)
   └─ id_necesidad, id_familia, id_edan_localidad, localidad, prioridad,
      score_vulnerabilidad, personas_base, requerido, atendido_previo, brecha,
      asignado, faltante, id_almacen, nivel_origen, estado_linea, id_entrega,
      id_entrega_detalle, motivo_faltante

rida.solicitud_apoyo + _detalle            (escalamiento por faltante)
   └─ nivel_origen, nivel_destino, cantidad_faltante, familias_afectadas,
      localidad_resumen, estado PENDIENTE→ENVIADA→ATENDIDA|RECHAZADA|CANCELADA
```

**NO** hay reserva de stock: `almacen_stock` solo baja con el movimiento
`SALIDA` de la PECOSA despachada (trigger `fn_almacen_stock_update`).

---

## 3. Flujo operativo recomendado (end-to-end)

```
0  Evento RIDA declarado + formulario EDAN + solicitud AYUDA_HUMANITARIA en
   etapa ENVIADA (con checklist instancia 1 completo).
1  EMPADRONAMIENTO  → familia/integrante (gestante, lactante, edad, etc.)
                     [APIs: /api/v2/rida/empadronamiento/*]
2  NECESIDADES por familia:  prioridad (1 alta / 2 media / 3 baja), artículo,
                     cantidad, estado=false (pendiente)
                     [APIs: /api/v2/rida/necesidades/familias/{id}/necesidades]
                     (opcional: usar motor_necesidades para pre-cargar
                      cantidad = ceil(base*dias*integrantes_elegibles))
3  (opcional) registrar KIT BOM por persona:
                     [POST /api/v2/ayuda-humanitaria/kits]
4  PREVIEW asignación (no escribe, no reserva):
                     [POST /api/v2/ayuda-humanitaria/expedientes/{id}/asignacion/preview]
   → revisa totales, por_localidad, solicitudes_apoyo y ajusta si hace falta
   → si el municipio no tiene stock: el plan ya marca FALTANTE y propone el
     nivel destino al que escalar
5  CONFIRMAR asignación (persiste plan_vigente, NO reserva):
                     [POST /api/v2/ayuda-humanitaria/expedientes/{id}/asignacion/confirmar]
   → reemplaza planes previos (estado='reemplazado') y genera `solicitud_apoyo`
     por faltante consolidado por artículo/destino
6  PLAN DE ABASTECIMIENTO (logística):
                     [POST /api/v2/ayuda-humanitaria/expedientes/{id}/plan-abastecimiento]
   → mismo cálculo + estimación_logistica (kg, m3, camiones) + pasos operativos
7  Generar PECOSA desde el plan (reusa AlmacenesService):
                     [POST /api/v2/ayuda-humanitaria/expedientes/{id}/ordenes-despacho]
   o manual consolidando `GET /asignacion/planes/{id_plan}/consolidado`
8  DESPACHAR (baja stock real) y ACTA:
                     [POST /api/v2/ayuda-humanitaria/ordenes/{id_entrega}/despachar]
                     [POST /api/v2/ayuda-humanitaria/ordenes/{id_entrega}/acta]
9  FALTANTES → seguimiento de solicitud_apoyo y re-ejecución del preview
   cuando ingrese donación/transferencia (NEA).
```

> La **necesidad manda**: si no está registrada en `rida.necesidad` (manual o
> motor), la familia no entra al plan. Esto cumple DS 2342 Art. 61 ("debe
> responder a las necesidades y prioridades de la población") y Art. 67.d
> (evidencia de necesidad).

---

## 4. Las APIs nuevas (tag Swagger: `RIDA > Asignación por Necesidades (v2.84)`)

### 4.1 Catálogos

#### `GET /api/v2/ayuda-humanitaria/kits` — Listar kits
**Listado dinámico** (paginado por defecto; `todos=true` para catálogo completo).

| Parámetro | Tipo | Default | Descripción |
|---|---|---|---|
| `limit` | int (1..500) | 100 | Cantidad (más recientes primero por `fecha_creacion DESC`) |
| `skip` | int ≥0 | 0 | Offset |
| `todos` | bool | false | Sin paginar |
| `id_categoria_ayuda` | int | – | Filtra por categoría |
| `objetivo` | `POR_PERSONA` \| `POR_FAMILIA` | – | Tipo de kit |
| `q` | string | – | Búsqueda en `codigo` o `nombre` (ILIKE) |
| `activo` | bool | – | Solo activos/inactivos |

Respuesta `{success, message, data:[{...kit, categoria, detalles:[...]}], total}`.

#### `POST /api/v2/ayuda-humanitaria/kits` — Crear kit (roles 1/2)
```json
{
  "codigo": "KIT-ALIM-BOL-01",
  "nombre": "Kit Alimentario Familiar (Bolívar)",
  "objetivo": "POR_PERSONA",
  "base_normativa": "Ley 602 art.5.7; DS 2342 art.61",
  "detalles": [
    {"id_articulo": 15, "cantidad_por_persona": 0.4, "condicion": "TODOS"},
    {"id_articulo": 13, "cantidad_por_persona": 0.2, "condicion": "NNA_0_5"}
  ]
}
```
Un mismo `id_articulo` puede aparecer más de una vez con distinta `condicion`
(UNIQUE `id_kit + id_articulo + condicion`).

#### `GET/PUT /api/v2/ayuda-humanitaria/kits/{id_kit}`
Detalle y actualización (PUT **reemplaza** la lista `detalles` completa).

#### `POST /api/v2/ayuda-humanitaria/kits/{id_kit}/calcular-familia/{id_familia}`
**No persiste.** Devuelve cuántos integrantes cumplen cada condición (desde
empadronamiento) y la cantidad sugerida por artículo.

```json
{
  "id_familia": 29, "kit": "Kit Alimentario Familiar", "objetivo": "POR_PERSONA",
  "personas_base_familia": 6,
  "detalle": [
    {"articulo": "Arroz", "condicion": "TODOS",     "cantidad_por_persona": 0.4, "personas_elegibles": 6, "cantidad_sugerida": 2.4},
    {"articulo": "Fideo", "condicion": "NNA_0_5",   "cantidad_por_persona": 0.2, "personas_elegibles": 2, "cantidad_sugerida": 0.4}
  ]
}
```
Se usa al **registrar la necesidad** (`POST /rida/necesidades/familias/{id}/necesidades`)
para fijar `cantidad` con criterio trazable.

### 4.2 Parámetros de vulnerabilidad (catálogo Ley 602 art.5.7)

#### `GET /api/v2/ayuda-humanitaria/parametros-prioridad?solo_activos=`
**Catálogo → devuelve COMPLETO**, sin paginar (regla del skill `api-get-listados`).
Semilla v2.84: `GESTANTE=30, NNA_0_5=25, DISCAPACIDAD=25, ADULTO_MAYOR=20,
LACTANTE=15, ENFERMEDAD_CRONICA=15, NNA_6_17=10, JEFE_HOGAR_FEM=10`.

#### `POST/PUT/DELETE /api/v2/ayuda-humanitaria/parametros-prioridad[/{id}]`
Roles 1/2. `POST` es **upsert por `clave`**. `DELETE` es lógico (`activo=FALSE`).
El score se recalcula en la **próxima** corrida del motor.

### 4.3 Motor de asignación (reemplaza a `motor-calculo`)

#### `POST /api/v2/ayuda-humanitaria/expedientes/{id_solicitud}/asignacion/preview`
Cuerpo (todo opcional):
```json
{
  "solo_pendientes": true,
  "id_municipio": null,
  "id_edan_localidad": null,
  "prioridad_max": 3,
  "id_categoria_ayuda": null,
  "persistir": false
}
```
**No escribe** nada. Devuelve:
```json
{
  "id_solicitud": 2, "id_evento_rida": 15, "modo": "preview",
  "evento": {...},
  "parametros": { "prioridad": "...", "vulnerabilidad": "...",
                  "stock": "disponible_real_sin_reserva", "escalamiento": "MUNICIPAL→DEPARTAMENTAL→NACIONAL→OTRA_INSTANCIA" },
  "totales": { "lineas":21, "familias":7, "requerido":67.0, "asignado":38.0,
               "faltante":22.0, "cobertura_pct":56.72,
               "peso_total_kg":..., "volumen_total_m3":... },
  "consolidado": [{id_articulo,articulo,unidad,id_almacen,almacen,nivel_origen,requerido,asignado,faltante,familias,localidades,peso_kg,volumen_m3,estado_linea}, ...],
  "por_localidad": [{localidad,familias,personas_base,requerido,asignado,faltante,peso_kg,volumen_m3,prioridad_maxima}, ...],
  "solicitudes_apoyo": [{nivel_origen,nivel_destino,id_articulo,articulo,cantidad_faltante,prioridad_maxima,localidades,familias_afectadas}, ...],
  "detalle": [{id_necesidad,id_familia,localidad,prioridad_necesidad,score_vulnerabilidad,personas_base,requerido,atendido_previo,brecha,asignado,faltante,id_almacen,nivel_origen,estado_linea,motivo_faltante}, ...]
}
```

Orden del `detalle` (lo pediste explícito): **prioridad ASC (1→3) → score
vulnerabilidad DESC → localidad → id_familia → id_necesidad**.

#### `POST /api/v2/ayuda-humanitaria/expedientes/{id_solicitud}/asignacion/confirmar`
Igual preview + **persiste** `plan_asignacion` (modo `confirmado`) y
`plan_asignacion_detalle`. Los planes previos pasan a `estado='reemplazado'`.
Genera `solicitud_apoyo` (estado `PENDIENTE`) por cada faltante consolidado.

### 4.4 Planes (listado + trazabilidad)

#### `GET /api/v2/ayuda-humanitaria/expedientes/{id_solicitud}/asignacion/planes`
Listado dinámico (más recientes primero): `limit/skip/todos/modo/estado/fecha_desde/fecha_hasta`.

#### `GET /api/v2/ayuda-humanitaria/asignacion/planes/{id_plan}`
Cabecera + `detalle` (líneas ordenadas por prioridad/score) + `solicitudes_apoyo`.

#### `DELETE /api/v2/ayuda-humanitaria/asignacion/planes/{id_plan}`
Anula el plan (`estado='anulado'`) y cancela apoyos PENDIENTE asociados.

#### `GET /api/v2/ayuda-humanitaria/asignacion/planes/{id_plan}/consolidado`
Por `artículo + almacén + nivel`. Es la lista de picking para PECOSA. Incluye
`peso_total_kg`, `volumen_total_m3`, `familias`, `localidades`, `prioridad_maxima`.

#### `GET /api/v2/ayuda-humanitaria/asignacion/planes/{id_plan}/localidades`
Disgregación por localidad (para **entregas por localidad**). Orden:
prioridad_maxima ASC → faltante DESC → localidad.

#### `GET /api/v2/ayuda-humanitaria/asignacion/planes/{id_plan}/faltantes`
Solo las líneas con `faltante > 0` (ordenadas por prioridad y score).

### 4.5 Escalamiento multinivel

#### `GET /api/v2/ayuda-humanitaria/asignacion/solicitudes-apoyo`
Listado dinámico. Filtros:
`limit/skip/todos, id_plan, id_evento_rida, id_solicitud, estado,
nivel_origen, nivel_destino, fecha_desde, fecha_hasta`.

#### `PUT /api/v2/ayuda-humanitaria/asignacion/solicitudes-apoyo/{id}`
Cambiar estado: `PENDIENTE → ENVIADA → ATENDIDA | RECHAZADA | CANCELADA`.

### 4.6 Plan de abastecimiento RIDA (logística + guía operativa)

#### `POST /api/v2/ayuda-humanitaria/expedientes/{id_solicitud}/plan-abastecimiento`
Devuelve todo lo del preview **más**:
```json
{
  "estimacion_logistica": {
    "peso_total_kg": ..., "volumen_total_m3": ...,
    "camiones_estimados_por_peso_3_5t": ..., "camiones_estimados_por_volumen_20m3": ...,
    "camiones_estimados_recomendados": ..., "familias_total": ...,
    "nota": "Estimación referencial. Ajustar con capacidad real de vehículo y ruta."
  },
  "pasos_operativos": [
    {"orden":1,"paso":"Validar empadronamiento y necesidades por familia (fuente)"},
    {"orden":2,"paso":"Ejecutar asignación por prioridad (alta→baja) y vulnerabilidad"},
    {"orden":3,"paso":"Verificar stock por almacén (municipal→departamental→nacional)"},
    {"orden":4,"paso":"Generar PECOSA por almacén desde consolidado asignado"},
    {"orden":5,"paso":"Despachar (FEFO, registro SALIDA, evidencia) por localidad"},
    {"orden":6,"paso":"Registrar acta/firma/foto/GPS por familia"},
    {"orden":7,"paso":"Emitir solicitud de apoyo por faltantes a nivel superior"}
  ]
}
```

---

## 5. Reglas que aplica el motor

1. **Fuente = necesidad registrada.** Sin fila en `rida.necesidad` (estado=false)
   no hay línea. Nunca se inventa demanda desde población.
2. **Prioridad 1 alta primero** (Ley 602 art.5.1). Dentro del mismo nivel
   (1↔1) desempata `score_vulnerabilidad DESC`. La vulnerabilidad **refuerza**,
   no reemplaza la prioridad.
3. **Vulnerabilidad (Ley 602 art.5.7)**: gestante (30), NNA 0–5 (25),
   discapacidad (25), adulto mayor (20), lactante (15), enfermedad crónica (15),
   NNA 6–17 (10), jefatura femenina (10). Pesos configurables en
   `parametro_prioridad` (roles 1/2).
4. **Sin reserva.** `almacen_stock` refleja solo movimientos. El `plan_asignacion`
   no bloquea; si dos solicitudes se confirman en paralelo la asignación puede
   divergir del stock al despachar → se replanifica.
5. **Escalamiento** (Ley 602 art.5.4 subsidiariedad):
   `MUNICIPAL → DEPARTAMENTAL → NACIONAL → OTRA_INSTANCIA`. El nivel destino se
   registra en `solicitud_apoyo` automáticamente por cada faltante consolidado.
6. **Donaciones** (DS 2342 art.61): ingresa como `NEA` con `DONACION` (origen,
   cantidad, valor, características, vigencia — ya validado por `AlmacenesService`)
   y se **re-ejecuta** el motor para la brecha restante.
7. **Atendido previo**: si `entrega_beneficiario` ya despachó parte para la
   misma familia+artículo en el evento, esa cantidad se resta del `requerido`
   (`brecha = requerido − atendido_previo`).
8. **Completar necesidad**: al cerrar el acta, si `brecha==0` debe marcarse
   `necesidad.estado=true` (operación manual o endpoint del servicio de
   necesidades ya existente).
9. **Trazabilidad DS 2342 art.67**: cada línea del plan queda ligada a
   `id_necesidad, id_familia, id_articulo, id_almacen, lote (en PECOSA),
   id_entrega, id_entrega_detalle`. Cumple control social y fiscalización.

---

## 6. Ejemplo end-to-end (curl)

```bash
TOKEN=...   # usuario rol 1 o 2 (config) / 3, 9, 14 (operación con scope)
BASE=http://localhost:8000/api/v2
SOL=2

# 1) Verificar necesidades pendientes del expediente
curl -H "Authorization: Bearer $TOKEN" \
  "$BASE/ayuda-humanitaria/expedientes/$SOL" | jq '.data.tiene_motor, .data.badge'

# 2) Preview de asignación (no toca BD)
curl -X POST -H "Authorization: Bearer $TOKEN" \
  "$BASE/ayuda-humanitaria/expedientes/$SOL/asignacion/preview" \
  -d '{"solo_pendientes": true}' | jq '{totales, por_localidad, solicitudes_apoyo}'

# 3) Confirmar el plan (persiste, reemplaza planes previos, genera solicitud_apoyo)
PLAN=$(curl -s -X POST -H "Authorization: Bearer $TOKEN" \
  "$BASE/ayuda-humanitaria/expedientes/$SOL/asignacion/confirmar" \
  -d '{"solo_pendientes": true}' | jq -r '.data.id_plan')

# 4) Consolidado para picking + por localidad
curl -H "Authorization: Bearer $TOKEN" \
  "$BASE/ayuda-humanitaria/asignacion/planes/$PLAN/consolidado" | jq

curl -H "Authorization: Bearer $TOKEN" \
  "$BASE/ayuda-humanitaria/asignacion/planes/$PLAN/localidades" | jq

# 5) Falta stock en municipio: ver qué se escaló
curl -H "Authorization: Bearer $TOKEN" \
  "$BASE/ayuda-humanitaria/asignacion/solicitudes-apoyo?estado=PENDIENTE&id_plan=$PLAN" | jq

# 6) Logística
curl -X POST -H "Authorization: Bearer $TOKEN" \
  "$BASE/ayuda-humanitaria/expedientes/$SOL/plan-abastecimiento" \
  -d '{}' | jq '.data.estimacion_logistica'

# 7) Generar PECOSA (usa flujo existente de almacenes, con FEFO)
#    desde el consolidado (una PECOSA por almacén)
curl -X POST -H "Authorization: Bearer $TOKEN" \
  "$BASE/ayuda-humanitaria/expedientes/$SOL/ordenes-despacho" \
  -d '{"id_almacen":7,"serie":[{"id_articulo":13,"cantidad":20.0},
                                {"id_articulo":15,"cantidad":15.0}]}'

# 8) Despachar (baja stock real) y cerrar acta
curl -X POST -H "Authorization: Bearer $TOKEN" \
  "$BASE/ayuda-humanitaria/ordenes/<ID_ENTREGA>/despachar" -d '{}'
curl -X POST -H "Authorization: Bearer $TOKEN" \
  "$BASE/ayuda-humanitaria/ordenes/<ID_ENTREGA>/acta" -d '{...}'

# 9) Cuando ingrese donación (NEA) al nivel superior, re-ejecutar
curl -X POST -H "Authorization: Bearer $TOKEN" \
  "$BASE/ayuda-humanitaria/expedientes/$SOL/asignacion/preview" \
  -d '{"solo_pendientes": true}' | jq '.data.totales'
```

---

## 7. Dónde NO entra el motor

- **No** modifica `solicitud`, `entrega`, `almacen_stock`, `almacen_movimiento`.
- **No** aprueba niveles del workflow (eso sigue por `motor_aprobacion`).
- **No** reemplaza el `motor_necesidades` (v2.61) — ese motor **pre-carga**
  necesidades; el motor de asignación **las consume**. Se pueden usar ambos:
  correr `motor-necesidades` para generar las filas de necesidad y luego
  `asignacion/preview|confirmar` para asignar contra stock.
- **No** reserva stock: no existe tabla de reserva y `disponible` es el real.
- **No** usa `regla_calculo_kit` / `detalle_parametro_kit` (v2.57). Esas tablas
  quedan solo lectura histórica.

---

## 8. Errores esperados

| HTTP | Cuándo |
|---|---|
| 401 | Sin token |
| 403 | Usuario sin permiso RIDA, o fuera del scope geográfico de la solicitud |
| 404 | Expediente/evento/kit/plan no encontrados |
| 409 | Kit duplicado por código; plan ya anulado al intentar anularlo de nuevo |
| 422 | `parametro_prioridad` sin `clave`; solicitud de apoyo sin `estado` |

---

## 9. Reporte de cobertura mejorado (v2.84)

`cobertura_necesidades_rida` (almacenes) ahora acepta `id_almacen` y
`desglosar_prioridad=true` para cortar el stock por almacén/territorio y
desagregar por `prioridad` (1→2→3). Respuesta incluye `prioridad` por línea.

```bash
curl -H "Authorization: Bearer $TOKEN" \
  "$BASE/almacenes/reportes/cobertura-necesidades?id_evento_rida=15&desglosar_prioridad=true" | jq
```

---

## 10. Pendientes explícitos (marcados "PENDIENTE")

- Integrar `necesidad.estado=true` automáticamente al cerrar acta si la brecha
  quedó en cero (hoy es manual vía `PUT /rida/necesidades/necesidades/{id}`).
- End-point `POST /expedientes/{id}/ordenes-despacho/generar-desde-plan` (una
  sola PECOSA por almacén desde el `consolidado`). Hoy se arma a mano leyendo
  el consolidado y llamando `crear_pecosa`.
- Perfiles por nivel para confirmar/escalar (`solicitud_apoyo`) alineados con
  los roles 1/2/3/9/14 del workflow `AYUDA_HUMANITARIA`.
- Peso/volumen unitario por artículo: validar con el catálogo oficial de
  VIDECI para que la estimación de camiones sea precisa (hoy 3.5 t / 20 m³ por
  default).

## 11. Control de cambios

| Fecha      | Versión | Cambios |
|------------|---------|---------|
| 2026-12-05 | v2.84.0 | Nuevo motor de asignación por necesidades con prioridad (Ley 602), escalamiento multinivel, kits BOM por persona, solicitud de apoyo y plan de abastecimiento. APIs bajo tag `RIDA > Asignación por Necesidades (v2.84)`. Motor-calculo (v2.57) pasa a solo lectura. |
