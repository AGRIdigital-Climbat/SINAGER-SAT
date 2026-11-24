-- ============================================================================
-- SINAGERSAT - Migracion v2.68.0 (idempotente)
-- RIDA / Empadronamiento: identidad UUID independiente para modo offline
--
-- Contexto: habilitacion RIDA se realiza con internet (formulario anclado a
-- edan.edan_localidades por id_edan_localidad UNIQUE, sin cambios). Despues del
-- alta, familias/integrantes/ubicaciones/necesidades deben poder crearse,
-- editarse y sincronizarse con o sin internet.
--
-- Problema: los identificadores offline actuales (*_off) son codigos legibles
-- (string/varchar) sin garantia UNIQUE/indexada en familia/integrante/ubicacion
-- y sin unicidad en necesidad; el upsert es solo logico (SELECT por *_off) y
-- vulnerable a duplicados en reintentos/carreras. No se deben migrar/eliminar:
-- se conservan como identificadores visibles.
--
-- Esta migracion AÑADE (aditiva, sin renombrar ni eliminar *_off):
--   rida.familia.uuid_familia
--   rida.integrante.uuid_integrante
--   rida.ubicacion_familia.uuid_ubicacion
--   rida.necesidad.uuid_necesidad
--
-- Reglas:
--   - UUID estable generado por el cliente al crear el registro offline y
--     conservado en toda sincronizacion/reintento (nunca regenerar).
--   - Si el *_off existente ya es un UUID valido se conserva como uuid_*; si no,
--     se genera gen_random_uuid() (backfill). En INSERT, si el cliente envia
--     uuid_* se respeta; si llega NULL el servidor genera uno (fallback).
--   - uuid_* es INMUTABLE una vez asignado (trigger BEFORE UPDATE lo restaura).
--   - UNIQUE + NOT NULL: garantizan upsert idempotente y evitan duplicados por
--     reintento/carrera ("registrar dos veces" el mismo registro offline).
--
--   id_familia_off / id_integrante_off / id_ubicacion_off / id_necesidad_off
--   permanecen intactos como codigo/identificador legible para UI.
--
-- Idempotencia: ADD COLUMN IF NOT EXISTS, backfill WHERE NULL, DROP TRIGGER IF
-- EXISTS, CREATE OR REPLACE FUNCTION, CREATE UNIQUE INDEX IF NOT EXISTS,
-- DO $$ para SET NOT NULL condicional. Ejecutable N veces sin error.
-- ============================================================================

BEGIN;

-- ----------------------------------------------------------------------------
-- 1. Columnas UUID (aditivas)
-- ----------------------------------------------------------------------------
ALTER TABLE rida.familia           ADD COLUMN IF NOT EXISTS uuid_familia   uuid;
ALTER TABLE rida.integrante        ADD COLUMN IF NOT EXISTS uuid_integrante uuid;
ALTER TABLE rida.ubicacion_familia ADD COLUMN IF NOT EXISTS uuid_ubicacion  uuid;
ALTER TABLE rida.necesidad         ADD COLUMN IF NOT EXISTS uuid_necesidad  uuid;

-- ----------------------------------------------------------------------------
-- 2. Backfill: preservar *_off si ya es UUID valido, sino generar
-- ----------------------------------------------------------------------------
UPDATE rida.familia
SET uuid_familia = CASE
    WHEN id_familia_off ~* '^[0-9a-f]{8}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{12}$'
        THEN id_familia_off::uuid
    ELSE gen_random_uuid()
END
WHERE uuid_familia IS NULL;

UPDATE rida.integrante
SET uuid_integrante = CASE
    WHEN id_integrante_off ~* '^[0-9a-f]{8}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{12}$'
        THEN id_integrante_off::uuid
    ELSE gen_random_uuid()
END
WHERE uuid_integrante IS NULL;

UPDATE rida.ubicacion_familia
SET uuid_ubicacion = CASE
    WHEN id_ubicacion_off ~* '^[0-9a-f]{8}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{12}$'
        THEN id_ubicacion_off::uuid
    ELSE gen_random_uuid()
END
WHERE uuid_ubicacion IS NULL;

UPDATE rida.necesidad
SET uuid_necesidad = CASE
    WHEN id_necesidad_off ~* '^[0-9a-f]{8}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{12}$'
        THEN id_necesidad_off::uuid
    ELSE gen_random_uuid()
END
WHERE uuid_necesidad IS NULL;

