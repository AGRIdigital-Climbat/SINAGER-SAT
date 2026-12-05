-- v2.82.0: Permitir tipo TRANSFERENCIA en entradas de almacén (NEA)
-- Idempotente.
BEGIN;

DO $$
DECLARE r record;
BEGIN
  FOR r IN
    SELECT c.conname
    FROM pg_constraint c
    JOIN pg_class t ON t.oid = c.conrelid
    JOIN pg_namespace n ON n.oid = t.relnamespace
    WHERE n.nspname='rida' AND t.relname='almacen_entrada' AND c.contype='c'
      AND pg_get_constraintdef(c.oid) ILIKE '%tipo%'
  LOOP
    EXECUTE format('ALTER TABLE rida.almacen_entrada DROP CONSTRAINT %I', r.conname);
  END LOOP;
END $$;

ALTER TABLE rida.almacen_entrada
  ADD CONSTRAINT almacen_entrada_tipo_check
  CHECK (tipo IN ('CARGA_INICIAL','DONACION','COMPRA','DEVOLUCION','AJUSTE','OTRO','TRANSFERENCIA'));

COMMIT;
