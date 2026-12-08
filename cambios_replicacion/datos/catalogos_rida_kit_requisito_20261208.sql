-- Backup/dump de DATOS (catálogos modificados) - SINAGERSAT
-- Fecha: 2026-12-08
-- Alcance: rida.cat_kit, rida.cat_kit_detalle, rida.cat_requisito
-- Motivo: respaldo de catálogos modificados por v2.83.0 (Formulario RIDA en cat_requisito)
--         y v2.87.0 (kits reales en cat_kit/cat_kit_detalle). Ver handoffs:
--         cambios_replicacion/RIDA_solicitud_enviar_inicia_motor.md
--         cambios_replicacion/RIDA_kits_reales_ayuda_humanitaria_v287.md
-- NOTA: la fuente de verdad para replicar son las migraciones idempotentes
--   database/migrations/v2.83.0_*.sql y v2.87.0_*.sql (y sus espejos en despliegue/migraciones/).
--   Este dump es respaldo de referencia del estado de datos.
-- Contiene: INSERTs (column-inserts) + reset de secuencias.
-- No incluye tablas principales transaccionales.

BEGIN;

--
-- PostgreSQL database dump
--

\restrict zGexQhx0H8JZWsdNsi0CfBYzZmYnT8H44dyBqB4sUSLBQYeFFATm6jWJT2mmXSx

-- Dumped from database version 16.15 (Ubuntu 16.15-0ubuntu0.24.04.1)
-- Dumped by pg_dump version 16.15 (Ubuntu 16.15-0ubuntu0.24.04.1)

SET statement_timeout = 0;
SET lock_timeout = 0;
SET idle_in_transaction_session_timeout = 0;
SET client_encoding = 'UTF8';
SET standard_conforming_strings = on;
SELECT pg_catalog.set_config('search_path', '', false);
SET check_function_bodies = false;
SET xmloption = content;
SET client_min_messages = warning;
SET row_security = off;

--
-- Data for Name: cat_kit; Type: TABLE DATA; Schema: rida; Owner: sinagersat
--

