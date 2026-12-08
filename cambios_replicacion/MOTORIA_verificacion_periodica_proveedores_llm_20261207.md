# Handoff — Verificación periódica de proveedores LLM externos (motor_ia)

## 1. Contexto
- Esquema(s): `motor_ia` (tabla existente `motor_ia.proveedores_llm`; sin cambios de esquema).
- Módulo(s): `api/motor_ia` (core/routes) + `scripts/` + `deploy/systemd/`.
- Rama: `actualizaciones`. Commit: sin commitear al momento de redactar este handoff (cambios en working tree).
- Fecha: 2026-12-07.

## 2. Objetivo y decisiones
- Objetivo: detectar automáticamente cuando una API key/proveedor LLM externo está caído o recuperado, actualizando `estado_modelo` y `ultima_verificacion` en BD, para que el pool de `/chat` externo refleje el estado real sin intervención manual.
- Decisiones:
  - Verificación periódica cada **15 minutos** (`OnUnitActiveSec=15min`) + 5 min tras boot (`OnBootSec=5min`, `Persistent=true`).
  - Alcance por corrida: **todos** los proveedores con `estado_manual=true` (incluye los que ya están en `estado_modelo=false` para autocuración). Sin flag por defecto excluye deshabilitados manualmente. Flag opcional `--solo-caidos`.
  - Prueba real: llamada mínima `chat.completions.create` (modelo del proveedor, mensaje "Responde unicamente con la palabra OK", `max_tokens=64`, timeout 30s) con la misma lógica usada por `POST /llm/proveedores/{id}/probar`.
  - La apikey **nunca** se imprime en logs/salida; solo se descifra en memoria.
  - Un fallo individual no aborta la corrida; exit code 0 salvo error fatal (p. ej. BD inaccesible => exit 2).
  - No se cambia `estado_manual` (control humano). No se crea migración (no hay cambio de BD).
  - Se reutiliza `actualizar_estado_modelo_proveedor()` existente (ya hace `estado_modelo=%s, ultima_verificacion=NOW()`).
  - Referencia inexistente a `verificar_proveedores.py` en mensajes de error se corrige a `scripts/verificar_proveedores_llm.py`.

## 3. Archivos

### NUEVOS
- `scripts/verificar_proveedores_llm.py` — script CLI/oneshot: consulta proveedores habilitados, prueba conexión, actualiza `estado_modelo/ultima_verificacion`, imprime resumen (o JSON con `--json`).
- `deploy/systemd/sinagersat-verificar-llm.service` — unidad oneshot que ejecuta el script con el venv del proyecto y `EnvironmentFile=.env`.
- `deploy/systemd/sinagersat-verificar-llm.timer` — timer 15 min (Persistent) que dispara el service.
- `cambios_replicacion/MOTORIA_verificacion_periodica_proveedores_llm_20261207.md` — este handoff.

### MODIFICADOS
- `api/motor_ia/core/llm.py` → agrega función reusable `probar_conexion_proveedor(base_url, apikey, modelo_base, timeout=30.0) -> (ok: bool, error: str|None)` (usa `OpenAI` + `httpx.Client(timeout)`, `ensure_ipv4_preferred()`, captura causa; no registra secretos). Reemplaza mensaje `"ejecuta verificar_proveedores.py"` por `"ejecuta scripts/verificar_proveedores_llm.py"` en los dos `ValueError` de `generar_respuesta_externo`/`generar_respuesta_stream_externo`.
- `api/motor_ia/routes/llm.py` → `POST /llm/proveedores/{proveedor_id}/probar` (`probar_proveedor`) reutiliza `probar_conexion_proveedor()` y `decrypt_secret()`; mantiene contrato de respuesta (`proveedor_id,nombre,estado_modelo,modelo_base,error?`) y sigue actualizando estado en BD. Error de descifrado marca `estado_modelo=false` y devuelve error controlado (sin apikey).
- `deploy/desplegar_todo.sh` → copia `sinagersat-verificar-llm.service` y `sinagersat-verificar-llm.timer` a `/etc/systemd/system/`, ejecuta `daemon-reload`, `enable --now sinagersat-verificar-llm.timer` (además del enable existente de `motoria-embeddings.service`).

### FUERA DEL REPO
- `/etc/systemd/system/sinagersat-verificar-llm.service` y `/etc/systemd/system/sinagersat-verificar-llm.timer` (se instalan copiando desde `deploy/systemd/`).
- No se toca `.env` ni claves.

