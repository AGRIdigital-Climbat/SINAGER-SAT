# EDAN — Listado completo de EDANs con modo detallado/compacto y filtros (v2)

## 1. Contexto
- Esquema: `edan` (tablas `edan.edan`, `edan.edan_localidades`, secciones).
- Módulo: `api/edan` — router `api/edan/router_v2_nuevas.py` (prefijo `/api/v2/edan`),
  service `api/edan/service_v2_edan_nuevas.py`.
- Base HEAD: `6835835` (rama con working tree sin commit al redactar).
- Fecha: 2026-11-30.

## 2. Objetivo y decisiones
- El `GET /api/v2/edan/{ref}?modo=detallado` devolvía un solo EDAN completo. Se
  necesitaba la misma capacidad para el **conjunto** filtrado (cantidad, paginación,
  todos, filtros geográficos/evento/imp/sección y rangos de fecha), siguiendo la
  skill `api-get-listados`.
- Se añade el parámetro `modo: detallado|compacto` al listado existente
  `GET /api/v2/edan/` (default `detallado`) y un alias dedicado
  `GET /api/v2/edan/detallado` que apunta al mismo handler (default detallado).
- No se cambia la forma del envelope (`SuccessResponse` con `data` + `total`).
- Sin migración de BD: solo código.

## 3. Archivos
- MODIFICADOS:
  - `api/edan/router_v2_nuevas.py` → nuevo decorator `@router.get("/detallado")`
    sobre `listar_edans`; nuevo parámetro `modo` en la firma; se pasa `modo=modo`
    a `svc_edan.listar_edans_nuevo`.
  - `api/edan/service_v2_edan_nuevas.py` → `listar_edans_nuevo` acepta
    `modo: str = "detallado"`; `_localidades_docs(..., comprimido=(modo == "compacto"))`.
- FUERA DEL REPO: ninguno (solo reinicio del servicio systemd).

## 4. Migraciones
- No aplica (sin cambio de esquema).

## 5. BD
- No aplica.

## 6. APIs y esquemas
- `GET /api/v2/edan/` (y alias `GET /api/v2/edan/detallado`)
  - Auth: JWT `get_current_user` + `module_permiso("EDAN")` (prefijo del router).
  - Parámetros (todos opcionales salvo auth): `q`, `id_departamento`, `id_provincia`,
    `id_municipio`, `id_tipo_evento`, `id_estado`, `estado`, `id_usuario_ugr`,
    `fecha_evento_desde/hasta`, `fecha_creacion_desde/hasta`, `fecha_llenado_desde/hasta`,
    `fecha_modificacion_desde/hasta`, `id_usuario_alcalde`, `id_importacion`,
    `pendiente_eliminacion`, `pendiente_actualizacion`, `con_foto`, `sin_foto`,
    `imp_poblacion`, `imp_salud`, `imp_infraestructura`, `imp_servicios`,
    `imp_educacion`, `imp_vivienda`, `imp_agropecuario`, `imp_proteccion`,
    `imp_necesidades`, `tiene_agricultura`, `tiene_pecuario`,
    `skip` (ge=0), `limit` (ge=1, le=500, default 50), `todos` (bool, default False),
    `modo` (Literal["detallado","compacto"], default "detallado").
  - Respuesta: `SuccessResponse(message="EDANs listados correctamente", data=[EDAN...], total=int)`.
    Cada EDAN incluye cabecera resuelta (§20.16) + `localidades[]` como documentos
    completos (14 secciones) en modo detallado, o solo secciones activas + `sumatorias`
    en modo compacto.
  - Orden: `id_edan DESC` (más recientes primero).
  - Scope por rol: 5/9 → departamento, 8 → municipio, 6/7 → propios/municipio,
    1-4 → nacional.
- Contratos que NO cambian: `GET /api/v2/edan/{ref}` individual, respuesta de
  `SuccessResponse`, filtros existentes.

## 7. Config/entorno
- No aplica.

## 8. Servicios/procesos
- Unidad afectada: `sinagersat-api.service` (uvicorn, 3 workers, puerto 8000,
  User=prosuco). Reiniciada tras el cambio; estado `active`.

## 9. Replicación en el gemelo
1. `git pull` (rama con estos cambios).
2. Reiniciar API: `sudo systemctl restart sinagersat-api.service` y verificar
   `systemctl is-active sinagersat-api.service` = `active`.
3. No hay migraciones.

## 10. Verificación
- SQL: `SELECT COUNT(*) FROM edan.edan;` (línea base 73 en origen).
- curl (con JWT):
  - `GET /api/v2/edan/detallado?limit=2` → 200, `total=73`, `items=2`.
  - `GET /api/v2/edan/detallado?limit=2&id_departamento=5` → 200, `total=37`.
  - `GET /api/v2/edan/?limit=2&modo=compacto` → 200.
  - Sin token → 401.

## 11. Notas
- Cambio solo de código, sin migración. Trabajo en working tree (sin commit) al
  redactar.
- El alias `/detallado` se registra antes del catch-all `GET /{ref}` para no ser
  capturado como ref.
- Resultados reales observados en origen: 2026-11-30, total EDANs 73, 3 workers activos.
