-- =============================================================================
-- v2.84.0 — Motor de asignación por necesidades familiares (kit por persona)
--
-- Reemplaza el uso operativo del motor población×kit. Fuente de verdad:
--   rida.necesidad (registrada por familia en empadronamiento) + stock real.
-- Sin reserva de stock: el stock solo baja al despachar (SALIDA/trigger).
-- Escalamiento multinivel: MUNICIPAL -> DEPARTAMENTAL -> NACIONAL -> OTRA_INSTANCIA.
-- Trazabilidad: Ley 602 art.5 (vulnerables) / DS 2342 art.19,32.h,61,63,67.
--
-- Idempotente.
-- =============================================================================

BEGIN;

-- 1. Catálogo de kits (BOM / presentación). Reusa rida.cat_articulo.
CREATE TABLE IF NOT EXISTS rida.cat_kit (
    id_kit              serial PRIMARY KEY,
    codigo              varchar(40)  NOT NULL,
    nombre              varchar(150) NOT NULL,
    id_categoria_ayuda  integer REFERENCES rida.cat_categoria_ayuda(id_categoria_ayuda) ON DELETE SET NULL,
    objetivo            varchar(20)  NOT NULL DEFAULT 'POR_PERSONA'
                        CHECK (objetivo IN ('POR_PERSONA', 'POR_FAMILIA')),
    version             integer      NOT NULL DEFAULT 1,
    base_normativa      varchar(250),
    activo              boolean      NOT NULL DEFAULT TRUE,
    fecha_creacion      timestamp    NOT NULL DEFAULT CURRENT_TIMESTAMP,
    fecha_modificacion  timestamp    NOT NULL DEFAULT CURRENT_TIMESTAMP
);
CREATE UNIQUE INDEX IF NOT EXISTS uq_cat_kit_codigo ON rida.cat_kit(codigo);

CREATE TABLE IF NOT EXISTS rida.cat_kit_detalle (
    id_kit_detalle      serial PRIMARY KEY,
    id_kit              integer NOT NULL REFERENCES rida.cat_kit(id_kit) ON DELETE CASCADE,
    id_articulo         integer NOT NULL REFERENCES rida.cat_articulo(id_articulo) ON DELETE RESTRICT,
    cantidad_por_persona numeric(12,3) NOT NULL CHECK (cantidad_por_persona >= 0),
    unidad              varchar(30),
    condicion           varchar(30) NOT NULL DEFAULT 'TODOS'
                        CHECK (condicion IN ('TODOS','GESTANTE','LACTANTE','NNA_0_5','NNA_6_12','ADULTO_MAYOR','DISCAPACIDAD','SEXO_F','SEXO_M')),
    activo              boolean NOT NULL DEFAULT TRUE,
    CONSTRAINT uq_cat_kit_detalle UNIQUE (id_kit, id_articulo, condicion)
);

COMMENT ON TABLE rida.cat_kit IS 'Kit/BOM de ayuda. objetivo POR_PERSONA: cantidad_por_persona por integrante elegible (empadronamiento).';
COMMENT ON COLUMN rida.cat_kit_detalle.condicion IS 'Filtro sobre integrante empadronado; TODOS = cuenta a todo integrante.';

-- 2. Parámetros de vulnerabilidad (peso para desempate/priorización, Ley 602 art.5)
CREATE TABLE IF NOT EXISTS rida.parametro_prioridad (
    id_parametro        serial PRIMARY KEY,
    clave               varchar(50) NOT NULL,
    descripcion         varchar(200),
    peso                integer NOT NULL DEFAULT 0,
    activo              boolean NOT NULL DEFAULT TRUE,
    fecha_creacion      timestamp NOT NULL DEFAULT CURRENT_TIMESTAMP
);
CREATE UNIQUE INDEX IF NOT EXISTS uq_parametro_prioridad_clave ON rida.parametro_prioridad(clave);

