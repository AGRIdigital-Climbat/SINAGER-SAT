# BC — `ond` / declaratorias: catálogo 4 tipos siempre visible + IDs/URLs de documento (v2.94.0)

## 1. Contexto

- Esquemas/módulos: `ond` (vista `v_declaratorias`, endpoint `/api/v2/ond/declaratorias`) + lectura `repositorio.tipo_documento`.
- Rama: `feature/todos-cambios-v292-registrados-gemelo-20261214`; base HEAD `6ad1e72`.
  Cambios en **working tree sin commit final** al redactar (2026-12-17).
- Origen verificado: API `http://10.10.0.24:8000`, BD `db_sinagersat` (PostgreSQL 16.16).

## 2. Objetivo y decisiones

1. Exponer **explícitamente los 4 tipos** de declaratoria (75/18 editados, 77/78 nuevos) en la
   respuesta de OND, siempre visibles "según corresponda" a filtros.
2. La lista `data` mantiene solo documentos que cumplen filtros (contrato existente). Se agrega
   `catalogo_tipos` (top-level) con los 4 tipos **siempre** (`orden,nombre`), cada uno con
   `cantidad` = COUNT de documentos que cumplen **los mismos filtros** (`_decl_where`), incluyendo
   `incluir_historico`. Así el front puede pintarlos siempre; `cantidad` puede ser 0.
3. Cada item de `data` ahora incluye `id_tipo_documento`, `tipo_documento_codigo`,
   `tipo_documento_nombre` y `documento{ id_documento, url_detalle, url_descarga }` para abrir el
   archivo con las APIs existentes del repositorio.
4. No se crean endpoints nuevos ni se cambia auth; se amplía el contrato (campos nuevos).

## 3. Archivos

### Nuevos

| Archivo | Contenido |
|---|---|
| `database/migrations/v2.94.0_ond_declaratorias_tipo_documento.sql` | `CREATE OR REPLACE VIEW ond.v_declaratorias` agregando 3 columnas al final (`id_tipo_documento`, `tipo_documento_codigo`, `tipo_documento_nombre`). |
| `despliegue/migraciones/v2.94.0_ond_declaratorias_tipo_documento.sql` | **Copia textual idéntica** (`diff -q` sin diferencias). |
| `cambios_replicacion/OND_declaratorias_catalogo_tipos_v294.md` | Este handoff. |

### Modificados

| Archivo | Qué cambió |
|---|---|
| `api/ond/service.py` | Constante `DECLARATORIA_TIPOS_CODIGOS` (4 códigos); helper `_doc_urls(id_documento)`; `declaratorias()` SELECT agrega 3 cols y cada item agrega `id_tipo_documento/tipo_documento_codigo/tipo_documento_nombre/documento`; nueva `declaratorias_catalogo_tipos(db,f,incluir_historico)` (4 tipos fijos, `cantidad` con mismos filtros). |
| `api/ond/router.py` | `GET /api/v2/ond/declaratorias` (función `declaratorias`, sin cambio de firma/auth/params) devuelve `catalogo_tipos` además del `SuccessResponse` habitual. |
| `cambios_replicacion/INSTRUCCIONES.md` | Fila `BC` + mapa. |

### Fuera del repo
No aplica (sin systemd/.env).

## 4. Migraciones

- Nombre exacto: **`v2.94.0_ond_declaratorias_tipo_documento.sql`** (database/migrations + espejo despliegue/migraciones).
- Idempotencia: `CREATE OR REPLACE VIEW` dentro de `BEGIN..COMMIT`. Probada **2 veces** en origen: ambas `CREATE VIEW/COMMIT` sin error.
- Orden: después de `v2.93.0_repositorio_declaratorias_departamentales.sql`.
- Aplicación:
```bash
psql "$DATABASE_URL" -v ON_ERROR_STOP=1 -f database/migrations/v2.94.0_ond_declaratorias_tipo_documento.sql
```

## 5. BD — objetos alterados

**`ond.v_declaratorias`** (VIEW, `CREATE OR REPLACE`; 26 columnas, antes 23): se agregan **al final** (única posición válida al reemplazar vista):
- `id_tipo_documento` (int) ← `d.id_tipo_documento`
- `tipo_documento_codigo` (varchar) ← `td.codigo`
- `tipo_documento_nombre` (varchar) ← `td.nombre`

