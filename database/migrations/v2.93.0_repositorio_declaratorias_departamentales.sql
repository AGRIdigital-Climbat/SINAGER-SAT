-- v2.93.0 — Repositorio/OND: declaratorias municipales y departamentales
-- Idempotente. Los codigos de los tipos municipales existentes NO cambian
-- (solo nombre/descripcion), para no romper filtros ni contratos; se agregan
-- las 2 variantes departamentales y se ajusta ond.v_declaratorias para que
-- el nivel pueda derivarse tambien del tipo de documento.

BEGIN;

UPDATE repositorio.tipo_documento
SET nombre = 'Declaratoria de emergencia municipal',
    descripcion = 'Declaratoria de emergencia emitida por la autoridad competente del Gobierno Municipal (COE/COMURADE)'
WHERE codigo = 'declaratoria_emergencia';

UPDATE repositorio.tipo_documento
SET nombre = 'Declaratoria de desastre municipal',
    descripcion = 'Declaratoria de desastre emitida por la autoridad competente del Gobierno Municipal (COE/COMURADE)'
WHERE codigo = 'declaratoria_desastre';

INSERT INTO repositorio.tipo_documento
    (codigo, nombre, descripcion, orden, requiere_versionado, extensiones_permitidas, tamano_maximo_bytes)
VALUES
    ('declaratoria_emergencia_departamental', 'Declaratoria de emergencia departamental',
     'Declaratoria de emergencia emitida por la autoridad competente del nivel departamental',
     9, TRUE, 'pdf', 52428800),
    ('declaratoria_desastre_departamental', 'Declaratoria de desastre departamental',
     'Declaratoria de desastre emitida por la autoridad competente del nivel departamental',
     10, FALSE, 'pdf', 52428800)
ON CONFLICT (codigo) DO NOTHING;

CREATE OR REPLACE VIEW ond.v_declaratorias AS
SELECT
    d.id_documento,
    d.id_departamento,
    dep.nombre AS departamento,
    d.id_provincia,
    prov.nombre AS provincia,
    d.id_municipio,
    mun.nombre AS municipio,
    mun.codigo_ine AS codigo_ine_municipio,
    d.fecha_documento AS fecha_promulgacion,
    d.nombre_documento,
    d.codigo_documento,
    COALESCE(d.id_edan, ev.id_edan) AS id_edan,
    d.id_evento_rida,
    e.id_tipo_evento,
    te.nombre AS evento,
    CASE WHEN td.codigo IN ('declaratoria_emergencia_departamental','declaratoria_desastre_departamental')
           OR d.id_municipio IS NULL THEN 'departamental' ELSE 'municipal' END AS nivel,
    CASE WHEN td.codigo ILIKE '%desastre%' THEN 'desastre' ELSE 'emergencia' END AS tipo,
    (d.nombre_documento ILIKE '% y %' OR d.nombre_documento ILIKE '%,%') AS multievento,
    d.activo,
    d.origen,
    e.codigo_edan,
    e.id_estado,
    es.nombre AS estado_edan
FROM repositorio.documentos d
JOIN repositorio.tipo_documento td ON td.id_tipo_documento = d.id_tipo_documento
LEFT JOIN shared.departamento dep ON dep.id = d.id_departamento
LEFT JOIN shared.provincia prov ON prov.id = d.id_provincia
LEFT JOIN shared.municipio mun ON mun.id = d.id_municipio
LEFT JOIN rida.evento_rida ev ON ev.id_evento_rida = d.id_evento_rida
LEFT JOIN edan.edan e ON e.id_edan = COALESCE(d.id_edan, ev.id_edan)
LEFT JOIN edan.estado_edan es ON es.id_estado = e.id_estado
LEFT JOIN edan.tipo_evento te ON te.id_tipo_evento = e.id_tipo_evento
WHERE d.activo = TRUE
  AND (td.codigo IN ('ley_municipal','declaratoria_desastre','declaratoria_emergencia',
                     'declaratoria_emergencia_departamental','declaratoria_desastre_departamental')
       OR td.codigo ILIKE '%declaratoria%'
       OR td.nombre ILIKE '%declaratoria%');

COMMIT;
