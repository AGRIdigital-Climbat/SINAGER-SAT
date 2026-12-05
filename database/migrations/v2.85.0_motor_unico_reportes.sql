-- =============================================================================
-- v2.85.0 — MOTOR ÚNICO: Kit × Empadronamiento + reportes por RIDA/Localidad
--
-- Que hace:
--   1. cat_kit geográfico (alcance MUNICIPAL/DEPARTAMENTAL/ZONA/NACIONAL, ids,
--      prioridad_resolucion, id_tipo_evento) y CHECK de coherencia.
--   2. cat_kit_detalle con unidad_base POR_FAMILIA / POR_PERSONA y cantidad_base
--      (migración desde cantidad_por_persona).
--   3. cat_zona_geografica + cat_zona_municipio (semilla 6 zonas; m2m vacío).
--   4. rida.necesidad: DROP id_regla_necesidad, CHECK motor_requires_kit,
--      UNIQUE nuevo (id_familia, id_articulo, id_kit) WHERE fuente='motor'.
--   5. rida.plan_asignacion_detalle: ADD perfil_vulnerables jsonb.
--   6. BORRADO TOTAL motores viejos:
--        rida.solicitud_articulo, rida.ejecucion_calculo_detalle,
--        rida.ejecucion_calculo, rida.regla_calculo_version,
--        rida.regla_calculo_kit, rida.detalle_parametro_kit,
--        rida.regla_necesidad.
--   7. Workflow AYUDA_HUMANITARIA: gate 'calculo_operativo' -> 'plan_asignacion_vigente'.
--
-- Idempotente: puede aplicarse 2x sin error.
-- =============================================================================

BEGIN;

-- -----------------------------------------------------------------------------
-- 1. cat_kit geográfico (A3)
-- -----------------------------------------------------------------------------
ALTER TABLE rida.cat_kit
    ADD COLUMN IF NOT EXISTS id_municipio        integer,
    ADD COLUMN IF NOT EXISTS id_departamento     integer,
    ADD COLUMN IF NOT EXISTS id_zona             integer,
    ADD COLUMN IF NOT EXISTS alcance             varchar(20),
    ADD COLUMN IF NOT EXISTS prioridad_resolucion smallint NOT NULL DEFAULT 100,
    ADD COLUMN IF NOT EXISTS id_tipo_evento      integer;

-- Default alcance a NACIONAL en filas existentes (creadas en v2.84 sin columna).
UPDATE rida.cat_kit SET alcance='NACIONAL' WHERE alcance IS NULL OR alcance='';
ALTER TABLE rida.cat_kit ALTER COLUMN alcance SET NOT NULL;
ALTER TABLE rida.cat_kit ALTER COLUMN alcance SET DEFAULT 'NACIONAL';

DO $$ BEGIN
    IF NOT EXISTS (SELECT 1 FROM pg_constraint WHERE conname='cat_kit_alcance_check'
      AND conrelid='rida.cat_kit'::regclass) THEN
        ALTER TABLE rida.cat_kit ADD CONSTRAINT cat_kit_alcance_check
          CHECK (alcance IN ('MUNICIPAL','DEPARTAMENTAL','ZONA','NACIONAL'));
    END IF;
    IF NOT EXISTS (SELECT 1 FROM pg_constraint WHERE conname='cat_kit_id_municipio_fkey'
      AND conrelid='rida.cat_kit'::regclass) THEN
        ALTER TABLE rida.cat_kit ADD CONSTRAINT cat_kit_id_municipio_fkey
          FOREIGN KEY (id_municipio) REFERENCES shared.municipio(id) ON DELETE SET NULL;
    END IF;
    IF NOT EXISTS (SELECT 1 FROM pg_constraint WHERE conname='cat_kit_id_departamento_fkey'
      AND conrelid='rida.cat_kit'::regclass) THEN
        ALTER TABLE rida.cat_kit ADD CONSTRAINT cat_kit_id_departamento_fkey
          FOREIGN KEY (id_departamento) REFERENCES shared.departamento(id) ON DELETE SET NULL;
    END IF;
END $$;

CREATE INDEX IF NOT EXISTS idx_kit_resolucion
    ON rida.cat_kit (alcance, id_municipio, id_departamento, id_zona, activo, prioridad_resolucion);

-- -----------------------------------------------------------------------------
-- 2. cat_kit_detalle con unidad_base
-- -----------------------------------------------------------------------------
ALTER TABLE rida.cat_kit_detalle
    ADD COLUMN IF NOT EXISTS cantidad_base numeric(12,3),
    ADD COLUMN IF NOT EXISTS unidad_base varchar(15);

-- Migra cantidad_por_persona -> cantidad_base; default unidad_base='POR_PERSONA'.
DO $$ BEGIN
    IF EXISTS (SELECT 1 FROM information_schema.columns
               WHERE table_schema='rida' AND table_name='cat_kit_detalle'
                 AND column_name='cantidad_por_persona') THEN
        UPDATE rida.cat_kit_detalle
           SET cantidad_base = cantidad_por_persona
         WHERE cantidad_base IS NULL;
        UPDATE rida.cat_kit_detalle SET unidad_base='POR_PERSONA'
         WHERE unidad_base IS NULL;
    END IF;
