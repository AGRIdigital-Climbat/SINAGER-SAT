BEGIN;

-- Reemplaza filas legadas de workflow_aprobacion cuando el nivel fue renombrado
-- dgea -> dgpr en el workflow REHABILITACION_INSUMOS (v2.76.0).
WITH wf AS (
    SELECT id_workflow
    FROM rida.workflow_definicion
    WHERE codigo = 'REHABILITACION_INSUMOS'
),
conflict AS (
    SELECT old.id_aprobacion
    FROM rida.workflow_aprobacion old
    JOIN wf ON wf.id_workflow = old.id_workflow
    WHERE old.nivel = 'dgea'
      AND EXISTS (
          SELECT 1 FROM rida.workflow_aprobacion new
          WHERE new.id_solicitud = old.id_solicitud
            AND new.id_workflow = old.id_workflow
            AND new.nivel = 'dgpr'
      )
)
DELETE FROM rida.workflow_aprobacion w
USING conflict c
WHERE w.id_aprobacion = c.id_aprobacion;

UPDATE rida.workflow_aprobacion w
SET nivel = 'dgpr'
FROM rida.workflow_definicion wd
WHERE w.id_workflow = wd.id_workflow
  AND wd.codigo = 'REHABILITACION_INSUMOS'
  AND w.nivel = 'dgea';

COMMIT;