Columnas 1-23 y lógica (`nivel`, `tipo`, `id_edan` efectivo, `WHERE`, joins) **sin cambios** respecto a v2.93.0. Fuente: `repositorio.documentos d JOIN repositorio.tipo_documento td`.

## 6. APIs y esquemas

| Método + ruta completa | Auth | Parámetros | Tag / archivo |
|---|---|---|---|
| `GET /api/v2/ond/declaratorias` | **Sin auth** (público) | `id_tipo_evento, desde, hasta, nivel (departamental\|municipal), tipo (emergencia\|desastre), id_departamento, id_municipio, limit=100 (1..500), skip=0, todos=false, incluir_historico=false` | `OND > Reportes` · `api/ond/router.py` (`declaratorias`) |

**Contrato (ampliado, compatible):** se mantienen `success,message,data,total`. Se agrega:
- top-level `catalogo_tipos`: lista fija de 4 (siempre), orden `orden,nombre`.
- en cada item de `data`: `id_tipo_documento`, `tipo_documento_codigo`, `tipo_documento_nombre`, `documento`.

Ejemplo real (2026-12-17, `GET /api/v2/ond/declaratorias?todos=true`, recortado):
```json
{
  "success": true,
  "message": "Declaratorias listadas",
  "total": 2,
  "data": [
    {
      "id_documento": 404,
      "id_tipo_documento": 4,
      "tipo_documento_codigo": "ley_municipal",
      "tipo_documento_nombre": "Ley Municipal",
      "nivel": "municipal",
      "tipo": "emergencia",
      "numero_ley_decreto": "Manual_Operativo_EDAN_RIDA",
      "fecha_promulgacion": "2026-12-09",
      "departamento": {"id": 1, "codigo_ine": null, "nombre": "Chuquisaca"},
      "municipio": {"id": 10201, "codigo_ine": "10201", "nombre": "Yamparáez"},
      "codigo_ine": "10201",
      "evento": {"id": 32, "nombre": "SEQUÍA"},
      "id_edan": 17110, "id_evento_rida": null, "codigo_edan": "BO-CH-10201-2025-0099",
      "id_estado": 5, "estado_edan": "Consolidado", "origen": "EDAN",
      "documento": {"id_documento": 404, "url_detalle": "/api/v2/repositorio/documentos/404", "url_descarga": "/api/v2/repositorio/documentos/404/descargar"},
      "fuente": "Repositorio (OND)"
    },
    {
      "id_documento": 399,
      "id_tipo_documento": 18,
      "tipo_documento_codigo": "declaratoria_desastre",
      "tipo_documento_nombre": "Declaratoria de desastre municipal",
      "nivel": "municipal", "tipo": "desastre", "origen": "RIDA",
      "documento": {"id_documento": 399, "url_detalle": "/api/v2/repositorio/documentos/399", "url_descarga": "/api/v2/repositorio/documentos/399/descargar"}
    }
  ],
  "catalogo_tipos": [
    {"id_tipo_documento": 77, "codigo": "declaratoria_emergencia_departamental", "nombre": "Declaratoria de emergencia departamental", "descripcion": "Declaratoria de emergencia emitida por la autoridad competente del nivel departamental", "orden": 9, "activo": true, "cantidad": 0},
    {"id_tipo_documento": 75, "codigo": "declaratoria_emergencia", "nombre": "Declaratoria de emergencia municipal", "descripcion": "Declaratoria de emergencia emitida por la autoridad competente del Gobierno Municipal (COE/COMURADE)", "orden": 9, "activo": true, "cantidad": 0},
    {"id_tipo_documento": 78, "codigo": "declaratoria_desastre_departamental", "nombre": "Declaratoria de desastre departamental", "descripcion": "Declaratoria de desastre emitida por la autoridad competente del nivel departamental", "orden": 10, "activo": true, "cantidad": 0},
    {"id_tipo_documento": 18, "codigo": "declaratoria_desastre", "nombre": "Declaratoria de desastre municipal", "descripcion": "Declaratoria de desastre emitida por la autoridad competente del Gobierno Municipal (COE/COMURADE)", "orden": 10, "activo": true, "cantidad": 1}
  ]
}
```

