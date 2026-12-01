--
-- PostgreSQL database dump
--

\restrict jNGQ5lvVwhPfHUIwWITm2tAMgIA60jKIbEMxnbTdqoIu58aoNcZNWHkhcbVNKKa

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
-- Name: bitacora; Type: TABLE; Schema: rida; Owner: -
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


--
-- Name: bitacora_id_bitacora_seq; Type: SEQUENCE; Schema: rida; Owner: -
--

CREATE SEQUENCE rida.bitacora_id_bitacora_seq
    START WITH 1
    INCREMENT BY 1
    NO MINVALUE
    NO MAXVALUE
    CACHE 1;


--
-- Name: bitacora_id_bitacora_seq; Type: SEQUENCE OWNED BY; Schema: rida; Owner: -
--

ALTER SEQUENCE rida.bitacora_id_bitacora_seq OWNED BY rida.bitacora.id_bitacora;


--
-- Name: comando_incidente; Type: TABLE; Schema: rida; Owner: -
--

CREATE TABLE rida.comando_incidente (
    id_comando integer NOT NULL,
    id_solicitud integer,
    codigo character varying(20),
    fecha_conformacion timestamp without time zone,
    responsable character varying(150),
    estado character varying(20) DEFAULT 'ACTIVO'::character varying
);


--
-- Name: comando_incidente_id_comando_seq; Type: SEQUENCE; Schema: rida; Owner: -
--

CREATE SEQUENCE rida.comando_incidente_id_comando_seq
    AS integer
    START WITH 1
    INCREMENT BY 1
    NO MINVALUE
    NO MAXVALUE
    CACHE 1;


--
-- Name: comando_incidente_id_comando_seq; Type: SEQUENCE OWNED BY; Schema: rida; Owner: -
--

ALTER SEQUENCE rida.comando_incidente_id_comando_seq OWNED BY rida.comando_incidente.id_comando;


--
-- Name: contratacion; Type: TABLE; Schema: rida; Owner: -
--

CREATE TABLE rida.contratacion (
    id_contratacion integer NOT NULL,
    id_solicitud integer NOT NULL,
    id_proforma integer,
    id_proveedor integer,
    responsable_recepcion character varying(150),
    fecha_inicio date,
    fecha_fin date,
    codigo_siges character varying(50),
    estado character varying(20) DEFAULT 'EN_EJECUCION'::character varying
);


--
-- Name: contratacion_id_contratacion_seq; Type: SEQUENCE; Schema: rida; Owner: -
--

CREATE SEQUENCE rida.contratacion_id_contratacion_seq
    AS integer
    START WITH 1
    INCREMENT BY 1
    NO MINVALUE
    NO MAXVALUE
    CACHE 1;


--
-- Name: contratacion_id_contratacion_seq; Type: SEQUENCE OWNED BY; Schema: rida; Owner: -
--

ALTER SEQUENCE rida.contratacion_id_contratacion_seq OWNED BY rida.contratacion.id_contratacion;


--
-- Name: entrega; Type: TABLE; Schema: rida; Owner: -
--

CREATE TABLE rida.entrega (
    id_entrega integer NOT NULL,
    id_solicitud integer NOT NULL,
    id_almacen integer,
    tipo character varying(30),
    id_unidad_militar integer,
    responsable character varying(150),
    transporte character varying(100),
    placa character varying(20),
    fecha_salida timestamp without time zone,
    fecha_entrega timestamp without time zone,
    estado character varying(20) DEFAULT 'AUTORIZADA'::character varying,
    observaciones text,
    CONSTRAINT entrega_tipo_check CHECK (((tipo)::text = ANY ((ARRAY['AYUDA_HUMANITARIA'::character varying, 'INSUMOS_REHABILITACION'::character varying, 'EQUIPAMIENTO_UMEE'::character varying])::text[])))
);


--
-- Name: entrega_beneficiario; Type: TABLE; Schema: rida; Owner: -
--

CREATE TABLE rida.entrega_beneficiario (
    id_entrega_beneficiario integer NOT NULL,
    id_entrega integer NOT NULL,
    id_familia integer NOT NULL,
    id_articulo integer,
    cantidad numeric(12,2) NOT NULL,
    fecha date,
    evidencia character varying(500),
    firma_digital boolean DEFAULT false,
    observaciones text
);


--
-- Name: entrega_beneficiario_id_entrega_beneficiario_seq; Type: SEQUENCE; Schema: rida; Owner: -
--

CREATE SEQUENCE rida.entrega_beneficiario_id_entrega_beneficiario_seq
    AS integer
    START WITH 1
    INCREMENT BY 1
    NO MINVALUE
    NO MAXVALUE
    CACHE 1;


--
-- Name: entrega_beneficiario_id_entrega_beneficiario_seq; Type: SEQUENCE OWNED BY; Schema: rida; Owner: -
--

ALTER SEQUENCE rida.entrega_beneficiario_id_entrega_beneficiario_seq OWNED BY rida.entrega_beneficiario.id_entrega_beneficiario;


--
-- Name: entrega_detalle; Type: TABLE; Schema: rida; Owner: -
--

