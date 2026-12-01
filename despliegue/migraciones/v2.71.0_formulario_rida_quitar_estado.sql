-- ============================================================================
-- SINAGERSAT - Migración v2.71.0 (idempotente)
-- RIDA: el estado global de la habilitación vive solo en rida.evento_rida.id_estado.
-- Se elimina rida.formulario_rida.id_estado y rida.cat_estado_formulario.
-- ============================================================================
BEGIN;

ALTER TABLE rida.formulario_rida
    DROP COLUMN IF EXISTS id_estado;

DROP TABLE IF EXISTS rida.cat_estado_formulario CASCADE;

COMMIT;
