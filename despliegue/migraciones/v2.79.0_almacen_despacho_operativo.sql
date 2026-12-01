BEGIN;

-- Unificar el almacén operativo en rida.almacen (kardex/stock ya usaban este catálogo).
DO $$
BEGIN
    IF EXISTS (
        SELECT 1 FROM pg_constraint
        WHERE conname = 'entrega_id_almacen_fkey'
          AND conrelid = 'rida.entrega'::regclass
    ) THEN
        ALTER TABLE rida.entrega DROP CONSTRAINT entrega_id_almacen_fkey;
    END IF;
END $$;

DO $$
BEGIN
    IF NOT EXISTS (
        SELECT 1 FROM pg_constraint
        WHERE conname = 'entrega_id_almacen_fkey'
          AND conrelid = 'rida.entrega'::regclass
    ) THEN
        ALTER TABLE rida.entrega
        ADD CONSTRAINT entrega_id_almacen_fkey
        FOREIGN KEY (id_almacen) REFERENCES rida.almacen(id_almacen);
    END IF;
END $$;

CREATE INDEX IF NOT EXISTS idx_entrega_id_almacen ON rida.entrega(id_almacen);

-- Actas: separar acta de entrega AH, entrega municipio/rehab, y descargo.
ALTER TABLE rida.acta_entrega
    ADD COLUMN IF NOT EXISTS tipo VARCHAR(35) NOT NULL DEFAULT 'ACTA_ENTREGA',
    ADD COLUMN IF NOT EXISTS id_municipio INTEGER NULL REFERENCES shared.municipio(id),
    ADD COLUMN IF NOT EXISTS nombre_recibe VARCHAR(150) NULL,
    ADD COLUMN IF NOT EXISTS cargo_recibe VARCHAR(100) NULL,
    ADD COLUMN IF NOT EXISTS ci_recibe VARCHAR(20) NULL,
    ADD COLUMN IF NOT EXISTS lat NUMERIC(9,6) NULL,
    ADD COLUMN IF NOT EXISTS lon NUMERIC(9,6) NULL,
    ADD COLUMN IF NOT EXISTS hora_dispositivo TIMESTAMP NULL;

DO $$
BEGIN
    IF NOT EXISTS (
        SELECT 1 FROM pg_constraint
        WHERE conname = 'chk_acta_entrega_tipo'
          AND conrelid = 'rida.acta_entrega'::regclass
    ) THEN
        ALTER TABLE rida.acta_entrega
        ADD CONSTRAINT chk_acta_entrega_tipo
        CHECK (tipo IN ('ACTA_ENTREGA', 'ACTA_ENTREGA_MUNICIPIO', 'ACTA_DESCARGO', 'ACTA_RECEPCION_UMEE'));
    END IF;
END $$;

CREATE INDEX IF NOT EXISTS idx_acta_entrega_tipo ON rida.acta_entrega(tipo, id_entrega);
CREATE INDEX IF NOT EXISTS idx_acta_entrega_municipio ON rida.acta_entrega(id_municipio);

DROP VIEW IF EXISTS rida.v_entrega_evidencia_cumplimiento;
CREATE VIEW rida.v_entrega_evidencia_cumplimiento AS
SELECT
    eb.id_entrega_beneficiario,
    eb.local_uuid,
    eb.id_entrega,
    eb.id_acta_entrega,
    ae.tipo AS acta_tipo,
    eb.fuente,
    eb.dispositivo_id,
    et.tipo AS tipo_entrega,
    s.id_solicitud,
    s.id_evento_rida,
    s.etapa AS solicitud_etapa,
    s.id_municipio,
    s.id_departamento,
    eb.id_familia,
    COUNT(ev.id_entrega_evidencia) AS evidencias_totales,
    COUNT(*) FILTER (
        WHERE ev.tipo_evidencia IN ('FOTO_ENTREGA', 'FOTO_IDENTIFICACION')
          AND ev.id_documento_servidor IS NOT NULL
          AND ev.sync_status = 'SINCRONIZADO'
          AND ev.hora_dispositivo IS NOT NULL
          AND ev.lat IS NOT NULL
          AND ev.lon IS NOT NULL
    ) AS fotos_validas,
    bool_or(
        ev.tipo_evidencia IN ('FOTO_ENTREGA', 'FOTO_IDENTIFICACION')
        AND ev.id_documento_servidor IS NOT NULL
        AND ev.sync_status = 'SINCRONIZADO'
        AND ev.hora_dispositivo IS NOT NULL
        AND ev.lat IS NOT NULL
        AND ev.lon IS NOT NULL
    ) AS cumple_evidencia
FROM rida.entrega_beneficiario eb
JOIN rida.entrega et ON et.id_entrega = eb.id_entrega
JOIN rida.solicitud s ON s.id_solicitud = et.id_solicitud
LEFT JOIN rida.acta_entrega ae ON ae.id_acta_entrega = eb.id_acta_entrega
LEFT JOIN rida.entrega_evidencia ev
  ON ev.id_entrega_beneficiario = eb.id_entrega_beneficiario
  OR (ev.id_entrega_beneficiario IS NULL AND ev.local_uuid_entrega = eb.local_uuid)
GROUP BY eb.id_entrega_beneficiario, eb.local_uuid, eb.id_entrega, eb.id_acta_entrega,
         ae.tipo, eb.fuente, eb.dispositivo_id, et.tipo, s.id_solicitud, s.id_evento_rida,
         s.etapa, s.id_municipio, s.id_departamento, eb.id_familia;