CREATE TABLE rida.entrega_detalle (
    id_detalle integer NOT NULL,
    id_entrega integer NOT NULL,
    id_articulo integer NOT NULL,
    cantidad numeric(12,2) NOT NULL,
    peso_kg numeric(12,2),
    valor_bs numeric(14,2)
);


--
-- Name: entrega_detalle_id_detalle_seq; Type: SEQUENCE; Schema: rida; Owner: -
--

CREATE SEQUENCE rida.entrega_detalle_id_detalle_seq
    AS integer
    START WITH 1
    INCREMENT BY 1
    NO MINVALUE
    NO MAXVALUE
    CACHE 1;


--
-- Name: entrega_detalle_id_detalle_seq; Type: SEQUENCE OWNED BY; Schema: rida; Owner: -
--

ALTER SEQUENCE rida.entrega_detalle_id_detalle_seq OWNED BY rida.entrega_detalle.id_detalle;


--
-- Name: entrega_id_entrega_seq; Type: SEQUENCE; Schema: rida; Owner: -
--

CREATE SEQUENCE rida.entrega_id_entrega_seq
    AS integer
    START WITH 1
    INCREMENT BY 1
    NO MINVALUE
    NO MAXVALUE
    CACHE 1;


--
-- Name: entrega_id_entrega_seq; Type: SEQUENCE OWNED BY; Schema: rida; Owner: -
--

ALTER SEQUENCE rida.entrega_id_entrega_seq OWNED BY rida.entrega.id_entrega;


--
-- Name: proforma; Type: TABLE; Schema: rida; Owner: -
--

CREATE TABLE rida.proforma (
    id_proforma integer NOT NULL,
    id_solicitud integer NOT NULL,
    id_proveedor integer NOT NULL,
    monto_bs numeric(14,2),
    horas_maquinaria numeric(10,2),
    descripcion_servicio text,
    seleccionada boolean DEFAULT false,
    fecha_presentacion date
);


--
-- Name: proforma_id_proforma_seq; Type: SEQUENCE; Schema: rida; Owner: -
--

CREATE SEQUENCE rida.proforma_id_proforma_seq
    AS integer
    START WITH 1
    INCREMENT BY 1
    NO MINVALUE
    NO MAXVALUE
    CACHE 1;


--
-- Name: proforma_id_proforma_seq; Type: SEQUENCE OWNED BY; Schema: rida; Owner: -
--

ALTER SEQUENCE rida.proforma_id_proforma_seq OWNED BY rida.proforma.id_proforma;


--
-- Name: proyecto; Type: TABLE; Schema: rida; Owner: -
--

CREATE TABLE rida.proyecto (
    id_proyecto integer NOT NULL,
    id_solicitud integer NOT NULL,
    id_sector integer,
    tipo character varying(30),
    nombre character varying(200) NOT NULL,
    descripcion text,
    geom public.geometry(Geometry,4326),
    monto_estimado numeric(14,2),
    moneda character(3) DEFAULT 'BOB'::bpchar,
    fuente_financiamiento character varying(100),
    incorpora_gestion_riesgo boolean DEFAULT true,
    criterios_prospectiva text,
    criterios_correctiva text,
    estado character varying(20) DEFAULT 'EN_EVALUACION'::character varying,
    fecha_inicio date,
    fecha_fin date,
    CONSTRAINT proyecto_tipo_check CHECK (((tipo)::text = ANY ((ARRAY['REHABILITACION'::character varying, 'RECONSTRUCCION'::character varying, 'INSUMOS'::character varying])::text[])))
);


--
-- Name: proyecto_id_proyecto_seq; Type: SEQUENCE; Schema: rida; Owner: -
--

CREATE SEQUENCE rida.proyecto_id_proyecto_seq
    AS integer
    START WITH 1
    INCREMENT BY 1
    NO MINVALUE
    NO MAXVALUE
    CACHE 1;


--
-- Name: proyecto_id_proyecto_seq; Type: SEQUENCE OWNED BY; Schema: rida; Owner: -
--

ALTER SEQUENCE rida.proyecto_id_proyecto_seq OWNED BY rida.proyecto.id_proyecto;


--
-- Name: requerimiento_umee; Type: TABLE; Schema: rida; Owner: -
--

CREATE TABLE rida.requerimiento_umee (
    id_requerimiento integer NOT NULL,
    id_comando integer,
    id_solicitud integer NOT NULL,
    informe_necesidades text,
    prioridad smallint DEFAULT 3,
    fecha date,
    estado character varying(20) DEFAULT 'PENDIENTE'::character varying,
    CONSTRAINT requerimiento_umee_prioridad_check CHECK ((prioridad = ANY (ARRAY[1, 2, 3])))
);


--
-- Name: requerimiento_umee_id_requerimiento_seq; Type: SEQUENCE; Schema: rida; Owner: -
--

CREATE SEQUENCE rida.requerimiento_umee_id_requerimiento_seq
    AS integer
    START WITH 1
    INCREMENT BY 1
    NO MINVALUE
    NO MAXVALUE
    CACHE 1;


