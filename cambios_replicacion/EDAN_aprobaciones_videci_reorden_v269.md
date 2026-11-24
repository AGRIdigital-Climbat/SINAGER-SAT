# EDAN — reorden de aprobaciones y renombre `videcid` → `videci` (v2.69.0)

## 1. Contexto
- Esquema afectado: `edan` (tabla `edan.aprobaciones_edan`, función/trigger `edan.fn_crear_aprobaciones_edan` / `trg_edan_crear_aprobaciones`).
- Módulo API: `api/edan` (motor de aprobaciones del EDAN).
- Fecha: 2026-11-23. Rama/hash: cambios locales sin commitear (working tree).

## 2. Objetivo y decisiones
- Cadena EDAN nueva: `ugr → videci → alcalde → dgr` (antes `ugr → alcalde → dgr → videcid`).
- Renombrar el nivel `videcid` a `videci` en BD y API.
- `videci` queda asociado a superadmin/admin (roles 1 y 2) como aprobador informativo; la API no restringe por rol.
- Semántica de devolución sigue el orden de la lista: `videci → ugr`, `alcalde → videci`, `dgr → alcalde`; `ugr` no se puede devolver.
- Estado global del EDAN sin cambios: cualquier `observado` → 4 (Observado); las 4 aprobadas → 3 (Aprobado); resto → 1 (Pendiente).

## 3. Archivos
NUEVOS:
- `database/migrations/v2.69.0_edan_aprobaciones_videci.sql` — migración idempotente.
- `despliegue/migraciones/v2.69.0_edan_aprobaciones_videci.sql` — espejo textual idéntico.

MODIFICADOS:
- `api/edan/service.py` — `NIVELES_APROBACION`, `ROL_APROBADOR`, `_get_roles_aprobador`, `_build_nivel_aprobacion`, `_asegurar_aprobaciones`, `ORDER BY CASE` en `_get_niveles_aprobacion`.
- `api/edan/schemas.py` — `Literal` de `nivel`; `rol_aprobador` ahora `list[RolAprobadorResponse] | None`.
- `api/edan/router_v2_aprobaciones.py` — endpoint `/aprobacion/videci`, mensajes y docs.
- `api/edan/service_v2_resumen.py` — colores/labels/niveles con `videci`.
- `EDAN_ESQUEMA_BD.md` — cadena, CHECK, SQL de trigger y endpoint.

FUERA DEL REPO:
- Ninguno (no se tocaron units ni `.env`).

## 4. Migración
- Archivo: `database/migrations/v2.69.0_edan_aprobaciones_videci.sql` (espejo `despliegue/migraciones/...`, `diff -q` OK).
- Idempotente: `BEGIN..COMMIT`, `DROP CONSTRAINT IF EXISTS`, `ON CONFLICT DO NOTHING`, `CREATE OR REPLACE FUNCTION`, trigger recreado.
- Comando: `psql "$DATABASE_URL" -f database/migrations/v2.69.0_edan_aprobaciones_videci.sql`
- Orden: después de `v2.68.0_rida_uuid_offline_empadronamiento.sql` (sin dependencia fuerte; solo requiere tabla `edan.aprobaciones_edan` existente).

## 5. BD — objetos alterados
- `edan.aprobaciones_edan.nivel`: CHECK `nivel IN ('ugr','videci','alcalde','dgr')` (antes `videcid`).
- Filas renombradas: `videcid → videci` (15 filas observadas en origen).
- `edan.fn_crear_aprobaciones_edan()` y trigger `trg_edan_crear_aprobaciones` recreados con `VALUES ('ugr'),('videci'),('alcalde'),('dgr')`.
- Backfill de niveles faltantes con `ON CONFLICT DO NOTHING`.

## 6. APIs y esquemas
Endpoint modificado:
- `PUT /api/v2/edan/{id}/aprobacion/videci` (tag `EDAN`), auth JWT `get_current_user`, body `AprobacionEdan`, response `SuccessResponse[DataItemResponse[AprobacionesEdanResponse]]`.

Contrato:
- `nivel` del enum pasa a `ugr|videci|alcalde|dgr`.
- `rol_aprobador` ahora es lista de `RolAprobadorResponse` (antes objeto único).
- `estado_global` derivado sin cambios.

Códigos de error sin cambios: 400 (reglas de cadena), 404 (EDAN no encontrado), 422 (falta observación al devolver).

Contratos que NO cambian: GET `/api/v2/edan/{id}/aprobacion`, PUT `.../ugr|alcalde|dgr`, estados por nivel, envelope `SuccessResponse`.

## 7. Config/entorno
- Sin variables nuevas ni cambios en `.env`/requirements.

## 8. Servicios/procesos
- `sinagersat-api.service` (uvicorn `api.main:app`, 3 workers, puerto 8000) reiniciado tras el deploy; estado `active`.
- `motoria-embeddings.service` no afectado.
- Dump regenerado: `despliegue/dump/db_sinagersat_20261123_003011.sql`.

## 9. Replicación en el gemelo
1. Respaldo: `bash despliegue/scripts/generar_dump.sh`.
2. `git pull` de la rama con estos cambios.
3. Aplicar migración: `psql "$DATABASE_URL" -f database/migrations/v2.69.0_edan_aprobaciones_videci.sql`.
4. Reiniciar API: `sudo systemctl restart sinagersat-api.service`.

## 10. Verificación
SQL (origen):
- `SELECT nivel, count(*) FROM edan.aprobaciones_edan GROUP BY nivel;` → `ugr 15, videci 15, alcalde 15, dgr 15` (0 `videcid`).
- `SELECT count(*) FROM edan.aprobaciones_edan;` → 60.
- OpenAPI: `/api/v2/edan/{id}/aprobacion/videci` presente.

curl (pendiente de token en este host para caso autenticado):
- `GET /api/v2/edan/{id}/aprobacion` esperado 200 con niveles `ugr, videci, alcalde, dgr`.
- `PUT /api/v2/edan/{id}/aprobacion/videci` con `{"aprobado":true}` esperado 200.

## 11. Notas
- No hay suite de tests automatizados en el repo; verificación por compilación (`python3 -m compileall api/edan`) y curl/OpenAPI.
- `rol_aprobador` cambió de objeto a lista: consumidores del frontend que asumían objeto único deben adaptarse.
- Pendiente: si se desea compatibilidad temporal, agregar alias `/aprobacion/videcid` (no incluido por decisión del usuario: “ya no videcid”).