-- =============================================================================
-- v2.87.0 — Seed real de kits de ayuda humanitaria (NACIONAL/DEPARTAMENTAL/MUNICIPAL)
--
-- Que hace:
--   * Upsert (por codigo) de kits reales en rida.cat_kit + rida.cat_kit_detalle.
--   * Reemplaza los 2 kits "de ejemplo" (KIT-TEST-ALM, KIT-SCZ-MUN) por versiones
--     reales (mismo codigo) y agrega kits reales para poblacion general y grupos
--     vulnerables (familia y persona) en alcance NACIONAL, DEPARTAMENTAL (SCZ) y
--     MUNICIPAL (Santa Cruz de la Sierra, 70101 - municipio con datos de prueba UGRSCZ).
--   * No modifica esquema/DDL; solo datos. Idempotente (ON CONFLICT codigo + refresh
--     de detalles). Requiere v2.84.0/v2.85.0 (tablas cat_kit/cat_kit_detalle) y
--     catalogos v2.35.0 (cat_categoria_ayuda/cat_articulo).
-- Idempotente: ejecutar 2x no duplica ni falla.
-- =============================================================================
BEGIN;

-- KAH-DEP-SCZ-ALIM-FAM (DEPARTAMENTAL / POR_FAMILIA)
INSERT INTO rida.cat_kit (codigo, nombre, id_categoria_ayuda, objetivo, version, base_normativa, activo,
                          alcance, id_municipio, id_departamento, id_zona, id_tipo_evento, prioridad_resolucion)
VALUES (
  'KAH-DEP-SCZ-ALIM-FAM',
  'Kit departamental alimentario familiar (Santa Cruz)',
  (SELECT id_categoria_ayuda FROM rida.cat_categoria_ayuda WHERE codigo = 'ALIMENTOS'),
  'POR_FAMILIA',
  1,
  'Refuerzo departamental SEDES - canasta familiar',
  TRUE,
  'DEPARTAMENTAL',
  NULL, 7, NULL, NULL,
  50
)
ON CONFLICT (codigo) DO UPDATE SET
  nombre = EXCLUDED.nombre,
  id_categoria_ayuda = EXCLUDED.id_categoria_ayuda,
  objetivo = EXCLUDED.objetivo,
  version = EXCLUDED.version,
  base_normativa = EXCLUDED.base_normativa,
  activo = EXCLUDED.activo,
  alcance = EXCLUDED.alcance,
  id_municipio = EXCLUDED.id_municipio,
  id_departamento = EXCLUDED.id_departamento,
  id_zona = EXCLUDED.id_zona,
  id_tipo_evento = EXCLUDED.id_tipo_evento,
  prioridad_resolucion = EXCLUDED.prioridad_resolucion,
  fecha_modificacion = NOW();

DELETE FROM rida.cat_kit_detalle
WHERE id_kit = (SELECT id_kit FROM rida.cat_kit WHERE codigo = 'KAH-DEP-SCZ-ALIM-FAM');

INSERT INTO rida.cat_kit_detalle (id_kit, id_articulo, cantidad_base, unidad_base, unidad, condicion, activo)
SELECT k.id_kit, a.id_articulo, v.cantidad_base, v.unidad_base, v.unidad, v.condicion, TRUE
FROM rida.cat_kit k
CROSS JOIN (VALUES  ('ALM-002', 6.000::numeric, 'POR_FAMILIA', 'kg', 'TODOS'),
  ('ALM-003', 5.000::numeric, 'POR_FAMILIA', 'kg', 'TODOS'),
  ('ALM-004', 10.000::numeric, 'POR_FAMILIA', 'kg', 'TODOS'),
  ('ALM-005', 3.000::numeric, 'POR_FAMILIA', 'kg', 'TODOS')) AS v(art_codigo, cantidad_base, unidad_base, unidad, condicion)
JOIN rida.cat_articulo a ON a.codigo = v.art_codigo
WHERE k.codigo = 'KAH-DEP-SCZ-ALIM-FAM';

-- KAH-DEP-SCZ-INUND-FAM (DEPARTAMENTAL / POR_FAMILIA)
INSERT INTO rida.cat_kit (codigo, nombre, id_categoria_ayuda, objetivo, version, base_normativa, activo,
                          alcance, id_municipio, id_departamento, id_zona, id_tipo_evento, prioridad_resolucion)
VALUES (
  'KAH-DEP-SCZ-INUND-FAM',
  'Kit departamental inundación familiar (Santa Cruz)',
  (SELECT id_categoria_ayuda FROM rida.cat_categoria_ayuda WHERE codigo = 'REF_VIVIENDA'),
  'POR_FAMILIA',
  1,
  'Refuerzo departamental SEDES - inundación/llanos',
  TRUE,
  'DEPARTAMENTAL',
  NULL, 7, NULL, NULL,
  50
)
ON CONFLICT (codigo) DO UPDATE SET
  nombre = EXCLUDED.nombre,
  id_categoria_ayuda = EXCLUDED.id_categoria_ayuda,
  objetivo = EXCLUDED.objetivo,
  version = EXCLUDED.version,
  base_normativa = EXCLUDED.base_normativa,
  activo = EXCLUDED.activo,
  alcance = EXCLUDED.alcance,
  id_municipio = EXCLUDED.id_municipio,
  id_departamento = EXCLUDED.id_departamento,
  id_zona = EXCLUDED.id_zona,
  id_tipo_evento = EXCLUDED.id_tipo_evento,
  prioridad_resolucion = EXCLUDED.prioridad_resolucion,
  fecha_modificacion = NOW();

DELETE FROM rida.cat_kit_detalle
WHERE id_kit = (SELECT id_kit FROM rida.cat_kit WHERE codigo = 'KAH-DEP-SCZ-INUND-FAM');

INSERT INTO rida.cat_kit_detalle (id_kit, id_articulo, cantidad_base, unidad_base, unidad, condicion, activo)
SELECT k.id_kit, a.id_articulo, v.cantidad_base, v.unidad_base, v.unidad, v.condicion, TRUE
FROM rida.cat_kit k
CROSS JOIN (VALUES  ('AGU-001', 2.000::numeric, 'POR_FAMILIA', 'par', 'TODOS'),
  ('AGU-002', 2.000::numeric, 'POR_FAMILIA', 'unidad', 'TODOS'),
  ('CAM-001', 2.000::numeric, 'POR_FAMILIA', 'unidad', 'TODOS'),
  ('HIG-001', 2.000::numeric, 'POR_FAMILIA', 'caja', 'TODOS'),
  ('REF-001', 1.000::numeric, 'POR_FAMILIA', 'unidad', 'TODOS')) AS v(art_codigo, cantidad_base, unidad_base, unidad, condicion)
JOIN rida.cat_articulo a ON a.codigo = v.art_codigo
WHERE k.codigo = 'KAH-DEP-SCZ-INUND-FAM';

-- KAH-MUN-70101-ALIM-FAM (MUNICIPAL / POR_FAMILIA)
INSERT INTO rida.cat_kit (codigo, nombre, id_categoria_ayuda, objetivo, version, base_normativa, activo,
                          alcance, id_municipio, id_departamento, id_zona, id_tipo_evento, prioridad_resolucion)