END $$;
ALTER TABLE rida.cat_kit_detalle ALTER COLUMN cantidad_base SET NOT NULL;
ALTER TABLE rida.cat_kit_detalle ALTER COLUMN cantidad_base SET DEFAULT 0;
ALTER TABLE rida.cat_kit_detalle ALTER COLUMN unidad_base SET NOT NULL;
ALTER TABLE rida.cat_kit_detalle ALTER COLUMN unidad_base SET DEFAULT 'POR_FAMILIA';

DO $$ BEGIN
    IF NOT EXISTS (SELECT 1 FROM pg_constraint WHERE conname='cat_kit_detalle_unidad_base_check'
      AND conrelid='rida.cat_kit_detalle'::regclass) THEN
        ALTER TABLE rida.cat_kit_detalle ADD CONSTRAINT cat_kit_detalle_unidad_base_check
          CHECK (unidad_base IN ('POR_PERSONA','POR_FAMILIA'));
    END IF;
    IF NOT EXISTS (SELECT 1 FROM pg_constraint WHERE conname='cat_kit_detalle_cantidad_base_check'
      AND conrelid='rida.cat_kit_detalle'::regclass) THEN
        ALTER TABLE rida.cat_kit_detalle ADD CONSTRAINT cat_kit_detalle_cantidad_base_check
          CHECK (cantidad_base >= 0);
    END IF;
END $$;

-- Nuevo UNIQUE (id_kit, id_articulo, condicion, unidad_base)
ALTER TABLE rida.cat_kit_detalle DROP CONSTRAINT IF EXISTS uq_cat_kit_detalle;
CREATE UNIQUE INDEX IF NOT EXISTS uq_cat_kit_detalle
    ON rida.cat_kit_detalle (id_kit, id_articulo, condicion, unidad_base);

ALTER TABLE rida.cat_kit_detalle DROP COLUMN IF EXISTS cantidad_por_persona;

-- -----------------------------------------------------------------------------
-- 3. Zona geográfica (opcional; FK id_zona se crea después de la tabla)
-- -----------------------------------------------------------------------------
CREATE TABLE IF NOT EXISTS rida.cat_zona_geografica (
    id_zona            serial PRIMARY KEY,
    codigo             varchar(30) NOT NULL UNIQUE,
    nombre             varchar(80) NOT NULL,
    descripcion        text,
    altitud_media_m    integer CHECK (altitud_media_m >= 0),
    activo             boolean NOT NULL DEFAULT TRUE,
    fecha_creacion     timestamp NOT NULL DEFAULT CURRENT_TIMESTAMP
);

CREATE TABLE IF NOT EXISTS rida.cat_zona_municipio (
    id_zona            integer NOT NULL REFERENCES rida.cat_zona_geografica(id_zona) ON DELETE CASCADE,
    id_municipio       integer NOT NULL REFERENCES shared.municipio(id) ON DELETE CASCADE,
    PRIMARY KEY (id_zona, id_municipio)
);

-- Semilla de zonas bolivianas (m2m municipios se puebla después por API).
INSERT INTO rida.cat_zona_geografica (codigo, nombre, altitud_media_m, descripcion) VALUES
    ('ALTIPLANO',         'Altiplano',        3700, 'Zona altoandina >3.500 msnm (frío, sequedad).'),
    ('VALLES',            'Valles',           2500, 'Valles interandinos 1.800-3.200 msnm.'),
    ('CHACO',             'Chaco',             300, 'Chaco seco, calor extremo, estacionalidad marcada.'),
    ('AMAZONIA',          'Amazonía',          200, 'Cuenca amazónica, alta humedad, inundaciones.'),
    ('LLANOS_ORIENTALES', 'Llanos orientales', 250, 'Llanos cruceños-benianos, sabana inundable.'),
    ('SUBANDINO',         'Subandino / Yungas',1500, 'Estribaciones andinas orientales, yungas.')
ON CONFLICT (codigo) DO NOTHING;

DO $$ BEGIN
    IF NOT EXISTS (SELECT 1 FROM pg_constraint WHERE conname='cat_kit_id_zona_fkey'
      AND conrelid='rida.cat_kit'::regclass) THEN
        ALTER TABLE rida.cat_kit ADD CONSTRAINT cat_kit_id_zona_fkey
          FOREIGN KEY (id_zona) REFERENCES rida.cat_zona_geografica(id_zona) ON DELETE SET NULL;
    END IF;
END $$;

-- CHECK coherencia alcance ↔ ids (después de crear la FK id_zona).
DO $$ BEGIN
    IF NOT EXISTS (SELECT 1 FROM pg_constraint WHERE conname='cat_kit_alcance_coherente'
      AND conrelid='rida.cat_kit'::regclass) THEN
        ALTER TABLE rida.cat_kit ADD CONSTRAINT cat_kit_alcance_coherente CHECK (
            (alcance = 'MUNICIPAL'     AND id_municipio IS NOT NULL)
            OR (alcance = 'DEPARTAMENTAL' AND id_departamento IS NOT NULL)
            OR (alcance = 'ZONA'        AND id_zona IS NOT NULL)
            OR (alcance = 'NACIONAL'    AND id_municipio IS NULL
                                         AND id_departamento IS NULL
                                         AND id_zona IS NULL)
        );
    END IF;