## 4. Migraciones
- No aplica. No hay migración nueva. La tabla `motor_ia.proveedores_llm` y sus columnas `estado_modelo`, `ultima_verificacion` ya existen (v2.63.0).
- Comprobar que no se requiere migración: `SELECT column_name FROM information_schema.columns WHERE table_schema='motor_ia' AND table_name='proveedores_llm' AND column_name IN ('estado_modelo','ultima_verificacion');` debe devolver 2 filas.

## 5. BD — objetos creados/alterados
- No se crean ni alteran objetos. Se usan (existentes):
  - `motor_ia.proveedores_llm` columnas usadas: `id, nombre, base_url, apikey, modelo_base, razonamiento_tokens, estado_manual, estado_modelo, ultima_verificacion`.
  - Actualización realizada por `api/motor_ia/db/queries.py:actualizar_estado_modelo_proveedor(proveedor_id, estado_modelo)`: `UPDATE motor_ia.proveedores_llm SET estado_modelo=%s, ultima_verificacion=NOW() WHERE id=%s`.

## 6. APIs y esquemas
| Método / ruta | Auth | Cambio | Respuesta / notas |
|---|---|---|---|
| `POST /api/v2/motor-ia/llm/proveedores/{proveedor_id}/probar` | pública (según router actual de motor_ia; sin JWT) | **sin cambio de contrato**; refactor interno para reutilizar `probar_conexion_proveedor()` | `{"proveedor_id":int,"nombre":str,"estado_modelo":bool,"modelo_base":str,"error"?:str}`. 404 `{"detail":"Proveedor no encontrado"}`. Si falla descifrado: `estado_modelo=false`, `error="No se pudo descifrar apikey: ..."`. |
| `GET /api/v2/motor-ia/llm/proveedores` | pública | sin cambio | lista incluye `estado_modelo`, `ultima_verificacion`, `apikey_configurada`; nunca expone apikey. |
| `GET /api/v2/motor-ia/llm/modo` | pública | sin cambio | sin cambio. |
| `POST /api/v2/motor-ia/chat` | según endpoint existente | sin cambio de contrato; mensajes de error cuando no hay proveedores válidos ahora mencionan `scripts/verificar_proveedores_llm.py` | comportamiento de selección intacto (`estado_manual=true` y `estado_modelo=true`, cooldown en memoria por fallo). |

Contratos existentes que NO cambian: CRUD proveedores, `/llm/modo`, `/chat`, `/busqueda`, documentos/tipos/grupos (ya protegidos por JWT admin/superadmin según handoff AG).

## 7. Config/entorno
- No se agregan variables nuevas. Usa las existentes del `.env` (cargado por `api.motor_ia.config`/app): `DATABASE_URL`/conexión DB del proyecto y credenciales motor_ia; `LLM_API_KEY/LLM_API_BASE/LLM_MODEL` solo como fallback env ya existente.
- Sin cambios en `requirements.txt` (usa `openai`/`httpx` ya presentes).

## 8. Servicios/procesos
- Unidad nueva: `sinagersat-verificar-llm.service`
  - `Type=oneshot`, `User=prosuco`, `Group=prosuco`
  - `WorkingDirectory=/home/prosuco/SINAGERSAT/BaseData`
  - `EnvironmentFile=/home/prosuco/SINAGERSAT/BaseData/.env`
  - `ExecStart=/home/prosuco/SINAGERSAT/BaseData/venv/bin/python /home/prosuco/SINAGERSAT/BaseData/scripts/verificar_proveedores_llm.py`
- Timer nuevo: `sinagersat-verificar-llm.timer`
  - `OnBootSec=5min`, `OnUnitActiveSec=15min`, `Persistent=true`, `Unit=sinagersat-verificar-llm.service`, `WantedBy=timers.target`
- No cambia `sinagersat-api.service` ni `motoria-embeddings.service`.
- Estado esperado tras despliegue: `sinagersat-verificar-llm.timer` `active (waiting)`; `sinagersat-verificar-llm.service` `inactive`/`dead` entre ejecuciones y `exit 0` al correr.

## 9. Replicación en el gemelo (pasos ejecutables)
0. Respaldo antes de tocar nada (obligatorio):
   ```bash
   cd /home/prosuco/SINAGERSAT/BaseData
   bash despliegue/scripts/generar_dump.sh
   ls -lh despliegue/dump/
   ```
   Confirmar dump `.sql` reciente.
