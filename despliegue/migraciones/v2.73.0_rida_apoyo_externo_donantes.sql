-- v2.73.0 — RIDA: donantes y apoyo externo (instituciones/ONG)
-- Esquema: rida
-- No modifica empadronamiento ni necesidades.

BEGIN;

ALTER TABLE rida.proveedor
    ADD COLUMN IF NOT EXISTS tipo_donante VARCHAR(30) NOT NULL DEFAULT 'INSTITUCION';

DO $$
BEGIN
    IF NOT EXISTS (
        SELECT 1 FROM pg_constraint WHERE conname = 'proveedor_tipo_donante_check'
    ) THEN
        ALTER TABLE rida.proveedor
            ADD CONSTRAINT proveedor_tipo_donante_check
            CHECK (tipo_donante IN ('INSTITUCION', 'ONG', 'GOBIERNO', 'EMPRESA', 'OTRO'));
    END IF;
END $$;

CREATE TABLE IF NOT EXISTS rida.apoyo_externo (
    id_apoyo_externo BIGSERIAL PRIMARY KEY,
    id_proveedor INTEGER REFERENCES rida.proveedor(id_proveedor),
    donante_nombre VARCHAR(200),
    id_evento_rida INTEGER REFERENCES rida.evento_rida(id_evento_rida),
    id_solicitud INTEGER REFERENCES rida.solicitud(id_solicitud),
    id_almacen_entrada BIGINT REFERENCES rida.almacen_entrada(id_entrada),
    id_departamento INTEGER REFERENCES shared.departamento(id),
    id_municipio INTEGER REFERENCES shared.municipio(id),
    id_edan_localidad INTEGER REFERENCES edan.edan_localidades(id_edan_localidad),
    id_familia INTEGER REFERENCES rida.familia(id_familia),
    id_integrante INTEGER REFERENCES rida.integrante(id_integrante),
    id_articulo INTEGER REFERENCES rida.cat_articulo(id_articulo),
    cantidad NUMERIC(12,2) NOT NULL DEFAULT 0,
    unidad VARCHAR(30),
    peso_kg NUMERIC(12,2),
    volumen_m3 NUMERIC(12,3),
    valor_bs NUMERIC(14,2),
    fecha_apoyo DATE NOT NULL DEFAULT CURRENT_DATE,
    id_documento BIGINT REFERENCES repositorio.documentos(id_documento),
    observaciones TEXT,
    id_usuario_crea INTEGER REFERENCES usuarios.usuario(id_usuario),
    id_usuario_modifica INTEGER REFERENCES usuarios.usuario(id_usuario),
    fecha_creacion TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP,
    fecha_modificacion TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP,
    CONSTRAINT apoyo_externo_donante_check CHECK (id_proveedor IS NOT NULL OR donante_nombre IS NOT NULL)
);

CREATE INDEX IF NOT EXISTS idx_apoyo_externo_proveedor ON rida.apoyo_externo (id_proveedor);
CREATE INDEX IF NOT EXISTS idx_apoyo_externo_evento ON rida.apoyo_externo (id_evento_rida);
CREATE INDEX IF NOT EXISTS idx_apoyo_externo_solicitud ON rida.apoyo_externo (id_solicitud);
CREATE INDEX IF NOT EXISTS idx_apoyo_externo_geo ON rida.apoyo_externo (id_departamento, id_municipio);
CREATE INDEX IF NOT EXISTS idx_apoyo_externo_familia ON rida.apoyo_externo (id_familia);
CREATE INDEX IF NOT EXISTS idx_apoyo_externo_fecha ON rida.apoyo_externo (fecha_apoyo);

COMMIT;
