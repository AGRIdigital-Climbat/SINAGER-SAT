--
-- PostgreSQL database dump
--

\restrict TlchZK5xIxS70PtJqtVpyeGhT9aJ3h5g0feoB2jNYxgBC1KumJywe4EnMEtQfCZ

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

SET default_tablespace = '';

SET default_table_access_method = heap;

--
-- Name: bitacora; Type: TABLE; Schema: rida; Owner: sinagersat
--

CREATE TABLE rida.bitacora (
    id_bitacora bigint NOT NULL,
    id_solicitud integer NOT NULL,
    paso_orden integer,
    paso_nombre character varying(150),
    accion character varying(20),
    estado_resultante character varying(30),
    observaciones text,
    id_usuario integer,
    fecha timestamp without time zone DEFAULT CURRENT_TIMESTAMP
);


ALTER TABLE rida.bitacora OWNER TO sinagersat;

--
-- Name: bitacora_id_bitacora_seq; Type: SEQUENCE; Schema: rida; Owner: sinagersat
--

CREATE SEQUENCE rida.bitacora_id_bitacora_seq
    START WITH 1
    INCREMENT BY 1
    NO MINVALUE
    NO MAXVALUE
    CACHE 1;


ALTER SEQUENCE rida.bitacora_id_bitacora_seq OWNER TO sinagersat;

--
-- Name: bitacora_id_bitacora_seq; Type: SEQUENCE OWNED BY; Schema: rida; Owner: sinagersat
--

ALTER SEQUENCE rida.bitacora_id_bitacora_seq OWNED BY rida.bitacora.id_bitacora;


--
-- Name: cat_modalidad; Type: TABLE; Schema: rida; Owner: sinagersat
--

CREATE TABLE rida.cat_modalidad (
    id_modalidad integer NOT NULL,
    codigo character varying(30) NOT NULL,
    nombre character varying(100) NOT NULL,
    descripcion text,
    orden integer,
    activo boolean DEFAULT true
);


ALTER TABLE rida.cat_modalidad OWNER TO sinagersat;

--
-- Name: cat_modalidad_id_modalidad_seq; Type: SEQUENCE; Schema: rida; Owner: sinagersat
--

CREATE SEQUENCE rida.cat_modalidad_id_modalidad_seq
    AS integer
    START WITH 1
    INCREMENT BY 1
    NO MINVALUE
    NO MAXVALUE
    CACHE 1;


ALTER SEQUENCE rida.cat_modalidad_id_modalidad_seq OWNER TO sinagersat;

--
-- Name: cat_modalidad_id_modalidad_seq; Type: SEQUENCE OWNED BY; Schema: rida; Owner: sinagersat
--

ALTER SEQUENCE rida.cat_modalidad_id_modalidad_seq OWNED BY rida.cat_modalidad.id_modalidad;


--
-- Name: solicitud; Type: TABLE; Schema: rida; Owner: sinagersat
--

