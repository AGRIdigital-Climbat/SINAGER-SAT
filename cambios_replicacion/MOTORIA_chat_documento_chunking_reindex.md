# MOTORIA — chat acotado a documento + chunking manuales + reindex

## 1) Contexto
- **Esquemas/módulos:** `motor_ia` (RAG) / API `api/motor_ia`.
- **Rama:** `actualizaciones` (working tree, sin commitear al documentar).
- **Fecha:** 2026-12-07.
- **Estado:** aplicado y verificado en dev; **sin migración**.

## 2) Objetivo y decisiones
- **Problema reportado:** el chat del documento (`POST /api/v2/motor-ia/chat`) respondía "No encontre documentos relevantes..." aun preguntando dentro del documento; además el contenido de pantallas del manual (Datos generales/Población/Salud/Servicios/…) no era recuperable.
- **Causas:** (a) con `documento_id` acotado, si la similitud quedaba bajo el umbral se devolvía 0 chunks → mensaje "no encontre"; (b) `termino` (sección/pantalla) solo se aplicaba con `grupo_id`, no con `documento_id`; (c) el chunker clasificó el manual como norma por detectar 2 "Art." y lo partió como "Artículo 61 (parte N)", perdiendo ~33% del texto (las secciones de pantallas no quedaron indexadas). (d) el front debe usar `/api/v2/motor-ia` y consumir SSE `token/done/error` (no JSON único) — no está en este repo.
- **Decisiones:** mantener filtro por documento; ante 0 resultados con doc(s) acotados reintentar sin umbral y, como último recurso, devolver los primeros chunks del doc para dar contexto al LLM (que responde solo con contexto). Aceptar `termino` también con `documento_id/documento_ids`. Chunking: fallback por párrafos cuando el PDF no es norma (pocos artículos / baja cobertura). Reindexar los docs existentes.

## 3) Archivos

### NUEVOS
- `cambios_replicacion/MOTORIA_chat_documento_chunking_reindex.md` — este handoff.

### MODIFICADOS
- `api/motor_ia/core/rag.py` (`buscar_hibrido_inteligente`, ~L264-360): calcula `ids_scope`; si `termino` + `ids_scope` acota por sección (usa `ids_scope`, ya no solo por `grupo_id` indirecto); si `resultados` vacío y hay `ids_scope` reintenta `filtrar_umbral=False`; si aún vacío, devuelve primeros chunks del doc por `orden` (SELECT directo) con `similitud=0`. Devuelve `(resultados, intencion)` igual que antes.
- `api/motor_ia/routes/chat.py` (~L100-140): `termino` se acepta cuando viene con `grupo_id` **o** con `documento_id`/`documento_ids` (antes solo `grupo_id`). El resto del endpoint (SSE, auth ninguna) sin cambio.
- `api/motor_ia/core/chunking.py` (`detectar_secciones`): heurística — si hay matches de "Artículo" pero `len(matches) <= 3` y `len(texto) > 4000`, o si la cobertura por artículos < 55% del texto, usa `_chunking_parrafos()` (evita perder contenido de manuales que mencionan "art."). Normas reales (muchos artículos, alta cobertura) siguen por la ruta de artículos.

### FUERA DEL REPO
- Frontend (`motoria.ts` / `API_MOTORIA_BASE_URL`) — NO está en este workspace. Debe apuntar a `/api/v2/motor-ia` (endpoint `/chat`) y consumir SSE.

## 4) Migraciones
- **No aplica.** Sin cambios de esquema/BD.

## 5) BD — objetos creados/alterados
- No hay DDL. Se **reindexaron** (re-chunk + re-embedding + reemplazo de filas en `motor_ia.chunks`) los documentos existentes (operación de datos, no de esquema):
  - `documentos.id=2` "Ley 602" (Ley Nacional): **133 → 133** chunks (ruta por artículos, sin cambio).
  - `documentos.id=7` "Manual usuario" (Manual): **113 → 200** chunks (ahora por párrafos; antes mal cortado como "Artículo 61 (parte N)" perdiendo ~33% del contenido).

## 6) APIs y esquemas

