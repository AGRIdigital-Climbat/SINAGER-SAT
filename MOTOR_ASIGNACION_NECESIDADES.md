# Motor UNICO de Asignación por Necesidades (v2.85.0)

> Guía operativa. Un solo motor: **kit × empadronamiento → asignación contra stock**.
> Sustituye en su totalidad a los motores previos:
> - v2.57 `motor.py` (población × kit → `solicitud_articulo`): **BORRADO**.
> - v2.61 `motor_necesidades.py` (reglas sueltas → `rida.necesidad`): **BORRADO**.
> - Tablas `regla_calculo_kit`, `detalle_parametro_kit`, `regla_calculo_version`,
>   `ejecucion_calculo(_detalle)`, `regla_necesidad`, `solicitud_articulo`: **DROP**.
>
> Base legal: **Ley Nº 602** Art. 5 (prioriza la vida + atención prioritaria a
> vulnerables) + **DS Nº 2342** Art. 19/32.h/61/63/67 (EDAN, almacenes,
> donaciones trazables, transferencia a damnificados verificados).

---

## 0. Modelo en dos etapas (un solo motor)

```
E1  ¿Qué se necesita?   KIT geográfico (cat_kit) × EMPADRONAMIENTO
    (sin mirar stock)    ↓
                        rida.necesidad (fuente='motor', id_kit, personas_base)
                        (opcional: persistir o solo calcular en memoria)

E2  ¿Qué puedo entregar ya?   rida.necesidad × ALMACEN_STOCK REAL
    (sin reserva)              ↓
                                rida.plan_asignacion + _detalle
                                rida.solicitud_apoyo (por faltante)
    ↓
    PECOSA → despachar (baja stock via trigger) → acta (foto/GPS/firma)
```

El motor vive en **`api/ayuda_humanitaria/motor_asignacion.py`** (un solo
módulo, dos funciones: `calcular_necesidades_desde_kits` y `ejecutar_asignacion`).

---

## 1. Catálogo de kits geográficos (A3)

Un kit es un **BOM por familia** y/o **por persona** que aplica según su
**alcance territorial**:

| `alcance`        | Columna obligatoria   | Uso típico |
|------------------|-----------------------|------------|
| `MUNICIPAL`      | `id_municipio`        | Lo registra la UGR (rol 6). Ej: "Kit inundación SCZ" |
| `DEPARTAMENTAL`  | `id_departamento`     | Lo crea VIDECI (rol 1/2/3/9) para un departamento completo |
| `ZONA`           | `id_zona`             | Altiplano ≠ Valles ≠ Chaco ≠ Amazonía; aplica a todos los municipios de la zona |
| `NACIONAL`       | todos NULL            | Fallback universal |

### Resolución del kit aplicable a una familia

```
1. MUNICIPIO exacto de la familia
2. ZONA que contenga al municipio (via rida.cat_zona_municipio)
3. DEPARTAMENTO
4. NACIONAL
5. Si no hay → alerta SIN_KIT_CONFIGURADO
```

Desempate dentro del mismo nivel: `prioridad_resolucion ASC, fecha_creacion DESC`.

### Zonas geográficas (semilla)

| Codigo             | Nombre             | Altitud media |
|--------------------|--------------------|---------------|
| `ALTIPLANO`        | Altiplano          | 3.700 m       |
| `VALLES`           | Valles             | 2.500 m       |
| `CHACO`            | Chaco              | 300 m         |
| `AMAZONIA`         | Amazonía           | 200 m         |
| `LLANOS_ORIENTALES`| Llanos orientales  | 250 m         |
| `SUBANDINO`        | Subandino / Yungas | 1.500 m       |

Los municipios se asocian por `POST /zonas-geograficas/{id}/municipios`
(roles 1/2).

### BOM del kit (`cat_kit_detalle`)

| Columna           | Semántica |
|-------------------|-----------|
| `id_articulo`     | Artículo del catálogo `rida.cat_articulo` |
| `cantidad_base`   | Cantidad por unidad_base |
| `unidad_base`     | `POR_FAMILIA` (1× familia) o `POR_PERSONA` (× personas_elegibles) |
| `condicion`       | `TODOS`, `GESTANTE`, `LACTANTE`, `NNA_0_5`, `NNA_6_12`, `ADULTO_MAYOR`, `DISCAPACIDAD`, `SEXO_F`, `SEXO_M` |
| `unidad`          (opcional) | Sobrescribe la unidad del artículo (default `cat_articulo.unidad_de_medida`) |

**Ejemplo — "Kit inundación SCZ"**:

```json
{
  "codigo": "KIT-SCZ-01", "nombre": "Kit inundación Santa Cruz",
  "alcance": "MUNICIPAL", "id_municipio": 70101,
  "objetivo": "POR_FAMILIA",
  "base_normativa": "Ley 602 art.5; DS 2342 art.61",
  "detalles": [
    {"id_articulo": 15, "cantidad_base": 2.0, "unidad_base": "POR_PERSONA", "condicion": "TODOS"},
    {"id_articulo": 13, "cantidad_base": 1.0, "unidad_base": "POR_PERSONA", "condicion": "TODOS"},
    {"id_articulo": 23, "cantidad_base": 1.0, "unidad_base": "POR_FAMILIA", "condicion": "TODOS"},
    {"id_articulo": 26, "cantidad_base": 2.0, "unidad_base": "POR_PERSONA", "condicion": "TODOS"},
    {"id_articulo": 30, "cantidad_base": 1.0, "unidad_base": "POR_PERSONA", "condicion": "GESTANTE"},
    {"id_articulo": 31, "cantidad_base": 1.0, "unidad_base": "POR_PERSONA", "condicion": "NNA_0_5"}
  ]
}
```

