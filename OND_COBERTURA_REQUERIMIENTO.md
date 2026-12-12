# Cobertura del requerimiento "Requerimiento_Reportes_ FORTALECIMIENTO SINAGER"

## Se puede cubrir con el sistema actual (APIs OND)
- Indicadores nacionales de afectación por evento/periodo/geo (incluye datos migrados de Excel).
- Desagregado por departamento y por municipio (código INE, evento, fecha).
- Declaratorias por cruce con repositorio (nivel/tipo aproximados).
- Atenciones: resumen por dirección/modalidad, registro de entregas, solicitudes pendientes, trazabilidad registradas vs atendidas.
- Situación nacional consolidada (afectación por evento, declaratorias, atenciones).
- Proyección de riesgo por recurrencia histórica (SENAMHI pendiente).
- Auditoría de registros inconsistentes (import log + reglas).
- Historial de cortes publicados (tabla ond.corte_publicado).

## No se puede cubrir / gaps
- UMEE efectivos: no existe tabla/dato.
- Focos de calor: externo (GEOSINAGER), no en BD.
- SENAMHI trimestral: integración pendiente (convenio).
- Comunidades: sin FK directa a shared.comunidades (aproximación por localidades).
- Declaratorias: campos estructurados (número ley, nivel, tipo, eventos, multievento) se derivan de repositorio; aproximado.
- PDF/Excel/publicación en sitio web: se delega al frontend (API entrega JSON).
- Control "cifras no disminuyen": requiere frontend + historial de cortes (tabla disponible).

## Datos migrados de Excel
- Incluidos automáticamente en los reportes (procedencia excel_legacy).
- Filtro `procedencia` opcional para distinguir.
- Registros inconsistentes no suman cantidades, pero cuentan municipio/declaratoria hasta corrección.

## Datos migrados de Excel (BDLimpia) vs nueva estructura

### Lo que SÍ cubren los Excel importados (legacy)
- Afectación a nivel municipio: familias afectadas/damnificadas, viviendas afectadas/destruidas, hectáreas afectadas/perdidas, ganado afectado/perdido, fallecidos, desaparecidos, evacuados.
- Geo por código INE (99.8%) y tipo de evento (99.96%).
- Fechas de evento (93% válidas; el resto NULL).

### Lo que NO cubren los Excel (información poco representativa / ausente)
- Declaratorias: columnas AI–AN casi vacías; no hay nivel/tipo/número ley/eventos estructurados.
- Comunidades: columna "N COMUNIDADES" se descarta (sin destino en BD); no hay FK a `shared.comunidades`.
- Fuente (AC) y Form. EDAN (AD): se descartan (100+ valores libres, sin columna destino).
- Atenciones, entregas, solicitudes, trazabilidad: no existen en Excel (solo en RIDA).
- UMEE efectivos, focos de calor, SENAMHI: no existen en Excel ni en BD.
- Auditoría de inconsistentes: solo se genera desde `edan_importacion_log` + reglas sobre datos legacy.

### Lo que solo será posible desde la nueva estructura de datos
- Atenciones por dirección y registro de entregas (RIDA).
- Solicitudes pendientes y trazabilidad de cobertura (RIDA).
- Declaratorias estructuradas (repositorio + captura).
- Situación nacional consolidada con atenciones.
- Proyección de riesgo (recurrencia + SENAMHI cuando se integre).
- Historial de cortes publicados y control "cifras no disminuyen".
- Auditoría de inconsistencias sobre datos nuevos (no solo legacy).

## Regla legal (actualizada v2.88.0)
- Por defecto, **todas** las APIs OND que derivan de EDAN, RIDA o repositorio devuelven solo datos de EDAN aprobados por el motor: `edan.edan.id_estado IN (3, 5)` (3 = Aprobado, 5 = Aprobado ajuste), incluyendo los registros migrados de Excel (ya aprobados por migración).
- Parámetro `incluir_historico=true` permite incluir huérfanas, pendientes, observadas, rechazadas, sin EDAN y legacy para análisis histórico.
- Aplica a afectación, situación nacional, atenciones, trazabilidad, proyección, auditoría, RIDA (apoyos, evidencias, offline, rehabilitación, operación, maquinaria), EDANs y declaratorias.
- Excepción técnica: `GET /ond/rida/stock` y `GET /ond/cortes` aceptan `incluir_historico` por uniformidad del frontend, pero **no tienen vínculo EDAN**, por lo que el parámetro no altera sus resultados.
- Declaratorias: por defecto solo las vinculadas a un EDAN 3/5 (`repositorio.documentos.id_edan`, directo o heredado de `id_evento_rida`); el catálogo `repositorio.tipo_documento` incluye `declaratoria_emergencia` y la vista `ond.v_declaratorias` expone `origen`, `codigo_edan`, `id_estado` y `estado_edan`.