-- ----------------------------------------------------------------------------
-- 3. Funciones/trigger: asignar en INSERT si NULL y hacer uuid inmutable
-- ----------------------------------------------------------------------------
CREATE OR REPLACE FUNCTION rida.fn_uuid_familia() RETURNS trigger
LANGUAGE plpgsql AS $$
BEGIN
    IF TG_OP = 'INSERT' THEN
        IF NEW.uuid_familia IS NULL THEN
            IF NEW.id_familia_off ~* '^[0-9a-f]{8}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{12}$' THEN
                NEW.uuid_familia := NEW.id_familia_off::uuid;
            ELSE
                NEW.uuid_familia := gen_random_uuid();
            END IF;
        END IF;
    ELSE
        -- UPDATE: uuid inmutable una vez asignado
        IF OLD.uuid_familia IS NOT NULL AND NEW.uuid_familia IS DISTINCT FROM OLD.uuid_familia THEN
            NEW.uuid_familia := OLD.uuid_familia;
        ELSIF NEW.uuid_familia IS NULL THEN
            NEW.uuid_familia := OLD.uuid_familia;
        END IF;
    END IF;
    RETURN NEW;
END;
$$;

CREATE OR REPLACE FUNCTION rida.fn_uuid_integrante() RETURNS trigger
LANGUAGE plpgsql AS $$
BEGIN
    IF TG_OP = 'INSERT' THEN
        IF NEW.uuid_integrante IS NULL THEN
            IF NEW.id_integrante_off ~* '^[0-9a-f]{8}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{12}$' THEN
                NEW.uuid_integrante := NEW.id_integrante_off::uuid;
            ELSE
                NEW.uuid_integrante := gen_random_uuid();
            END IF;
        END IF;
    ELSE
        IF OLD.uuid_integrante IS NOT NULL AND NEW.uuid_integrante IS DISTINCT FROM OLD.uuid_integrante THEN
            NEW.uuid_integrante := OLD.uuid_integrante;
        ELSIF NEW.uuid_integrante IS NULL THEN
            NEW.uuid_integrante := OLD.uuid_integrante;
        END IF;
    END IF;
    RETURN NEW;
END;
$$;

CREATE OR REPLACE FUNCTION rida.fn_uuid_ubicacion() RETURNS trigger
LANGUAGE plpgsql AS $$
BEGIN
    IF TG_OP = 'INSERT' THEN
        IF NEW.uuid_ubicacion IS NULL THEN
            IF NEW.id_ubicacion_off ~* '^[0-9a-f]{8}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{12}$' THEN
                NEW.uuid_ubicacion := NEW.id_ubicacion_off::uuid;
            ELSE
                NEW.uuid_ubicacion := gen_random_uuid();
            END IF;
        END IF;
    ELSE
        IF OLD.uuid_ubicacion IS NOT NULL AND NEW.uuid_ubicacion IS DISTINCT FROM OLD.uuid_ubicacion THEN
            NEW.uuid_ubicacion := OLD.uuid_ubicacion;
        ELSIF NEW.uuid_ubicacion IS NULL THEN
            NEW.uuid_ubicacion := OLD.uuid_ubicacion;
        END IF;
    END IF;
    RETURN NEW;
END;
$$;

CREATE OR REPLACE FUNCTION rida.fn_uuid_necesidad() RETURNS trigger
LANGUAGE plpgsql AS $$
BEGIN
    IF TG_OP = 'INSERT' THEN
        IF NEW.uuid_necesidad IS NULL THEN
            IF NEW.id_necesidad_off ~* '^[0-9a-f]{8}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{12}$' THEN
                NEW.uuid_necesidad := NEW.id_necesidad_off::uuid;
            ELSE
                NEW.uuid_necesidad := gen_random_uuid();
            END IF;
        END IF;
    ELSE
        IF OLD.uuid_necesidad IS NOT NULL AND NEW.uuid_necesidad IS DISTINCT FROM OLD.uuid_necesidad THEN
            NEW.uuid_necesidad := OLD.uuid_necesidad;
        ELSIF NEW.uuid_necesidad IS NULL THEN
            NEW.uuid_necesidad := OLD.uuid_necesidad;
        END IF;
    END IF;
    RETURN NEW;
END;
$$;

DROP TRIGGER IF EXISTS trg_uuid_familia ON rida.familia;
CREATE TRIGGER trg_uuid_familia
    BEFORE INSERT OR UPDATE ON rida.familia
    FOR EACH ROW EXECUTE FUNCTION rida.fn_uuid_familia();