1. Código:
   ```bash
   cd /home/prosuco/SINAGERSAT/BaseData
   git pull <remoto> actualizaciones   # o la rama/commit que contenga este paquete
   ```
2. Sin migración de BD. (No ejecutar SQL estructural.)
3. Permiso de ejecución (si el checkout no lo preserva):
   ```bash
   chmod +x scripts/verificar_proveedores_llm.py
   ```
4. Instalar/activar timer (como root):
   ```bash
   sudo cp deploy/systemd/sinagersat-verificar-llm.service /etc/systemd/system/
   sudo cp deploy/systemd/sinagersat-verificar-llm.timer /etc/systemd/system/
   sudo systemctl daemon-reload
   sudo systemctl enable --now sinagersat-verificar-llm.timer
   ```
5. (Opcional, recomendado) reiniciar API para cargar el refactor de `/probar` y el mensaje corregido:
   ```bash
   sudo systemctl restart sinagersat-api.service
   ```
6. Prueba manual de una corrida:
   ```bash
   cd /home/prosuco/SINAGERSAT/BaseData
   ./venv/bin/python scripts/verificar_proveedores_llm.py
   ```

## 10. Verificación

### SQL (gemelo, después de replicar)
```sql
-- proveedores y estado de verificación
SELECT id, nombre, modelo_base, estado_manual, estado_modelo, ultima_verificacion
FROM motor_ia.proveedores_llm
ORDER BY id;
```
Esperado: tras ejecutar el script/timer, `ultima_verificacion` actualizada para proveedores con `estado_manual=true` y `estado_modelo` coherente con la prueba real.

### Comandos
```bash
# timer activo
systemctl status sinagersat-verificar-llm.timer --no-pager
systemctl list-timers --all | grep verificar-llm

# ejecución manual
cd /home/prosuco/SINAGERSAT/BaseData
./venv/bin/python scripts/verificar_proveedores_llm.py
./venv/bin/python scripts/verificar_proveedores_llm.py --json

# logs
journalctl -u sinagersat-verificar-llm.service -n 50 --no-pager

# endpoint manual (contrato intacto)
curl -s -X POST http://127.0.0.1:8000/api/v2/motor-ia/llm/proveedores/1/probar
curl -s http://127.0.0.1:8000/api/v2/motor-ia/llm/proveedores
```
Esperado: script imprime `[OK|FAIL] id=... nombre=... modelo=...` y `RESUMEN total=N ok=X fallidos=Y`; endpoint `/probar` responde JSON con `estado_modelo` bool.

### Resultados reales observados (origen, 2026-12-07)
- `python3 -m py_compile scripts/verificar_proveedores_llm.py api/motor_ia/core/llm.py api/motor_ia/routes/llm.py` => OK.
- No se ejecutó contra BD real en esta sesión (sin verificación de conexión DB aquí); la lógica replica exactamente la prueba manual existente de `/probar`.
- Estado previo observado del entorno: `.env` con `LLM_MODE=external`, `LLM_API_BASE=https://api.groq.com/openai/v1`, `LLM_MODEL=openai/gpt-oss-20b`, sin `LLM_API_KEY` en `.env` (fallback env no utilizable); proveedores se gestionan en BD. No había timer/cron de verificación LLM antes de este cambio.

## 11. Notas / rollback
- Compatibilidad: sin cambio de esquema ni de contratos API. El chat externo sigue seleccionando solo proveedores `estado_manual=true` y `estado_modelo=true`.
- Limitación conocida: la selección en memoria mantiene cooldown de fallo 15 min (`_fallos_recientes` en `core/llm.py`) por proceso; el script actualiza BD pero no limpia la memoria de un worker ya corriendo. Tras recuperación, el worker reintentará naturalmente cuando expire cooldown/ocurra nueva selección; el estado en BD queda correcto.
- Riesgo operativo: intervalos muy bajos pueden consumir cuota del proveedor; 15 min es valor conservador.
- Rollback:
  ```bash
  sudo systemctl disable --now sinagersat-verificar-llm.timer
  sudo rm -f /etc/systemd/system/sinagersat-verificar-llm.service /etc/systemd/system/sinagersat-verificar-llm.timer
  sudo systemctl daemon-reload
  # revertir código a commit anterior (git revert/checkout según flujo)
  sudo systemctl restart sinagersat-api.service
  ```
- No commitear automáticamente; commitear solo si el usuario lo pide.