CREATE TABLE rida.solicitud (
    id_solicitud integer NOT NULL,
    id_formulario integer NOT NULL,
    id_modalidad integer NOT NULL,
    etapa character varying(30) DEFAULT 'BORRADOR'::character varying NOT NULL,
    id_municipio integer,
    id_departamento integer,
    fecha_inicio timestamp without time zone DEFAULT CURRENT_TIMESTAMP,
    aprob_ugr boolean DEFAULT false,
    aprob_ugr_fecha timestamp without time zone,
    aprob_ugr_por integer,
    aprob_alcalde boolean DEFAULT false,
    aprob_alcalde_fecha timestamp without time zone,
    aprob_alcalde_por integer,
    aprob_dgr boolean DEFAULT false,
    aprob_dgr_fecha timestamp without time zone,
    aprob_dgr_por integer,
    aprob_videcid boolean DEFAULT false,
    aprob_videcid_fecha timestamp without time zone,
    aprob_videcid_por integer,
    aprob_direccion boolean DEFAULT false,
    aprob_direccion_fecha timestamp without time zone,
    aprob_direccion_por integer,
    observaciones text,
    fecha_cierre timestamp without time zone,
    id_usuario_crea integer,
    CONSTRAINT solicitud_etapa_check CHECK (((etapa)::text = ANY ((ARRAY['BORRADOR'::character varying, 'ENVIADA'::character varying, 'EN_REVISION'::character varying, 'OBSERVADA'::character varying, 'VALIDADA'::character varying, 'EN_APROBACION'::character varying, 'APROBADA'::character varying, 'RECHAZADA'::character varying, 'AUTORIZADA'::character varying, 'EN_SUMINISTROS'::character varying, 'DESPACHO_AUTORIZADO'::character varying, 'DESPACHADA'::character varying, 'EN_TRANSPORTE'::character varying, 'RECIBIDA'::character varying, 'EN_DISTRIBUCION'::character varying, 'ENTREGADA'::character varying, 'CERRADA'::character varying])::text[])))
);


ALTER TABLE rida.solicitud OWNER TO sinagersat;

--
-- Name: solicitud_id_solicitud_seq; Type: SEQUENCE; Schema: rida; Owner: sinagersat
--

CREATE SEQUENCE rida.solicitud_id_solicitud_seq
    AS integer
    START WITH 1
    INCREMENT BY 1
    NO MINVALUE
    NO MAXVALUE
    CACHE 1;


ALTER SEQUENCE rida.solicitud_id_solicitud_seq OWNER TO sinagersat;

--
-- Name: solicitud_id_solicitud_seq; Type: SEQUENCE OWNED BY; Schema: rida; Owner: sinagersat
--

ALTER SEQUENCE rida.solicitud_id_solicitud_seq OWNED BY rida.solicitud.id_solicitud;


--
-- Name: bitacora id_bitacora; Type: DEFAULT; Schema: rida; Owner: sinagersat
--

ALTER TABLE ONLY rida.bitacora ALTER COLUMN id_bitacora SET DEFAULT nextval('rida.bitacora_id_bitacora_seq'::regclass);


--
-- Name: cat_modalidad id_modalidad; Type: DEFAULT; Schema: rida; Owner: sinagersat
--

ALTER TABLE ONLY rida.cat_modalidad ALTER COLUMN id_modalidad SET DEFAULT nextval('rida.cat_modalidad_id_modalidad_seq'::regclass);


--
-- Name: solicitud id_solicitud; Type: DEFAULT; Schema: rida; Owner: sinagersat
--

ALTER TABLE ONLY rida.solicitud ALTER COLUMN id_solicitud SET DEFAULT nextval('rida.solicitud_id_solicitud_seq'::regclass);


--
-- Data for Name: bitacora; Type: TABLE DATA; Schema: rida; Owner: sinagersat
--