--
-- Name: requerimiento_umee_id_requerimiento_seq; Type: SEQUENCE OWNED BY; Schema: rida; Owner: -
--

ALTER SEQUENCE rida.requerimiento_umee_id_requerimiento_seq OWNED BY rida.requerimiento_umee.id_requerimiento;


--
-- Name: solicitud; Type: TABLE; Schema: rida; Owner: -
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


--
-- Name: solicitud_documento; Type: TABLE; Schema: rida; Owner: -
--

CREATE TABLE rida.solicitud_documento (
    id_solicitud_documento integer NOT NULL,
    id_solicitud integer NOT NULL,
    id_requisito integer,
    id_documento bigint NOT NULL,
    id_tipo_documento integer,
    id_usuario_subio integer,
    fecha_subida timestamp without time zone DEFAULT CURRENT_TIMESTAMP,
    valido boolean DEFAULT true,
    observaciones text
);


--
-- Name: solicitud_documento_id_solicitud_documento_seq; Type: SEQUENCE; Schema: rida; Owner: -
--

CREATE SEQUENCE rida.solicitud_documento_id_solicitud_documento_seq
    AS integer
    START WITH 1
    INCREMENT BY 1
    NO MINVALUE
    NO MAXVALUE
    CACHE 1;


--
-- Name: solicitud_documento_id_solicitud_documento_seq; Type: SEQUENCE OWNED BY; Schema: rida; Owner: -
--

ALTER SEQUENCE rida.solicitud_documento_id_solicitud_documento_seq OWNED BY rida.solicitud_documento.id_solicitud_documento;


--
-- Name: solicitud_id_solicitud_seq; Type: SEQUENCE; Schema: rida; Owner: -
--

CREATE SEQUENCE rida.solicitud_id_solicitud_seq
    AS integer
    START WITH 1
    INCREMENT BY 1
    NO MINVALUE
    NO MAXVALUE
    CACHE 1;


--
-- Name: solicitud_id_solicitud_seq; Type: SEQUENCE OWNED BY; Schema: rida; Owner: -
--

ALTER SEQUENCE rida.solicitud_id_solicitud_seq OWNED BY rida.solicitud.id_solicitud;


--
-- Name: bitacora id_bitacora; Type: DEFAULT; Schema: rida; Owner: -
--

ALTER TABLE ONLY rida.bitacora ALTER COLUMN id_bitacora SET DEFAULT nextval('rida.bitacora_id_bitacora_seq'::regclass);


--
-- Name: comando_incidente id_comando; Type: DEFAULT; Schema: rida; Owner: -
--

ALTER TABLE ONLY rida.comando_incidente ALTER COLUMN id_comando SET DEFAULT nextval('rida.comando_incidente_id_comando_seq'::regclass);


--
-- Name: contratacion id_contratacion; Type: DEFAULT; Schema: rida; Owner: -
--

ALTER TABLE ONLY rida.contratacion ALTER COLUMN id_contratacion SET DEFAULT nextval('rida.contratacion_id_contratacion_seq'::regclass);


--
-- Name: entrega id_entrega; Type: DEFAULT; Schema: rida; Owner: -
--

ALTER TABLE ONLY rida.entrega ALTER COLUMN id_entrega SET DEFAULT nextval('rida.entrega_id_entrega_seq'::regclass);


--
-- Name: entrega_beneficiario id_entrega_beneficiario; Type: DEFAULT; Schema: rida; Owner: -
--

ALTER TABLE ONLY rida.entrega_beneficiario ALTER COLUMN id_entrega_beneficiario SET DEFAULT nextval('rida.entrega_beneficiario_id_entrega_beneficiario_seq'::regclass);


--
-- Name: entrega_detalle id_detalle; Type: DEFAULT; Schema: rida; Owner: -
--

ALTER TABLE ONLY rida.entrega_detalle ALTER COLUMN id_detalle SET DEFAULT nextval('rida.entrega_detalle_id_detalle_seq'::regclass);


--
-- Name: proforma id_proforma; Type: DEFAULT; Schema: rida; Owner: -
--

ALTER TABLE ONLY rida.proforma ALTER COLUMN id_proforma SET DEFAULT nextval('rida.proforma_id_proforma_seq'::regclass);


--
-- Name: proyecto id_proyecto; Type: DEFAULT; Schema: rida; Owner: -
--

ALTER TABLE ONLY rida.proyecto ALTER COLUMN id_proyecto SET DEFAULT nextval('rida.proyecto_id_proyecto_seq'::regclass);


--
-- Name: requerimiento_umee id_requerimiento; Type: DEFAULT; Schema: rida; Owner: -
--

ALTER TABLE ONLY rida.requerimiento_umee ALTER COLUMN id_requerimiento SET DEFAULT nextval('rida.requerimiento_umee_id_requerimiento_seq'::regclass);


--
-- Name: solicitud id_solicitud; Type: DEFAULT; Schema: rida; Owner: -
--

ALTER TABLE ONLY rida.solicitud ALTER COLUMN id_solicitud SET DEFAULT nextval('rida.solicitud_id_solicitud_seq'::regclass);


