BEGIN;

INSERT INTO usuarios.rol (nombre, descripcion)
VALUES (
    'DGPR',
    'Direccion General de Prevencion y Reconstruccion: aprobacion nacional de rehabilitacion e insumos'
)
ON CONFLICT (nombre) DO NOTHING;

INSERT INTO usuarios.permiso (id_rol, id_aplicacion, id_accion)
SELECT r.id_rol, a.id_aplicacion, ac.id_accion
FROM usuarios.rol r
JOIN usuarios.aplicacion a ON a.codigo = 'RIDA'
JOIN usuarios.accion ac ON ac.codigo IN ('CREATE', 'READ', 'UPDATE')
WHERE r.nombre = 'DGPR'
ON CONFLICT (id_rol, id_aplicacion, id_accion) DO NOTHING;

DO $$
DECLARE
    v_id_rol integer;
    v_id_workflow integer;
BEGIN
    SELECT id_rol INTO v_id_rol
    FROM usuarios.rol
    WHERE nombre = 'DGPR';

    SELECT id_workflow INTO v_id_workflow
    FROM rida.workflow_definicion
    WHERE codigo = 'REHABILITACION_INSUMOS';

    IF v_id_rol IS NULL OR v_id_workflow IS NULL THEN
        RAISE NOTICE 'Rol DGPR o workflow REHABILITACION_INSUMOS no encontrado; no se modifica la cadena.';
        RETURN;
    END IF;

    IF EXISTS (
        SELECT 1 FROM rida.workflow_nivel
        WHERE id_workflow = v_id_workflow AND nivel = 'dgea'
    ) AND NOT EXISTS (
        SELECT 1 FROM rida.workflow_nivel
        WHERE id_workflow = v_id_workflow AND nivel = 'dgpr'
    ) THEN
        UPDATE rida.workflow_nivel
        SET nivel = 'dgpr',
            roles = ARRAY[v_id_rol]
        WHERE id_workflow = v_id_workflow
          AND nivel = 'dgea';
    ELSIF EXISTS (
        SELECT 1 FROM rida.workflow_nivel
        WHERE id_workflow = v_id_workflow AND nivel = 'dgpr'
    ) THEN
        UPDATE rida.workflow_nivel
        SET roles = ARRAY[v_id_rol]
        WHERE id_workflow = v_id_workflow
          AND nivel = 'dgpr';
    END IF;
END $$;

COMMIT;
