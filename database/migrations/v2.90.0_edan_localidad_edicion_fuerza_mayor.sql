-- v2.90.0 — EDAN: edición de fuerza mayor en localidades
-- Idempotente. Solo altera si las columnas/tabla no existen.
--
-- Objetivo: permitir que rol 1 (superadmin) edite cualquier localidad EDAN
-- (no solo la propia) y quedar registrado el cambio con:
--   - flag booleano edicion_fuerza_mayor
--   - id_usuario_editor_fuerza_mayor (quien editó)
--   - fecha_edicion_fuerza_mayor (cuándo)
--   - campos_editados_fuerza_mayor (lista de campos cambiados)
--   - tabla de auditoría edan.edan_localidades_edicion_fuerza_mayor con
--     valores antes/después por cada edición de fuerza mayor.
--
-- Recalculo automático: cuando una localidad consolidada se edita por fuerza
-- mayor, los totales del EDAN padre se recalculan sumando sus localidades.

BEGIN;

-- 1) Columnas en edan.edan_localidades
DO $$
BEGIN
  IF NOT EXISTS (
    SELECT 1 FROM information_schema.columns
    WHERE table_schema = 'edan'
      AND table_name = 'edan_localidades'
      AND column_name = 'edicion_fuerza_mayor'
  ) THEN
    ALTER TABLE edan.edan_localidades
      ADD COLUMN edicion_fuerza_mayor boolean NOT NULL DEFAULT false;
  END IF;

  IF NOT EXISTS (
    SELECT 1 FROM information_schema.columns
    WHERE table_schema = 'edan'
      AND table_name = 'edan_localidades'
      AND column_name = 'id_usuario_editor_fuerza_mayor'
  ) THEN
    ALTER TABLE edan.edan_localidades
      ADD COLUMN id_usuario_editor_fuerza_mayor integer;
    ALTER TABLE edan.edan_localidades
      ADD CONSTRAINT fk_edan_localidades_editor_fuerza_mayor
        FOREIGN KEY (id_usuario_editor_fuerza_mayor)
        REFERENCES usuarios.usuario(id_usuario);
  END IF;

  IF NOT EXISTS (
    SELECT 1 FROM information_schema.columns
    WHERE table_schema = 'edan'
      AND table_name = 'edan_localidades'
      AND column_name = 'fecha_edicion_fuerza_mayor'
  ) THEN
    ALTER TABLE edan.edan_localidades
      ADD COLUMN fecha_edicion_fuerza_mayor timestamp without time zone;
  END IF;

  IF NOT EXISTS (
    SELECT 1 FROM information_schema.columns
    WHERE table_schema = 'edan'
      AND table_name = 'edan_localidades'
      AND column_name = 'campos_editados_fuerza_mayor'
  ) THEN
    ALTER TABLE edan.edan_localidades
      ADD COLUMN campos_editados_fuerza_mayor text;
  END IF;
END $$;

-- 2) Tabla de auditoría de ediciones de fuerza mayor
CREATE TABLE IF NOT EXISTS edan.edan_localidades_edicion_fuerza_mayor (
    id_edicion_fuerza_mayor serial PRIMARY KEY,
    id_edan_localidad integer NOT NULL,
    id_usuario_editor integer NOT NULL,
    fecha_edicion timestamp without time zone NOT NULL DEFAULT now(),
    campos_editados text NOT NULL,
    valores_anteriores jsonb,
    valores_nuevos jsonb,
    CONSTRAINT fk_edicion_fuerza_mayor_localidad
      FOREIGN KEY (id_edan_localidad)
      REFERENCES edan.edan_localidades(id_edan_localidad) ON DELETE CASCADE,
    CONSTRAINT fk_edicion_fuerza_mayor_usuario
      FOREIGN KEY (id_usuario_editor)
      REFERENCES usuarios.usuario(id_usuario)
);

-- Índices para consultas de auditoría
CREATE INDEX IF NOT EXISTS idx_edicion_fuerza_mayor_localidad
    ON edan.edan_localidades_edicion_fuerza_mayor (id_edan_localidad);
CREATE INDEX IF NOT EXISTS idx_edicion_fuerza_mayor_usuario
    ON edan.edan_localidades_edicion_fuerza_mayor (id_usuario_editor);
CREATE INDEX IF NOT EXISTS idx_edicion_fuerza_mayor_fecha
    ON edan.edan_localidades_edicion_fuerza_mayor (fecha_edicion DESC);

COMMIT;