COPY rida.bitacora (id_bitacora, id_solicitud, paso_orden, paso_nombre, accion, estado_resultante, observaciones, id_usuario, fecha) FROM stdin;
1	4	1	Transición ENVIAR	ENVIAR	ENVIADA	\N	2	2026-10-04 20:57:45.157458
2	4	1	Transición REVISAR	REVISAR	EN_REVISION	\N	2	2026-10-04 20:57:45.316636
3	5	1	Transición ENVIAR	ENVIAR	ENVIADA	\N	2	2026-10-04 21:06:10.982226
4	5	1	Transición REVISAR	REVISAR	EN_REVISION	\N	2	2026-10-04 21:06:11.23337
5	6	1	Transición ENVIAR	ENVIAR	ENVIADA	\N	2	2026-10-04 21:07:01.247589
6	6	1	Transición REVISAR	REVISAR	EN_REVISION	\N	2	2026-10-04 21:07:01.424303
7	6	1	Transición OBSERVAR	OBSERVAR	OBSERVADA	Falta documento X	2	2026-10-04 21:07:01.630425
8	6	1	Transición CORREGIR	CORREGIR	EN_REVISION	\N	2	2026-10-04 21:07:01.795674
9	6	1	Transición INICIAR_APROBACION	INICIAR_APROBACION	EN_APROBACION	\N	2	2026-10-04 21:07:02.224558
10	6	1	Aprobación ugr	APROBAR	EN_APROBACION	\N	2	2026-10-04 21:07:02.397719
11	6	1	Aprobación alcalde	APROBAR	EN_APROBACION	\N	2	2026-10-04 21:07:02.547326
12	6	1	Aprobación dgr	APROBAR	EN_APROBACION	\N	2	2026-10-04 21:07:02.732759
13	6	1	Aprobación videcid	APROBAR	EN_APROBACION	\N	2	2026-10-04 21:07:02.880301
14	6	1	Aprobación direccion	APROBAR	EN_APROBACION	\N	2	2026-10-04 21:07:03.033863
15	6	2	Aprobación institucional completada	APROBADA	APROBADA	Todos los niveles aprobados	2	2026-10-04 21:07:03.033863
16	6	1	Autorización de ayuda	AUTORIZAR	AUTORIZADA	\N	2	2026-10-04 21:07:03.28308
17	6	1	Cierre de solicitud	CERRAR	CERRADA	\N	2	2026-10-04 21:07:03.475267
18	7	1	Transición ENVIAR	ENVIAR	ENVIADA	\N	28	2026-10-05 12:32:15.320629
\.


--
-- Data for Name: cat_modalidad; Type: TABLE DATA; Schema: rida; Owner: sinagersat
--

COPY rida.cat_modalidad (id_modalidad, codigo, nombre, descripcion, orden, activo) FROM stdin;
1	AYUDA_HUMANITARIA	Ayuda Humanitaria	Entrega de bienes de asistencia humanitaria a familias damnificadas desde los almacenes de VIDECI	1	t
2	RESPUESTA_RAPIDA_UMEE	Respuesta Rápida UMEE	Equipamiento y logística para la Unidad Militar de Emergencias y unidades de respuesta inmediata	2	t
3	REHABILITACION_INSUMOS	Rehabilitación-Insumos	Entrega de insumos de rehabilitación a familias damnificadas para reparación a corto plazo	3	t
4	REHABILITACION_RECONSTRUCCION	Rehabilitación-Reconstrucción	Contratación de empresas para servicios de rehabilitación o reconstrucción (Ley N.º 602)	4	t
\.


--
-- Data for Name: solicitud; Type: TABLE DATA; Schema: rida; Owner: sinagersat
--

COPY rida.solicitud (id_solicitud, id_formulario, id_modalidad, etapa, id_municipio, id_departamento, fecha_inicio, aprob_ugr, aprob_ugr_fecha, aprob_ugr_por, aprob_alcalde, aprob_alcalde_fecha, aprob_alcalde_por, aprob_dgr, aprob_dgr_fecha, aprob_dgr_por, aprob_videcid, aprob_videcid_fecha, aprob_videcid_por, aprob_direccion, aprob_direccion_fecha, aprob_direccion_por, observaciones, fecha_cierre, id_usuario_crea) FROM stdin;
4	28	1	EN_REVISION	20101	2	2026-10-04 20:57:44.383539	f	\N	\N	f	\N	\N	f	\N	\N	f	\N	\N	f	\N	\N	\N	\N	2
5	28	1	EN_REVISION	20101	2	2026-10-04 21:06:10.466278	f	\N	\N	f	\N	\N	f	\N	\N	f	\N	\N	f	\N	\N	\N	\N	2
6	29	1	CERRADA	20101	2	2026-10-04 21:06:30.842847	t	2026-10-04 21:07:02.397719	2	t	2026-10-04 21:07:02.547326	2	t	2026-10-04 21:07:02.732759	2	t	2026-10-04 21:07:02.880301	2	t	2026-10-04 21:07:03.033863	2	\N	2026-10-04 21:07:03.475267	2
7	35	1	ENVIADA	70101	7	2026-10-05 11:55:53.910986	f	\N	\N	f	\N	\N	f	\N	\N	f	\N	\N	f	\N	\N	\N	\N	28
\.


