-- v2.72.0 — Rida bitacora enriquecida para bandeja de procesos
-- Esquema: rida
-- Objetivo: convertir rida.bitacora en la fuente de verdad del seguimiento
-- (timeline estilo DHL/FedEx) de los 3 motores RIDA, sin tocar EDAN.

BEGIN;

ALTER TABLE rida.bitacora
    ADD COLUMN IF NOT EXISTS motor VARCHAR(50),
    ADD COLUMN IF NOT EXISTS id_workflow INTEGER REFERENCES rida.workflow_definicion(id_workflow),
    ADD COLUMN IF NOT EXISTS nivel VARCHAR(50),
    ADD COLUMN IF NOT EXISTS tipo_evento VARCHAR(50),
    ADD COLUMN IF NOT EXISTS metadata JSONB NOT NULL DEFAULT '{}'::jsonb;

-- Backfill para filas historicas: motor/id_workflow segun modalidad de la solicitud.
UPDATE rida.bitacora b
SET motor = wd.codigo,
    id_workflow = wd.id_workflow
FROM rida.solicitud s
JOIN rida.workflow_definicion wd ON wd.id_modalidad = s.id_modalidad
WHERE b.id_solicitud = s.id_solicitud
  AND b.motor IS NULL;

UPDATE rida.bitacora SET tipo_evento = UPPER(accion)
WHERE tipo_evento IS NULL AND accion IS NOT NULL;

UPDATE rida.bitacora SET metadata = '{}'::jsonb WHERE metadata IS NULL;

CREATE INDEX IF NOT EXISTS idx_bitacora_motor
    ON rida.bitacora (motor);

CREATE INDEX IF NOT EXISTS idx_bitacora_workflow
    ON rida.bitacora (id_workflow);

CREATE INDEX IF NOT EXISTS idx_bitacora_nivel
    ON rida.bitacora (nivel);

CREATE INDEX IF NOT EXISTS idx_bitacora_fecha_desc
    ON rida.bitacora (fecha DESC);

COMMIT;