DROP TRIGGER IF EXISTS trg_uuid_integrante ON rida.integrante;
CREATE TRIGGER trg_uuid_integrante
    BEFORE INSERT OR UPDATE ON rida.integrante
    FOR EACH ROW EXECUTE FUNCTION rida.fn_uuid_integrante();

DROP TRIGGER IF EXISTS trg_uuid_ubicacion ON rida.ubicacion_familia;
CREATE TRIGGER trg_uuid_ubicacion
    BEFORE INSERT OR UPDATE ON rida.ubicacion_familia
    FOR EACH ROW EXECUTE FUNCTION rida.fn_uuid_ubicacion();

DROP TRIGGER IF EXISTS trg_uuid_necesidad ON rida.necesidad;
CREATE TRIGGER trg_uuid_necesidad
    BEFORE INSERT OR UPDATE ON rida.necesidad
    FOR EACH ROW EXECUTE FUNCTION rida.fn_uuid_necesidad();

-- ----------------------------------------------------------------------------
-- 4. NOT NULL + UNIQUE (identidad de sync idempotente, evita duplicados)
-- ----------------------------------------------------------------------------
DO $$
BEGIN
    IF EXISTS (
        SELECT 1 FROM information_schema.columns
        WHERE table_schema='rida' AND table_name='familia' AND column_name='uuid_familia'
          AND is_nullable='YES'
    ) THEN
        ALTER TABLE rida.familia ALTER COLUMN uuid_familia SET NOT NULL;
    END IF;

    IF EXISTS (
        SELECT 1 FROM information_schema.columns
        WHERE table_schema='rida' AND table_name='integrante' AND column_name='uuid_integrante'
          AND is_nullable='YES'
    ) THEN
        ALTER TABLE rida.integrante ALTER COLUMN uuid_integrante SET NOT NULL;
    END IF;

    IF EXISTS (
        SELECT 1 FROM information_schema.columns
        WHERE table_schema='rida' AND table_name='ubicacion_familia' AND column_name='uuid_ubicacion'
          AND is_nullable='YES'
    ) THEN
        ALTER TABLE rida.ubicacion_familia ALTER COLUMN uuid_ubicacion SET NOT NULL;
    END IF;

    IF EXISTS (
        SELECT 1 FROM information_schema.columns
        WHERE table_schema='rida' AND table_name='necesidad' AND column_name='uuid_necesidad'
          AND is_nullable='YES'
    ) THEN
        ALTER TABLE rida.necesidad ALTER COLUMN uuid_necesidad SET NOT NULL;
    END IF;
END $$;

CREATE UNIQUE INDEX IF NOT EXISTS uq_familia_uuid
    ON rida.familia (uuid_familia);
CREATE UNIQUE INDEX IF NOT EXISTS uq_integrante_uuid
    ON rida.integrante (uuid_integrante);
CREATE UNIQUE INDEX IF NOT EXISTS uq_ubicacion_uuid
    ON rida.ubicacion_familia (uuid_ubicacion);
CREATE UNIQUE INDEX IF NOT EXISTS uq_necesidad_uuid
    ON rida.necesidad (uuid_necesidad);

-- ----------------------------------------------------------------------------
-- 5. Comentarios (documentacion en BD)
-- ----------------------------------------------------------------------------
COMMENT ON COLUMN rida.familia.uuid_familia IS
    'Identidad estable para sync offline (generada por el cliente, inmutable). Clave de upsert idempotente; id_familia_off se conserva como codigo visible.';
COMMENT ON COLUMN rida.integrante.uuid_integrante IS
    'Identidad estable para sync offline (generada por el cliente, inmutable). Clave de upsert idempotente; id_integrante_off se conserva como codigo visible.';
COMMENT ON COLUMN rida.ubicacion_familia.uuid_ubicacion IS
    'Identidad estable para sync offline (generada por el cliente, inmutable). Clave de upsert idempotente; id_ubicacion_off se conserva como codigo visible.';
COMMENT ON COLUMN rida.necesidad.uuid_necesidad IS
    'Identidad estable para sync offline (generada por el cliente, inmutable). Clave de upsert idempotente; id_necesidad_off se conserva como codigo visible.';

SELECT 'IDEMPOTENT OK v2.68.0 rida_uuid_offline_empadronamiento';

COMMIT;
