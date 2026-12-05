# MOTORIA — `/llm/modo` y `/llm/uso/resumen` públicos (sin `X-API-Key`)

## 1. Contexto

- **Esquema(s) BD:** ninguno (sin migración).
- **Módulo/API:** `api/motor_ia` (router `/api/v2/motor-ia`), endpoints LLM.
- **Rama:** `actualizaciones` (working tree, sin commit al redactar).
- **Commit:** pendiente (cambio local no commiteado).
- **Fecha:** 2026-12-03.

## 2. Objetivo y decisiones

- **Objetivo:** permitir que el frontend consuma los endpoints de modo/uso LLM sin `X-API-Key`, alineando con el comportamiento deseado reportado por integración frontend.
- **Decisión (usuario, explícita):** “por el momento hazlo asi sin api key”. Se quitaron los 3 endpoints solicitados/revisados: `GET /llm/modo`, `POST /llm/modo`, `GET /llm/uso/resumen`.
- **Seguridad/alcance:** cambio deliberado y temporal de contrato de auth. `POST /llm/modo` puede cambiar el modo global y, con `persistir=true` (default), escribe `LLM_MODE` en `.env`; queda público por decisión explícita. **Revertir a auth** cuando el frontend tenga flujo de key.
- **No cambia:** mutaciones de proveedores LLM (`POST/PUT/DELETE /llm/proveedores`, `POST /llm/proveedores/{id}/probar`) siguen exigiendo `X-API-Key` vía `_validar_token_api`. Resto de endpoints protegidos de motor_ia sin cambio.

## 3. Archivos

### Nuevos
- `cambios_replicacion/MOTORIA_llm_modo_uso_resumen_publicos.md` — este handoff.

### Modificados
- `api/motor_ia/routes/llm.py`
  - `GET /modo` (antes L42): removido `dependencies=[Depends(_validar_token_api)]`; docstring ya no indica “Requiere `X-API-Key` (único endpoint de lectura bajo token)”.
  - `POST /modo` (antes L55): removido `dependencies=[Depends(_validar_token_api)]`; firma/validación/lógica sin cambio.
  - `GET /uso/resumen` (antes L229): removido `dependencies=[Depends(_validar_token_api)]`; firma/filtros/lógica sin cambio.
  - Se mantiene `from ..security import _validar_token_api` porque lo usan `POST/PUT/DELETE /proveedores` y `POST /proveedores/{id}/probar`.
- `api/motor_ia/security.py`
  - `api_key_scheme.description`: se quitó `/llm/modo, /llm/uso/resumen` de la lista de endpoints protegidos. Sigue documentando proveedores mutantes, `/verificacion/general` y escrituras de `/documentos`, `/tipos-documento`, `/grupos`.
- `docs/motor_ia/API_IA.md` — tabla LLM: `GET/POST /llm/modo` y `GET /llm/uso/resumen` auth `No`; ejemplos curl sin `X-API-Key`; verificación rápida espera 200 para modo/uso resumen.
- `docs/motor_ia/README.md` — tabla y ejemplo de verificación `/llm/modo` sin key.
- `docs/motor_ia/PLAN_INTEGRACION.md` — checks actualizados a público/compatibilidad frontend.
- `IA_EXTERNA_GROQ.md` — sección auth y comandos rápidos actualizados (modo/uso resumen sin header).

### Fuera del repo
- No aplica.

## 4. Migraciones

- **No aplica.** Sin cambios de esquema/BD. No se creó archivo en `database/migrations/` ni en `despliegue/migraciones/`.

## 5. BD — objetos creados/alterados

- **No aplica.** Ninguna tabla/vista/índice/columna/constraint modificada.

## 6. APIs y esquemas

### Endpoints tocados

| Método | Ruta completa | Auth antes | Auth después | Params/body | Respuesta |
|---|---|---|---|---|---|
| GET | `/api/v2/motor-ia/llm/modo` | `X-API-Key` (`_validar_token_api`) | **Ninguna (público)** | ninguno | JSON `{ "modo": "local"|"external", "modos_disponibles": ["local","external"], "llm_externo_usado": bool }` |
| POST | `/api/v2/motor-ia/llm/modo` | `X-API-Key` (`_validar_token_api`) | **Ninguna (público)** | body `ModoRequest { modo: str ("local"|"external"), persistir: bool=true }` | JSON `{ "mensaje": str, "modo": str, "persistido": bool, "llm_externo_usado": bool }`; 400 si `modo` inválido |
| GET | `/api/v2/motor-ia/llm/uso/resumen` | `X-API-Key` (`_validar_token_api`) | **Ninguna (público)** | query `desde?: YYYY-MM-DD`, `hasta?: YYYY-MM-DD` | JSON `{ ...llm, "uso_total": {llamadas,llamadas_exitosas,llamadas_sin_exito,tokens_total}, "embeddings": {...} }` |

### Contratos que NO cambian

