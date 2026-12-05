# MOTORIA — `/llm/modo`, `/llm/uso/resumen` y CRUD proveedores públicos (sin `X-API-Key`)

## 1. Contexto

- **Esquema(s) BD:** ninguno (sin migración).
- **Módulo/API:** `api/motor_ia` (`/api/v2/motor-ia`), endpoints LLM/proveedores.
- **Rama:** `actualizaciones` (working tree).
- **Fecha:** 2026-12-03.

## 2. Objetivo y decisiones

- **Objetivo:** frontend sin API key puede consultar/cambiar modo, ver resumen de uso y administrar proveedores LLM (registrar/editar/eliminar/probar), alineado a petición explícita.
- **Decisión explícita (usuario):** quitar API key en esos endpoints; luego “revisa todo el tema de motor-ia”.
- **Riesgo aceptado temporal:** CRUD de proveedores expone mutaciones sensibles (incluye alta/edición de apikey cifrada en BD y prueba contra proveedor externo) sin auth. Revertir cuando haya flujo de key/JWT.

## 3. Archivos

### Nuevos
- `cambios_replicacion/MOTORIA_llm_y_proveedores_publicos.md` — este handoff.

### Modificados
- `api/motor_ia/routes/llm.py`: removido `dependencies=[Depends(_validar_token_api)]` de `GET/POST /modo`, `GET /uso/resumen`, `POST /proveedores`, `PUT /proveedores/{id}`, `DELETE /proveedores/{id}`, `POST /proveedores/{id}/probar`. Docstring `GET /modo` sin mención a X-API-Key.
- `api/motor_ia/security.py`: `api_key_scheme.description` ya no lista proveedores; mantiene `/verificacion/general` y escrituras de `/documentos`, `/tipos-documento`, `/grupos`.
- `docs/motor_ia/API_IA.md`, `docs/motor_ia/README.md`, `IA_EXTERNA_GROQ.md`: tablas/ejemplos actualizados a público.
- `cambios_replicacion/INSTRUCCIONES.md`: fila AG actualizada.

### Cambio adicional (solicitado luego)
- Escritura/admin MotorIA pasan de `X-API-Key` a **JWT Bearer admin/superadmin** (`id_rol` 1 o 2, inicio de sesión existente): `POST/PUT/DELETE /documentos*`, `POST /documentos/{id}/verificar`, `POST/PUT/DELETE /tipos-documento*`, `POST/PUT/DELETE /grupos*`, `POST /verificacion/general`. Implementado en `api/motor_ia/security.py:require_admin_motoria` y rutas.

## 4. Migraciones
- No aplica.

## 5. BD
- No aplica.

## 6. APIs y esquemas

| Método | Ruta | Auth antes | Auth después |
|---|---|---|---|
| GET | `/api/v2/motor-ia/llm/modo` | X-API-Key | **Público** |
| POST | `/api/v2/motor-ia/llm/modo` | X-API-Key | **Público** |
| GET | `/api/v2/motor-ia/llm/uso/resumen` | X-API-Key | **Público** |
| GET | `/api/v2/motor-ia/llm/proveedores` | Público | Público |
| GET | `/api/v2/motor-ia/llm/proveedores/{id}` | Público | Público |
| POST | `/api/v2/motor-ia/llm/proveedores` | X-API-Key | **Público** |
| PUT | `/api/v2/motor-ia/llm/proveedores/{id}` | X-API-Key | **Público** |
| DELETE | `/api/v2/motor-ia/llm/proveedores/{id}` | X-API-Key | **Público** |
| POST | `/api/v2/motor-ia/llm/proveedores/{id}/probar` | X-API-Key | **Público** |

Contratos request/response sin cambio, salvo auth.

## 7. Config/entorno
- `POST /llm/modo` con `persistir=true` escribe `LLM_MODE` en `.env` (preexistente, ahora sin auth).

## 8. Servicios/procesos
- Reiniciar API: `sudo systemctl restart sinagersat-api`.

## 9. Replicación gemelo
0. `bash despliegue/scripts/generar_dump.sh`
1. `git pull <remoto> <rama>`
2. Sin migraciones/deps nuevas.
3. `sudo systemctl restart sinagersat-api`
4. Verificar curls abajo.

## 10. Verificación

```bash
BASE=http://127.0.0.1:8000/api/v2/motor-ia
curl -s -o /dev/null -w 'modo %{http_code}\n' "$BASE/llm/modo"
curl -s -o /dev/null -w 'uso %{http_code}\n' "$BASE/llm/uso/resumen"
curl -s -o /dev/null -w 'prov-post %{http_code}\n' -X POST "$BASE/llm/proveedores" -H 'Content-Type: application/json' -d '{"nombre":"test_tmp","base_url":"http://x","modelo_base":"x"}'
# luego DELETE /llm/proveedores/{id} del creado -> 200, y probar 404/validaciones según caso
```

**Observado origen 2026-12-03:** tras reinicio, `GET modo 200`, `GET uso/resumen 200`, `POST modo 200`; antes del cambio de proveedores `POST proveedores` sin key daba `401`; tras cambio compila con `python3 -m py_compile` OK — **pendiente curl post-reinicio de esta iteración**.

## 11. Notas/rollback
- Rollback: restaurar `dependencies=[Depends(_validar_token_api)]` en esos 7 endpoints y descripción Swagger; reiniciar API.
- PENDIENTE: definir política definitiva (JWT/key) para CRUD proveedores; hoy es público por pedido.