--
-- Name: solicitud_documento id_solicitud_documento; Type: DEFAULT; Schema: rida; Owner: -
--

ALTER TABLE ONLY rida.solicitud_documento ALTER COLUMN id_solicitud_documento SET DEFAULT nextval('rida.solicitud_documento_id_solicitud_documento_seq'::regclass);


--
-- Data for Name: bitacora; Type: TABLE DATA; Schema: rida; Owner: -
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
-- Data for Name: comando_incidente; Type: TABLE DATA; Schema: rida; Owner: -
--

COPY rida.comando_incidente (id_comando, id_solicitud, codigo, fecha_conformacion, responsable, estado) FROM stdin;
\.


--
-- Data for Name: contratacion; Type: TABLE DATA; Schema: rida; Owner: -
--

COPY rida.contratacion (id_contratacion, id_solicitud, id_proforma, id_proveedor, responsable_recepcion, fecha_inicio, fecha_fin, codigo_siges, estado) FROM stdin;
\.


--
-- Data for Name: entrega; Type: TABLE DATA; Schema: rida; Owner: -
--

COPY rida.entrega (id_entrega, id_solicitud, id_almacen, tipo, id_unidad_militar, responsable, transporte, placa, fecha_salida, fecha_entrega, estado, observaciones) FROM stdin;
\.


--
-- Data for Name: entrega_beneficiario; Type: TABLE DATA; Schema: rida; Owner: -
--

COPY rida.entrega_beneficiario (id_entrega_beneficiario, id_entrega, id_familia, id_articulo, cantidad, fecha, evidencia, firma_digital, observaciones) FROM stdin;
\.


--
-- Data for Name: entrega_detalle; Type: TABLE DATA; Schema: rida; Owner: -
--

COPY rida.entrega_detalle (id_detalle, id_entrega, id_articulo, cantidad, peso_kg, valor_bs) FROM stdin;
\.


--
-- Data for Name: proforma; Type: TABLE DATA; Schema: rida; Owner: -
--

COPY rida.proforma (id_proforma, id_solicitud, id_proveedor, monto_bs, horas_maquinaria, descripcion_servicio, seleccionada, fecha_presentacion) FROM stdin;
\.


--
-- Data for Name: proyecto; Type: TABLE DATA; Schema: rida; Owner: -
--

COPY rida.proyecto (id_proyecto, id_solicitud, id_sector, tipo, nombre, descripcion, geom, monto_estimado, moneda, fuente_financiamiento, incorpora_gestion_riesgo, criterios_prospectiva, criterios_correctiva, estado, fecha_inicio, fecha_fin) FROM stdin;
\.


--
-- Data for Name: requerimiento_umee; Type: TABLE DATA; Schema: rida; Owner: -
--

COPY rida.requerimiento_umee (id_requerimiento, id_comando, id_solicitud, informe_necesidades, prioridad, fecha, estado) FROM stdin;
\.


--
-- Data for Name: solicitud; Type: TABLE DATA; Schema: rida; Owner: -
--

COPY rida.solicitud (id_solicitud, id_formulario, id_modalidad, etapa, id_municipio, id_departamento, fecha_inicio, aprob_ugr, aprob_ugr_fecha, aprob_ugr_por, aprob_alcalde, aprob_alcalde_fecha, aprob_alcalde_por, aprob_dgr, aprob_dgr_fecha, aprob_dgr_por, aprob_videcid, aprob_videcid_fecha, aprob_videcid_por, aprob_direccion, aprob_direccion_fecha, aprob_direccion_por, observaciones, fecha_cierre, id_usuario_crea) FROM stdin;
4	28	1	EN_REVISION	20101	2	2026-10-04 20:57:44.383539	f	\N	\N	f	\N	\N	f	\N	\N	f	\N	\N	f	\N	\N	\N	\N	2
6	29	1	CERRADA	20101	2	2026-10-04 21:06:30.842847	t	2026-10-04 21:07:02.397719	2	t	2026-10-04 21:07:02.547326	2	t	2026-10-04 21:07:02.732759	2	t	2026-10-04 21:07:02.880301	2	t	2026-10-04 21:07:03.033863	2	\N	2026-10-04 21:07:03.475267	2
7	35	1	ENVIADA	70101	7	2026-10-05 11:55:53.910986	f	\N	\N	f	\N	\N	f	\N	\N	f	\N	\N	f	\N	\N	\N	\N	28
5	28	1	EN_REVISION	20101	2	2026-10-04 21:06:10.466278	f	\N	\N	f	\N	\N	f	\N	\N	f	\N	\N	f	\N	\N	\N	\N	2
\.


--
-- Data for Name: solicitud_documento; Type: TABLE DATA; Schema: rida; Owner: -
--

COPY rida.solicitud_documento (id_solicitud_documento, id_solicitud, id_requisito, id_documento, id_tipo_documento, id_usuario_subio, fecha_subida, valido, observaciones) FROM stdin;
3	6	1	60	\N	2	2026-10-04 21:06:31.270752	t	\N
\.


--
-- Name: bitacora_id_bitacora_seq; Type: SEQUENCE SET; Schema: rida; Owner: -
--

