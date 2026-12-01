# OND — EDANs completos (detallado) para drill-down

## 1. Contexto
- Módulo: `api/ond` (router `api/ond/router.py`, service `api/ond/service.py`).
- Reutiliza: `api/edan/service_v2_edan_nuevas.py::listar_edans_nuevo`.
- Base HEAD: working tree (sin commit).

## 2. Objetivo y decisiones
- OND necesitaba consumir la API detallada de EDAN (cabecera + localidades
  completas) dentro de sus reportes/drill-down, sin duplicar SQL.
- Se agregan endpoints públicos (sin token, igual que el resto de OND):
  - `GET /api/v2/ond/edanes` con `modo=detallado|compacto` (default detallado).
  - `GET /api/v2/ond/edanes/detallado` (alias, modo detallado fijo).
- Filtros OND: `id_tipo_evento`, `desde/hasta`, `id_departamento`, `id_municipio`,
  `procedencia`, `incluir_historico`, `skip/limit/todos`.
- Si `incluir_historico=false` (default), se fuerza `id_estado=3` (EDANs aprobados),
  igual que el resto de OND.
- Alcance nacional (usuario sintético rol 1), sin scope geográfico forzado.

## 3. Archivos
- MODIFICADOS:
  - `api/ond/router.py` → nuevos endpoints `/edanes` y `/edanes/detallado`.
- FUERA DEL REPO: ninguno.

## 4. Migraciones
- No aplica.

## 5. BD
- No aplica.

## 6. APIs
- `GET /api/v2/ond/edanes`
  - Auth: ninguna (público).
  - Params: `id_tipo_evento`, `desde`, `hasta`, `id_departamento`, `id_municipio`,
    `procedencia`, `incluir_historico` (bool, default false), `skip` (ge=0),
    `limit` (ge=1, le=500, default 50), `todos` (bool), `modo`
    (Literal detallado|compacto, default detallado).
  - Respuesta: `SuccessResponse(message="EDANs OND listados", data=[EDAN...], total=int)`.
- `GET /api/v2/ond/edanes/detallado` (alias, modo detallado fijo, sin param `modo`).
- Contratos OND existentes no cambian.

## 7. Config/entorno
- No aplica.

## 8. Servicios/procesos
- `sinagersat-api.service` reiniciado; estado `active`, 3 workers.

## 9. Replicación en el gemelo
1. `git pull` (estos cambios).
2. `sudo systemctl restart sinagersat-api.service`.
3. Verificar `GET /api/v2/ond/edanes?limit=2` → 200 público, total esperado 68.

## 10. Verificación
- Sin token: `/api/v2/ond/edanes?limit=2` → 200, total=68, items=2.
- Alias `/api/v2/ond/edanes/detallado?limit=2` → 200, total=68.
- `py_compile api/ond/router.py` OK.

## 11. Notas
- Reutiliza el listado EDAN (modo compacto agrega `sumatorias` por EDAN).
- El filtrado por estado aprobado se aplica solo si `incluir_historico=false`.
- Resultados reales observados en origen: 2026-11-30, total EDANs OND 68, 3 workers.