---

## 2. Motor Etapa 1 — Calcular necesidades desde kit × empadronamiento

**Endpoint**: `POST /api/v2/ayuda-humanitaria/kits/calcular-necesidades`

Solo lectura si `dry_run=true` (default). Si `persistir_en_necesidad=true`
escribe en `rida.necesidad`.

Body completo:

```json
{
  "id_evento_rida": 15,           // o "id_solicitud": 2
  "id_municipio": null,
  "id_departamento": null,
  "id_edan_localidad": null,
  "id_categoria_ayuda": null,
  "id_kit_forzado": null,         // si EXPLICITO, fuerza este kit
  "resolucion_kit": "AUTOMATICA", // AUTOMATICA | EXPLICITO
  "prioridad_por_defecto": 2,     // 1|2|3
  "prioridad_por_perfil": null,   // v2.85.1 opcional: {"GESTANTE":1,"NNA_0_5":1,...}
  "con_desglose_personas": false,
  "incluir_familias": true,
  "limit_familias": 20, "limit_articulos": 50, "todos": false,
  "persistir_en_necesidad": false,
  "forzar_manual": false
}
```

### Priorización (v2.85.1)

`prioridad_por_perfil` es un **mapa opcional** perfil → prioridad (1..3):

```json
{
  "GESTANTE": 1,
  "NNA_0_5": 1,
  "DISCAPACIDAD": 1,
  "ADULTO_MAYOR": 2
}
```

Para cada familia, si al menos un integrante tiene alguno de esos perfiles
detectado en el empadronamiento, la prioridad de sus líneas pasa a ser:

```
prioridad = min(prioridad_por_defecto, min(prioridad_por_perfil[p] for p in presentes))
```

**Nunca sube** una prioridad por encima del default: solo la hace más urgente.

Ejemplo: default 2, familia con gestante → `min(2, 1) = 1` (alta).
Familia sin ningún perfil mapeado → 2 (default).

La prioridad marcada manualmente por el UGR en `POST /rida/empadronamiento/sync`
o `POST /rida/necesidades/familias/{id}/necesidades` **no se toca**: el motor
sólo escribe filas `fuente='motor'`. Las `fuente='manual'` se conservan salvo
`forzar_manual=true`.

**Fórmula por línea del BOM**:
```
if unidad_base == 'POR_FAMILIA':
    cantidad = ceil(cantidad_base)                # siempre 1× familia
elif unidad_base == 'POR_PERSONA':
    n_elegibles = COUNT(integrante WHERE condicion)   # empadronamiento
    cantidad = ceil(cantidad_base × n_elegibles)
```

**Respuesta** (dry_run):

```json
{
  "rida": {
    "id_evento_rida": 15, "codigo": "070101/2026/003-R",
    "municipio": "Santa Cruz de la Sierra",
    "departamento": "Santa Cruz",
    "tipo_evento": "Inundación"
  },
  "parametros": {
    "resolucion_kit": "AUTOMATICA", "prioridad_por_defecto": 2,
    "fuente_orden": "familia -> kit aplicable (MUNICIPAL→ZONA→DEPARTAMENTAL→NACIONAL)",
    "unidad_base": "POR_FAMILIA=1x, POR_PERSONA=cantidad_base × personas_elegibles",
    "redondeo": "ceil"
  },
  "totales": {
    "familias": 8, "personas": 27, "requerido": 62.0,
    "perfiles_vulnerables_familias": {
      "GESTANTE": 2, "LACTANTE": 5, "NNA_0_5": 5, "NNA_6_17": 5,
      "ADULTO_MAYOR": 2, "DISCAPACIDAD": 4, "ENFERMEDAD_CRONICA": 3,
      "JEFE_HOGAR_FEM": 3
    },
    "perfiles_vulnerables_personas": {...},
    "peso_kg": 0, "volumen_m3": 0
  },
  "por_localidad": [
    {
      "id_edan_localidad": 325643,
      "localidad": "Comunidad San Miguel",
      "totales_localidad": {"familias": 2, "personas": 11, "requerido": 19.0,
                            "vulnerabilidades": ["GESTANTE","NNA_0_5","DISCAPACIDAD","JEFE_HOGAR_FEM"]},
      "por_articulo": [
        {"id_articulo": 15, "articulo": "Arroz", "requerido": 13.0,
         "familias": 2, "vulnerables_afectados": 2, "peso_kg": 0, "volumen_m3": 0,
         "por_prioridad": {"1": 0, "2": 13, "3": 0}}
      ],
      "por_perfil_vulnerable": [
        {"perfil":"GESTANTE","familias":1,"personas":1,"resaltar":true},
        {"perfil":"LACTANTE","familias":1,"personas":1,"resaltar":true},
        {"perfil":"NNA_0_5","familias":1,"personas":2,"resaltar":true},
        {"perfil":"NNA_6_17","familias":0,"personas":0,"resaltar":false},
        {"perfil":"ADULTO_MAYOR",...}, {"perfil":"DISCAPACIDAD",...},
        {"perfil":"ENFERMEDAD_CRONICA",...}, {"perfil":"JEFE_HOGAR_FEM",...}
      ],
      "por_prioridad": [
        {"prioridad":1, "familias":1, "personas":6, "requerido":10.0},
        {"prioridad":2, "familias":1, "personas":5, "requerido":9.0},
        {"prioridad":3, "familias":0, "personas":0, "requerido":0}
      ],
      "familias": [
        {"id_familia":29, "personas_base":6,
         "vulnerabilidades":["GESTANTE","NNA_0_5","JEFE_HOGAR_FEM"],
         "score_vulnerabilidad":140, "resaltar":true,
         "total_requerido":29.0,
         "articulos":[{"id_articulo":15,"articulo":"Arroz","cantidad":12,"prioridad":2,"resaltar":true}]}
      ]
    }
  ],
  "alertas": [],
  "persistidas": null
}
```