VALUES (
  'KAH-MUN-70101-ALIM-FAM',
  'Kit alimentario familiar (Santa Cruz de la Sierra)',
  (SELECT id_categoria_ayuda FROM rida.cat_categoria_ayuda WHERE codigo = 'ALIMENTOS'),
  'POR_FAMILIA',
  1,
  'Canasta básica familiar - GAM Santa Cruz de la Sierra',
  TRUE,
  'MUNICIPAL',
  70101, NULL, NULL, NULL,
  10
)
ON CONFLICT (codigo) DO UPDATE SET
  nombre = EXCLUDED.nombre,
  id_categoria_ayuda = EXCLUDED.id_categoria_ayuda,
  objetivo = EXCLUDED.objetivo,
  version = EXCLUDED.version,
  base_normativa = EXCLUDED.base_normativa,
  activo = EXCLUDED.activo,
  alcance = EXCLUDED.alcance,
  id_municipio = EXCLUDED.id_municipio,
  id_departamento = EXCLUDED.id_departamento,
  id_zona = EXCLUDED.id_zona,
  id_tipo_evento = EXCLUDED.id_tipo_evento,
  prioridad_resolucion = EXCLUDED.prioridad_resolucion,
  fecha_modificacion = NOW();

DELETE FROM rida.cat_kit_detalle
WHERE id_kit = (SELECT id_kit FROM rida.cat_kit WHERE codigo = 'KAH-MUN-70101-ALIM-FAM');

INSERT INTO rida.cat_kit_detalle (id_kit, id_articulo, cantidad_base, unidad_base, unidad, condicion, activo)
SELECT k.id_kit, a.id_articulo, v.cantidad_base, v.unidad_base, v.unidad, v.condicion, TRUE
FROM rida.cat_kit k
CROSS JOIN (VALUES  ('ALM-002', 6.000::numeric, 'POR_FAMILIA', 'kg', 'TODOS'),
  ('ALM-003', 5.000::numeric, 'POR_FAMILIA', 'kg', 'TODOS'),
  ('ALM-004', 10.000::numeric, 'POR_FAMILIA', 'kg', 'TODOS'),
  ('ALM-005', 3.000::numeric, 'POR_FAMILIA', 'kg', 'TODOS'),
  ('TEST001', 1.000::numeric, 'POR_FAMILIA', 'kit', 'TODOS')) AS v(art_codigo, cantidad_base, unidad_base, unidad, condicion)
JOIN rida.cat_articulo a ON a.codigo = v.art_codigo
WHERE k.codigo = 'KAH-MUN-70101-ALIM-FAM';

-- KAH-MUN-70101-HIG-FAM (MUNICIPAL / POR_FAMILIA)
INSERT INTO rida.cat_kit (codigo, nombre, id_categoria_ayuda, objetivo, version, base_normativa, activo,
                          alcance, id_municipio, id_departamento, id_zona, id_tipo_evento, prioridad_resolucion)
VALUES (
  'KAH-MUN-70101-HIG-FAM',
  'Kit higiene y agua segura familiar (Santa Cruz de la Sierra)',
  (SELECT id_categoria_ayuda FROM rida.cat_categoria_ayuda WHERE codigo = 'ARTICULOS_HIGIENE'),
  'POR_FAMILIA',
  1,
  'Higiene + potabilización (riesgo hídrico) - GAM SCZ',
  TRUE,
  'MUNICIPAL',
  70101, NULL, NULL, NULL,
  10
)
ON CONFLICT (codigo) DO UPDATE SET
  nombre = EXCLUDED.nombre,
  id_categoria_ayuda = EXCLUDED.id_categoria_ayuda,
  objetivo = EXCLUDED.objetivo,
  version = EXCLUDED.version,
  base_normativa = EXCLUDED.base_normativa,
  activo = EXCLUDED.activo,
  alcance = EXCLUDED.alcance,
  id_municipio = EXCLUDED.id_municipio,
  id_departamento = EXCLUDED.id_departamento,
  id_zona = EXCLUDED.id_zona,
  id_tipo_evento = EXCLUDED.id_tipo_evento,
  prioridad_resolucion = EXCLUDED.prioridad_resolucion,
  fecha_modificacion = NOW();

DELETE FROM rida.cat_kit_detalle
WHERE id_kit = (SELECT id_kit FROM rida.cat_kit WHERE codigo = 'KAH-MUN-70101-HIG-FAM');

INSERT INTO rida.cat_kit_detalle (id_kit, id_articulo, cantidad_base, unidad_base, unidad, condicion, activo)
SELECT k.id_kit, a.id_articulo, v.cantidad_base, v.unidad_base, v.unidad, v.condicion, TRUE
FROM rida.cat_kit k
CROSS JOIN (VALUES  ('HIG-001', 2.000::numeric, 'POR_FAMILIA', 'caja', 'TODOS'),
  ('HIG-002', 1.000::numeric, 'POR_FAMILIA', 'kit', 'TODOS'),
  ('HIG-003', 1.000::numeric, 'POR_FAMILIA', 'kit', 'TODOS')) AS v(art_codigo, cantidad_base, unidad_base, unidad, condicion)
JOIN rida.cat_articulo a ON a.codigo = v.art_codigo
WHERE k.codigo = 'KAH-MUN-70101-HIG-FAM';

-- KAH-MUN-70101-LLUVIA-PER (MUNICIPAL / POR_PERSONA)
INSERT INTO rida.cat_kit (codigo, nombre, id_categoria_ayuda, objetivo, version, base_normativa, activo,
                          alcance, id_municipio, id_departamento, id_zona, id_tipo_evento, prioridad_resolucion)
VALUES (
  'KAH-MUN-70101-LLUVIA-PER',
  'Kit lluvia por persona (Santa Cruz de la Sierra)',
  (SELECT id_categoria_ayuda FROM rida.cat_categoria_ayuda WHERE codigo = 'ROPA_AGUA'),
  'POR_PERSONA',
  1,
  'Protección lluvia inundación - por persona',
  TRUE,
  'MUNICIPAL',
  70101, NULL, NULL, NULL,
  10
)
ON CONFLICT (codigo) DO UPDATE SET
  nombre = EXCLUDED.nombre,
  id_categoria_ayuda = EXCLUDED.id_categoria_ayuda,
  objetivo = EXCLUDED.objetivo,
  version = EXCLUDED.version,
  base_normativa = EXCLUDED.base_normativa,
  activo = EXCLUDED.activo,
  alcance = EXCLUDED.alcance,
  id_municipio = EXCLUDED.id_municipio,
  id_departamento = EXCLUDED.id_departamento,
  id_zona = EXCLUDED.id_zona,
  id_tipo_evento = EXCLUDED.id_tipo_evento,
  prioridad_resolucion = EXCLUDED.prioridad_resolucion,
  fecha_modificacion = NOW();

DELETE FROM rida.cat_kit_detalle
WHERE id_kit = (SELECT id_kit FROM rida.cat_kit WHERE codigo = 'KAH-MUN-70101-LLUVIA-PER');