END $$;

-- -----------------------------------------------------------------------------
-- 4. rida.necesidad: quitar columna id_regla_necesidad, CHECK motor→id_kit,
--    UNIQUE nuevo para motor (id_familia, id_articulo, id_kit)
-- -----------------------------------------------------------------------------
ALTER TABLE rida.necesidad DROP CONSTRAINT IF EXISTS necesidad_id_regla_necesidad_fkey;
DROP INDEX IF EXISTS rida.idx_necesidad_id_regla_necesidad;
ALTER TABLE rida.necesidad DROP COLUMN IF EXISTS id_regla_necesidad;

DROP INDEX IF EXISTS rida.uq_necesidad_motor_familia_articulo;
CREATE UNIQUE INDEX IF NOT EXISTS uq_necesidad_motor_familia_articulo
    ON rida.necesidad (id_familia, id_articulo, COALESCE(id_kit, -1))
    WHERE fuente = 'motor' AND id_articulo IS NOT NULL;

DO $$ BEGIN
    IF NOT EXISTS (SELECT 1 FROM pg_constraint WHERE conname='chk_motor_requires_kit'
      AND conrelid='rida.necesidad'::regclass) THEN
        ALTER TABLE rida.necesidad ADD CONSTRAINT chk_motor_requires_kit
            CHECK (fuente <> 'motor' OR id_kit IS NOT NULL);
    END IF;
END $$;

-- fuente sigue siendo IN ('manual','motor') (sin 'motor_kit').

-- -----------------------------------------------------------------------------
-- 5. plan_asignacion_detalle: perfil_vulnerables (jsonb array) para UI/PECOSA
-- -----------------------------------------------------------------------------
ALTER TABLE rida.plan_asignacion_detalle
    ADD COLUMN IF NOT EXISTS perfil_vulnerables jsonb NOT NULL DEFAULT '[]'::jsonb;

-- -----------------------------------------------------------------------------
-- 6. DROP de las tablas del motor antiguo (v2.57, v2.58, v2.61)
-- -----------------------------------------------------------------------------
DROP TABLE IF EXISTS rida.ejecucion_calculo_detalle CASCADE;
DROP TABLE IF EXISTS rida.ejecucion_calculo CASCADE;
DROP TABLE IF EXISTS rida.regla_calculo_version CASCADE;

DROP TABLE IF EXISTS rida.solicitud_articulo CASCADE;
DROP TABLE IF EXISTS rida.regla_calculo_kit CASCADE;
DROP TABLE IF EXISTS rida.detalle_parametro_kit CASCADE;

DROP TABLE IF EXISTS rida.regla_necesidad CASCADE;

-- -----------------------------------------------------------------------------
-- 7. Workflow AYUDA_HUMANITARIA: gate de 'determinacion' pasa a 'plan_asignacion_vigente'
-- -----------------------------------------------------------------------------
UPDATE rida.workflow_nivel wn
   SET gate_code = 'plan_asignacion_vigente'
  FROM rida.workflow_definicion wd
 WHERE wd.id_workflow = wn.id_workflow
   AND wd.codigo = 'AYUDA_HUMANITARIA'
   AND wn.gate_code = 'calculo_operativo';

-- -----------------------------------------------------------------------------
-- 8. Comentarios de trazabilidad
-- -----------------------------------------------------------------------------
COMMENT ON COLUMN rida.cat_kit.alcance IS
    'MUNICIPAL (id_municipio NOT NULL) | DEPARTAMENTAL (id_departamento NOT NULL) | '
    'ZONA (id_zona NOT NULL) | NACIONAL (todos NULL). Resuelve kit aplicable por '
    'jerarquía MUNICIPAL→ZONA→DEPARTAMENTAL→NACIONAL.';
COMMENT ON COLUMN rida.cat_kit_detalle.unidad_base IS
    'POR_FAMILIA: cantidad_base se aplica 1 vez por familia. '
    'POR_PERSONA: cantidad_base × personas_elegibles (según condicion).';
COMMENT ON COLUMN rida.necesidad.fuente IS
    'manual = operario. motor = generado por kit × empadronamiento (v2.85).';
COMMENT ON COLUMN rida.plan_asignacion_detalle.perfil_vulnerables IS
    'Array JSON con los perfiles de vulnerabilidad presentes en la familia '
    '(Ley 602 art.5.7): ["GESTANTE","NNA_0_5",...]. Usado para RESALTAR en '
    'PECOSA/UI; no altera la prioridad ni el orden.';

DO $$ BEGIN
    RAISE NOTICE 'IDEMPOTENT OK v2.85.0 motor_unico_reportes';
END $$;

COMMIT;
