-- ============================================================================
-- SINAGERSAT - Migración v2.95.0 (idempotente)
-- Repositorio de documentos: agrega origen OTROS (otros documentos).
--
--   Contexto:
--   - v2.65.0 definió origen EDAN|RIDA|DOC_PRECEDENTE y constraints de
--     consistencia origen <-> vínculos.
--   - Se requiere una 4ta opción "OTROS" (otros documentos) con el MISMO
--     comportamiento que DOC_PRECEDENTE: respaldo general sin id_edan ni
--     id_evento_rida, vinculado a geografía y al usuario que sube, visible en
--     la vista nacional por filtros, agrupado por codigo_documento.
--   - No se renombran ni cambian los orígenes existentes; no hay backfill.
--
--   Contratos EDAN/RIDA/DOC_PRECEDENTE existentes NO cambian.
--
--   IDEMPOTENCIA: DROP CONSTRAINT IF EXISTS + ADD CONSTRAINT con nombres fijos,
--   dentro de BEGIN..COMMIT. Reaplicable (2ª pasada sin error).
-- ============================================================================

BEGIN;

-- 1. Dominio de origen: EDAN | RIDA | DOC_PRECEDENTE | OTROS
ALTER TABLE repositorio.documentos
    DROP CONSTRAINT IF EXISTS chk_documentos_origen;

ALTER TABLE repositorio.documentos
    ADD CONSTRAINT chk_documentos_origen
    CHECK (origen IN ('EDAN', 'RIDA', 'DOC_PRECEDENTE', 'OTROS'));

-- 2. Consistencia origen <-> vínculos
--    EDAN:           id_evento_rida NULL (id_edan puede ser NULL por legado)
--    RIDA:           id_evento_rida NOT NULL
--    DOC_PRECEDENTE: sin id_edan ni id_evento_rida (respaldo municipal)
--    OTROS:          sin id_edan ni id_evento_rida (otros documentos, mismo
--                    comportamiento que DOC_PRECEDENTE)
ALTER TABLE repositorio.documentos
    DROP CONSTRAINT IF EXISTS chk_documentos_origen_vinculos;

ALTER TABLE repositorio.documentos
    ADD CONSTRAINT chk_documentos_origen_vinculos
    CHECK (
        (origen = 'RIDA' AND id_evento_rida IS NOT NULL)
        OR (origen = 'EDAN' AND id_evento_rida IS NULL)
        OR (origen = 'DOC_PRECEDENTE' AND id_evento_rida IS NULL AND id_edan IS NULL)
        OR (origen = 'OTROS' AND id_evento_rida IS NULL AND id_edan IS NULL)
    );

-- 3. Comentarios
COMMENT ON COLUMN repositorio.documentos.origen IS
    'Origen del documento (asignado por la API según la ruta de subida): EDAN, RIDA, DOC_PRECEDENTE (respaldo municipal) u OTROS (otros documentos). DOC_PRECEDENTE y OTROS no llevan id_edan/id_evento_rida y se vinculan a geografía y usuario que sube.';

COMMENT ON COLUMN repositorio.documentos.codigo_documento IS
    'Clave de agrupación/rastreo visible (tipo expediente). Usada por DOC_PRECEDENTE y OTROS (no única: varios documentos comparten el mismo código). NULL en EDAN/RIDA. La API la normaliza a MAYÚSCULAS y, si falta, la autogenera (RES-... para DOC_PRECEDENTE, OTROS-... para OTROS).';

COMMENT ON TABLE repositorio.documentos IS
    'Repositorio de documentos PDF. Origen explícito: EDAN, RIDA (vinculado a evento/EDAN), DOC_PRECEDENTE (respaldo municipal) u OTROS (otros documentos). DOC_PRECEDENTE/OTROS sin id_edan/id_evento_rida, vinculados a geografía y usuario que sube. Consulta de vista nacional con filtros geográficos.';

COMMIT;
SELECT 'IDEMPOTENT OK v2.95.0 repositorio origen OTROS';
