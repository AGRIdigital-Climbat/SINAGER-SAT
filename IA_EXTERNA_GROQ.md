# IA externa (Groq) — comandos rápidos

## Estado actual
- Embeddings local: OK (`/api/v2/motor-ia/...` health).
- Proveedores LLM en BD: 0.
- `.env`: `LLM_MODE=external`, `LLM_API_BASE=https://api.groq.com/openai/v1`, `LLM_MODEL=openai/gpt-oss-20b`, **sin `LLM_API_KEY`**.
- Por eso `/chat` con `llm_externo=true` no tiene proveedor válido y falla.

## Autenticación de las APIs de motor_ia
Todas las escrituras y `/llm/modo`, `/llm/uso/resumen` requieren header:
```
X-API-Key: <API_AUTH_TOKEN del .env>
```
Lecturas (`/proveedores`, `/chat`) son públicas.

## Opción A — Configurar por .env (más simple)
1. Editar `.env`:
```
LLM_API_KEY=gsk_...tu_clave_groq...
LLM_API_BASE=https://api.groq.com/openai/v1
LLM_MODEL=openai/gpt-oss-20b
LLM_MODE=external
```
2. Reiniciar API:
```
systemctl restart sinagersat-api.service
```
3. Verificar modo:
```
TOKEN=$(grep '^API_AUTH_TOKEN=' .env | cut -d= -f2)
curl -s -H "X-API-Key: $TOKEN" http://127.0.0.1:8000/api/v2/motor-ia/llm/modo
```

## Opción B — Registrar proveedor en BD (recomendado para múltiples)
1. Crear proveedor:
```
TOKEN=$(grep '^API_AUTH_TOKEN=' .env | cut -d= -f2)
curl -s -X POST http://127.0.0.1:8000/api/v2/motor-ia/llm/proveedores \
  -H "X-API-Key: $TOKEN" -H "Content-Type: application/json" \
  -d '{"nombre":"Groq","base_url":"https://api.groq.com/openai/v1","apikey":"gsk_...","modelo_base":"openai/gpt-oss-20b","estado_manual":true}'
```
2. Listar:
```
curl -s http://127.0.0.1:8000/api/v2/motor-ia/llm/proveedores
```
3. Probar:
```
curl -s -X POST -H "X-API-Key: $TOKEN" http://127.0.0.1:8000/api/v2/motor-ia/llm/proveedores/1/probar
```

## Probar chat externo
```
curl -s -N -X POST http://127.0.0.1:8000/api/v2/motor-ia/chat \
  -H "Content-Type: application/json" \
  -d '{"pregunta":"Hola","llm_externo":true}'
```

## Comandos rápidos de verificación
- Proveedores: `curl -s http://127.0.0.1:8000/api/v2/motor-ia/llm/proveedores`
- Modo: `curl -s -H "X-API-Key: $TOKEN" http://127.0.0.1:8000/api/v2/motor-ia/llm/modo`
- Embeddings health: `curl -s http://127.0.0.1:8001/health`
- Uso: `curl -s -H "X-API-Key: $TOKEN" "http://127.0.0.1:8000/api/v2/motor-ia/llm/uso/resumen"`

## Nota importante
- `motor_ia.documentos` y `chunks` están vacíos en dev; por eso `/chat` responde "No encontre documentos relevantes" sin llamar al LLM. Sube/indexa documentos primero.

## Si algo no funciona
- `proveedores` vacío y sin `LLM_API_KEY`: chat externo falla (no hay proveedor).
- `estado_modelo=false` en `/probar`: clave inválida o modelo no disponible.
- `LLM_MODE=local` pero no hay modelo GGUF: chat local falla.
- Reiniciar API tras cambiar `.env`.
