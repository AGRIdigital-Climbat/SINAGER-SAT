-- ============================================================================
-- SINAGERSAT - Migracion v2.70.0 (idempotente)
-- RIDA: motor de aprobaciones hibrido (nucleo comun + workflows por boton)
--
-- Reemplaza los motores anteriores de RIDA (aprobaciones_solicitud /
-- aprobacion_cadena y aprobaciones_ayuda_humanitaria / aprobacion_cadena_ayuda)
-- por un nucleo comun configurable por workflow. El motor de aprobacion de EDAN
-- NO se toca.
--
-- Workflows iniciales:
--   - RESPUESTA_INMEDIATA
--   - AYUDA_HUMANITARIA
--   - REHABILITACION_INSUMOS
-- ============================================================================
BEGIN;

CREATE TABLE IF NOT EXISTS rida.workflow_definicion (
    id_workflow     SERIAL PRIMARY KEY,
    codigo          VARCHAR(40) NOT NULL UNIQUE,
    nombre          VARCHAR(150) NOT NULL,
    id_modalidad    INTEGER REFERENCES rida.cat_modalidad(id_modalidad),
    activo          BOOLEAN NOT NULL DEFAULT TRUE,
    fecha_creacion  TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP
);

CREATE TABLE IF NOT EXISTS rida.workflow_nivel (
    id_workflow_nivel SERIAL PRIMARY KEY,
    id_workflow       INTEGER NOT NULL REFERENCES rida.workflow_definicion(id_workflow) ON DELETE CASCADE,
    nivel             VARCHAR(40) NOT NULL,
    orden             SMALLINT NOT NULL CHECK (orden >= 1),
    roles             INTEGER[] NOT NULL DEFAULT '{}',
    alcance           VARCHAR(20) NOT NULL CHECK (alcance IN ('nacional','departamental','municipal')),
    etapa_exigida     VARCHAR(30),
    etapa_resultante  VARCHAR(30),
    docs_requeridos   INTEGER[] NOT NULL DEFAULT '{}',
    gate_code         VARCHAR(60),
    activo            BOOLEAN NOT NULL DEFAULT TRUE,
    UNIQUE (id_workflow, nivel)
);

CREATE TABLE IF NOT EXISTS rida.workflow_aprobacion (
    id_aprobacion         BIGSERIAL PRIMARY KEY,
    id_solicitud          INTEGER NOT NULL REFERENCES rida.solicitud(id_solicitud) ON DELETE CASCADE,
    id_workflow           INTEGER NOT NULL REFERENCES rida.workflow_definicion(id_workflow),
    nivel                 VARCHAR(40) NOT NULL,
    estado                VARCHAR(20) NOT NULL DEFAULT 'pendiente'
                          CHECK (estado IN ('pendiente','aprobado','observado','espera_correccion')),
    observacion           TEXT,
    por                   INTEGER REFERENCES usuarios.usuario(id_usuario),
    fecha                 TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP,
    id_usuario_devolucion INTEGER REFERENCES usuarios.usuario(id_usuario),
    fecha_devolucion      TIMESTAMP,
    UNIQUE (id_solicitud, nivel)
);

CREATE INDEX IF NOT EXISTS idx_workflow_aprobacion_solicitud
    ON rida.workflow_aprobacion (id_solicitud);
CREATE INDEX IF NOT EXISTS idx_workflow_nivel_workflow
    ON rida.workflow_nivel (id_workflow, orden);

INSERT INTO rida.workflow_definicion (codigo, nombre, id_modalidad)
SELECT v.codigo, v.nombre, m.id_modalidad
FROM (VALUES
    ('RESPUESTA_INMEDIATA', 'Respuesta inmediata', 'RESPUESTA_RAPIDA_UMEE'),
    ('AYUDA_HUMANITARIA', 'Ayuda humanitaria', 'AYUDA_HUMANITARIA'),
    ('REHABILITACION_INSUMOS', 'Rehabilitacion e insumos', 'REHABILITACION_INSUMOS')
) AS v(codigo, nombre, modalidad_codigo)
JOIN rida.cat_modalidad m ON m.codigo = v.modalidad_codigo
ON CONFLICT (codigo) DO NOTHING;

-- Niveles por workflow (roles por defecto; superadmin puede reconfigurar).
INSERT INTO rida.workflow_nivel (id_workflow, nivel, orden, roles, alcance, etapa_exigida, etapa_resultante, gate_code)
SELECT w.id_workflow, v.nivel, v.orden, v.roles, v.alcance, v.etapa_exigida, v.etapa_resultante, v.gate_code
FROM (VALUES
    ('RESPUESTA_INMEDIATA', 'validacion', 1, ARRAY[9], 'departamental', 'EN_APROBACION', 'EN_APROBACION', 'checklist_instancia_1'),
    ('RESPUESTA_INMEDIATA', 'conformacion', 2, ARRAY[3,9], 'nacional', 'EN_APROBACION', 'EN_APROBACION', NULL),
    ('RESPUESTA_INMEDIATA', 'requerimiento', 3, ARRAY[3,9], 'nacional', 'EN_APROBACION', 'EN_APROBACION', NULL),
    ('RESPUESTA_INMEDIATA', 'factibilidad', 4, ARRAY[3,9], 'departamental', 'EN_APROBACION', 'EN_APROBACION', NULL),
    ('RESPUESTA_INMEDIATA', 'autorizacion', 5, ARRAY[15,16], 'nacional', 'EN_APROBACION', 'APROBADA', NULL),
    ('RESPUESTA_INMEDIATA', 'suministro', 6, ARRAY[17], 'nacional', 'APROBADA', 'AUTORIZADA', 'stock_disponible'),
    ('RESPUESTA_INMEDIATA', 'entrega', 7, ARRAY[6], 'municipal', 'AUTORIZADA', 'DESPACHADA', 'dispatch_registrado'),
    ('RESPUESTA_INMEDIATA', 'cierre', 8, ARRAY[3], 'nacional', 'DESPACHADA', 'CERRADA', NULL)
) AS v(motor, nivel, orden, roles, alcance, etapa_exigida, etapa_resultante, gate_code)
JOIN rida.workflow_definicion w ON w.codigo = v.motor
ON CONFLICT (id_workflow, nivel) DO NOTHING;