INSERT INTO rida.cat_kit (id_kit, codigo, nombre, id_categoria_ayuda, objetivo, version, base_normativa, activo, fecha_creacion, fecha_modificacion, id_municipio, id_departamento, id_zona, alcance, prioridad_resolucion, id_tipo_evento) VALUES (8, 'KAH-NAC-COC-FAM', 'Kit cocina familiar (nacional)', 18, 'POR_FAMILIA', 1, 'Menaje básico de cocina - núcleo familiar', true, '2026-12-08 11:12:47.574153', '2026-12-08 11:19:15.075321', NULL, NULL, NULL, 'NACIONAL', 100, NULL);
INSERT INTO rida.cat_kit (id_kit, codigo, nombre, id_categoria_ayuda, objetivo, version, base_normativa, activo, fecha_creacion, fecha_modificacion, id_municipio, id_departamento, id_zona, alcance, prioridad_resolucion, id_tipo_evento) VALUES (16, 'KAH-NAC-DISCAP-PER', 'Kit apoyo persona con discapacidad (nacional)', 17, 'POR_PERSONA', 1, 'Atención vulnerable discapacidad - Ley 602 art.5', true, '2026-12-08 11:12:47.574153', '2026-12-08 11:19:15.075321', NULL, NULL, NULL, 'NACIONAL', 90, NULL);
INSERT INTO rida.cat_kit (id_kit, codigo, nombre, id_categoria_ayuda, objetivo, version, base_normativa, activo, fecha_creacion, fecha_modificacion, id_municipio, id_departamento, id_zona, alcance, prioridad_resolucion, id_tipo_evento) VALUES (18, 'KAH-DEP-SCZ-ALIM-FAM', 'Kit departamental alimentario familiar (Santa Cruz)', 12, 'POR_FAMILIA', 1, 'Refuerzo departamental SEDES - canasta familiar', true, '2026-12-08 11:12:47.574153', '2026-12-08 11:19:15.075321', NULL, 7, NULL, 'DEPARTAMENTAL', 50, NULL);
INSERT INTO rida.cat_kit (id_kit, codigo, nombre, id_categoria_ayuda, objetivo, version, base_normativa, activo, fecha_creacion, fecha_modificacion, id_municipio, id_departamento, id_zona, alcance, prioridad_resolucion, id_tipo_evento) VALUES (17, 'KAH-DEP-SCZ-INUND-FAM', 'Kit departamental inundación familiar (Santa Cruz)', 14, 'POR_FAMILIA', 1, 'Refuerzo departamental SEDES - inundación/llanos', true, '2026-12-08 11:12:47.574153', '2026-12-08 11:19:15.075321', NULL, 7, NULL, 'DEPARTAMENTAL', 50, NULL);
INSERT INTO rida.cat_kit (id_kit, codigo, nombre, id_categoria_ayuda, objetivo, version, base_normativa, activo, fecha_creacion, fecha_modificacion, id_municipio, id_departamento, id_zona, alcance, prioridad_resolucion, id_tipo_evento) VALUES (19, 'KAH-MUN-70101-ALIM-FAM', 'Kit alimentario familiar (Santa Cruz de la Sierra)', 12, 'POR_FAMILIA', 1, 'Canasta básica familiar - GAM Santa Cruz de la Sierra', true, '2026-12-08 11:12:47.574153', '2026-12-08 11:19:15.075321', 70101, NULL, NULL, 'MUNICIPAL', 10, NULL);
INSERT INTO rida.cat_kit (id_kit, codigo, nombre, id_categoria_ayuda, objetivo, version, base_normativa, activo, fecha_creacion, fecha_modificacion, id_municipio, id_departamento, id_zona, alcance, prioridad_resolucion, id_tipo_evento) VALUES (20, 'KAH-MUN-70101-HIG-FAM', 'Kit higiene y agua segura familiar (Santa Cruz de la Sierra)', 17, 'POR_FAMILIA', 1, 'Higiene + potabilización (riesgo hídrico) - GAM SCZ', true, '2026-12-08 11:12:47.574153', '2026-12-08 11:19:15.075321', 70101, NULL, NULL, 'MUNICIPAL', 10, NULL);
INSERT INTO rida.cat_kit (id_kit, codigo, nombre, id_categoria_ayuda, objetivo, version, base_normativa, activo, fecha_creacion, fecha_modificacion, id_municipio, id_departamento, id_zona, alcance, prioridad_resolucion, id_tipo_evento) VALUES (21, 'KAH-MUN-70101-LLUVIA-PER', 'Kit lluvia por persona (Santa Cruz de la Sierra)', 16, 'POR_PERSONA', 1, 'Protección lluvia inundación - por persona', true, '2026-12-08 11:12:47.574153', '2026-12-08 11:19:15.075321', 70101, NULL, NULL, 'MUNICIPAL', 10, NULL);
INSERT INTO rida.cat_kit (id_kit, codigo, nombre, id_categoria_ayuda, objetivo, version, base_normativa, activo, fecha_creacion, fecha_modificacion, id_municipio, id_departamento, id_zona, alcance, prioridad_resolucion, id_tipo_evento) VALUES (22, 'KAH-MUN-70101-NNA05-PER', 'Kit higiene NNA 0-5 (Santa Cruz de la Sierra)', 17, 'POR_PERSONA', 1, 'Vulnerable NNA 0-5 - GAM SCZ', true, '2026-12-08 11:12:47.574153', '2026-12-08 11:19:15.075321', 70101, NULL, NULL, 'MUNICIPAL', 10, NULL);
INSERT INTO rida.cat_kit (id_kit, codigo, nombre, id_categoria_ayuda, objetivo, version, base_normativa, activo, fecha_creacion, fecha_modificacion, id_municipio, id_departamento, id_zona, alcance, prioridad_resolucion, id_tipo_evento) VALUES (23, 'KAH-MUN-70101-VULN-PER', 'Kit apoyo vulnerable por persona (Santa Cruz de la Sierra)', 12, 'POR_PERSONA', 1, 'Vulnerables (gestante/lactante/adulto mayor/discapacidad) - Ley 602', true, '2026-12-08 11:12:47.574153', '2026-12-08 11:19:15.075321', 70101, NULL, NULL, 'MUNICIPAL', 10, NULL);
INSERT INTO rida.cat_kit (id_kit, codigo, nombre, id_categoria_ayuda, objetivo, version, base_normativa, activo, fecha_creacion, fecha_modificacion, id_municipio, id_departamento, id_zona, alcance, prioridad_resolucion, id_tipo_evento) VALUES (11, 'KAH-NAC-ABRIGO-PER', 'Kit abrigo por persona (nacional)', 15, 'POR_PERSONA', 1, 'Abrigo individual - población general', true, '2026-12-08 11:12:47.574153', '2026-12-08 11:19:15.075321', NULL, NULL, NULL, 'NACIONAL', 100, NULL);
INSERT INTO rida.cat_kit (id_kit, codigo, nombre, id_categoria_ayuda, objetivo, version, base_normativa, activo, fecha_creacion, fecha_modificacion, id_municipio, id_departamento, id_zona, alcance, prioridad_resolucion, id_tipo_evento) VALUES (15, 'KAH-NAC-ADULMAYOR-PER', 'Kit abrigo adulto mayor (nacional)', 15, 'POR_PERSONA', 1, 'Atención vulnerable adulto mayor - Ley 602 art.5', true, '2026-12-08 11:12:47.574153', '2026-12-08 11:19:15.075321', NULL, NULL, NULL, 'NACIONAL', 90, NULL);
INSERT INTO rida.cat_kit (id_kit, codigo, nombre, id_categoria_ayuda, objetivo, version, base_normativa, activo, fecha_creacion, fecha_modificacion, id_municipio, id_departamento, id_zona, alcance, prioridad_resolucion, id_tipo_evento) VALUES (5, 'KAH-NAC-ALIM-FAM', 'Kit alimentario familiar (nacional)', 12, 'POR_FAMILIA', 1, 'Canasta básica familiar - referencia VIDECI/DS 2342', true, '2026-12-08 11:12:47.574153', '2026-12-08 11:19:15.075321', NULL, NULL, NULL, 'NACIONAL', 100, NULL);
INSERT INTO rida.cat_kit (id_kit, codigo, nombre, id_categoria_ayuda, objetivo, version, base_normativa, activo, fecha_creacion, fecha_modificacion, id_municipio, id_departamento, id_zona, alcance, prioridad_resolucion, id_tipo_evento) VALUES (7, 'KAH-NAC-DORM-FAM', 'Kit dormitorio/abrigo familiar (nacional)', 15, 'POR_FAMILIA', 1, 'Abrigo y descanso - núcleo familiar', true, '2026-12-08 11:12:47.574153', '2026-12-08 11:19:15.075321', NULL, NULL, NULL, 'NACIONAL', 100, NULL);
INSERT INTO rida.cat_kit (id_kit, codigo, nombre, id_categoria_ayuda, objetivo, version, base_normativa, activo, fecha_creacion, fecha_modificacion, id_municipio, id_departamento, id_zona, alcance, prioridad_resolucion, id_tipo_evento) VALUES (13, 'KAH-NAC-GESTANTE-PER', 'Kit suplementario gestante (nacional)', 12, 'POR_PERSONA', 1, 'Atención vulnerable gestante - Ley 602 art.5', true, '2026-12-08 11:12:47.574153', '2026-12-08 11:19:15.075321', NULL, NULL, NULL, 'NACIONAL', 90, NULL);
INSERT INTO rida.cat_kit (id_kit, codigo, nombre, id_categoria_ayuda, objetivo, version, base_normativa, activo, fecha_creacion, fecha_modificacion, id_municipio, id_departamento, id_zona, alcance, prioridad_resolucion, id_tipo_evento) VALUES (6, 'KAH-NAC-HIG-FAM', 'Kit higiene y limpieza familiar (nacional)', 17, 'POR_FAMILIA', 1, 'Higiene y potabilización - núcleo familiar', true, '2026-12-08 11:12:47.574153', '2026-12-08 11:19:15.075321', NULL, NULL, NULL, 'NACIONAL', 100, NULL);
INSERT INTO rida.cat_kit (id_kit, codigo, nombre, id_categoria_ayuda, objetivo, version, base_normativa, activo, fecha_creacion, fecha_modificacion, id_municipio, id_departamento, id_zona, alcance, prioridad_resolucion, id_tipo_evento) VALUES (14, 'KAH-NAC-LACTANTE-PER', 'Kit suplementario lactante (nacional)', 12, 'POR_PERSONA', 1, 'Atención vulnerable lactante - Ley 602 art.5', true, '2026-12-08 11:12:47.574153', '2026-12-08 11:19:15.075321', NULL, NULL, NULL, 'NACIONAL', 90, NULL);
INSERT INTO rida.cat_kit (id_kit, codigo, nombre, id_categoria_ayuda, objetivo, version, base_normativa, activo, fecha_creacion, fecha_modificacion, id_municipio, id_departamento, id_zona, alcance, prioridad_resolucion, id_tipo_evento) VALUES (10, 'KAH-NAC-LLUVIA-PER', 'Kit lluvia por persona (nacional)', 16, 'POR_PERSONA', 1, 'Protección lluvia - población general', true, '2026-12-08 11:12:47.574153', '2026-12-08 11:19:15.075321', NULL, NULL, NULL, 'NACIONAL', 100, NULL);
INSERT INTO rida.cat_kit (id_kit, codigo, nombre, id_categoria_ayuda, objetivo, version, base_normativa, activo, fecha_creacion, fecha_modificacion, id_municipio, id_departamento, id_zona, alcance, prioridad_resolucion, id_tipo_evento) VALUES (12, 'KAH-NAC-NNA05-PER', 'Kit higiene NNA 0-5 (nacional)', 17, 'POR_PERSONA', 1, 'Atención vulnerable NNA 0-5 - Ley 602 art.5', true, '2026-12-08 11:12:47.574153', '2026-12-08 11:19:15.075321', NULL, NULL, NULL, 'NACIONAL', 90, NULL);
INSERT INTO rida.cat_kit (id_kit, codigo, nombre, id_categoria_ayuda, objetivo, version, base_normativa, activo, fecha_creacion, fecha_modificacion, id_municipio, id_departamento, id_zona, alcance, prioridad_resolucion, id_tipo_evento) VALUES (9, 'KAH-NAC-REF-FAM', 'Kit refugio temporal familiar (nacional)', 14, 'POR_FAMILIA', 1, 'Refugio temporal - familia damnificada', true, '2026-12-08 11:12:47.574153', '2026-12-08 11:19:15.075321', NULL, NULL, NULL, 'NACIONAL', 100, NULL);
INSERT INTO rida.cat_kit (id_kit, codigo, nombre, id_categoria_ayuda, objetivo, version, base_normativa, activo, fecha_creacion, fecha_modificacion, id_municipio, id_departamento, id_zona, alcance, prioridad_resolucion, id_tipo_evento) VALUES (4, 'KIT-SCZ-MUN', 'Kit familiar inundación/riada (Santa Cruz)', 14, 'POR_FAMILIA', 1, 'Respuesta municipal primera fase - inundación/riada (zonas bajas)', true, '2026-12-05 18:31:59.713398', '2026-12-08 11:19:15.075321', 70101, NULL, NULL, 'MUNICIPAL', 10, NULL);
INSERT INTO rida.cat_kit (id_kit, codigo, nombre, id_categoria_ayuda, objetivo, version, base_normativa, activo, fecha_creacion, fecha_modificacion, id_municipio, id_departamento, id_zona, alcance, prioridad_resolucion, id_tipo_evento) VALUES (3, 'KIT-TEST-ALM', 'Kit alimentario básico por persona (nacional)', 12, 'POR_PERSONA', 1, 'Base operativa VIDECI/DS 2342 - complemento alimentario por persona', true, '2026-12-05 17:12:33.850838', '2026-12-08 11:19:15.075321', NULL, NULL, NULL, 'NACIONAL', 100, NULL);


