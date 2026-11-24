BEGIN;

CREATE SCHEMA IF NOT EXISTS ond;

CREATE TABLE IF NOT EXISTS ond.corte_publicado (
    id_corte          BIGSERIAL PRIMARY KEY,
    fecha_corte       DATE NOT NULL,
    id_tipo_evento    INTEGER REFERENCES edan.tipo_evento(id_tipo_evento) ON DELETE SET NULL,
    cifras            JSONB NOT NULL DEFAULT '{}'::jsonb,
    fuente            TEXT,
    fecha_publicacion TIMESTAMPTZ NOT NULL DEFAULT (now() AT TIME ZONE 'America/La_Paz'),
    id_usuario        INTEGER REFERENCES usuarios.usuario(id_usuario) ON DELETE SET NULL
);

CREATE INDEX IF NOT EXISTS idx_ond_corte_fecha
    ON ond.corte_publicado (fecha_corte DESC, id_tipo_evento);
CREATE INDEX IF NOT EXISTS idx_ond_corte_evento
    ON ond.corte_publicado (id_tipo_evento);

COMMENT ON TABLE ond.corte_publicado IS
    'Historial de cortes publicados del Observatorio Nacional de Desastres (OND). Base para control de que ninguna cifra disminuya.';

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
    d.id_edan,
    d.id_evento_rida,
    e.id_tipo_evento,
    te.nombre AS evento,
    CASE WHEN d.id_municipio IS NOT NULL THEN 'municipal' ELSE 'departamental' END AS nivel,
    CASE WHEN td.codigo ILIKE '%desastre%' THEN 'desastre' ELSE 'emergencia' END AS tipo,
    (d.nombre_documento ILIKE '% y %' OR d.nombre_documento ILIKE '%,%') AS multievento,
    d.activo
FROM repositorio.documentos d
JOIN repositorio.tipo_documento td ON td.id_tipo_documento = d.id_tipo_documento
LEFT JOIN shared.departamento dep ON dep.id = d.id_departamento
LEFT JOIN shared.provincia prov ON prov.id = d.id_provincia
LEFT JOIN shared.municipio mun ON mun.id = d.id_municipio
LEFT JOIN edan.edan e ON e.id_edan = d.id_edan
LEFT JOIN edan.tipo_evento te ON te.id_tipo_evento = e.id_tipo_evento
WHERE d.activo = TRUE
  AND (td.codigo IN ('ley_municipal','declaratoria_desastre')
       OR td.codigo ILIKE '%declaratoria%'
       OR td.nombre ILIKE '%declaratoria%');

COMMIT;