INSERT INTO rida.parametro_prioridad (clave, descripcion, peso) VALUES
    ('GESTANTE',       'Integrante gestante (Ley 602 art.5.7)', 30),
    ('NNA_0_5',        'Niña/niño 0-5 años (Ley 602 art.5.7)', 25),
    ('ADULTO_MAYOR',   'Adulto mayor >= 60 años (Ley 602 art.5.7)', 20),
    ('DISCAPACIDAD',   'Persona con discapacidad (Ley 602 art.5.7)', 25),
    ('LACTANTE',       'Mujer/lactante (Ley 602 art.5.7)', 15),
    ('NNA_6_17',       'Niña/niño/adolescente 6-17 años', 10),
    ('ENFERMEDAD_CRONICA', 'Enfermedad crónica/condición inhabilitante', 15),
    ('JEFE_HOGAR_FEM', 'Jefatura de hogar femenina (vulnerabilidad)', 10)
ON CONFLICT (clave) DO NOTHING;

-- 3. Trazabilidad del cálculo sobre la necesidad (origen empadronamiento)
ALTER TABLE rida.necesidad
    ADD COLUMN IF NOT EXISTS id_kit integer REFERENCES rida.cat_kit(id_kit) ON DELETE SET NULL;
ALTER TABLE rida.necesidad
    ADD COLUMN IF NOT EXISTS personas_base integer;
ALTER TABLE rida.necesidad
    ADD COLUMN IF NOT EXISTS regla_calculo varchar(80);

-- Unicidad de UUID de necesidad para sync idempotente (solo cuando no es nulo)
CREATE UNIQUE INDEX IF NOT EXISTS uq_necesidad_uuid
    ON rida.necesidad(uuid_necesidad) WHERE uuid_necesidad IS NOT NULL;

COMMENT ON COLUMN rida.necesidad.personas_base IS 'Nro integrantes elegibles (empadronamiento) usado para calcular cantidad.';
COMMENT ON COLUMN rida.necesidad.id_kit IS 'Kit de referencia si la cantidad fue calculada desde un kit.';

-- 4. Plan de asignación (trazable, NO reserva stock)
CREATE TABLE IF NOT EXISTS rida.plan_asignacion (
    id_plan             uuid PRIMARY KEY DEFAULT gen_random_uuid(),
    id_solicitud        bigint NOT NULL REFERENCES rida.solicitud(id_solicitud) ON DELETE CASCADE,
    id_evento_rida      integer REFERENCES rida.evento_rida(id_evento_rida) ON DELETE SET NULL,
    modo                varchar(20) NOT NULL CHECK (modo IN ('preview','confirmado')),
    estado              varchar(20) NOT NULL DEFAULT 'vigente'
                        CHECK (estado IN ('vigente','reemplazado','anulado')),
    alcance             jsonb NOT NULL DEFAULT '{}'::jsonb,
    total_necesidades   integer NOT NULL DEFAULT 0,
    total_familias      integer NOT NULL DEFAULT 0,
    total_requerido     numeric(14,3) NOT NULL DEFAULT 0,
    total_asignado      numeric(14,3) NOT NULL DEFAULT 0,
    total_faltante      numeric(14,3) NOT NULL DEFAULT 0,
    id_usuario          integer REFERENCES usuarios.usuario(id_usuario),
    fecha_creacion      timestamp NOT NULL DEFAULT CURRENT_TIMESTAMP
);
CREATE INDEX IF NOT EXISTS idx_plan_asig_solicitud ON rida.plan_asignacion(id_solicitud);
CREATE INDEX IF NOT EXISTS idx_plan_asig_evento ON rida.plan_asignacion(id_evento_rida);