INSERT INTO rida.workflow_nivel (id_workflow, nivel, orden, roles, alcance, etapa_exigida, etapa_resultante, gate_code)
SELECT w.id_workflow, v.nivel, v.orden, v.roles, v.alcance, v.etapa_exigida, v.etapa_resultante, v.gate_code
FROM (VALUES
    ('AYUDA_HUMANITARIA', 'evaluacion', 1, ARRAY[3,9], 'nacional', 'EN_APROBACION', 'EN_APROBACION', 'checklist_instancia_1'),
    ('AYUDA_HUMANITARIA', 'determinacion', 2, ARRAY[3,9], 'nacional', 'EN_APROBACION', 'EN_APROBACION', 'calculo_operativo'),
    ('AYUDA_HUMANITARIA', 'autorizacion', 3, ARRAY[3,9], 'nacional', 'EN_APROBACION', 'APROBADA', NULL),
    ('AYUDA_HUMANITARIA', 'almacen', 4, ARRAY[3,9], 'departamental', 'APROBADA', 'AUTORIZADA', 'orden_despacho'),
    ('AYUDA_HUMANITARIA', 'despacho', 5, ARRAY[3,9], 'departamental', 'AUTORIZADA', 'DESPACHADA', 'despacho_registrado'),
    ('AYUDA_HUMANITARIA', 'entrega', 6, ARRAY[3,9], 'departamental', 'DESPACHADA', 'ENTREGADA', 'acta_recepcion'),
    ('AYUDA_HUMANITARIA', 'cierre', 7, ARRAY[3,9], 'nacional', 'ENTREGADA', 'CERRADA', NULL)
) AS v(motor, nivel, orden, roles, alcance, etapa_exigida, etapa_resultante, gate_code)
JOIN rida.workflow_definicion w ON w.codigo = v.motor
ON CONFLICT (id_workflow, nivel) DO NOTHING;

INSERT INTO rida.workflow_nivel (id_workflow, nivel, orden, roles, alcance, etapa_exigida, etapa_resultante, gate_code)
SELECT w.id_workflow, v.nivel, v.orden, v.roles, v.alcance, v.etapa_exigida, v.etapa_resultante, v.gate_code
FROM (VALUES
    ('REHABILITACION_INSUMOS', 'validacion', 1, ARRAY[9], 'departamental', 'EN_APROBACION', 'EN_APROBACION', 'checklist_instancia_1'),
    ('REHABILITACION_INSUMOS', 'viceministro', 2, ARRAY[15], 'nacional', 'EN_APROBACION', 'EN_APROBACION', NULL),
    ('REHABILITACION_INSUMOS', 'dgea', 3, ARRAY[16], 'nacional', 'EN_APROBACION', 'EN_APROBACION', NULL),
    ('REHABILITACION_INSUMOS', 'revision', 4, ARRAY[15], 'nacional', 'EN_APROBACION', 'APROBADA', 'necesidades_persistidas'),
    ('REHABILITACION_INSUMOS', 'suministro', 5, ARRAY[17], 'nacional', 'APROBADA', 'AUTORIZADA', NULL),
    ('REHABILITACION_INSUMOS', 'despacho', 6, ARRAY[9], 'departamental', 'AUTORIZADA', 'DESPACHADA', 'pecosa_creada'),
    ('REHABILITACION_INSUMOS', 'entrega', 7, ARRAY[6], 'municipal', 'DESPACHADA', 'ENTREGADA', NULL),
    ('REHABILITACION_INSUMOS', 'descargo', 8, ARRAY[3,9], 'nacional', 'ENTREGADA', 'CERRADA', 'carpeta_descargo')
) AS v(motor, nivel, orden, roles, alcance, etapa_exigida, etapa_resultante, gate_code)
JOIN rida.workflow_definicion w ON w.codigo = v.motor
ON CONFLICT (id_workflow, nivel) DO NOTHING;

-- Limpieza de los motores anteriores de RIDA (EDAN no se toca).
DROP TABLE IF EXISTS rida.aprobaciones_solicitud CASCADE;
DROP TABLE IF EXISTS rida.aprobacion_cadena CASCADE;
DROP TABLE IF EXISTS rida.aprobaciones_ayuda_humanitaria CASCADE;
DROP TABLE IF EXISTS rida.aprobacion_cadena_ayuda CASCADE;


UPDATE rida.workflow_definicion SET activo = TRUE WHERE activo IS NULL;
UPDATE rida.workflow_nivel SET activo = TRUE WHERE activo IS NULL;

COMMIT;