-- Maquinaria simple para rehabilitación e insumos (sin partes diarios/combustible/mantenimiento).
CREATE TABLE IF NOT EXISTS rida.entrega_maquinaria (
    id_entrega_maquinaria BIGSERIAL PRIMARY KEY,
    local_uuid UUID NOT NULL DEFAULT gen_random_uuid(),
    id_solicitud INTEGER NOT NULL REFERENCES rida.solicitud(id_solicitud),
    id_entrega BIGINT NULL REFERENCES rida.entrega(id_entrega),
    id_insumo_rehabilitacion INTEGER NULL REFERENCES rida.cat_insumo_rehabilitacion(id_insumo),
    tipo_maquinaria VARCHAR(80) NULL,
    placa VARCHAR(30) NULL,
    operador_nombre VARCHAR(150) NULL,
    operador_ci VARCHAR(20) NULL,
    cantidad_horas NUMERIC(12,2) NOT NULL,
    cantidad_dias NUMERIC(12,2) NULL,
    fecha_desde TIMESTAMP NULL,
    fecha_hasta TIMESTAMP NULL,
    lat NUMERIC(9,6) NULL,
    lon NUMERIC(9,6) NULL,
    fuente VARCHAR(10) NOT NULL DEFAULT 'ONLINE',
    dispositivo_id VARCHAR(100) NULL,
    observaciones TEXT NULL,
    id_usuario_crea INTEGER NULL REFERENCES usuarios.usuario(id_usuario),
    id_usuario_modifica INTEGER NULL REFERENCES usuarios.usuario(id_usuario),
    fecha_creacion TIMESTAMP NOT NULL DEFAULT NOW(),
    fecha_modificacion TIMESTAMP NOT NULL DEFAULT NOW(),
    CONSTRAINT chk_maquinaria_local_uuid_unique UNIQUE (local_uuid),
    CONSTRAINT chk_maquinaria_fuente CHECK (fuente IN ('ONLINE', 'OFFLINE')),
    CONSTRAINT chk_maquinaria_horas CHECK (cantidad_horas >= 0),
    CONSTRAINT chk_maquinaria_dias CHECK (cantidad_dias IS NULL OR cantidad_dias >= 0)
);

CREATE INDEX IF NOT EXISTS idx_maquinaria_solicitud ON rida.entrega_maquinaria(id_solicitud);
CREATE INDEX IF NOT EXISTS idx_maquinaria_entrega ON rida.entrega_maquinaria(id_entrega);
CREATE INDEX IF NOT EXISTS idx_maquinaria_insumo ON rida.entrega_maquinaria(id_insumo_rehabilitacion);
CREATE INDEX IF NOT EXISTS idx_maquinaria_fecha ON rida.entrega_maquinaria(fecha_desde DESC);
CREATE INDEX IF NOT EXISTS idx_maquinaria_dispositivo ON rida.entrega_maquinaria(dispositivo_id);

DROP TRIGGER IF EXISTS trg_entrega_maquinaria_mod ON rida.entrega_maquinaria;
CREATE TRIGGER trg_entrega_maquinaria_mod BEFORE UPDATE ON rida.entrega_maquinaria
FOR EACH ROW EXECUTE FUNCTION rida.fn_update_fecha_modificacion();

-- Alinear roles operativos de ayuda humanitaria.
UPDATE rida.workflow_nivel wn
SET roles = ARRAY[14, 3, 9]
FROM rida.workflow_definicion wd
WHERE wn.id_workflow = wd.id_workflow
  AND wd.codigo = 'AYUDA_HUMANITARIA'
  AND wn.nivel = 'almacen';

UPDATE rida.workflow_nivel wn
SET roles = ARRAY[14, 9]
FROM rida.workflow_definicion wd
WHERE wn.id_workflow = wd.id_workflow
  AND wd.codigo = 'AYUDA_HUMANITARIA'
  AND wn.nivel = 'despacho';

UPDATE rida.workflow_nivel wn
SET roles = ARRAY[6, 3, 9]
FROM rida.workflow_definicion wd
WHERE wn.id_workflow = wd.id_workflow
  AND wd.codigo = 'AYUDA_HUMANITARIA'
  AND wn.nivel = 'entrega';

UPDATE rida.workflow_nivel wn
SET roles = ARRAY[3, 9]
FROM rida.workflow_definicion wd
WHERE wn.id_workflow = wd.id_workflow
  AND wd.codigo = 'AYUDA_HUMANITARIA'
  AND wn.nivel = 'cierre';

-- Reconstrucción fuera del foco operativo: no eliminar histórico, pero ocultarla de catálogos activos.
UPDATE rida.cat_modalidad
SET activo = FALSE
WHERE codigo = 'REHABILITACION_RECONSTRUCCION';

-- Alinea la descripción operativa de rehabilitación e insumos.
UPDATE rida.cat_modalidad
SET descripcion = 'Entrega de insumos y maquinaria de rehabilitación a municipios/comunidades para restituir servicios básicos, acceso vial y medios de vida'
WHERE codigo = 'REHABILITACION_INSUMOS';

-- Bitácora: ancho suficiente para acciones operativas nuevas.
ALTER TABLE rida.bitacora ALTER COLUMN accion TYPE VARCHAR(80);
ALTER TABLE rida.bitacora ALTER COLUMN tipo_evento TYPE VARCHAR(80);
ALTER TABLE rida.bitacora ALTER COLUMN estado_resultante TYPE VARCHAR(40);
ALTER TABLE rida.bitacora ALTER COLUMN nivel TYPE VARCHAR(80);

COMMIT;
