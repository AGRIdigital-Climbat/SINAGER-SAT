BEGIN;

-- Actas de entrega-recepción (opcionales por expediente/PECOSA).
CREATE TABLE IF NOT EXISTS rida.acta_entrega (
    id_acta_entrega BIGSERIAL PRIMARY KEY,
    id_entrega INTEGER NOT NULL REFERENCES rida.entrega(id_entrega),
    id_solicitud INTEGER NOT NULL REFERENCES rida.solicitud(id_solicitud),
    id_documento BIGINT NULL REFERENCES repositorio.documentos(id_documento),
    firmas JSONB NULL,
    observaciones TEXT NULL,
    fecha TIMESTAMP NOT NULL DEFAULT NOW(),
    id_usuario_registra INTEGER NULL REFERENCES usuarios.usuario(id_usuario),
    fuente VARCHAR(10) NOT NULL DEFAULT 'ONLINE',
    fecha_creacion TIMESTAMP NOT NULL DEFAULT NOW(),
    fecha_modificacion TIMESTAMP NOT NULL DEFAULT NOW(),
    CONSTRAINT chk_acta_entrega_fuente CHECK (fuente IN ('ONLINE', 'OFFLINE'))
);

CREATE INDEX IF NOT EXISTS idx_acta_entrega_entrega ON rida.acta_entrega(id_entrega);
CREATE INDEX IF NOT EXISTS idx_acta_entrega_solicitud ON rida.acta_entrega(id_solicitud);
CREATE INDEX IF NOT EXISTS idx_acta_entrega_fecha ON rida.acta_entrega(fecha DESC);

DROP TRIGGER IF EXISTS trg_acta_entrega_mod ON rida.acta_entrega;
CREATE TRIGGER trg_acta_entrega_mod BEFORE UPDATE ON rida.acta_entrega
FOR EACH ROW EXECUTE FUNCTION rida.fn_update_fecha_modificacion();

-- Entregas por familia: UUID offline, geolocalización, fuente y vínculos reales.
ALTER TABLE rida.entrega_beneficiario
    ADD COLUMN IF NOT EXISTS local_uuid UUID NOT NULL DEFAULT gen_random_uuid(),
    ADD COLUMN IF NOT EXISTS fuente VARCHAR(10) NOT NULL DEFAULT 'ONLINE',
    ADD COLUMN IF NOT EXISTS hora_dispositivo TIMESTAMP NULL,
    ADD COLUMN IF NOT EXISTS hora_servidor TIMESTAMP NOT NULL DEFAULT NOW(),
    ADD COLUMN IF NOT EXISTS lat NUMERIC(9,6) NULL,
    ADD COLUMN IF NOT EXISTS lon NUMERIC(9,6) NULL,
    ADD COLUMN IF NOT EXISTS precision_m NUMERIC(8,2) NULL,
    ADD COLUMN IF NOT EXISTS dispositivo_id VARCHAR(100) NULL;

UPDATE rida.entrega_beneficiario
SET hora_dispositivo = COALESCE(hora_dispositivo, fecha_hora_entrega, fecha_creacion, NOW())
WHERE hora_dispositivo IS NULL;

DO $$
BEGIN
    IF NOT EXISTS (
        SELECT 1 FROM pg_constraint
        WHERE conname = 'chk_entrega_beneficiario_fuente'
          AND conrelid = 'rida.entrega_beneficiario'::regclass
    ) THEN
        ALTER TABLE rida.entrega_beneficiario
        ADD CONSTRAINT chk_entrega_beneficiario_fuente
        CHECK (fuente IN ('ONLINE', 'OFFLINE'));
    END IF;

    IF NOT EXISTS (
        SELECT 1 FROM pg_constraint
        WHERE conname = 'entrega_beneficiario_local_uuid_key'
          AND conrelid = 'rida.entrega_beneficiario'::regclass
    ) THEN
        ALTER TABLE rida.entrega_beneficiario
        ADD CONSTRAINT entrega_beneficiario_local_uuid_key UNIQUE (local_uuid);
    END IF;

    IF NOT EXISTS (
        SELECT 1 FROM pg_constraint
        WHERE conname = 'chk_entrega_beneficiario_metodo_verificacion'
          AND conrelid = 'rida.entrega_beneficiario'::regclass
    ) THEN
        ALTER TABLE rida.entrega_beneficiario
        ADD CONSTRAINT chk_entrega_beneficiario_metodo_verificacion
        CHECK (metodo_verificacion IN ('CI_DIGITAL', 'CI_FISICO', 'FOTO_CI', 'OTRO'));
    END IF;
