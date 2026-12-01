# OND — Reportes sobre RIDA (v2, working tree)

## 1. Objetivo
Agregar reportes de OND sobre RIDA siguiendo el formato existente de OND: filtros comunes, `incluir_historico`, paginación `limit/skip/todos` y `SuccessResponse`. Solo lectura, sin mutaciones.

## 2. Archivos
### MODIFICADOS
- `api/ond/router.py`
- `api/ond/service.py`
- `cambios_replicacion/INSTRUCCIONES.md`
- `doc_rida.md`

### NUEVOS
- `cambios_replicacion/OND_rida_reportes_v275.md`

## 3. APIs agregadas
Base: `/api/v2/ond/rida/*`

- `GET /rida/kpi`: KPI consolidado (eventos, solicitudes, municipios, departamentos, familias registradas/atendidas, entregas, peso/valor, stock, por etapa/modalidad).
- `GET /rida/solicitudes`: reporte paginado de solicitudes RIDA con motor, etapa, estado global, geo, fechas, documentos.
- `GET /rida/procesos`: resumen por motor/etapa/estado global.
- `GET /rida/stock`: stock por almacén/artículo/lote.
- `GET /rida/cobertura`: familias registradas vs atendidas por municipio/departamento.
- `GET /rida/trazabilidad`: trazabilidad de familias registradas vs atendidas por municipio/departamento/evento.
- `GET /rida/beneficiarios`: familias beneficiarias con personas, jefe, geo, motores, etapas y apoyos.
- `GET /rida/apoyos`: cantidad de apoyos por `familia`, `persona`, `comunidad`, `municipio` o `departamento`.

Filtros comunes:
- `desde`, `hasta` (fecha del evento; en apoyos, fecha de entrega)
- `id_departamento`, `id_municipio`
- `id_tipo_evento`
- `id_modalidad`
- `motor`
- `etapa`
- `incluir_historico`
- `limit`, `skip`, `todos`
- `agrupar_por` (solo apoyos)

## 4. Cuándo usar
- KPI general y paneles: `/ond/rida/kpi`.
- Listado operativo de solicitudes: `/ond/rida/solicitudes`.
- Estado de procesos: `/ond/rida/procesos`.
- Inventario: `/ond/rida/stock`.
- Cobertura territorial: `/ond/rida/cobertura` y `/ond/rida/trazabilidad`.
- Seguimiento de beneficiarios: `/ond/rida/beneficiarios`.
- Frecuencia de apoyo por familia/persona/comunidad/municipio/departamento: `/ond/rida/apoyos`.

## 5. Verificación
- `py_compile` OK.
- TestClient: todos los endpoints `/ond/rida/*` devolvieron 200.
- API reiniciada.

## 6. Notas
- Solo lectura.
- No se modificó empadronamiento ni registro de necesidades.
- Los reportes de apoyos filtran por fecha de entrega; los demás por fecha del evento.
