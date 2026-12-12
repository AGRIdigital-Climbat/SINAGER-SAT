-- v2.89.0 — EDAN: hectáreas de daños agrícolas pasan a decimales (1 decimal)
-- Idempotente: solo altera si la columna sigue siendo integer.
-- Aplica a edan.edan_localidades_danos_agricultura:
--   hectareas_afectadas integer -> numeric(10,1)
--   hectareas_perdidas    integer -> numeric(10,1)

BEGIN;

DO $$
BEGIN
  IF EXISTS (
    SELECT 1 FROM information_schema.columns
    WHERE table_schema = 'edan'
      AND table_name = 'edan_localidades_danos_agricultura'
      AND column_name = 'hectareas_afectadas'
      AND data_type = 'integer'
  ) THEN
    ALTER TABLE edan.edan_localidades_danos_agricultura
      ALTER COLUMN hectareas_afectadas TYPE numeric(10,1)
        USING hectareas_afectadas::numeric(10,1);
  END IF;

  IF EXISTS (
    SELECT 1 FROM information_schema.columns
    WHERE table_schema = 'edan'
      AND table_name = 'edan_localidades_danos_agricultura'
      AND column_name = 'hectareas_perdidas'
      AND data_type = 'integer'
  ) THEN
    ALTER TABLE edan.edan_localidades_danos_agricultura
      ALTER COLUMN hectareas_perdidas TYPE numeric(10,1)
        USING hectareas_perdidas::numeric(10,1);
  END IF;
END $$;

COMMIT;