END $$;

ALTER TABLE rida.entrega_beneficiario
    ALTER COLUMN hora_dispositivo SET NOT NULL;

CREATE UNIQUE INDEX IF NOT EXISTS uq_entrega_beneficiario_local_uuid
ON rida.entrega_beneficiario(local_uuid);

CREATE INDEX IF NOT EXISTS idx_entrega_beneficiario_dispositivo
ON rida.entrega_beneficiario(dispositivo_id);

DO $$
BEGIN
    IF NOT EXISTS (
        SELECT 1 FROM pg_constraint
        WHERE conname = 'entrega_beneficiario_id_acta_entrega_fkey'
          AND conrelid = 'rida.entrega_beneficiario'::regclass
    ) THEN
        ALTER TABLE rida.entrega_beneficiario
        ADD CONSTRAINT entrega_beneficiario_id_acta_entrega_fkey
        FOREIGN KEY (id_acta_entrega) REFERENCES rida.acta_entrega(id_acta_entrega);
    END IF;

    IF NOT EXISTS (
        SELECT 1 FROM pg_constraint
        WHERE conname = 'entrega_beneficiario_id_usuario_entrega_fkey'
          AND conrelid = 'rida.entrega_beneficiario'::regclass
    ) THEN
        ALTER TABLE rida.entrega_beneficiario
        ADD CONSTRAINT entrega_beneficiario_id_usuario_entrega_fkey
        FOREIGN KEY (id_usuario_entrega) REFERENCES usuarios.usuario(id_usuario);
    END IF;

    IF NOT EXISTS (
        SELECT 1 FROM pg_constraint
        WHERE conname = 'entrega_beneficiario_id_usuario_recibe_distinto_fkey'
          AND conrelid = 'rida.entrega_beneficiario'::regclass
    ) THEN
        ALTER TABLE rida.entrega_beneficiario
        ADD CONSTRAINT entrega_beneficiario_id_usuario_recibe_distinto_fkey
        FOREIGN KEY (id_usuario_recibe_distinto) REFERENCES usuarios.usuario(id_usuario);
    END IF;

    IF NOT EXISTS (
        SELECT 1 FROM pg_constraint
        WHERE conname = 'entrega_beneficiario_id_documento_lista_firmada_fkey'
          AND conrelid = 'rida.entrega_beneficiario'::regclass
    ) THEN
        ALTER TABLE rida.entrega_beneficiario
        ADD CONSTRAINT entrega_beneficiario_id_documento_lista_firmada_fkey
        FOREIGN KEY (id_documento_lista_firmada) REFERENCES repositorio.documentos(id_documento);
    END IF;
END $$;