CREATE TABLE IF NOT EXISTS rida.plan_asignacion_detalle (
    id_plan_detalle     bigserial PRIMARY KEY,
    id_plan             uuid NOT NULL REFERENCES rida.plan_asignacion(id_plan) ON DELETE CASCADE,
    id_necesidad        integer REFERENCES rida.necesidad(id_necesidad) ON DELETE SET NULL,
    id_familia          integer REFERENCES rida.familia(id_familia) ON DELETE SET NULL,
    id_edan_localidad   integer,
    localidad           varchar(200),
    id_articulo         integer NOT NULL REFERENCES rida.cat_articulo(id_articulo),
    id_kit              integer REFERENCES rida.cat_kit(id_kit) ON DELETE SET NULL,
    prioridad_necesidad smallint,
    score_vulnerabilidad integer NOT NULL DEFAULT 0,
    personas_base       integer,
    requerido           numeric(14,3) NOT NULL DEFAULT 0,
    atendido_previo     numeric(14,3) NOT NULL DEFAULT 0,
    brecha              numeric(14,3) NOT NULL DEFAULT 0,
    asignado            numeric(14,3) NOT NULL DEFAULT 0,
    faltante            numeric(14,3) NOT NULL DEFAULT 0,
    id_almacen          integer REFERENCES rida.almacen(id_almacen) ON DELETE SET NULL,
    nivel_origen        varchar(30) NOT NULL DEFAULT 'MUNICIPAL'
                        CHECK (nivel_origen IN ('MUNICIPAL','DEPARTAMENTAL','NACIONAL','OTRA_INSTANCIA','SIN_COBERTURA')),
    estado_linea        varchar(20) NOT NULL DEFAULT 'PENDIENTE'
                        CHECK (estado_linea IN ('PENDIENTE','ASIGNADA','PARCIAL','FALTANTE','EN_DESPACHO','DESPACHADA','ENTREGADA','ANULADA')),
    id_entrega          integer REFERENCES rida.entrega(id_entrega) ON DELETE SET NULL,
    id_entrega_detalle  integer REFERENCES rida.entrega_detalle(id_detalle) ON DELETE SET NULL,
    motivo_faltante     text,
    fecha_creacion      timestamp NOT NULL DEFAULT CURRENT_TIMESTAMP
);
CREATE INDEX IF NOT EXISTS idx_plan_det_plan ON rida.plan_asignacion_detalle(id_plan);
CREATE INDEX IF NOT EXISTS idx_plan_det_necesidad ON rida.plan_asignacion_detalle(id_necesidad);
CREATE INDEX IF NOT EXISTS idx_plan_det_familia ON rida.plan_asignacion_detalle(id_familia);
CREATE INDEX IF NOT EXISTS idx_plan_det_localidad ON rida.plan_asignacion_detalle(id_edan_localidad);
CREATE INDEX IF NOT EXISTS idx_plan_det_prioridad ON rida.plan_asignacion_detalle(prioridad_necesidad);

-- 5. Escalamiento multinivel por faltante (solicitud de apoyo)
CREATE TABLE IF NOT EXISTS rida.solicitud_apoyo (
    id_solicitud_apoyo  bigserial PRIMARY KEY,
    id_plan             uuid REFERENCES rida.plan_asignacion(id_plan) ON DELETE SET NULL,
    id_solicitud        bigint REFERENCES rida.solicitud(id_solicitud) ON DELETE SET NULL,
    id_evento_rida      integer REFERENCES rida.evento_rida(id_evento_rida) ON DELETE SET NULL,
    nivel_origen        varchar(30) NOT NULL,
    nivel_destino       varchar(30) NOT NULL,
    id_departamento_origen integer,
    id_municipio_origen    integer,
    estado              varchar(20) NOT NULL DEFAULT 'PENDIENTE'
                        CHECK (estado IN ('PENDIENTE','ENVIADA','ATENDIDA','RECHAZADA','CANCELADA')),
    motivo              text,
    id_usuario          integer REFERENCES usuarios.usuario(id_usuario),
    fecha_creacion      timestamp NOT NULL DEFAULT CURRENT_TIMESTAMP,
    fecha_atencion      timestamp
);
CREATE INDEX IF NOT EXISTS idx_sol_apoyo_plan ON rida.solicitud_apoyo(id_plan);

CREATE TABLE IF NOT EXISTS rida.solicitud_apoyo_detalle (
    id_detalle          bigserial PRIMARY KEY,
    id_solicitud_apoyo  bigint NOT NULL REFERENCES rida.solicitud_apoyo(id_solicitud_apoyo) ON DELETE CASCADE,
    id_articulo         integer NOT NULL REFERENCES rida.cat_articulo(id_articulo),
    cantidad_faltante   numeric(14,3) NOT NULL DEFAULT 0,
    prioridad_maxima    smallint,
    familias_afectadas  integer NOT NULL DEFAULT 0,
    localidad_resumen   text
);

COMMIT;