INSERT INTO rida.cat_kit_detalle (id_kit, id_articulo, cantidad_base, unidad_base, unidad, condicion, activo)
SELECT k.id_kit, a.id_articulo, v.cantidad_base, v.unidad_base, v.unidad, v.condicion, TRUE
FROM rida.cat_kit k
CROSS JOIN (VALUES  ('AGU-001', 1.000::numeric, 'POR_PERSONA', 'par', 'TODOS'),
  ('AGU-002', 1.000::numeric, 'POR_PERSONA', 'unidad', 'TODOS')) AS v(art_codigo, cantidad_base, unidad_base, unidad, condicion)
JOIN rida.cat_articulo a ON a.codigo = v.art_codigo
WHERE k.codigo = 'KAH-MUN-70101-LLUVIA-PER';

-- KAH-MUN-70101-NNA05-PER (MUNICIPAL / POR_PERSONA)
INSERT INTO rida.cat_kit (codigo, nombre, id_categoria_ayuda, objetivo, version, base_normativa, activo,
                          alcance, id_municipio, id_departamento, id_zona, id_tipo_evento, prioridad_resolucion)
VALUES (
  'KAH-MUN-70101-NNA05-PER',
  'Kit higiene NNA 0-5 (Santa Cruz de la Sierra)',
  (SELECT id_categoria_ayuda FROM rida.cat_categoria_ayuda WHERE codigo = 'ARTICULOS_HIGIENE'),
  'POR_PERSONA',
  1,
  'Vulnerable NNA 0-5 - GAM SCZ',
  TRUE,
  'MUNICIPAL',
  70101, NULL, NULL, NULL,
  10
)
ON CONFLICT (codigo) DO UPDATE SET
  nombre = EXCLUDED.nombre,
  id_categoria_ayuda = EXCLUDED.id_categoria_ayuda,
  objetivo = EXCLUDED.objetivo,
  version = EXCLUDED.version,
  base_normativa = EXCLUDED.base_normativa,
  activo = EXCLUDED.activo,
  alcance = EXCLUDED.alcance,
  id_municipio = EXCLUDED.id_municipio,
  id_departamento = EXCLUDED.id_departamento,
  id_zona = EXCLUDED.id_zona,
  id_tipo_evento = EXCLUDED.id_tipo_evento,
  prioridad_resolucion = EXCLUDED.prioridad_resolucion,
  fecha_modificacion = NOW();

DELETE FROM rida.cat_kit_detalle
WHERE id_kit = (SELECT id_kit FROM rida.cat_kit WHERE codigo = 'KAH-MUN-70101-NNA05-PER');

INSERT INTO rida.cat_kit_detalle (id_kit, id_articulo, cantidad_base, unidad_base, unidad, condicion, activo)
SELECT k.id_kit, a.id_articulo, v.cantidad_base, v.unidad_base, v.unidad, v.condicion, TRUE
FROM rida.cat_kit k
CROSS JOIN (VALUES  ('HIG-002', 1.000::numeric, 'POR_PERSONA', 'kit', 'NNA_0_5')) AS v(art_codigo, cantidad_base, unidad_base, unidad, condicion)
JOIN rida.cat_articulo a ON a.codigo = v.art_codigo
WHERE k.codigo = 'KAH-MUN-70101-NNA05-PER';

-- KAH-MUN-70101-VULN-PER (MUNICIPAL / POR_PERSONA)
INSERT INTO rida.cat_kit (codigo, nombre, id_categoria_ayuda, objetivo, version, base_normativa, activo,
                          alcance, id_municipio, id_departamento, id_zona, id_tipo_evento, prioridad_resolucion)
VALUES (
  'KAH-MUN-70101-VULN-PER',
  'Kit apoyo vulnerable por persona (Santa Cruz de la Sierra)',
  (SELECT id_categoria_ayuda FROM rida.cat_categoria_ayuda WHERE codigo = 'ALIMENTOS'),
  'POR_PERSONA',
  1,
  'Vulnerables (gestante/lactante/adulto mayor/discapacidad) - Ley 602',
  TRUE,
  'MUNICIPAL',
  70101, NULL, NULL, NULL,
  10
)
ON CONFLICT (codigo) DO UPDATE SET
  nombre = EXCLUDED.nombre,
  id_categoria_ayuda = EXCLUDED.id_categoria_ayuda,
  objetivo = EXCLUDED.objetivo,
  version = EXCLUDED.version,
  base_normativa = EXCLUDED.base_normativa,
  activo = EXCLUDED.activo,
  alcance = EXCLUDED.alcance,
  id_municipio = EXCLUDED.id_municipio,
  id_departamento = EXCLUDED.id_departamento,
  id_zona = EXCLUDED.id_zona,
  id_tipo_evento = EXCLUDED.id_tipo_evento,
  prioridad_resolucion = EXCLUDED.prioridad_resolucion,
  fecha_modificacion = NOW();

DELETE FROM rida.cat_kit_detalle
WHERE id_kit = (SELECT id_kit FROM rida.cat_kit WHERE codigo = 'KAH-MUN-70101-VULN-PER');

INSERT INTO rida.cat_kit_detalle (id_kit, id_articulo, cantidad_base, unidad_base, unidad, condicion, activo)
SELECT k.id_kit, a.id_articulo, v.cantidad_base, v.unidad_base, v.unidad, v.condicion, TRUE
FROM rida.cat_kit k
CROSS JOIN (VALUES  ('ALM-003', 1.000::numeric, 'POR_PERSONA', 'kg', 'GESTANTE'),
  ('ALM-004', 2.000::numeric, 'POR_PERSONA', 'kg', 'GESTANTE'),
  ('ALM-004', 2.000::numeric, 'POR_PERSONA', 'kg', 'LACTANTE'),
  ('ALM-005', 1.000::numeric, 'POR_PERSONA', 'kg', 'LACTANTE'),
  ('CAM-003', 1.000::numeric, 'POR_PERSONA', 'unidad', 'ADULTO_MAYOR'),
  ('HIG-002', 1.000::numeric, 'POR_PERSONA', 'kit', 'DISCAPACIDAD')) AS v(art_codigo, cantidad_base, unidad_base, unidad, condicion)
JOIN rida.cat_articulo a ON a.codigo = v.art_codigo
WHERE k.codigo = 'KAH-MUN-70101-VULN-PER';

-- KAH-NAC-ABRIGO-PER (NACIONAL / POR_PERSONA)
INSERT INTO rida.cat_kit (codigo, nombre, id_categoria_ayuda, objetivo, version, base_normativa, activo,
                          alcance, id_municipio, id_departamento, id_zona, id_tipo_evento, prioridad_resolucion)