--
-- Name: bitacora_id_bitacora_seq; Type: SEQUENCE SET; Schema: rida; Owner: sinagersat
--

SELECT pg_catalog.setval('rida.bitacora_id_bitacora_seq', 18, true);


--
-- Name: cat_modalidad_id_modalidad_seq; Type: SEQUENCE SET; Schema: rida; Owner: sinagersat
--

SELECT pg_catalog.setval('rida.cat_modalidad_id_modalidad_seq', 8, true);


--
-- Name: solicitud_id_solicitud_seq; Type: SEQUENCE SET; Schema: rida; Owner: sinagersat
--

SELECT pg_catalog.setval('rida.solicitud_id_solicitud_seq', 7, true);


--
-- Name: bitacora bitacora_pkey; Type: CONSTRAINT; Schema: rida; Owner: sinagersat
--

ALTER TABLE ONLY rida.bitacora
    ADD CONSTRAINT bitacora_pkey PRIMARY KEY (id_bitacora);


--
-- Name: cat_modalidad cat_modalidad_codigo_key; Type: CONSTRAINT; Schema: rida; Owner: sinagersat
--

ALTER TABLE ONLY rida.cat_modalidad
    ADD CONSTRAINT cat_modalidad_codigo_key UNIQUE (codigo);


--
-- Name: cat_modalidad cat_modalidad_pkey; Type: CONSTRAINT; Schema: rida; Owner: sinagersat
--

ALTER TABLE ONLY rida.cat_modalidad
    ADD CONSTRAINT cat_modalidad_pkey PRIMARY KEY (id_modalidad);


--
-- Name: solicitud solicitud_pkey; Type: CONSTRAINT; Schema: rida; Owner: sinagersat
--

ALTER TABLE ONLY rida.solicitud
    ADD CONSTRAINT solicitud_pkey PRIMARY KEY (id_solicitud);


--
-- Name: idx_bitacora_id_solicitud; Type: INDEX; Schema: rida; Owner: sinagersat
--

CREATE INDEX idx_bitacora_id_solicitud ON rida.bitacora USING btree (id_solicitud);


--
-- Name: idx_solicitud_etapa; Type: INDEX; Schema: rida; Owner: sinagersat
--

CREATE INDEX idx_solicitud_etapa ON rida.solicitud USING btree (etapa);


--
-- Name: idx_solicitud_id_departamento_id_municipio; Type: INDEX; Schema: rida; Owner: sinagersat
--

CREATE INDEX idx_solicitud_id_departamento_id_municipio ON rida.solicitud USING btree (id_departamento, id_municipio);


--
-- Name: idx_solicitud_id_formulario; Type: INDEX; Schema: rida; Owner: sinagersat
--

CREATE INDEX idx_solicitud_id_formulario ON rida.solicitud USING btree (id_formulario);


--
-- Name: bitacora bitacora_id_solicitud_fkey; Type: FK CONSTRAINT; Schema: rida; Owner: sinagersat
--

ALTER TABLE ONLY rida.bitacora
    ADD CONSTRAINT bitacora_id_solicitud_fkey FOREIGN KEY (id_solicitud) REFERENCES rida.solicitud(id_solicitud);


--
-- Name: bitacora bitacora_id_usuario_fkey; Type: FK CONSTRAINT; Schema: rida; Owner: sinagersat
--

ALTER TABLE ONLY rida.bitacora
    ADD CONSTRAINT bitacora_id_usuario_fkey FOREIGN KEY (id_usuario) REFERENCES usuarios.usuario(id_usuario);


