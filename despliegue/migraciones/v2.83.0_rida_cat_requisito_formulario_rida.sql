-- v2.83.0 — RIDA: requisito "Formulario RIDA" (tipo documento 74) por modalidad
-- Idempotente. Agrega el requisito de checklist para que el modal pueda subir Formulario RIDA.

BEGIN;

INSERT INTO rida.cat_requisito (id_modalidad, orden, nombre_paso, id_tipo_documento, instancia, es_documento, es_hito_aprobacion, activo)
SELECT m.id_modalidad,
       (SELECT COALESCE(max(rm.orden), 0) + 1 FROM rida.cat_requisito rm WHERE rm.id_modalidad = m.id_modalidad),
       'Formulario RIDA', 74, 1, TRUE, FALSE, TRUE
FROM rida.cat_modalidad m
WHERE m.id_modalidad IN (1, 2, 3, 4)
  AND NOT EXISTS (
    SELECT 1 FROM rida.cat_requisito r
    WHERE r.id_modalidad = m.id_modalidad AND r.id_tipo_documento = 74 AND r.activo = TRUE
  );

COMMIT;
