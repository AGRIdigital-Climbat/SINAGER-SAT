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

## Regla legal (actualizada)
- Por defecto, las APIs OND de afectación, situación nacional, atenciones y trazabilidad devuelven solo datos de EDAN aprobados por el motor (id_estado=3), incluyendo los 66 registros migrados de Excel (ya aprobados por migración).
- Parámetro `incluir_historico=true` permite incluir huérfanas y pendientes para análisis histórico.
- Auditoría, proyección y cortes mantienen histórico completo por diseño.