Si `persistir_en_necesidad=true`, `persistidas=N` filas escritas (o actualizadas) en
`rida.necesidad` con `fuente='motor'`, `id_kit=<>`, `personas_base=<>`,
`regla_calculo='KIT:<codigo>:v<version>'`. Regla de reemplazo:

- **Conserva** `fuente='manual'` (no se toca sin `forzar_manual=true`).
- **Reemplaza** `fuente='motor'` del mismo `(id_familia, id_articulo, id_kit)`.
- Si un kit dejó de cubrir un artículo para una familia, esa fila `motor` no se
  toca (se queda como histórico hasta que el operador la borre manualmente).

---

## 3. Motor Etapa 2 — Asignación contra stock (sin reserva)

**Endpoints**:
- `POST /expedientes/{id_solicitud}/asignacion/preview` (no escribe)
- `POST /expedientes/{id_solicitud}/asignacion/confirmar` (escribe `plan_asignacion`)

Body (`AsignacionRequest`):
```json
{
  "solo_pendientes": true,
  "id_municipio": null, "id_departamento": null, "id_edan_localidad": null,
  "id_categoria_ayuda": null,
  "prioridad_max": 3,
  "nivel_almacen": null,     // MUNICIPAL | DEPARTAMENTAL | NACIONAL
  "con_desglose_personas": false,
  "incluir_familias": true,
  "limit_familias": 20, "limit_articulos": 50, "todos": false
}
```

**Reglas**:
1. Fuente = `rida.necesidad` vigente (manual + motor) con `estado=false`.
2. Orden: `prioridad ASC (1→3)` → `score_vulnerabilidad DESC` (desempate) →
   `fecha_creacion ASC` → `id_familia ASC`.
3. Atendido previo se resta (desde `entrega_beneficiario` de entregas DESPACHADA
   / ENTREGADA / CERRADA del mismo evento).
4. **Sin reserva**. `disponible = almacen_stock.cantidad_disponible` al momento
   (pool mutable por artículo, se agota en la misma corrida).
5. Escalamiento: **MUNICIPAL → DEPARTAMENTAL → NACIONAL**. Los almacenes
   municipales = `rida.almacen` del municipio del evento. Departamentales =
   mismo `id_departamento` distinto municipio. Nacionales = otros.
6. Faltante: línea con `estado_linea='PARCIAL'` o `'FALTANTE'` +
   `motivo_faltante`. Al confirmar se consolida en `solicitud_apoyo`.
7. El plan se guarda en `rida.plan_asignacion` (modo=`confirmado`, estado=`vigente`)
   y `rida.plan_asignacion_detalle`. Un nuevo `confirmar` **reemplaza** (estado
   anterior→`reemplazado`). **No** altera `almacen_stock`.

**Respuesta**: formato §2 con las claves adicionales `brecha_por_nivel`,
`consolidado` (para PECOSA), `solicitudes_apoyo`, `estimacion_logistica`,
`pasos_operativos`, y `asignado_municipal`/`asignado_departamental`/`asignado_nacional`
en cada línea.

---

## 4. Los dos REPORTES que pediste

### 4.1 `GET /reportes/que-se-necesita/{id_evento_rida}` (Etapa 1, sin stock)

Solo lectura. Filtros:

```
?municipio=             (override; default el municipio del evento)
&id_edan_localidad=     (una localidad específica)
&id_categoria_ayuda=
&prioridad=1|2|3
&con_desglose_personas=false
&incluir_familias=true
&limit_familias=20 &limit_articulos=50 &todos=false
```

Devuelve la misma forma que §2 (sin `consolidado` ni `solicitudes_apoyo`
porque **no mira stock**).

### 4.2 `GET /reportes/que-puedo-entregar/{id_evento_rida}` (Etapa 2, con stock y municipio)

Solo lectura. **Énfasis en el municipio** y su escalado. Filtros:

```
?municipio=             (override)
&departamento=
&id_edan_localidad=
&id_categoria_ayuda=
&prioridad=1|2|3
&nivel_almacen=MUNICIPAL|DEPARTAMENTAL|NACIONAL    ★ (cambia alcance del stock)
&con_desglose_personas=false
&incluir_familias=true
&limit_familias=20 &limit_articulos=50 &todos=false
```

Devuelve **RIDA → municipio (bloque dedicado con sus almacenes) → localidad →
{artículo, perfil vulnerable, prioridad} → familias**:

```json
{
  "rida": {...},
  "municipio": {
    "municipio": "Santa Cruz de la Sierra",
    "id_municipio": 70101,
    "departamento": "Santa Cruz", "id_departamento": 7,
    "almacenes_propios": [{"id_almacen":7, "nombre":"Almacen UGR", "n_articulos":3, "n_unidades":35}],
    "almacenes_departamento": [{"id_almacen":4, "nombre":"Almacén departamental Santa Cruz", ...}],
    "almacen_nacional": {"id_almacen":1, "nombre":"Almacén Central VIDECI", ...}
  },
  "totales": {
    "requerido":112.0, "asignado":44.0,
    "asignado_municipal":35.0, "asignado_departamental":9.0, "asignado_nacional":0.0,
    "faltante":68.0,
    "cobertura_pct":39.29, "cobertura_pct_municipal":31.25,
    "perfiles_vulnerables_familias":{...}
  },
  "por_localidad": [
    {
      "id_edan_localidad": 325643, "localidad": "Comunidad San Miguel",
      "totales_localidad": {"requerido":29.0, "asignado":23.0,
                            "asignado_municipal":15.0, "asignado_departamental":8.0,
                            "asignado_nacional":0.0, "faltante":6.0,
                            "vulnerables_afectados":2, "resaltar":true,
                            "prioridad_maxima":1},
      "por_articulo": [
        {"id_articulo":15,"articulo":"Arroz",
         "requerido":13.0,"brecha":13.0,
         "asignado_municipal":8.0,"asignado_departamental":0.0,"asignado_nacional":0.0,
         "disponible_municipal":15.0,"disponible_departamental":0.0,"disponible_nacional":0.0,
         "faltante":5.0,
         "recomendacion":"ESCALAR_A_DEPARTAMENTAL",
         "posible_reorden":false,
         "peso_kg":0.0, "volumen_m3":0.0,
         "familias_afectadas":2, "familias_vulnerables_afectadas":2, "resaltar":true}
      ],
      "por_perfil_vulnerable": [ /* siempre los 8, resaltar true/false */ ],
      "por_prioridad": [ /* siempre 1,2,3 */ ],
      "familias": [ /* paginado */ ]
    }
  ],
  "consolidado": [ /* para PECOSA */ ],
  "solicitudes_apoyo": [ /* generadas por el confirm */ ],
  "brecha_por_nivel": {
    "solo_municipal": {"asignable":35.0, "faltante":77.0, "cobertura_pct":31.25},
    "municipal_mas_depto": {"asignable":44.0, "faltante":68.0, "cobertura_pct":39.29},
    "hasta_nacional": {"asignable":44.0, "faltante":68.0, "cobertura_pct":39.29},
    "con_otras_instancias": {"asignable":44.0, "faltante":68.0, "cobertura_pct":39.29,
                              "nota":"Requiere donacion/transferencia externa; no suma stock propio."}
  },
  "plan_vigente": {"id_plan":"...", "fecha_creacion":"...", "estado":"vigente"} // o null
}
```

**Con `?nivel_almacen=MUNICIPAL`**: el reporte ignora el stock departamental/nacional
→ las cifras reflejan **solo la capacidad propia del municipio**.
**Con `?nivel_almacen=DEPARTAMENTAL`**: suma municipal + departamental.
**Con `?nivel_almacen=NACIONAL`** o sin parámetro: todos los niveles disponibles.

### 4.3 `GET /reportes/rida/{id_evento_rida}/localidades` (drill-down paginado)

Listado dinámico paginado (skill `api-get-listados`) para el mapa o tabla de
localidades. Filtros: `limit`, `skip`, `todos`, `municipio`, `prioridad`,
`con_resumen_articulos`. `total` sin paginar.

---

## 5. Parámetros de vulnerabilidad (Ley 602 art.5.7)

`GET /parametros-prioridad` (catálogo completo, sin paginar):

| `clave`              | Semilla `peso` | Significa |
|----------------------|----------------|-----------|
| `GESTANTE`           | 30 | Integrante gestante |
| `NNA_0_5`            | 25 | Niño < 6 años |
| `DISCAPACIDAD`       | 25 | Discapacidad registrada |
| `ADULTO_MAYOR`       | 20 | ≥ 60 años |
| `LACTANTE`           | 15 | Mujer/lactante (0-36 meses) |
| `ENFERMEDAD_CRONICA` | 15 | id_enfermedad NOT NULL |
| `NNA_6_17`           | 10 | 6-17 años |
| `JEFE_HOGAR_FEM`     | 10 | Mujer jefa de familia |

Roles 1/2 pueden subir el peso o añadir claves. El motor lee los pesos
**en cada corrida** (cache por familia), así los cambios surten efecto sin
reiniciar.

**El score no altera la prioridad.** `rida.necesidad.prioridad` es lo que
ordena (1→3). El score solo **desempata** dentro del mismo nivel y
**resalta** en `por_perfil_vulnerable` (para UI y PECOSA).

---

## 6. Flujo operativo completo (Ley 602)

```
1. Declaratoria + evento_rida + formulario_rida
2. Empadronamiento (familias e integrantes con condiciones)
3. Configurar kits geográficos
   - Rol 6 UGR Municipal:  POST /kits {alcance:'MUNICIPAL', id_municipio:<su municipio>}
   - Rol 1/2 VIDECI:       POST /kits {alcance:'DEPARTAMENTAL'|'ZONA'|'NACIONAL'}
   (Un municipio puede tener varios kits por categoría de ayuda)
4. Calcular necesidades desde kit × empadronamiento
   - POST /kits/calcular-necesidades {id_evento_rida, dry_run:true}
   - Revisar por_localidad, perfiles_vulnerables, alertas
   - POST /kits/calcular-necesidades {id_evento_rida, persistir_en_necesidad:true}
   - Escribe en rida.necesidad (fuente='motor')
5. Ajuste manual (si hace falta):
   - PUT /rida/necesidades/necesidades/{id}  → pasa a fuente='manual'
6. Reporte 1: ¿Qué se necesita? (solo lectura, sin stock)
   - GET /reportes/que-se-necesita/{id_evento_rida}
7. Reporte 2: ¿Qué puedo entregar ya? (con stock por nivel)
   - GET /reportes/que-puedo-entregar/{id_evento_rida}?nivel_almacen=MUNICIPAL
   - GET /reportes/que-puedo-entregar/{id_evento_rida}?nivel_almacen=DEPARTAMENTAL
   - GET /reportes/que-puedo-entregar/{id_evento_rida}?nivel_almacen=NACIONAL
8. Preview asignación:  POST /expedientes/{id}/asignacion/preview
9. Confirmar:           POST /expedientes/{id}/asignacion/confirmar
   - Persiste plan_asignacion, genera solicitud_apoyo por faltante
   - Ahora el nivel 'determinacion' del workflow tiene gate 'plan_asignacion_vigente'
10. Aprobar niveles (evaluacion → determinacion → autorizacion → almacen → despacho)
11. Generar PECOSA por almacén (usa `consolidado`):
    - POST /expedientes/{id}/orden-despacho
    - o POST /almacenes/{id_almacen}/entregas (manual con el consolidado)
12. Despawnar → acta → cierre (flujo actual intacto)
13. Al recibir donación al nivel superior: NEA (flujo almacenes) → re-ejecutar
    4/7/8/9 para cubrir el faltante.
```

