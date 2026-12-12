# USUARIOS_rol_admin_igualdad_superadmin_v290.md

## 1. Contexto
- Esquema/módulo: `usuarios` (control de acceso y permisos). Afecta toda la API.
- Rama: `release/terminado`. Estado: working tree (sin commit final; checkpoint previo `27c6ad2`). Fecha: 2026-12-12.
- No hay migración de BD. Es un cambio de lógica de control de acceso en código Python.

## 2. Objetivo y decisiones
- Objetivo: que el rol 2 (`admin`) tenga los mismos accesos que el rol 1 (`superadmin`) en toda la API, salvo una excepción de seguridad: **solo rol 1 puede crear o promover a rol 1** (crear administradores).
- Decisiones acordadas con el usuario:
  - **Opción A (código, no datos)**: cambiar los `if id_rol == 1` por `if id_rol in (1, 2)` en los 4 puntos de bypass de permisos. Otorgar filas en `usuarios.permiso` a rol 2 **no alcanzaría** porque los bypasses retornan antes de consultar la tabla de permisos.
  - Excepción de seguridad: `crear_usuario`, `importar_usuarios` y `administrar_cuenta` rechazan `id_rol == 1` si el usuario autenticado no es rol 1.
  - Almacenes: `_es_admin` ya incluía `(1, 2)`; `_puede_escribir_almacenes` mantiene rol 1 como solo lectura y rol 2 con escritura (regla de negocio existente, sin cambios).
  - Rechazado: Otorgar permisos en BD a rol 2 (insuficiente por los bypasses de código).
  - Rechazado: Hacer a rol 2 también superadmin en almacenes (se conserva regla de solo lectura para rol 1 en almacenes).

## 3. Archivos
### NUEVOS
- `cambios_replicacion/USUARIOS_rol_admin_igualdad_superadmin_v290.md`: este handoff.

### MODIFICADOS
- `api/auth/permisos.py`:
  - `module_permiso`: línea 15, `if usuario["id_rol"] == 1:` → `if usuario["id_rol"] in (1, 2):` (rol 2 salta validación de `usuarios.permiso`).
  - `permiso_required`: línea 42, `if usuario["id_rol"] == 1:` → `if usuario["id_rol"] in (1, 2):` (mismo bypass para CREATE/UPDATE/DELETE).
- `api/auth/service.py`:
  - `_get_permisos_response`: línea 42, `if id_rol == 1:` → `if id_rol in (1, 2):` (rol 2 devuelve `"full_access"`).
- `api/usuarios/router.py`:
  - `_tiene_permiso_sistema`: línea 13, `if id_rol == 1:` → `if id_rol in (1, 2):` (rol 2 puede leer/gestionar usuarios ajenos).
  - `crear_usuario`: si `data.id_rol == 1` y `_ua["id_rol"] != 1` → `403` ("Solo superadmin puede crear usuarios con rol administrador").
  - `administrar_cuenta`: si `data.id_rol == 1` y `_ua["id_rol"] != 1` → `403` ("Solo superadmin puede asignar el rol administrador").
- `api/usuarios/service.py`:
  - `importar_usuarios_excel`: nuevo parámetro `usuario_actual: dict | None = None`. Tras resolver `id_rol`, si `id_rol == 1` y `usuario_actual["id_rol"] != 1` → error de fila ("Solo superadmin puede importar usuarios con rol 1").
- `api/usuarios/router.py`:
  - `importar_usuarios`: pasa `_ua` a `service.importar_usuarios_excel(db, contents, file.filename, _ua)`.

### FUERA DEL REPO
- `/etc/systemd/system/sinagersat-api.service`: sin cambio de contenido. Se reinició tras deploy (`systemctl restart sinagersat-api`; estado `active`, 3 workers, puerto 8000).

## 4. Migraciones
- **Sin migración nueva.** No hay archivo en `database/migrations/` ni espejo en `despliegue/migraciones/`.
- No se alteran objetos de BD: `usuarios.rol`, `usuarios.permiso`, `usuarios.usuario` permanecen sin cambios.

## 5. BD — objetos creados/alterados
- No se crean ni alteran tablas, columnas, vistas, índices ni constraints.

