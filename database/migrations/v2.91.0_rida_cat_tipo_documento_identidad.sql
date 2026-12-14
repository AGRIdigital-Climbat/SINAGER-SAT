-- ============================================================================
-- SINAGERSAT - Migración v2.91.0 (idempotente)
-- Catálogo de tipo de documento de identidad para RIDA + FK en integrante.
--
-- Crea:
--   rida.cat_tipo_documento_identidad
--     id_tipo_documento_identidad SERIAL PK
--     codigo  VARCHAR(30)  NOT NULL UNIQUE   (compat con valores actuales)
--     nombre  VARCHAR(100) NOT NULL
--     orden   INTEGER
--     activo  BOOLEAN DEFAULT TRUE
--   Semillas: CARNET -> 'Carnet de Identidad'
--             CERTIFICADO -> 'Certificado de Nacimiento'
--
--   rida.integrante.id_tipo_documento_identidad INTEGER FK
--
-- Decisión: se mantiene `tipo_documento` (VARCHAR) por compatibilidad con el
-- contrato actual, el índice único de deduplicación y los datos existentes.
-- El trigger `trg_integrante_tipo_documento_identidad` mantiene ambos campos
-- sincronizados (si llega el id fija el código; si llega el texto resuelve id).
-- Se acepta el alias heredado 'CI' -> 'CARNET'.
-- ============================================================================

BEGIN;

-- ----------------------------------------------------------------------------
-- 1. Catálogo de tipo de documento de identidad
-- ----------------------------------------------------------------------------
CREATE TABLE IF NOT EXISTS rida.cat_tipo_documento_identidad (
    id_tipo_documento_identidad SERIAL PRIMARY KEY,
    codigo                      VARCHAR(30)  NOT NULL UNIQUE,
    nombre                      VARCHAR(100) NOT NULL,
    orden                       INTEGER,
    activo                      BOOLEAN DEFAULT TRUE
);

INSERT INTO rida.cat_tipo_documento_identidad (codigo, nombre, orden) VALUES
    ('CARNET',      'Carnet de Identidad',     1),
    ('CERTIFICADO', 'Certificado de Nacimiento', 2)
ON CONFLICT (codigo) DO NOTHING;

-- ----------------------------------------------------------------------------
-- 2. Columna FK en integrante (mantiene el texto tipo_documento)
-- ----------------------------------------------------------------------------
-- Defensivo para el gemelo: la columna origen pudo no estar versionada.
ALTER TABLE rida.integrante
    ADD COLUMN IF NOT EXISTS tipo_documento VARCHAR(20) DEFAULT 'CARNET',
    ADD COLUMN IF NOT EXISTS numero_documento VARCHAR(20);

ALTER TABLE rida.integrante
    ADD COLUMN IF NOT EXISTS id_tipo_documento_identidad INTEGER
        REFERENCES rida.cat_tipo_documento_identidad(id_tipo_documento_identidad);

-- ----------------------------------------------------------------------------
-- 3. Backfill de integrantes existentes (idempotente)
-- ----------------------------------------------------------------------------
UPDATE rida.integrante i
SET id_tipo_documento_identidad = CASE
        WHEN upper(trim(i.tipo_documento)) IN ('CARNET', 'CI')
            THEN (SELECT c.id_tipo_documento_identidad
                    FROM rida.cat_tipo_documento_identidad c
                   WHERE c.codigo = 'CARNET')
        WHEN upper(trim(i.tipo_documento)) = 'CERTIFICADO'
            THEN (SELECT c.id_tipo_documento_identidad
                    FROM rida.cat_tipo_documento_identidad c
                   WHERE c.codigo = 'CERTIFICADO')
    END
WHERE i.id_tipo_documento_identidad IS NULL
  AND upper(trim(i.tipo_documento)) IN ('CARNET', 'CI', 'CERTIFICADO');

-- Normaliza el alias heredado (no hay conflicto con el índice único: 'CI'
-- era el único valor distinto y se mapea a 'CARNET').
UPDATE rida.integrante
SET tipo_documento = 'CARNET'
WHERE upper(trim(tipo_documento)) = 'CI';

CREATE INDEX IF NOT EXISTS idx_integrante_tipo_documento_identidad
    ON rida.integrante(id_tipo_documento_identidad);

-- ----------------------------------------------------------------------------
-- 4. Trigger de sincronización id ↔ código
-- ----------------------------------------------------------------------------
CREATE OR REPLACE FUNCTION rida.fn_sync_integrante_tipo_documento_identidad()
RETURNS trigger
LANGUAGE plpgsql
AS $$
DECLARE
    v_id     integer;
    v_codigo varchar(30);
BEGIN
    IF NEW.id_tipo_documento_identidad IS NOT NULL THEN
        -- El id manda: fija el código del catálogo.
        SELECT c.codigo INTO v_codigo
          FROM rida.cat_tipo_documento_identidad c
         WHERE c.id_tipo_documento_identidad = NEW.id_tipo_documento_identidad;
        IF v_codigo IS NOT NULL THEN
            NEW.tipo_documento := v_codigo;
        END IF;
    ELSIF NEW.tipo_documento IS NOT NULL THEN
        -- Solo texto (incluye alias 'CI'): resuelve el id del catálogo.
        SELECT c.id_tipo_documento_identidad, c.codigo
          INTO v_id, v_codigo
          FROM rida.cat_tipo_documento_identidad c
         WHERE upper(c.codigo) = upper(trim(NEW.tipo_documento))
            OR (upper(trim(NEW.tipo_documento)) = 'CI' AND c.codigo = 'CARNET')
         ORDER BY c.activo DESC NULLS LAST, c.id_tipo_documento_identidad
         LIMIT 1;
        IF v_codigo IS NOT NULL THEN
            NEW.id_tipo_documento_identidad := v_id;
            NEW.tipo_documento := v_codigo;
        END IF;
    END IF;
    RETURN NEW;
END;
$$;

DROP TRIGGER IF EXISTS trg_integrante_tipo_documento_identidad ON rida.integrante;
CREATE TRIGGER trg_integrante_tipo_documento_identidad
    BEFORE INSERT OR UPDATE OF tipo_documento, id_tipo_documento_identidad
    ON rida.integrante
    FOR EACH ROW
    EXECUTE FUNCTION rida.fn_sync_integrante_tipo_documento_identidad();

SELECT 'IDEMPOTENT OK v2.91.0 rida.cat_tipo_documento_identidad';

COMMIT;
