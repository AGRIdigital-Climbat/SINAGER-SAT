-- v2.81.0: Trazabilidad de donaciones/entradas en almacenes
-- - Extiende rida.proveedor como registro maestro de entidades/donantes
-- - Vincula almacen_entrada a proveedor y evento RIDA
-- - Agrega snapshots de unidad/peso/volumen en detalle de entrada
-- Idempotente.

BEGIN;

-- 1) Maestro de proveedores/donantes/entidades
ALTER TABLE rida.proveedor ADD COLUMN IF NOT EXISTS sigla VARCHAR(50);
ALTER TABLE rida.proveedor ADD COLUMN IF NOT EXISTS email VARCHAR(150);
ALTER TABLE rida.proveedor ADD COLUMN IF NOT EXISTS direccion VARCHAR(250);
ALTER TABLE rida.proveedor ADD COLUMN IF NOT EXISTS pais VARCHAR(80) DEFAULT 'Bolivia';
ALTER TABLE rida.proveedor ADD COLUMN IF NOT EXISTS contacto VARCHAR(150);
ALTER TABLE rida.proveedor ADD COLUMN IF NOT EXISTS observaciones TEXT;
ALTER TABLE rida.proveedor ADD COLUMN IF NOT EXISTS fecha_creacion TIMESTAMP DEFAULT NOW();
ALTER TABLE rida.proveedor ADD COLUMN IF NOT EXISTS fecha_modificacion TIMESTAMP DEFAULT NOW();
ALTER TABLE rida.proveedor ADD COLUMN IF NOT EXISTS id_usuario_crea INTEGER REFERENCES usuarios.usuario(id_usuario);
ALTER TABLE rida.proveedor ADD COLUMN IF NOT EXISTS id_usuario_modifica INTEGER REFERENCES usuarios.usuario(id_usuario);

DO $$
BEGIN
    IF EXISTS (
        SELECT 1 FROM pg_constraint WHERE conname = 'proveedor_tipo_donante_check'
    ) THEN
        ALTER TABLE rida.proveedor DROP CONSTRAINT proveedor_tipo_donante_check;
    END IF;
    ALTER TABLE rida.proveedor
        ADD CONSTRAINT proveedor_tipo_donante_check
        CHECK (tipo_donante IN (
            'INSTITUCION', 'ONG', 'GOBIERNO', 'EMPRESA', 'OTRO',
            'ORGANISMO_INTERNACIONAL', 'INSTITUCION_PUBLICA', 'INSTITUCION_PRIVADA', 'PERSONA'
        ));
EXCEPTION WHEN duplicate_object THEN NULL;
END $$;

CREATE INDEX IF NOT EXISTS idx_proveedor_tipo_donante ON rida.proveedor(tipo_donante);
CREATE INDEX IF NOT EXISTS idx_proveedor_activo_nombre ON rida.proveedor(activo, nombre);

-- 2) Entrada NEA: trazabilidad donante/evento
ALTER TABLE rida.almacen_entrada ADD COLUMN IF NOT EXISTS id_proveedor INTEGER REFERENCES rida.proveedor(id_proveedor);
ALTER TABLE rida.almacen_entrada ADD COLUMN IF NOT EXISTS id_evento_rida INTEGER REFERENCES rida.evento_rida(id_evento_rida);
ALTER TABLE rida.almacen_entrada ADD COLUMN IF NOT EXISTS id_solicitud INTEGER REFERENCES rida.solicitud(id_solicitud);

CREATE INDEX IF NOT EXISTS idx_almacen_entrada_proveedor ON rida.almacen_entrada(id_proveedor);
CREATE INDEX IF NOT EXISTS idx_almacen_entrada_evento ON rida.almacen_entrada(id_evento_rida);
CREATE INDEX IF NOT EXISTS idx_almacen_entrada_solicitud ON rida.almacen_entrada(id_solicitud);
CREATE INDEX IF NOT EXISTS idx_almacen_entrada_tipo_fecha ON rida.almacen_entrada(tipo, fecha_entrada DESC);

-- 3) Detalle NEA: unidad/peso/volumen snapshot
ALTER TABLE rida.almacen_entrada_detalle ADD COLUMN IF NOT EXISTS unidad_de_medida VARCHAR(20);
ALTER TABLE rida.almacen_entrada_detalle ADD COLUMN IF NOT EXISTS peso_unitario_kg NUMERIC(12,4);
ALTER TABLE rida.almacen_entrada_detalle ADD COLUMN IF NOT EXISTS volumen_unitario_m3 NUMERIC(12,6);
ALTER TABLE rida.almacen_entrada_detalle ADD COLUMN IF NOT EXISTS peso_total_kg NUMERIC(14,4);
ALTER TABLE rida.almacen_entrada_detalle ADD COLUMN IF NOT EXISTS volumen_total_m3 NUMERIC(14,6);
ALTER TABLE rida.almacen_entrada_detalle ADD COLUMN IF NOT EXISTS observaciones VARCHAR(250);

-- 4) Backfill compat: proveedor_donante -> proveedor (solo coincidencia exacta case-insensitive única)
WITH candidatos AS (
    SELECT ae.id_entrada, p.id_proveedor,
           ROW_NUMBER() OVER (PARTITION BY ae.id_entrada ORDER BY p.id_proveedor) AS rn,
           COUNT(*) OVER (PARTITION BY ae.id_entrada) AS cnt
    FROM rida.almacen_entrada ae
    JOIN rida.proveedor p ON LOWER(TRIM(p.nombre)) = LOWER(TRIM(ae.proveedor_donante))
    WHERE ae.id_proveedor IS NULL
      AND ae.proveedor_donante IS NOT NULL
      AND TRIM(ae.proveedor_donante) <> ''
)
UPDATE rida.almacen_entrada ae
SET id_proveedor = c.id_proveedor
FROM candidatos c
WHERE ae.id_entrada = c.id_entrada AND c.rn = 1 AND c.cnt = 1;

-- 5) Backfill snapshots desde catálogo (no destructivo)
UPDATE rida.almacen_entrada_detalle d
SET unidad_de_medida = COALESCE(d.unidad_de_medida, a.unidad_de_medida),
    peso_unitario_kg = COALESCE(d.peso_unitario_kg, a.peso_unitario_kg),
    volumen_unitario_m3 = COALESCE(d.volumen_unitario_m3, a.volumen_unitario_m3),
    peso_total_kg = COALESCE(d.peso_total_kg, CASE WHEN a.peso_unitario_kg IS NULL THEN NULL ELSE d.cantidad * a.peso_unitario_kg END),
    volumen_total_m3 = COALESCE(d.volumen_total_m3, CASE WHEN a.volumen_unitario_m3 IS NULL THEN NULL ELSE d.cantidad * a.volumen_unitario_m3 END)
FROM rida.cat_articulo a
WHERE a.id_articulo = d.id_articulo
  AND (d.unidad_de_medida IS NULL OR d.peso_total_kg IS NULL OR d.volumen_total_m3 IS NULL);

COMMIT;
