# EDAN — API de carga de histórico Excel + num_localidades informativo

## Objetivo
Exponer una API para cargar el histórico legacy `BaseDatosEdanFuente.xlsx` (hoja `BD GENERAL`) sin importar manualmente, reutilizando `service_importar.py`, y ajustar `num_localidades` del GET detallado para reflejar las comunidades declaradas en `LUGAR`.

## Decisiones
- 1 fila Excel = 1 EDAN padre + 1 localidad hija.
- `LUGAR` se guarda completo (sin split).
- `num_localidades` en `GET /api/v2/edan/{id}?modo=detallado` se sobrescribe para `procedencia='excel_legacy'` contando comas de `LUGAR` (+1). Solo informativo; `localidades[]` sigue con 1 elemento.
- Homologación de eventos se toma de `EDAN 2002-2025Limpia.xlsx` (hoja `homologacion`) embebida en código para soportar archivos sin esa hoja.
- Hoja soportada: `BD GENERAL` (fallback `BDedan`).

## Archivos modificados
- `api/edan/service_importar.py`: fallback de homologación + selección de hoja `BD GENERAL`/`BDedan`.
- `api/edan/router_v2_edan.py`: endpoint `POST /api/v2/edan/importar-excel`.
- `api/edan/service_v2_edan_nuevas.py`: sobrescritura de `num_localidades` en GET detallado y listado para `excel_legacy`.

## Endpoint
- `POST /api/v2/edan/importar-excel`
- Auth: JWT.
- Body: multipart `archivo` (.xlsx), query `modo=simular|importar`.
- Respuesta: resumen de `importar_excel()` (`procesadas`, `insertadas`, `omitidas`, `errores`, `por_motivo`, `secciones_insertadas`, `id_importacion`, `omitidas_detalle`).

## Base de datos
- Sin migración nueva (reutiliza columnas `procedencia`, `origen_id`, `id_importacion` existentes).
- Tablas afectadas en carga: `edan.edan`, `edan.edan_localidades` y secciones de daños.

## Ajustes posteriores (compatibilidad)
- Estado de EDAN importado: `3` (Aprobado), porque `estado_edan` no tiene id `5`.
- Geografía: fallback por nombres normalizados (`DEPARTAMENTO+PROVINCIA+MUNICIPIO`) y, si es único, solo por `MUNICIPIO`.
- Evento sin match: se importa con `id_tipo_evento=NULL` (no se descarta la fila).
- Respuesta incluye `omitidas_detalle` (origen_id + motivo).
- Hoja soportada: `BD GENERAL` (fallback `BDedan`).
- Homologación embebida para archivos sin hoja `homologacion`.
- Aprobaciones históricas: las 4 aprobaciones se marcan `aprobado` con usuario `NULL`.

## Verificación
- `python -m compileall api/edan` OK.
- Probar con `modo=simular` antes de `modo=importar`.
- `GET /api/v2/edan/{id}?modo=detallado` de registro importado debe mostrar `procedencia='excel_legacy'` y `num_localidades` = comas de `LUGAR` + 1.