--
-- Name: solicitud solicitud_aprob_alcalde_por_fkey; Type: FK CONSTRAINT; Schema: rida; Owner: sinagersat
--

ALTER TABLE ONLY rida.solicitud
    ADD CONSTRAINT solicitud_aprob_alcalde_por_fkey FOREIGN KEY (aprob_alcalde_por) REFERENCES usuarios.usuario(id_usuario);


--
-- Name: solicitud solicitud_aprob_dgr_por_fkey; Type: FK CONSTRAINT; Schema: rida; Owner: sinagersat
--

ALTER TABLE ONLY rida.solicitud
    ADD CONSTRAINT solicitud_aprob_dgr_por_fkey FOREIGN KEY (aprob_dgr_por) REFERENCES usuarios.usuario(id_usuario);


--
-- Name: solicitud solicitud_aprob_direccion_por_fkey; Type: FK CONSTRAINT; Schema: rida; Owner: sinagersat
--

ALTER TABLE ONLY rida.solicitud
    ADD CONSTRAINT solicitud_aprob_direccion_por_fkey FOREIGN KEY (aprob_direccion_por) REFERENCES usuarios.usuario(id_usuario);


--
-- Name: solicitud solicitud_aprob_ugr_por_fkey; Type: FK CONSTRAINT; Schema: rida; Owner: sinagersat
--

ALTER TABLE ONLY rida.solicitud
    ADD CONSTRAINT solicitud_aprob_ugr_por_fkey FOREIGN KEY (aprob_ugr_por) REFERENCES usuarios.usuario(id_usuario);


--
-- Name: solicitud solicitud_aprob_videcid_por_fkey; Type: FK CONSTRAINT; Schema: rida; Owner: sinagersat
--

ALTER TABLE ONLY rida.solicitud
    ADD CONSTRAINT solicitud_aprob_videcid_por_fkey FOREIGN KEY (aprob_videcid_por) REFERENCES usuarios.usuario(id_usuario);


--
-- Name: solicitud solicitud_id_departamento_fkey; Type: FK CONSTRAINT; Schema: rida; Owner: sinagersat
--

ALTER TABLE ONLY rida.solicitud
    ADD CONSTRAINT solicitud_id_departamento_fkey FOREIGN KEY (id_departamento) REFERENCES shared.departamento(id);


--
-- Name: solicitud solicitud_id_formulario_fkey; Type: FK CONSTRAINT; Schema: rida; Owner: sinagersat
--

ALTER TABLE ONLY rida.solicitud
    ADD CONSTRAINT solicitud_id_formulario_fkey FOREIGN KEY (id_formulario) REFERENCES rida.formulario_rida(id_formulario);


--
-- Name: solicitud solicitud_id_modalidad_fkey; Type: FK CONSTRAINT; Schema: rida; Owner: sinagersat
--

ALTER TABLE ONLY rida.solicitud
    ADD CONSTRAINT solicitud_id_modalidad_fkey FOREIGN KEY (id_modalidad) REFERENCES rida.cat_modalidad(id_modalidad);


--
-- Name: solicitud solicitud_id_municipio_fkey; Type: FK CONSTRAINT; Schema: rida; Owner: sinagersat
--

ALTER TABLE ONLY rida.solicitud
    ADD CONSTRAINT solicitud_id_municipio_fkey FOREIGN KEY (id_municipio) REFERENCES shared.municipio(id);


--
-- Name: solicitud solicitud_id_usuario_crea_fkey; Type: FK CONSTRAINT; Schema: rida; Owner: sinagersat
--

ALTER TABLE ONLY rida.solicitud
    ADD CONSTRAINT solicitud_id_usuario_crea_fkey FOREIGN KEY (id_usuario_crea) REFERENCES usuarios.usuario(id_usuario);


--
-- PostgreSQL database dump complete
--

\unrestrict TlchZK5xIxS70PtJqtVpyeGhT9aJ3h5g0feoB2jNYxgBC1KumJywe4EnMEtQfCZ