---

## 7. Roles y permisos de escritura

| Acción | Roles |
|---|---|
| POST/PUT/DELETE `/kits` con `alcance='NACIONAL'`/`DEPARTAMENTAL`/`ZONA` | 1, 2 |
| POST/PUT/DELETE `/kits` con `alcance='MUNICIPAL'` **propio** | 1, 2, **6** (solo si `id_municipio = usuario.id_municipio`) |
| POST/PUT/DELETE `/kits` con `alcance='MUNICIPAL'` ajeno | 1, 2 |
| POST/PUT/DELETE `/parametros-prioridad` | 1, 2 |
| POST/PUT/DELETE `/zonas-geograficas` | 1, 2 |
| POST `/kits/calcular-necesidades` (sin persistir) | cualquier rol con RIDA.READ + scope |
| POST `/kits/calcular-necesidades` (persistir=true) | roles con RIDA.CREATE + scope |
| POST `/expedientes/{id}/asignacion/confirmar` | RIDA.UPDATE + scope |
| PUT `/asignacion/solicitudes-apoyo/{id}` (cambiar estado) | RIDA.UPDATE + scope |
| GET `/reportes/*`, `/kits` (lectura) | RIDA.READ + scope geográfico |

**Scope geográfico**: rol 6 solo ve su municipio; rol 3/9/14 solo su departamento;
rol 1/2/4 ven todo.

---

## 8. Ejemplos reales (curl)

```bash
TOKEN=$(curl -s -X POST -H "Content-Type: application/json" \
  -d '{"usuario":"UGRSCZ","contrasena":"12345678"}' \
  http://localhost:8000/api/v2/auth/login | jq -r .data.access_token)
B="Authorization: Bearer $TOKEN"
BASE=http://localhost:8000/api/v2/ayuda-humanitaria

# (1) Registrar kit municipal propio (rol 6, municipio 70101)
curl -X POST -H "$B" -H "Content-Type: application/json" \
  -d '{"codigo":"KIT-SCZ-INUN-01","nombre":"Kit inundación SCZ",
       "alcance":"MUNICIPAL","id_municipio":70101,"objetivo":"POR_FAMILIA",
       "detalles":[
         {"id_articulo":15,"cantidad_base":2.0,"unidad_base":"POR_PERSONA","condicion":"TODOS"},
         {"id_articulo":23,"cantidad_base":1.0,"unidad_base":"POR_FAMILIA","condicion":"TODOS"}
       ]}' \
  "$BASE/kits" | jq '.data.id_kit'

# (2) Preview de necesidades calculadas (sin escribir)
curl -X POST -H "$B" -H "Content-Type: application/json" \
  -d '{"id_evento_rida":15}' \
  "$BASE/kits/calcular-necesidades" \
  | jq '.data | {totales:.totales, localidades:[.por_localidad[] | .localidad]}'

# (3) Persistir en rida.necesidad (fuente='motor')
curl -X POST -H "$B" -H "Content-Type: application/json" \
  -d '{"id_evento_rida":15,"persistir_en_necesidad":true}' \
  "$BASE/kits/calcular-necesidades" | jq '.data.persistidas'

# (4) Reporte 1: ¿Qué se necesita?
curl -H "$B" "$BASE/reportes/que-se-necesita/15" \
  | jq '.data | {totales, localidades:[.por_localidad[] | {loc:.localidad, req:.totales_localidad.requerido, vulnerables:[.por_perfil_vulnerable[]|select(.resaltar==true)|.perfil]}]}'

# (5) Reporte 2: ¿Qué puedo entregar? (municipio + depto + nacional)
curl -H "$B" "$BASE/reportes/que-puedo-entregar/15" \
  | jq '.data | {municipio:.municipio.municipio, n_propios:(.municipio.almacenes_propios|length), totales:.totales, brecha:.brecha_por_nivel}'

# (6) Reporte 2 acotado a lo que el MUNICIPIO PUEDE atender sin escalar
curl -H "$B" "$BASE/reportes/que-puedo-entregar/15?nivel_almacen=MUNICIPAL" \
  | jq '.data.totales | {req:.requerido, asig:.asignado, fal:.faltante, cob:.cobertura_pct}'

# (7) Confirmar plan (persiste trazabilidad + solicitud_apoyo)
curl -X POST -H "$B" -H "Content-Type: application/json" -d '{}' \
  "$BASE/expedientes/2/asignacion/confirmar" | jq '.data.id_plan'

# (8) Ver plan con detalle por localidad
PLAN=$(curl -s -X POST -H "$B" -H "Content-Type: application/json" -d '{}' \
  "$BASE/expedientes/2/asignacion/confirmar" | jq -r '.data.id_plan')
curl -H "$B" "$BASE/asignacion/planes/$PLAN/localidades" | jq '.data'
curl -H "$B" "$BASE/asignacion/planes/$PLAN/consolidado" | jq '.data'
curl -H "$B" "$BASE/asignacion/planes/$PLAN/faltantes" | jq '.data'

# (9) Solicitudes de apoyo generadas
curl -H "$B" "$BASE/asignacion/solicitudes-apoyo?estado=PENDIENTE&id_plan=$PLAN" \
  | jq '[.data[] | {articulo:.articulo, faltante:.cantidad_faltante, destino:.nivel_destino}]'
```