--
-- Data for Name: cat_kit_detalle; Type: TABLE DATA; Schema: rida; Owner: sinagersat
--

INSERT INTO rida.cat_kit_detalle (id_kit_detalle, id_kit, id_articulo, unidad, condicion, activo, cantidad_base, unidad_base) VALUES (89, 21, 28, 'unidad', 'TODOS', true, 1.000, 'POR_PERSONA');
INSERT INTO rida.cat_kit_detalle (id_kit_detalle, id_kit, id_articulo, unidad, condicion, activo, cantidad_base, unidad_base) VALUES (90, 21, 27, 'par', 'TODOS', true, 1.000, 'POR_PERSONA');
INSERT INTO rida.cat_kit_detalle (id_kit_detalle, id_kit, id_articulo, unidad, condicion, activo, cantidad_base, unidad_base) VALUES (91, 22, 30, 'kit', 'NNA_0_5', true, 1.000, 'POR_PERSONA');
INSERT INTO rida.cat_kit_detalle (id_kit_detalle, id_kit, id_articulo, unidad, condicion, activo, cantidad_base, unidad_base) VALUES (92, 23, 26, 'unidad', 'ADULTO_MAYOR', true, 1.000, 'POR_PERSONA');
INSERT INTO rida.cat_kit_detalle (id_kit_detalle, id_kit, id_articulo, unidad, condicion, activo, cantidad_base, unidad_base) VALUES (93, 23, 30, 'kit', 'DISCAPACIDAD', true, 1.000, 'POR_PERSONA');
INSERT INTO rida.cat_kit_detalle (id_kit_detalle, id_kit, id_articulo, unidad, condicion, activo, cantidad_base, unidad_base) VALUES (94, 23, 14, 'kg', 'GESTANTE', true, 1.000, 'POR_PERSONA');
INSERT INTO rida.cat_kit_detalle (id_kit_detalle, id_kit, id_articulo, unidad, condicion, activo, cantidad_base, unidad_base) VALUES (72, 18, 13, 'kg', 'TODOS', true, 6.000, 'POR_FAMILIA');
INSERT INTO rida.cat_kit_detalle (id_kit_detalle, id_kit, id_articulo, unidad, condicion, activo, cantidad_base, unidad_base) VALUES (73, 18, 14, 'kg', 'TODOS', true, 5.000, 'POR_FAMILIA');
INSERT INTO rida.cat_kit_detalle (id_kit_detalle, id_kit, id_articulo, unidad, condicion, activo, cantidad_base, unidad_base) VALUES (74, 18, 15, 'kg', 'TODOS', true, 10.000, 'POR_FAMILIA');
INSERT INTO rida.cat_kit_detalle (id_kit_detalle, id_kit, id_articulo, unidad, condicion, activo, cantidad_base, unidad_base) VALUES (75, 18, 16, 'kg', 'TODOS', true, 3.000, 'POR_FAMILIA');
INSERT INTO rida.cat_kit_detalle (id_kit_detalle, id_kit, id_articulo, unidad, condicion, activo, cantidad_base, unidad_base) VALUES (76, 17, 23, 'unidad', 'TODOS', true, 1.000, 'POR_FAMILIA');
INSERT INTO rida.cat_kit_detalle (id_kit_detalle, id_kit, id_articulo, unidad, condicion, activo, cantidad_base, unidad_base) VALUES (77, 17, 24, 'unidad', 'TODOS', true, 2.000, 'POR_FAMILIA');
INSERT INTO rida.cat_kit_detalle (id_kit_detalle, id_kit, id_articulo, unidad, condicion, activo, cantidad_base, unidad_base) VALUES (78, 17, 28, 'unidad', 'TODOS', true, 2.000, 'POR_FAMILIA');
INSERT INTO rida.cat_kit_detalle (id_kit_detalle, id_kit, id_articulo, unidad, condicion, activo, cantidad_base, unidad_base) VALUES (79, 17, 29, 'caja', 'TODOS', true, 2.000, 'POR_FAMILIA');
INSERT INTO rida.cat_kit_detalle (id_kit_detalle, id_kit, id_articulo, unidad, condicion, activo, cantidad_base, unidad_base) VALUES (80, 17, 27, 'par', 'TODOS', true, 2.000, 'POR_FAMILIA');
INSERT INTO rida.cat_kit_detalle (id_kit_detalle, id_kit, id_articulo, unidad, condicion, activo, cantidad_base, unidad_base) VALUES (81, 19, 12, 'kit', 'TODOS', true, 1.000, 'POR_FAMILIA');
INSERT INTO rida.cat_kit_detalle (id_kit_detalle, id_kit, id_articulo, unidad, condicion, activo, cantidad_base, unidad_base) VALUES (82, 19, 13, 'kg', 'TODOS', true, 6.000, 'POR_FAMILIA');
INSERT INTO rida.cat_kit_detalle (id_kit_detalle, id_kit, id_articulo, unidad, condicion, activo, cantidad_base, unidad_base) VALUES (83, 19, 14, 'kg', 'TODOS', true, 5.000, 'POR_FAMILIA');
INSERT INTO rida.cat_kit_detalle (id_kit_detalle, id_kit, id_articulo, unidad, condicion, activo, cantidad_base, unidad_base) VALUES (84, 19, 15, 'kg', 'TODOS', true, 10.000, 'POR_FAMILIA');
INSERT INTO rida.cat_kit_detalle (id_kit_detalle, id_kit, id_articulo, unidad, condicion, activo, cantidad_base, unidad_base) VALUES (85, 19, 16, 'kg', 'TODOS', true, 3.000, 'POR_FAMILIA');
INSERT INTO rida.cat_kit_detalle (id_kit_detalle, id_kit, id_articulo, unidad, condicion, activo, cantidad_base, unidad_base) VALUES (86, 20, 29, 'caja', 'TODOS', true, 2.000, 'POR_FAMILIA');
INSERT INTO rida.cat_kit_detalle (id_kit_detalle, id_kit, id_articulo, unidad, condicion, activo, cantidad_base, unidad_base) VALUES (87, 20, 30, 'kit', 'TODOS', true, 1.000, 'POR_FAMILIA');
INSERT INTO rida.cat_kit_detalle (id_kit_detalle, id_kit, id_articulo, unidad, condicion, activo, cantidad_base, unidad_base) VALUES (88, 20, 31, 'kit', 'TODOS', true, 1.000, 'POR_FAMILIA');
INSERT INTO rida.cat_kit_detalle (id_kit_detalle, id_kit, id_articulo, unidad, condicion, activo, cantidad_base, unidad_base) VALUES (95, 23, 15, 'kg', 'LACTANTE', true, 2.000, 'POR_PERSONA');
INSERT INTO rida.cat_kit_detalle (id_kit_detalle, id_kit, id_articulo, unidad, condicion, activo, cantidad_base, unidad_base) VALUES (96, 23, 15, 'kg', 'GESTANTE', true, 2.000, 'POR_PERSONA');
INSERT INTO rida.cat_kit_detalle (id_kit_detalle, id_kit, id_articulo, unidad, condicion, activo, cantidad_base, unidad_base) VALUES (97, 23, 16, 'kg', 'LACTANTE', true, 1.000, 'POR_PERSONA');
INSERT INTO rida.cat_kit_detalle (id_kit_detalle, id_kit, id_articulo, unidad, condicion, activo, cantidad_base, unidad_base) VALUES (98, 11, 26, 'unidad', 'TODOS', true, 1.000, 'POR_PERSONA');
INSERT INTO rida.cat_kit_detalle (id_kit_detalle, id_kit, id_articulo, unidad, condicion, activo, cantidad_base, unidad_base) VALUES (99, 15, 25, 'unidad', 'ADULTO_MAYOR', true, 1.000, 'POR_PERSONA');
INSERT INTO rida.cat_kit_detalle (id_kit_detalle, id_kit, id_articulo, unidad, condicion, activo, cantidad_base, unidad_base) VALUES (100, 15, 26, 'unidad', 'ADULTO_MAYOR', true, 1.000, 'POR_PERSONA');
INSERT INTO rida.cat_kit_detalle (id_kit_detalle, id_kit, id_articulo, unidad, condicion, activo, cantidad_base, unidad_base) VALUES (101, 5, 12, 'kit', 'TODOS', true, 1.000, 'POR_FAMILIA');
INSERT INTO rida.cat_kit_detalle (id_kit_detalle, id_kit, id_articulo, unidad, condicion, activo, cantidad_base, unidad_base) VALUES (102, 5, 13, 'kg', 'TODOS', true, 6.000, 'POR_FAMILIA');
INSERT INTO rida.cat_kit_detalle (id_kit_detalle, id_kit, id_articulo, unidad, condicion, activo, cantidad_base, unidad_base) VALUES (103, 5, 14, 'kg', 'TODOS', true, 5.000, 'POR_FAMILIA');
INSERT INTO rida.cat_kit_detalle (id_kit_detalle, id_kit, id_articulo, unidad, condicion, activo, cantidad_base, unidad_base) VALUES (104, 5, 15, 'kg', 'TODOS', true, 10.000, 'POR_FAMILIA');
INSERT INTO rida.cat_kit_detalle (id_kit_detalle, id_kit, id_articulo, unidad, condicion, activo, cantidad_base, unidad_base) VALUES (105, 5, 16, 'kg', 'TODOS', true, 3.000, 'POR_FAMILIA');
INSERT INTO rida.cat_kit_detalle (id_kit_detalle, id_kit, id_articulo, unidad, condicion, activo, cantidad_base, unidad_base) VALUES (106, 8, 32, 'kit', 'TODOS', true, 1.000, 'POR_FAMILIA');
INSERT INTO rida.cat_kit_detalle (id_kit_detalle, id_kit, id_articulo, unidad, condicion, activo, cantidad_base, unidad_base) VALUES (107, 16, 26, 'unidad', 'DISCAPACIDAD', true, 1.000, 'POR_PERSONA');
INSERT INTO rida.cat_kit_detalle (id_kit_detalle, id_kit, id_articulo, unidad, condicion, activo, cantidad_base, unidad_base) VALUES (108, 16, 30, 'kit', 'DISCAPACIDAD', true, 1.000, 'POR_PERSONA');
INSERT INTO rida.cat_kit_detalle (id_kit_detalle, id_kit, id_articulo, unidad, condicion, activo, cantidad_base, unidad_base) VALUES (109, 7, 24, 'unidad', 'TODOS', true, 1.000, 'POR_FAMILIA');
INSERT INTO rida.cat_kit_detalle (id_kit_detalle, id_kit, id_articulo, unidad, condicion, activo, cantidad_base, unidad_base) VALUES (110, 7, 25, 'unidad', 'TODOS', true, 2.000, 'POR_FAMILIA');
INSERT INTO rida.cat_kit_detalle (id_kit_detalle, id_kit, id_articulo, unidad, condicion, activo, cantidad_base, unidad_base) VALUES (111, 7, 26, 'unidad', 'TODOS', true, 2.000, 'POR_FAMILIA');
INSERT INTO rida.cat_kit_detalle (id_kit_detalle, id_kit, id_articulo, unidad, condicion, activo, cantidad_base, unidad_base) VALUES (112, 13, 14, 'kg', 'GESTANTE', true, 1.000, 'POR_PERSONA');
INSERT INTO rida.cat_kit_detalle (id_kit_detalle, id_kit, id_articulo, unidad, condicion, activo, cantidad_base, unidad_base) VALUES (113, 13, 15, 'kg', 'GESTANTE', true, 2.000, 'POR_PERSONA');
INSERT INTO rida.cat_kit_detalle (id_kit_detalle, id_kit, id_articulo, unidad, condicion, activo, cantidad_base, unidad_base) VALUES (114, 13, 16, 'kg', 'GESTANTE', true, 1.000, 'POR_PERSONA');
INSERT INTO rida.cat_kit_detalle (id_kit_detalle, id_kit, id_articulo, unidad, condicion, activo, cantidad_base, unidad_base) VALUES (115, 6, 29, 'caja', 'TODOS', true, 1.000, 'POR_FAMILIA');
INSERT INTO rida.cat_kit_detalle (id_kit_detalle, id_kit, id_articulo, unidad, condicion, activo, cantidad_base, unidad_base) VALUES (116, 6, 30, 'kit', 'TODOS', true, 1.000, 'POR_FAMILIA');
INSERT INTO rida.cat_kit_detalle (id_kit_detalle, id_kit, id_articulo, unidad, condicion, activo, cantidad_base, unidad_base) VALUES (117, 6, 31, 'kit', 'TODOS', true, 1.000, 'POR_FAMILIA');
INSERT INTO rida.cat_kit_detalle (id_kit_detalle, id_kit, id_articulo, unidad, condicion, activo, cantidad_base, unidad_base) VALUES (118, 14, 14, 'kg', 'LACTANTE', true, 1.000, 'POR_PERSONA');
INSERT INTO rida.cat_kit_detalle (id_kit_detalle, id_kit, id_articulo, unidad, condicion, activo, cantidad_base, unidad_base) VALUES (119, 14, 15, 'kg', 'LACTANTE', true, 2.000, 'POR_PERSONA');
INSERT INTO rida.cat_kit_detalle (id_kit_detalle, id_kit, id_articulo, unidad, condicion, activo, cantidad_base, unidad_base) VALUES (120, 14, 16, 'kg', 'LACTANTE', true, 1.000, 'POR_PERSONA');
INSERT INTO rida.cat_kit_detalle (id_kit_detalle, id_kit, id_articulo, unidad, condicion, activo, cantidad_base, unidad_base) VALUES (121, 10, 28, 'unidad', 'TODOS', true, 1.000, 'POR_PERSONA');
INSERT INTO rida.cat_kit_detalle (id_kit_detalle, id_kit, id_articulo, unidad, condicion, activo, cantidad_base, unidad_base) VALUES (122, 10, 27, 'par', 'TODOS', true, 1.000, 'POR_PERSONA');
INSERT INTO rida.cat_kit_detalle (id_kit_detalle, id_kit, id_articulo, unidad, condicion, activo, cantidad_base, unidad_base) VALUES (123, 12, 30, 'kit', 'NNA_0_5', true, 1.000, 'POR_PERSONA');
INSERT INTO rida.cat_kit_detalle (id_kit_detalle, id_kit, id_articulo, unidad, condicion, activo, cantidad_base, unidad_base) VALUES (124, 9, 23, 'unidad', 'TODOS', true, 1.000, 'POR_FAMILIA');
INSERT INTO rida.cat_kit_detalle (id_kit_detalle, id_kit, id_articulo, unidad, condicion, activo, cantidad_base, unidad_base) VALUES (125, 4, 23, 'unidad', 'TODOS', true, 1.000, 'POR_FAMILIA');
INSERT INTO rida.cat_kit_detalle (id_kit_detalle, id_kit, id_articulo, unidad, condicion, activo, cantidad_base, unidad_base) VALUES (126, 4, 24, 'unidad', 'TODOS', true, 2.000, 'POR_FAMILIA');
INSERT INTO rida.cat_kit_detalle (id_kit_detalle, id_kit, id_articulo, unidad, condicion, activo, cantidad_base, unidad_base) VALUES (127, 4, 28, 'unidad', 'TODOS', true, 2.000, 'POR_FAMILIA');
INSERT INTO rida.cat_kit_detalle (id_kit_detalle, id_kit, id_articulo, unidad, condicion, activo, cantidad_base, unidad_base) VALUES (128, 4, 29, 'caja', 'TODOS', true, 2.000, 'POR_FAMILIA');
INSERT INTO rida.cat_kit_detalle (id_kit_detalle, id_kit, id_articulo, unidad, condicion, activo, cantidad_base, unidad_base) VALUES (129, 4, 30, 'kit', 'TODOS', true, 1.000, 'POR_FAMILIA');
INSERT INTO rida.cat_kit_detalle (id_kit_detalle, id_kit, id_articulo, unidad, condicion, activo, cantidad_base, unidad_base) VALUES (130, 4, 27, 'par', 'TODOS', true, 2.000, 'POR_FAMILIA');
INSERT INTO rida.cat_kit_detalle (id_kit_detalle, id_kit, id_articulo, unidad, condicion, activo, cantidad_base, unidad_base) VALUES (131, 3, 13, 'kg', 'TODOS', true, 1.000, 'POR_PERSONA');
INSERT INTO rida.cat_kit_detalle (id_kit_detalle, id_kit, id_articulo, unidad, condicion, activo, cantidad_base, unidad_base) VALUES (132, 3, 15, 'kg', 'TODOS', true, 2.000, 'POR_PERSONA');
INSERT INTO rida.cat_kit_detalle (id_kit_detalle, id_kit, id_articulo, unidad, condicion, activo, cantidad_base, unidad_base) VALUES (133, 3, 16, 'kg', 'TODOS', true, 0.500, 'POR_PERSONA');


