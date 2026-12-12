# EDAN_localidad_rol1_crear_editar_consolidar_v291.md

## 1. Contexto
- Esquema/módulo: `edan` (localidades EDAN). Tablas: `edan.edan_localidades`, `edan.edan`.
- Rama: `release/terminado`. Estado: working tree (sin commit final; checkpoint previo `27c6ad2`). Fecha: 2026-12-12.
- No hay migración de BD. Es un cambio de control de acceso en código Python.

## 2. Objetivo y decisiones
- Objetivo: permitir que el rol 1 (`superadmin`) opere localidades EDAN con la misma lógica que el rol 6 (UGR municipio), salvo que **solo puede crear/editar/eliminar/aprobar/consolidar localidades propias** (`id_usuario = id_usuario_rol1`).
- Decisiones acordadas con el usuario:
  - Rol 1 entra en `ROLES_LOCALES = (1, 6, 7)` para poder crear localidades.
  - Rol 1 entra en `ROLES_EDAN_CREA = (1, 6)` para poder crear/editar/eliminar EDAN cabecera.
  - Rol 1 en `consolidar()` puede consolidar solo localidades propias (`id_usuario = id_usuario_rol1`), todas del mismo municipio por lote (ya validado por la función).
  - Rol 1 **no** usa `consolidar_auto()` (consolida todo el municipio, solo rol 6).
  - `deshacer_consolidacion()` ya verifica `id_usuario_ugr != id_usuario`, así que rol 1 solo deshace lo que consolidó.
  - Rol 6 y 7 **sin cambios** (exactamente como estaban antes).
- Rechazado: dar a rol 1 acceso a `consolidar_auto` (consolidaría todo el municipio, no solo lo suyo).

## 3. Archivos
### NUEVOS
- `cambios_replicacion/EDAN_localidad_rol1_crear_editar_consolidar_v291.md`: este handoff.

### MODIFICADOS
- `api/edan/router.py`:
  - Línea 19: `ROLES_LOCALES = (6, 7)` → `(1, 6, 7)`.
  - Línea 20: `ROLES_EDAN_CREA = (6,)` → `(1, 6)`.
- `api/edan/router_v2.py` línea 52: `ROLES_LOCALES = (6, 7)` → `(1, 6, 7)`.
- `api/edan/router_v2_localidades.py` línea 23: `ROLES_LOCALES = (6, 7)` → `(1, 6, 7)`.
- `api/edan/router_v2_edan.py` línea 26: `ROLES_LOCALES = (6, 7)` → `(1, 6, 7)`.
- `api/edan/service.py` línea 3429: `ROLES_PROPIOS = (6, 7)` → `(1, 6, 7)`.
- `api/edan/service_v2_nuevas.py` línea 392: `ROLES_LOCALES = (6, 7)` → `(1, 6, 7)`.
- `api/edan/service.py` función `consolidar()` (línea ~2997): tras obtener `ids` y `params`, consulta el rol del `id_usuario`; si es rol 1, verifica que todas las `localidad_ids` tengan `id_usuario = id_usuario`; si falta alguna → `HTTPException 403` ("Solo puede consolidar localidades propias").

### FUERA DEL REPO
- `/etc/systemd/system/sinagersat-api.service`: sin cambio de contenido. Se reinició tras deploy (`systemctl restart sinagersat-api`; estado `active`, 3 workers, puerto 8000).

## 4. Migraciones
- **Sin migración nueva.** No hay archivo en `database/migrations/` ni espejo en `despliegue/migraciones/`.
- No se alteran objetos de BD.

## 5. BD — objetos creados/alterados
- No se crean ni alteran tablas, columnas, vistas, índices ni constraints.

## 6. APIs y esquemas
### Endpoints tocados (rol 1 ahora autorizado donde antes recibía 403)
| Método | Ruta | Auth | Cambio |
|---|---|---|---|
| POST | `/api/v{1,2}/edan/localidades` (crear localidad) | JWT `module_permiso("EDAN")` + `ROLES_LOCALES` | Rol 1 ahora permitido (antes 403) |
| PUT/DELETE | `/api/v{1,2}/edan/localidades/{id}` | JWT + `ROLES_LOCALES` | Rol 1 permitido para localidades propias (propiedad verificada en servicio) |
| POST | `/api/v{1,2}/edan/consolidar` | JWT + `ROLES_EDAN_CREA` | Rol 1 permitido; validación de propiedad en `consolidar()` |
| PUT | `/api/v{1,2}/edan/localidades/{id}/estado` | JWT | Rol 1 puede aprobar localidades propias |

### Contratos que NO cambian
- Rol 6 y 7: sin modificaciones en su alcance.
- `consolidar_auto()`: solo rol 6 (sin cambios).
- `deshacer_consolidacion()`: solo el creador (ya verificado, sin cambios).
- `ROLES_ASIGNA_ALCALDE = (6, 7)` y `ROLES_EDAN_CREA = (1, 2, 3, 4, 5, 9)` en `router_v2_edan.py`: sin cambios.

## 7. Config/entorno
- No hay variables de `.env` nuevas ni cambios en `requirements.txt`.

## 8. Servicios/procesos
- Unidad: `sinagersat-api.service` (`User=prosuco`, 3 workers, puerto 8000, `EnvironmentFile=.env`).
- Comando tras deploy: `sudo systemctl restart sinagersat-api`; `systemctl is-active sinagersat-api` → `active`.

## 9. Replicación en el gemelo
0. Respaldo antes de tocar nada: `bash despliegue/scripts/generar_dump.sh` y verificar que quedó en `despliegue/dump/` (no hay cambio de BD, pero es línea base).
1. `git pull release/terminado` (o aplicar los archivos listados en §3).
2. No hay migraciones que aplicar.
3. No hay `pip install` nuevo.
4. Reiniciar API: `sudo systemctl restart sinagersat-api`; verificar `active`.
5. No hay precargas de modelos/datos.

## 10. Verificación
### curl (origen, usar `$TOKEN` válido de rol 1)
- Rol 1 crea localidad:
  `curl -s -o /dev/null -w "%{http_code}" -H "Authorization: Bearer $TOKEN" -X POST http://127.0.0.1:8000/api/v2/edan/localidades/...` → `201` (antes `403`).
- Rol 1 intenta consolidar localidad ajena (`id_usuario` diferente):
  `POST /api/v2/edan/consolidar` con `localidad_ids` ajenas → `403` ("Solo puede consolidar localidades propias").
- Rol 1 consolida solo sus propias localidades del mismo municipio → `200`.
- Rol 6: sin cambios (consolida cualquier localidad aprobada del municipio/evento).
- Otros roles (2, 3, 4, 5, 8, 9): siguen recibiendo `403` en endpoints de localidad.

### Regresión
- Rol 1 sin localidad propia no puede consolidar nada ajeno.
- Rol 6 y 7 siguen funcionando exactamente igual que antes del cambio.

## 11. Notas
- No hay dump nuevo por falta de cambio de BD; el dump actual `db_sinagersat_20261212_131144.sql` sigue vigente como línea base.
- Pendiente explícito: commit final del working tree (paquetes AS, AT, AU, AV y AW) según indique el usuario.
- Si en el futuro se quiere quitar el acceso de rol 1 a localidades, revertir las 7 definiciones `ROLES_LOCALES` a `(6, 7)` y `ROLES_EDAN_CREA` a `(6,)`, y eliminar la verificación de propiedad en `consolidar()`.