SELECT pg_catalog.setval('rida.bitacora_id_bitacora_seq', 30, true);


--
-- Name: comando_incidente_id_comando_seq; Type: SEQUENCE SET; Schema: rida; Owner: -
--

SELECT pg_catalog.setval('rida.comando_incidente_id_comando_seq', 1, false);


--
-- Name: contratacion_id_contratacion_seq; Type: SEQUENCE SET; Schema: rida; Owner: -
--

SELECT pg_catalog.setval('rida.contratacion_id_contratacion_seq', 1, false);


--
-- Name: entrega_beneficiario_id_entrega_beneficiario_seq; Type: SEQUENCE SET; Schema: rida; Owner: -
--

SELECT pg_catalog.setval('rida.entrega_beneficiario_id_entrega_beneficiario_seq', 1, false);


--
-- Name: entrega_detalle_id_detalle_seq; Type: SEQUENCE SET; Schema: rida; Owner: -
--

SELECT pg_catalog.setval('rida.entrega_detalle_id_detalle_seq', 1, false);


--
-- Name: entrega_id_entrega_seq; Type: SEQUENCE SET; Schema: rida; Owner: -
--

SELECT pg_catalog.setval('rida.entrega_id_entrega_seq', 1, false);


--
-- Name: proforma_id_proforma_seq; Type: SEQUENCE SET; Schema: rida; Owner: -
--

SELECT pg_catalog.setval('rida.proforma_id_proforma_seq', 1, false);


--
-- Name: proyecto_id_proyecto_seq; Type: SEQUENCE SET; Schema: rida; Owner: -
--

SELECT pg_catalog.setval('rida.proyecto_id_proyecto_seq', 1, false);


--
-- Name: requerimiento_umee_id_requerimiento_seq; Type: SEQUENCE SET; Schema: rida; Owner: -
--

SELECT pg_catalog.setval('rida.requerimiento_umee_id_requerimiento_seq', 1, false);


--
-- Name: solicitud_documento_id_solicitud_documento_seq; Type: SEQUENCE SET; Schema: rida; Owner: -
--

SELECT pg_catalog.setval('rida.solicitud_documento_id_solicitud_documento_seq', 3, true);


--
-- Name: solicitud_id_solicitud_seq; Type: SEQUENCE SET; Schema: rida; Owner: -
--

SELECT pg_catalog.setval('rida.solicitud_id_solicitud_seq', 7, true);


--
-- Name: bitacora bitacora_pkey; Type: CONSTRAINT; Schema: rida; Owner: -
--

ALTER TABLE ONLY rida.bitacora
    ADD CONSTRAINT bitacora_pkey PRIMARY KEY (id_bitacora);


--
-- Name: comando_incidente comando_incidente_codigo_key; Type: CONSTRAINT; Schema: rida; Owner: -
--

ALTER TABLE ONLY rida.comando_incidente
    ADD CONSTRAINT comando_incidente_codigo_key UNIQUE (codigo);


--
-- Name: comando_incidente comando_incidente_pkey; Type: CONSTRAINT; Schema: rida; Owner: -
--

ALTER TABLE ONLY rida.comando_incidente
    ADD CONSTRAINT comando_incidente_pkey PRIMARY KEY (id_comando);


--
-- Name: contratacion contratacion_pkey; Type: CONSTRAINT; Schema: rida; Owner: -
--

ALTER TABLE ONLY rida.contratacion
    ADD CONSTRAINT contratacion_pkey PRIMARY KEY (id_contratacion);


--
-- Name: entrega_beneficiario entrega_beneficiario_pkey; Type: CONSTRAINT; Schema: rida; Owner: -
--

ALTER TABLE ONLY rida.entrega_beneficiario
    ADD CONSTRAINT entrega_beneficiario_pkey PRIMARY KEY (id_entrega_beneficiario);


--
-- Name: entrega_detalle entrega_detalle_pkey; Type: CONSTRAINT; Schema: rida; Owner: -
--

ALTER TABLE ONLY rida.entrega_detalle
    ADD CONSTRAINT entrega_detalle_pkey PRIMARY KEY (id_detalle);


--
-- Name: entrega entrega_pkey; Type: CONSTRAINT; Schema: rida; Owner: -
--

ALTER TABLE ONLY rida.entrega
    ADD CONSTRAINT entrega_pkey PRIMARY KEY (id_entrega);


--
-- Name: proforma proforma_pkey; Type: CONSTRAINT; Schema: rida; Owner: -
--

ALTER TABLE ONLY rida.proforma
    ADD CONSTRAINT proforma_pkey PRIMARY KEY (id_proforma);


--
-- Name: proyecto proyecto_pkey; Type: CONSTRAINT; Schema: rida; Owner: -
--

ALTER TABLE ONLY rida.proyecto
    ADD CONSTRAINT proyecto_pkey PRIMARY KEY (id_proyecto);


--
-- Name: requerimiento_umee requerimiento_umee_pkey; Type: CONSTRAINT; Schema: rida; Owner: -
--

ALTER TABLE ONLY rida.requerimiento_umee
    ADD CONSTRAINT requerimiento_umee_pkey PRIMARY KEY (id_requerimiento);


