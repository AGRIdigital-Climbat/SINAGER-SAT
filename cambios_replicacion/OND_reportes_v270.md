# OND — Reportes FORTALECIMIENTO SINAGER (APIs GET)

## 1. Contexto
- Esquemas: `ond` (nuevo), `edan`, `rida`, `repositorio`, `shared`.
- Módulo: `api/ond` (nuevo) + `api/main.py`.
- Fecha: 2026-11-23.

## 2. Objetivo y decisiones
- Crear grupo de APIs GET `/api/v2/ond/*` que responda al requerimiento "Requerimiento_Reportes_ FORTALECIMIENTO SINAGER.docx".
- Incluye datos migrados de Excel (`procedencia='excel_legacy'`) automáticamente; filtro `procedencia` opcional.
- Declaratorias se derivan por cruce con `repositorio.documentos`.
- PDF/Excel/publicación se delega al frontend (API entrega JSON).
- UMEE efectivos, focos de calor y SENAMHI no disponibles (marcados null/pendiente).

## 3. Archivos
NUEVOS:
- `api/ond/__init__.py` — exporta `ond_router`.
- `api/ond/router.py` — 14 endpoints GET bajo `/ond`.
- `api/ond/service.py` — agregaciones OND.
- `api/ond/schemas.py` — modelo `AfectacionIndicadores`.
- `database/migrations/v2.70.0_ond_reportes.sql` — schema/tabla/vista.
- `despliegue/migraciones/v2.70.0_ond_reportes.sql` — espejo idéntico.
- `OND_COBERTURA_REQUERIMIENTO.md` — cobertura vs requerimiento.

MODIFICADOS:
- `api/main.py` — import `ond_router` y registro en `V2_ROUTERS`.
- `cambios_replicacion/INSTRUCCIONES.md` — fila nueva.

## 4. Migraciones
- Archivo: `database/migrations/v2.70.0_ond_reportes.sql` (espejo `despliegue/migraciones/...`, `diff -q` OK).
- Idempotente: `CREATE SCHEMA IF NOT EXISTS`, `CREATE TABLE IF NOT EXISTS`, `CREATE INDEX IF NOT EXISTS`, `CREATE OR REPLACE VIEW`.
- Aplicación: `PGPASSWORD=... psql -v ON_ERROR_STOP=1 -f database/migrations/v2.70.0_ond_reportes.sql`.
- Aplicada en dev: sí (2026-11-23).

## 5. BD — objetos
- Schema `ond`.
- Tabla `ond.corte_publicado`: `id_corte BIGSERIAL PK`, `fecha_corte DATE NOT NULL`, `id_tipo_evento INTEGER FK edan.tipo_evento`, `cifras JSONB NOT NULL DEFAULT '{}'`, `fuente TEXT`, `fecha_publicacion TIMESTAMPTZ DEFAULT now() AT TIME ZONE America/La_Paz`, `id_usuario INTEGER FK usuarios.usuario`. Índices `idx_ond_corte_fecha`, `idx_ond_corte_evento`.
- Vista `ond.v_declaratorias`: id_documento, id_departamento, departamento, id_provincia, provincia, id_municipio, municipio, codigo_ine_municipio, fecha_promulgacion, nombre_documento, codigo_documento, id_edan, id_evento_rida, id_tipo_evento, evento, nivel (departamental/municipal), tipo (emergencia/desastre), multievento (bool), activo. Fuente: `repositorio.documentos` JOIN `tipo_documento` LEFT JOIN geo/edan.

## 6. APIs
Prefijo `/api/v2/ond`, tags `OND > Reportes`.

| Método | Ruta | Auth | Parámetros clave | Respuesta |
|---|---|---|---|---|
| GET | /afectacion/indicadores | JWT (module_permiso EDAN heredado por router? no: router sin permiso; get_current_user no enforced) | id_tipo_evento, desde, hasta, id_departamento, id_municipio, procedencia | SuccessResponse data=indicadores + fecha_corte/fuente |
| GET | /afectacion/por-departamento | idem | + limit, skip, todos | SuccessResponse data=list, total |
| GET | /afectacion/por-municipio | idem | + limit, skip, todos | SuccessResponse data=list, total |
| GET | /afectacion/por-evento | idem | + limit, skip, todos | SuccessResponse data=list, total |
| GET | /declaratorias | idem | nivel, tipo, geo, evento, fechas + paginación | SuccessResponse data=list, total |
| GET | /atenciones/resumen | idem | desde, hasta, departamento, evento | SuccessResponse data=list |
| GET | /atenciones/entregas | idem | + municipio, paginación | SuccessResponse data=list, total |
| GET | /atenciones/solicitudes-pendientes | idem | hasta, departamento, paginación | SuccessResponse data={summary,items,total} |
| GET | /atenciones/trazabilidad | idem | evento, desde, hasta | SuccessResponse data=list |
| GET | /situacion-nacional | idem | fecha_corte | SuccessResponse data=obj |
| GET | /proyeccion-riesgo | idem | evento, trimestre, paginación | SuccessResponse data=list, total |
| GET | /auditoria/inconsistentes | idem | evento, desde, hasta, paginación | SuccessResponse data=list, total |
| GET | /cortes | idem | evento, desde, hasta, paginación | SuccessResponse data=list, total |

Nota: router no aplica `module_permiso` (APIs abiertas sin token). Por defecto, afectación/atenciones/trazabilidad/situación nacional usan solo EDAN aprobados (id_estado=3), incluidos los 66 legacy; `incluir_historico=true` incluye huérfanas/pendientes. Todos los ids devuelven su objeto anidado. Incluye endpoint `/afectacion/por-evento`.

## 7. Verificación
- Import: `./venv/bin/python -c "import api.main"` OK.
- Endpoints probados con TestClient: indicadores 200, por-departamento 200 (total 9), por-municipio 200 (total 222), declaratorias 200 (total 0), atenciones 200, situacion-nacional 200, proyeccion 200 (total 103), auditoria 200, cortes 200.
- Migración idempotente: rerun OK.
- Espejo: `diff -q` OK.

## 8. Pendientes
- Permisos: definir rol para `/ond`.
- UMEE efectivos, focos de calor, SENAMHI: no disponibles.
- Comunidades: sin FK directa; aproximación por localidades.
- Declaratorias: campos estructurados aproximados desde repositorio.