--
-- Data for Name: cat_requisito; Type: TABLE DATA; Schema: rida; Owner: sinagersat
--

INSERT INTO rida.cat_requisito (id_requisito, id_modalidad, orden, nombre_paso, id_tipo_documento, instancia, es_documento, es_hito_aprobacion, activo) VALUES (1, 1, 21, 'Elaboración de carpeta de descargo por el UGR', 40, 1, true, true, true);
INSERT INTO rida.cat_requisito (id_requisito, id_modalidad, orden, nombre_paso, id_tipo_documento, instancia, es_documento, es_hito_aprobacion, activo) VALUES (2, 1, 20, 'Distribución por el municipio o gobernación', NULL, 1, false, false, true);
INSERT INTO rida.cat_requisito (id_requisito, id_modalidad, orden, nombre_paso, id_tipo_documento, instancia, es_documento, es_hito_aprobacion, activo) VALUES (3, 1, 19, 'Entrega de ayuda por la departamental y regional', 35, 2, true, false, true);
INSERT INTO rida.cat_requisito (id_requisito, id_modalidad, orden, nombre_paso, id_tipo_documento, instancia, es_documento, es_hito_aprobacion, activo) VALUES (4, 1, 18, 'Salida de bienes y emisión de nota por almacén', 34, 3, true, false, true);
INSERT INTO rida.cat_requisito (id_requisito, id_modalidad, orden, nombre_paso, id_tipo_documento, instancia, es_documento, es_hito_aprobacion, activo) VALUES (5, 1, 17, 'Solicitud de salida de bienes por la departamental', 33, 2, true, false, true);
INSERT INTO rida.cat_requisito (id_requisito, id_modalidad, orden, nombre_paso, id_tipo_documento, instancia, es_documento, es_hito_aprobacion, activo) VALUES (6, 1, 16, 'Gestión y autorización de suministros y transportes', NULL, 3, false, true, true);
INSERT INTO rida.cat_requisito (id_requisito, id_modalidad, orden, nombre_paso, id_tipo_documento, instancia, es_documento, es_hito_aprobacion, activo) VALUES (7, 1, 15, 'Revisión por la Unidad de Respuesta', NULL, 3, false, false, true);
INSERT INTO rida.cat_requisito (id_requisito, id_modalidad, orden, nombre_paso, id_tipo_documento, instancia, es_documento, es_hito_aprobacion, activo) VALUES (8, 1, 14, 'Aprobación por el Director General de Emergencia y Auxilio (DGEA)', NULL, 3, false, true, true);
INSERT INTO rida.cat_requisito (id_requisito, id_modalidad, orden, nombre_paso, id_tipo_documento, instancia, es_documento, es_hito_aprobacion, activo) VALUES (9, 1, 13, 'Autorización de carpeta por el Viceministro', NULL, 3, false, true, true);
INSERT INTO rida.cat_requisito (id_requisito, id_modalidad, orden, nombre_paso, id_tipo_documento, instancia, es_documento, es_hito_aprobacion, activo) VALUES (10, 1, 12, 'Nota elevando la carpeta al Sr. Viceministro', 25, 2, true, true, true);
INSERT INTO rida.cat_requisito (id_requisito, id_modalidad, orden, nombre_paso, id_tipo_documento, instancia, es_documento, es_hito_aprobacion, activo) VALUES (11, 1, 11, 'Informe de validación departamental', 24, 2, true, false, true);
INSERT INTO rida.cat_requisito (id_requisito, id_modalidad, orden, nombre_paso, id_tipo_documento, instancia, es_documento, es_hito_aprobacion, activo) VALUES (12, 1, 10, 'Solicitud de ayuda humanitaria al Sr. Viceministro', 22, 1, true, true, true);
INSERT INTO rida.cat_requisito (id_requisito, id_modalidad, orden, nombre_paso, id_tipo_documento, instancia, es_documento, es_hito_aprobacion, activo) VALUES (13, 1, 9, 'Declaratoria de desastre del municipio', 18, 1, true, false, true);
INSERT INTO rida.cat_requisito (id_requisito, id_modalidad, orden, nombre_paso, id_tipo_documento, instancia, es_documento, es_hito_aprobacion, activo) VALUES (14, 1, 8, 'Informe legal del municipio', 1, 1, true, false, true);
INSERT INTO rida.cat_requisito (id_requisito, id_modalidad, orden, nombre_paso, id_tipo_documento, instancia, es_documento, es_hito_aprobacion, activo) VALUES (15, 1, 7, 'Certificación presupuestaria del municipio', 21, 1, true, false, true);
INSERT INTO rida.cat_requisito (id_requisito, id_modalidad, orden, nombre_paso, id_tipo_documento, instancia, es_documento, es_hito_aprobacion, activo) VALUES (16, 1, 6, 'Informe técnico financiero', 3, 1, true, false, true);
INSERT INTO rida.cat_requisito (id_requisito, id_modalidad, orden, nombre_paso, id_tipo_documento, instancia, es_documento, es_hito_aprobacion, activo) VALUES (17, 1, 5, 'Informe técnico del municipio', 2, 1, true, false, true);
INSERT INTO rida.cat_requisito (id_requisito, id_modalidad, orden, nombre_paso, id_tipo_documento, instancia, es_documento, es_hito_aprobacion, activo) VALUES (18, 1, 4, 'Fotograma del evento', 20, 1, true, false, true);
INSERT INTO rida.cat_requisito (id_requisito, id_modalidad, orden, nombre_paso, id_tipo_documento, instancia, es_documento, es_hito_aprobacion, activo) VALUES (19, 1, 3, 'Lista de familias damnificadas', 19, 1, true, false, true);
INSERT INTO rida.cat_requisito (id_requisito, id_modalidad, orden, nombre_paso, id_tipo_documento, instancia, es_documento, es_hito_aprobacion, activo) VALUES (20, 1, 2, 'Formulario EDAN del municipio', 6, 1, true, false, true);
INSERT INTO rida.cat_requisito (id_requisito, id_modalidad, orden, nombre_paso, id_tipo_documento, instancia, es_documento, es_hito_aprobacion, activo) VALUES (21, 1, 1, 'Ocurrencia del evento adverso', NULL, 1, false, false, true);
INSERT INTO rida.cat_requisito (id_requisito, id_modalidad, orden, nombre_paso, id_tipo_documento, instancia, es_documento, es_hito_aprobacion, activo) VALUES (22, 2, 25, 'Final de la entrega', NULL, 3, false, true, true);
INSERT INTO rida.cat_requisito (id_requisito, id_modalidad, orden, nombre_paso, id_tipo_documento, instancia, es_documento, es_hito_aprobacion, activo) VALUES (23, 2, 24, 'Carpeta de descargo y cierre (actas firmadas por unidades)', 39, 2, true, true, true);
INSERT INTO rida.cat_requisito (id_requisito, id_modalidad, orden, nombre_paso, id_tipo_documento, instancia, es_documento, es_hito_aprobacion, activo) VALUES (24, 2, 23, 'Distribución a unidades militares', 35, 2, true, false, true);
INSERT INTO rida.cat_requisito (id_requisito, id_modalidad, orden, nombre_paso, id_tipo_documento, instancia, es_documento, es_hito_aprobacion, activo) VALUES (25, 2, 22, 'Solicitud de salida de almacenes territoriales', 33, 2, true, false, true);
INSERT INTO rida.cat_requisito (id_requisito, id_modalidad, orden, nombre_paso, id_tipo_documento, instancia, es_documento, es_hito_aprobacion, activo) VALUES (26, 2, 21, 'Disposición de suministros y transporte', NULL, 3, false, true, true);
INSERT INTO rida.cat_requisito (id_requisito, id_modalidad, orden, nombre_paso, id_tipo_documento, instancia, es_documento, es_hito_aprobacion, activo) VALUES (27, 2, 20, 'Revisión en la Unidad de Respuesta (documentos técnicos/legales)', NULL, 3, false, false, true);
INSERT INTO rida.cat_requisito (id_requisito, id_modalidad, orden, nombre_paso, id_tipo_documento, instancia, es_documento, es_hito_aprobacion, activo) VALUES (28, 2, 19, 'Entrega a la entidad — UMEE', 35, 2, true, false, true);
INSERT INTO rida.cat_requisito (id_requisito, id_modalidad, orden, nombre_paso, id_tipo_documento, instancia, es_documento, es_hito_aprobacion, activo) VALUES (29, 2, 18, 'Autorizaciones de almacén — cierre', NULL, 3, false, true, true);
INSERT INTO rida.cat_requisito (id_requisito, id_modalidad, orden, nombre_paso, id_tipo_documento, instancia, es_documento, es_hito_aprobacion, activo) VALUES (30, 2, 17, 'Autorizaciones de almacén — entrega', NULL, 3, false, true, true);
INSERT INTO rida.cat_requisito (id_requisito, id_modalidad, orden, nombre_paso, id_tipo_documento, instancia, es_documento, es_hito_aprobacion, activo) VALUES (31, 2, 16, 'Autorizaciones de almacén — autorización', NULL, 3, false, true, true);
INSERT INTO rida.cat_requisito (id_requisito, id_modalidad, orden, nombre_paso, id_tipo_documento, instancia, es_documento, es_hito_aprobacion, activo) VALUES (32, 2, 15, 'Autorizaciones de almacén — revisión', NULL, 2, false, true, true);
INSERT INTO rida.cat_requisito (id_requisito, id_modalidad, orden, nombre_paso, id_tipo_documento, instancia, es_documento, es_hito_aprobacion, activo) VALUES (33, 2, 14, 'Autorizaciones de almacén — salida', NULL, 2, false, true, true);
INSERT INTO rida.cat_requisito (id_requisito, id_modalidad, orden, nombre_paso, id_tipo_documento, instancia, es_documento, es_hito_aprobacion, activo) VALUES (34, 2, 13, 'Salida de bienes y emisión de nota (almacén)', 34, 3, true, false, true);
INSERT INTO rida.cat_requisito (id_requisito, id_modalidad, orden, nombre_paso, id_tipo_documento, instancia, es_documento, es_hito_aprobacion, activo) VALUES (35, 2, 12, 'Revisión departamental y solicitud de salida de almacenes', 33, 2, true, true, true);
INSERT INTO rida.cat_requisito (id_requisito, id_modalidad, orden, nombre_paso, id_tipo_documento, instancia, es_documento, es_hito_aprobacion, activo) VALUES (36, 2, 11, 'Informe de necesidades por la UMEE (consolidado)', 28, 2, true, false, true);
INSERT INTO rida.cat_requisito (id_requisito, id_modalidad, orden, nombre_paso, id_tipo_documento, instancia, es_documento, es_hito_aprobacion, activo) VALUES (37, 2, 10, 'Revisión en la Unidad de Respuesta', NULL, 3, false, false, true);
INSERT INTO rida.cat_requisito (id_requisito, id_modalidad, orden, nombre_paso, id_tipo_documento, instancia, es_documento, es_hito_aprobacion, activo) VALUES (38, 2, 9, 'Aprobación de la DGEA', NULL, 3, false, true, true);
INSERT INTO rida.cat_requisito (id_requisito, id_modalidad, orden, nombre_paso, id_tipo_documento, instancia, es_documento, es_hito_aprobacion, activo) VALUES (39, 2, 8, 'Autorización del Viceministro', NULL, 3, false, true, true);
INSERT INTO rida.cat_requisito (id_requisito, id_modalidad, orden, nombre_paso, id_tipo_documento, instancia, es_documento, es_hito_aprobacion, activo) VALUES (40, 2, 7, 'Nota elevando la carpeta al Sr. Viceministro', 25, 2, true, true, true);
INSERT INTO rida.cat_requisito (id_requisito, id_modalidad, orden, nombre_paso, id_tipo_documento, instancia, es_documento, es_hito_aprobacion, activo) VALUES (41, 2, 6, 'Informe de factibilidad departamental', 26, 2, true, false, true);
INSERT INTO rida.cat_requisito (id_requisito, id_modalidad, orden, nombre_paso, id_tipo_documento, instancia, es_documento, es_hito_aprobacion, activo) VALUES (42, 2, 5, 'Informe de necesidades de la UMEE', 28, 2, true, false, true);
INSERT INTO rida.cat_requisito (id_requisito, id_modalidad, orden, nombre_paso, id_tipo_documento, instancia, es_documento, es_hito_aprobacion, activo) VALUES (43, 2, 4, 'Requerimiento de la UMEE (sí hay desastre)', 27, 2, true, false, true);
INSERT INTO rida.cat_requisito (id_requisito, id_modalidad, orden, nombre_paso, id_tipo_documento, instancia, es_documento, es_hito_aprobacion, activo) VALUES (44, 2, 3, 'Decisión: ¿existe declaratoria de desastre? (No → respuesta local)', NULL, 2, false, false, true);
INSERT INTO rida.cat_requisito (id_requisito, id_modalidad, orden, nombre_paso, id_tipo_documento, instancia, es_documento, es_hito_aprobacion, activo) VALUES (45, 2, 2, 'Conformación del Comando de Incidentes', NULL, 2, false, false, true);
INSERT INTO rida.cat_requisito (id_requisito, id_modalidad, orden, nombre_paso, id_tipo_documento, instancia, es_documento, es_hito_aprobacion, activo) VALUES (46, 2, 1, 'Evento adverso', NULL, 1, false, false, true);
INSERT INTO rida.cat_requisito (id_requisito, id_modalidad, orden, nombre_paso, id_tipo_documento, instancia, es_documento, es_hito_aprobacion, activo) VALUES (47, 3, 13, 'Documento de descargo en coordinación con la UGR', 40, 2, true, true, true);
INSERT INTO rida.cat_requisito (id_requisito, id_modalidad, orden, nombre_paso, id_tipo_documento, instancia, es_documento, es_hito_aprobacion, activo) VALUES (48, 3, 12, 'Entrega de insumos al municipio', 35, 2, true, false, true);
INSERT INTO rida.cat_requisito (id_requisito, id_modalidad, orden, nombre_paso, id_tipo_documento, instancia, es_documento, es_hito_aprobacion, activo) VALUES (49, 3, 11, 'Unidad Administrativa autoriza la salida de insumos', NULL, 3, false, true, true);
INSERT INTO rida.cat_requisito (id_requisito, id_modalidad, orden, nombre_paso, id_tipo_documento, instancia, es_documento, es_hito_aprobacion, activo) VALUES (50, 3, 10, 'Unidad gestiona la salida con la Unidad Administrativa', NULL, 3, false, false, true);
INSERT INTO rida.cat_requisito (id_requisito, id_modalidad, orden, nombre_paso, id_tipo_documento, instancia, es_documento, es_hito_aprobacion, activo) VALUES (51, 3, 9, 'Departamentales elevan solicitud de insumos', 33, 2, true, false, true);
INSERT INTO rida.cat_requisito (id_requisito, id_modalidad, orden, nombre_paso, id_tipo_documento, instancia, es_documento, es_hito_aprobacion, activo) VALUES (52, 3, 8, 'Autorización de salida de insumos', NULL, 3, false, true, true);
INSERT INTO rida.cat_requisito (id_requisito, id_modalidad, orden, nombre_paso, id_tipo_documento, instancia, es_documento, es_hito_aprobacion, activo) VALUES (53, 3, 7, 'Unidad revisa la documentación y coordina subsanación', NULL, 3, false, false, true);
INSERT INTO rida.cat_requisito (id_requisito, id_modalidad, orden, nombre_paso, id_tipo_documento, instancia, es_documento, es_hito_aprobacion, activo) VALUES (54, 3, 6, 'DGPR aprueba la carpeta → Unidad', NULL, 3, false, true, true);
INSERT INTO rida.cat_requisito (id_requisito, id_modalidad, orden, nombre_paso, id_tipo_documento, instancia, es_documento, es_hito_aprobacion, activo) VALUES (55, 3, 5, 'Viceministro aprueba la carpeta → DGPR', NULL, 3, false, true, true);
INSERT INTO rida.cat_requisito (id_requisito, id_modalidad, orden, nombre_paso, id_tipo_documento, instancia, es_documento, es_hito_aprobacion, activo) VALUES (56, 3, 4, 'Remisión de la documentación a la instancia departamental', 25, 2, true, false, true);
INSERT INTO rida.cat_requisito (id_requisito, id_modalidad, orden, nombre_paso, id_tipo_documento, instancia, es_documento, es_hito_aprobacion, activo) VALUES (57, 3, 3, 'Documentación social: fotos + lista de familias + solicitud MAE', 23, 1, true, false, true);
INSERT INTO rida.cat_requisito (id_requisito, id_modalidad, orden, nombre_paso, id_tipo_documento, instancia, es_documento, es_hito_aprobacion, activo) VALUES (58, 3, 2, 'Municipio: documentación inicial (EDAN, técnico, legal, financiero, certificación)', 6, 1, true, false, true);
INSERT INTO rida.cat_requisito (id_requisito, id_modalidad, orden, nombre_paso, id_tipo_documento, instancia, es_documento, es_hito_aprobacion, activo) VALUES (59, 3, 1, 'Evento adverso', NULL, 1, false, false, true);
INSERT INTO rida.cat_requisito (id_requisito, id_modalidad, orden, nombre_paso, id_tipo_documento, instancia, es_documento, es_hito_aprobacion, activo) VALUES (60, 4, 15, 'Proceso de pago', NULL, 3, false, true, true);
INSERT INTO rida.cat_requisito (id_requisito, id_modalidad, orden, nombre_paso, id_tipo_documento, instancia, es_documento, es_hito_aprobacion, activo) VALUES (61, 4, 14, 'Unidad de Contrataciones: cierre en SIGES', NULL, 3, false, true, true);
INSERT INTO rida.cat_requisito (id_requisito, id_modalidad, orden, nombre_paso, id_tipo_documento, instancia, es_documento, es_hito_aprobacion, activo) VALUES (62, 4, 13, 'Informe de la comisión + descargo a despacho del Ministro', 38, 3, true, false, true);
INSERT INTO rida.cat_requisito (id_requisito, id_modalidad, orden, nombre_paso, id_tipo_documento, instancia, es_documento, es_hito_aprobacion, activo) VALUES (63, 4, 12, 'Empresa ejecuta: planillas de trabajo + actas de conformidad', 36, 3, true, false, true);
INSERT INTO rida.cat_requisito (id_requisito, id_modalidad, orden, nombre_paso, id_tipo_documento, instancia, es_documento, es_hito_aprobacion, activo) VALUES (64, 4, 11, 'Unidad Administrativa: contratación + responsable de recepción', 32, 3, true, true, true);
INSERT INTO rida.cat_requisito (id_requisito, id_modalidad, orden, nombre_paso, id_tipo_documento, instancia, es_documento, es_hito_aprobacion, activo) VALUES (65, 4, 10, 'Informe de inicio de proceso + especificaciones técnicas', 31, 3, true, false, true);
INSERT INTO rida.cat_requisito (id_requisito, id_modalidad, orden, nombre_paso, id_tipo_documento, instancia, es_documento, es_hito_aprobacion, activo) VALUES (66, 4, 9, 'Unidad revisa documentación y observa errores (subsanar)', NULL, 3, false, false, true);
INSERT INTO rida.cat_requisito (id_requisito, id_modalidad, orden, nombre_paso, id_tipo_documento, instancia, es_documento, es_hito_aprobacion, activo) VALUES (67, 4, 8, 'DGPR aprueba carpeta → Unidad de Rehabilitación y Reconstrucción', NULL, 3, false, true, true);
INSERT INTO rida.cat_requisito (id_requisito, id_modalidad, orden, nombre_paso, id_tipo_documento, instancia, es_documento, es_hito_aprobacion, activo) VALUES (68, 4, 7, 'Viceministro autoriza carpeta → DGPR', NULL, 3, false, true, true);
INSERT INTO rida.cat_requisito (id_requisito, id_modalidad, orden, nombre_paso, id_tipo_documento, instancia, es_documento, es_hito_aprobacion, activo) VALUES (69, 4, 6, 'Informe de validación departamental → despacho', 24, 2, true, true, true);
INSERT INTO rida.cat_requisito (id_requisito, id_modalidad, orden, nombre_paso, id_tipo_documento, instancia, es_documento, es_hito_aprobacion, activo) VALUES (70, 4, 5, 'Elevación de documentación al nivel nacional', 25, 2, true, false, true);
INSERT INTO rida.cat_requisito (id_requisito, id_modalidad, orden, nombre_paso, id_tipo_documento, instancia, es_documento, es_hito_aprobacion, activo) VALUES (71, 4, 4, 'Documentación complementaria (legal empresas + horas)', 30, 1, true, false, true);
INSERT INTO rida.cat_requisito (id_requisito, id_modalidad, orden, nombre_paso, id_tipo_documento, instancia, es_documento, es_hito_aprobacion, activo) VALUES (72, 4, 3, 'Municipio: 3 proformas de empresas legalmente constituidas', 29, 1, true, false, true);
INSERT INTO rida.cat_requisito (id_requisito, id_modalidad, orden, nombre_paso, id_tipo_documento, instancia, es_documento, es_hito_aprobacion, activo) VALUES (73, 4, 2, 'Municipio: documentación (EDAN, técnico, legal, presupuestario, declaratoria)', 6, 1, true, false, true);
INSERT INTO rida.cat_requisito (id_requisito, id_modalidad, orden, nombre_paso, id_tipo_documento, instancia, es_documento, es_hito_aprobacion, activo) VALUES (74, 4, 1, 'Evento adverso', NULL, 1, false, false, true);
INSERT INTO rida.cat_requisito (id_requisito, id_modalidad, orden, nombre_paso, id_tipo_documento, instancia, es_documento, es_hito_aprobacion, activo) VALUES (149, 2, 26, 'Informe de validación departamental', 24, 2, true, false, true);
INSERT INTO rida.cat_requisito (id_requisito, id_modalidad, orden, nombre_paso, id_tipo_documento, instancia, es_documento, es_hito_aprobacion, activo) VALUES (150, 3, 14, 'Informe de validación departamental', 24, 2, true, false, true);
INSERT INTO rida.cat_requisito (id_requisito, id_modalidad, orden, nombre_paso, id_tipo_documento, instancia, es_documento, es_hito_aprobacion, activo) VALUES (155, 2, 27, 'Formulario RIDA', 74, 1, true, false, true);
INSERT INTO rida.cat_requisito (id_requisito, id_modalidad, orden, nombre_paso, id_tipo_documento, instancia, es_documento, es_hito_aprobacion, activo) VALUES (156, 4, 16, 'Formulario RIDA', 74, 1, true, false, true);
INSERT INTO rida.cat_requisito (id_requisito, id_modalidad, orden, nombre_paso, id_tipo_documento, instancia, es_documento, es_hito_aprobacion, activo) VALUES (157, 3, 15, 'Formulario RIDA', 74, 1, true, false, true);
INSERT INTO rida.cat_requisito (id_requisito, id_modalidad, orden, nombre_paso, id_tipo_documento, instancia, es_documento, es_hito_aprobacion, activo) VALUES (158, 1, 22, 'Formulario RIDA', 74, 1, true, false, true);


