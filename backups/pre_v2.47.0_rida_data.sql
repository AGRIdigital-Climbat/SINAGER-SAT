--
-- PostgreSQL database dump
--

\restrict ouOqcc5RAEBvZ8wIlrAVo3dqwREoZbyAdxTrNGq0TRRGrMslqg57FNZxNQbBZgp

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
-- Data for Name: evento_rida; Type: TABLE DATA; Schema: rida; Owner: -
--

COPY rida.evento_rida (id_evento_rida, id_edan, id_estado, id_usuario_habilito, fecha_habilitacion, id_usuario_cierro, fecha_cierre, fecha_creacion, fecha_modificacion, codigo) FROM stdin;
3	76	1	28	2026-10-01 12:45:07.383097	\N	\N	2026-10-01 12:45:07.383097	2026-10-01 12:45:07.383097	070101/2026/002-R
2	79	3	2	2026-09-29 20:33:29.448535	\N	\N	2026-09-29 20:33:29.448535	2026-10-08 11:10:37.328319	070101/2026/003-R
\.


--
-- Data for Name: solicitud; Type: TABLE DATA; Schema: rida; Owner: -
--

COPY rida.solicitud (id_solicitud, id_modalidad, etapa, id_municipio, id_departamento, fecha_inicio, observaciones, fecha_cierre, id_usuario_crea, id_evento_rida) FROM stdin;
7	1	ENVIADA	70101	7	2026-10-05 11:55:53.910986	\N	\N	28	3
\.


--
-- Data for Name: bitacora; Type: TABLE DATA; Schema: rida; Owner: -
--

COPY rida.bitacora (id_bitacora, id_solicitud, paso_orden, paso_nombre, accion, estado_resultante, observaciones, id_usuario, fecha) FROM stdin;
18	7	1	Transición ENVIAR	ENVIAR	ENVIADA	\N	28	2026-10-05 12:32:15.320629
\.


--
-- Data for Name: formulario_rida; Type: TABLE DATA; Schema: rida; Owner: -
--

COPY rida.formulario_rida (id_formulario, id_edan_localidad, id_edan, id_usuario, fecha_creacion, fecha_modificacion, id_estado, id_evento_rida) FROM stdin;
8	\N	79	2	2026-09-26 13:19:27.090609	2026-09-26 13:19:27.090609	1	\N
28	230	\N	27	2026-09-28 12:20:14.145138	2026-09-28 12:20:14.145138	1	\N
29	229	\N	27	2026-09-28 12:26:32.753159	2026-09-28 12:26:32.753159	1	\N
30	325670	\N	28	2026-09-28 13:43:33.668099	2026-09-28 13:43:33.668099	1	\N
32	325643	79	2	2026-09-29 20:31:37.292418	2026-09-29 20:31:37.292418	1	2
33	325644	79	2	2026-09-29 20:31:37.292418	2026-09-29 20:31:37.292418	1	2
31	325645	79	28	2026-09-28 14:35:39.653336	2026-09-28 14:35:39.653336	1	2
34	356	\N	2	2026-09-29 20:38:05.730317	2026-09-29 20:38:05.730317	1	\N
35	291	76	28	2026-10-01 12:45:07.383097	2026-10-01 12:45:07.383097	1	3
\.


--
-- Data for Name: familia; Type: TABLE DATA; Schema: rida; Owner: -
--

COPY rida.familia (id_familia, id_formulario, id_familia_off, id_edan_localidad, id_ubicacion_familia, fecha_creacion, fecha_modificacion, id_necesidad, observacion) FROM stdin;
4	28	\N	230	\N	2026-09-28 12:20:31.162097	2026-09-28 12:20:31.162097	\N	\N
6	29	\N	229	\N	2026-09-28 12:29:45.974972	2026-09-28 12:29:45.974972	\N	\N
7	30	\N	325670	\N	2026-09-28 13:49:12.650838	2026-09-28 13:49:12.650838	\N	\N
10	35	8e0d180b-de6f-4cd4-a1fb-ecdea272a965	291	\N	2026-10-04 23:10:21.881684	2026-10-04 23:10:21.881684	\N	\N
\.


--
-- Data for Name: integrante; Type: TABLE DATA; Schema: rida; Owner: -
--