VALUES (
  'KAH-NAC-ABRIGO-PER',
  'Kit abrigo por persona (nacional)',
  (SELECT id_categoria_ayuda FROM rida.cat_categoria_ayuda WHERE codigo = 'ROPA_CAMA'),
  'POR_PERSONA',
  1,
  'Abrigo individual - población general',
  TRUE,
  'NACIONAL',
  NULL, NULL, NULL, NULL,
  100
)
ON CONFLICT (codigo) DO UPDATE SET
  nombre = EXCLUDED.nombre,
  id_categoria_ayuda = EXCLUDED.id_categoria_ayuda,
  objetivo = EXCLUDED.objetivo,
  version = EXCLUDED.version,
  base_normativa = EXCLUDED.base_normativa,
  activo = EXCLUDED.activo,
  alcance = EXCLUDED.alcance,
  id_municipio = EXCLUDED.id_municipio,
  id_departamento = EXCLUDED.id_departamento,
  id_zona = EXCLUDED.id_zona,
  id_tipo_evento = EXCLUDED.id_tipo_evento,
  prioridad_resolucion = EXCLUDED.prioridad_resolucion,
  fecha_modificacion = NOW();

DELETE FROM rida.cat_kit_detalle
WHERE id_kit = (SELECT id_kit FROM rida.cat_kit WHERE codigo = 'KAH-NAC-ABRIGO-PER');

INSERT INTO rida.cat_kit_detalle (id_kit, id_articulo, cantidad_base, unidad_base, unidad, condicion, activo)
SELECT k.id_kit, a.id_articulo, v.cantidad_base, v.unidad_base, v.unidad, v.condicion, TRUE
FROM rida.cat_kit k
CROSS JOIN (VALUES  ('CAM-003', 1.000::numeric, 'POR_PERSONA', 'unidad', 'TODOS')) AS v(art_codigo, cantidad_base, unidad_base, unidad, condicion)
JOIN rida.cat_articulo a ON a.codigo = v.art_codigo
WHERE k.codigo = 'KAH-NAC-ABRIGO-PER';

-- KAH-NAC-ADULMAYOR-PER (NACIONAL / POR_PERSONA)
INSERT INTO rida.cat_kit (codigo, nombre, id_categoria_ayuda, objetivo, version, base_normativa, activo,
                          alcance, id_municipio, id_departamento, id_zona, id_tipo_evento, prioridad_resolucion)
VALUES (
  'KAH-NAC-ADULMAYOR-PER',
  'Kit abrigo adulto mayor (nacional)',
  (SELECT id_categoria_ayuda FROM rida.cat_categoria_ayuda WHERE codigo = 'ROPA_CAMA'),
  'POR_PERSONA',
  1,
  'Atención vulnerable adulto mayor - Ley 602 art.5',
  TRUE,
  'NACIONAL',
  NULL, NULL, NULL, NULL,
  90
)
ON CONFLICT (codigo) DO UPDATE SET
  nombre = EXCLUDED.nombre,
  id_categoria_ayuda = EXCLUDED.id_categoria_ayuda,
  objetivo = EXCLUDED.objetivo,
  version = EXCLUDED.version,
  base_normativa = EXCLUDED.base_normativa,
  activo = EXCLUDED.activo,
  alcance = EXCLUDED.alcance,
  id_municipio = EXCLUDED.id_municipio,
  id_departamento = EXCLUDED.id_departamento,
  id_zona = EXCLUDED.id_zona,
  id_tipo_evento = EXCLUDED.id_tipo_evento,
  prioridad_resolucion = EXCLUDED.prioridad_resolucion,
  fecha_modificacion = NOW();

DELETE FROM rida.cat_kit_detalle
WHERE id_kit = (SELECT id_kit FROM rida.cat_kit WHERE codigo = 'KAH-NAC-ADULMAYOR-PER');

INSERT INTO rida.cat_kit_detalle (id_kit, id_articulo, cantidad_base, unidad_base, unidad, condicion, activo)
SELECT k.id_kit, a.id_articulo, v.cantidad_base, v.unidad_base, v.unidad, v.condicion, TRUE
FROM rida.cat_kit k
CROSS JOIN (VALUES  ('CAM-002', 1.000::numeric, 'POR_PERSONA', 'unidad', 'ADULTO_MAYOR'),
  ('CAM-003', 1.000::numeric, 'POR_PERSONA', 'unidad', 'ADULTO_MAYOR')) AS v(art_codigo, cantidad_base, unidad_base, unidad, condicion)
JOIN rida.cat_articulo a ON a.codigo = v.art_codigo
WHERE k.codigo = 'KAH-NAC-ADULMAYOR-PER';

-- KAH-NAC-ALIM-FAM (NACIONAL / POR_FAMILIA)
INSERT INTO rida.cat_kit (codigo, nombre, id_categoria_ayuda, objetivo, version, base_normativa, activo,
                          alcance, id_municipio, id_departamento, id_zona, id_tipo_evento, prioridad_resolucion)
VALUES (
  'KAH-NAC-ALIM-FAM',
  'Kit alimentario familiar (nacional)',
  (SELECT id_categoria_ayuda FROM rida.cat_categoria_ayuda WHERE codigo = 'ALIMENTOS'),
  'POR_FAMILIA',
  1,
  'Canasta básica familiar - referencia VIDECI/DS 2342',
  TRUE,
  'NACIONAL',
  NULL, NULL, NULL, NULL,
  100
)
ON CONFLICT (codigo) DO UPDATE SET
  nombre = EXCLUDED.nombre,
  id_categoria_ayuda = EXCLUDED.id_categoria_ayuda,
  objetivo = EXCLUDED.objetivo,
  version = EXCLUDED.version,
  base_normativa = EXCLUDED.base_normativa,
  activo = EXCLUDED.activo,
  alcance = EXCLUDED.alcance,
  id_municipio = EXCLUDED.id_municipio,
  id_departamento = EXCLUDED.id_departamento,
  id_zona = EXCLUDED.id_zona,
  id_tipo_evento = EXCLUDED.id_tipo_evento,
  prioridad_resolucion = EXCLUDED.prioridad_resolucion,
  fecha_modificacion = NOW();

DELETE FROM rida.cat_kit_detalle
WHERE id_kit = (SELECT id_kit FROM rida.cat_kit WHERE codigo = 'KAH-NAC-ALIM-FAM');

INSERT INTO rida.cat_kit_detalle (id_kit, id_articulo, cantidad_base, unidad_base, unidad, condicion, activo)
SELECT k.id_kit, a.id_articulo, v.cantidad_base, v.unidad_base, v.unidad, v.condicion, TRUE
FROM rida.cat_kit k
CROSS JOIN (VALUES  ('ALM-002', 6.000::numeric, 'POR_FAMILIA', 'kg', 'TODOS'),
  ('ALM-003', 5.000::numeric, 'POR_FAMILIA', 'kg', 'TODOS'),
  ('ALM-004', 10.000::numeric, 'POR_FAMILIA', 'kg', 'TODOS'),
  ('ALM-005', 3.000::numeric, 'POR_FAMILIA', 'kg', 'TODOS'),
  ('TEST001', 1.000::numeric, 'POR_FAMILIA', 'kit', 'TODOS')) AS v(art_codigo, cantidad_base, unidad_base, unidad, condicion)
JOIN rida.cat_articulo a ON a.codigo = v.art_codigo
WHERE k.codigo = 'KAH-NAC-ALIM-FAM';