--
-- Name: solicitud_documento solicitud_documento_pkey; Type: CONSTRAINT; Schema: rida; Owner: -
--

ALTER TABLE ONLY rida.solicitud_documento
    ADD CONSTRAINT solicitud_documento_pkey PRIMARY KEY (id_solicitud_documento);


--
-- Name: solicitud solicitud_pkey; Type: CONSTRAINT; Schema: rida; Owner: -
--

ALTER TABLE ONLY rida.solicitud
    ADD CONSTRAINT solicitud_pkey PRIMARY KEY (id_solicitud);


--
-- Name: idx_bitacora_id_solicitud; Type: INDEX; Schema: rida; Owner: -
--

CREATE INDEX idx_bitacora_id_solicitud ON rida.bitacora USING btree (id_solicitud);


--
-- Name: idx_entrega_id_solicitud; Type: INDEX; Schema: rida; Owner: -
--

CREATE INDEX idx_entrega_id_solicitud ON rida.entrega USING btree (id_solicitud);


--
-- Name: idx_proyecto_geom; Type: INDEX; Schema: rida; Owner: -
--

CREATE INDEX idx_proyecto_geom ON rida.proyecto USING gist (geom);


--
-- Name: idx_solicitud_documento_id_solicitud; Type: INDEX; Schema: rida; Owner: -
--

CREATE INDEX idx_solicitud_documento_id_solicitud ON rida.solicitud_documento USING btree (id_solicitud);


--
-- Name: idx_solicitud_etapa; Type: INDEX; Schema: rida; Owner: -
--

CREATE INDEX idx_solicitud_etapa ON rida.solicitud USING btree (etapa);


--
-- Name: idx_solicitud_id_departamento_id_municipio; Type: INDEX; Schema: rida; Owner: -
--

CREATE INDEX idx_solicitud_id_departamento_id_municipio ON rida.solicitud USING btree (id_departamento, id_municipio);


--
-- Name: idx_solicitud_id_formulario; Type: INDEX; Schema: rida; Owner: -
--

CREATE INDEX idx_solicitud_id_formulario ON rida.solicitud USING btree (id_formulario);


--
-- Name: bitacora bitacora_id_solicitud_fkey; Type: FK CONSTRAINT; Schema: rida; Owner: -
--

ALTER TABLE ONLY rida.bitacora
    ADD CONSTRAINT bitacora_id_solicitud_fkey FOREIGN KEY (id_solicitud) REFERENCES rida.solicitud(id_solicitud);


--
-- Name: bitacora bitacora_id_usuario_fkey; Type: FK CONSTRAINT; Schema: rida; Owner: -
--

ALTER TABLE ONLY rida.bitacora
    ADD CONSTRAINT bitacora_id_usuario_fkey FOREIGN KEY (id_usuario) REFERENCES usuarios.usuario(id_usuario);


--
-- Name: comando_incidente comando_incidente_id_solicitud_fkey; Type: FK CONSTRAINT; Schema: rida; Owner: -
--

ALTER TABLE ONLY rida.comando_incidente
    ADD CONSTRAINT comando_incidente_id_solicitud_fkey FOREIGN KEY (id_solicitud) REFERENCES rida.solicitud(id_solicitud);


--
-- Name: contratacion contratacion_id_proforma_fkey; Type: FK CONSTRAINT; Schema: rida; Owner: -
--

ALTER TABLE ONLY rida.contratacion
    ADD CONSTRAINT contratacion_id_proforma_fkey FOREIGN KEY (id_proforma) REFERENCES rida.proforma(id_proforma);


--
-- Name: contratacion contratacion_id_proveedor_fkey; Type: FK CONSTRAINT; Schema: rida; Owner: -
--

ALTER TABLE ONLY rida.contratacion
    ADD CONSTRAINT contratacion_id_proveedor_fkey FOREIGN KEY (id_proveedor) REFERENCES rida.proveedor(id_proveedor);


--
-- Name: contratacion contratacion_id_solicitud_fkey; Type: FK CONSTRAINT; Schema: rida; Owner: -
--

ALTER TABLE ONLY rida.contratacion
    ADD CONSTRAINT contratacion_id_solicitud_fkey FOREIGN KEY (id_solicitud) REFERENCES rida.solicitud(id_solicitud);


--
-- Name: entrega_beneficiario entrega_beneficiario_id_articulo_fkey; Type: FK CONSTRAINT; Schema: rida; Owner: -
--

ALTER TABLE ONLY rida.entrega_beneficiario
    ADD CONSTRAINT entrega_beneficiario_id_articulo_fkey FOREIGN KEY (id_articulo) REFERENCES rida.cat_articulo(id_articulo);


--
-- Name: entrega_beneficiario entrega_beneficiario_id_entrega_fkey; Type: FK CONSTRAINT; Schema: rida; Owner: -
--

ALTER TABLE ONLY rida.entrega_beneficiario
    ADD CONSTRAINT entrega_beneficiario_id_entrega_fkey FOREIGN KEY (id_entrega) REFERENCES rida.entrega(id_entrega);


