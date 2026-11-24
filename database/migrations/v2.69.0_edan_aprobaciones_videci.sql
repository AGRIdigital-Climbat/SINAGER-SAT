-- ============================================================================
-- SINAGERSAT - Migracion v2.69.0 (idempotente)
-- EDAN: reorden de la cadena de aprobaciones y renombre videcid -> videci.
--
--   Cadena nueva: ugr -> videci -> alcalde -> dgr. El nivel 'videci' pasa a
--   ser aprobado por superadmin/admin (roles 1/2); los roles se definen en
--   codigo (ROL_APROBADOR). Esta migracion solo renombra el nivel en BD y
--   deja el trigger de creacion alineado.
--
--   Idempotente: se puede aplicar N veces.
-- ============================================================================

BEGIN;

-- 0. Quitar CHECK viejo para poder renombrar
ALTER TABLE edan.aprobaciones_edan
    DROP CONSTRAINT IF EXISTS aprobaciones_edan_nivel_check;

-- 1. Renombrar filas existentes videcid -> videci
UPDATE edan.aprobaciones_edan
   SET nivel = 'videci'
 WHERE nivel = 'videcid';

-- 2. Recrear CHECK de nivel con el nuevo conjunto
ALTER TABLE edan.aprobaciones_edan
    ADD CONSTRAINT aprobaciones_edan_nivel_check
    CHECK (nivel IN ('ugr', 'videci', 'alcalde', 'dgr'));

-- 3. Trigger de creacion automatica alineado al nuevo nivel
CREATE OR REPLACE FUNCTION edan.fn_crear_aprobaciones_edan() RETURNS trigger AS $$
BEGIN
    INSERT INTO edan.aprobaciones_edan (id_edan, nivel, estado)
    SELECT NEW.id_edan, v.nivel, 'pendiente'
      FROM (VALUES ('ugr'), ('videci'), ('alcalde'), ('dgr')) AS v(nivel)
    ON CONFLICT (id_edan, nivel) DO NOTHING;
    RETURN NEW;
END;
$$ LANGUAGE plpgsql;

COMMENT ON FUNCTION edan.fn_crear_aprobaciones_edan() IS
    'Crea las 4 filas de edan.aprobaciones_edan (ugr/videci/alcalde/dgr) en '
    'pendiente cada vez que se inserta un EDAN.';

DROP TRIGGER IF EXISTS trg_edan_crear_aprobaciones ON edan.edan;
CREATE TRIGGER trg_edan_crear_aprobaciones
    AFTER INSERT ON edan.edan
    FOR EACH ROW
    EXECUTE FUNCTION edan.fn_crear_aprobaciones_edan();

-- 4. Backfill de EDANs a los que les falte algun nivel (idempotente)
INSERT INTO edan.aprobaciones_edan (id_edan, nivel, estado)
SELECT e.id_edan, v.nivel, 'pendiente'
  FROM edan.edan e
 CROSS JOIN (VALUES ('ugr'), ('videci'), ('alcalde'), ('dgr')) AS v(nivel)
ON CONFLICT (id_edan, nivel) DO NOTHING;

COMMIT;

SELECT 'IDEMPOTENT OK v2.69.0 edan aprobaciones videci' AS resultado;