-- KAH-NAC-COC-FAM (NACIONAL / POR_FAMILIA)
INSERT INTO rida.cat_kit (codigo, nombre, id_categoria_ayuda, objetivo, version, base_normativa, activo,
                          alcance, id_municipio, id_departamento, id_zona, id_tipo_evento, prioridad_resolucion)
VALUES (
  'KAH-NAC-COC-FAM',
  'Kit cocina familiar (nacional)',
  (SELECT id_categoria_ayuda FROM rida.cat_categoria_ayuda WHERE codigo = 'ARTICULOS_COCINA'),
  'POR_FAMILIA',
  1,
  'Menaje básico de cocina - núcleo familiar',
  TRUE,
  'NACIONAL',
  NULL, NULL, NULL, NULL,
  100
)
ON CONFLICT (codigo) DO UPDATE SET
  nombre = EXCLUDED.nombre,
  id_categoria_ayuda = EXCLUDED.id_categoria_ayuda,
  objetivo = EXCLUDED.objetivo,
  version = EXCLUDED.version,
  base_normativa = EXCLUDED.base_normativa,
  activo = EXCLUDED.activo,
  alcance = EXCLUDED.alcance,
  id_municipio = EXCLUDED.id_municipio,
  id_departamento = EXCLUDED.id_departamento,
  id_zona = EXCLUDED.id_zona,
  id_tipo_evento = EXCLUDED.id_tipo_evento,
  prioridad_resolucion = EXCLUDED.prioridad_resolucion,
  fecha_modificacion = NOW();

DELETE FROM rida.cat_kit_detalle
WHERE id_kit = (SELECT id_kit FROM rida.cat_kit WHERE codigo = 'KAH-NAC-COC-FAM');

INSERT INTO rida.cat_kit_detalle (id_kit, id_articulo, cantidad_base, unidad_base, unidad, condicion, activo)
SELECT k.id_kit, a.id_articulo, v.cantidad_base, v.unidad_base, v.unidad, v.condicion, TRUE
FROM rida.cat_kit k
CROSS JOIN (VALUES  ('COC-001', 1.000::numeric, 'POR_FAMILIA', 'kit', 'TODOS')) AS v(art_codigo, cantidad_base, unidad_base, unidad, condicion)
JOIN rida.cat_articulo a ON a.codigo = v.art_codigo
WHERE k.codigo = 'KAH-NAC-COC-FAM';

-- KAH-NAC-DISCAP-PER (NACIONAL / POR_PERSONA)
INSERT INTO rida.cat_kit (codigo, nombre, id_categoria_ayuda, objetivo, version, base_normativa, activo,
                          alcance, id_municipio, id_departamento, id_zona, id_tipo_evento, prioridad_resolucion)
VALUES (
  'KAH-NAC-DISCAP-PER',
  'Kit apoyo persona con discapacidad (nacional)',
  (SELECT id_categoria_ayuda FROM rida.cat_categoria_ayuda WHERE codigo = 'ARTICULOS_HIGIENE'),
  'POR_PERSONA',
  1,
  'Atención vulnerable discapacidad - Ley 602 art.5',
  TRUE,
  'NACIONAL',
  NULL, NULL, NULL, NULL,
  90
)
ON CONFLICT (codigo) DO UPDATE SET
  nombre = EXCLUDED.nombre,
  id_categoria_ayuda = EXCLUDED.id_categoria_ayuda,
  objetivo = EXCLUDED.objetivo,
  version = EXCLUDED.version,
  base_normativa = EXCLUDED.base_normativa,
  activo = EXCLUDED.activo,
  alcance = EXCLUDED.alcance,
  id_municipio = EXCLUDED.id_municipio,
  id_departamento = EXCLUDED.id_departamento,
  id_zona = EXCLUDED.id_zona,
  id_tipo_evento = EXCLUDED.id_tipo_evento,
  prioridad_resolucion = EXCLUDED.prioridad_resolucion,
  fecha_modificacion = NOW();

DELETE FROM rida.cat_kit_detalle
WHERE id_kit = (SELECT id_kit FROM rida.cat_kit WHERE codigo = 'KAH-NAC-DISCAP-PER');

INSERT INTO rida.cat_kit_detalle (id_kit, id_articulo, cantidad_base, unidad_base, unidad, condicion, activo)
SELECT k.id_kit, a.id_articulo, v.cantidad_base, v.unidad_base, v.unidad, v.condicion, TRUE
FROM rida.cat_kit k
CROSS JOIN (VALUES  ('CAM-003', 1.000::numeric, 'POR_PERSONA', 'unidad', 'DISCAPACIDAD'),
  ('HIG-002', 1.000::numeric, 'POR_PERSONA', 'kit', 'DISCAPACIDAD')) AS v(art_codigo, cantidad_base, unidad_base, unidad, condicion)
JOIN rida.cat_articulo a ON a.codigo = v.art_codigo
WHERE k.codigo = 'KAH-NAC-DISCAP-PER';

-- KAH-NAC-DORM-FAM (NACIONAL / POR_FAMILIA)
INSERT INTO rida.cat_kit (codigo, nombre, id_categoria_ayuda, objetivo, version, base_normativa, activo,
                          alcance, id_municipio, id_departamento, id_zona, id_tipo_evento, prioridad_resolucion)
VALUES (
  'KAH-NAC-DORM-FAM',
  'Kit dormitorio/abrigo familiar (nacional)',
  (SELECT id_categoria_ayuda FROM rida.cat_categoria_ayuda WHERE codigo = 'ROPA_CAMA'),
  'POR_FAMILIA',
  1,
  'Abrigo y descanso - núcleo familiar',
  TRUE,
  'NACIONAL',
  NULL, NULL, NULL, NULL,
  100
)
ON CONFLICT (codigo) DO UPDATE SET
  nombre = EXCLUDED.nombre,
  id_categoria_ayuda = EXCLUDED.id_categoria_ayuda,
  objetivo = EXCLUDED.objetivo,
  version = EXCLUDED.version,
  base_normativa = EXCLUDED.base_normativa,
  activo = EXCLUDED.activo,
  alcance = EXCLUDED.alcance,
  id_municipio = EXCLUDED.id_municipio,
  id_departamento = EXCLUDED.id_departamento,
  id_zona = EXCLUDED.id_zona,
  id_tipo_evento = EXCLUDED.id_tipo_evento,
  prioridad_resolucion = EXCLUDED.prioridad_resolucion,
  fecha_modificacion = NOW();

DELETE FROM rida.cat_kit_detalle
WHERE id_kit = (SELECT id_kit FROM rida.cat_kit WHERE codigo = 'KAH-NAC-DORM-FAM');

INSERT INTO rida.cat_kit_detalle (id_kit, id_articulo, cantidad_base, unidad_base, unidad, condicion, activo)
SELECT k.id_kit, a.id_articulo, v.cantidad_base, v.unidad_base, v.unidad, v.condicion, TRUE
FROM rida.cat_kit k
CROSS JOIN (VALUES  ('CAM-001', 1.000::numeric, 'POR_FAMILIA', 'unidad', 'TODOS'),
  ('CAM-002', 2.000::numeric, 'POR_FAMILIA', 'unidad', 'TODOS'),
  ('CAM-003', 2.000::numeric, 'POR_FAMILIA', 'unidad', 'TODOS')) AS v(art_codigo, cantidad_base, unidad_base, unidad, condicion)