- `GET /api/v2/motor-ia/llm/proveedores` — público.
- `GET /api/v2/motor-ia/llm/proveedores/{proveedor_id}` — público.
- `POST /api/v2/motor-ia/llm/proveedores` — **protegido** `X-API-Key`.
- `PUT /api/v2/motor-ia/llm/proveedores/{proveedor_id}` — **protegido** `X-API-Key`.
- `DELETE /api/v2/motor-ia/llm/proveedores/{proveedor_id}` — **protegido** `X-API-Key`.
- `POST /api/v2/motor-ia/llm/proveedores/{proveedor_id}/probar` — **protegido** `X-API-Key`.
- Resto de motor_ia: `/verificacion/general` y escrituras docs/tipos/grupos siguen protegidas; lecturas públicas según comportamiento previo.

### Ejemplo respuesta `GET /llm/modo`

```json
{
  "modo": "external",
  "modos_disponibles": ["local", "external"],
  "llm_externo_usado": true
}
```

### Códigos de error relevantes

- `GET/POST /llm/modo`, `GET /llm/uso/resumen`: ya no deben devolver `401 Token invalido.` por ausencia de `X-API-Key`. `POST /modo` conserva `400` con `detail: "modo debe ser uno de ['local', 'external']"` para modo inválido.
- Proveedores mutantes sin key: `401 {"detail":"Token invalido."}` (o 500 si `API_AUTH_TOKEN` no configurado, comportamiento preexistente de `_validar_token_api`).

## 7. Config/entorno

- Sin nuevas variables. `API_AUTH_TOKEN` sigue usándose para endpoints protegidos. `LLM_MODE` puede ser escrito por `POST /llm/modo` cuando `persistir=true` (comportamiento preexistente, ahora alcanzable sin key).

## 8. Servicios/procesos

- No se crean/cambian units. Se requiere reinicio/reload de la API para tomar el cambio de código:
  - `sudo systemctl restart sinagersat-api` (o el flujo habitual del despliegue).
- Verificar servicio activo y workers escuchando según configuración del servidor.

## 9. Replicación en el gemelo

0. **Respaldo antes de tocar nada:**
   ```bash
   bash despliegue/scripts/generar_dump.sh
   ls -lh despliegue/dump/
   ```
1. **Código:**
   ```bash
   git pull <remoto> <rama>
   ```
2. **Dependencias:** no aplica (sin cambios en `requirements.txt`).
3. **Migraciones:** no aplica.
4. **Reiniciar API:**
   ```bash
   sudo systemctl restart sinagersat-api
   sudo systemctl status sinagersat-api --no-pager
   ```
5. **Confirmar:** servicio `active`, sin errores en logs.

## 10. Verificación

### SQL
- No aplica (sin cambios BD).

### Curl (gemelo, tras replicar)

```bash
BASE=http://127.0.0.1:8000/api/v2/motor-ia

# Antes: 401 sin token. Después: 200.
curl -s -o /dev/null -w 'GET modo %{http_code}\n' "$BASE/llm/modo"
curl -s -o /dev/null -w 'GET uso_resumen %{http_code}\n' "$BASE/llm/uso/resumen"

# POST modo público (usar persistir false en prueba para no tocar .env)
curl -s -o /dev/null -w 'POST modo %{http_code}\n' \
  -X POST "$BASE/llm/modo" -H 'Content-Type: application/json' \
  -d '{"modo":"external","persistir":false}'

# Regresión: mutaciones proveedores siguen protegidas
curl -s -o /dev/null -w 'POST proveedor sin token %{http_code}\n' \
  -X POST "$BASE/llm/proveedores" -H 'Content-Type: application/json' \
  -d '{"nombre":"x","base_url":"http://x","modelo_base":"x"}'
```

**Esperado:** `GET modo 200`, `GET uso_resumen 200`, `POST modo 200`, `POST proveedor sin token 401`.

### Resultados observados (origen, 2026-12-03)

- `python3 -m py_compile api/motor_ia/routes/llm.py api/motor_ia/security.py` — OK (sin salida).
- `git diff --stat`: 6 files, 24 insertions(+), 31 deletions(-).
- No se ejecutó curl contra servicio en esta sesión (cambio de código/documentación; verificar en despliegue/reinicio).

## 11. Notas / rollback

- **Riesgo:** `POST /llm/modo` público permite a cualquier cliente con acceso de red a la API cambiar el modo global y persistir `LLM_MODE` en `.env`. Aceptado temporalmente por pedido explícito.
- **Rollback:** restaurar `dependencies=[Depends(_validar_token_api)]` en los 3 endpoints de `api/motor_ia/routes/llm.py`, restaurar descripción en `api/motor_ia/security.py`, y revertir docs. Reiniciar API.
- **Pendiente:** re-proteger endpoints cuando frontend tenga flujo de X-API-Key; evaluar si `POST /modo` debe volver a protegido antes que GETs.