--
-- Name: entrega_beneficiario entrega_beneficiario_id_familia_fkey; Type: FK CONSTRAINT; Schema: rida; Owner: -
--

ALTER TABLE ONLY rida.entrega_beneficiario
    ADD CONSTRAINT entrega_beneficiario_id_familia_fkey FOREIGN KEY (id_familia) REFERENCES rida.familia(id_familia);


--
-- Name: entrega_detalle entrega_detalle_id_articulo_fkey; Type: FK CONSTRAINT; Schema: rida; Owner: -
--

ALTER TABLE ONLY rida.entrega_detalle
    ADD CONSTRAINT entrega_detalle_id_articulo_fkey FOREIGN KEY (id_articulo) REFERENCES rida.cat_articulo(id_articulo);


--
-- Name: entrega_detalle entrega_detalle_id_entrega_fkey; Type: FK CONSTRAINT; Schema: rida; Owner: -
--

ALTER TABLE ONLY rida.entrega_detalle
    ADD CONSTRAINT entrega_detalle_id_entrega_fkey FOREIGN KEY (id_entrega) REFERENCES rida.entrega(id_entrega);


--
-- Name: entrega entrega_id_almacen_fkey; Type: FK CONSTRAINT; Schema: rida; Owner: -
--

ALTER TABLE ONLY rida.entrega
    ADD CONSTRAINT entrega_id_almacen_fkey FOREIGN KEY (id_almacen) REFERENCES rida.cat_almacen(id_almacen);


--
-- Name: entrega entrega_id_solicitud_fkey; Type: FK CONSTRAINT; Schema: rida; Owner: -
--

ALTER TABLE ONLY rida.entrega
    ADD CONSTRAINT entrega_id_solicitud_fkey FOREIGN KEY (id_solicitud) REFERENCES rida.solicitud(id_solicitud);


--
-- Name: entrega entrega_id_unidad_militar_fkey; Type: FK CONSTRAINT; Schema: rida; Owner: -
--

ALTER TABLE ONLY rida.entrega
    ADD CONSTRAINT entrega_id_unidad_militar_fkey FOREIGN KEY (id_unidad_militar) REFERENCES rida.cat_unidad_militar(id_unidad);


--
-- Name: proforma proforma_id_proveedor_fkey; Type: FK CONSTRAINT; Schema: rida; Owner: -
--

ALTER TABLE ONLY rida.proforma
    ADD CONSTRAINT proforma_id_proveedor_fkey FOREIGN KEY (id_proveedor) REFERENCES rida.proveedor(id_proveedor);


--
-- Name: proforma proforma_id_solicitud_fkey; Type: FK CONSTRAINT; Schema: rida; Owner: -
--

ALTER TABLE ONLY rida.proforma
    ADD CONSTRAINT proforma_id_solicitud_fkey FOREIGN KEY (id_solicitud) REFERENCES rida.solicitud(id_solicitud);


--
-- Name: proyecto proyecto_id_sector_fkey; Type: FK CONSTRAINT; Schema: rida; Owner: -
--

ALTER TABLE ONLY rida.proyecto
    ADD CONSTRAINT proyecto_id_sector_fkey FOREIGN KEY (id_sector) REFERENCES rida.cat_sector(id_sector);


--
-- Name: proyecto proyecto_id_solicitud_fkey; Type: FK CONSTRAINT; Schema: rida; Owner: -
--

ALTER TABLE ONLY rida.proyecto
    ADD CONSTRAINT proyecto_id_solicitud_fkey FOREIGN KEY (id_solicitud) REFERENCES rida.solicitud(id_solicitud);


--
-- Name: requerimiento_umee requerimiento_umee_id_comando_fkey; Type: FK CONSTRAINT; Schema: rida; Owner: -
--

ALTER TABLE ONLY rida.requerimiento_umee
    ADD CONSTRAINT requerimiento_umee_id_comando_fkey FOREIGN KEY (id_comando) REFERENCES rida.comando_incidente(id_comando);


--
-- Name: requerimiento_umee requerimiento_umee_id_solicitud_fkey; Type: FK CONSTRAINT; Schema: rida; Owner: -
--

ALTER TABLE ONLY rida.requerimiento_umee
    ADD CONSTRAINT requerimiento_umee_id_solicitud_fkey FOREIGN KEY (id_solicitud) REFERENCES rida.solicitud(id_solicitud);


--
-- Name: solicitud solicitud_aprob_alcalde_por_fkey; Type: FK CONSTRAINT; Schema: rida; Owner: -
--

ALTER TABLE ONLY rida.solicitud
    ADD CONSTRAINT solicitud_aprob_alcalde_por_fkey FOREIGN KEY (aprob_alcalde_por) REFERENCES usuarios.usuario(id_usuario);


--
-- Name: solicitud solicitud_aprob_dgr_por_fkey; Type: FK CONSTRAINT; Schema: rida; Owner: -
--

ALTER TABLE ONLY rida.solicitud
    ADD CONSTRAINT solicitud_aprob_dgr_por_fkey FOREIGN KEY (aprob_dgr_por) REFERENCES usuarios.usuario(id_usuario);