JOIN rida.cat_articulo a ON a.codigo = v.art_codigo
WHERE k.codigo = 'KAH-NAC-DORM-FAM';

-- KAH-NAC-GESTANTE-PER (NACIONAL / POR_PERSONA)
INSERT INTO rida.cat_kit (codigo, nombre, id_categoria_ayuda, objetivo, version, base_normativa, activo,
                          alcance, id_municipio, id_departamento, id_zona, id_tipo_evento, prioridad_resolucion)
VALUES (
  'KAH-NAC-GESTANTE-PER',
  'Kit suplementario gestante (nacional)',
  (SELECT id_categoria_ayuda FROM rida.cat_categoria_ayuda WHERE codigo = 'ALIMENTOS'),
  'POR_PERSONA',
  1,
  'Atención vulnerable gestante - Ley 602 art.5',
  TRUE,
  'NACIONAL',
  NULL, NULL, NULL, NULL,
  90
)
ON CONFLICT (codigo) DO UPDATE SET
  nombre = EXCLUDED.nombre,
  id_categoria_ayuda = EXCLUDED.id_categoria_ayuda,
  objetivo = EXCLUDED.objetivo,
  version = EXCLUDED.version,
  base_normativa = EXCLUDED.base_normativa,
  activo = EXCLUDED.activo,
  alcance = EXCLUDED.alcance,
  id_municipio = EXCLUDED.id_municipio,
  id_departamento = EXCLUDED.id_departamento,
  id_zona = EXCLUDED.id_zona,
  id_tipo_evento = EXCLUDED.id_tipo_evento,
  prioridad_resolucion = EXCLUDED.prioridad_resolucion,
  fecha_modificacion = NOW();

DELETE FROM rida.cat_kit_detalle
WHERE id_kit = (SELECT id_kit FROM rida.cat_kit WHERE codigo = 'KAH-NAC-GESTANTE-PER');

INSERT INTO rida.cat_kit_detalle (id_kit, id_articulo, cantidad_base, unidad_base, unidad, condicion, activo)
SELECT k.id_kit, a.id_articulo, v.cantidad_base, v.unidad_base, v.unidad, v.condicion, TRUE
FROM rida.cat_kit k
CROSS JOIN (VALUES  ('ALM-003', 1.000::numeric, 'POR_PERSONA', 'kg', 'GESTANTE'),
  ('ALM-004', 2.000::numeric, 'POR_PERSONA', 'kg', 'GESTANTE'),
  ('ALM-005', 1.000::numeric, 'POR_PERSONA', 'kg', 'GESTANTE')) AS v(art_codigo, cantidad_base, unidad_base, unidad, condicion)
JOIN rida.cat_articulo a ON a.codigo = v.art_codigo
WHERE k.codigo = 'KAH-NAC-GESTANTE-PER';

-- KAH-NAC-HIG-FAM (NACIONAL / POR_FAMILIA)
INSERT INTO rida.cat_kit (codigo, nombre, id_categoria_ayuda, objetivo, version, base_normativa, activo,
                          alcance, id_municipio, id_departamento, id_zona, id_tipo_evento, prioridad_resolucion)
VALUES (
  'KAH-NAC-HIG-FAM',
  'Kit higiene y limpieza familiar (nacional)',
  (SELECT id_categoria_ayuda FROM rida.cat_categoria_ayuda WHERE codigo = 'ARTICULOS_HIGIENE'),
  'POR_FAMILIA',
  1,
  'Higiene y potabilización - núcleo familiar',
  TRUE,
  'NACIONAL',
  NULL, NULL, NULL, NULL,
  100
)
ON CONFLICT (codigo) DO UPDATE SET
  nombre = EXCLUDED.nombre,
  id_categoria_ayuda = EXCLUDED.id_categoria_ayuda,
  objetivo = EXCLUDED.objetivo,
  version = EXCLUDED.version,
  base_normativa = EXCLUDED.base_normativa,
  activo = EXCLUDED.activo,
  alcance = EXCLUDED.alcance,
  id_municipio = EXCLUDED.id_municipio,
  id_departamento = EXCLUDED.id_departamento,
  id_zona = EXCLUDED.id_zona,
  id_tipo_evento = EXCLUDED.id_tipo_evento,
  prioridad_resolucion = EXCLUDED.prioridad_resolucion,
  fecha_modificacion = NOW();

DELETE FROM rida.cat_kit_detalle
WHERE id_kit = (SELECT id_kit FROM rida.cat_kit WHERE codigo = 'KAH-NAC-HIG-FAM');

INSERT INTO rida.cat_kit_detalle (id_kit, id_articulo, cantidad_base, unidad_base, unidad, condicion, activo)
SELECT k.id_kit, a.id_articulo, v.cantidad_base, v.unidad_base, v.unidad, v.condicion, TRUE
FROM rida.cat_kit k
CROSS JOIN (VALUES  ('HIG-001', 1.000::numeric, 'POR_FAMILIA', 'caja', 'TODOS'),
  ('HIG-002', 1.000::numeric, 'POR_FAMILIA', 'kit', 'TODOS'),
  ('HIG-003', 1.000::numeric, 'POR_FAMILIA', 'kit', 'TODOS')) AS v(art_codigo, cantidad_base, unidad_base, unidad, condicion)
JOIN rida.cat_articulo a ON a.codigo = v.art_codigo
WHERE k.codigo = 'KAH-NAC-HIG-FAM';

-- KAH-NAC-LACTANTE-PER (NACIONAL / POR_PERSONA)
INSERT INTO rida.cat_kit (codigo, nombre, id_categoria_ayuda, objetivo, version, base_normativa, activo,
                          alcance, id_municipio, id_departamento, id_zona, id_tipo_evento, prioridad_resolucion)
VALUES (
  'KAH-NAC-LACTANTE-PER',
  'Kit suplementario lactante (nacional)',
  (SELECT id_categoria_ayuda FROM rida.cat_categoria_ayuda WHERE codigo = 'ALIMENTOS'),
  'POR_PERSONA',
  1,
  'Atención vulnerable lactante - Ley 602 art.5',
  TRUE,
  'NACIONAL',
  NULL, NULL, NULL, NULL,
  90
)
ON CONFLICT (codigo) DO UPDATE SET
  nombre = EXCLUDED.nombre,
  id_categoria_ayuda = EXCLUDED.id_categoria_ayuda,
  objetivo = EXCLUDED.objetivo,
  version = EXCLUDED.version,
  base_normativa = EXCLUDED.base_normativa,
  activo = EXCLUDED.activo,
  alcance = EXCLUDED.alcance,
  id_municipio = EXCLUDED.id_municipio,
  id_departamento = EXCLUDED.id_departamento,
  id_zona = EXCLUDED.id_zona,
  id_tipo_evento = EXCLUDED.id_tipo_evento,
  prioridad_resolucion = EXCLUDED.prioridad_resolucion,
  fecha_modificacion = NOW();