-- Evidencia canónica de entrega. La antigua tabla offline queda como respaldo histórico.
CREATE TABLE IF NOT EXISTS rida.entrega_evidencia (
    id_entrega_evidencia BIGSERIAL PRIMARY KEY,
    local_uuid_evidencia UUID NOT NULL UNIQUE,
    local_uuid_entrega UUID NULL,
    id_entrega_beneficiario BIGINT NULL REFERENCES rida.entrega_beneficiario(id_entrega_beneficiario) ON DELETE CASCADE,
    id_entrega BIGINT NULL REFERENCES rida.entrega(id_entrega),
    id_acta_entrega BIGINT NULL REFERENCES rida.acta_entrega(id_acta_entrega),
    id_documento_servidor BIGINT NULL REFERENCES repositorio.documentos(id_documento),
    tipo_evidencia VARCHAR(30) NOT NULL,
    archivo_nombre VARCHAR(255) NOT NULL,
    archivo_tipo_mime VARCHAR(80) NOT NULL,
    archivo_tamano_bytes BIGINT NULL,
    archivo_hash_sha256 VARCHAR(64) NOT NULL,
    ruta_local TEXT NULL,
    lat NUMERIC(9,6) NULL,
    lon NUMERIC(9,6) NULL,
    precision_m NUMERIC(8,2) NULL,
    hora_dispositivo TIMESTAMP NULL,
    hora_servidor TIMESTAMP NOT NULL DEFAULT NOW(),
    fuente VARCHAR(10) NOT NULL DEFAULT 'ONLINE',
    dispositivo_id VARCHAR(100) NULL,
    id_usuario_captura INTEGER NULL REFERENCES usuarios.usuario(id_usuario),
    sync_status VARCHAR(15) NOT NULL DEFAULT 'PENDIENTE',
    intentos_sincronizacion INTEGER NOT NULL DEFAULT 0,
    ultimo_error TEXT NULL,
    sincronizado_en TIMESTAMP NULL,
    es_principal BOOLEAN NOT NULL DEFAULT TRUE,
    fecha_captura TIMESTAMP NOT NULL DEFAULT NOW(),
    fecha_creacion TIMESTAMP NOT NULL DEFAULT NOW(),
    fecha_modificacion TIMESTAMP NOT NULL DEFAULT NOW(),
    observaciones TEXT NULL,
    CONSTRAINT chk_entrega_evidencia_tipo CHECK (
        tipo_evidencia IN ('FOTO_ENTREGA', 'FOTO_IDENTIFICACION', 'FOTO_BENEFICIARIO', 'FIRMA_DIGITAL', 'FIRMA_PUNTO_DIGITAL', 'OTRO')
    ),
    CONSTRAINT chk_entrega_evidencia_fuente CHECK (fuente IN ('ONLINE', 'OFFLINE')),
    CONSTRAINT chk_entrega_evidencia_sync CHECK (sync_status IN ('PENDIENTE', 'SUBIENDO', 'SINCRONIZADO', 'ERROR')),
    CONSTRAINT chk_entrega_evidencia_tamano CHECK (archivo_tamano_bytes IS NULL OR archivo_tamano_bytes > 0)
);

ALTER TABLE rida.entrega_evidencia
    ADD COLUMN IF NOT EXISTS local_uuid_entrega UUID NULL,
    ADD COLUMN IF NOT EXISTS id_entrega_beneficiario BIGINT NULL,
    ADD COLUMN IF NOT EXISTS id_entrega BIGINT NULL,
    ADD COLUMN IF NOT EXISTS id_acta_entrega BIGINT NULL,
    ADD COLUMN IF NOT EXISTS id_documento_servidor BIGINT NULL,
    ADD COLUMN IF NOT EXISTS lat NUMERIC(9,6) NULL,
    ADD COLUMN IF NOT EXISTS lon NUMERIC(9,6) NULL,
    ADD COLUMN IF NOT EXISTS precision_m NUMERIC(8,2) NULL,
    ADD COLUMN IF NOT EXISTS hora_dispositivo TIMESTAMP NULL,
    ADD COLUMN IF NOT EXISTS hora_servidor TIMESTAMP NOT NULL DEFAULT NOW(),
    ADD COLUMN IF NOT EXISTS fuente VARCHAR(10) NOT NULL DEFAULT 'ONLINE',
    ADD COLUMN IF NOT EXISTS id_usuario_captura INTEGER NULL,
    ADD COLUMN IF NOT EXISTS sincronizado_en TIMESTAMP NULL,
    ADD COLUMN IF NOT EXISTS es_principal BOOLEAN NOT NULL DEFAULT TRUE,
    ADD COLUMN IF NOT EXISTS fecha_creacion TIMESTAMP NOT NULL DEFAULT NOW(),
    ADD COLUMN IF NOT EXISTS fecha_modificacion TIMESTAMP NOT NULL DEFAULT NOW(),
    ADD COLUMN IF NOT EXISTS observaciones TEXT NULL;