COPY rida.integrante (id_integrante, id_familia, sexo, fecha_nacimiento, numero_ci, id_parentesco, es_jefe, gestante_semanas, lactante_meses, id_discapacidad, id_enfermedad, telefono, nombre, apellido, id_integrante_off, fecha_creacion, fecha_modificacion, numero_documento, tipo_documento) FROM stdin;
7	6	M	2001-12-24	8462454	1	t	\N	\N	1	\N	67109355	Adrián Manuel	Baldiviezo	\N	2026-09-28 12:30:09.030199	2026-09-28 12:30:09.030199	8462454	CARNET
11	10	M	1975-08-10	\N	1	t	\N	\N	\N	\N	72082853	Esteban	Arze	cf08bb4c-dcc8-4bf7-87f5-e92c4b1e66a6	2026-10-04 23:10:22.367303	2026-10-04 23:10:22.367303	12209610	CARNET
12	10	F	1972-03-03	\N	2	f	28	\N	\N	\N	71901783	Maria	Flores	ea5d9c99-2976-4af0-8f53-c27978969603	2026-10-04 23:12:09.342501	2026-10-04 23:12:09.342501	8462454	CARNET
\.


--
-- Data for Name: necesidad; Type: TABLE DATA; Schema: rida; Owner: -
--

COPY rida.necesidad (id_necesidad, id_familia, id_categoria_ayuda, id_articulo, cantidad, unidad_de_medida, prioridad, justificacion, fecha_requerida, id_necesidad_off, fecha_creacion, fecha_modificacion, estado) FROM stdin;
10	10	12	12	1.00	\N	3	\N	\N	5e825757-2116-4a04-a6e8-503007706729	2026-10-05 09:40:11.532685	2026-10-05 09:41:01.499248	f
11	10	15	26	4.00	\N	1	\N	\N	f903cf04-1e1a-4339-9a8f-3322a36a6437	2026-10-05 09:40:43.386236	2026-10-05 09:41:02.616416	f
14	10	12	\N	\N	\N	3	\N	\N	553e229c-1a27-4d78-b572-89772472708d	2026-10-07 11:49:27.561276	2026-10-07 11:49:27.561276	f
\.


--
-- Data for Name: ubicacion_familia; Type: TABLE DATA; Schema: rida; Owner: -
--

COPY rida.ubicacion_familia (id_ubicacion_familia, id_ubicacion_off, coordenada_lat, coordenada_lon, id_familia, id_cat_tipo_albergue, fecha_creacion, fecha_modificacion) FROM stdin;
\.


--
-- Name: bitacora_id_bitacora_seq; Type: SEQUENCE SET; Schema: rida; Owner: -
--

SELECT pg_catalog.setval('rida.bitacora_id_bitacora_seq', 36, true);


--
-- Name: evento_rida_id_evento_rida_seq; Type: SEQUENCE SET; Schema: rida; Owner: -
--

SELECT pg_catalog.setval('rida.evento_rida_id_evento_rida_seq', 8, true);


--
-- Name: familia_id_familia_seq; Type: SEQUENCE SET; Schema: rida; Owner: -
--

SELECT pg_catalog.setval('rida.familia_id_familia_seq', 10, true);


--
-- Name: formulario_rida_id_formulario_seq; Type: SEQUENCE SET; Schema: rida; Owner: -
--

SELECT pg_catalog.setval('rida.formulario_rida_id_formulario_seq', 38, true);


--
-- Name: integrante_id_integrante_seq; Type: SEQUENCE SET; Schema: rida; Owner: -
--

SELECT pg_catalog.setval('rida.integrante_id_integrante_seq', 12, true);


--
-- Name: necesidad_id_necesidad_seq; Type: SEQUENCE SET; Schema: rida; Owner: -
--

SELECT pg_catalog.setval('rida.necesidad_id_necesidad_seq', 14, true);


--
-- Name: solicitud_id_solicitud_seq; Type: SEQUENCE SET; Schema: rida; Owner: -
--

SELECT pg_catalog.setval('rida.solicitud_id_solicitud_seq', 12, true);


--
-- Name: ubicacion_familia_id_ubicacion_familia_seq; Type: SEQUENCE SET; Schema: rida; Owner: -
--

SELECT pg_catalog.setval('rida.ubicacion_familia_id_ubicacion_familia_seq', 2, true);


--
-- PostgreSQL database dump complete
--

\unrestrict ouOqcc5RAEBvZ8wIlrAVo3dqwREoZbyAdxTrNGq0TRRGrMslqg57FNZxNQbBZgp

