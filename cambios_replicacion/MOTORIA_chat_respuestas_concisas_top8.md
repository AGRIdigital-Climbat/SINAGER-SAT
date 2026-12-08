# MOTORIA — chat/voz: respuestas más concisas, orientativas y top 8 chunks

## 1) Contexto
- **Esquemas/módulos:** `motor_ia` (RAG/LLM, sin cambios de BD) / API `api/motor_ia`.
- **Rama:** `actualizaciones` (HEAD al documentar: `dfcc57d`).
- **Fecha:** 2026-12-07.
- **Estado:** cambios en working tree, **sin commitear** al momento de este documento. `api/motor_ia/core/llm.py` contiene además otros cambios locales previos no pertenecientes a este paquete (p. ej. `probar_conexion_proveedor`, ajuste de mensajes de verificación) que se ven en el diff del archivo; este documento cubre SOLO los cambios de concisión/top-8 descritos abajo.

## 2) Objetivo y decisiones
- **Problema:** las respuestas del chat RAG salían largas, repetían contexto y no iban “al punto” (ej. pregunta de llenado EDAN familias/población).
- **Objetivo:** respuestas más breves, directas y orientativas, sin alucinar.
- **Decisiones:**
  - El modelo ve como máximo **8 fragmentos** (top 8) de contexto (top N rankeado por la búsqueda híbrida existente).
  - `max_tokens` del request se respeta como tope de salida Y también para dimensionar el contexto (bug corregido: antes no se pasaba a la selección de chunks).
  - `max_tokens` sigue siendo un **límite máximo**, no una meta de longitud exacta (el modelo decide dentro del límite).
  - El prompt del sistema pasa de “asistente jurídico experto en leyes…” a “asistente experto en los documentos/normativas cargados en el sistema”, con reglas explícitas: usar solo contexto, no inventar datos/cifras/pasos/nombres, indicar brevemente si falta información, respuesta orientativa/práctica, sin preámbulos.
  - Guías de respuesta acortadas; se agrega intención/guía `llenado_formulario` para preguntas de cómo llenar/registrar campos (EDAN/formularios), orientativa y basada solo en contexto.
  - Sin migración de BD. Sin cambios de `.env`, sin cambios de systemd, sin nuevos endpoints.

## 3) Archivos

### NUEVOS
- `cambios_replicacion/MOTORIA_chat_respuestas_concisas_top8.md` — este handoff.

### MODIFICADOS
- `api/motor_ia/core/llm.py`
  - `SYSTEM_PROMPT` (≈L29-45): reemplazado por prompt neutro (no jurídico), conciso, orientativo, anti-alucinación (“No inventes datos, cifras, pasos ni nombres que no estén en el contexto; si falta información, indícalo de forma breve y clara”), texto plano, sin preámbulos.
  - `GUIAS_RESPUESTA` (≈L48-72): guías acortadas (definición/procedimiento/autoridad/requisito/plazo/general) y nueva clave `llenado_formulario` (“Da indicaciones prácticas y breves para llenar el campo o la sección consultada. Usa solo los criterios, cálculos o ejemplos que aparezcan en el contexto; no inventes valores.”).
  - `_instruccion_presupuesto(max_tokens)` (≈L115-124): instrucción breve (“Límite máximo: {max_tokens} tokens (no es una meta). Responde en 2 a 5 oraciones cortas, directo a lo preguntado. Prioriza pasos o indicaciones concretas según el contexto. No repitas el contexto, no des preámbulos y no agregues información ajena. Si el contexto no alcanza, dilo en una frase breve sin inventar.”).
  - `_build_prompt(...)` (≈L138-153): etiqueta contexto como `CONTEXTO (fuente única, no lo repitas):` y pide `RESPUESTA (breve, directa, en prosa, solo con base en el contexto):`.
  - `_build_messages(...)` (≈L196-209): mismo ajuste de contexto/instrucción que `_build_prompt`.
  - `seleccionar_chunks_contexto(chunks, pregunta, guia=None, max_tokens=None, max_chunks=8)` (≈L156-168): **cambio de firma** (agrega `max_chunks=8`, `max_tokens` default `None`→resuelve a `MAX_TOKENS_RESPUESTA`). Recorre solo `list(chunks)[:max_chunks]` y usa `max_tokens` efectivo para el presupuesto de prompt. Corrige el bug de que el `max_tokens` del request no afectaba la selección de contexto.
- `api/motor_ia/core/rag.py`
  - `PESOS_INTENCION` (≈L19-27): agrega `"llenado_formulario": (0.5, 0.5)`.
  - `detectar_intencion(pregunta)` (≈L208-247): nueva rama antes de `procedimiento` que retorna `"llenado_formulario"` si la pregunta contiene keywords de llenado/formulario/campo (llenar, completar, rellenar, anotar, ingresar, campo, formulario, seccion, pantalla, casilla, total, familias, poblacion, afectadas, afectados, cuantos pongo, que pongo, como registro).
- `api/motor_ia/routes/chat.py`
  - `ChatRequest.limite` default `15` → `8` (Field: “Maximo de fuentes/fragments a considerar (top N)”). Descripción de `pregunta` actualizada a neutra.
  - Construcción de contexto LLM (≈L156-162): `seleccionar_chunks_contexto(chunks_filtrados[: req.limite], req.pregunta, guia=guia, max_tokens=req.max_tokens, max_chunks=req.limite)`.
