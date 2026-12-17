-- ============================================================================
-- SINAGERSAT - Migración v2.96.0 (idempotente)
-- Repositorio catálogo: agrega tipo "Mapas" (codigo 'mapas', PDF) para subir
-- mapas / planos georreferenciados como documento del repositorio.
--
--   Contexto:
--   - v2.65.0 definió la 3ª vía de subida (DOC_PRECEDENTE) y catálogo general;
--     v2.93.0 agregó declaratorias municipales/departamentales; v2.95.0 agregó
--     origen OTROS. Este cambio SOLO añade una fila nueva al catálogo.
--   - El frontend usa el catálogo GET /api/v2/repositorio/tipos; al aparecer la
--     fila código='mapas' ya podrá subir mapas en PDF.
--   - No se hardcodea id_tipo_documento: se deja al nextval de la secuencia
--     (en origen ~81; en el gemelo se autogenera — NO forzar el mismo id).
--   - No se toca ond.v_declaratorias (los mapas NO son declaratoria, no deben
--     aparecer en OND /declaratorias; se declara explícito).
--   - No cambian los contratos EDAN/RIDA/DOC_PRECEDENTE/OTROS de subida/listado.
--
--   IDEMPOTENCIA: INSERT ... ON CONFLICT (codigo) DO UPDATE SET ... (nombres
--   fijos, unique por repositorio.tipo_documento_codigo_key). BEGIN..COMMIT.
--   Reaplicable (2ª pasada sin error; re-escribe nombre/descr/orden/... si
--   alguien los modificó, para garantizar consistencia origen/gemelo).
-- ============================================================================

BEGIN;

INSERT INTO repositorio.tipo_documento
    (codigo, nombre, descripcion, orden, requiere_versionado,
     extensiones_permitidas, tamano_maximo_bytes, activo)
VALUES
    ('mapas', 'Mapas', 'Mapas o planos georreferenciados en PDF',
     34, FALSE, 'pdf', 52428800, TRUE)
ON CONFLICT (codigo) DO UPDATE SET
    nombre                = EXCLUDED.nombre,
    descripcion           = EXCLUDED.descripcion,
    orden                 = EXCLUDED.orden,
    requiere_versionado   = EXCLUDED.requiere_versionado,
    extensiones_permitidas = EXCLUDED.extensiones_permitidas,
    tamano_maximo_bytes   = EXCLUDED.tamano_maximo_bytes,
    activo                = EXCLUDED.activo;

COMMENT ON COLUMN repositorio.tipo_documento.codigo IS
    'Codigo unico del tipo de documento del repositorio. Incluye v2.96.0 el codigo "mapas" (Mapas / planos georreferenciados PDF).';

COMMIT;
SELECT 'IDEMPOTENT OK v2.96.0 repositorio tipo_documento Mapas (codigo=mapas)';