DELETE FROM rida.cat_kit_detalle
WHERE id_kit = (SELECT id_kit FROM rida.cat_kit WHERE codigo = 'KAH-NAC-LACTANTE-PER');

INSERT INTO rida.cat_kit_detalle (id_kit, id_articulo, cantidad_base, unidad_base, unidad, condicion, activo)
SELECT k.id_kit, a.id_articulo, v.cantidad_base, v.unidad_base, v.unidad, v.condicion, TRUE
FROM rida.cat_kit k
CROSS JOIN (VALUES  ('ALM-003', 1.000::numeric, 'POR_PERSONA', 'kg', 'LACTANTE'),
  ('ALM-004', 2.000::numeric, 'POR_PERSONA', 'kg', 'LACTANTE'),
  ('ALM-005', 1.000::numeric, 'POR_PERSONA', 'kg', 'LACTANTE')) AS v(art_codigo, cantidad_base, unidad_base, unidad, condicion)
JOIN rida.cat_articulo a ON a.codigo = v.art_codigo
WHERE k.codigo = 'KAH-NAC-LACTANTE-PER';

-- KAH-NAC-LLUVIA-PER (NACIONAL / POR_PERSONA)
INSERT INTO rida.cat_kit (codigo, nombre, id_categoria_ayuda, objetivo, version, base_normativa, activo,
                          alcance, id_municipio, id_departamento, id_zona, id_tipo_evento, prioridad_resolucion)
VALUES (
  'KAH-NAC-LLUVIA-PER',
  'Kit lluvia por persona (nacional)',
  (SELECT id_categoria_ayuda FROM rida.cat_categoria_ayuda WHERE codigo = 'ROPA_AGUA'),
  'POR_PERSONA',
  1,
  'Protección lluvia - población general',
  TRUE,
  'NACIONAL',
  NULL, NULL, NULL, NULL,
  100
)
ON CONFLICT (codigo) DO UPDATE SET
  nombre = EXCLUDED.nombre,
  id_categoria_ayuda = EXCLUDED.id_categoria_ayuda,
  objetivo = EXCLUDED.objetivo,
  version = EXCLUDED.version,
  base_normativa = EXCLUDED.base_normativa,
  activo = EXCLUDED.activo,
  alcance = EXCLUDED.alcance,
  id_municipio = EXCLUDED.id_municipio,
  id_departamento = EXCLUDED.id_departamento,
  id_zona = EXCLUDED.id_zona,
  id_tipo_evento = EXCLUDED.id_tipo_evento,
  prioridad_resolucion = EXCLUDED.prioridad_resolucion,
  fecha_modificacion = NOW();

DELETE FROM rida.cat_kit_detalle
WHERE id_kit = (SELECT id_kit FROM rida.cat_kit WHERE codigo = 'KAH-NAC-LLUVIA-PER');

INSERT INTO rida.cat_kit_detalle (id_kit, id_articulo, cantidad_base, unidad_base, unidad, condicion, activo)
SELECT k.id_kit, a.id_articulo, v.cantidad_base, v.unidad_base, v.unidad, v.condicion, TRUE
FROM rida.cat_kit k
CROSS JOIN (VALUES  ('AGU-001', 1.000::numeric, 'POR_PERSONA', 'par', 'TODOS'),
  ('AGU-002', 1.000::numeric, 'POR_PERSONA', 'unidad', 'TODOS')) AS v(art_codigo, cantidad_base, unidad_base, unidad, condicion)
JOIN rida.cat_articulo a ON a.codigo = v.art_codigo
WHERE k.codigo = 'KAH-NAC-LLUVIA-PER';

-- KAH-NAC-NNA05-PER (NACIONAL / POR_PERSONA)
INSERT INTO rida.cat_kit (codigo, nombre, id_categoria_ayuda, objetivo, version, base_normativa, activo,
                          alcance, id_municipio, id_departamento, id_zona, id_tipo_evento, prioridad_resolucion)
VALUES (
  'KAH-NAC-NNA05-PER',
  'Kit higiene NNA 0-5 (nacional)',
  (SELECT id_categoria_ayuda FROM rida.cat_categoria_ayuda WHERE codigo = 'ARTICULOS_HIGIENE'),
  'POR_PERSONA',
  1,
  'Atención vulnerable NNA 0-5 - Ley 602 art.5',
  TRUE,
  'NACIONAL',
  NULL, NULL, NULL, NULL,
  90
)
ON CONFLICT (codigo) DO UPDATE SET
  nombre = EXCLUDED.nombre,
  id_categoria_ayuda = EXCLUDED.id_categoria_ayuda,
  objetivo = EXCLUDED.objetivo,
  version = EXCLUDED.version,
  base_normativa = EXCLUDED.base_normativa,
  activo = EXCLUDED.activo,
  alcance = EXCLUDED.alcance,
  id_municipio = EXCLUDED.id_municipio,
  id_departamento = EXCLUDED.id_departamento,
  id_zona = EXCLUDED.id_zona,
  id_tipo_evento = EXCLUDED.id_tipo_evento,
  prioridad_resolucion = EXCLUDED.prioridad_resolucion,
  fecha_modificacion = NOW();

DELETE FROM rida.cat_kit_detalle
WHERE id_kit = (SELECT id_kit FROM rida.cat_kit WHERE codigo = 'KAH-NAC-NNA05-PER');

INSERT INTO rida.cat_kit_detalle (id_kit, id_articulo, cantidad_base, unidad_base, unidad, condicion, activo)
SELECT k.id_kit, a.id_articulo, v.cantidad_base, v.unidad_base, v.unidad, v.condicion, TRUE
FROM rida.cat_kit k
CROSS JOIN (VALUES  ('HIG-002', 1.000::numeric, 'POR_PERSONA', 'kit', 'NNA_0_5')) AS v(art_codigo, cantidad_base, unidad_base, unidad, condicion)
JOIN rida.cat_articulo a ON a.codigo = v.art_codigo
WHERE k.codigo = 'KAH-NAC-NNA05-PER';

-- KAH-NAC-REF-FAM (NACIONAL / POR_FAMILIA)
INSERT INTO rida.cat_kit (codigo, nombre, id_categoria_ayuda, objetivo, version, base_normativa, activo,
                          alcance, id_municipio, id_departamento, id_zona, id_tipo_evento, prioridad_resolucion)
VALUES (
  'KAH-NAC-REF-FAM',
  'Kit refugio temporal familiar (nacional)',
  (SELECT id_categoria_ayuda FROM rida.cat_categoria_ayuda WHERE codigo = 'REF_VIVIENDA'),
  'POR_FAMILIA',
  1,
  'Refugio temporal - familia damnificada',
  TRUE,
  'NACIONAL',
  NULL, NULL, NULL, NULL,
  100
)
ON CONFLICT (codigo) DO UPDATE SET
  nombre = EXCLUDED.nombre,
  id_categoria_ayuda = EXCLUDED.id_categoria_ayuda,
  objetivo = EXCLUDED.objetivo,
  version = EXCLUDED.version,
  base_normativa = EXCLUDED.base_normativa,
  activo = EXCLUDED.activo,
  alcance = EXCLUDED.alcance,
  id_municipio = EXCLUDED.id_municipio,
  id_departamento = EXCLUDED.id_departamento,
  id_zona = EXCLUDED.id_zona,
  id_tipo_evento = EXCLUDED.id_tipo_evento,
  prioridad_resolucion = EXCLUDED.prioridad_resolucion,
  fecha_modificacion = NOW();