--
-- Name: solicitud solicitud_aprob_direccion_por_fkey; Type: FK CONSTRAINT; Schema: rida; Owner: -
--

ALTER TABLE ONLY rida.solicitud
    ADD CONSTRAINT solicitud_aprob_direccion_por_fkey FOREIGN KEY (aprob_direccion_por) REFERENCES usuarios.usuario(id_usuario);


--
-- Name: solicitud solicitud_aprob_ugr_por_fkey; Type: FK CONSTRAINT; Schema: rida; Owner: -
--

ALTER TABLE ONLY rida.solicitud
    ADD CONSTRAINT solicitud_aprob_ugr_por_fkey FOREIGN KEY (aprob_ugr_por) REFERENCES usuarios.usuario(id_usuario);


--
-- Name: solicitud solicitud_aprob_videcid_por_fkey; Type: FK CONSTRAINT; Schema: rida; Owner: -
--

ALTER TABLE ONLY rida.solicitud
    ADD CONSTRAINT solicitud_aprob_videcid_por_fkey FOREIGN KEY (aprob_videcid_por) REFERENCES usuarios.usuario(id_usuario);


--
-- Name: solicitud_documento solicitud_documento_id_documento_fkey; Type: FK CONSTRAINT; Schema: rida; Owner: -
--

ALTER TABLE ONLY rida.solicitud_documento
    ADD CONSTRAINT solicitud_documento_id_documento_fkey FOREIGN KEY (id_documento) REFERENCES repositorio.documentos(id_documento);


--
-- Name: solicitud_documento solicitud_documento_id_requisito_fkey; Type: FK CONSTRAINT; Schema: rida; Owner: -
--

ALTER TABLE ONLY rida.solicitud_documento
    ADD CONSTRAINT solicitud_documento_id_requisito_fkey FOREIGN KEY (id_requisito) REFERENCES rida.cat_requisito(id_requisito);


--
-- Name: solicitud_documento solicitud_documento_id_solicitud_fkey; Type: FK CONSTRAINT; Schema: rida; Owner: -
--

ALTER TABLE ONLY rida.solicitud_documento
    ADD CONSTRAINT solicitud_documento_id_solicitud_fkey FOREIGN KEY (id_solicitud) REFERENCES rida.solicitud(id_solicitud);


--
-- Name: solicitud_documento solicitud_documento_id_tipo_documento_fkey; Type: FK CONSTRAINT; Schema: rida; Owner: -
--

ALTER TABLE ONLY rida.solicitud_documento
    ADD CONSTRAINT solicitud_documento_id_tipo_documento_fkey FOREIGN KEY (id_tipo_documento) REFERENCES repositorio.tipo_documento(id_tipo_documento);


--
-- Name: solicitud_documento solicitud_documento_id_usuario_subio_fkey; Type: FK CONSTRAINT; Schema: rida; Owner: -
--

ALTER TABLE ONLY rida.solicitud_documento
    ADD CONSTRAINT solicitud_documento_id_usuario_subio_fkey FOREIGN KEY (id_usuario_subio) REFERENCES usuarios.usuario(id_usuario);


--
-- Name: solicitud solicitud_id_departamento_fkey; Type: FK CONSTRAINT; Schema: rida; Owner: -
--

ALTER TABLE ONLY rida.solicitud
    ADD CONSTRAINT solicitud_id_departamento_fkey FOREIGN KEY (id_departamento) REFERENCES shared.departamento(id);


--
-- Name: solicitud solicitud_id_formulario_fkey; Type: FK CONSTRAINT; Schema: rida; Owner: -
--

ALTER TABLE ONLY rida.solicitud
    ADD CONSTRAINT solicitud_id_formulario_fkey FOREIGN KEY (id_formulario) REFERENCES rida.formulario_rida(id_formulario);


--
-- Name: solicitud solicitud_id_modalidad_fkey; Type: FK CONSTRAINT; Schema: rida; Owner: -
--

ALTER TABLE ONLY rida.solicitud
    ADD CONSTRAINT solicitud_id_modalidad_fkey FOREIGN KEY (id_modalidad) REFERENCES rida.cat_modalidad(id_modalidad);


--
-- Name: solicitud solicitud_id_municipio_fkey; Type: FK CONSTRAINT; Schema: rida; Owner: -
--

ALTER TABLE ONLY rida.solicitud
    ADD CONSTRAINT solicitud_id_municipio_fkey FOREIGN KEY (id_municipio) REFERENCES shared.municipio(id);


--
-- Name: solicitud solicitud_id_usuario_crea_fkey; Type: FK CONSTRAINT; Schema: rida; Owner: -
--

ALTER TABLE ONLY rida.solicitud
    ADD CONSTRAINT solicitud_id_usuario_crea_fkey FOREIGN KEY (id_usuario_crea) REFERENCES usuarios.usuario(id_usuario);


--
-- PostgreSQL database dump complete
--

\unrestrict jNGQ5lvVwhPfHUIwWITm2tAMgIA60jKIbEMxnbTdqoIu58aoNcZNWHkhcbVNKKa

