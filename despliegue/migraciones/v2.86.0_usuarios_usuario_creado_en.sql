-- v2.86.0 — usuarios.usuario.creado_en (fecha de creación de la cuenta)
-- Idempotente. Requerida por GET /api/v2/usuarios/ (orden "más recientes primero" + filtros fecha_desde/fecha_hasta).

ALTER TABLE usuarios.usuario
    ADD COLUMN IF NOT EXISTS creado_en TIMESTAMP WITHOUT TIME ZONE DEFAULT NOW();

-- Backfill defensivo (filas antiguas sin valor)
UPDATE usuarios.usuario
SET creado_en = NOW()
WHERE creado_en IS NULL;