--
-- Name: cat_kit_detalle_id_kit_detalle_seq; Type: SEQUENCE SET; Schema: rida; Owner: sinagersat
--

SELECT pg_catalog.setval('rida.cat_kit_detalle_id_kit_detalle_seq', 133, true);


--
-- Name: cat_kit_id_kit_seq; Type: SEQUENCE SET; Schema: rida; Owner: sinagersat
--

SELECT pg_catalog.setval('rida.cat_kit_id_kit_seq', 45, true);


--
-- Name: cat_requisito_id_requisito_seq; Type: SEQUENCE SET; Schema: rida; Owner: sinagersat
--

SELECT pg_catalog.setval('rida.cat_requisito_id_requisito_seq', 158, true);


--
-- PostgreSQL database dump complete
--

\unrestrict zGexQhx0H8JZWsdNsi0CfBYzZmYnT8H44dyBqB4sUSLBQYeFFATm6jWJT2mmXSx


-- Reset secuencias (alinear al MAX real)
SELECT setval(pg_get_serial_sequence('rida.cat_kit','id_kit'), COALESCE((SELECT MAX(id_kit) FROM rida.cat_kit),1), true);
SELECT setval(pg_get_serial_sequence('rida.cat_kit_detalle','id_kit_detalle'), COALESCE((SELECT MAX(id_kit_detalle) FROM rida.cat_kit_detalle),1), true);
SELECT setval(pg_get_serial_sequence('rida.cat_requisito','id_requisito'), COALESCE((SELECT MAX(id_requisito) FROM rida.cat_requisito),1), true);

COMMIT;