| Método y ruta | Auth | Cambio |
|---|---|---|
| `POST /api/v2/motor-ia/chat` | Ninguna | Acepta `termino` también con `documento_id/documento_ids` (acota a sección). Con doc(s) acotados ya no devuelve "No encontre documentos relevantes" falso: reintenta sin umbral y/o cae a primeros chunks del doc. Respuesta SSE (`token`/`done`/`error`) y campos (`fuentes`,`citas`,`intencion`) **sin cambio**. |
| `GET /api/v2/motor-ia/health` | Ninguna | Sin cambio (200 `{"status":"ok","module":"motor-ia"}`). |

Notas de contrato (verificadas en dev):
- `/api/v1/motor-ia/*` responde 404 en este despliegue; la ruta correcta es `/api/v2/motor-ia/*`.
- `documento_id`/`documento_ids`/`grupo_id` filtran la búsqueda (SQL `c.documento_id = ANY(%s)`) y las `fuentes/citas` se limitan a esos docs.

## 7) Config/entorno
- No aplica.

## 8) Servicios/procesos
- Reiniciar API para tomar código. Embeddings los sirve el worker existente `:8001` (sin cambio). API reiniciada en dev (uvicorn `:8000`, 3 workers).

## 9) Replicación en el gemelo
0. **Backup:** `bash despliegue/scripts/generar_dump.sh`.
1. Desplegar código (`api/motor_ia/core/rag.py`, `api/motor_ia/routes/chat.py`, `api/motor_ia/core/chunking.py`).
2. Reiniciar API.
3. **Reindexar** los documentos que no sean normas y fueron indexados antes de este fix (para aplicar el nuevo chunking). En dev se reindexaron doc 2 y 7; repetir por API (re-subir) o por script equivalente sobre `documentos`/`chunks` usando `detectar_secciones` + `generar_embeddings_lote` + reemplazo de `chunks` del documento. Verificar que el conteo de chunks del manual aumenta y que la búsqueda encuentra "Datos generales/localidad afectada".
4. Confirmar worker embeddings `:8001` activo (modelo cacheado).

## 10) Verificación
**Dev (realizado, 2026-12-07):**
- `python3 -m py_compile` sobre los 3 archivos → OK.
- Reindex: doc2 133→133 (artículos), doc7 113→200 (párrafos) y contiene "Localidad afectada".
- `POST /api/v2/motor-ia/chat` `{"pregunta":"¿Cómo ingreso mi usuario y contraseña?","documento_id":2,...}` (antes devolvía "No encontre documentos relevantes") → responde con `fuentes` del doc 2 (contexto acotado).
- `documento_id:7` + "Datos generales / Población damnificada y afectada / Salud / Servicios básicos / Educación / vía alterna / qué es EDAN" → respuestas basadas en el manual con `fuentes/citas` doc 7. (vía TestClient sobre app real).
- `GET /api/v2/motor-ia/health` = 200 ok; `/api/v1/motor-ia/health` = 404.

**Gemelo (sugerido):**
```bash
curl -sS http://127.0.0.1:<PUERTO>/api/v2/motor-ia/health
curl -sS -N -X POST http://127.0.0.1:<PUERTO>/api/v2/motor-ia/chat \
  -H 'Content-Type: application/json' \
  -d '{"pregunta":"¿Qué debo llenar en datos generales?","documento_id":<ID_MANUAL>,"termino":"Datos generales","limite":5}'
# esperar: SSE con tokens + done.fuentes[].documento_id == <ID_MANUAL> (no "No encontre documentos relevantes")
```

## 11) Notas
- El chat responde solo con contexto recuperado; la calidad depende de que el texto del PDF esté bien extraído/indexado. Para manuales: reindexar tras este fix.
- "No encontre documentos relevantes..." ya no se devuelve para el caso doc-acotado-con-0-matches (se entrega contexto del doc); si la pregunta no tiene soporte en el contexto, el LLM responde que no consta (comprobado con doc2+pregunta de login).
- Front pendiente (fuera de repo): base `/api/v2/motor-ia`, consumo SSE.
- No commiteado al documentar.
