BEGIN;

ALTER TABLE rida.cat_insumo_rehabilitacion
    ADD COLUMN IF NOT EXISTS id_articulo BIGINT NULL,
    ADD COLUMN IF NOT EXISTS es_stock BOOLEAN NULL;

UPDATE rida.cat_insumo_rehabilitacion
SET es_stock = FALSE
WHERE es_stock IS NULL
  AND (
      codigo LIKE 'VIA-%'
      OR lower(nombre) LIKE 'alquiler%'
      OR id_tipo_rehabilitacion = 4
  );

UPDATE rida.cat_insumo_rehabilitacion
SET es_stock = TRUE
WHERE es_stock IS NULL;

ALTER TABLE rida.cat_insumo_rehabilitacion
    ALTER COLUMN es_stock SET NOT NULL;

DO $$
BEGIN
    IF NOT EXISTS (
        SELECT 1 FROM pg_constraint
        WHERE conname = 'cat_insumo_rehabilitacion_id_articulo_fkey'
          AND conrelid = 'rida.cat_insumo_rehabilitacion'::regclass
    ) THEN
        ALTER TABLE rida.cat_insumo_rehabilitacion
        ADD CONSTRAINT cat_insumo_rehabilitacion_id_articulo_fkey
        FOREIGN KEY (id_articulo) REFERENCES rida.cat_articulo(id_articulo)
        ON DELETE SET NULL;
    END IF;
END $$;

CREATE INDEX IF NOT EXISTS idx_cat_insumo_rehabilitacion_articulo
ON rida.cat_insumo_rehabilitacion(id_articulo);

CREATE INDEX IF NOT EXISTS idx_cat_insumo_rehabilitacion_stock
ON rida.cat_insumo_rehabilitacion(es_stock, activo);

CREATE OR REPLACE VIEW rida.v_insumo_rehabilitacion_stock AS
SELECT
    i.id_insumo,
    i.id_tipo_rehabilitacion,
    t.codigo AS codigo_tipo,
    t.nombre AS nombre_tipo,
    i.codigo,
    i.nombre,
    i.unidad_de_medida,
    i.costo_referencia_bs,
    i.activo,
    i.es_stock,
    i.id_articulo,
    a.codigo AS codigo_articulo,
    a.nombre AS nombre_articulo,
    a.unidad_de_medida AS unidad_articulo,
    a.controla_lote,
    a.controla_vencimiento
FROM rida.cat_insumo_rehabilitacion i
JOIN rida.cat_tipo_rehabilitacion t ON t.id_tipo_rehabilitacion = i.id_tipo_rehabilitacion
LEFT JOIN rida.cat_articulo a ON a.id_articulo = i.id_articulo;

COMMIT;