## 6. APIs y esquemas
### Endpoints tocados
| Método | Ruta | Auth | Cambio |
|---|---|---|---|
| Todas las rutas protegidas por `module_permiso` | `module_perp(modulo)` | JWT `get_current_user` + `module_permiso` | Rol 2 salta validación de `usuarios.permiso` como rol 1 |
| Todas las rutas protegidas por `permiso_required` | `permiso_required(modulo, accion)` | JWT `get_current_user` + `permiso_required` | Rol 2 salta validación de permisos |
| `GET/POST/PUT/DELETE /api/v{1,2}/usuarios/*` (sistema) | `module_permiso("SISTEMA")` / `permiso_required("SISTEMA", accion)` | JWT | `_tiene_permiso_sistema` retorna True para rol 2 |
| POST | `/api/v{1,2}/usuarios/` | JWT `SISTEMA:CREATE` | Rechaza `id_rol == 1` si usuario autenticado no es rol 1 (403) |
| POST | `/api/v{1,2}/usuarios/importar` | JWT `SISTEMA:CREATE` | Rechaza filas con `id_rol == 1` si usuario autenticado no es rol 1 (error de fila) |
| PUT | `/api/v{1,2}/usuarios/{id}/cuenta` | JWT `SISTEMA:UPDATE` | Rechaza `id_rol == 1` si usuario autenticado no es rol 1 (403) |
| GET | `/api/v{1,2}/usuarios/permisos/rol/{id_rol}` | JWT `SISTEMA` | Rol 2 devuelve `"full_access"` |

### Envelope de respuesta (ejemplo)
- Rol 2 consultando sus permisos: `"permisos": "full_access"` (igual que rol 1).
- Rol 2 intentando crear admin: `403` con `detail: "Solo superadmin puede crear usuarios con rol administrador (id_rol=1)"`.
- Rol 2 intentando promover a admin vía cuenta: `403` con `detail: "Solo superadmin puede asignar el rol administrador (id_rol=1)"`.

### Códigos de error
- `403`: rol 2 intenta crear/asignar `id_rol=1` (solo superadmin puede).
- `403`: sin permiso de módulo (rol 2 ahora bypassa, solo aplica si se quita el bypass en el futuro).
- `401`: token ausente/inválido.

### Contratos que NO cambian
- `usuarios.rol` (id 1 = superadmin, id 2 = admin) sin cambios.
- `usuarios.permiso` sin cambios (rol 2 puede seguir teniendo filas explícitas, pero ahora tiene bypass independiente).
- `api/almacenes/service.py:_puede_escribir_almacenes` sin cambios (rol 1 solo lectura, rol 2 escritura).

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
### curl (origen, usar `$TOKEN` válido de rol 2)
- Rol 2 accede a módulo sin filas en `usuarios.permiso`:
  `curl -s -o /dev/null -w "%{http_code}" -H "Authorization: Bearer $TOKEN" http://127.0.0.1:8000/api/v2/repositorio/tipos` → `200` (antes podía ser `403` si no tenía permiso).
- Rol 2 crea usuario con `id_rol=2`:
  `curl -s -o /dev/null -w "%{http_code}" -H "Authorization: Bearer $TOKEN" -H "Content-Type: application/json" -d '{"usuario":"test2","contrasena":"celular","nombre":"Test","id_rol":2,...}' http://127.0.0.1:8000/api/v2/usuarios/` → `201`.
- Rol 2 intenta crear admin (`id_rol=1`): → `403`.
- Rol 2 consulta sus permisos:
  `curl -s -H "Authorization: Bearer $TOKEN" http://127.0.0.1:8000/api/v2/usuarios/permisos/rol/2` → `"permisos": "full_access"`.
- Rol 2 intenta promover a otro usuario a `id_rol=1` vía `/usuarios/{id}/cuenta`: → `403`.

### Regresión
- Rol 1 sigue con acceso total (sin cambios).
- Endpoints protegidos siguen exigiendo auth (`401` sin token).
- Rol 2 sin filas en `usuarios.permiso` ahora puede escribir en módulos donde antes recibía `403`.

## 11. Notas
- No hay dump nuevo por falta de cambio de BD; el dump actual `db_sinagersat_20261212_131144.sql` sigue vigente como línea base.
- Pendiente explícito: commit final del working tree (paquetes AS, AT, AU y AV) según indique el usuario.
- Si en el futuro se quiere quitar el bypass a rol 2, revertir los 4 `in (1, 2)` a `== 1` y eliminar las 3 validaciones de crear-admin.