---

## 9. Diferencia clave vs v2.84

| Antes (v2.84) | Ahora (v2.85) |
|---|---|
| Dos motores: `motor.py` + `motor_necesidades.py` + `motor_asignacion.py` | **Un motor único**: `motor_asignacion.py` con 2 funciones |
| `cat_kit` sin geografía | `cat_kit` con alcance + `id_municipio`/`id_departamento`/`id_zona` |
| `cat_kit_detalle.cantidad_por_persona` | `cantidad_base` + `unidad_base` (POR_PERSONA / POR_FAMILIA) |
| `solicitud_articulo`, `ejecucion_calculo`, `regla_calculo_kit`, `regla_necesidad` | **DROP**; `plan_asignacion_detalle` es la trazabilidad |
| `necesidad.fuente IN ('manual','motor')` donde 'motor' venía de `regla_necesidad` | 'motor' **es** `KIT × EMPADRONAMIENTO`. No hay `'motor_kit'` separado |
| Salida plana (`consolidado` + `por_localidad` secundario) | Salida **RIDA → por_localidad → {artículo, perfil, prioridad}** |
| Sin reporte de brecha | `GET /reportes/que-puedo-entregar` con `municipio` bloque dedicado + `brecha_por_nivel` |
| Gate 'calculo_operativo' en workflow | Gate **'plan_asignacion_vigente'** |

---

## 10. Errores esperados

| HTTP | Detail | Cuándo |
|---|---|---|
| 401 | Token inválido o expirado | Sin sesión |
| 403 | `Rol X no puede escribir kits` | Rol sin permiso para el alcance pedido |
| 403 | `Rol 6 solo puede crear/editar kits de su municipio` | Alcance MUNICIPAL con `id_municipio` ajeno |
| 403 | `Rol 6 solo puede crear/editar kits de alcance MUNICIPAL` | Rol 6 intentando crear DEPARTAMENTAL/ZONA/NACIONAL |
| 403 | `Evento fuera del municipio del usuario` | Reporte para evento ajeno |
| 404 | `Kit no encontrado` | GET/PUT/DELETE `/kits/{id}` inexistente |
| 404 | `Evento RIDA no encontrado` | Reporte con id inválido |
| 404 | `Zona no encontrada` | GET/PUT/DELETE `/zonas-geograficas/{id}` inexistente |
| 409 | `Ya existe un kit con codigo <X>` | POST /kits duplicado |
| 422 | `alcance MUNICIPAL exige id_municipio` | Body inconsistente |
| 422 | `alcance NACIONAL no admite id_municipio/id_departamento/id_zona` | Body inconsistente |
| 422 | `Se requiere id_evento_rida o id_solicitud` | Calcular-necesidades sin scope |

---

## 11. Reglas de negocio

1. **Fuente de demanda = `rida.necesidad`** (no se inventa nada desde población).
2. **Sin reserva**: no hay tabla de stock comprometido. Al despachar, si ya no
   alcanza, la línea pasa a FALTANTE y se replanifica.
3. **Vulnerables siempre visibles**: los 8 perfiles aparecen en cada reporte,
   con `resaltar=true` si hay afectados (para PECOSA/UI).
4. **Prioridad manda**: `necesidad.prioridad` (1 alta → 3 baja). Score solo
   desempata. La prioridad se fija al persistir desde kit o manualmente.
5. **Escalamiento automático**: al confirmar el plan, `solicitud_apoyo` se
   crea para cada faltante con `nivel_destino` sugerido (MUNICIPAL→DEPARTAMENTAL,
   DEPARTAMENTAL→NACIONAL, NACIONAL→OTRA_INSTANCIA).
6. **Donaciones** (DS 2342 art.61): entran como NEA con `DONACION` (flujo
   `almacenes`). Al recibirlas, se re-ejecuta `calcular-necesidades` (si cambió
   el empadronamiento) o `asignacion/preview` (para cubrir brechas).
7. **Trazabilidad** (DS 2342 art.67): cada línea de plan guarda `id_necesidad`,
   `id_familia`, `id_articulo`, `id_almacen`, `id_entrega`, `perfil_vulnerables`,
   `prioridad`, `score_vulnerabilidad`, `motivo_faltante`. El acta de entrega
   actual (`registrar_acta`) firma por familia.

---

## 12. Pendientes explícitos

- PENDIENTE: `POST /expedientes/{id}/pecosa/desde-plan/{id_plan}` (una PECOSA
  por almacén desde `consolidado`). Hoy se arma a mano.
- PENDIENTE: cerrar `necesidad.estado=true` automáticamente al confirmar acta
  con brecha 0.
- PENDIENTE: poblar `cat_zona_municipio` con los municipios oficiales de cada
  región boliviana (semilla de zonas viene con `n_municipios=0`).
- PENDIENTE: validar el campo `id_zona` de EDAN localidades cuando exista (hoy
  se resuelve por `cat_zona_municipio`).