- `api/motor_ia/routes/voz.py`
  - Importa `MAX_TOKENS_RESPUESTA`.
  - Búsqueda `buscar_cascada(..., limite=45)` → `limite=8`; `fuentes` y `chunks_para_llm` recortados a top 8; `seleccionar_chunks_contexto(..., max_tokens=MAX_TOKENS_RESPUESTA, max_chunks=8)`.

### FUERA DEL REPO
- No aplica.

## 4) Migraciones
- **No aplica.** No hay migración nueva. No se modifica esquema `motor_ia` ni otros esquemas.

## 5) BD — objetos creados/alterados
- No aplica (sin cambios de BD).

## 6) APIs y esquemas

### Endpoints afectados (comportamiento; contrato de ruta sin cambio)

| Método y ruta | Auth | Cambio |
|---|---|---|
| `POST /api/v2/motor-ia/chat` | Ninguna (igual que antes) | Default `limite` 15→8; la selección de contexto usa top `limite` (max 8 por default) y respeta `max_tokens` del request. Respuestas más breves/orientativas por prompt. |
| `POST /api/v2/motor-ia/voz` | Ninguna (igual que antes) | Contexto reducido a top 8 (antes 45) y selección con `max_chunks=8`. |

**Request `POST /api/v2/motor-ia/chat` (campos relevantes; sin romper compatibilidad):**
- `pregunta` (string, requerido) — sin cambio.
- `limite` (int, default **8**, antes 15) — máximo de fuentes/fragments a considerar (top N).
- `umbral` (float, default 0.30) — sin cambio.
- `max_tokens` (int|null, default null → usa `LLM_MAX_TOKENS` env, default 512) — sin cambio de nombre/tipo; ahora también dimensiona la selección de contexto.
- `tipo_id`, `documento_id`, `documento_ids`, `grupo_id`, `termino`, `llm_externo` — sin cambio.

**Respuesta:** mismo envelope SSE/JSON de antes (`type: token/error/done`, `done` con `pregunta`, `tokens`, `fuentes`, `intencion`, `citas`). No se renombraron campos. El valor `intencion` ahora puede ser además `llenado_formulario`.

**Contratos que NO cambian:** rutas, método, auth, nombres de campos existentes, formato SSE, estructura `fuentes/citas`, endpoints de búsqueda/documentos/tipos/grupos/llm/verificacion/health.

## 7) Config/entorno
- No aplica. Se sigue usando `LLM_MAX_TOKENS` (default 512) y `LLM_RAZONAMIENTO_TOKENS` existentes.

## 8) Servicios/procesos
- No aplica (sin cambio de systemd/puertos/workers). Requiere reinicio del proceso API para tomar el nuevo código Python.

## 9) Replicación en el gemelo
0. **Backup antes de tocar nada:** `bash despliegue/scripts/generar_dump.sh` y confirmar dump en `despliegue/dump/`.
1. Obtener el código de este cambio (cherry-pick/merge del commit cuando se versionen estos 4 archivos + este doc).
2. No hay `pip install` nuevo ni migración.
3. Reiniciar API para recargar código: `./stop.sh && ./start_api.sh` (o el restart del servicio systemd de la API en el gemelo).
4. (Opcional) ajustar `LLM_MAX_TOKENS` en `.env` si se desea un tope menor por defecto (p. ej. 160) y reiniciar.

## 10) Verificación
**Local (origen, realizado):**
- `python3 -m py_compile api/motor_ia/core/llm.py api/motor_ia/core/rag.py api/motor_ia/routes/chat.py api/motor_ia/routes/voz.py` → `OK` (2026-12-07).

**En el gemelo (recomendado, tras reinicio):**
```bash
# 1) health
curl -sS http://127.0.0.1:<PUERTO>/api/v2/motor-ia/health

# 2) chat breve/orientativo (ajustar grupo/documento según datos del gemelo)
curl -sS -N -X POST http://127.0.0.1:<PUERTO>/api/v2/motor-ia/chat \
  -H 'Content-Type: application/json' \
  -d '{"pregunta":"¿Cómo debo llenar familias afectadas y total población?","limite":8,"max_tokens":160}'

# 3) confirmar que max_tokens bajo acorta (comparar con 120)
#    y que la respuesta no inventa cifras fuera del contexto.
```
- Esperado: respuesta corta (pocas oraciones), orientativa, sin preámbulo, sin repetir el contexto, sin datos inventados; evento `done` con `intencion` (p. ej. `llenado_formulario` o `general` según match) y `fuentes` <= 8.
- No verificado en esta sesión: ejecución end-to-end contra un LLM/proveedor real (depende de modelo/proveedor configurado en el entorno).

## 11) Notas
- `max_tokens` es tope, no longitud exacta; para respuestas más cortas bajar `max_tokens` (request o `LLM_MAX_TOKENS`).
- El top 8 reduce contexto irrelevante pero puede omitir un chunk útil en preguntas muy amplias; `limite` sigue siendo configurable por request.
- La intención `llenado_formulario` se detecta por keywords; preguntas ambiguas pueden caer en `general` (la guía general también es breve/orientativa).
- No se commiteó ni se reinició la API en esta sesión.