DELETE FROM rida.cat_kit_detalle
WHERE id_kit = (SELECT id_kit FROM rida.cat_kit WHERE codigo = 'KAH-NAC-REF-FAM');

INSERT INTO rida.cat_kit_detalle (id_kit, id_articulo, cantidad_base, unidad_base, unidad, condicion, activo)
SELECT k.id_kit, a.id_articulo, v.cantidad_base, v.unidad_base, v.unidad, v.condicion, TRUE
FROM rida.cat_kit k
CROSS JOIN (VALUES  ('REF-001', 1.000::numeric, 'POR_FAMILIA', 'unidad', 'TODOS')) AS v(art_codigo, cantidad_base, unidad_base, unidad, condicion)
JOIN rida.cat_articulo a ON a.codigo = v.art_codigo
WHERE k.codigo = 'KAH-NAC-REF-FAM';

-- KIT-SCZ-MUN (MUNICIPAL / POR_FAMILIA)
INSERT INTO rida.cat_kit (codigo, nombre, id_categoria_ayuda, objetivo, version, base_normativa, activo,
                          alcance, id_municipio, id_departamento, id_zona, id_tipo_evento, prioridad_resolucion)
VALUES (
  'KIT-SCZ-MUN',
  'Kit familiar inundación/riada (Santa Cruz)',
  (SELECT id_categoria_ayuda FROM rida.cat_categoria_ayuda WHERE codigo = 'REF_VIVIENDA'),
  'POR_FAMILIA',
  1,
  'Respuesta municipal primera fase - inundación/riada (zonas bajas)',
  TRUE,
  'MUNICIPAL',
  70101, NULL, NULL, NULL,
  10
)
ON CONFLICT (codigo) DO UPDATE SET
  nombre = EXCLUDED.nombre,
  id_categoria_ayuda = EXCLUDED.id_categoria_ayuda,
  objetivo = EXCLUDED.objetivo,
  version = EXCLUDED.version,
  base_normativa = EXCLUDED.base_normativa,
  activo = EXCLUDED.activo,
  alcance = EXCLUDED.alcance,
  id_municipio = EXCLUDED.id_municipio,
  id_departamento = EXCLUDED.id_departamento,
  id_zona = EXCLUDED.id_zona,
  id_tipo_evento = EXCLUDED.id_tipo_evento,
  prioridad_resolucion = EXCLUDED.prioridad_resolucion,
  fecha_modificacion = NOW();

DELETE FROM rida.cat_kit_detalle
WHERE id_kit = (SELECT id_kit FROM rida.cat_kit WHERE codigo = 'KIT-SCZ-MUN');

INSERT INTO rida.cat_kit_detalle (id_kit, id_articulo, cantidad_base, unidad_base, unidad, condicion, activo)
SELECT k.id_kit, a.id_articulo, v.cantidad_base, v.unidad_base, v.unidad, v.condicion, TRUE
FROM rida.cat_kit k
CROSS JOIN (VALUES  ('AGU-001', 2.000::numeric, 'POR_FAMILIA', 'par', 'TODOS'),
  ('AGU-002', 2.000::numeric, 'POR_FAMILIA', 'unidad', 'TODOS'),
  ('CAM-001', 2.000::numeric, 'POR_FAMILIA', 'unidad', 'TODOS'),
  ('HIG-001', 2.000::numeric, 'POR_FAMILIA', 'caja', 'TODOS'),
  ('HIG-002', 1.000::numeric, 'POR_FAMILIA', 'kit', 'TODOS'),
  ('REF-001', 1.000::numeric, 'POR_FAMILIA', 'unidad', 'TODOS')) AS v(art_codigo, cantidad_base, unidad_base, unidad, condicion)
JOIN rida.cat_articulo a ON a.codigo = v.art_codigo
WHERE k.codigo = 'KIT-SCZ-MUN';

-- KIT-TEST-ALM (NACIONAL / POR_PERSONA)
INSERT INTO rida.cat_kit (codigo, nombre, id_categoria_ayuda, objetivo, version, base_normativa, activo,
                          alcance, id_municipio, id_departamento, id_zona, id_tipo_evento, prioridad_resolucion)
VALUES (
  'KIT-TEST-ALM',
  'Kit alimentario básico por persona (nacional)',
  (SELECT id_categoria_ayuda FROM rida.cat_categoria_ayuda WHERE codigo = 'ALIMENTOS'),
  'POR_PERSONA',
  1,
  'Base operativa VIDECI/DS 2342 - complemento alimentario por persona',
  TRUE,
  'NACIONAL',
  NULL, NULL, NULL, NULL,
  100
)
ON CONFLICT (codigo) DO UPDATE SET
  nombre = EXCLUDED.nombre,
  id_categoria_ayuda = EXCLUDED.id_categoria_ayuda,
  objetivo = EXCLUDED.objetivo,
  version = EXCLUDED.version,
  base_normativa = EXCLUDED.base_normativa,
  activo = EXCLUDED.activo,
  alcance = EXCLUDED.alcance,
  id_municipio = EXCLUDED.id_municipio,
  id_departamento = EXCLUDED.id_departamento,
  id_zona = EXCLUDED.id_zona,
  id_tipo_evento = EXCLUDED.id_tipo_evento,
  prioridad_resolucion = EXCLUDED.prioridad_resolucion,
  fecha_modificacion = NOW();

DELETE FROM rida.cat_kit_detalle
WHERE id_kit = (SELECT id_kit FROM rida.cat_kit WHERE codigo = 'KIT-TEST-ALM');

INSERT INTO rida.cat_kit_detalle (id_kit, id_articulo, cantidad_base, unidad_base, unidad, condicion, activo)
SELECT k.id_kit, a.id_articulo, v.cantidad_base, v.unidad_base, v.unidad, v.condicion, TRUE
FROM rida.cat_kit k
CROSS JOIN (VALUES  ('ALM-002', 1.000::numeric, 'POR_PERSONA', 'kg', 'TODOS'),
  ('ALM-004', 2.000::numeric, 'POR_PERSONA', 'kg', 'TODOS'),
  ('ALM-005', 0.500::numeric, 'POR_PERSONA', 'kg', 'TODOS')) AS v(art_codigo, cantidad_base, unidad_base, unidad, condicion)
JOIN rida.cat_articulo a ON a.codigo = v.art_codigo
WHERE k.codigo = 'KIT-TEST-ALM';

COMMIT;

-- Verificación rápida:
-- SELECT codigo, alcance, objetivo, activo, (SELECT count(*) FROM rida.cat_kit_detalle d WHERE d.id_kit=k.id_kit) det
-- FROM rida.cat_kit k WHERE codigo LIKE 'KAH-%' OR codigo IN ('KIT-TEST-ALM','KIT-SCZ-MUN') ORDER BY alcance,codigo;