DO $$
BEGIN
    IF NOT EXISTS (
        SELECT 1 FROM pg_constraint
        WHERE conname = 'entrega_evidencia_id_entrega_beneficiario_fkey'
          AND conrelid = 'rida.entrega_evidencia'::regclass
    ) THEN
        ALTER TABLE rida.entrega_evidencia
        ADD CONSTRAINT entrega_evidencia_id_entrega_beneficiario_fkey
        FOREIGN KEY (id_entrega_beneficiario) REFERENCES rida.entrega_beneficiario(id_entrega_beneficiario) ON DELETE CASCADE;
    END IF;

    IF NOT EXISTS (
        SELECT 1 FROM pg_constraint
        WHERE conname = 'entrega_evidencia_id_entrega_fkey'
          AND conrelid = 'rida.entrega_evidencia'::regclass
    ) THEN
        ALTER TABLE rida.entrega_evidencia
        ADD CONSTRAINT entrega_evidencia_id_entrega_fkey
        FOREIGN KEY (id_entrega) REFERENCES rida.entrega(id_entrega);
    END IF;

    IF NOT EXISTS (
        SELECT 1 FROM pg_constraint
        WHERE conname = 'entrega_evidencia_id_acta_entrega_fkey'
          AND conrelid = 'rida.entrega_evidencia'::regclass
    ) THEN
        ALTER TABLE rida.entrega_evidencia
        ADD CONSTRAINT entrega_evidencia_id_acta_entrega_fkey
        FOREIGN KEY (id_acta_entrega) REFERENCES rida.acta_entrega(id_acta_entrega);
    END IF;

    IF NOT EXISTS (
        SELECT 1 FROM pg_constraint
        WHERE conname = 'entrega_evidencia_id_documento_servidor_fkey'
          AND conrelid = 'rida.entrega_evidencia'::regclass
    ) THEN
        ALTER TABLE rida.entrega_evidencia
        ADD CONSTRAINT entrega_evidencia_id_documento_servidor_fkey
        FOREIGN KEY (id_documento_servidor) REFERENCES repositorio.documentos(id_documento);
    END IF;

    IF NOT EXISTS (
        SELECT 1 FROM pg_constraint
        WHERE conname = 'entrega_evidencia_id_usuario_captura_fkey'
          AND conrelid = 'rida.entrega_evidencia'::regclass
    ) THEN
        ALTER TABLE rida.entrega_evidencia
        ADD CONSTRAINT entrega_evidencia_id_usuario_captura_fkey
        FOREIGN KEY (id_usuario_captura) REFERENCES usuarios.usuario(id_usuario);
    END IF;
END $$;

CREATE INDEX IF NOT EXISTS idx_entrega_evidencia_eb ON rida.entrega_evidencia(id_entrega_beneficiario);
CREATE INDEX IF NOT EXISTS idx_entrega_evidencia_entrega ON rida.entrega_evidencia(id_entrega);
CREATE INDEX IF NOT EXISTS idx_entrega_evidencia_local_entrega ON rida.entrega_evidencia(local_uuid_entrega);
CREATE INDEX IF NOT EXISTS idx_entrega_evidencia_sync_status ON rida.entrega_evidencia(sync_status);
CREATE INDEX IF NOT EXISTS idx_entrega_evidencia_dispositivo ON rida.entrega_evidencia(dispositivo_id);
CREATE INDEX IF NOT EXISTS idx_entrega_evidencia_fecha ON rida.entrega_evidencia(fecha_captura DESC);

DROP TRIGGER IF EXISTS trg_entrega_evidencia_mod ON rida.entrega_evidencia;
CREATE TRIGGER trg_entrega_evidencia_mod BEFORE UPDATE ON rida.entrega_evidencia
FOR EACH ROW EXECUTE FUNCTION rida.fn_update_fecha_modificacion();

INSERT INTO repositorio.tipo_documento (
    codigo, nombre, descripcion, orden, activo, requiere_versionado,
    extensiones_permitidas, tamano_maximo_bytes
)
SELECT
    'evidencia_entrega',
    'Evidencia de entrega',
    'Foto o documento de respaldo de entrega a beneficiario',
    33,
    TRUE,
    FALSE,
    'jpg,jpeg,png,pdf',
    10485760
WHERE NOT EXISTS (
    SELECT 1 FROM repositorio.tipo_documento WHERE codigo = 'evidencia_entrega'
);

DROP VIEW IF EXISTS rida.v_entrega_evidencia_cumplimiento;
CREATE VIEW rida.v_entrega_evidencia_cumplimiento AS
SELECT
    eb.id_entrega_beneficiario,
    eb.local_uuid,
    eb.id_entrega,
    eb.id_acta_entrega,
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
LEFT JOIN rida.entrega_evidencia ev
  ON ev.id_entrega_beneficiario = eb.id_entrega_beneficiario
  OR (ev.id_entrega_beneficiario IS NULL AND ev.local_uuid_entrega = eb.local_uuid)
GROUP BY eb.id_entrega_beneficiario, eb.local_uuid, eb.id_entrega, eb.id_acta_entrega, eb.fuente,
         eb.dispositivo_id, et.tipo, s.id_solicitud, s.id_evento_rida, s.etapa, s.id_municipio,
         s.id_departamento, eb.id_familia;

COMMIT;