Notas de filtrado (observado): `catalogo_tipos` siempre devuelve los 4; `cantidad` respeta los mismos filtros (`nivel,tipo,id_departamento,id_municipio,id_tipo_evento,desde,hasta,incluir_historico`). Ej.: `?nivel=departamental&tipo=desastre&todos=true` → `total=0` y los 4 con `cantidad=0`; `?nivel=municipal&todos=true` → los 4 visibles, `declaratoria_desastre` cantidad=1. `incluir_historico=true` obedecido igual (usa `_decl_where`).

**Uso para abrir archivo (ya existente, auth JWT):** `GET /api/v2/repositorio/documentos/{id_documento}` (metadata) y `GET /api/v2/repositorio/documentos/{id_documento}/descargar` (PDF). Las URLs vienen en `data[].documento`.

Errores/códigos: sin auth en `/ond/declaratorias` (público, igual que antes). Los endpoints de documento mantienen su auth/404 existentes.

**Contratos que NO cambian:** parámetros de `/ond/declaratorias`, campos previos de `data[]`, resto de endpoints OND (`/afectacion/*`, `/atenciones/*`, `/situacion-nacional`, etc.) y repositorio.

## 7. Config/entorno
Sin cambios en `.env` ni `requirements.txt`.

## 8. Servicios/procesos
`sinagersat-api.service` reiniciado (`systemctl restart sinagersat-api.service`) tras el cambio de código. Estado verificado: **active**, `MainPID=23596`, **3 workers**. `motoria-embeddings.service` active (no tocado).

## 9. Replicación en el gemelo

0. **Respaldo antes de tocar nada**: `bash despliegue/scripts/generar_dump.sh`.
1. `git pull` de la rama/commit que contenga BB+BC.
2. (sin `pip install` nuevo)
3. Migración (idempotente, orden tras v2.93.0):
   `psql "$DATABASE_URL" -v ON_ERROR_STOP=1 -f despliegue/migraciones/v2.94.0_ond_declaratorias_tipo_documento.sql` (2ª pasada → `CREATE VIEW/COMMIT` sin error).
4. Reiniciar API: `systemctl restart sinagersat-api.service` (o `./stop.sh && ./start_api.sh`), confirmar `active` y 3 workers.
5. (sin precargas)

## 10. Verificación

SQL:
```sql
SELECT column_name FROM information_schema.columns
 WHERE table_schema='ond' AND table_name='v_declaratorias' ORDER BY ordinal_position;
-- 26 columnas; últimas 3: id_tipo_documento, tipo_documento_codigo, tipo_documento_nombre
```

curl (sin token, público):
```bash
curl 'http://10.10.0.24:8000/api/v2/ond/declaratorias?todos=true'
# 200, total=2, catalogo_tipos[4] con ids 77,75,78,18 y cantidades; data[].documento.url_descarga presente

curl 'http://10.10.0.24:8000/api/v2/ond/declaratorias?nivel=departamental&tipo=desastre&todos=true'
# 200, total=0, catalogo_tipos[4] visibles con cantidad=0

curl 'http://10.10.0.24:8000/api/v2/ond/declaratorias?nivel=municipal&todos=true'
# 200, total=2, catalogo_tipos[4] visibles (declaratoria_desastre cantidad=1)

curl 'http://10.10.0.24:8000/api/v2/ond/declaratorias?incluir_historico=true&todos=true'
# 200, obedece incluir_historico
```
Resultados reales observados en origen 2026-12-17 (los mostrados arriba).

## 11. Notas
- `catalogo_tipos.cantidad` cuenta **todos** los documentos de declaratoria del tipo que cumplen filtros (incluye `ley_municipal` en `data` pero `ley_municipal` no está en los 4 del catálogo; por eso `total` puede diferir de la suma de los 4).
- Los ids 77/78 son autogenerados (no hardcodear en gemelo); el catálogo se resuelve por `codigo`.
- Rollback: redeclarar vista con definición v2.93.0 y revertir cambios en `api/ond/service.py` + `api/ond/router.py`.