- PENDIENTE: parametrizar capacidad de camión/volumen (hoy 3.5 t / 20 m³
  hardcoded en `plan_abastecimiento_rida`).

## 13. Sincronización unificada (v2.85.1)

Desde v2.85.1, `POST /api/v2/rida/empadronamiento/sync` (sync offline batch)
acepta el bloque **`necesidades`** junto con `formularios/familias/integrantes/
ubicaciones`. Permite que el UGR en campo suba en **una sola transacción**:
la familia, sus integrantes con condiciones, y las necesidades priorizadas.

```json
POST /api/v2/rida/empadronamiento/sync
{
  "formularios": [...],
  "familias": [
    {"uuid_familia":"...", "id_familia_off":"FAM-001", "id_formulario":39, "id_edan_localidad":325643, "n_integrantes":3}
  ],
  "integrantes": [
    {"uuid_integrante":"...", "id_integrante_off":"INT-001", "uuid_familia":"...",
     "nombres":"Ana","apellidos":"X","sexo":"F","fecha_nacimiento":"1990-01-01",
     "es_jefe":true, "gestante_semanas":28},
    {"uuid_integrante":"...", "id_integrante_off":"INT-002", "uuid_familia":"...",
     "nombres":"Bebé","apellidos":"X","sexo":"F","fecha_nacimiento":"2025-06-10",
     "lactante_meses":6}
  ],
  "ubicaciones": [...],
  "necesidades": [
    {
      "uuid_necesidad": "...", "id_necesidad_off": "NEC-001",
      "uuid_familia": "misma que la familia arriba",
      "id_categoria_ayuda": 12, "id_articulo": 15,
      "cantidad": 20,
      "prioridad": 1,
      "estado": false,
      "justificacion": "Perdieron la cocina por inundación"
    }
  ]
}
```

**Orden de procesamiento garantizado**: `formularios → familias → integrantes
→ ubicaciones → necesidades`. Por eso las `necesidades` del mismo lote pueden
referenciar a familias recién creadas vía `uuid_familia` o `id_familia_off`
(resueltos en la misma transacción).

**Respuesta**: `{success, message, data: {formularios:[...], familias:[...],
integrantes:[...], ubicaciones:[...], necesidades:[{uuid_necesidad,
id_necesidad_off, id_necesidad, aplicado:true, operacion:'CREATE'|'UPDATE'}],
errores:[{tipo:'necesidad', id, aplicado:false, detalle}]}}`

**Semántica**:
- Cada ítem se procesa individualmente; el lote nunca falla completo.
- Idempotencia por `uuid_necesidad` (preferido) o `id_necesidad_off`
  (retro-compatibilidad). Segundo sync con mismo uuid → UPDATE (conserva
  `id_necesidad`, cambia `prioridad`/`cantidad`/`estado`).
- Las necesidades subidas por esta vía quedan con `fuente='manual'` (marca que
  el operador las puso explícitamente), y por eso **no** son sobrescritas por
  `POST /kits/calcular-necesidades {persistir_en_necesidad:true}` salvo que
  se mande `forzar_manual=true`.

### Flujo recomendado para el UGR en campo

1. **Empadronar** la familia (3 integrantes: gestante, lactante, adulto).
2. **Registrar necesidades** con prioridad explícita:
   - "Arroz 20 kg, prioridad **1** (alta) — cocinaron, perdieron todo".
   - "Frazadas 6 u, prioridad **2** (media) — noche fría pero no urgente".
   - "Carpas 1 u, prioridad **1** (alta) — la casa se cayó".
3. **Subir todo** en un solo `POST /rida/empadronamiento/sync`.
4. Al día siguiente en escritorio, la VIDECI ejecuta
   `POST /kits/calcular-necesidades {id_evento_rida, persistir_en_necesidad:true,
   prioridad_por_perfil:{...}}` → genera **las que faltan por kit** (complementa,
   no reemplaza las manuales).
5. `GET /reportes/que-se-necesita/{id_evento_rida}` → ve todas las familias
   priorizadas, vulnerables resaltados, disgregado por localidad.
6. `GET /reportes/que-puedo-entregar/{id_evento_rida}?nivel_almacen=MUNICIPAL`
   → compara con stock y ve la brecha propia.
7. `POST /expedientes/{id}/asignacion/confirmar` → plan + solicitud de apoyo.

### Ejemplo mínimo de sync con prioridad

```bash
UUID_FAM=$(uuidgen); UUID_NEC=$(uuidgen)
curl -X POST -H "Authorization: Bearer $TOKEN" -H "Content-Type: application/json" \
  -d "{
    \"familias\":[{\"uuid_familia\":\"$UUID_FAM\",\"id_familia_off\":\"OFF-1\",\"id_formulario\":39,\"id_edan_localidad\":325643,\"n_integrantes\":1}],
    \"necesidades\":[{\"uuid_necesidad\":\"$UUID_NEC\",\"uuid_familia\":\"$UUID_FAM\",\"id_categoria_ayuda\":12,\"id_articulo\":15,\"cantidad\":20,\"prioridad\":1}]
  }" \
  http://localhost:8000/api/v2/rida/empadronamiento/sync | jq '.data.necesidades'
```

## 15. Aislamiento de modalidades (v2.85.2)

Cada Work Queue atiende **solo su modalidad**:

| Modalidad | `id_modalidad` | API del listado | API del detalle |
|---|---|---|---|
| Ayuda Humanitaria | 1 | `GET /ayuda-humanitaria/expedientes` | `GET /ayuda-humanitaria/expedientes/{id}` |
| Respuesta Rápida UMEE | 2 | `GET /rida/umee/expedientes` | `GET /rida/umee/expedientes/{id}` |
| Rehabilitación-Insumos | 3 | `GET /rida/solicitudes?id_modalidad=3` | `GET /rida/solicitudes/{id}` |
| Rehabilitación-Reconstrucción | 4 | `GET /rida/solicitudes?id_modalidad=4` | `GET /rida/solicitudes/{id}` |

**Bug corregido v2.85.2**: antes, `GET /ayuda-humanitaria/expedientes` no
filtraba por modalidad y devolvía solicitudes UMEE/Rehabilitación mezcladas.
Ahora **siempre** filtra por `id_modalidad=1` salvo `?todas_modalidades=true`
(auditoría VIDECI nacional).

**Validación de modalidad**: todas las acciones AH (`GET /expedientes/{id}`,
`POST /expedientes/{id}/iniciar`, `/asignacion/preview`, `/asignacion/confirmar`,
`/asignacion/planes`, `/autorizar`, `/rechazar`, `/orden-despacho`, `/despachar`,
`/acta-recepcion`, `/cerrar`, etc.) devuelven **409** si la solicitud no es
`id_modalidad=1`. Antes podían operar sobre una solicitud UMEE por error.

```bash
# Antes de v2.85.2 (bug):
GET /ayuda-humanitaria/expedientes → devolvía id=2 (AH) + id=3 (UMEE)

# Después (v2.85.2):
GET /ayuda-humanitaria/expedientes → solo id=2 (AH)
GET /ayuda-humanitaria/expedientes?todas_modalidades=true → ambos (auditoría)
GET /ayuda-humanitaria/expedientes/3 → 409 (UMEE no es AH)
POST /ayuda-humanitaria/expedientes/3/asignacion/confirmar → 409
GET /ayuda-humanitaria/expedientes/2/asignacion/planes → 200 (correcto)
```

### Comportamiento si se pasa `id_modalidad` al endpoint AH

- `?id_modalidad=1` → 200 (aceptado, no hace nada extra).
- `?id_modalidad=2` (o 3, 4) → **422** con detalle "solo id_modalidad=1"
  (salvo que también venga `todas_modalidades=true`, en cuyo caso se ignoran
  los filtros de modalidad).

### Limpieza de datos residuales

Al aplicar v2.85.2 en un entorno con planes creados sobre solicitudes no-AH
(p.e. en pruebas anteriores), anularlos:

```sql
UPDATE rida.plan_asignacion pa SET estado='anulado'
  FROM rida.solicitud s
  WHERE s.id_solicitud = pa.id_solicitud
    AND s.id_modalidad <> 1 AND pa.estado='vigente';

UPDATE rida.solicitud_apoyo sa SET estado='CANCELADA'
  WHERE sa.estado='PENDIENTE'
    AND sa.id_plan IN (SELECT pa.id_plan FROM rida.plan_asignacion pa
                       JOIN rida.solicitud s ON s.id_solicitud=pa.id_solicitud
                       WHERE s.id_modalidad <> 1);
```

## 16. Control de cambios

| Fecha | Versión | Cambios |
|---|---|---|
| 2026-12-05 | v2.84.0 | Primer motor need-driven con asignación por prioridad + multinivel. Tablas `cat_kit`, `plan_asignacion*`, `solicitud_apoyo*`, `parametro_prioridad`. |
| 2026-12-05 | v2.85.0 | **Un motor único**. `cat_kit` geográfico (A3) + `cat_zona_geografica` + `cat_zona_municipio` + `unidad_base` POR_PERSONA/POR_FAMILIA. DROP `regla_calculo_kit`, `regla_necesidad`, `solicitud_articulo`, `ejecucion_calculo*`. Gate workflow `plan_asignacion_vigente`. Nuevos: `POST /kits/calcular-necesidades`, `GET /reportes/que-se-necesita`, `GET /reportes/que-puedo-entregar`, `GET /reportes/rida/{id}/localidades`, `GET/POST/PUT/DELETE /zonas-geograficas`. Salida reorganizada: **RIDA → localidad → artículo/perfil/prioridad**. |
| 2026-12-05 | v2.85.1 | **Sync unificado** del empadronamiento offline: `POST /rida/empadronamiento/sync` ahora procesa `necesidades` (con prioridad) en el mismo lote (después de familias/integrantes). **Prioridad derivable**: `POST /kits/calcular-necesidades` acepta `prioridad_por_perfil` (mapa perfil→1..3); `prioridad = min(default, min(perfiles_presentes))`. Las filas `fuente='manual'` **nunca** se sobreescriben sin `forzar_manual`. Reporte 2 expone `personas` por perfil vulnerable en `por_perfil_vulnerable`. Sin migración BD (todo se apoya en columnas existentes de v2.85.0). |
| 2026-12-06 | v2.85.2 | **Aislamiento de modalidades** (bugfix). `GET /ayuda-humanitaria/expedientes` ahora filtra por `id_modalidad=1` por defecto (antes mezclaba UMEE/Rehabilitación). Escape `?todas_modalidades=true` para auditoría. Si el cliente manda `id_modalidad≠1` sin `todas_modalidades`, devuelve 422. **Validación de modalidad** en `_sol_or_404`: todas las acciones AH (`get_expediente`, `iniciar_motor`, `confirmar_asignacion`, `listar_planes_asignacion`, `autorizar`, `despachar`, etc.) devuelven 409 si la solicitud no es de Ayuda Humanitaria. Limpieza de planes contaminados sobre solicitudes no-AH. Sin migración BD. |
