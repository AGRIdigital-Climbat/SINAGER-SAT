--
-- PostgreSQL database dump
--

\restrict 4CKtTZwKzNV9fRk8bo1TtCgRgKtZ2ZBXThISbzZvBWAWKqhuWe6ZpfVtcm8Y8wN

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
-- Name: edan; Type: SCHEMA; Schema: -; Owner: sinagersat
--

CREATE SCHEMA edan;


ALTER SCHEMA edan OWNER TO sinagersat;

--
-- Name: fn_crear_aprobaciones_edan(); Type: FUNCTION; Schema: edan; Owner: sinagersat
--

CREATE FUNCTION edan.fn_crear_aprobaciones_edan() RETURNS trigger
    LANGUAGE plpgsql
    AS $$
BEGIN
    INSERT INTO edan.aprobaciones_edan (id_edan, nivel, estado)
    SELECT NEW.id_edan, v.nivel, 'pendiente'
    FROM (VALUES ('ugr'), ('alcalde'), ('dgr'), ('videcid')) AS v(nivel)
    ON CONFLICT (id_edan, nivel) DO NOTHING;
    RETURN NEW;
END;
$$;


ALTER FUNCTION edan.fn_crear_aprobaciones_edan() OWNER TO sinagersat;

--
-- Name: FUNCTION fn_crear_aprobaciones_edan(); Type: COMMENT; Schema: edan; Owner: sinagersat
--

COMMENT ON FUNCTION edan.fn_crear_aprobaciones_edan() IS 'Crea las 4 filas de edan.aprobaciones_edan (ugr/alcalde/dgr/videcid) en pendiente cada vez que se inserta un EDAN.';


SET default_tablespace = '';

SET default_table_access_method = heap;

--
-- Name: aprobaciones_edan; Type: TABLE; Schema: edan; Owner: sinagersat
--

CREATE TABLE edan.aprobaciones_edan (
    id_aprobacion bigint NOT NULL,
    id_edan bigint NOT NULL,
    nivel character varying(20) NOT NULL,
    estado character varying(20) DEFAULT 'pendiente'::character varying NOT NULL,
    observacion text,
    id_usuario_ultima_accion integer,
    fecha_ultima_accion timestamp without time zone DEFAULT CURRENT_TIMESTAMP,
    id_usuario_aprobacion integer,
    fecha_aprobacion timestamp without time zone,
    id_usuario_devolucion integer,
    fecha_devolucion timestamp without time zone,
    CONSTRAINT aprobaciones_edan_estado_check CHECK (((estado)::text = ANY ((ARRAY['pendiente'::character varying, 'aprobado'::character varying, 'observado'::character varying, 'espera_correccion'::character varying])::text[]))),
    CONSTRAINT aprobaciones_edan_nivel_check CHECK (((nivel)::text = ANY ((ARRAY['ugr'::character varying, 'alcalde'::character varying, 'dgr'::character varying, 'videcid'::character varying])::text[])))
);


ALTER TABLE edan.aprobaciones_edan OWNER TO sinagersat;

--
-- Name: TABLE aprobaciones_edan; Type: COMMENT; Schema: edan; Owner: sinagersat
--

COMMENT ON TABLE edan.aprobaciones_edan IS 'Aprobaciones del EDAN por nivel (ugr=1 -> alcalde=2 -> dgr=3 -> videcid=4). observacion = motivo de la devolución.';


--
-- Name: COLUMN aprobaciones_edan.id_usuario_ultima_accion; Type: COMMENT; Schema: edan; Owner: sinagersat
--

COMMENT ON COLUMN edan.aprobaciones_edan.id_usuario_ultima_accion IS 'Ultimo usuario que actuo en este nivel (aprobo o devolvio). Auditoria; la API no lo expone. Es derivable del estado y de las columnas de aprobacion/devolucion.';


--
-- Name: COLUMN aprobaciones_edan.fecha_ultima_accion; Type: COMMENT; Schema: edan; Owner: sinagersat
--

COMMENT ON COLUMN edan.aprobaciones_edan.fecha_ultima_accion IS 'Fecha de la ultima accion sobre este nivel. Auditoria; la API no lo expone (usar fecha_aprobacion / fecha_devolucion).';


--
-- Name: COLUMN aprobaciones_edan.id_usuario_aprobacion; Type: COMMENT; Schema: edan; Owner: sinagersat
--

COMMENT ON COLUMN edan.aprobaciones_edan.id_usuario_aprobacion IS 'Quien aprobo este nivel. Se conserva aunque el nivel luego sea devuelto, para no perder la identidad del aprobador.';


--
-- Name: COLUMN aprobaciones_edan.id_usuario_devolucion; Type: COMMENT; Schema: edan; Owner: sinagersat
--

COMMENT ON COLUMN edan.aprobaciones_edan.id_usuario_devolucion IS 'Quien devolvio este nivel. Se limpia al aprobar de nuevo o al resolverse el ciclo de correccion, de modo que el GET refleje el estado actual.';


--
-- Name: aprobaciones_edan_id_aprobacion_seq; Type: SEQUENCE; Schema: edan; Owner: sinagersat
--

CREATE SEQUENCE edan.aprobaciones_edan_id_aprobacion_seq
    START WITH 1
    INCREMENT BY 1
    NO MINVALUE
    NO MAXVALUE
    CACHE 1;


ALTER SEQUENCE edan.aprobaciones_edan_id_aprobacion_seq OWNER TO sinagersat;

--
-- Name: aprobaciones_edan_id_aprobacion_seq; Type: SEQUENCE OWNED BY; Schema: edan; Owner: sinagersat
--

ALTER SEQUENCE edan.aprobaciones_edan_id_aprobacion_seq OWNED BY edan.aprobaciones_edan.id_aprobacion;


--
-- Name: tipo_evento; Type: TABLE; Schema: edan; Owner: sinagersat
--

CREATE TABLE edan.tipo_evento (
    id_tipo_evento integer NOT NULL,
    nombre character varying(50) NOT NULL,
    descripcion text,
    grupo character varying(60),
    categoria character varying(60)
);


ALTER TABLE edan.tipo_evento OWNER TO sinagersat;

--
-- Name: COLUMN tipo_evento.grupo; Type: COMMENT; Schema: edan; Owner: sinagersat
--

COMMENT ON COLUMN edan.tipo_evento.grupo IS 'Grupo del evento (Meteorológico, Hidrológico, Geológico, Biológico, Antrópico y tecnológico, Otro).';


--
-- Name: COLUMN tipo_evento.categoria; Type: COMMENT; Schema: edan; Owner: sinagersat
--

COMMENT ON COLUMN edan.tipo_evento.categoria IS 'Categoría del evento (ej: Tormenta, Inundación, Erupción volcánica).';


--
-- Name: catalogo_tipo_evento_id_tipo_evento_seq; Type: SEQUENCE; Schema: edan; Owner: sinagersat
--

CREATE SEQUENCE edan.catalogo_tipo_evento_id_tipo_evento_seq
    AS integer
    START WITH 1
    INCREMENT BY 1
    NO MINVALUE
    NO MAXVALUE
    CACHE 1;


ALTER SEQUENCE edan.catalogo_tipo_evento_id_tipo_evento_seq OWNER TO sinagersat;

--
-- Name: catalogo_tipo_evento_id_tipo_evento_seq; Type: SEQUENCE OWNED BY; Schema: edan; Owner: sinagersat
--

ALTER SEQUENCE edan.catalogo_tipo_evento_id_tipo_evento_seq OWNED BY edan.tipo_evento.id_tipo_evento;


--
-- Name: edan; Type: TABLE; Schema: edan; Owner: sinagersat
--

CREATE TABLE edan.edan (
    id_edan bigint NOT NULL,
    codigo_edan character varying(30),
    id_departamento integer,
    id_municipio integer,
    fecha_llenado date,
    fecha_evento date,
    hora_evento time without time zone,
    total_poblacion_afectada integer DEFAULT 0,
    total_familias_afectadas integer DEFAULT 0,
    total_familias_damnificadas integer DEFAULT 0,
    fecha_creacion timestamp without time zone DEFAULT CURRENT_TIMESTAMP,
    fecha_modificacion timestamp without time zone DEFAULT CURRENT_TIMESTAMP,
    id_provincia integer,
    id_tipo_evento integer,
    id_estado integer DEFAULT 1 NOT NULL,
    pendiente_eliminacion boolean DEFAULT false NOT NULL,
    pendiente_actualizacion boolean DEFAULT false NOT NULL,
    id_usuario_alcalde integer,
    id_usuario_ugr integer,
    id_local character varying(64),
    procedencia character varying(20) DEFAULT 'sistema'::character varying NOT NULL,
    origen_id character varying(100),
    id_importacion bigint,
    CONSTRAINT edan_procedencia_check CHECK (((procedencia)::text = ANY (ARRAY[('sistema'::character varying)::text, ('excel_legacy'::character varying)::text, ('api_import'::character varying)::text])))
);


ALTER TABLE edan.edan OWNER TO sinagersat;

--
-- Name: TABLE edan; Type: COMMENT; Schema: edan; Owner: sinagersat
--

COMMENT ON TABLE edan.edan IS 'Tabla principal - Evaluación de Daños y Análisis de Necesidades';


--
-- Name: COLUMN edan.procedencia; Type: COMMENT; Schema: edan; Owner: sinagersat
--

COMMENT ON COLUMN edan.edan.procedencia IS 'Origen del registro: sistema (actual), excel_legacy (importado desde BD legacy), api_import (cargado por API).';


--
-- Name: COLUMN edan.origen_id; Type: COMMENT; Schema: edan; Owner: sinagersat
--

COMMENT ON COLUMN edan.edan.origen_id IS 'Identificador del registro en la fuente legacy (ej: ID de la fila del Excel) para deduplicación de reimportaciones.';


--
-- Name: COLUMN edan.id_importacion; Type: COMMENT; Schema: edan; Owner: sinagersat
--

COMMENT ON COLUMN edan.edan.id_importacion IS 'ID del lote (edan.edan_importacion_log) que insertó el registro.';


--
-- Name: edan_id_edan_seq; Type: SEQUENCE; Schema: edan; Owner: sinagersat
--

CREATE SEQUENCE edan.edan_id_edan_seq
    START WITH 1
    INCREMENT BY 1
    NO MINVALUE
    NO MAXVALUE
    CACHE 1;


ALTER SEQUENCE edan.edan_id_edan_seq OWNER TO sinagersat;

--
-- Name: edan_id_edan_seq; Type: SEQUENCE OWNED BY; Schema: edan; Owner: sinagersat
--

ALTER SEQUENCE edan.edan_id_edan_seq OWNED BY edan.edan.id_edan;


--
-- Name: edan_importacion_log; Type: TABLE; Schema: edan; Owner: sinagersat
--

CREATE TABLE edan.edan_importacion_log (
    id_importacion bigint NOT NULL,
    nombre_archivo character varying(255) NOT NULL,
    procedencia character varying(20) DEFAULT 'excel_legacy'::character varying NOT NULL,
    id_usuario integer,
    fecha_importacion timestamp without time zone DEFAULT CURRENT_TIMESTAMP,
    filas_procesadas integer DEFAULT 0 NOT NULL,
    filas_insertadas integer DEFAULT 0 NOT NULL,
    filas_actualizadas integer DEFAULT 0 NOT NULL,
    filas_omitidas integer DEFAULT 0 NOT NULL,
    errores integer DEFAULT 0 NOT NULL,
    detalle jsonb DEFAULT '[]'::jsonb NOT NULL
);


ALTER TABLE edan.edan_importacion_log OWNER TO sinagersat;

--
-- Name: TABLE edan_importacion_log; Type: COMMENT; Schema: edan; Owner: sinagersat
--

COMMENT ON TABLE edan.edan_importacion_log IS 'Registro de cada carga de datos importados (Excel/API). Permite trazabilidad y reimportación.';


--
-- Name: COLUMN edan_importacion_log.nombre_archivo; Type: COMMENT; Schema: edan; Owner: sinagersat
--

COMMENT ON COLUMN edan.edan_importacion_log.nombre_archivo IS 'Nombre del archivo de origen (ej: BDLimpia.xlsx).';


--
-- Name: COLUMN edan_importacion_log.procedencia; Type: COMMENT; Schema: edan; Owner: sinagersat
--

COMMENT ON COLUMN edan.edan_importacion_log.procedencia IS 'Procedencia marcada a los registros de esta carga.';


--
-- Name: COLUMN edan_importacion_log.id_usuario; Type: COMMENT; Schema: edan; Owner: sinagersat
--

COMMENT ON COLUMN edan.edan_importacion_log.id_usuario IS 'Usuario autenticado que ejecutó la importación.';


--
-- Name: COLUMN edan_importacion_log.detalle; Type: COMMENT; Schema: edan; Owner: sinagersat
--

COMMENT ON COLUMN edan.edan_importacion_log.detalle IS 'JSONB con errores por fila (fila, descripción).';


--
-- Name: edan_importacion_log_id_importacion_seq; Type: SEQUENCE; Schema: edan; Owner: sinagersat
--

CREATE SEQUENCE edan.edan_importacion_log_id_importacion_seq
    START WITH 1
    INCREMENT BY 1
    NO MINVALUE
    NO MAXVALUE
    CACHE 1;


ALTER SEQUENCE edan.edan_importacion_log_id_importacion_seq OWNER TO sinagersat;

--
-- Name: edan_importacion_log_id_importacion_seq; Type: SEQUENCE OWNED BY; Schema: edan; Owner: sinagersat
--

ALTER SEQUENCE edan.edan_importacion_log_id_importacion_seq OWNED BY edan.edan_importacion_log.id_importacion;


--
-- Name: edan_localidades; Type: TABLE; Schema: edan; Owner: sinagersat
--

CREATE TABLE edan.edan_localidades (
    id_edan_localidad integer NOT NULL,
    id_edan bigint,
    localidad text DEFAULT ''::character varying NOT NULL,
    imp_poblacion boolean DEFAULT false NOT NULL,
    imp_salud boolean DEFAULT false NOT NULL,
    imp_infraestructura boolean DEFAULT false NOT NULL,
    imp_servicios boolean DEFAULT false NOT NULL,
    imp_educacion boolean DEFAULT false NOT NULL,
    imp_vivienda boolean DEFAULT false NOT NULL,
    imp_agropecuario boolean DEFAULT false NOT NULL,
    imp_proteccion boolean DEFAULT false NOT NULL,
    imp_necesidades boolean DEFAULT false NOT NULL,
    id_tipo_localidad integer,
    id_edan_localidad_estado integer,
    id_tipo_evento integer,
    id_departamento integer,
    id_provincia integer,
    id_municipio integer,
    fecha_llenado date,
    fecha_evento date,
    hora_evento time without time zone,
    total_poblacion_afectada integer DEFAULT 0 NOT NULL,
    total_familias_afectadas integer DEFAULT 0 NOT NULL,
    total_familias_damnificadas integer DEFAULT 0 NOT NULL,
    id_local character varying(64),
    id_usuario integer,
    fecha_modificacion timestamp without time zone DEFAULT CURRENT_TIMESTAMP,
    pendiente_actualizacion boolean DEFAULT false NOT NULL,
    pendiente_eliminacion boolean DEFAULT false NOT NULL,
    imp_impacto_poblacion boolean DEFAULT false,
    imp_salud_establecimientos boolean DEFAULT false,
    imp_danos_viales boolean DEFAULT false,
    imp_danos_infra_publica boolean DEFAULT false,
    imp_servicios_basicos boolean DEFAULT false,
    imp_unidades_educativas boolean DEFAULT false,
    imp_danos_vivienda boolean DEFAULT false,
    imp_danos_agricultura boolean DEFAULT false,
    imp_danos_pecuarios boolean DEFAULT false,
    imp_infra_productiva boolean DEFAULT false,
    imp_primera_respuesta boolean DEFAULT false,
    imp_necesidad_salud boolean DEFAULT false,
    imp_necesidad_humanitaria boolean DEFAULT false,
    procedencia character varying(20) DEFAULT 'sistema'::character varying NOT NULL,
    origen_id character varying(100),
    id_importacion bigint,
    CONSTRAINT edan_localidades_procedencia_check CHECK (((procedencia)::text = ANY (ARRAY[('sistema'::character varying)::text, ('excel_legacy'::character varying)::text, ('api_import'::character varying)::text])))
);


ALTER TABLE edan.edan_localidades OWNER TO sinagersat;

--
-- Name: COLUMN edan_localidades.procedencia; Type: COMMENT; Schema: edan; Owner: sinagersat
--

COMMENT ON COLUMN edan.edan_localidades.procedencia IS 'Origen del registro: sistema (actual), excel_legacy (importado desde BD legacy), api_import (cargado por API).';


--
-- Name: COLUMN edan_localidades.origen_id; Type: COMMENT; Schema: edan; Owner: sinagersat
--

COMMENT ON COLUMN edan.edan_localidades.origen_id IS 'Identificador del registro en la fuente legacy (ej: ID de la fila del Excel) para deduplicación de reimportaciones.';


--
-- Name: COLUMN edan_localidades.id_importacion; Type: COMMENT; Schema: edan; Owner: sinagersat
--

COMMENT ON COLUMN edan.edan_localidades.id_importacion IS 'ID del lote (edan.edan_importacion_log) que insertó el registro.';


--
-- Name: edan_localidades_danos_agricultura; Type: TABLE; Schema: edan; Owner: sinagersat
--

CREATE TABLE edan.edan_localidades_danos_agricultura (
    id_dano_agricultura integer NOT NULL,
    id_edan_localidad bigint NOT NULL,
    tipo_cultivo character varying(200) DEFAULT ''::character varying NOT NULL,
    id_cultivo integer,
    hectareas_afectadas integer DEFAULT 0 NOT NULL,
    hectareas_perdidas integer DEFAULT 0 NOT NULL,
    necesidades_inmediatas text DEFAULT ''::text NOT NULL,
    observaciones text DEFAULT ''::text NOT NULL,
    fotografia character varying(500),
    coordenada_lat numeric(10,8),
    coordenada_lon numeric(11,8),
    id_seccion character varying(50),
    fecha_modificacion timestamp with time zone DEFAULT now() NOT NULL
);


ALTER TABLE edan.edan_localidades_danos_agricultura OWNER TO sinagersat;

--
-- Name: COLUMN edan_localidades_danos_agricultura.id_seccion; Type: COMMENT; Schema: edan; Owner: sinagersat
--

COMMENT ON COLUMN edan.edan_localidades_danos_agricultura.id_seccion IS 'ID único generado por el cliente para sincronización offline-first. Formato: timestamp-uuid (ej: 1a0357323cb-659d0c9c3d415)';


--
-- Name: edan_localidades_danos_agricultura_id_dano_agricultura_seq; Type: SEQUENCE; Schema: edan; Owner: sinagersat
--

CREATE SEQUENCE edan.edan_localidades_danos_agricultura_id_dano_agricultura_seq
    AS integer
    START WITH 1
    INCREMENT BY 1
    NO MINVALUE
    NO MAXVALUE
    CACHE 1;


ALTER SEQUENCE edan.edan_localidades_danos_agricultura_id_dano_agricultura_seq OWNER TO sinagersat;

--
-- Name: edan_localidades_danos_agricultura_id_dano_agricultura_seq; Type: SEQUENCE OWNED BY; Schema: edan; Owner: sinagersat
--

ALTER SEQUENCE edan.edan_localidades_danos_agricultura_id_dano_agricultura_seq OWNED BY edan.edan_localidades_danos_agricultura.id_dano_agricultura;


--
-- Name: edan_localidades_danos_infra_publica; Type: TABLE; Schema: edan; Owner: sinagersat
--

CREATE TABLE edan.edan_localidades_danos_infra_publica (
    id_dano_infra integer NOT NULL,
    id_edan_localidad bigint NOT NULL,
    comunidad character varying(200) DEFAULT ''::character varying NOT NULL,
    tipo_estructura character varying(200) DEFAULT ''::character varying NOT NULL,
    dano_parcial boolean DEFAULT false NOT NULL,
    dano_total boolean DEFAULT false NOT NULL,
    observaciones text DEFAULT ''::text NOT NULL,
    fotografia character varying(500),
    coordenada_lat numeric(10,8),
    coordenada_lon numeric(11,8),
    id_seccion character varying(50),
    fecha_modificacion timestamp with time zone DEFAULT now() NOT NULL
);


ALTER TABLE edan.edan_localidades_danos_infra_publica OWNER TO sinagersat;

--
-- Name: COLUMN edan_localidades_danos_infra_publica.id_seccion; Type: COMMENT; Schema: edan; Owner: sinagersat
--

COMMENT ON COLUMN edan.edan_localidades_danos_infra_publica.id_seccion IS 'ID único generado por el cliente para sincronización offline-first. Formato: timestamp-uuid (ej: 1a0357323cb-659d0c9c3d415)';


--
-- Name: edan_localidades_danos_infra_publica_id_dano_infra_seq; Type: SEQUENCE; Schema: edan; Owner: sinagersat
--

CREATE SEQUENCE edan.edan_localidades_danos_infra_publica_id_dano_infra_seq
    AS integer
    START WITH 1
    INCREMENT BY 1
    NO MINVALUE
    NO MAXVALUE
    CACHE 1;


ALTER SEQUENCE edan.edan_localidades_danos_infra_publica_id_dano_infra_seq OWNER TO sinagersat;

--
-- Name: edan_localidades_danos_infra_publica_id_dano_infra_seq; Type: SEQUENCE OWNED BY; Schema: edan; Owner: sinagersat
--

ALTER SEQUENCE edan.edan_localidades_danos_infra_publica_id_dano_infra_seq OWNED BY edan.edan_localidades_danos_infra_publica.id_dano_infra;


--
-- Name: edan_localidades_danos_pecuario; Type: TABLE; Schema: edan; Owner: sinagersat
--

CREATE TABLE edan.edan_localidades_danos_pecuario (
    id_dano_pecuario integer NOT NULL,
    id_edan_localidad bigint NOT NULL,
    especie character varying(100) DEFAULT ''::character varying NOT NULL,
    id_especie integer,
    raza character varying(100) DEFAULT ''::character varying NOT NULL,
    animales_afectados integer DEFAULT 0 NOT NULL,
    animales_muertos integer DEFAULT 0 NOT NULL,
    necesidades_inmediatas text DEFAULT ''::text NOT NULL,
    fotografia character varying(500),
    coordenada_lat numeric(10,8),
    coordenada_lon numeric(11,8),
    id_seccion character varying(50),
    fecha_modificacion timestamp with time zone DEFAULT now() NOT NULL
);


ALTER TABLE edan.edan_localidades_danos_pecuario OWNER TO sinagersat;

--
-- Name: COLUMN edan_localidades_danos_pecuario.id_seccion; Type: COMMENT; Schema: edan; Owner: sinagersat
--

COMMENT ON COLUMN edan.edan_localidades_danos_pecuario.id_seccion IS 'ID único generado por el cliente para sincronización offline-first. Formato: timestamp-uuid (ej: 1a0357323cb-659d0c9c3d415)';


--
-- Name: edan_localidades_danos_pecuario_id_dano_pecuario_seq; Type: SEQUENCE; Schema: edan; Owner: sinagersat
--

CREATE SEQUENCE edan.edan_localidades_danos_pecuario_id_dano_pecuario_seq
    AS integer
    START WITH 1
    INCREMENT BY 1
    NO MINVALUE
    NO MAXVALUE
    CACHE 1;


ALTER SEQUENCE edan.edan_localidades_danos_pecuario_id_dano_pecuario_seq OWNER TO sinagersat;

--
-- Name: edan_localidades_danos_pecuario_id_dano_pecuario_seq; Type: SEQUENCE OWNED BY; Schema: edan; Owner: sinagersat
--

ALTER SEQUENCE edan.edan_localidades_danos_pecuario_id_dano_pecuario_seq OWNED BY edan.edan_localidades_danos_pecuario.id_dano_pecuario;


--
-- Name: edan_localidades_danos_viales; Type: TABLE; Schema: edan; Owner: sinagersat
--

CREATE TABLE edan.edan_localidades_danos_viales (
    id_dano_vial integer NOT NULL,
    id_edan_localidad bigint NOT NULL,
    tramo character varying(200) DEFAULT ''::character varying NOT NULL,
    dano_parcial boolean DEFAULT false NOT NULL,
    dano_total boolean DEFAULT false NOT NULL,
    km_danio numeric(10,2) DEFAULT 0 NOT NULL,
    necesidades_inmediatas text DEFAULT ''::text NOT NULL,
    observaciones text DEFAULT ''::text NOT NULL,
    via boolean DEFAULT false NOT NULL,
    puente boolean DEFAULT false NOT NULL,
    fotografia character varying(500),
    coordenada_lat numeric(10,8),
    coordenada_lon numeric(11,8),
    id_seccion character varying(50),
    fecha_modificacion timestamp with time zone DEFAULT now() NOT NULL,
    CONSTRAINT puente CHECK ((puente = ANY (ARRAY[true, false]))),
    CONSTRAINT via CHECK ((via = ANY (ARRAY[true, false])))
);


ALTER TABLE edan.edan_localidades_danos_viales OWNER TO sinagersat;

--
-- Name: COLUMN edan_localidades_danos_viales.id_seccion; Type: COMMENT; Schema: edan; Owner: sinagersat
--

COMMENT ON COLUMN edan.edan_localidades_danos_viales.id_seccion IS 'ID único generado por el cliente para sincronización offline-first. Formato: timestamp-uuid (ej: 1a0357323cb-659d0c9c3d415)';


--
-- Name: edan_localidades_danos_viales_id_dano_vial_seq; Type: SEQUENCE; Schema: edan; Owner: sinagersat
--

CREATE SEQUENCE edan.edan_localidades_danos_viales_id_dano_vial_seq
    AS integer
    START WITH 1
    INCREMENT BY 1
    NO MINVALUE
    NO MAXVALUE
    CACHE 1;


ALTER SEQUENCE edan.edan_localidades_danos_viales_id_dano_vial_seq OWNER TO sinagersat;

--
-- Name: edan_localidades_danos_viales_id_dano_vial_seq; Type: SEQUENCE OWNED BY; Schema: edan; Owner: sinagersat
--

ALTER SEQUENCE edan.edan_localidades_danos_viales_id_dano_vial_seq OWNED BY edan.edan_localidades_danos_viales.id_dano_vial;


--
-- Name: edan_localidades_danos_vivienda; Type: TABLE; Schema: edan; Owner: sinagersat
--

CREATE TABLE edan.edan_localidades_danos_vivienda (
    id_dano_vivienda integer NOT NULL,
    id_edan_localidad bigint NOT NULL,
    comunidad character varying(200) DEFAULT ''::character varying NOT NULL,
    dano_parcial integer DEFAULT 0 NOT NULL,
    dano_total integer DEFAULT 0 NOT NULL,
    necesidades_inmediatas text DEFAULT ''::text NOT NULL,
    observaciones text DEFAULT ''::text NOT NULL,
    fotografia character varying(500),
    coordenada_lat numeric(10,8),
    coordenada_lon numeric(11,8),
    id_seccion character varying(50),
    fecha_modificacion timestamp with time zone DEFAULT now() NOT NULL
);


ALTER TABLE edan.edan_localidades_danos_vivienda OWNER TO sinagersat;

--
-- Name: COLUMN edan_localidades_danos_vivienda.id_seccion; Type: COMMENT; Schema: edan; Owner: sinagersat
--

COMMENT ON COLUMN edan.edan_localidades_danos_vivienda.id_seccion IS 'ID único generado por el cliente para sincronización offline-first. Formato: timestamp-uuid (ej: 1a0357323cb-659d0c9c3d415)';


--
-- Name: edan_localidades_danos_vivienda_id_dano_vivienda_seq; Type: SEQUENCE; Schema: edan; Owner: sinagersat
--

CREATE SEQUENCE edan.edan_localidades_danos_vivienda_id_dano_vivienda_seq
    AS integer
    START WITH 1
    INCREMENT BY 1
    NO MINVALUE
    NO MAXVALUE
    CACHE 1;


ALTER SEQUENCE edan.edan_localidades_danos_vivienda_id_dano_vivienda_seq OWNER TO sinagersat;

--
-- Name: edan_localidades_danos_vivienda_id_dano_vivienda_seq; Type: SEQUENCE OWNED BY; Schema: edan; Owner: sinagersat
--

ALTER SEQUENCE edan.edan_localidades_danos_vivienda_id_dano_vivienda_seq OWNED BY edan.edan_localidades_danos_vivienda.id_dano_vivienda;


--
-- Name: edan_localidades_estado; Type: TABLE; Schema: edan; Owner: sinagersat
--

CREATE TABLE edan.edan_localidades_estado (
    id_edan_localidad_estado integer NOT NULL,
    nombre character varying(50) NOT NULL,
    descripcion text,
    orden integer DEFAULT 0 NOT NULL
);


ALTER TABLE edan.edan_localidades_estado OWNER TO sinagersat;

--
-- Name: edan_localidades_estado_id_edan_localidad_estado_seq; Type: SEQUENCE; Schema: edan; Owner: sinagersat
--

ALTER TABLE edan.edan_localidades_estado ALTER COLUMN id_edan_localidad_estado ADD GENERATED BY DEFAULT AS IDENTITY (
    SEQUENCE NAME edan.edan_localidades_estado_id_edan_localidad_estado_seq
    START WITH 1
    INCREMENT BY 1
    NO MINVALUE
    NO MAXVALUE
    CACHE 1
);


--
-- Name: edan_localidades_id_edan_localidad_seq; Type: SEQUENCE; Schema: edan; Owner: sinagersat
--

CREATE SEQUENCE edan.edan_localidades_id_edan_localidad_seq
    AS integer
    START WITH 1
    INCREMENT BY 1
    NO MINVALUE
    NO MAXVALUE
    CACHE 1;


ALTER SEQUENCE edan.edan_localidades_id_edan_localidad_seq OWNER TO sinagersat;

--
-- Name: edan_localidades_id_edan_localidad_seq; Type: SEQUENCE OWNED BY; Schema: edan; Owner: sinagersat
--

ALTER SEQUENCE edan.edan_localidades_id_edan_localidad_seq OWNED BY edan.edan_localidades.id_edan_localidad;


--
-- Name: edan_localidades_impacto_poblacion_id_impacto_poblacion_seq; Type: SEQUENCE; Schema: edan; Owner: sinagersat
--

CREATE SEQUENCE edan.edan_localidades_impacto_poblacion_id_impacto_poblacion_seq
    START WITH 1
    INCREMENT BY 1
    NO MINVALUE
    NO MAXVALUE
    CACHE 1;


ALTER SEQUENCE edan.edan_localidades_impacto_poblacion_id_impacto_poblacion_seq OWNER TO sinagersat;

--
-- Name: edan_localidades_impacto_poblacion; Type: TABLE; Schema: edan; Owner: sinagersat
--

CREATE TABLE edan.edan_localidades_impacto_poblacion (
    id_edan_localidad bigint NOT NULL,
    fallecidos integer DEFAULT 0 NOT NULL,
    heridos integer DEFAULT 0 NOT NULL,
    desaparecidos integer DEFAULT 0 NOT NULL,
    observaciones text DEFAULT ''::text NOT NULL,
    id_impacto_poblacion integer DEFAULT nextval('edan.edan_localidades_impacto_poblacion_id_impacto_poblacion_seq'::regclass) NOT NULL,
    id_seccion character varying(50),
    id_grupo_etario integer NOT NULL,
    fecha_modificacion timestamp with time zone DEFAULT now() NOT NULL
);


ALTER TABLE edan.edan_localidades_impacto_poblacion OWNER TO sinagersat;

--
-- Name: COLUMN edan_localidades_impacto_poblacion.id_seccion; Type: COMMENT; Schema: edan; Owner: sinagersat
--

COMMENT ON COLUMN edan.edan_localidades_impacto_poblacion.id_seccion IS 'ID único generado por el cliente para sincronización offline-first. Formato: timestamp-uuid (ej: 1a0357323cb-659d0c9c3d415)';


--
-- Name: edan_localidades_infra_productiva; Type: TABLE; Schema: edan; Owner: sinagersat
--

CREATE TABLE edan.edan_localidades_infra_productiva (
    id_infra_productiva integer NOT NULL,
    id_edan_localidad bigint NOT NULL,
    tipo character varying(200) DEFAULT ''::character varying NOT NULL,
    dano_parcial integer DEFAULT 0 NOT NULL,
    dano_total integer DEFAULT 0 NOT NULL,
    fotografia character varying(500),
    coordenada_lat numeric(10,8),
    coordenada_lon numeric(11,8),
    id_seccion character varying(50),
    fecha_modificacion timestamp with time zone DEFAULT now() NOT NULL
);


ALTER TABLE edan.edan_localidades_infra_productiva OWNER TO sinagersat;

--
-- Name: COLUMN edan_localidades_infra_productiva.id_seccion; Type: COMMENT; Schema: edan; Owner: sinagersat
--

COMMENT ON COLUMN edan.edan_localidades_infra_productiva.id_seccion IS 'ID único generado por el cliente para sincronización offline-first. Formato: timestamp-uuid (ej: 1a0357323cb-659d0c9c3d415)';


--
-- Name: edan_localidades_infra_productiva_id_infra_productiva_seq; Type: SEQUENCE; Schema: edan; Owner: sinagersat
--

CREATE SEQUENCE edan.edan_localidades_infra_productiva_id_infra_productiva_seq
    AS integer
    START WITH 1
    INCREMENT BY 1
    NO MINVALUE
    NO MAXVALUE
    CACHE 1;


ALTER SEQUENCE edan.edan_localidades_infra_productiva_id_infra_productiva_seq OWNER TO sinagersat;

--
-- Name: edan_localidades_infra_productiva_id_infra_productiva_seq; Type: SEQUENCE OWNED BY; Schema: edan; Owner: sinagersat
--

ALTER SEQUENCE edan.edan_localidades_infra_productiva_id_infra_productiva_seq OWNED BY edan.edan_localidades_infra_productiva.id_infra_productiva;


--
-- Name: edan_localidades_necesidades_humanitarias; Type: TABLE; Schema: edan; Owner: sinagersat
--

CREATE TABLE edan.edan_localidades_necesidades_humanitarias (
    id_edan_localidad bigint NOT NULL,
    alimentos boolean DEFAULT false NOT NULL,
    refugio_vivienda boolean DEFAULT false NOT NULL,
    ropa_cama boolean DEFAULT false NOT NULL,
    articulos_higiene boolean DEFAULT false NOT NULL,
    articulos_cocina boolean DEFAULT false NOT NULL,
    prendas_vestir boolean DEFAULT false NOT NULL,
    herramientas boolean DEFAULT false NOT NULL,
    almacenamiento_agua boolean DEFAULT false NOT NULL,
    banos boolean DEFAULT false NOT NULL,
    obs_alimentos text DEFAULT ''::text NOT NULL,
    obs_refugio_vivienda text DEFAULT ''::text NOT NULL,
    obs_ropa_cama text DEFAULT ''::text NOT NULL,
    obs_articulos_higiene text DEFAULT ''::text NOT NULL,
    obs_articulos_cocina text DEFAULT ''::text NOT NULL,
    obs_prendas_vestir text DEFAULT ''::text NOT NULL,
    obs_herramientas text DEFAULT ''::text NOT NULL,
    obs_almacenamiento_agua text DEFAULT ''::text NOT NULL,
    obs_banos text DEFAULT ''::text NOT NULL,
    id_seccion character varying(50),
    fecha_modificacion timestamp with time zone DEFAULT now() NOT NULL
);


ALTER TABLE edan.edan_localidades_necesidades_humanitarias OWNER TO sinagersat;

--
-- Name: edan_localidades_primera_respuesta; Type: TABLE; Schema: edan; Owner: sinagersat
--

CREATE TABLE edan.edan_localidades_primera_respuesta (
    id_edan_localidad bigint NOT NULL,
    busqueda boolean DEFAULT false NOT NULL,
    salvamento boolean DEFAULT false NOT NULL,
    evacuacion boolean DEFAULT false NOT NULL,
    observaciones text DEFAULT ''::text NOT NULL,
    id_seccion character varying(50),
    fecha_modificacion timestamp with time zone DEFAULT now() NOT NULL
);


ALTER TABLE edan.edan_localidades_primera_respuesta OWNER TO sinagersat;

--
-- Name: edan_localidades_proteccion_id_grupo_vulnerable_seq; Type: SEQUENCE; Schema: edan; Owner: sinagersat
--

CREATE SEQUENCE edan.edan_localidades_proteccion_id_grupo_vulnerable_seq
    START WITH 1
    INCREMENT BY 1
    NO MINVALUE
    NO MAXVALUE
    CACHE 1;


ALTER SEQUENCE edan.edan_localidades_proteccion_id_grupo_vulnerable_seq OWNER TO sinagersat;

--
-- Name: edan_localidades_proteccion; Type: TABLE; Schema: edan; Owner: sinagersat
--

CREATE TABLE edan.edan_localidades_proteccion (
    id_edan_localidad bigint NOT NULL,
    id_grupo_vulnerable integer DEFAULT nextval('edan.edan_localidades_proteccion_id_grupo_vulnerable_seq'::regclass) NOT NULL,
    grupo character varying(50) DEFAULT ''::character varying NOT NULL,
    mujeres integer DEFAULT 0 NOT NULL,
    hombres integer DEFAULT 0 NOT NULL,
    apoyo_psicologico boolean,
    reposicion_documentos boolean,
    observaciones text DEFAULT ''::text NOT NULL,
    total integer DEFAULT 0 NOT NULL,
    id_grupo_vulnerable_catalogo integer NOT NULL,
    id_seccion character varying(50),
    fecha_modificacion timestamp with time zone DEFAULT now() NOT NULL
);


ALTER TABLE edan.edan_localidades_proteccion OWNER TO sinagersat;

--
-- Name: COLUMN edan_localidades_proteccion.id_grupo_vulnerable_catalogo; Type: COMMENT; Schema: edan; Owner: sinagersat
--

COMMENT ON COLUMN edan.edan_localidades_proteccion.id_grupo_vulnerable_catalogo IS 'FK a edan.grupo_vulnerable (reemplaza columna grupo VARCHAR)';


--
-- Name: COLUMN edan_localidades_proteccion.id_seccion; Type: COMMENT; Schema: edan; Owner: sinagersat
--

COMMENT ON COLUMN edan.edan_localidades_proteccion.id_seccion IS 'ID único generado por el cliente para sincronización offline-first. Formato: timestamp-uuid (ej: 1a0357323cb-659d0c9c3d415)';


--
-- Name: edan_localidades_salud_establecimientos; Type: TABLE; Schema: edan; Owner: sinagersat
--

CREATE TABLE edan.edan_localidades_salud_establecimientos (
    id_establecimiento_salud integer NOT NULL,
    id_edan_localidad bigint NOT NULL,
    nombre_establecimiento character varying(200) DEFAULT ''::character varying NOT NULL,
    comunidad character varying(200) DEFAULT ''::character varying NOT NULL,
    nivel_atencion character varying(50) DEFAULT ''::character varying NOT NULL,
    dano_parcial boolean DEFAULT false NOT NULL,
    dano_total boolean DEFAULT false NOT NULL,
    medicos_afectados integer DEFAULT 0 NOT NULL,
    enfermeras_afectadas integer DEFAULT 0 NOT NULL,
    otros_afectados integer DEFAULT 0 NOT NULL,
    fotografia character varying(500),
    coordenada_lat numeric(10,8),
    coordenada_lon numeric(11,8),
    id_seccion character varying(50),
    fecha_modificacion timestamp with time zone DEFAULT now() NOT NULL
);


ALTER TABLE edan.edan_localidades_salud_establecimientos OWNER TO sinagersat;

--
-- Name: COLUMN edan_localidades_salud_establecimientos.id_seccion; Type: COMMENT; Schema: edan; Owner: sinagersat
--

COMMENT ON COLUMN edan.edan_localidades_salud_establecimientos.id_seccion IS 'ID único generado por el cliente para sincronización offline-first. Formato: timestamp-uuid (ej: 1a0357323cb-659d0c9c3d415)';


--
-- Name: edan_localidades_salud_establecimi_id_establecimiento_salud_seq; Type: SEQUENCE; Schema: edan; Owner: sinagersat
--

CREATE SEQUENCE edan.edan_localidades_salud_establecimi_id_establecimiento_salud_seq
    AS integer
    START WITH 1
    INCREMENT BY 1
    NO MINVALUE
    NO MAXVALUE
    CACHE 1;


ALTER SEQUENCE edan.edan_localidades_salud_establecimi_id_establecimiento_salud_seq OWNER TO sinagersat;

--
-- Name: edan_localidades_salud_establecimi_id_establecimiento_salud_seq; Type: SEQUENCE OWNED BY; Schema: edan; Owner: sinagersat
--

ALTER SEQUENCE edan.edan_localidades_salud_establecimi_id_establecimiento_salud_seq OWNED BY edan.edan_localidades_salud_establecimientos.id_establecimiento_salud;


--
-- Name: edan_localidades_salud_necesidades; Type: TABLE; Schema: edan; Owner: sinagersat
--

CREATE TABLE edan.edan_localidades_salud_necesidades (
    id_edan_localidad bigint NOT NULL,
    numero_personas integer DEFAULT 0 NOT NULL,
    otras_necesidades text DEFAULT ''::text NOT NULL,
    observaciones text DEFAULT ''::text NOT NULL,
    id_seccion character varying(50),
    fecha_modificacion timestamp with time zone DEFAULT now() NOT NULL
);


ALTER TABLE edan.edan_localidades_salud_necesidades OWNER TO sinagersat;

--
-- Name: edan_localidades_servicios_basicos; Type: TABLE; Schema: edan; Owner: sinagersat
--

CREATE TABLE edan.edan_localidades_servicios_basicos (
    id_servicio_basico integer NOT NULL,
    id_edan_localidad bigint NOT NULL,
    tipo character varying(50) NOT NULL,
    dano_parcial boolean DEFAULT false NOT NULL,
    dano_total boolean DEFAULT false NOT NULL,
    necesidades_inmediatas text DEFAULT ''::text NOT NULL,
    observaciones text DEFAULT ''::text NOT NULL,
    fotografia character varying(500),
    coordenada_lat numeric(10,8),
    coordenada_lon numeric(11,8),
    id_seccion character varying(50),
    fecha_modificacion timestamp with time zone DEFAULT now() NOT NULL,
    CONSTRAINT edan_localidades_servicios_basicos_tipo_check CHECK (((tipo)::text = ANY (ARRAY[('energia_electrica'::character varying)::text, ('agua_potable'::character varying)::text, ('alcantarillado'::character varying)::text, ('gas_domiciliario'::character varying)::text, ('telecomunicaciones'::character varying)::text])))
);


ALTER TABLE edan.edan_localidades_servicios_basicos OWNER TO sinagersat;

--
-- Name: COLUMN edan_localidades_servicios_basicos.id_seccion; Type: COMMENT; Schema: edan; Owner: sinagersat
--

COMMENT ON COLUMN edan.edan_localidades_servicios_basicos.id_seccion IS 'ID único generado por el cliente para sincronización offline-first. Formato: timestamp-uuid (ej: 1a0357323cb-659d0c9c3d415)';


--
-- Name: edan_localidades_servicios_basicos_id_servicio_basico_seq; Type: SEQUENCE; Schema: edan; Owner: sinagersat
--

CREATE SEQUENCE edan.edan_localidades_servicios_basicos_id_servicio_basico_seq
    AS integer
    START WITH 1
    INCREMENT BY 1
    NO MINVALUE
    NO MAXVALUE
    CACHE 1;


ALTER SEQUENCE edan.edan_localidades_servicios_basicos_id_servicio_basico_seq OWNER TO sinagersat;

--
-- Name: edan_localidades_servicios_basicos_id_servicio_basico_seq; Type: SEQUENCE OWNED BY; Schema: edan; Owner: sinagersat
--

ALTER SEQUENCE edan.edan_localidades_servicios_basicos_id_servicio_basico_seq OWNED BY edan.edan_localidades_servicios_basicos.id_servicio_basico;


--
-- Name: edan_localidades_unidades_educativas; Type: TABLE; Schema: edan; Owner: sinagersat
--

CREATE TABLE edan.edan_localidades_unidades_educativas (
    id_unidad_educativa integer NOT NULL,
    id_edan_localidad bigint NOT NULL,
    nombre_establecimiento character varying(200) DEFAULT ''::character varying NOT NULL,
    comunidad character varying(200) DEFAULT ''::character varying NOT NULL,
    dano_parcial boolean DEFAULT false NOT NULL,
    dano_total boolean DEFAULT false NOT NULL,
    suspension_clases boolean,
    perdida_material boolean,
    funciona_albergue boolean,
    estudiantes integer DEFAULT 0 NOT NULL,
    profesores integer DEFAULT 0 NOT NULL,
    administrativos integer DEFAULT 0 NOT NULL,
    observaciones text DEFAULT ''::text NOT NULL,
    fotografia character varying(500),
    coordenada_lat numeric(10,8),
    coordenada_lon numeric(11,8),
    id_seccion character varying(50),
    fecha_modificacion timestamp with time zone DEFAULT now() NOT NULL
);


ALTER TABLE edan.edan_localidades_unidades_educativas OWNER TO sinagersat;

--
-- Name: COLUMN edan_localidades_unidades_educativas.id_seccion; Type: COMMENT; Schema: edan; Owner: sinagersat
--

COMMENT ON COLUMN edan.edan_localidades_unidades_educativas.id_seccion IS 'ID único generado por el cliente para sincronización offline-first. Formato: timestamp-uuid (ej: 1a0357323cb-659d0c9c3d415)';


--
-- Name: edan_localidades_unidades_educativas_id_unidad_educativa_seq; Type: SEQUENCE; Schema: edan; Owner: sinagersat
--

CREATE SEQUENCE edan.edan_localidades_unidades_educativas_id_unidad_educativa_seq
    AS integer
    START WITH 1
    INCREMENT BY 1
    NO MINVALUE
    NO MAXVALUE
    CACHE 1;


ALTER SEQUENCE edan.edan_localidades_unidades_educativas_id_unidad_educativa_seq OWNER TO sinagersat;

--
-- Name: edan_localidades_unidades_educativas_id_unidad_educativa_seq; Type: SEQUENCE OWNED BY; Schema: edan; Owner: sinagersat
--

ALTER SEQUENCE edan.edan_localidades_unidades_educativas_id_unidad_educativa_seq OWNED BY edan.edan_localidades_unidades_educativas.id_unidad_educativa;


--
-- Name: estado_edan; Type: TABLE; Schema: edan; Owner: sinagersat
--

CREATE TABLE edan.estado_edan (
    id_estado integer NOT NULL,
    nombre character varying(50) NOT NULL,
    descripcion text,
    orden integer DEFAULT 0 NOT NULL
);


ALTER TABLE edan.estado_edan OWNER TO sinagersat;

--
-- Name: TABLE estado_edan; Type: COMMENT; Schema: edan; Owner: sinagersat
--

COMMENT ON TABLE edan.estado_edan IS 'Estados del EDAN. Los escribe el motor de aprobaciones (api/edan/service.py::_sincronizar_estado_edan) al aprobar o devolver; la API no permite fijarlos a mano. El 2 Rechazado queda reservado: el motor no puede producirlo porque el primer nivel (ugr) no tiene nivel anterior que devolver.';


--
-- Name: estado_edan_id_estado_seq; Type: SEQUENCE; Schema: edan; Owner: sinagersat
--

CREATE SEQUENCE edan.estado_edan_id_estado_seq
    AS integer
    START WITH 1
    INCREMENT BY 1
    NO MINVALUE
    NO MAXVALUE
    CACHE 1;


ALTER SEQUENCE edan.estado_edan_id_estado_seq OWNER TO sinagersat;

--
-- Name: estado_edan_id_estado_seq; Type: SEQUENCE OWNED BY; Schema: edan; Owner: sinagersat
--

ALTER SEQUENCE edan.estado_edan_id_estado_seq OWNED BY edan.estado_edan.id_estado;


--
-- Name: grupo_etario; Type: TABLE; Schema: edan; Owner: sinagersat
--

CREATE TABLE edan.grupo_etario (
    id_grupo_etario integer NOT NULL,
    codigo character varying(50) NOT NULL,
    nombre character varying(100) NOT NULL,
    descripcion text,
    orden integer DEFAULT 0 NOT NULL,
    activo boolean DEFAULT true NOT NULL
);


ALTER TABLE edan.grupo_etario OWNER TO sinagersat;

--
-- Name: grupo_etario_id_grupo_etario_seq; Type: SEQUENCE; Schema: edan; Owner: sinagersat
--

ALTER TABLE edan.grupo_etario ALTER COLUMN id_grupo_etario ADD GENERATED BY DEFAULT AS IDENTITY (
    SEQUENCE NAME edan.grupo_etario_id_grupo_etario_seq
    START WITH 1
    INCREMENT BY 1
    NO MINVALUE
    NO MAXVALUE
    CACHE 1
);


--
-- Name: grupo_vulnerable; Type: TABLE; Schema: edan; Owner: sinagersat
--

CREATE TABLE edan.grupo_vulnerable (
    id_grupo_vulnerable integer NOT NULL,
    codigo character varying(50) NOT NULL,
    nombre character varying(100) NOT NULL,
    descripcion text,
    orden integer DEFAULT 0 NOT NULL,
    activo boolean DEFAULT true NOT NULL
);


ALTER TABLE edan.grupo_vulnerable OWNER TO sinagersat;

--
-- Name: TABLE grupo_vulnerable; Type: COMMENT; Schema: edan; Owner: sinagersat
--

COMMENT ON TABLE edan.grupo_vulnerable IS 'Catálogo de grupos vulnerables para protección civil';


--
-- Name: COLUMN grupo_vulnerable.codigo; Type: COMMENT; Schema: edan; Owner: sinagersat
--

COMMENT ON COLUMN edan.grupo_vulnerable.codigo IS 'Código único: ninas_ninos_0_5, adolescentes, etc.';


--
-- Name: COLUMN grupo_vulnerable.nombre; Type: COMMENT; Schema: edan; Owner: sinagersat
--

COMMENT ON COLUMN edan.grupo_vulnerable.nombre IS 'Nombre legible para UI';


--
-- Name: COLUMN grupo_vulnerable.descripcion; Type: COMMENT; Schema: edan; Owner: sinagersat
--

COMMENT ON COLUMN edan.grupo_vulnerable.descripcion IS 'Descripción detallada del grupo';


--
-- Name: COLUMN grupo_vulnerable.orden; Type: COMMENT; Schema: edan; Owner: sinagersat
--

COMMENT ON COLUMN edan.grupo_vulnerable.orden IS 'Orden de presentación en formularios';


--
-- Name: COLUMN grupo_vulnerable.activo; Type: COMMENT; Schema: edan; Owner: sinagersat
--

COMMENT ON COLUMN edan.grupo_vulnerable.activo IS 'Si FALSE, no se muestra en UI pero se mantiene histórico';


--
-- Name: grupo_vulnerable_id_grupo_vulnerable_seq; Type: SEQUENCE; Schema: edan; Owner: sinagersat
--

CREATE SEQUENCE edan.grupo_vulnerable_id_grupo_vulnerable_seq
    AS integer
    START WITH 1
    INCREMENT BY 1
    NO MINVALUE
    NO MAXVALUE
    CACHE 1;


ALTER SEQUENCE edan.grupo_vulnerable_id_grupo_vulnerable_seq OWNER TO sinagersat;

--
-- Name: grupo_vulnerable_id_grupo_vulnerable_seq; Type: SEQUENCE OWNED BY; Schema: edan; Owner: sinagersat
--

ALTER SEQUENCE edan.grupo_vulnerable_id_grupo_vulnerable_seq OWNED BY edan.grupo_vulnerable.id_grupo_vulnerable;


--
-- Name: tipo_localidad; Type: TABLE; Schema: edan; Owner: sinagersat
--

CREATE TABLE edan.tipo_localidad (
    id_tipo_localidad integer NOT NULL,
    nombre character varying(50) NOT NULL,
    descripcion text,
    orden integer DEFAULT 0 NOT NULL
);


ALTER TABLE edan.tipo_localidad OWNER TO sinagersat;

--
-- Name: tipo_localidad_id_tipo_localidad_seq; Type: SEQUENCE; Schema: edan; Owner: sinagersat
--

ALTER TABLE edan.tipo_localidad ALTER COLUMN id_tipo_localidad ADD GENERATED BY DEFAULT AS IDENTITY (
    SEQUENCE NAME edan.tipo_localidad_id_tipo_localidad_seq
    START WITH 1
    INCREMENT BY 1
    NO MINVALUE
    NO MAXVALUE
    CACHE 1
);


--
-- Name: aprobaciones_edan id_aprobacion; Type: DEFAULT; Schema: edan; Owner: sinagersat
--

ALTER TABLE ONLY edan.aprobaciones_edan ALTER COLUMN id_aprobacion SET DEFAULT nextval('edan.aprobaciones_edan_id_aprobacion_seq'::regclass);


--
-- Name: edan id_edan; Type: DEFAULT; Schema: edan; Owner: sinagersat
--

ALTER TABLE ONLY edan.edan ALTER COLUMN id_edan SET DEFAULT nextval('edan.edan_id_edan_seq'::regclass);


--
-- Name: edan_importacion_log id_importacion; Type: DEFAULT; Schema: edan; Owner: sinagersat
--

ALTER TABLE ONLY edan.edan_importacion_log ALTER COLUMN id_importacion SET DEFAULT nextval('edan.edan_importacion_log_id_importacion_seq'::regclass);


--
-- Name: edan_localidades id_edan_localidad; Type: DEFAULT; Schema: edan; Owner: sinagersat
--

ALTER TABLE ONLY edan.edan_localidades ALTER COLUMN id_edan_localidad SET DEFAULT nextval('edan.edan_localidades_id_edan_localidad_seq'::regclass);


--
-- Name: edan_localidades_danos_agricultura id_dano_agricultura; Type: DEFAULT; Schema: edan; Owner: sinagersat
--

ALTER TABLE ONLY edan.edan_localidades_danos_agricultura ALTER COLUMN id_dano_agricultura SET DEFAULT nextval('edan.edan_localidades_danos_agricultura_id_dano_agricultura_seq'::regclass);


--
-- Name: edan_localidades_danos_infra_publica id_dano_infra; Type: DEFAULT; Schema: edan; Owner: sinagersat
--

ALTER TABLE ONLY edan.edan_localidades_danos_infra_publica ALTER COLUMN id_dano_infra SET DEFAULT nextval('edan.edan_localidades_danos_infra_publica_id_dano_infra_seq'::regclass);


--
-- Name: edan_localidades_danos_pecuario id_dano_pecuario; Type: DEFAULT; Schema: edan; Owner: sinagersat
--

ALTER TABLE ONLY edan.edan_localidades_danos_pecuario ALTER COLUMN id_dano_pecuario SET DEFAULT nextval('edan.edan_localidades_danos_pecuario_id_dano_pecuario_seq'::regclass);


--
-- Name: edan_localidades_danos_viales id_dano_vial; Type: DEFAULT; Schema: edan; Owner: sinagersat
--

ALTER TABLE ONLY edan.edan_localidades_danos_viales ALTER COLUMN id_dano_vial SET DEFAULT nextval('edan.edan_localidades_danos_viales_id_dano_vial_seq'::regclass);


--
-- Name: edan_localidades_danos_vivienda id_dano_vivienda; Type: DEFAULT; Schema: edan; Owner: sinagersat
--

ALTER TABLE ONLY edan.edan_localidades_danos_vivienda ALTER COLUMN id_dano_vivienda SET DEFAULT nextval('edan.edan_localidades_danos_vivienda_id_dano_vivienda_seq'::regclass);


--
-- Name: edan_localidades_infra_productiva id_infra_productiva; Type: DEFAULT; Schema: edan; Owner: sinagersat
--

ALTER TABLE ONLY edan.edan_localidades_infra_productiva ALTER COLUMN id_infra_productiva SET DEFAULT nextval('edan.edan_localidades_infra_productiva_id_infra_productiva_seq'::regclass);


--
-- Name: edan_localidades_salud_establecimientos id_establecimiento_salud; Type: DEFAULT; Schema: edan; Owner: sinagersat
--

ALTER TABLE ONLY edan.edan_localidades_salud_establecimientos ALTER COLUMN id_establecimiento_salud SET DEFAULT nextval('edan.edan_localidades_salud_establecimi_id_establecimiento_salud_seq'::regclass);


--
-- Name: edan_localidades_servicios_basicos id_servicio_basico; Type: DEFAULT; Schema: edan; Owner: sinagersat
--

ALTER TABLE ONLY edan.edan_localidades_servicios_basicos ALTER COLUMN id_servicio_basico SET DEFAULT nextval('edan.edan_localidades_servicios_basicos_id_servicio_basico_seq'::regclass);


--
-- Name: edan_localidades_unidades_educativas id_unidad_educativa; Type: DEFAULT; Schema: edan; Owner: sinagersat
--

ALTER TABLE ONLY edan.edan_localidades_unidades_educativas ALTER COLUMN id_unidad_educativa SET DEFAULT nextval('edan.edan_localidades_unidades_educativas_id_unidad_educativa_seq'::regclass);


--
-- Name: estado_edan id_estado; Type: DEFAULT; Schema: edan; Owner: sinagersat
--

ALTER TABLE ONLY edan.estado_edan ALTER COLUMN id_estado SET DEFAULT nextval('edan.estado_edan_id_estado_seq'::regclass);


--
-- Name: grupo_vulnerable id_grupo_vulnerable; Type: DEFAULT; Schema: edan; Owner: sinagersat
--

ALTER TABLE ONLY edan.grupo_vulnerable ALTER COLUMN id_grupo_vulnerable SET DEFAULT nextval('edan.grupo_vulnerable_id_grupo_vulnerable_seq'::regclass);


--
-- Name: tipo_evento id_tipo_evento; Type: DEFAULT; Schema: edan; Owner: sinagersat
--

ALTER TABLE ONLY edan.tipo_evento ALTER COLUMN id_tipo_evento SET DEFAULT nextval('edan.catalogo_tipo_evento_id_tipo_evento_seq'::regclass);


--
-- Data for Name: aprobaciones_edan; Type: TABLE DATA; Schema: edan; Owner: sinagersat
--

COPY edan.aprobaciones_edan (id_aprobacion, id_edan, nivel, estado, observacion, id_usuario_ultima_accion, fecha_ultima_accion, id_usuario_aprobacion, fecha_aprobacion, id_usuario_devolucion, fecha_devolucion) FROM stdin;
2985	79	alcalde	aprobado	\N	26	2026-09-28 14:02:06.344151	26	2026-09-28 14:02:06.344151	\N	\N
2986	79	dgr	aprobado	\N	139	2026-09-28 14:02:20.239722	139	2026-09-28 14:02:20.239722	\N	\N
2988	79	videcid	aprobado	\N	140	2026-09-28 14:02:37.056086	140	2026-09-28 14:02:37.056086	\N	\N
1	76	ugr	aprobado	\N	28	2026-10-01 12:26:04.368208	28	2026-10-01 12:26:04.368208	\N	\N
2	76	alcalde	aprobado	\N	26	2026-10-01 12:27:40.013733	26	2026-10-01 12:27:40.013733	\N	\N
3	76	dgr	aprobado	\N	139	2026-10-01 12:28:05.315011	139	2026-10-01 12:28:05.315011	\N	\N
4	76	videcid	aprobado	\N	140	2026-10-01 12:28:34.219324	140	2026-10-01 12:28:34.219324	\N	\N
3937	16995	ugr	pendiente	\N	\N	2026-10-05 14:11:26.999766	\N	\N	\N	\N
3938	16995	alcalde	pendiente	\N	\N	2026-10-05 14:11:26.999766	\N	\N	\N	\N
3939	16995	dgr	pendiente	\N	\N	2026-10-05 14:11:26.999766	\N	\N	\N	\N
3940	16995	videcid	pendiente	\N	\N	2026-10-05 14:11:26.999766	\N	\N	\N	\N
3965	16996	ugr	pendiente	\N	\N	2026-10-05 15:13:57.22371	\N	\N	\N	\N
3966	16996	alcalde	pendiente	\N	\N	2026-10-05 15:13:57.22371	\N	\N	\N	\N
3967	16996	dgr	pendiente	\N	\N	2026-10-05 15:13:57.22371	\N	\N	\N	\N
3968	16996	videcid	pendiente	\N	\N	2026-10-05 15:13:57.22371	\N	\N	\N	\N
3985	16997	ugr	pendiente	\N	\N	2026-10-05 15:14:20.693261	\N	\N	\N	\N
3986	16997	alcalde	pendiente	\N	\N	2026-10-05 15:14:20.693261	\N	\N	\N	\N
3987	16997	dgr	pendiente	\N	\N	2026-10-05 15:14:20.693261	\N	\N	\N	\N
3988	16997	videcid	pendiente	\N	\N	2026-10-05 15:14:20.693261	\N	\N	\N	\N
2987	79	ugr	aprobado	\N	28	2026-09-23 15:44:33.410555	28	2026-09-23 15:44:33.410555	\N	\N
\.


--
-- Data for Name: edan; Type: TABLE DATA; Schema: edan; Owner: sinagersat
--

COPY edan.edan (id_edan, codigo_edan, id_departamento, id_municipio, fecha_llenado, fecha_evento, hora_evento, total_poblacion_afectada, total_familias_afectadas, total_familias_damnificadas, fecha_creacion, fecha_modificacion, id_provincia, id_tipo_evento, id_estado, pendiente_eliminacion, pendiente_actualizacion, id_usuario_alcalde, id_usuario_ugr, id_local, procedencia, origen_id, id_importacion) FROM stdin;
79	070101/2026/003	7	70101	2026-09-09	2026-09-07	15:30:00	515	117	48	2026-09-08 22:59:39.561781	2026-09-22 16:29:00.994394	701	5	3	f	f	26	28	\N	sistema	\N	\N
76	070101/2026/002	7	70101	2026-08-27	2026-08-27	07:00:00	100	5	2	2026-08-27 05:47:54.213936	2026-09-08 16:27:02.305324	701	6	3	f	t	26	28	\N	sistema	\N	\N
16995	020405/2026/001	2	20405	2026-10-05	2026-10-03	16:00:00	22	5	5	2026-10-05 14:11:26.999766	2026-10-05 14:11:26.999766	204	32	1	f	f	\N	1077	\N	sistema	\N	\N
16996	020405/2026/002	2	20405	2026-10-05	2026-10-04	18:00:00	41	5	10	2026-10-05 15:13:57.22371	2026-10-05 15:13:57.22371	204	7	1	f	f	\N	1077	\N	sistema	\N	\N
16997	020405/2026/003	2	20405	2026-10-05	2026-10-03	07:00:00	24	9	12	2026-10-05 15:14:20.693261	2026-10-05 15:14:20.693261	204	5	1	f	f	\N	1077	\N	sistema	\N	\N
\.


--
-- Data for Name: edan_importacion_log; Type: TABLE DATA; Schema: edan; Owner: sinagersat
--

COPY edan.edan_importacion_log (id_importacion, nombre_archivo, procedencia, id_usuario, fecha_importacion, filas_procesadas, filas_insertadas, filas_actualizadas, filas_omitidas, errores, detalle) FROM stdin;
1	BD EDAN 2002-2025Limpia.xlsx	excel_legacy	\N	2026-09-21 12:26:45.724103	17070	16883	0	187	0	{}
\.


--
-- Data for Name: edan_localidades; Type: TABLE DATA; Schema: edan; Owner: sinagersat
--

COPY edan.edan_localidades (id_edan_localidad, id_edan, localidad, imp_poblacion, imp_salud, imp_infraestructura, imp_servicios, imp_educacion, imp_vivienda, imp_agropecuario, imp_proteccion, imp_necesidades, id_tipo_localidad, id_edan_localidad_estado, id_tipo_evento, id_departamento, id_provincia, id_municipio, fecha_llenado, fecha_evento, hora_evento, total_poblacion_afectada, total_familias_afectadas, total_familias_damnificadas, id_local, id_usuario, fecha_modificacion, pendiente_actualizacion, pendiente_eliminacion, imp_impacto_poblacion, imp_salud_establecimientos, imp_danos_viales, imp_danos_infra_publica, imp_servicios_basicos, imp_unidades_educativas, imp_danos_vivienda, imp_danos_agricultura, imp_danos_pecuarios, imp_infra_productiva, imp_primera_respuesta, imp_necesidad_salud, imp_necesidad_humanitaria, procedencia, origen_id, id_importacion) FROM stdin;
356	\N	Las Lomas 	f	t	f	f	f	f	f	f	f	16	6	7	7	701	70101	2026-09-04	2026-09-03	20:00:00	75	15	10	d6754c21-4401-4958-8dbd-df6226a4c7e5	37	2026-09-04 14:50:46.039022	t	f	f	t	f	f	f	f	f	f	f	f	f	t	f	sistema	\N	\N
325646	\N	Viacha Sorata	f	f	f	f	t	f	t	f	t	1	2	1	2	206	20601	2026-09-14	2026-09-14	16:00:00	50	20	10	8373f290-63eb-44ea-8a0a-01d6a9755fd0	127	2026-09-15 10:27:03.696395	t	f	f	f	f	f	f	t	f	t	t	t	f	f	t	sistema	\N	\N
325642	\N		f	f	f	f	f	f	f	f	f	\N	1	\N	7	701	70101	2026-09-07	\N	\N	0	0	0	b88ee0be-3ef5-445d-b782-e961efdc53cd	36	2026-09-07 13:03:54.496442	t	f	f	f	f	f	f	f	f	f	f	f	f	f	f	sistema	\N	\N
325668	\N	Urubo	f	f	f	f	f	f	f	f	f	10	3	5	7	701	70101	2026-09-16	2026-09-16	18:00:00	100	5	2	33cd83e3-b2c2-457c-8353-58e3c0db7251	30	2026-09-16 23:53:51.12978	t	f	f	f	f	f	f	f	f	t	f	f	f	f	f	sistema	\N	\N
355	\N	San Bernardo 	f	t	f	f	f	f	f	f	f	16	3	7	7	701	70101	2026-09-04	2026-09-03	19:00:00	80	15	2	3e1e4667-f786-49fa-a840-88a0627381ce	37	2026-09-17 17:46:31.006983	t	f	f	t	f	f	f	f	f	f	f	f	f	t	f	sistema	\N	\N
291	76	Mi Prueba 1	t	t	f	f	f	f	f	t	t	10	3	6	7	701	70101	2026-08-27	2026-08-27	07:00:00	100	5	2	1a0429d581e-65a0436a0358f	43	2026-08-29 20:18:48.903113	t	f	t	f	f	f	f	f	f	t	f	t	t	t	t	sistema	\N	\N
296	\N	Aereonautico	t	t	t	f	f	f	f	t	t	12	6	7	7	701	70101	2026-08-27	2026-08-27	15:00:00	50	5	2	1a043a0c2b2-65a082bf8885d	43	2026-09-04 14:50:49.403344	t	f	t	f	f	t	f	f	f	f	f	f	t	t	t	sistema	\N	\N
295	\N	San Joaquin	t	t	f	f	f	f	f	f	t	10	3	4	7	701	70101	2026-08-27	2026-08-27	08:00:00	100	10	2	1a0439a4626-65a0812a2047e	43	2026-09-17 17:52:03.892851	t	f	t	t	f	f	f	f	f	f	f	f	t	t	t	sistema	\N	\N
325644	79	Barrio Nueva Jerusalén	f	f	f	f	f	t	t	f	f	12	3	5	7	701	70101	2026-09-08	2026-09-07	15:30:00	95	22	5	5db0e2e7-e968-4282-868c-efe862fee440	28	2026-09-08 22:59:39.561781	t	f	f	f	f	f	f	f	t	t	t	f	f	f	f	sistema	\N	\N
325643	79	Comunidad San Miguel	t	f	f	f	f	f	f	t	t	2	3	5	7	701	70101	2026-09-08	2026-09-07	15:30:00	180	40	15	6e47295f-8c8e-40cd-bb3d-51f82b534d92	28	2026-09-08 22:59:39.561781	t	f	t	f	f	f	f	f	f	t	f	f	t	f	t	sistema	\N	\N
325669	\N	Las Lomas	f	f	f	f	f	f	f	f	f	1	2	4	7	701	70101	2026-09-18	2026-09-18	13:00:00	15	1	2	24a09964-e0c8-49cb-87cb-be9ed259230d	130	2026-09-18 12:38:09.814524	t	f	f	f	f	f	f	f	f	t	f	f	f	f	f	sistema	\N	\N
293	\N	Claveles	t	t	f	f	f	f	f	t	t	2	3	2	7	701	70101	2026-08-27	2026-08-27	05:00:00	50	10	5	1a0433d93ee-65a06a889db54	36	2026-08-27 10:38:15.296195	t	f	t	f	f	f	f	f	f	f	f	f	t	t	t	sistema	\N	\N
325645	79	Zona Los Pinos	t	f	t	t	f	t	f	f	f	13	3	5	7	701	70101	2026-09-08	2026-09-07	15:30:00	240	55	28	f8500606-727f-49b9-b0a1-082cd5548179	28	2026-09-08 22:59:39.561781	t	f	t	f	t	t	t	f	t	f	f	f	t	f	f	sistema	\N	\N
303	\N	Paititi	t	t	f	f	f	f	f	f	t	10	2	1	7	702	70201	2026-08-27	2026-08-27	09:00:00	0	50	80	1a043fdb8f8-65a09971a8985	47	2026-08-27 12:11:36.569926	t	f	t	f	f	f	f	f	f	f	f	f	t	t	t	sistema	\N	\N
297	\N	Walcota	f	t	f	f	f	t	f	f	t	20	6	1	7	701	70101	2026-08-27	2026-08-27	17:00:00	216	222	853	1a043f9105d-65a0984e7edd3	100	2026-08-27 12:08:37.583582	t	f	f	f	f	f	f	f	t	f	f	f	t	t	t	sistema	\N	\N
325648	\N		f	f	f	f	f	f	f	f	f	\N	2	\N	7	701	70101	2026-09-15	\N	\N	0	0	0	57e30299-42d9-482b-83d3-85583b4a4503	28	2026-09-15 11:47:24.569571	t	f	f	f	f	f	f	f	f	f	f	f	f	f	f	sistema	\N	\N
304	\N	Chimuchurri	f	t	f	f	t	f	f	f	t	2	2	1	7	701	70105	2026-08-27	2026-08-23	06:00:00	1500	69	25	1a043fe70c9-65a0999e893f9	52	2026-08-27 12:12:23.627402	t	f	f	t	f	f	f	t	f	f	f	f	t	t	t	sistema	\N	\N
268	\N	Girasoles 	f	t	f	f	f	t	f	f	t	12	2	7	7	701	70101	2026-08-27	2026-08-24	20:00:00	50	10	5	1a04185975e-659fff1d7488b	36	2026-08-27 00:43:17.918904	f	f	f	f	f	f	f	f	t	f	f	f	t	t	t	sistema	\N	\N
270	\N	Rosas Salud	f	t	f	f	f	f	f	f	t	2	2	2	7	701	70101	2026-08-27	2026-08-26	16:00:00	20	4	2	1a0418e93d5-65a0014f17a12	36	2026-08-27 00:50:58.13442	t	f	f	t	f	f	f	f	f	f	f	f	t	t	t	sistema	\N	\N
325649	\N	Viacha - Sorata	t	f	f	f	f	f	f	t	f	1	2	3	2	206	20601	2026-09-15	2026-09-15	05:00:00	70	15	30	007acde3-c6a4-48d5-9153-58b0d9124924	127	2026-09-15 17:34:47.483561	t	f	t	f	f	f	f	f	f	f	f	f	t	f	f	sistema	\N	\N
300	\N	Lomas De Arenas 	t	t	f	f	f	t	f	t	t	10	6	1	7	701	70101	2026-08-27	2026-08-09	03:00:00	126	14	14	1a043fcee90-65a099403e617	76	2026-09-04 11:36:32.460338	t	f	t	f	t	f	f	f	t	t	f	f	t	t	t	sistema	\N	\N
299	\N	San Pedro	t	t	f	t	f	f	f	f	t	2	2	1	7	704	70404	2026-08-27	2026-08-27	04:00:00	250	40	45	1a043fc9212-65a09929a971d	77	2026-08-27 12:10:26.291526	f	f	t	t	f	f	t	f	f	f	f	f	t	t	t	sistema	\N	\N
301	\N	Las. Lomas 	t	t	f	f	f	f	f	f	t	10	2	4	7	701	70101	2026-08-27	2026-08-27	10:00:00	100	80	50	1a043fd59a1-65a0995a6287a	64	2026-08-27 12:11:12.165758	t	f	t	f	f	f	f	f	f	f	f	f	t	t	t	sistema	\N	\N
277	\N	Margaritas	f	t	f	t	f	f	f	f	t	2	6	5	7	701	70101	2026-08-27	2026-08-21	16:00:00	15	3	5	1a0419434e5-65a002aee9f56	36	2026-09-17 17:56:23.971047	t	f	f	f	f	f	t	f	f	f	f	f	t	t	t	sistema	\N	\N
278	\N	Tulipan	f	t	f	f	t	f	f	f	t	2	3	5	7	701	70101	2026-08-27	2026-08-21	\N	40	10	5	1a0419a2985-65a0042323274	36	2026-09-07 14:09:46.525321	t	f	f	f	f	f	f	t	f	f	f	f	t	t	t	sistema	\N	\N
302	\N	Distrito 4	t	t	f	f	f	f	f	t	t	10	2	1	7	710	71001	2026-08-27	2026-08-27	12:00:00	1000	50	150	1a043fd6e68-65a0995f746cc	60	2026-08-27 12:11:17.482251	t	f	t	f	f	f	f	f	f	f	f	f	t	t	t	sistema	\N	\N
305	\N	Barrigal	t	t	f	f	f	f	f	t	t	12	6	1	7	701	70101	2026-08-27	2026-08-26	04:00:00	12000	2200	200	1a043febc4b-65a099b0f85c0	71	2026-09-04 11:35:53.055386	t	f	t	t	f	f	f	f	f	f	f	f	t	t	t	sistema	\N	\N
306	\N	Lomas	t	t	f	f	f	t	f	t	t	1	2	1	7	701	70102	2026-08-27	2026-08-22	04:00:00	500	100	10	1a043fec538-65a099b3265d3	63	2026-08-27 12:12:45.241672	t	f	t	f	f	f	f	f	t	f	f	f	t	t	t	sistema	\N	\N
325666	\N	San Bernardo 	f	f	f	f	f	f	f	f	t	2	3	14	7	701	70101	2026-09-16	2026-09-16	14:00:00	50	5	10	28c2fafb-f77c-4710-ab84-1055841b892f	130	2026-09-16 14:25:30.700715	t	f	f	f	f	f	f	f	f	f	f	f	f	f	t	sistema	\N	\N
298	\N	Torno	t	t	f	f	f	f	f	f	t	2	2	1	7	701	70101	2026-08-27	2026-08-27	05:00:00	2000	500	20	1a043fc20ab-65a0990df9f6f	89	2026-08-27 12:14:02.949225	t	f	t	f	f	f	f	f	f	f	f	f	t	t	t	sistema	\N	\N
308	\N	Satelite 	f	t	f	t	f	f	f	f	t	2	2	1	7	701	70101	2026-08-27	2026-08-27	10:00:00	540	125	8	1a04401c894-65a09a6f785d1	103	2026-08-27 12:16:02.709571	t	f	f	f	f	f	t	f	f	f	f	f	t	t	t	sistema	\N	\N
309	\N	Montero Hoyos 	t	t	f	f	f	t	f	f	t	10	2	1	7	701	70105	2026-08-27	2026-08-25	07:00:00	256	54	80	1a04402f3ce-65a09ab885e38	68	2026-08-27 12:17:19.312523	t	f	t	t	f	f	f	f	t	f	f	f	t	t	t	sistema	\N	\N
310	\N	D-3	t	t	f	f	f	f	f	f	t	10	2	7	7	701	70104	2026-08-27	2026-08-27	16:00:00	250	15	5	1a0440413ef-65a09afede178	104	2026-08-27 12:18:33.073411	t	f	t	f	f	f	f	f	f	t	f	f	t	t	t	sistema	\N	\N
290	\N	Validación 1	t	t	f	t	f	f	f	t	t	20	1	4	7	701	70101	2026-08-27	2026-08-27	07:00:00	100	5	3	1a04263790a-65a035490d132	43	2026-08-27 04:44:32.727301	t	f	t	t	f	f	t	f	f	f	f	f	t	t	t	sistema	\N	\N
311	\N	11	t	t	f	f	f	t	f	t	t	10	6	8	7	701	70101	2026-08-27	2026-08-27	08:00:00	101	10	5	1a0444a0884-65a0ac131464a	85	2026-08-28 05:27:36.246213	t	f	t	f	f	f	f	f	t	f	f	f	t	t	t	sistema	\N	\N
294	\N	Montero Hoyos	t	t	f	f	f	t	f	t	t	10	4	1	7	701	70101	2026-08-27	2026-08-26	04:00:00	100	20	5	1a04398dded-65a080d22e9a5	46	2026-09-17 00:01:26.304303	t	f	t	f	t	f	f	f	t	f	f	f	t	t	t	sistema	\N	\N
307	\N	Pipi Parirenda	t	t	f	f	f	f	f	f	t	2	2	6	7	707	70706	2026-08-27	2026-08-27	14:00:00	1500	1200	50	1a043ff3016-65a099cd3d917	62	2026-08-27 12:13:12.599711	t	f	t	f	f	f	f	f	f	t	f	f	t	t	t	sistema	\N	\N
230	\N	Obrajes	f	t	f	f	f	f	f	f	t	12	6	5	2	201	20101	2026-08-25	2026-08-25	21:00:00	1250	250	30	1a03bf3a450-659ea2fb9da3c	29	2026-10-06 10:03:36.995745	t	f	f	f	t	f	f	f	f	f	f	f	t	t	t	sistema	\N	\N
229	\N	Achumani	f	t	f	f	f	t	f	f	t	12	6	5	2	201	20101	2026-08-25	2026-08-24	20:00:00	1000	200	4	1a03bf0a9ca-659ea24173ecc	29	2026-10-06 10:03:50.351234	t	f	f	f	f	f	f	f	t	f	f	f	t	t	t	sistema	\N	\N
325670	\N	San Bernardo 	f	f	f	f	t	f	f	f	f	1	3	19	7	701	70101	2026-09-18	2026-09-18	14:00:00	11	0	0	a651db58-178d-4d6c-bfc8-416ca6dd6dc9	130	2026-10-08 17:01:45.65394	t	f	f	f	f	f	f	t	f	f	f	f	f	f	f	sistema	\N	\N
342575	\N	Luchuma 	t	t	f	f	f	t	t	t	f	2	2	5	5	506	50601	2026-10-08	2026-10-08	\N	50	30	50	bfcfa2e6-22df-4e23-aa6b-483fd1374677	1092	2026-10-08 16:55:42.241511	t	f	t	f	f	f	f	f	t	t	t	t	t	t	f	sistema	\N	\N
342555	16995	TICOHAYA	f	t	f	f	f	t	f	f	f	2	3	32	2	204	20405	2026-10-05	2026-10-03	16:00:00	22	5	5	9160d58e-379d-49b5-9307-9bbb729dc297	1078	2026-10-05 14:11:26.999766	t	f	f	t	f	f	f	f	t	f	f	f	f	t	f	sistema	\N	\N
342554	\N		f	f	f	f	f	f	f	f	f	\N	1	\N	7	701	70101	2026-09-28	2026-09-28	08:00:00	0	0	0	6eb97aad-181a-4cce-a2a3-5bcfeebc361c	42	2026-09-28 15:36:31.144335	t	f	f	f	f	f	f	f	f	f	f	f	f	f	f	sistema	\N	\N
342577	\N	Capital El Choro 	t	f	f	f	f	f	t	t	f	2	2	18	4	401	40103	2026-10-08	2026-10-08	22:00:00	950	39	110	4076236d-fb76-4966-998b-875029cde2e9	1103	2026-10-08 16:59:17.110289	t	f	t	f	f	f	f	f	f	t	t	t	t	f	f	sistema	\N	\N
342574	\N	distrito 5	f	f	f	f	f	t	f	f	f	2	2	4	5	506	50601	2026-10-08	2026-10-08	05:00:00	75	15	10	3f88d431-5a82-4b37-8068-16478b08cd5b	1100	2026-10-08 16:55:27.377645	t	f	f	f	f	f	f	f	t	f	f	f	f	f	f	sistema	\N	\N
342600	\N	Acre Antequera	f	t	f	f	f	f	t	f	f	5	2	4	4	406	40603	2026-10-09	2026-10-08	04:00:00	75	15	10	c2c9ec80-928c-4b0b-9fe7-f3f2ac420d37	1143	2026-10-09 11:40:46.308978	t	f	f	t	f	f	f	f	f	t	t	t	f	t	f	sistema	\N	\N
342576	\N	Lequepata 	f	f	f	f	f	f	t	f	f	2	2	12	5	512	51201	2026-10-08	2026-10-02	18:00:00	75	15	15	022e9385-dd36-4427-8b06-0f617535c743	1096	2026-10-08 16:57:40.951004	t	f	f	f	f	f	f	f	f	f	t	f	f	f	f	sistema	\N	\N
342557	16996	TICOHAYA	t	f	f	f	f	f	t	t	f	2	3	7	2	204	20405	2026-10-05	2026-10-04	18:00:00	41	5	10	18872d6d-966c-41be-9656-8e2901069e4a	1078	2026-10-05 15:13:57.22371	t	f	t	f	f	f	f	f	f	t	t	t	t	f	f	sistema	\N	\N
342556	16997	TICOHAYA	f	f	f	f	f	f	t	f	f	2	3	5	2	204	20405	2026-10-05	2026-10-03	07:00:00	24	9	12	746c9e37-466a-4393-89b2-2f2c3f6f2fff	1078	2026-10-05 15:14:20.693261	t	f	f	f	f	f	f	f	f	t	t	t	f	f	f	sistema	\N	\N
342602	\N	Husñaya	f	f	f	f	f	t	f	f	f	2	2	1	4	401	40103	2026-10-09	2026-10-08	08:00:00	75	15	40	e7f03316-1e92-4bc5-b357-e475b61fce2c	1142	2026-10-09 11:41:22.332385	t	f	f	f	f	f	f	f	t	f	f	f	f	f	f	sistema	\N	\N
342559	\N	Angel Caido	f	f	f	f	f	t	t	f	f	2	2	4	2	201	20102	2026-10-08	2026-10-02	06:00:00	250	80	50	64e6b22e-20fd-49d4-8cfe-76b7388408d5	1083	2026-10-08 11:56:59.781989	t	f	f	f	f	f	f	f	t	t	t	f	f	f	f	sistema	\N	\N
342578	\N	Escara	t	f	f	f	f	f	t	t	f	2	2	24	4	405	40502	2026-10-08	2026-10-04	09:00:00	150	100	75	9b2ec1de-d942-4994-9e8d-74ab1e622aed	1109	2026-10-08 16:59:50.404801	t	f	t	f	f	f	f	f	f	t	t	f	t	f	f	sistema	\N	\N
342605	\N	Villa Esperanza 	f	f	f	f	f	f	t	f	f	2	2	4	4	408	40801	2026-10-09	2026-04-10	02:00:00	45	30	15	ecf334fa-c624-4279-917e-bb235e1b0a14	1172	2026-10-09 11:41:49.068023	t	f	f	f	f	f	f	f	f	t	t	f	f	f	f	sistema	\N	\N
342563	\N	Tarija	f	f	f	f	f	t	f	f	f	2	2	26	6	601	60101	2026-10-08	2026-10-08	00:00:00	75	15	10	8af880a6-440d-4863-abdb-49f97e3e2d18	1094	2026-10-08 16:51:54.222734	t	f	f	f	f	f	f	f	t	f	f	f	f	f	f	sistema	\N	\N
342579	\N	Rrr	f	f	f	f	f	f	f	f	f	7	2	20	2	201	20104	2026-10-08	2026-10-08	07:00:00	75	11	10	0a2a1320-ac29-4ead-8152-307aa3d58436	136	2026-10-08 17:26:22.525225	t	f	f	f	f	f	f	f	f	f	f	f	f	f	f	sistema	\N	\N
342567	\N	Viluyo	f	f	f	f	f	f	f	f	f	9	2	12	4	407	40701	2026-10-08	2026-10-08	05:00:00	75	15	10	fe7bafc9-da31-4df1-a621-98ee078cb271	1093	2026-10-08 16:51:58.387641	t	f	f	f	f	f	f	f	f	t	f	f	f	f	f	sistema	\N	\N
342580	\N	Husñaya Hospitaya	f	f	f	f	f	f	f	f	f	2	2	18	4	401	40103	2026-10-09	2026-10-08	12:00:00	105	38	50	0e1777b0-7f76-4ee6-a1ec-7d613945f42b	1142	2026-10-09 11:37:44.791218	t	f	f	f	f	f	f	f	f	f	f	f	f	f	f	sistema	\N	\N
342581	\N	Queñu	f	f	f	f	f	t	f	f	f	2	2	3	2	204	20402	2026-10-09	2026-10-08	04:00:00	75	15	10	9e23984e-01f0-4c59-a300-88a8b9108a9a	1147	2026-10-09 11:37:53.98656	t	f	f	f	f	f	f	f	t	f	f	f	f	f	f	sistema	\N	\N
342569	\N	Huayhuasi 	f	f	f	f	f	f	f	f	f	7	2	12	2	210	21004	2026-10-08	\N	\N	75	15	10	91b1d0fa-d0f8-4bdf-8c72-71b36707ca20	1110	2026-10-08 16:52:08.649756	t	f	f	f	f	f	f	f	f	t	f	f	f	f	f	sistema	\N	\N
342562	\N	Sora Sora	f	f	f	f	f	t	f	f	f	2	2	12	2	201	20101	2026-10-08	2026-10-02	18:00:00	75	15	10	30274fb3-731c-4eb7-9b39-762f3407cff5	1088	2026-10-08 16:51:51.52705	t	f	f	f	f	f	f	f	t	f	f	f	f	f	f	sistema	\N	\N
342571	\N	Huayllamarca	f	f	f	f	f	t	f	f	f	2	2	12	4	416	41601	2026-10-08	2026-10-08	16:00:00	75	15	10	44fec94f-a9b6-4f23-a121-e82a458cf0d0	1115	2026-10-08 16:52:25.753583	t	f	f	f	f	f	f	f	t	f	f	f	f	f	f	sistema	\N	\N
342564	\N	Andina	f	f	f	f	f	f	f	f	f	2	2	5	2	211	21105	2026-10-08	2026-09-28	16:00:00	21	1000	500	feafc978-77a7-424a-8b7a-ccd90b7fd12d	1116	2026-10-08 16:51:56.187832	t	f	f	f	f	f	f	f	f	t	f	f	f	f	f	sistema	\N	\N
342566	\N	Calama	f	f	f	f	f	f	f	f	f	10	2	12	4	412	41202	2026-10-08	2026-10-08	08:00:00	75	15	10	e5ef32ac-9cac-4a19-b0f1-581a3fd2c2df	1102	2026-10-08 16:51:56.442177	t	f	f	f	f	f	f	f	f	t	f	f	f	f	f	sistema	\N	\N
342568	\N	Tica Tica	f	f	f	f	f	t	f	f	f	10	2	12	5	512	51202	2026-10-08	2026-08-10	03:00:00	27	80	1500	2990eed2-9a60-4e66-a124-623189ec2559	1112	2026-10-08 16:52:05.566395	t	f	f	f	f	f	f	f	t	f	f	f	f	f	f	sistema	\N	\N
342570	\N	Chuquichambi	f	f	f	f	f	t	f	f	f	2	2	12	4	416	41601	2026-10-08	2026-10-08	00:00:00	75	15	10	dde0825a-a0ca-491a-b6b2-a9bbd793e23b	1118	2026-10-08 16:52:21.641369	t	f	f	f	f	f	f	f	t	f	f	f	f	f	f	sistema	\N	\N
342560	\N	Sajama 	f	f	f	f	f	f	t	f	f	5	2	43	4	404	40401	2026-10-08	2026-10-07	15:00:00	75	15	10	a7cdca1b-bd80-4918-936d-37c986b8c6d8	1089	2026-10-08 16:50:11.948646	t	f	f	f	f	f	f	f	f	f	t	f	f	f	f	sistema	\N	\N
342561	\N	Machohuyo	f	f	f	f	f	f	f	f	f	2	2	4	4	415	41501	2026-10-08	2026-01-12	05:00:00	75	15	15	79962e36-59da-4d29-953b-03b7583ede31	1108	2026-10-08 16:51:00.602859	t	f	f	f	f	f	f	f	f	f	f	f	f	f	f	sistema	\N	\N
342573	\N	Cairoma	f	f	f	f	f	f	f	f	f	2	2	12	2	209	20905	2026-10-08	2026-10-02	02:00:00	75	15	10	1c812576-5bae-46da-a336-e4c5aa1326b2	1091	2026-10-08 16:53:43.551667	t	f	f	f	t	f	f	f	f	t	f	f	f	f	f	sistema	\N	\N
342572	\N	2	f	f	t	f	f	t	t	f	f	10	2	12	5	508	\N	2026-10-08	2026-08-17	16:00:00	75	15	10	bd6871f0-96d8-4d61-af7f-ccde33506f2f	1107	2026-10-08 16:52:50.684963	t	f	f	f	f	t	f	f	t	t	t	t	f	f	f	sistema	\N	\N
342565	\N	Lequepata	f	f	f	f	f	t	f	f	f	2	2	12	5	512	51201	2026-10-08	2026-10-02	18:00:00	75	15	10	97d739e6-f545-41e3-b77c-4648782e74ca	1096	2026-10-08 16:51:56.210588	t	f	f	f	f	f	f	f	t	f	f	f	f	f	f	sistema	\N	\N
342582	\N	Tacobamba	f	f	f	f	f	f	f	f	f	2	2	29	2	209	20902	2026-10-09	2026-10-08	04:00:00	25	15	10	2a4fc72d-c60c-4135-be2e-0c16dd461293	1132	2026-10-09 11:38:07.116177	t	f	f	f	f	f	f	f	f	f	f	f	f	f	f	sistema	\N	\N
342583	\N	Iguembe	f	f	f	f	f	t	f	f	f	2	2	7	1	110	11001	2026-10-09	2026-10-08	04:00:00	75	15	10	cb0ff13d-48a5-4d2c-bd4d-f2d89f21a9cb	1157	2026-10-09 11:38:17.765884	t	f	f	f	f	f	f	f	t	f	f	f	f	f	f	sistema	\N	\N
342637	\N	santa emilia	f	f	f	f	f	t	f	f	f	2	2	1	8	802	80202	2026-10-09	2026-10-09	10:00:00	75	15	10	23987212-0edf-4994-9f2f-1e660e4d11da	1186	2026-10-09 16:28:34.077293	t	f	f	f	f	f	f	f	t	f	f	f	f	f	f	sistema	\N	\N
342590	\N	Yaco	f	f	f	f	f	t	f	f	f	13	2	5	2	209	20903	2026-10-09	2026-10-08	08:00:00	75	15	10	4b3b78d1-d3a9-4ddc-b41c-c1657d585d6d	1136	2026-10-09 11:38:30.168469	t	f	f	f	f	f	f	f	t	f	f	f	f	f	f	sistema	\N	\N
342589	\N	Sacabamba	f	f	f	f	f	t	f	f	f	2	2	7	5	504	50401	2026-10-09	2026-10-09	08:00:00	50	20	10	d592f3fe-8a28-4aa6-aee9-8bdbea23fe4f	1153	2026-10-09 11:38:28.371577	t	f	f	f	f	f	f	f	t	f	f	f	f	f	f	sistema	\N	\N
342606	\N	21 De Abril	f	f	f	f	f	t	f	f	f	13	2	29	8	804	80402	2026-10-09	2026-10-08	04:00:00	20	20	20	3251c8ff-43e1-4d31-bd6b-e1b19290179f	1135	2026-10-09 11:42:00.69046	t	f	f	f	f	f	f	f	t	f	f	f	f	f	f	sistema	\N	\N
342591	\N	Sucre 	f	f	f	f	f	f	f	f	f	2	2	2	1	101	10101	2026-10-09	2026-10-08	09:00:00	20	10	10	1852a05f-fe44-4579-8794-5fb1da05c103	1134	2026-10-09 11:38:30.530815	t	f	f	f	f	f	f	f	f	t	f	f	f	f	f	sistema	\N	\N
342592	\N	Ñuñumayani 	f	f	f	f	f	t	f	f	f	2	2	4	3	311	31101	2026-10-09	2026-10-08	04:00:00	10	10	10	2ccd1948-384f-46d7-a9df-50078c4362d3	1144	2026-10-09 11:38:30.491706	t	f	f	f	f	f	f	f	t	f	f	f	f	f	f	sistema	\N	\N
342593	\N	Tuisuri	f	f	f	f	f	t	f	f	f	5	2	6	5	501	50102	2026-10-09	2026-10-09	09:00:00	75	15	10	b8d9041d-ab82-41a3-914b-2380def1155b	1149	2026-10-09 11:38:34.301168	t	f	f	f	f	f	f	f	t	f	f	f	f	f	f	sistema	\N	\N
342594	\N	Irpavi	f	f	f	f	f	t	f	f	f	13	2	29	2	201	20101	2026-10-09	2026-10-08	04:00:00	75	15	10	26c404e0-d4a9-4f4f-b903-461dc470f1aa	1088	2026-10-09 11:38:34.474714	t	f	f	f	f	f	f	f	t	f	f	f	f	f	f	sistema	\N	\N
342586	\N	Ichoca	f	f	f	f	f	t	f	f	f	2	2	5	2	210	21005	2026-10-09	2026-10-09	\N	75	15	10	83a090b7-d114-44ed-a01a-1c345838ca5e	1168	2026-10-09 11:38:24.401013	t	f	f	f	f	f	f	f	t	f	f	f	f	f	f	sistema	\N	\N
342584	\N	Fatima	f	f	f	f	f	t	f	f	f	10	2	44	8	801	80101	2026-10-09	2026-10-08	16:00:00	75	15	10	d11a3f39-1f48-4b53-b990-37dbfef44fe1	1140	2026-10-09 11:38:22.207783	t	f	f	f	f	f	f	f	t	f	f	f	f	f	f	sistema	\N	\N
342608	\N	Piriquina	t	f	f	f	f	f	f	t	f	2	2	18	5	513	51302	2026-10-09	2026-10-08	04:00:00	75	15	10	d063f87b-c7ea-4394-a6e2-e6bba9082d32	1146	2026-10-09 11:43:12.772322	t	f	t	f	f	f	f	f	f	f	f	f	t	f	f	sistema	\N	\N
342607	\N	Sacabamba	f	f	f	f	f	t	t	f	f	2	2	18	5	505	50501	2026-10-09	2026-10-08	04:00:00	75	15	10	93144e23-3ca7-4489-bf4e-47673b156e63	1152	2026-10-09 11:43:00.90323	t	f	f	f	f	f	f	f	t	t	t	t	f	f	f	sistema	\N	\N
342588	\N	Tiahuanacu	f	f	f	f	f	t	f	f	f	1	2	40	2	208	20803	2026-10-09	2026-10-08	09:00:00	75	15	10	a12dfd89-6bca-4fc8-992f-78b6b44e6d2e	1166	2026-10-09 11:38:27.322782	t	f	f	f	f	f	f	f	t	f	f	f	f	f	f	sistema	\N	\N
342595	\N	Centro Poblado Quime	f	f	f	f	f	t	f	f	f	2	2	29	2	210	21002	2026-10-09	2026-10-08	04:00:00	75	15	10	04214ad1-d0d5-4194-b724-4245efefada9	1145	2026-10-09 11:38:35.043845	t	f	f	f	f	f	f	f	t	f	f	f	f	f	f	sistema	\N	\N
342603	\N	Marquirivi 	f	f	f	f	f	t	f	f	f	2	2	1	2	213	21306	2026-10-09	2026-10-09	09:00:00	75	15	10	3e9bd9c8-276e-49ab-96d7-bae24abcfdaf	1163	2026-10-09 11:41:25.06005	t	f	f	f	f	f	f	f	t	f	f	f	f	f	f	sistema	\N	\N
342601	\N	La Rivera	f	f	f	f	f	t	f	f	f	2	2	4	4	415	41501	2026-10-09	2026-10-08	20:00:00	75	15	10	de47f621-8bfb-494f-bf01-bfc3fb894e0d	1141	2026-10-09 11:40:57.760304	t	f	f	f	f	f	f	f	t	f	f	f	f	f	f	sistema	\N	\N
342609	\N	Santa Rosa 	t	f	f	f	f	t	f	t	f	13	2	29	1	110	11002	2026-10-09	2026-10-08	04:00:00	75	15	10	0b34c6b3-141a-4e30-8c75-d065625f277d	1127	2026-10-09 11:44:05.25632	t	f	t	f	f	f	f	f	t	f	f	f	t	f	f	sistema	\N	\N
342598	\N	San Pedro	f	f	f	f	f	t	f	f	f	2	2	29	6	605	60501	2026-10-09	2026-10-08	16:00:00	75	15	10	faa1227b-279e-44a4-89eb-eac03223ce3d	1138	2026-10-09 11:38:41.619665	t	f	f	f	f	f	f	f	t	f	f	f	f	f	f	sistema	\N	\N
342596	\N	Senda 2	f	f	f	f	f	t	f	f	f	10	2	29	3	312	31204	2026-10-09	2026-10-08	07:00:00	100	50	15	1a880b04-c455-4b5e-83cf-88ecdbbe6de3	1159	2026-10-09 11:38:36.433107	t	f	f	f	f	f	f	f	t	f	f	f	f	f	f	sistema	\N	\N
342597	\N	Campo Largo	f	f	f	f	f	f	t	f	f	9	2	5	6	603	60302	2026-10-09	2026-10-07	15:00:00	25	15	10	39ffb532-75a7-4776-8158-0b47a1842efb	1160	2026-10-09 11:38:38.398167	t	f	f	f	f	f	f	f	f	t	t	t	f	f	f	sistema	\N	\N
342585	\N	Aguirre	f	f	f	f	f	t	f	f	f	10	2	17	3	310	\N	2026-10-09	2026-08-17	\N	75	15	10	f07042fc-09c3-4188-a09f-5c994f1426da	1164	2026-10-09 11:38:23.495648	t	f	f	f	f	f	f	f	t	f	f	f	f	f	f	sistema	\N	\N
342604	\N	Chambase Chico	f	f	f	f	f	f	t	f	f	2	2	4	3	311	31101	2026-10-09	2026-10-08	02:00:00	75	15	40	3c8b2ad6-dd45-4b41-a2ed-2ae2424593bc	1156	2026-10-09 11:41:34.915634	t	f	f	f	f	f	f	f	f	t	t	t	f	f	f	sistema	\N	\N
342587	\N	Totora 	f	f	f	f	f	t	f	f	f	2	2	4	5	501	50103	2026-10-09	2026-10-08	04:00:00	75	15	10	a8e9e70d-2127-4673-a9e6-26b1a6b8f84c	1155	2026-10-09 11:38:25.706574	t	f	f	f	f	f	f	f	t	f	f	f	f	f	f	sistema	\N	\N
342599	\N	Pampas De ravelo	f	f	f	f	f	f	f	f	f	2	1	5	5	504	50402	2026-10-09	2026-10-09	05:00:00	0	0	0	9ed22a64-a1a2-43ca-8959-f2dab670ffde	1170	2026-10-09 11:39:12.84602	t	f	f	f	f	f	f	f	f	f	f	f	f	f	f	sistema	\N	\N
342610	\N	Vitichi	f	f	f	f	f	t	f	t	f	10	2	5	5	506	50602	2026-10-09	2026-10-08	16:00:00	75	15	10	a929fcbb-b117-4ccf-a0e6-777f7604a776	1162	2026-10-09 11:45:13.734647	t	f	f	f	f	f	f	f	t	f	f	f	t	f	f	sistema	\N	\N
342611	\N	Queñi	f	f	f	f	f	f	t	f	f	2	2	3	2	204	20402	2026-10-09	2026-10-08	10:00:00	75	15	10	cc7b4e45-3039-49a4-bd73-1a65e6aa3828	1147	2026-10-09 11:45:44.404836	t	f	f	f	f	f	f	f	f	t	t	t	f	f	f	sistema	\N	\N
342612	\N	Cóndor Mayu	f	f	f	f	f	f	f	f	t	2	2	5	3	307	30702	2026-10-09	2026-10-09	08:00:00	270	74	54	20fe266b-f37a-4dcf-865f-5dc438015b5e	1174	2026-10-09 11:53:11.296953	t	f	f	f	f	f	f	f	f	f	f	f	f	f	t	sistema	\N	\N
342614	\N	Turco	f	f	f	f	f	f	t	f	f	7	2	4	4	404	40402	2026-10-09	2026-10-08	08:00:00	75	15	10	01c83154-dc24-412d-b5ae-69d2f7bccc6e	1154	2026-10-09 12:13:43.856998	t	f	f	f	f	f	f	f	f	t	t	t	f	f	f	sistema	\N	\N
342617	\N	Andamarca	f	f	f	f	f	f	t	f	f	5	2	18	4	412	41201	2026-10-09	2026-10-08	09:00:00	75	15	10	f38c7ec5-bf08-412d-b253-cd3f8c099f3b	1176	2026-10-09 16:24:27.432374	t	f	f	f	f	f	f	f	f	f	t	f	f	f	f	sistema	\N	\N
342638	\N	Coipasi	f	f	f	f	f	t	t	f	f	2	2	5	5	503	50302	2026-10-09	2026-10-08	06:00:00	75	75	10	b52cd907-0ccc-4186-b797-2c46a019c220	1187	2026-10-09 16:33:45.896844	t	f	f	f	f	f	f	f	t	t	t	f	f	f	f	sistema	\N	\N
342619	\N	Pioneros	f	f	f	f	f	t	f	f	f	10	2	26	3	310	31003	2026-10-09	2026-10-08	10:00:00	75	15	10	e816af68-8078-4218-bb37-e6ec33ddbb15	1182	2026-10-09 16:25:51.539971	t	f	f	f	f	f	f	f	t	f	f	f	f	f	f	sistema	\N	\N
342621	\N	Cajiata 	f	f	f	f	f	t	f	f	f	2	2	4	2	202	20202	2026-10-09	2026-10-09	04:00:00	75	15	10	78ff047a-0ed2-4abc-8b89-b4ae2877c8a9	1197	2026-10-09 16:25:54.176511	t	f	f	f	f	f	f	f	t	f	f	f	f	f	f	sistema	\N	\N
342623	\N	Raqaypampa 	f	f	f	f	f	t	f	f	f	21	2	18	3	313	31304	2026-10-09	2026-10-09	06:00:00	75	15	10	6af57be2-bc33-4c2e-9fce-842afc73b5dc	1180	2026-10-09 16:25:54.611027	t	f	f	f	f	f	f	f	t	f	f	f	f	f	f	sistema	\N	\N
342613	\N	Cotosi	f	f	t	f	f	f	f	f	f	2	2	32	2	204	20402	2026-10-09	2026-10-08	04:00:00	75	15	10	b6a5b310-e028-4164-a25f-9e9afd605c1c	1147	2026-10-09 11:54:39.378278	t	f	f	f	t	t	f	f	f	f	f	f	f	f	f	sistema	\N	\N
342616	\N	Kahara	f	f	f	f	f	f	f	f	f	2	2	7	2	210	21006	2026-10-09	2026-10-08	11:00:00	75	15	10	ae4b364b-fbfd-4382-8f75-4412bafb3ce3	1087	2026-10-09 16:24:16.928297	t	f	f	f	f	f	f	f	f	t	f	f	f	f	f	sistema	\N	\N
342615	\N	Okoruro	f	f	f	f	f	f	t	f	f	5	2	4	2	203	20303	2026-10-09	2026-10-05	08:00:00	1000	100	50	49519d37-3a8d-4744-95c0-6b243d5bcba9	1171	2026-10-09 12:46:36.684363	t	f	f	f	f	f	f	f	f	t	t	t	f	f	f	sistema	\N	\N
342625	\N	Puerto Ruso	f	f	f	f	f	f	f	f	f	2	2	18	2	215	21501	2026-10-09	2026-10-08	06:00:00	75	15	10	a93618f9-c17b-4cf2-840d-7c7d9ca4c002	1185	2026-10-09 16:25:57.434993	t	f	f	f	f	f	f	f	f	t	f	f	f	f	f	sistema	\N	\N
342620	\N	Irpavi	f	f	f	f	f	t	f	f	f	13	2	29	2	201	20101	2026-10-09	2026-10-08	06:00:00	75	1	10	eaeec63a-542e-46fd-b7ff-9d57afb44f5a	1088	2026-10-09 16:25:53.467234	t	f	f	f	f	f	f	f	t	f	f	f	f	f	f	sistema	\N	\N
342622	\N	Soracachi	f	f	f	f	f	f	f	f	f	2	2	4	4	401	40104	2026-10-09	2026-10-09	04:00:00	70	18	20	0e31f9b4-9c7c-485f-a135-4a67e8845b3c	1189	2026-10-09 16:25:54.499777	t	f	f	f	f	f	f	f	f	t	f	f	f	f	f	sistema	\N	\N
342624	\N	Loma Linda	f	f	f	f	f	t	f	f	f	2	2	5	2	220	22002	2026-10-09	2026-10-08	15:00:00	75	15	10	ade6491c-d152-4b7f-a816-9175a57ec228	1175	2026-10-09 16:25:57.306994	t	f	f	f	f	f	f	f	t	f	f	f	f	f	f	sistema	\N	\N
342626	\N	Villa Carmen	f	f	f	f	f	t	f	f	f	2	2	24	1	101	10102	2026-10-09	2026-10-02	10:00:00	75	15	10	17a11d3c-cbef-48a2-950f-75615d13757b	1124	2026-10-09 16:25:58.038536	t	f	f	f	f	f	f	f	t	f	f	f	f	f	f	sistema	\N	\N
342630	\N	Uyuni	f	f	f	f	f	t	f	f	f	2	2	4	5	502	50203	2026-10-09	2026-10-01	14:00:00	75	15	10	40045513-e9a2-40aa-b162-d7b6a783b73b	1192	2026-10-09 16:25:59.482138	t	f	f	f	f	f	f	f	t	f	f	f	f	f	f	sistema	\N	\N
342628	\N	Villa 22 De Diciembre 	f	f	f	f	f	t	f	f	f	13	2	29	5	502	50203	2026-10-09	2026-10-08	06:00:00	75	15	10	6db0ad93-53d7-4476-b5d5-ece755a160e5	1179	2026-10-09 16:25:58.306587	t	f	f	f	f	f	f	f	t	f	f	f	f	f	f	sistema	\N	\N
342618	\N	Rivera Del río 	f	f	f	f	f	t	f	f	f	7	2	29	2	206	20602	2026-10-09	2026-10-08	02:00:00	75	15	10	19125d02-a0aa-4db9-a073-57e11ffa3495	1194	2026-10-09 16:25:27.584165	t	f	f	f	f	f	f	f	t	f	f	f	f	f	f	sistema	\N	\N
342631	\N	Irpavi	f	f	f	f	f	t	f	f	f	13	2	29	2	201	20101	2026-10-09	2026-10-08	06:00:00	75	15	10	005ee803-b54a-472b-a3e4-62421c30055b	1183	2026-10-09 16:26:01.297354	t	f	f	f	f	f	f	f	t	f	f	f	f	f	f	sistema	\N	\N
342629	\N	Valle Sacta 	f	f	f	f	f	f	f	f	f	20	2	29	3	312	31205	2026-10-09	2026-10-08	06:00:00	75	15	10	effcd2b6-2011-4898-a612-73fbbacc8a58	1085	2026-10-09 16:25:59.0991	t	f	f	f	f	f	f	f	f	t	f	f	f	f	f	sistema	\N	\N
342632	\N	Tunapa	f	f	f	f	f	t	f	f	f	2	2	4	4	409	40901	2026-10-09	2026-10-08	06:00:00	75	15	10	43ebc543-1023-4211-8dbe-fd7adddfa269	1177	2026-10-09 16:26:16.299587	t	f	f	f	f	f	f	f	t	f	f	f	f	f	f	sistema	\N	\N
342633	\N	Tahua	f	f	f	f	f	f	f	f	f	2	2	18	5	514	51402	2026-10-09	2026-10-08	08:00:00	75	15	10	4f06780b-d179-43a5-a3a8-8c4f4bfcb6e8	1178	2026-10-09 16:26:17.72393	t	f	f	f	f	f	f	f	f	t	f	f	f	f	f	sistema	\N	\N
342627	\N	Viacha 	f	f	f	f	f	t	f	f	f	13	2	42	2	213	\N	2026-10-09	2026-10-08	07:00:00	75	15	10	f64bd124-2a63-43aa-83e2-1ae8fb2ed1c3	1190	2026-10-09 16:25:58.33246	t	f	f	f	f	f	f	f	t	f	f	f	f	f	f	sistema	\N	\N
342635	\N	Challapata	f	f	f	f	f	t	f	f	f	1	2	12	4	402	40201	2026-10-09	2026-10-09	08:00:00	75	15	10	625258db-df79-4a50-8988-99e5894d309f	1196	2026-10-09 16:27:18.261627	t	f	f	f	f	f	f	f	t	f	f	f	f	f	f	sistema	\N	\N
342634	\N	6 De Agosto	t	f	f	f	f	f	f	t	f	13	2	5	2	201	20105	2026-10-09	2026-10-09	00:00:00	150	30	20	cd7a29c8-5fae-425c-8d07-20a36ba749ed	1198	2026-10-09 16:26:31.47552	t	f	t	f	f	f	f	f	f	f	f	f	t	f	f	sistema	\N	\N
342636	\N	ciudad satelite	f	f	f	f	f	t	f	f	f	13	2	12	5	501	50101	2026-10-09	2026-10-08	07:00:00	75	15	10	fe4e920e-022c-44cc-98a5-ab9947badc28	1195	2026-10-09 16:27:25.540373	t	f	f	f	f	f	f	f	t	f	f	f	f	f	f	sistema	\N	\N
\.


--
-- Data for Name: edan_localidades_danos_agricultura; Type: TABLE DATA; Schema: edan; Owner: sinagersat
--

COPY edan.edan_localidades_danos_agricultura (id_dano_agricultura, id_edan_localidad, tipo_cultivo, id_cultivo, hectareas_afectadas, hectareas_perdidas, necesidades_inmediatas, observaciones, fotografia, coordenada_lat, coordenada_lon, id_seccion, fecha_modificacion) FROM stdin;
91	291	Avena	2	5	3			/uploads/reports/070101/070101_43_878240038c13.jpg	-16.50907640	-68.12419730	da_1787823876_9f6dd69f	2026-09-02 10:43:36.477171-04
92	291	Banano	13	2	0	Semilla		/uploads/reports/070101/070101_43_87824004d83d.jpg	-16.50859740	-68.12526140	da_1787823918_69d39b39	2026-09-02 10:43:36.477171-04
95	300	Banano	13	25	30	semillas y impuestos de riegos		\N	0.00000000	0.00000000	da_1787846771_bc9abe55	2026-09-02 10:43:36.477171-04
96	307	Maiz en grano	6	100	20	Tanques de agua\nGeotanques	Pérdidas de cultivos en 80%	\N	0.00000000	0.00000000	da_1787846929_44d7f4e1	2026-09-02 10:43:36.477171-04
97	310	Lechuga	45	50	50			/uploads/reports/070104/070104_104_878475130ca3.jpg	-17.81278830	-63.17848510	da_1787847316_9c4109e8	2026-09-02 10:43:36.477171-04
129	325643	Avena	2	8	3	Semilla certificada y riego	Láminas de granizo en hojas	\N	\N	\N	da_1787671205_1a2b3c4d	2026-09-08 19:02:30.030633-04
130	325643	Maiz en grano	6	12	5	Semilla certificada	Tallos quebrados	\N	\N	\N	da_1787671206_1a2b3c4d	2026-09-08 19:02:30.030633-04
131	325643	Banano	13	3	1		Plantas decapitadas	\N	\N	\N	da_1787671207_1a2b3c4d	2026-09-08 19:02:30.030633-04
132	325644	Lechuga	45	2	2	Semilla de hortalizas	Pérdida total del surco	\N	\N	\N	da_1787672400_5e6f7a8b	2026-09-08 19:02:31.567826-04
133	325644	Frutilla	17	1	0		Flores caídas por granizo	\N	\N	\N	da_1787672401_5e6f7a8b	2026-09-08 19:02:31.567826-04
134	325644	Maiz en grano	6	4	2			\N	\N	\N	da_1787672402_5e6f7a8b	2026-09-08 19:02:31.567826-04
135	325646	Camote	63	2	1			\N	0.00000000	0.00000000	1k2gjrhkf-6371479ad6652	2026-09-15 10:27:02.675-04
136	325668	Algodón	56	2	3	Semillas	Ninguna	/uploads/reports/general/upload_8960288402b0.jpg	-16.50241790	-68.12100780	1k2ma9o87-d0601a819c58d	2026-09-16 19:54:44.506353-04
137	325669	Vainitas	52	1	0	semillas		/uploads/reports/general/upload_89749486b7fb.jpg	-16.53731330	-68.07897950	1k2qm3oai-36c4b05895d8f	2026-09-18 12:38:06.938142-04
5480	342556	Papa	66	5	2	campo de necesidades inmediatas		/uploads/reports/general/upload_91225847306e.jpg	-16.50505810	-68.13303700	1k46m2mbe-af228342c32fa	2026-10-05 14:44:11.0882-04
5481	342556	Alfalfa	70	3	1	fertilizantes para fortalecer el cultivo	cultivos sin medidas para heladas 	/uploads/reports/general/upload_9122584804b3.jpg	-16.50475220	-68.13296500	1k46m2mbe-5785fec257c3e	2026-10-05 14:44:11.0882-04
5482	342556	Cebolla	40	2	1	semillas	sembrado muy superficial 	/uploads/reports/general/upload_912258483329.jpg	-16.50503130	-68.13301880	1k46m2mbe-c030aa984a4c5	2026-10-05 14:44:11.0882-04
5483	342557	Haba	44	2	1	semillas 	cultivos sin riego 	/uploads/reports/general/upload_91227160020f.jpg	-16.50473170	-68.13300490	1k46nap0q-a273f3d3183a2	2026-10-05 15:06:00.979914-04
5485	342559	Ajo	37	8	2	semilla		\N	0.00000000	0.00000000	1k4e3mq1g-e6e491b99b878	2026-10-08 11:56:58.910322-04
5486	342559	Arveja	38	15	5	semilla		\N	0.00000000	0.00000000	1k4e3mq1g-ec39c06be93ae	2026-10-08 11:56:58.910322-04
5487	342564	Cacao	10	5	5	semillas 		/uploads/reports/general/upload_914927153182.jpg	-16.53823170	-68.08468120	1k4ekiq91-ebe133d2ec0ac	2026-10-08 16:51:55.947626-04
5488	342566	Papa	66	8	0			/uploads/reports/general/upload_9149271669c2.jpg	-16.53826410	-68.08472210	1k4ekisv7-b1c75d55d1b29	2026-10-08 16:51:56.325521-04
5489	342567	Haba	44	8	3	semilla, fertilizantes	sin regadio	/uploads/reports/general/upload_914927175b8d.jpg	-16.53822550	-68.08471710	1k4ekipvm-9a8653a06d9ea	2026-10-08 16:51:58.271707-04
5490	342569		\N	0	0			/uploads/reports/general/upload_9149272751f7.jpg	-16.53821810	-68.08471540	1k4ekj71l-32d087d7d7953	2026-10-08 16:52:08.548096-04
5491	342572	Quínua	7	2	1	semilla		\N	0.00000000	0.00000000	1k4ekkihd-8ea4941e289b2	2026-10-08 16:52:51.068-04
5492	342573	Haba	44	5	2	Semillas, viveres		\N	0.00000000	0.00000000	1k4ekm2af-985f0b9296433	2026-10-08 16:53:43.170585-04
5493	342575	Lechuga	45	1	1	semillas 	lechuga 	\N	0.00000000	0.00000000	1k4ekplr3-ea46e73694adc	2026-10-08 16:55:40.641328-04
5494	342577	Alfalfa	70	80	68	semilla	sin regadio	/uploads/reports/general/upload_91493154396e.jpg	-16.53825320	-68.08471650	1k4el068t-85eb37d2591ba	2026-10-08 16:59:16.648307-04
5495	342578	Papa	66	45	35	alimentos secos yfrescos		\N	0.00000000	0.00000000	1k4el1ial-0836512d60342	2026-10-08 16:59:56.912-04
5496	342578	Quínua	7	50	38	semillas		\N	0.00000000	0.00000000	1k4el1ial-87e3ff24c995c	2026-10-08 16:59:56.912-04
5497	342591	Arveja	38	8	5	semillas 		/uploads/reports/general/upload_91560310e0c3.jpg	-16.53822790	-68.08471560	1k4gl1ip1-1b949db1e51ea	2026-10-09 11:38:30.355323-04
5498	342597	Trigo	9	5	4	semillas	cultivo sin regadio	\N	0.00000000	0.00000000	1k4gl1q8t-35d957f535aad	2026-10-09 11:38:38.181382-04
5499	342600	Papa	66	5	2	Fertilizantes		/uploads/reports/general/upload_91560444eaff.jpg	-16.53822440	-68.08469890	1k4gl5oml-c65c792ca555d	2026-10-09 11:40:46.000606-04
5500	342604	Papa	66	15	5			\N	0.00000000	0.00000000	1k4gl797l-9b2cd98f5d0d6	2026-10-09 11:41:34.762093-04
5501	342605	Quínua	7	15	5			\N	0.00000000	0.00000000	1k4gl7nte-163e50cf96617	2026-10-09 11:41:48.904313-04
5502	342607	Maíz choclo	47	5	4			\N	0.00000000	0.00000000	1k4glbs0q-1a4ee62401f57	2026-10-09 11:44:03.394-04
5503	342611	Maíz choclo	47	8	3	fertilizante 	sin riego	\N	0.00000000	0.00000000	1k4gleug4-c7965c8cccee8	2026-10-09 11:45:44.116977-04
5504	342614	Alfalfa	70	5	0			/uploads/reports/general/upload_915624206ae6.jpg	-16.53849170	-68.08461830	1k4gn22sk-7af6b88fd2239	2026-10-09 12:13:43.498625-04
5505	342615	Cebada en grano	4	10	2	Semilla fertelizante		/uploads/reports/general/upload_915643949d67.jpg	-16.53807570	-68.08530920	1k4goub7f-035ee149502fb	2026-10-09 12:46:36.479688-04
5506	342616	Chirimoya	15	8	3	semillas, fertilizantes 	plantas de chirimoya sin riego	\N	0.00000000	0.00000000	1k4h5cuov-ded23ae971a60	2026-10-09 16:24:16.81494-04
5507	342622	Cebolla	40	50	48	semillas y fertizantes		/uploads/reports/general/upload_91577553f744.jpg	-16.53812330	-68.08482040	1k4h5ftnm-905c55245d761	2026-10-09 16:25:54.366724-04
5508	342625	Arroz con cáscara	1	8	3	semillas y fertilizantes	cultivo 	/uploads/reports/general/upload_9157755762d4.jpg	-16.53828230	-68.08470610	1k4h5g070-7ae8039aa73f8	2026-10-09 16:25:57.321404-04
5509	342629	Banano	13	8	3	fertilizantes		/uploads/reports/general/upload_91577558b9c3.jpg	-16.53822720	-68.08471950	1k4h5fued-250575d3ba9f7	2026-10-09 16:25:58.961105-04
5510	342629		\N	0	0			\N	0.00000000	0.00000000	1k4h5fued-e0ab05f12ff78	2026-10-09 16:25:58.961105-04
5511	342633	Quínua	7	12	8	Semillas, fertilizantes	Cultivo de quinua sin regadio	\N	0.00000000	0.00000000	1k4h5gmsk-133e7702fe826	2026-10-09 16:26:18.702-04
5512	342638	Papa	66	75	0			\N	0.00000000	0.00000000	1k4h5u91g-5c17cf8e40f76	2026-10-09 16:33:45.53901-04
5513	342638	Aji	36	75	20	semillas \nalimentos secos		\N	0.00000000	0.00000000	1k4h5u91g-2f0017a4c3a2a	2026-10-09 16:33:45.53901-04
\.


--
-- Data for Name: edan_localidades_danos_infra_publica; Type: TABLE DATA; Schema: edan; Owner: sinagersat
--

COPY edan.edan_localidades_danos_infra_publica (id_dano_infra, id_edan_localidad, comunidad, tipo_estructura, dano_parcial, dano_total, observaciones, fotografia, coordenada_lat, coordenada_lon, id_seccion, fecha_modificacion) FROM stdin;
26	296	Barrio Aereonautico	Jardines	t	f		/uploads/reports/070101/070101_43_87841005ade2.jpg	-17.80449500	-63.17695600	di_1787840942_e2ffc032	2026-09-02 10:43:36.859811-04
41	325645	Zona Los Pinos	Junta Vecinal	t	f	Cubierta y puertas dañadas, usada como refugio	\N	\N	\N	ip_1787673604_9c0d1e2f	2026-09-08 19:02:32.154939-04
4798	342572	2	Poli-deportivo	f	f		\N	0.00000000	0.00000000	1k4ekkih1-35d6b08eaa658	2026-10-08 16:52:51.068-04
4799	342613	Cotosi		f	f		\N	0.00000000	0.00000000	1k4glv83e-525b05b173eb3	2026-10-09 11:54:39.184723-04
4800	342613	Cotosi		f	f		\N	0.00000000	0.00000000	1k4glv83e-d59c954658b58	2026-10-09 11:54:39.184723-04
\.


--
-- Data for Name: edan_localidades_danos_pecuario; Type: TABLE DATA; Schema: edan; Owner: sinagersat
--

COPY edan.edan_localidades_danos_pecuario (id_dano_pecuario, id_edan_localidad, especie, id_especie, raza, animales_afectados, animales_muertos, necesidades_inmediatas, fotografia, coordenada_lat, coordenada_lon, id_seccion, fecha_modificacion) FROM stdin;
94	325644	GALLINAS	56	Criolla	15	6	Alimento balanceado	\N	\N	\N	dp_1787672403_5e6f7a8b	2026-09-08 19:02:31.567826-04
95	325644	CONEJOS	52	Nueva Zelanda	8	2		\N	\N	\N	dp_1787672404_5e6f7a8b	2026-09-08 19:02:31.567826-04
96	325646	Surubí	64	comun	30	15	reparación de las fisuras	\N	0.00000000	0.00000000	1k2gjrhku-8549c810b5ef7	2026-09-15 10:27:02.675-04
1325	342556	Bovinos	44	Holstein	12	2	forraje	/uploads/reports/general/upload_91225849886a.jpg	-16.50477890	-68.13292690	1k46m2mcb-ebec4d73c6ce6	2026-10-05 14:44:11.0882-04
1326	342556	Alpacas	42	Huacaya	13	1	alimento 	/uploads/reports/general/upload_912258505749.jpg	-16.50483470	-68.13289680	1k46m2mcb-1068b113975ec	2026-10-05 14:44:11.0882-04
1327	342557	Ovinos	41	Dorper	10	2	medicamentos	/uploads/reports/general/upload_91227160755f.jpg	-16.50485100	-68.13298050	1k46nap18-0bb1831d1b9c8	2026-10-05 15:06:00.979914-04
1346	342615	Llamas	43	kara	50	10	Minerales	/uploads/reports/general/upload_915643957cfe.jpg	-16.53792750	-68.08494310	1k4goub7r-8d95b59b3918c	2026-10-09 12:46:36.479688-04
1329	342559	Surubí	64	pes	1222222	5888888	comida	\N	0.00000000	0.00000000	1k4e3mq1k-36c088b0bda4e	2026-10-08 11:56:58.910322-04
1330	342560	Alpacas	42		40	25	forraje	/uploads/reports/general/upload_914926112d2a.jpg	-16.53821310	-68.08471130	1k4ekfkj4-ac488a33aafc1	2026-10-08 16:50:11.635746-04
1331	342572	Llamas	43	intermedias	20	5	forraje	\N	0.00000000	0.00000000	1k4ekkihg-2afefdf50fc04	2026-10-08 16:52:51.068-04
1332	342575	Caprinos	45	hosltein	20	2	sal forraje	\N	0.00000000	0.00000000	1k4ekplrt-c4d78d18ac707	2026-10-08 16:55:40.641328-04
1333	342576	Llamas	43	cara negra	50	5	alimentos de ganado 	/uploads/reports/general/upload_914930582e39.jpg	-16.53822550	-68.08471710	1k4ekt7ra-9cf1f07e214ae	2026-10-08 16:57:40.743581-04
1334	342576	Bovinos	44	blanco 	40	1	alimentos de ganado 	/uploads/reports/general/upload_91493059f7d8.jpg	-16.53822370	-68.08471330	1k4ekt7ra-e916f946e8afe	2026-10-08 16:57:40.743581-04
1335	342577	Ovinos	41	hamshier 	500	69	agua y forraje	/uploads/reports/general/upload_9149315579ed.jpg	-16.53822040	-68.08472540	1k4el0690-cc79f4cee24e1	2026-10-08 16:59:16.648307-04
1336	342578	Llamas	43	khara	300	50	concentrado, sal, forraje	\N	0.00000000	0.00000000	1k4el1ib5-2245800169549	2026-10-08 16:59:56.912-04
1337	342597	Gallinas	56	criollas	50	48	concentrado	\N	0.00000000	0.00000000	1k4gl1q99-bf63b8f65dd85	2026-10-09 11:38:38.181382-04
1338	342600	Bovinos	44	10	5	0	forraje 	/uploads/reports/general/upload_915604455f33.jpg	-16.53825000	-68.08472430	1k4gl5on7-c32c63588678a	2026-10-09 11:40:46.000606-04
1339	342604	Bovinos	44	criollo	40	7	Vitaminas y forraje 	\N	0.00000000	0.00000000	1k4gl797q-901b2e82587da	2026-10-09 11:41:34.762093-04
1340	342605	Llamas	43	qara	7	0		\N	0.00000000	0.00000000	1k4gl7ntm-99ab4f354605a	2026-10-09 11:41:48.904313-04
1341	342607	Bovinos	44	Holsten	20	0		/uploads/reports/general/upload_91560577f4f5.jpg	-16.53822310	-68.08471340	1k4glbs15-753321571db85	2026-10-09 11:44:03.394-04
1342	342607		\N		0	0		/uploads/reports/general/upload_91560578abf2.jpg	-16.53822300	-68.08471340	1k4glbs15-c81c61569c000	2026-10-09 11:44:03.394-04
1343	342611	Bovinos	44	pardo	2	1	forraje	\N	0.00000000	0.00000000	1k4gleuga-e850fb49aab57	2026-10-09 11:45:44.116977-04
1344	342611	Alpacas	42	suri	40	5	sales minerales 	\N	0.00000000	0.00000000	1k4gleuga-bc28fe7263566	2026-10-09 11:45:44.116977-04
1345	342614	Llamas	43	kara	40	5	forraje	/uploads/reports/general/upload_91562421d17e.jpg	-16.53824670	-68.08456330	1k4gn22t4-5d77d8aff1637	2026-10-09 12:13:43.498625-04
1347	342617	Llamas	43	Qara	150	120	concentrado forraje 	\N	0.00000000	0.00000000	1k4h5d9vj-3530cb3a401f6	2026-10-09 16:24:27.345-04
1348	342638	Bovinos	44	buey	10	5	forraje	\N	0.00000000	0.00000000	1k4h5u91q-c26c9c5cdf5bb	2026-10-09 16:33:45.53901-04
\.


--
-- Data for Name: edan_localidades_danos_viales; Type: TABLE DATA; Schema: edan; Owner: sinagersat
--

COPY edan.edan_localidades_danos_viales (id_dano_vial, id_edan_localidad, tramo, dano_parcial, dano_total, km_danio, necesidades_inmediatas, observaciones, via, puente, fotografia, coordenada_lat, coordenada_lon, id_seccion, fecha_modificacion) FROM stdin;
79	294	Carretera principal	t	f	0.00			t	f	/uploads/reports/070101/070101_46_87840485ae85.jpg	-17.81276080	-63.17854290	dv_1787840143_ca7f7ff7	2026-09-02 10:43:36.919589-04
81	300	puente chuchio	t	f	2.00	reparación de barandas		t	f	\N	0.00000000	0.00000000	dv_1787846623_583fe16b	2026-09-02 10:43:36.919589-04
114	325645	Camino Los Pinos km 5	t	f	1.50	Maquinaria para reposición de capa de rodadura	Socavones por acumulación de granizo derretido	t	f	\N	\N	\N	vi_1787673603_9c0d1e2f	2026-09-08 19:02:32.154939-04
52	230	Calle 4	t	f	2.00	Maquinaria		t	f	/uploads/reports/020101/020101_29_87712377276f.jpg	-16.53230120	-68.09238570	dv_1787712321_f979e11d	2026-09-02 10:43:36.919589-04
4928	342573	cairoma	f	f	0.00			t	f	/uploads/reports/general/upload_914928228ea1.jpg	-16.53822510	-68.08471800	1k4ekm29s-324dbb929e0a5	2026-10-08 16:53:43.170585-04
4929	342613		t	f	3.00	tractor 		f	t	/uploads/reports/general/upload_91561278334f.jpg	-16.53824020	-68.08475750	1k4glv837-279cdab2697cb	2026-10-09 11:54:39.184723-04
\.


--
-- Data for Name: edan_localidades_danos_vivienda; Type: TABLE DATA; Schema: edan; Owner: sinagersat
--

COPY edan.edan_localidades_danos_vivienda (id_dano_vivienda, id_edan_localidad, comunidad, dano_parcial, dano_total, necesidades_inmediatas, observaciones, fotografia, coordenada_lat, coordenada_lon, id_seccion, fecha_modificacion) FROM stdin;
53	311	Distrito 11	5	0	- Atención medica\n- Instalación de campamento	Personal médico 	/uploads/reports/070101/070101_85_87852100af2c.jpg	-17.81272050	-63.17850770	vv_1787847518_fa49a3aa	2026-09-02 10:43:36.939919-04
22	229	Barrio Achumani	4	0	Calaminas	Por la  granizada se cayeron los techos de 4 casas	/uploads/reports/020101/020101_29_877120243808.jpg	-16.53229530	-68.09235540	vv_1787711962_dbc939e2	2026-09-02 10:43:36.939919-04
35	268	Barrio Girasoles	0	10			/uploads/reports/070101/070101_36_87805690dd6c.jpg	-16.53228380	-68.09237420	vv_1787805574_827e4d09	2026-09-02 10:43:36.939919-04
38	294	Distrito Montero Hoyos	1	0			/uploads/reports/070101/070101_46_87840486084e.jpg	-17.81266490	-63.17857290	vv_1787840402_a98c6402	2026-09-02 10:43:36.939919-04
42	297	Central agraria	5	0	techo		\N	-17.81263900	-63.17856040	vv_1787846717_7750b753	2026-09-02 10:43:36.939919-04
43	300	Distrito Lomas De Arenas	1	0			/uploads/reports/070101/070101_76_87847047a9b5.jpg	-17.81268580	-63.17845030	vv_1787846686_6d0f3681	2026-09-02 10:43:36.939919-04
45	306	Localidad Lomas	1	0	1	ninguno	/uploads/reports/070102/070102_63_87847166cdf0.jpg	-17.81268510	-63.17844610	vv_1787846899_156382b1	2026-09-02 10:43:36.939919-04
46	306	Localidad Lomas	1	0	1	ninguna 	/uploads/reports/070102/070102_63_878471675b1e.jpg	-17.81280220	-63.17849410	vv_1787846958_f05b13ab	2026-09-02 10:43:36.939919-04
50	309	Distrito Montero Hoyos	0	0			\N	0.00000000	0.00000000	vv_1787847031_f0aadfd5	2026-09-02 10:43:36.939919-04
49	309	Distrito Montero Hoyos	20	0			/uploads/reports/070105/070105_68_878474509c8e.jpg	-17.81271570	-63.17844040	vv_1787846981_dc139576	2026-09-02 10:43:36.939919-04
52	311	Distrito 11	10	0	- Restablecer los servicios básicos.\n- Establecer campamentos temporales.\n- Atención médica inmediata 	- Atención médica 	/uploads/reports/070101/070101_85_878520994914.jpg	-17.81254580	-63.17868440	vv_1787847129_66481f86	2026-09-02 10:43:36.939919-04
69	325644	Barrio Nueva Jerusalén	12	2	Calamina y maderamen	Techos perforados por piedras de granizo	\N	\N	\N	dv_1787672405_5e6f7a8b	2026-09-08 19:02:31.567826-04
70	325645	Zona Los Pinos	20	5	Calamina, maderamen y kits de refugio		\N	\N	\N	dv_1787673607_9c0d1e2f	2026-09-08 19:02:32.154939-04
1618	342555	TICOHAYA	3	2	campo de necesidades inmediatas		/uploads/reports/general/upload_91222981e6f1.jpg	-16.50475960	-68.13297290	1k46jb8mm-8b9bb0b2854e4	2026-10-05 13:56:21.716-04
1619	342559	Angel Caido	4	5	calaminas		\N	0.00000000	0.00000000	1k4e3mq1a-a0f7d88f51d9c	2026-10-08 11:56:58.910322-04
1620	342562	Sora Sora	3	2	calaminas		/uploads/reports/general/upload_91492710eb05.jpg	-16.53824580	-68.08471110	1k4ekil9a-39b681a44598a	2026-10-08 16:51:51.375246-04
1621	342563	Tarija	3	5	reposición de techos		/uploads/reports/general/upload_914927130ed6.jpg	-16.53814300	-68.08502970	1k4ekdbn1-aa143b5c1f0af	2026-10-08 16:51:54.096921-04
1622	342565	Lequepata	3	2	calamina		/uploads/reports/general/upload_914927150e79.jpg	-16.53821980	-68.08470750	1k4ekiodd-37fcb60b7b07c	2026-10-08 16:51:56.012515-04
1623	342568	Tica Tica	20	15	atención 		\N	0.00000000	0.00000000	1k4ekj58r-982c5c1967c82	2026-10-08 16:52:05.459529-04
1624	342570	Chuquichambi	25	5			/uploads/reports/general/upload_91492741adef.jpg	-16.53822290	-68.08470940	1k4ekjmcn-42c60dcf5c879	2026-10-08 16:52:21.933-04
1625	342571	Huayllamarca	3	7	Calaminas		/uploads/reports/general/upload_91492745f861.jpg	-16.53822520	-68.08471630	1k4ekjp2r-36833b0569a4a	2026-10-08 16:52:25.644963-04
1626	342572	2	2	1	calaminas		\N	0.00000000	0.00000000	1k4ekkih8-70546e66178c3	2026-10-08 16:52:51.068-04
1627	342574	distrito 5	2	3	calaminas		/uploads/reports/general/upload_91492926ddc4.jpg	-16.53821550	-68.08471820	1k4ekp97k-6b519459ddb70	2026-10-08 16:55:27.227386-04
1628	342575	Luchuma 	2	5	calaminas 		/uploads/reports/general/upload_91492940a5e0.jpg	-16.53823680	-68.08470880	1k4ekplqi-1cf46a2665993	2026-10-08 16:55:40.641328-04
1629	342581	Queñi	5	1	calaminas		\N	0.00000000	0.00000000	1k4gl0j8s-f79dca75851b1	2026-10-09 11:37:53.854939-04
1630	342583	Iguembe	5	1	calaminas		\N	0.00000000	0.00000000	1k4gl1b6c-0c86192ff56d1	2026-10-09 11:38:18.049-04
1631	342584	Fatima	5	1	calamina		/uploads/reports/general/upload_915603018434.jpg	-16.53821720	-68.08472480	1k4gl1elo-ce84196d5c6c5	2026-10-09 11:38:22.134822-04
1632	342585	Aguirre	5	1	calaminas		/uploads/reports/general/upload_9156030226c1.jpg	-16.53820510	-68.08470720	1k4gl1aoj-af2e60f9c3344	2026-10-09 11:38:23.388828-04
1633	342586	Ichoca	5	1	calamina		\N	0.00000000	0.00000000	1k4gl1ggs-66b916de52c77	2026-10-09 11:38:24.312046-04
1634	342587	Totora 	5	1	necesitamos calaminas 		/uploads/reports/general/upload_91560305e163.jpg	-16.53822550	-68.08471710	1k4gl1flu-5ad9db36c3f66	2026-10-09 11:38:25.625039-04
1635	342588	Tiahuanacu	5	1	Viveres Calaminas		/uploads/reports/general/upload_91560307b897.jpg	-16.53822640	-68.08471870	1k4gl1i0n-083381844e450	2026-10-09 11:38:27.248429-04
1636	342589	Sacabamba	10	12	alimentos de primera necesidad		/uploads/reports/general/upload_915603071601.jpg	-16.53823250	-68.08471560	1k4gl1kts-0fbef0f72263a	2026-10-09 11:38:28.473-04
1637	342590	Yaco	5	1	necesitamos calamina		/uploads/reports/general/upload_915603091c0b.jpg	-16.53822850	-68.08471210	1k4gl1hu8-00e84a881571a	2026-10-09 11:38:30.09526-04
1638	342592	Ñuñumayani 	10	10	frazadas		/uploads/reports/general/upload_91560309523f.jpg	-16.53826170	-68.08493500	1k4gl1hu8-d1965df82ec0a	2026-10-09 11:38:30.381392-04
1639	342593	Tuisuri	5	1	Calaminas		/uploads/reports/general/upload_91560312ab42.jpg	-16.53822710	-68.08471690	1k4gl1mrs-027c12c70a11f	2026-10-09 11:38:34.176206-04
1640	342593	Tuisuri	0	0			/uploads/reports/general/upload_91560313c972.jpg	-16.53822920	-68.08471650	1k4gl1mrt-e392441e989b2	2026-10-09 11:38:34.176206-04
1641	342594	Irpavi	5	1	calaminas		/uploads/reports/general/upload_91560313cdec.jpg	-16.53804670	-68.08472000	1k4gl1og1-bd46cb5f8e4b6	2026-10-09 11:38:34.376123-04
1642	342595	Centro Poblado Quime	5	1	Calaminas 		/uploads/reports/general/upload_915603145831.jpg	-16.53822370	-68.08471730	1k4gl1mir-d3e20334ad5f7	2026-10-09 11:38:34.971983-04
1643	342596	Senda 2	2	5			/uploads/reports/general/upload_91560315bb55.jpg	-16.53824780	-68.08471580	1k4gl1r7f-d5e90b3b44edc	2026-10-09 11:38:36.353006-04
1644	342598	San Pedro	5	1	ladrillos		\N	0.00000000	0.00000000	1k4gl0k1u-0481216dd646e	2026-10-09 11:38:41.52718-04
1645	342601	La Rivera	15	5			/uploads/reports/general/upload_915604578468.jpg	-16.53824580	-68.08472840	1k4gl61tm-c288414621ff7	2026-10-09 11:40:57.656376-04
1646	342602	Husñaya	5	3			/uploads/reports/general/upload_91560481f348.jpg	-16.53820440	-68.08472370	1k4gl6srq-c365d5c922e4e	2026-10-09 11:41:22.229726-04
1647	342603	Marquirivi 	5	1	calamina		/uploads/reports/general/upload_915604840fc1.jpg	-16.53824200	-68.08471500	1k4gl6vgv-a35ba77bd109e	2026-10-09 11:41:24.966088-04
1648	342606	21 De Abril	5	3			/uploads/reports/general/upload_915605184ae6.jpg	-16.53839930	-68.08520650	1k4gl80mt-a4c170a90f99b	2026-10-09 11:42:00.180397-04
1649	342606	21 De Abril	5	3			\N	0.00000000	0.00000000	1k4gl80mt-88d70565ac6b7	2026-10-09 11:42:00.180397-04
1650	342606	21 De Abril	5	3			/uploads/reports/general/upload_915605191ba0.jpg	-16.53819890	-68.08477280	1k4gl80mt-220b6d2b446e9	2026-10-09 11:42:00.180397-04
1651	342607	Sacabamba	5	1			/uploads/reports/general/upload_91560576a545.jpg	-16.53822560	-68.08472580	1k4glbs0i-2ca08a8eb40c4	2026-10-09 11:44:03.394-04
1652	342609	Santa Rosa 	5	10	vitoallas		\N	0.00000000	0.00000000	1k4gl0hdk-a0910da6cf835	2026-10-09 11:44:05.727-04
1653	342610	Vitichi	1	1			/uploads/reports/general/upload_915607120483.jpg	-16.53823160	-68.08471040	1k4gldug1-063bf67ccfac9	2026-10-09 11:45:13.32751-04
1654	342618	Rivera Del río 	5	1	Carpas		/uploads/reports/general/upload_915775271553.jpg	-16.53823500	-68.08472450	1k4h5f4b5-32a39c32c8744	2026-10-09 16:25:27.499766-04
1655	342619	Pioneros	5	2	carpas		/uploads/reports/general/upload_915775517f44.jpg	-16.53829370	-68.08491650	1k4h5fq36-22353ebcfba79	2026-10-09 16:25:51.45962-04
1656	342620	Irpavi	5	1	carpas		/uploads/reports/general/upload_9157755271cc.jpg	-16.53817670	-68.08472980	1k4h5fqrn-5d06dcceb7c82	2026-10-09 16:25:53.320486-04
1657	342621	Cajiata 	5	1	carpas		/uploads/reports/general/upload_91577553eb44.jpg	-16.53822490	-68.08472490	1k4h5ft8o-bcb9e2fd6d0b0	2026-10-09 16:25:54.090338-04
1658	342623	Raqaypampa 	5	1	carpas		/uploads/reports/general/upload_9157755319cc.jpg	-16.53822970	-68.08471820	1k4h5fste-4ad2a1f9b990c	2026-10-09 16:25:54.50623-04
1659	342624	Loma Linda	5	1	carpas 		/uploads/reports/general/upload_91577556f5c5.jpg	-16.53822200	-68.08471210	1k4h5g02s-9143d98d9d316	2026-10-09 16:25:57.172001-04
1660	342626	Villa Carmen	10	15	carpas		/uploads/reports/general/upload_91577557b0de.jpg	-16.53834980	-68.08466620	1k4h5g118-9151ee00ac8b3	2026-10-09 16:25:57.945201-04
1662	342628	Villa 22 De Diciembre 	5	1	carpas		/uploads/reports/general/upload_91577557faab.jpg	-16.53823180	-68.08470470	1k4h5g0p9-0f9e36a1f4f33	2026-10-09 16:25:58.199027-04
1661	342627	Viacha 	5	1	carpas 		/uploads/reports/general/upload_91577557c49c.jpg	-16.53822600	-68.08470230	1k4h5fudr-562772e0b3d26	2026-10-09 16:25:58.198941-04
1663	342630	Uyuni	10	11			/uploads/reports/general/upload_91577558c7d0.jpg	-16.53822530	-68.08471690	1k4h5fuh9-a835de76849a5	2026-10-09 16:25:59.404533-04
1664	342631	Irpavi	5	1	Carpas		/uploads/reports/general/upload_9157756150d1.jpg	-16.53822720	-68.08471440	1k4h5g56a-12a5fcda698e7	2026-10-09 16:26:01.207095-04
1665	342632	Tunapa	5	1	Tuberias		/uploads/reports/general/upload_915775751d0b.jpg	-16.53823000	-68.08469980	1k4h5gdui-1e528176ca9ce	2026-10-09 16:26:16.210026-04
1666	342635	Challapata	5	2	Carpas 		/uploads/reports/general/upload_915776378beb.jpg	-16.53825280	-68.08470830	1k4h5iehv-72cca575e970b	2026-10-09 16:27:18.166136-04
1667	342636	ciudad satelite	4	1	carpas		/uploads/reports/general/upload_91577644d345.jpg	-16.53821810	-68.08472460	1k4h5im4d-cb57f8d6f4326	2026-10-09 16:27:25.460013-04
1668	342637	santa emilia	10	2	carpas		\N	0.00000000	0.00000000	1k4h5koic-1c4738bfa0856	2026-10-09 16:28:33.67892-04
1669	342638	Coipasi	5	1	carpas\nalimentó		/uploads/reports/general/upload_9157802429f9.jpg	-16.53822580	-68.08471960	1k4h5u911-da04b2d6c086c	2026-10-09 16:33:45.53901-04
\.


--
-- Data for Name: edan_localidades_estado; Type: TABLE DATA; Schema: edan; Owner: sinagersat
--

COPY edan.edan_localidades_estado (id_edan_localidad_estado, nombre, descripcion, orden) FROM stdin;
1	Borrador	EDAN en proceso de construcción en el lugar. Espere a que el formulario sea completado y enviado al UGR.	1
2	Enviado UGR	EDAN completo. Revise la información registrada y verifique que los datos sean correctos antes de continuar.	4
3	Aprobado UGR	EDAN validado y aprobado por el UGR. La información es correcta y ahora formará parte del EDAN municipal para continuar con el proceso.	5
4	Rechazado UGR	EDAN rechazado por el UGR luego de validar la información. Revise las observaciones, realice las correcciones necesarias y vuelva a enviar el EDAN.	6
5	Aprobado Ajuste UGR	EDAN aprobado por el UGR con ajustes o correcciones. Verifique la información actualizada antes de continuar con el proceso municipal.	7
6	En revision UGR	EDAN abierto por el UGR para verificar y validar la información registrada.	3
\.


--
-- Data for Name: edan_localidades_impacto_poblacion; Type: TABLE DATA; Schema: edan; Owner: sinagersat
--

COPY edan.edan_localidades_impacto_poblacion (id_edan_localidad, fallecidos, heridos, desaparecidos, observaciones, id_impacto_poblacion, id_seccion, id_grupo_etario, fecha_modificacion) FROM stdin;
302	2	10	5		147	im_1787846381_03998d00	1	2026-09-02 10:43:36.965792-04
302	0	15	2		148	im_1787846381_5c3f68c3	2	2026-09-02 10:43:36.965792-04
302	1	50	5		149	im_1787846381_07d30d7d	3	2026-09-02 10:43:36.965792-04
302	1	10	3		150	im_1787846381_7fb4ea79	4	2026-09-02 10:43:36.965792-04
303	0	2	0		151	im_1787846901_a65c726a	1	2026-09-02 10:43:36.965792-04
305	2	30	0		156	im_1787846383_f09c1891	1	2026-09-02 10:43:36.965792-04
305	1	5	0		157	im_1787846383_4e0074a0	2	2026-09-02 10:43:36.965792-04
305	3	12	0		158	im_1787846383_8ee05b89	3	2026-09-02 10:43:36.965792-04
305	0	6	0		159	im_1787846383_34f50dc3	4	2026-09-02 10:43:36.965792-04
306	5	4	2	falta identificar comunarios desaparecidos 	160	im_1787846386_62f24ab5	1	2026-09-02 10:43:36.965792-04
306	2	1	1	ninguno	161	im_1787846386_455fbde7	3	2026-09-02 10:43:36.965792-04
306	1	1	0	ninguno	162	im_1787846386_81acbad1	4	2026-09-02 10:43:36.965792-04
307	0	0	1		167	im_1787846403_d25103a2	1	2026-09-02 10:43:36.965792-04
307	0	5	0	Eda	168	im_1787846403_205303c3	2	2026-09-02 10:43:36.965792-04
307	0	2	0		169	im_1787846403_3c604e68	3	2026-09-02 10:43:36.965792-04
298	1	15	20		170	im_1787846442_5e7e96ab	1	2026-09-02 10:43:36.965792-04
298	0	20	12		171	im_1787846442_9143de2c	2	2026-09-02 10:43:36.965792-04
298	1	10	1		172	im_1787846442_1243ecab	3	2026-09-02 10:43:36.965792-04
298	2	4	1		173	im_1787846442_afbd7eb0	4	2026-09-02 10:43:36.965792-04
309	1	2	5		174	im_1787846411_a155c677	1	2026-09-02 10:43:36.965792-04
325643	0	12	0	Cortes leves por láminas de calamina	267	im_1787671202_1a2b3c4d	3	2026-09-08 19:02:30.030633-04
325643	1	4	0	Adulto mayor fallecido por hipotermia	268	im_1787671203_1a2b3c4d	4	2026-09-08 19:02:30.030633-04
309	5	10	1		175	im_1787846411_5fd2321d	2	2026-09-02 10:43:36.965792-04
309	1	5	8		176	im_1787846411_2297991b	3	2026-09-02 10:43:36.965792-04
309	5	2	8		177	im_1787846411_a96d7555	4	2026-09-02 10:43:36.965792-04
310	5	20	0	....	178	im_1787847374_2dd6d585	1	2026-09-02 10:43:36.965792-04
325649	0	5	0		271	1k2jfjfua-3c2f89f7bc6df	4	2026-09-15 17:34:47.048613-04
311	0	1	0	Herido NIÑO 4 AÑOS	179	im_1787846735_6604b1f9	1	2026-09-02 10:43:36.965792-04
311	0	1	1	- Herido mujer 20 años.\n- Desaparecido hombre 45 años	180	im_1787846735_efd93730	3	2026-09-02 10:43:36.965792-04
325643	0	2	0	Viviendas precarias dañadas por granizo	265	im_1787671200_1a2b3c4d	1	2026-09-08 19:02:30.030633-04
325643	0	5	0		266	im_1787671201_1a2b3c4d	2	2026-09-08 19:02:30.030633-04
290	5	3	0		117	im_1787819978_abffa089	1	2026-09-02 10:43:36.965792-04
290	4	0	0		118	im_1787819978_9d3c804c	2	2026-09-02 10:43:36.965792-04
290	0	3	0		119	im_1787819978_62bf614f	4	2026-09-02 10:43:36.965792-04
291	5	3	0		124	im_1787823833_2823b917	1	2026-09-02 10:43:36.965792-04
291	4	6	0		125	im_1787823833_11796685	2	2026-09-02 10:43:36.965792-04
293	0	0	1		130	im_1787834006_41d19671	1	2026-09-02 10:43:36.965792-04
293	0	2	0		131	im_1787834006_5fe06458	3	2026-09-02 10:43:36.965792-04
294	0	0	1		132	im_1787840039_c81f2cbc	1	2026-09-02 10:43:36.965792-04
295	2	3	0		133	im_1787840471_7bf6b21e	1	2026-09-02 10:43:36.965792-04
296	6	2	0		134	im_1787840884_a3eadd5f	2	2026-09-02 10:43:36.965792-04
296	20	5	0		135	im_1787840884_d9d32d45	3	2026-09-02 10:43:36.965792-04
299	1	2	0	0	141	im_1787846341_305a8592	1	2026-09-02 10:43:36.965792-04
300	1	10	1		142	im_1787846357_ab8208a6	1	2026-09-02 10:43:36.965792-04
300	1	0	0		143	im_1787846357_85a41dfc	2	2026-09-02 10:43:36.965792-04
300	1	1	3		144	im_1787846357_96610bb5	3	2026-09-02 10:43:36.965792-04
300	1	2	1		145	im_1787846357_b8a5284f	4	2026-09-02 10:43:36.965792-04
301	0	15	0		146	im_1787846989_a96aed61	1	2026-09-02 10:43:36.965792-04
291	1	2	0		218	test_geo_1	3	2026-09-02 10:43:36.965792-04
291	0	5	0		219	test_geo_3	1	2026-09-02 10:43:36.965792-04
291	2	3	0		221	test_raw_1	4	2026-09-02 10:43:36.965792-04
325645	0	15	0	Cortes y contusiones por granizo	269	im_1787673600_9c0d1e2f	3	2026-09-08 19:02:32.154939-04
325645	2	10	0	Hospitalizados por exposición prolongada	270	im_1787673601_9c0d1e2f	4	2026-09-08 19:02:32.154939-04
342557	1	9	2	campo de observaciones 	717	1k46naou7-4c6670874baca	2	2026-10-05 15:06:00.979914-04
342557	1	4	2	campo de observaciones 	718	1k46naou7-4d34543a04943	3	2026-10-05 15:06:00.979914-04
342575	0	2	3		719	1k4ekplmt-73a3a7c713fa5	2	2026-10-08 16:55:40.641328-04
342575	0	5	2		720	1k4ekplmt-d1eaabf14e84c	3	2026-10-08 16:55:40.641328-04
342577	0	2	1		721	1k4el0686-f941b7c3fec70	3	2026-10-08 16:59:16.648307-04
342577	0	2	0		722	1k4el0686-29e618ee2be1d	4	2026-10-08 16:59:16.648307-04
342578	0	0	0		723	1k4el1i8m-cf7fc10a5a141	1	2026-10-08 16:59:56.912-04
342578	0	18	0	sin alimentos	724	1k4el1i8n-1171890227211	2	2026-10-08 16:59:56.912-04
342578	0	0	0	si alimentos	725	1k4el1i8n-e9ca88ae80bb9	3	2026-10-08 16:59:56.912-04
342608	6	18	0		726	1k4glf3tr-4fd1bc2045f28	1	2026-10-09 11:45:49.723-04
342608	6	18	2		727	1k4glf3tr-8bfb46534579c	2	2026-10-09 11:45:49.723-04
342609	6	18	2		728	1k4gl0hc2-69452fe8c337e	2	2026-10-09 11:44:05.727-04
342609	0	3	2		729	1k4gl0hc2-4b847c1680a84	3	2026-10-09 11:44:05.727-04
342609	6	18	2		730	1k4gl0hc2-e24d0b44b9b03	4	2026-10-09 11:44:05.727-04
342634	0	10	0	menores sin acompañantes	731	1k4h5h1bi-ac431775951e2	1	2026-10-09 16:26:31.211793-04
342634	0	2	2		732	1k4h5h1bi-371fb25c2f4ec	2	2026-10-09 16:26:31.211793-04
342634	0	0	0		733	1k4h5h1bi-2cd773dbf5078	3	2026-10-09 16:26:31.211793-04
\.


--
-- Data for Name: edan_localidades_infra_productiva; Type: TABLE DATA; Schema: edan; Owner: sinagersat
--

COPY edan.edan_localidades_infra_productiva (id_infra_productiva, id_edan_localidad, tipo, dano_parcial, dano_total, fotografia, coordenada_lat, coordenada_lon, id_seccion, fecha_modificacion) FROM stdin;
16	291	Bebedero	0	2	/uploads/reports/070101/070101_43_87824004f4a7.jpg	-16.50763410	-68.12682110	ip_1787823952_6b61f00e	2026-09-02 10:43:37.007423-04
32	325646	huerto	1	2	\N	0.00000000	0.00000000	1k2gjrhld-8e6aee5527533	2026-09-15 10:27:02.675-04
33	342556	silo	1	0	/uploads/reports/general/upload_91225850583f.jpg	-16.50483400	-68.13298930	1k46m2mcv-390b01abcc11f	2026-10-05 14:44:11.0882-04
34	342557	corrales	2	1	/uploads/reports/general/upload_912271604aeb.jpg	-16.50491400	-68.13298690	1k46nap1j-1613059b4b46c	2026-10-05 15:06:00.979914-04
35	342572	aprisco	1	1	\N	0.00000000	0.00000000	1k4ekkihj-d7daa818ba3cc	2026-10-08 16:52:51.068-04
36	342575	silos	1	1	\N	0.00000000	0.00000000	1k4ekplsd-ff02ef65333e0	2026-10-08 16:55:40.641328-04
37	342577	aprisco	50	50	/uploads/reports/general/upload_91493156924c.jpg	-16.53821960	-68.08469740	1k4el0696-02b670b01b65b	2026-10-08 16:59:16.648307-04
38	342597	galpon	1	1	\N	0.00000000	0.00000000	1k4gl1q9l-7c7ca4d9a227c	2026-10-09 11:38:38.181382-04
39	342600	henil	1	0	/uploads/reports/general/upload_9156044599a3.jpg	-16.53823040	-68.08470980	1k4gl5ong-c37bfc21d7d4c	2026-10-09 11:40:46.000606-04
40	342604	0	0	0	\N	0.00000000	0.00000000	1k4gl797s-b6ab7e0ebd131	2026-10-09 11:41:34.762093-04
41	342607	almacen	2	1	/uploads/reports/general/upload_915605801f91.jpg	-16.53823670	-68.08471730	1k4glbs1k-e8f2214b568de	2026-10-09 11:44:03.394-04
42	342611	galpon	2	1	\N	0.00000000	0.00000000	1k4gleugh-c465ed33a4123	2026-10-09 11:45:44.116977-04
43	342611	galpon	2	1	\N	0.00000000	0.00000000	1k4gleugh-07384528e6c01	2026-10-09 11:45:44.116977-04
44	342614	almacen	1	2	/uploads/reports/general/upload_915624239bb5.jpg	-16.53851170	-68.08457000	1k4gn22tc-c24f28d6dac4a	2026-10-09 12:13:43.498625-04
45	342615	almaven	5	1	/uploads/reports/general/upload_915643967af4.jpg	-16.53821660	-68.08511220	1k4goub8p-aa45d4fb90a6a	2026-10-09 12:46:36.479688-04
\.


--
-- Data for Name: edan_localidades_necesidades_humanitarias; Type: TABLE DATA; Schema: edan; Owner: sinagersat
--

COPY edan.edan_localidades_necesidades_humanitarias (id_edan_localidad, alimentos, refugio_vivienda, ropa_cama, articulos_higiene, articulos_cocina, prendas_vestir, herramientas, almacenamiento_agua, banos, obs_alimentos, obs_refugio_vivienda, obs_ropa_cama, obs_articulos_higiene, obs_articulos_cocina, obs_prendas_vestir, obs_herramientas, obs_almacenamiento_agua, obs_banos, id_seccion, fecha_modificacion) FROM stdin;
325643	t	f	t	t	f	f	f	f	f	Víveres para 40 familias 15 días		Frazadas y colchonetas	Kits de higiene personal						nh_1787671210_1a2b3c4d	2026-09-08 19:02:30.030633-04
325646	t	f	f	f	f	f	f	f	f	arroz y azucar									1k2gpe6lo-617a022f171d1	2026-09-14 16:27:07.508356-04
325666	t	t	f	f	f	f	f	f	f										1k2lnc8o3-649fb1dbb6943	2026-09-16 14:24:18.898398-04
229	f	f	f	f	f	f	f	f	f										\N	2026-09-02 10:43:37.032294-04
230	f	f	f	f	f	f	f	f	f										nh_1787712218_d0c024c9	2026-09-02 10:43:37.032294-04
268	f	f	f	f	f	f	f	f	f										nh_1787805669_0fda808d	2026-09-02 10:43:37.032294-04
270	f	f	f	f	f	f	f	f	f										\N	2026-09-02 10:43:37.032294-04
277	f	f	f	f	f	f	f	f	f										\N	2026-09-02 10:43:37.032294-04
278	f	f	f	f	f	f	f	f	f										\N	2026-09-02 10:43:37.032294-04
290	f	f	f	f	f	f	f	f	f										\N	2026-09-02 10:43:37.032294-04
291	f	f	f	f	f	f	f	f	f										\N	2026-09-02 10:43:37.032294-04
293	f	f	f	f	f	f	f	f	f										\N	2026-09-02 10:43:37.032294-04
294	f	f	f	f	f	f	f	f	f										\N	2026-09-02 10:43:37.032294-04
295	f	f	f	f	f	f	f	f	f										\N	2026-09-02 10:43:37.032294-04
296	f	f	f	f	f	f	f	f	f										\N	2026-09-02 10:43:37.032294-04
297	f	f	f	f	f	f	f	f	f										\N	2026-09-02 10:43:37.032294-04
299	f	f	f	f	f	f	f	f	f										\N	2026-09-02 10:43:37.032294-04
300	t	t	t	t	f	t	f	t	t	ración seca 									nh_1787847028_0e977203	2026-09-02 10:43:37.032294-04
301	f	f	f	f	f	f	f	f	f										\N	2026-09-02 10:43:37.032294-04
302	f	t	f	f	f	f	f	t	t		coliseo municipal 						tanque de agua	baño del coliseo 	nh_1787847067_ade91d32	2026-09-02 10:43:37.032294-04
303	f	f	f	f	f	f	f	f	f										\N	2026-09-02 10:43:37.032294-04
304	f	f	f	f	f	f	f	f	f										\N	2026-09-02 10:43:37.032294-04
305	t	t	t	f	f	t	f	f	f										nh_1787847151_22763f68	2026-09-02 10:43:37.032294-04
306	f	f	f	f	f	f	f	f	f										\N	2026-09-02 10:43:37.032294-04
307	t	f	f	f	t	f	f	f	f	Agua en cisterna 				Azucar\nHarina\nAceite\n					nh_1787847186_44280534	2026-09-02 10:43:37.032294-04
298	f	f	f	f	f	f	f	f	f										\N	2026-09-02 10:43:37.032294-04
308	f	f	f	f	f	f	f	f	f										\N	2026-09-02 10:43:37.032294-04
309	t	t	f	t	t	f	f	t	t										nh_1787847434_30a1a583	2026-09-02 10:43:37.032294-04
310	f	f	f	f	f	f	f	f	f										\N	2026-09-02 10:43:37.032294-04
311	f	f	f	f	f	f	f	f	f										\N	2026-09-02 10:43:37.032294-04
342612	t	f	f	f	f	f	f	f	f										1k4glsh0q-f86d1b8fca352	2026-10-09 11:53:11.183959-04
\.


--
-- Data for Name: edan_localidades_primera_respuesta; Type: TABLE DATA; Schema: edan; Owner: sinagersat
--

COPY edan.edan_localidades_primera_respuesta (id_edan_localidad, busqueda, salvamento, evacuacion, observaciones, id_seccion, fecha_modificacion) FROM stdin;
325643	f	f	t	Evacuación preventiva de familias en zona Baja San Miguel	pr_1787671204_1a2b3c4d	2026-09-08 19:02:30.030633-04
325645	f	f	t	Evacuación de 28 familias a refugio de la Junta Vecinal	pr_1787673602_9c0d1e2f	2026-09-08 19:02:32.154939-04
325649	f	t	f	se precisan carpas	1k2jfjfut-c75095b176b01	2026-09-15 17:34:47.048613-04
268	f	f	f		pr_1787805669_b78ec88d	2026-09-02 10:43:37.05448-04
270	f	f	f		\N	2026-09-02 10:43:37.05448-04
277	f	f	f		\N	2026-09-02 10:43:37.05448-04
278	f	f	f		\N	2026-09-02 10:43:37.05448-04
229	f	f	f		\N	2026-09-02 10:43:37.05448-04
230	f	f	f		pr_1787712218_e2b79e0a	2026-09-02 10:43:37.05448-04
290	t	f	f		\N	2026-09-02 10:43:37.05448-04
291	f	f	f		\N	2026-09-02 10:43:37.05448-04
293	f	f	t		\N	2026-09-02 10:43:37.05448-04
294	t	t	t		\N	2026-09-02 10:43:37.05448-04
295	f	t	f		\N	2026-09-02 10:43:37.05448-04
296	f	f	f		\N	2026-09-02 10:43:37.05448-04
297	f	f	f		\N	2026-09-02 10:43:37.05448-04
299	f	f	t		\N	2026-09-02 10:43:37.05448-04
300	t	t	t		\N	2026-09-02 10:43:37.05448-04
301	f	f	f		\N	2026-09-02 10:43:37.05448-04
302	t	f	t		\N	2026-09-02 10:43:37.05448-04
303	t	f	f		\N	2026-09-02 10:43:37.05448-04
304	f	f	f		\N	2026-09-02 10:43:37.05448-04
305	f	f	t		\N	2026-09-02 10:43:37.05448-04
306	t	t	t	ninguna 	\N	2026-09-02 10:43:37.05448-04
307	t	f	f		\N	2026-09-02 10:43:37.05448-04
298	t	t	t		\N	2026-09-02 10:43:37.05448-04
308	f	f	f		\N	2026-09-02 10:43:37.05448-04
309	t	t	t		\N	2026-09-02 10:43:37.05448-04
310	f	f	f		\N	2026-09-02 10:43:37.05448-04
311	t	f	t	- Búsqueda de 1 persona desaparecida.\n- Evaluación de 2 personas heridas. 	\N	2026-09-02 10:43:37.05448-04
342557	f	t	t	campo de observaciones 	1k46nap2j-d555d54d27117	2026-10-05 15:06:00.979914-04
342575	f	t	f		1k4ekplth-7058b5523a456	2026-10-08 16:55:40.641328-04
342577	f	f	f	forraje	1k4el069d-de0d7bb17fe37	2026-10-08 16:59:16.648307-04
342578	f	f	f	vitohallas, frazadas, alimentos secos	1k4el1ic5-448e31dfed4ac	2026-10-08 16:59:56.913-04
342608	t	f	f	Recursos solicitados	1k4glf3ua-49c5680f387af	2026-10-09 11:45:49.723-04
342609	t	f	f		1k4gl0hf9-d828e6c527a12	2026-10-09 11:44:05.728-04
342610	f	f	t		1k4glduh7-c3263c43fe634	2026-10-09 11:45:13.32751-04
342634	t	f	f		1k4h5h1e8-8432461e718b5	2026-10-09 16:26:31.211793-04
\.


--
-- Data for Name: edan_localidades_proteccion; Type: TABLE DATA; Schema: edan; Owner: sinagersat
--

COPY edan.edan_localidades_proteccion (id_edan_localidad, id_grupo_vulnerable, grupo, mujeres, hombres, apoyo_psicologico, reposicion_documentos, observaciones, total, id_grupo_vulnerable_catalogo, id_seccion, fecha_modificacion) FROM stdin;
325643	1113		12	9	t	f		21	6	po_1787671208_1a2b3c4d	2026-09-08 19:02:30.030633-04
325643	1114		3	2	t	f		5	7	po_1787671209_1a2b3c4d	2026-09-08 19:02:30.030633-04
325649	1115		20	5	f	f	ninguna 	25	6	1k2jfs08b-da5b5eefc4a89	2026-09-15 17:34:47.048613-04
311	232		11	20	t	t	- Defensora de la niñez	31	1	po_1787846712_b0de3bbe	2026-09-02 10:43:37.075183-04
311	233		2	3	t	t	Identificación 	5	2	po_1787846712_74eafba3	2026-09-02 10:43:37.075183-04
290	179		5	3	f	f		8	1	po_1787819948_740fb5ea	2026-09-02 10:43:37.075183-04
290	180		5	0	t	f		5	4	po_1787819948_6b33b03b	2026-09-02 10:43:37.075183-04
291	181		2	3	f	f		5	1	po_1787823814_69423126	2026-09-02 10:43:37.075183-04
291	182		5	3	f	f		8	3	po_1787823814_3378fe91	2026-09-02 10:43:37.075183-04
293	190		1	0	f	f		1	1	po_1787833979_4dc1571b	2026-09-02 10:43:37.075183-04
293	191		1	1	f	f		2	2	po_1787833979_5c43ca06	2026-09-02 10:43:37.075183-04
294	192		1	3	t	\N		4	1	po_1787840021_08da345f	2026-09-02 10:43:37.075183-04
294	193		1	2	t	\N		3	2	po_1787840021_659f83c9	2026-09-02 10:43:37.075183-04
294	194		2	2	t	\N		4	3	po_1787840021_35b39b72	2026-09-02 10:43:37.075183-04
294	195		1	0	t	\N		1	4	po_1787840021_b696aba5	2026-09-02 10:43:37.075183-04
294	196		1	0	t	\N		1	5	po_1787840021_7fe6502b	2026-09-02 10:43:37.075183-04
294	197		1	2	t	\N		3	6	po_1787840021_b26e683f	2026-09-02 10:43:37.075183-04
294	198		1	0	t	\N		1	7	po_1787840021_6c64f89d	2026-09-02 10:43:37.075183-04
294	199		1	0	t	\N		1	8	po_1787840021_f7ddfb6d	2026-09-02 10:43:37.075183-04
296	200		2	4	f	f		6	1	po_1787840864_5e1c16e4	2026-09-02 10:43:37.075183-04
296	201		5	6	f	f		11	2	po_1787840864_91c6384e	2026-09-02 10:43:37.075183-04
300	202		15	12	t	t		27	1	po_1787846310_d4fbdf61	2026-09-02 10:43:37.075183-04
300	203		12	2	t	t		14	2	po_1787846310_9d264d80	2026-09-02 10:43:37.075183-04
300	204		2	2	t	t		4	3	po_1787846310_6e64c485	2026-09-02 10:43:37.075183-04
300	205		1	0	t	f		1	4	po_1787846310_d6a0f66b	2026-09-02 10:43:37.075183-04
300	206		1	0	t	f		1	5	po_1787846310_26dc98b6	2026-09-02 10:43:37.075183-04
300	207		2	1	f	f		3	6	po_1787846310_99d3c771	2026-09-02 10:43:37.075183-04
302	208		20	30	f	t		50	1	po_1787846275_1a14627d	2026-09-02 10:43:37.075183-04
302	209		10	15	t	t		25	2	po_1787846275_53350a24	2026-09-02 10:43:37.075183-04
302	210		15	10	t	t		25	3	po_1787846275_99f1a613	2026-09-02 10:43:37.075183-04
302	211		5	0	f	t		5	4	po_1787846275_8849bb57	2026-09-02 10:43:37.075183-04
302	212		4	0	t	t		4	5	po_1787846275_5d824a0c	2026-09-02 10:43:37.075183-04
302	213		20	25	t	t		45	6	po_1787846275_bdc05eee	2026-09-02 10:43:37.075183-04
302	214		1	1	t	t		2	7	po_1787846275_614f6860	2026-09-02 10:43:37.075183-04
302	215		3	2	t	t		5	8	po_1787846275_d7f84222	2026-09-02 10:43:37.075183-04
305	216		1	2	t	t		3	1	po_1787846292_1b6d6999	2026-09-02 10:43:37.075183-04
305	217		0	1	t	t		1	2	po_1787846292_c46d1215	2026-09-02 10:43:37.075183-04
305	218		2	1	t	t		3	3	po_1787846292_1827a3bf	2026-09-02 10:43:37.075183-04
305	219		2	0	t	t		2	4	po_1787846292_54eeb5cc	2026-09-02 10:43:37.075183-04
305	220		2	0	t	f		2	5	po_1787846292_ce4bcbc7	2026-09-02 10:43:37.075183-04
305	221		1	4	t	f		5	6	po_1787846292_ac24f416	2026-09-02 10:43:37.075183-04
305	222		1	2	t	f		3	7	po_1787846292_7251cd44	2026-09-02 10:43:37.075183-04
305	223		2	1	t	t		3	8	po_1787846292_6c8da937	2026-09-02 10:43:37.075183-04
306	224		1	1	f	t	ninguno	2	1	po_1787846275_1c76fab3	2026-09-02 10:43:37.075183-04
306	225		1	0	f	f	ninguno 	1	2	po_1787846275_135f1f57	2026-09-02 10:43:37.075183-04
306	226		0	1	f	f	ninguno	1	3	po_1787846275_09ec7a10	2026-09-02 10:43:37.075183-04
306	227		2	0	f	t	ninguno	2	4	po_1787846275_9e5f9e06	2026-09-02 10:43:37.075183-04
306	228		1	0	f	t	ninguno	1	5	po_1787846275_fc78da28	2026-09-02 10:43:37.075183-04
306	229		1	0	f	t	ninguno	1	6	po_1787846275_de25db6b	2026-09-02 10:43:37.075183-04
306	230		1	0	f	f	ninguno	1	7	po_1787846275_c5db328c	2026-09-02 10:43:37.075183-04
306	231		2	1	f	t	ninguno	3	8	po_1787846275_1ce890ef	2026-09-02 10:43:37.075183-04
311	234		1	2	t	t	Apoyo psicológico 	3	3	po_1787846712_a2d8e069	2026-09-02 10:43:37.075183-04
311	235		1	0	f	t	Reposición documento 	1	4	po_1787846712_743ba8f1	2026-09-02 10:43:37.075183-04
311	236		0	0	f	f	Ninguna 	0	5	po_1787846712_007d5e65	2026-09-02 10:43:37.075183-04
342557	1116		3	5	f	t	necesitan medicamentos 	8	3	1k46nap24-0a062dd5bf6a9	2026-10-05 15:06:00.979914-04
342557	1117		1	0	t	t	necesita medicación 	1	5	1k46nap24-adb005ff66944	2026-10-05 15:06:00.979914-04
342575	1118		15	10	t	\N		25	2	1k4ekplt1-1c282b718a733	2026-10-08 16:55:40.641328-04
342577	1119		65	55	f	t		120	6	1k4el0699-d69063a6b443e	2026-10-08 16:59:16.648307-04
342578	1120		15	10	f	f	alimentos secos y frescos	25	1	1k4el1ibp-a213ae981a7bb	2026-10-08 16:59:56.912-04
342578	1121		50	40	f	f	alimentos frescos, alimentos secos.	90	6	1k4el1ibq-e5d1a1652932b	2026-10-08 16:59:56.912-04
342608	1122		15	10	f	t		25	1	1k4glf3u9-d53b4e6a424c7	2026-10-09 11:45:49.723-04
342609	1123		15	15	t	t	necesita acompañamiento 	30	1	1k4gl0heu-ec20401cf0ba7	2026-10-09 11:44:05.727-04
342609	1124		5	5	t	t	necesita acompañamiento 	10	2	1k4glbunk-08f7928b84d23	2026-10-09 11:44:05.727-04
342609	1125		5	5	t	t	necesita acompañamiento 	10	3	1k4glbunk-22064659ae5da	2026-10-09 11:44:05.727-04
342609	1126		3	0	t	t	necesita acompañamiento 	3	4	1k4glbunk-f39c57d04353c	2026-10-09 11:44:05.727-04
342609	1127		5	0	t	t	necesita acompañamiento 	5	5	1k4glbunk-33946b1e97186	2026-10-09 11:44:05.727-04
342609	1128		5	5	t	t	necesita acompañamiento 	10	6	1k4glbunk-e0e8f1a3000a6	2026-10-09 11:44:05.727-04
342609	1129		1	4	t	t	necesita acompañamiento 	5	7	1k4glbunk-1f447a97949ed	2026-10-09 11:44:05.727-04
342609	1130		1	1	t	t	necesita acompañamiento 	2	8	1k4glbunk-a36810d394700	2026-10-09 11:44:05.727-04
342610	1131		1	2	f	f		3	1	1k4gldugs-dba12a0e405b9	2026-10-09 11:45:13.32751-04
342610	1132		1	2	f	f		3	2	1k4gldugs-080cbb1dd7397	2026-10-09 11:45:13.32751-04
342610	1133		1	2	f	f		3	3	1k4gldugs-64782beb2d484	2026-10-09 11:45:13.32751-04
342610	1134		1	0	f	f		1	4	1k4gldugs-8fec204391ea4	2026-10-09 11:45:13.32751-04
342610	1135		1	2	f	f		3	6	1k4gldugs-2e53f09951987	2026-10-09 11:45:13.32751-04
342610	1136		1	2	f	f	si se requiere ayuda	3	8	1k4gldugs-f3c0200aaf381	2026-10-09 11:45:13.32751-04
342634	1137		15	10	t	t		25	1	1k4h5h1e1-05d583ff2971c	2026-10-09 16:26:31.211793-04
\.


--
-- Data for Name: edan_localidades_salud_establecimientos; Type: TABLE DATA; Schema: edan; Owner: sinagersat
--

COPY edan.edan_localidades_salud_establecimientos (id_establecimiento_salud, id_edan_localidad, nombre_establecimiento, comunidad, nivel_atencion, dano_parcial, dano_total, medicos_afectados, enfermeras_afectadas, otros_afectados, fotografia, coordenada_lat, coordenada_lon, id_seccion, fecha_modificacion) FROM stdin;
103	270	Centro Rosas	Comunidad Rosas Salud	1er Nivel	t	f	1	0	0	/uploads/reports/070101/070101_36_878062579f83.jpg	-16.53228760	-68.09237000	sv_1787806161_275a4944	2026-09-02 10:43:37.094072-04
118	299	San Pedro 	Comunidad San Pedro	1er Nivel	t	f	3	6	1	/uploads/reports/070404/070404_77_87847027e076.jpg	-17.81271000	-63.17849230	sv_1787846501_baf6eece	2026-09-02 10:43:37.094072-04
164	356	Centro de salud las lomas	Las Lomas 	1er Nivel	f	f	0	0	0	\N	0.00000000	0.00000000	1k1mqt9af-aa3912bdf21ad	2026-09-04 14:29:25.235519-04
121	304	Hosp. Laturiano	Comunidad Chimuchurri	2do Nivel	f	t	10	69	0	/uploads/reports/070105/070105_52_878471444e82.jpg	-17.81279970	-63.17849600	sv_1787847008_04113def	2026-09-02 10:43:37.094072-04
111	290	Centro 1	Central agraria Validación 1	2do Nivel	t	f	1	0	0	\N	-16.50957860	-68.10570620	sv_1787820041_20159ef9	2026-09-02 10:43:37.094072-04
112	290	Centro 2	Central agraria Validación 1	3er Nivel	f	t	10	0	5	\N	-16.50956650	-68.10571810	sv_1787820104_69e3a1ce	2026-09-02 10:43:37.094072-04
163	355	Centro de salud San Bernardi	San Bernardo 	1er Nivel	f	t	0	0	0	\N	0.00000000	0.00000000	1k1mqh40v-6dea535e136b3	2026-09-04 14:34:29.924-04
115	295	Centro	Distrito San Joaquin	2do Nivel	t	f	2	3	0	/uploads/reports/070101/070101_43_878405809390.jpg	-17.81277980	-63.17852970	sv_1787840534_6a34fc81	2026-09-02 10:43:37.094072-04
123	305	Posta x	Barrio Barrigal	1er Nivel	t	f	1	2	0	/uploads/reports/070101/070101_71_878471613b76.jpg	-17.81279280	-63.17849560	sv_1787846799_04e49db7	2026-09-02 10:43:37.094072-04
125	309	Santa Rosa	Distrito Montero Hoyos	2do Nivel	t	f	1	1	2	\N	0.00000000	0.00000000	sv_1787847330_4ec05218	2026-09-02 10:43:37.094072-04
166	342555	Clínica la merced 	TICOHAYA	2do Nivel	t	f	0	0	0	\N	0.00000000	0.00000000	1k46jb8ko-7152448be36e3	2026-10-05 13:56:21.716-04
167	342600	centro virgen de rosario	Acre Antequera	1er Nivel	t	f	0	0	0	/uploads/reports/general/upload_9156044346e3.jpg	-16.53823160	-68.08470720	1k4gl5ojg-54eea8980ab3d	2026-10-09 11:40:46.000606-04
\.


--
-- Data for Name: edan_localidades_salud_necesidades; Type: TABLE DATA; Schema: edan; Owner: sinagersat
--

COPY edan.edan_localidades_salud_necesidades (id_edan_localidad, numero_personas, otras_necesidades, observaciones, id_seccion, fecha_modificacion) FROM stdin;
268	0			sn_1787805669_b41acd48	2026-09-02 10:43:37.111374-04
270	0			\N	2026-09-02 10:43:37.111374-04
277	0			\N	2026-09-02 10:43:37.111374-04
278	0			\N	2026-09-02 10:43:37.111374-04
229	0			\N	2026-09-02 10:43:37.111374-04
230	0			sn_1787712218_9855d438	2026-09-02 10:43:37.111374-04
290	0			\N	2026-09-02 10:43:37.111374-04
291	0			\N	2026-09-02 10:43:37.111374-04
293	0			\N	2026-09-02 10:43:37.111374-04
294	0			\N	2026-09-02 10:43:37.111374-04
295	0			\N	2026-09-02 10:43:37.111374-04
296	0			\N	2026-09-02 10:43:37.111374-04
297	0			\N	2026-09-02 10:43:37.111374-04
299	100	0	0	\N	2026-09-02 10:43:37.111374-04
300	0			\N	2026-09-02 10:43:37.111374-04
301	0			\N	2026-09-02 10:43:37.111374-04
302	0			\N	2026-09-02 10:43:37.111374-04
303	0			\N	2026-09-02 10:43:37.111374-04
304	85			\N	2026-09-02 10:43:37.111374-04
305	20			\N	2026-09-02 10:43:37.111374-04
306	0			\N	2026-09-02 10:43:37.111374-04
307	0			\N	2026-09-02 10:43:37.111374-04
298	0			\N	2026-09-02 10:43:37.111374-04
308	70	proliferación de mosquitos 		\N	2026-09-02 10:43:37.111374-04
309	5			\N	2026-09-02 10:43:37.111374-04
310	0			\N	2026-09-02 10:43:37.111374-04
311	0			\N	2026-09-02 10:43:37.111374-04
356	3			1k1mqt9bf-45445231c7a02	2026-09-04 14:29:25.235519-04
355	5			1k1mqh41e-99e472c2832f3	2026-09-04 14:24:39.848643-04
342555	10	campo de otras necesidades 	campo de observaciones 	1k46jb8oo-8ea7f7272fcd2	2026-10-05 13:48:04.765-04
342575	15	insumos 		1k4ekpltv-470dceba857c7	2026-10-08 16:55:40.641328-04
342600	10	medicamentos	falta de conbustible	1k4gl5oo4-bce2594e337bc	2026-10-09 11:40:46.000606-04
\.


--
-- Data for Name: edan_localidades_servicios_basicos; Type: TABLE DATA; Schema: edan; Owner: sinagersat
--

COPY edan.edan_localidades_servicios_basicos (id_servicio_basico, id_edan_localidad, tipo, dano_parcial, dano_total, necesidades_inmediatas, observaciones, fotografia, coordenada_lat, coordenada_lon, id_seccion, fecha_modificacion) FROM stdin;
325650	325645	energia_electrica	t	f	Revisión de red de media tensión	Cortes intermitentes	\N	\N	\N	sb_1787673605_9c0d1e2f	2026-09-08 19:02:32.154939-04
325651	325645	agua_potable	f	t	Reposición de tubería y cisternas	Apliado de red por deslizamiento del talud	\N	\N	\N	sb_1787673606_9c0d1e2f	2026-09-08 19:02:32.154939-04
302	277	energia_electrica	f	t			\N	0.00000000	0.00000000	sb_1787806453_fdaa15b8	2026-09-02 10:43:37.135272-04
304	277	alcantarillado	f	f			\N	0.00000000	0.00000000	sb_1787806453_b8886554	2026-09-02 10:43:37.135272-04
305	277	gas_domiciliario	f	f			\N	0.00000000	0.00000000	sb_1787806453_f74467eb	2026-09-02 10:43:37.135272-04
306	277	telecomunicaciones	f	f			\N	0.00000000	0.00000000	sb_1787806453_3a981cd4	2026-09-02 10:43:37.135272-04
303	277	agua_potable	f	t			/uploads/reports/070101/070101_36_87806627c1dc.jpg	-16.53228410	-68.09236380	sb_1787806453_d6505785	2026-09-02 10:43:37.135272-04
321	290	energia_electrica	t	f	Reposicion		\N	-16.50956310	-68.10571510	sb_1787819988_1130cf52	2026-09-02 10:43:37.135272-04
322	290	agua_potable	f	f			\N	0.00000000	0.00000000	sb_1787819988_26c677da	2026-09-02 10:43:37.135272-04
323	290	alcantarillado	f	f			\N	0.00000000	0.00000000	sb_1787819988_46e9b8df	2026-09-02 10:43:37.135272-04
324	290	gas_domiciliario	f	f			\N	0.00000000	0.00000000	sb_1787819988_aa49832a	2026-09-02 10:43:37.135272-04
325	290	telecomunicaciones	f	f			\N	0.00000000	0.00000000	sb_1787819988_89c53a9e	2026-09-02 10:43:37.135272-04
339	299	energia_electrica	t	f	motor de luz		\N	0.00000000	0.00000000	sb_1787846345_d03d7010	2026-09-02 10:43:37.135272-04
340	299	agua_potable	t	f	botellones de oxigeno		\N	0.00000000	0.00000000	sb_1787846345_5a8d2783	2026-09-02 10:43:37.135272-04
341	299	alcantarillado	t	f			\N	0.00000000	0.00000000	sb_1787846345_8e51642e	2026-09-02 10:43:37.135272-04
342	299	gas_domiciliario	t	f			\N	0.00000000	0.00000000	sb_1787846345_bf7a802e	2026-09-02 10:43:37.135272-04
343	299	telecomunicaciones	t	f			\N	0.00000000	0.00000000	sb_1787846345_c31a39e7	2026-09-02 10:43:37.135272-04
344	308	energia_electrica	t	f	la inundacion dañó el área de odontología  		\N	0.00000000	0.00000000	sb_1787847210_5d1401b3	2026-09-02 10:43:37.135272-04
345	308	agua_potable	t	f	no hay agua segura 		\N	0.00000000	0.00000000	sb_1787847210_6b171ad3	2026-09-02 10:43:37.135272-04
346	308	alcantarillado	t	f			\N	0.00000000	0.00000000	sb_1787847210_243cd948	2026-09-02 10:43:37.135272-04
347	308	gas_domiciliario	t	f	se interrumpio el servicio		\N	0.00000000	0.00000000	sb_1787847210_14df1bad	2026-09-02 10:43:37.135272-04
348	308	telecomunicaciones	f	f	ninguno 		\N	0.00000000	0.00000000	sb_1787847210_c25958d6	2026-09-02 10:43:37.135272-04
\.


--
-- Data for Name: edan_localidades_unidades_educativas; Type: TABLE DATA; Schema: edan; Owner: sinagersat
--

COPY edan.edan_localidades_unidades_educativas (id_unidad_educativa, id_edan_localidad, nombre_establecimiento, comunidad, dano_parcial, dano_total, suspension_clases, perdida_material, funciona_albergue, estudiantes, profesores, administrativos, observaciones, fotografia, coordenada_lat, coordenada_lon, id_seccion, fecha_modificacion) FROM stdin;
46	325670	unidad educativa San bernardo 	San Bernardo 	t	f	t	\N	\N	10	1	0		/uploads/reports/general/upload_89753153901b.jpg	-16.53732240	-68.07899740	1k2qpjlk0-2b638d2925a16	2026-09-18 13:39:14.414906-04
23	278	6 De Junio	Comunidad Tulipan	t	f	\N	f	\N	0	0	1		/uploads/reports/070101/070101_36_878070171d0b.jpg	-16.53228480	-68.09237350	ue_1787806916_11aea6be	2026-09-02 10:43:37.159253-04
47	325670	unidad educativa San bernardo 	San Bernardo 	t	f	t	\N	\N	2	1	1		/uploads/reports/general/upload_897531541f0e.jpg	-16.53730190	-68.07898060	1k2qpjlk0-0fb65199993e3	2026-09-18 13:39:14.414906-04
27	304	Col. Eustaquio	Comunidad Chimuchurri	t	f	t	t	f	25	5	26		/uploads/reports/070105/070105_52_87847145445d.jpg	-17.81276800	-63.17849530	ue_1787847067_ca91c570	2026-09-02 10:43:37.159253-04
45	325646	unidad educativa Marcelo Quiroga 	Viacha Sorata	t	t	t	\N	\N	10	3	3		\N	0.00000000	0.00000000	1k2gk68gv-5d07487b4cb82	2026-09-15 10:27:02.675-04
\.


--
-- Data for Name: estado_edan; Type: TABLE DATA; Schema: edan; Owner: sinagersat
--

COPY edan.estado_edan (id_estado, nombre, descripcion, orden) FROM stdin;
3	Aprobado	Formulario aprobado	3
2	Rechazado	Formulario rechazado	2
1	Pendiente aprobaciones	Formulario pendiente	1
4	Observado	Formulario devuelto para correccion	4
\.


--
-- Data for Name: grupo_etario; Type: TABLE DATA; Schema: edan; Owner: sinagersat
--

COPY edan.grupo_etario (id_grupo_etario, codigo, nombre, descripcion, orden, activo) FROM stdin;
1	ninas_ninos_0_5	Niño (a) 0-5 años	Primera infancia	1	t
2	escolar_6_18	Escolar de 6-18 años	Educación básica/media	2	t
3	adulto_19_60	Adulto de 19-60 años	Población económicamente activa	3	t
4	adulto_mayor_60	Adulto mayor de 60 años adelante	Población de la tercera edad	4	t
\.


--
-- Data for Name: grupo_vulnerable; Type: TABLE DATA; Schema: edan; Owner: sinagersat
--

COPY edan.grupo_vulnerable (id_grupo_vulnerable, codigo, nombre, descripcion, orden, activo) FROM stdin;
1	ninas_ninos_0_5	Niñas y niños 0-5 años	Primera infancia	1	t
3	adolescentes	Adolescentes	10-19 años según OMS	3	t
4	mujeres_lactantes	Mujeres lactantes	Periodo de lactancia	4	t
5	mujeres_embarazadas	Mujeres embarazadas	Gestación	5	t
6	adultos_mayores	Adultos mayores	60+ años	6	t
7	personas_discapacidad	Personas con discapacidad	Discapacidad física, mental, intelectual o sensorial	7	t
2	ninas_ninos_6_12	Niñas y niños 6-12 años	Niñez temprana	2	t
8	personas_enfermedad_cronica	Personas con enfermedad inhabilitante	Enfermedades de larga duración	8	t
\.


--
-- Data for Name: tipo_evento; Type: TABLE DATA; Schema: edan; Owner: sinagersat
--

COPY edan.tipo_evento (id_tipo_evento, nombre, descripcion, grupo, categoria) FROM stdin;
1	Inundaciones ocasionales	Son inudaciones que ocurren debido a precipitación intensa y/o desborde de ríos, causados por lluvias continuas, ocurren en llanuras aluviales de ríos, la duración del estancamiento de las aguas puede variar de 1 a 30 días. 	Hidrológico	Inundación
2	Riadas	Afluencia repentina y violenta del agua de un río en pendientes moderadas a altas, producidas por precipitación intensa en las partes altas de la cuenca.	Hidrológico	Inundación
3	Deslizamientos	Es un movimiento de masa de tierra provocado por la inestabilidad de un talud.	Geológico	Movimiento de masas
4	Heladas	Descenso extremo de la temperatura mínima en la superficie del suelo.	Meteorológico	Heladas
5	Granizadas	Gotas de agua que se congelan  en la parte superior de las nubes y caen a la superficie terrestre sin derretirse.	Meteorológico	Granizadas
6	Sequía meteorológica	Situación climatológica anormal que se da por la falta de precipitación (lluvia) en una zona, durante un período de tiempo prolongado de tiempo.	Cambio climático	Sequía
7	Incendios forestales	Fuego no controlado,  que afecta a bosques y superficies con cobertura vegetal, por causa natural o inducida que puede causar daño a las personas, bienes o medio ambiente.	Antrópico y tecnológico	Incendios
8	Tormenta eléctrica	Descarga brusca de electricidad atmosférica (relámpago, rayo, trueno) dentro de una nube, entre nubes y nube un determinado tiempo, y suelen acompañrase de chubasco, lluvia o granizo	Meteorológico	Tormenta
12	Nevadas	Precipitación sólida en forma de copos de diferentes formas y tamaños, habituales en el periodo invernal.	Meteorológico	Nevadas
13	Derretimiento de glaciares	Cambio de estado físico de solido a líquido por efecto del calentamiento global de masas o estructuras de hielo muy compactas que se acumuló en ciertas área de la cordillera.	Cambio climático	Derretimiento de glaciares
9	Tormenta de arena	Vientos de sufieciente intensidad que soplan sobre arena suelta en una superficie seca. Las partículas de arena son de esta forma transportadas en la dirección del viento.	Meteorológico	Tormenta
10	Olas de frío	Temperaturas del aire que experimenta una disminución considerable en relación a sus temperaturas mínimas normales de la región, que se prolonga por 3 día o más.	Meteorológico	Temperaturas extremas
11	Olas de calor	Temperatura del aire que experimenta un incremento considerable en relación a sus termperaturas máximas normales de la región, que se prolonga por 3 días o más.	Meteorológico	Temperaturas extremas
14	Terremoto/Sismo/Temblor	Son movimientos bruscos y repentinos de corta duración en la corteza terrestre producidos por la liberación de energía.	Geológico	Terremotos
19	Explosiones	Liberación violenta de una cierta dosis de energía que estaba atrapada en un espacio reducido, generando un repentino aumento de la presión y haciendo que se desprenda luminosidad, gas y calor.	Antrópico y tecnológico	Explosiones
15	Vientos fuertes	Corrientes de aire de gran intensidad y con velocidades mucho más altas que lo normal.	Meteorológico	Temporales de viento
16	Tornados	Remolino de viento de altas velocidades con forma de embudo, se extienden a partir de una enorme y densa nube y llegan hasta el suelo.	Meteorológico	Temporales de viento
17	Lluvias intensas	Son precipitaciones de gran magnitud y corta duración que, al superar la capacidad de absorción del suelo y de los sistemas de drenaje, se convierten en un evento dañino.	Meteorológico	Lluvias intensas
18	Sequía agrícola	Insuficiente humedad en el suelo para garantizar el desarrollo de una cultivo en cualquiera de sus fases de crecimiento.	Cambio climático	Sequía
24	Sequía hidrológica	Periodo de tiempo en el cual los recursos hídricos (Ríos, lagos, aguas subterráneas,  embalses, etc.) son insuficientes para satisfacer los usos establecidos.	Cambio climático	Sequía
25	Sequía socioeconómica	Escasez de agua inusual que genera impactos adversos en la sociedad o sus medios de vida,  produciendo daños en un determinado lugar.	Cambio climático	Sequía
26	Anegamiento	Son inundaciones que ocurren dentro de las primeras seis horas de lluvia intensa, sobre todo en áreas urbanas o rrurales y que permanece por un periodo de tiempo de más de 72 horas.	Hidrológico	Inundación
27	Inundaciones estacionales prolongadas	Ocupación lenta de agua por precipitación intensa que permanece por un periodo de tiempo superior a 60 días, en llanuras o áreas con relieve plano.	Hidrológico	Inundación
28	Turbión	Crecida del nivel de las aguas en ríos de llanura con pendientes baja, arrastrando en su curso sedimentos y empalizadas con una velocidad moderada a fuerte.	Hidrológico	Inundación
29	Desbordes	Rebalse del curso natural de un río o afluentes de agua producto de una crecida extraordinaria del nivel del agua sobrepasando el nivel del barranco.	Hidrológico	Inundación
30	Flujos de lodo	El deslizamiento es la mezcla de tierra, agua y vegetación formando un lodo el cual se desplaza y produce alteraciones en los medios de vida.	Geológico	Movimiento de masas
31	Hundimiento de suelos	Pérdida de estabilidad geológica que afecta la superficie de la tierra.	Geológico	Movimiento de masas
32	Derrumbes	Caída de tierra  o materiales de alturas elevadad, mayormente son rápidas, esto es ocasionado por el hombre o por la naturaleza.	Geológico	Movimiento de masas
33	Mazamorras	Sedimentos arrastrados por una corriente de agua que forma una masa enorme de barro o lodo, arrastrando con ella todo lo que encuentra a us paso.	Geológico	Movimiento de masas
34	Flujo de lava	Es una corriente de roca fundida que se derrama desde el respiradero de un volcán en erupción.	Geológico	Erupción volcánica
35	Gases volcánicos	Fluido sin forma ni volúmen propios, cuyas moléculas tienden a separarse unas de otras y presentan mayor movilidad que la de los líquidos emanados por volcán y constituyen la mayor parte del volmen de las erupciones volcánicas.	Geológico	Erupción volcánica
36	Caida de cenizas	Es una composición de partículas de roca y mineral muy finas (de menos de 2 mm de diámetro) estos son peligrosos y tienen efecto sobre la salud de las personas y animales.	Geológico	Erupción volcánica
37	Plagas agrícolas	Es una población de animales fitófagos (se alimentan de las plantas) que disminuye la producción del cultivo, reduce el valor de la cosecha o incrementa sus costos de producción. Se trata de un criterio esencialmente económico.	Biológico	Plagas
38	Plagas de afectación humana	Aquellas especies implicadas en la transferencia de enfermedades infeccionasa para el hombre y en el daño o deterioro del hábitad y del bienestar urbano, cuando su existencia es continua en el tiempo y está por encima del umbral de tolerancia.	Biológico	Plagas
39	Contaminación del aire	Alteración nociva de la pureza de las condiciones normales del aire por un medio químico o físico (gases, partículas u otros elementos extraños).	Antrópico y tecnológico	Contaminación
40	Contaminación del agua	Consiste en una modificación, generalmente provocada por el hombre, de la calidad del agua, haciéndola impropia o peligrosa para el consumo humano, la industría, la agricultrua, la ganderia, la pesca y las actividades recreativas, así como para los animales domésticos y la vida natural.	Antrópico y tecnológico	Contaminación
41	Contaminación del suelo	Supone la alteración de la superficie terrestre con sustancias químicas que resultan perjudiciales para la vida en distntas medida, poniendo en peligro los ecosistema y la salud , también puede afectar gravemente a la flora y la fauna o corto, mediano y largo plazo.	Antrópico y tecnológico	Contaminación
42	Erosión	Es un proceso provocado por la acción del viento, agua o las actividades humanas, tiende a modificar el relieve estructural del suelo, además de la pérdida de la capa vegetal que cubre la tierra, dejándola sin capacidad productiva.	Antrópico y tecnológico	Degradación
43	Desertificación	Es la degradación de una o varias zonas ecológicas, como consecuencia de las variaciones climáticas o la acción humana, debido a las talas, quemas para la agricultura, minería, ganadería u otros.	Antrópico y tecnológico	Degradación
44	Deforestación	Proceso de despojar árboles y plantas de una  superficie boscosa, provocado generalmente por la acción humana, debido a las talas, quemas para agricultura, minería, ganadería u otros.	Antrópico y tecnológico	Degradación
45	Incendios industriales	Son incendios no controlados de grandes proporciones, que pueden presentarse e forma súbita, gradual e instantánea en plantas industriales que emplean agentes químicos y en el tránsito de vehículos con tanques, líquidos inflamables y/o tóxicos, la generada por cableado eléctrico de alta tensión, en bodegas de material combustible espontáneo.	Antrópico y tecnológico	Incendios
46	Incendios estructurales	Es aquel tipo de incendio  que se produce en casas, edificios, locales comerciales, etc. Provocado por negligencia humana, terrorismo o conflicto social.	Antrópico y tecnológico	Incendios
47	Escasez de combustible	La escasez de combustibles en un territorio o país representa un riesgo que limita el tránsito y el transporte normal. Esta situación afecta directamente la economía, ya que interrumpe el flujo de personas, bienes y servicios, generando pérdidas productivas y encarecimiento de costos logísticos.	Antrópico y tecnológico	Escasez de combustible
20	Conflictos sociales	Es un proceso complejo en el cual la sociedad organizada, percibe que sus posiciones e intereses, objetivos, valores, creencias o necesidades son diferentes, al sector público o privado, creando una inestabilidad social que puede derivar en violencia.	Antrópico y tecnológico	Disturbios sociales
21	Transporte	Es todo suceso imprevisto que afecta negativamente a una persona o grupo, alterando  la normalidad de la vida y los bienes, esos sucesos involucran a medios de tipo aéreo, naval, ferroviario y terrestre.	Antrópico y tecnológico	Accidentes
22	Colapso estructural	Es la disminución de resistencia por cualquier condición externa o interna que incapacita a una estructura o elemento estructural a cumplir la función para la que ha sido deseñada, las causas pueden ser por ciertos factores, estos son: mal diseño, construcción defectuosa, fallas en cimientos, cargas extraordinarias, fallas inesperadas o combinación de estos que pueden afectar a cualquier estructura construida por la mano del hombre.	Antrópico y tecnológico	Fallas estructurales
23	Radiación	Es la energía en movimiento que es emitida, propagada y transferida por cualquie medio en forma de electromagnéticas o partículas subatómicas que se realiza a través del vacío o de un medio material, existen diversos tipos de radiación de las cuales podemos mencionar: Electromagnética, Ionizante, Corpuscular y Solar.	Antrópico y tecnológico	Radiación
48	Otro	\N	Otro	Otro
\.


--
-- Data for Name: tipo_localidad; Type: TABLE DATA; Schema: edan; Owner: sinagersat
--

COPY edan.tipo_localidad (id_tipo_localidad, nombre, descripcion, orden) FROM stdin;
1	Localidad	Lugar poblado o asentamiento	1
2	Comunidad	Asentamiento y/o unidad social rural	2
5	Ayllu	Organización territorial/social indígena originaria	5
9	OTB	Organización Territorial de Base	9
12	Barrio	Sector poblado urbano	12
13	Zona	Sector de un área urbana o poblada	13
16	Capitanía	Organización territorial/social de pueblos indígenas	16
20	Central agraria	Organización que agrupa comunidades o sindicatos	20
21	Territorio indígena	Territorio reconocido a un pueblo/nación indígena	21
7	TIOC/TCO	Territorio Indígena Originario Campesino	7
10	Distrito	Subdivisión territorial de un municipio	10
\.


--
-- Name: aprobaciones_edan_id_aprobacion_seq; Type: SEQUENCE SET; Schema: edan; Owner: sinagersat
--

SELECT pg_catalog.setval('edan.aprobaciones_edan_id_aprobacion_seq', 5724, true);


--
-- Name: catalogo_tipo_evento_id_tipo_evento_seq; Type: SEQUENCE SET; Schema: edan; Owner: sinagersat
--

SELECT pg_catalog.setval('edan.catalogo_tipo_evento_id_tipo_evento_seq', 51, true);


--
-- Name: edan_id_edan_seq; Type: SEQUENCE SET; Schema: edan; Owner: sinagersat
--

SELECT pg_catalog.setval('edan.edan_id_edan_seq', 16997, true);


--
-- Name: edan_importacion_log_id_importacion_seq; Type: SEQUENCE SET; Schema: edan; Owner: sinagersat
--

SELECT pg_catalog.setval('edan.edan_importacion_log_id_importacion_seq', 1, true);


--
-- Name: edan_localidades_danos_agricultura_id_dano_agricultura_seq; Type: SEQUENCE SET; Schema: edan; Owner: sinagersat
--

SELECT pg_catalog.setval('edan.edan_localidades_danos_agricultura_id_dano_agricultura_seq', 5513, true);


--
-- Name: edan_localidades_danos_infra_publica_id_dano_infra_seq; Type: SEQUENCE SET; Schema: edan; Owner: sinagersat
--

SELECT pg_catalog.setval('edan.edan_localidades_danos_infra_publica_id_dano_infra_seq', 4800, true);


--
-- Name: edan_localidades_danos_pecuario_id_dano_pecuario_seq; Type: SEQUENCE SET; Schema: edan; Owner: sinagersat
--

SELECT pg_catalog.setval('edan.edan_localidades_danos_pecuario_id_dano_pecuario_seq', 1348, true);


--
-- Name: edan_localidades_danos_viales_id_dano_vial_seq; Type: SEQUENCE SET; Schema: edan; Owner: sinagersat
--

SELECT pg_catalog.setval('edan.edan_localidades_danos_viales_id_dano_vial_seq', 4929, true);


--
-- Name: edan_localidades_danos_vivienda_id_dano_vivienda_seq; Type: SEQUENCE SET; Schema: edan; Owner: sinagersat
--

SELECT pg_catalog.setval('edan.edan_localidades_danos_vivienda_id_dano_vivienda_seq', 1669, true);


--
-- Name: edan_localidades_estado_id_edan_localidad_estado_seq; Type: SEQUENCE SET; Schema: edan; Owner: sinagersat
--

SELECT pg_catalog.setval('edan.edan_localidades_estado_id_edan_localidad_estado_seq', 12, true);


--
-- Name: edan_localidades_id_edan_localidad_seq; Type: SEQUENCE SET; Schema: edan; Owner: sinagersat
--

SELECT pg_catalog.setval('edan.edan_localidades_id_edan_localidad_seq', 342638, true);


--
-- Name: edan_localidades_impacto_poblacion_id_impacto_poblacion_seq; Type: SEQUENCE SET; Schema: edan; Owner: sinagersat
--

SELECT pg_catalog.setval('edan.edan_localidades_impacto_poblacion_id_impacto_poblacion_seq', 733, true);


--
-- Name: edan_localidades_infra_productiva_id_infra_productiva_seq; Type: SEQUENCE SET; Schema: edan; Owner: sinagersat
--

SELECT pg_catalog.setval('edan.edan_localidades_infra_productiva_id_infra_productiva_seq', 45, true);


--
-- Name: edan_localidades_proteccion_id_grupo_vulnerable_seq; Type: SEQUENCE SET; Schema: edan; Owner: sinagersat
--

SELECT pg_catalog.setval('edan.edan_localidades_proteccion_id_grupo_vulnerable_seq', 1137, true);


--
-- Name: edan_localidades_salud_establecimi_id_establecimiento_salud_seq; Type: SEQUENCE SET; Schema: edan; Owner: sinagersat
--

SELECT pg_catalog.setval('edan.edan_localidades_salud_establecimi_id_establecimiento_salud_seq', 167, true);


--
-- Name: edan_localidades_servicios_basicos_id_servicio_basico_seq; Type: SEQUENCE SET; Schema: edan; Owner: sinagersat
--

SELECT pg_catalog.setval('edan.edan_localidades_servicios_basicos_id_servicio_basico_seq', 329832, true);


--
-- Name: edan_localidades_unidades_educativas_id_unidad_educativa_seq; Type: SEQUENCE SET; Schema: edan; Owner: sinagersat
--

SELECT pg_catalog.setval('edan.edan_localidades_unidades_educativas_id_unidad_educativa_seq', 208, true);


--
-- Name: estado_edan_id_estado_seq; Type: SEQUENCE SET; Schema: edan; Owner: sinagersat
--

SELECT pg_catalog.setval('edan.estado_edan_id_estado_seq', 12, true);


--
-- Name: grupo_etario_id_grupo_etario_seq; Type: SEQUENCE SET; Schema: edan; Owner: sinagersat
--

SELECT pg_catalog.setval('edan.grupo_etario_id_grupo_etario_seq', 5, true);


--
-- Name: grupo_vulnerable_id_grupo_vulnerable_seq; Type: SEQUENCE SET; Schema: edan; Owner: sinagersat
--

SELECT pg_catalog.setval('edan.grupo_vulnerable_id_grupo_vulnerable_seq', 25, true);


--
-- Name: tipo_localidad_id_tipo_localidad_seq; Type: SEQUENCE SET; Schema: edan; Owner: sinagersat
--

SELECT pg_catalog.setval('edan.tipo_localidad_id_tipo_localidad_seq', 43, true);


--
-- Name: aprobaciones_edan aprobaciones_edan_id_edan_nivel_key; Type: CONSTRAINT; Schema: edan; Owner: sinagersat
--

ALTER TABLE ONLY edan.aprobaciones_edan
    ADD CONSTRAINT aprobaciones_edan_id_edan_nivel_key UNIQUE (id_edan, nivel);


--
-- Name: aprobaciones_edan aprobaciones_edan_pkey; Type: CONSTRAINT; Schema: edan; Owner: sinagersat
--

ALTER TABLE ONLY edan.aprobaciones_edan
    ADD CONSTRAINT aprobaciones_edan_pkey PRIMARY KEY (id_aprobacion);


--
-- Name: tipo_evento catalogo_tipo_evento_nombre_key; Type: CONSTRAINT; Schema: edan; Owner: sinagersat
--

ALTER TABLE ONLY edan.tipo_evento
    ADD CONSTRAINT catalogo_tipo_evento_nombre_key UNIQUE (nombre);


--
-- Name: tipo_evento catalogo_tipo_evento_pkey; Type: CONSTRAINT; Schema: edan; Owner: sinagersat
--

ALTER TABLE ONLY edan.tipo_evento
    ADD CONSTRAINT catalogo_tipo_evento_pkey PRIMARY KEY (id_tipo_evento);


--
-- Name: edan_importacion_log edan_importacion_log_pkey; Type: CONSTRAINT; Schema: edan; Owner: sinagersat
--

ALTER TABLE ONLY edan.edan_importacion_log
    ADD CONSTRAINT edan_importacion_log_pkey PRIMARY KEY (id_importacion);


--
-- Name: edan_localidades_danos_agricultura edan_localidades_danos_agricultura_pkey; Type: CONSTRAINT; Schema: edan; Owner: sinagersat
--

ALTER TABLE ONLY edan.edan_localidades_danos_agricultura
    ADD CONSTRAINT edan_localidades_danos_agricultura_pkey PRIMARY KEY (id_dano_agricultura);


--
-- Name: edan_localidades_danos_infra_publica edan_localidades_danos_infra_publica_pkey; Type: CONSTRAINT; Schema: edan; Owner: sinagersat
--

ALTER TABLE ONLY edan.edan_localidades_danos_infra_publica
    ADD CONSTRAINT edan_localidades_danos_infra_publica_pkey PRIMARY KEY (id_dano_infra);


--
-- Name: edan_localidades_danos_pecuario edan_localidades_danos_pecuario_pkey; Type: CONSTRAINT; Schema: edan; Owner: sinagersat
--

ALTER TABLE ONLY edan.edan_localidades_danos_pecuario
    ADD CONSTRAINT edan_localidades_danos_pecuario_pkey PRIMARY KEY (id_dano_pecuario);


--
-- Name: edan_localidades_danos_viales edan_localidades_danos_viales_pkey; Type: CONSTRAINT; Schema: edan; Owner: sinagersat
--

ALTER TABLE ONLY edan.edan_localidades_danos_viales
    ADD CONSTRAINT edan_localidades_danos_viales_pkey PRIMARY KEY (id_dano_vial);


--
-- Name: edan_localidades_danos_vivienda edan_localidades_danos_vivienda_pkey; Type: CONSTRAINT; Schema: edan; Owner: sinagersat
--

ALTER TABLE ONLY edan.edan_localidades_danos_vivienda
    ADD CONSTRAINT edan_localidades_danos_vivienda_pkey PRIMARY KEY (id_dano_vivienda);


--
-- Name: edan_localidades_estado edan_localidades_estado_nombre_key; Type: CONSTRAINT; Schema: edan; Owner: sinagersat
--

ALTER TABLE ONLY edan.edan_localidades_estado
    ADD CONSTRAINT edan_localidades_estado_nombre_key UNIQUE (nombre);


--
-- Name: edan_localidades_estado edan_localidades_estado_pkey; Type: CONSTRAINT; Schema: edan; Owner: sinagersat
--

ALTER TABLE ONLY edan.edan_localidades_estado
    ADD CONSTRAINT edan_localidades_estado_pkey PRIMARY KEY (id_edan_localidad_estado);


--
-- Name: edan_localidades_impacto_poblacion edan_localidades_impacto_poblacion_pkey; Type: CONSTRAINT; Schema: edan; Owner: sinagersat
--

ALTER TABLE ONLY edan.edan_localidades_impacto_poblacion
    ADD CONSTRAINT edan_localidades_impacto_poblacion_pkey PRIMARY KEY (id_impacto_poblacion);


--
-- Name: edan_localidades_infra_productiva edan_localidades_infra_productiva_pkey; Type: CONSTRAINT; Schema: edan; Owner: sinagersat
--

ALTER TABLE ONLY edan.edan_localidades_infra_productiva
    ADD CONSTRAINT edan_localidades_infra_productiva_pkey PRIMARY KEY (id_infra_productiva);


--
-- Name: edan_localidades_necesidades_humanitarias edan_localidades_necesidades_humanitarias_pkey; Type: CONSTRAINT; Schema: edan; Owner: sinagersat
--

ALTER TABLE ONLY edan.edan_localidades_necesidades_humanitarias
    ADD CONSTRAINT edan_localidades_necesidades_humanitarias_pkey PRIMARY KEY (id_edan_localidad);


--
-- Name: edan_localidades edan_localidades_pkey; Type: CONSTRAINT; Schema: edan; Owner: sinagersat
--

ALTER TABLE ONLY edan.edan_localidades
    ADD CONSTRAINT edan_localidades_pkey PRIMARY KEY (id_edan_localidad);


--
-- Name: edan_localidades_primera_respuesta edan_localidades_primera_respuesta_pkey; Type: CONSTRAINT; Schema: edan; Owner: sinagersat
--

ALTER TABLE ONLY edan.edan_localidades_primera_respuesta
    ADD CONSTRAINT edan_localidades_primera_respuesta_pkey PRIMARY KEY (id_edan_localidad);


--
-- Name: edan_localidades_proteccion edan_localidades_proteccion_pkey; Type: CONSTRAINT; Schema: edan; Owner: sinagersat
--

ALTER TABLE ONLY edan.edan_localidades_proteccion
    ADD CONSTRAINT edan_localidades_proteccion_pkey PRIMARY KEY (id_grupo_vulnerable);


--
-- Name: edan_localidades_salud_establecimientos edan_localidades_salud_establecimientos_pkey; Type: CONSTRAINT; Schema: edan; Owner: sinagersat
--

ALTER TABLE ONLY edan.edan_localidades_salud_establecimientos
    ADD CONSTRAINT edan_localidades_salud_establecimientos_pkey PRIMARY KEY (id_establecimiento_salud);


--
-- Name: edan_localidades_salud_necesidades edan_localidades_salud_necesidades_pkey; Type: CONSTRAINT; Schema: edan; Owner: sinagersat
--

ALTER TABLE ONLY edan.edan_localidades_salud_necesidades
    ADD CONSTRAINT edan_localidades_salud_necesidades_pkey PRIMARY KEY (id_edan_localidad);


--
-- Name: edan_localidades_servicios_basicos edan_localidades_servicios_basicos_pkey; Type: CONSTRAINT; Schema: edan; Owner: sinagersat
--

ALTER TABLE ONLY edan.edan_localidades_servicios_basicos
    ADD CONSTRAINT edan_localidades_servicios_basicos_pkey PRIMARY KEY (id_servicio_basico);


--
-- Name: edan_localidades_unidades_educativas edan_localidades_unidades_educativas_pkey; Type: CONSTRAINT; Schema: edan; Owner: sinagersat
--

ALTER TABLE ONLY edan.edan_localidades_unidades_educativas
    ADD CONSTRAINT edan_localidades_unidades_educativas_pkey PRIMARY KEY (id_unidad_educativa);


--
-- Name: edan edan_pkey; Type: CONSTRAINT; Schema: edan; Owner: sinagersat
--

ALTER TABLE ONLY edan.edan
    ADD CONSTRAINT edan_pkey PRIMARY KEY (id_edan);


--
-- Name: estado_edan estado_edan_nombre_key; Type: CONSTRAINT; Schema: edan; Owner: sinagersat
--

ALTER TABLE ONLY edan.estado_edan
    ADD CONSTRAINT estado_edan_nombre_key UNIQUE (nombre);


--
-- Name: estado_edan estado_edan_pkey; Type: CONSTRAINT; Schema: edan; Owner: sinagersat
--

ALTER TABLE ONLY edan.estado_edan
    ADD CONSTRAINT estado_edan_pkey PRIMARY KEY (id_estado);


--
-- Name: grupo_etario grupo_etario_codigo_key; Type: CONSTRAINT; Schema: edan; Owner: sinagersat
--

ALTER TABLE ONLY edan.grupo_etario
    ADD CONSTRAINT grupo_etario_codigo_key UNIQUE (codigo);


--
-- Name: grupo_etario grupo_etario_nombre_key; Type: CONSTRAINT; Schema: edan; Owner: sinagersat
--

ALTER TABLE ONLY edan.grupo_etario
    ADD CONSTRAINT grupo_etario_nombre_key UNIQUE (nombre);


--
-- Name: grupo_etario grupo_etario_pkey; Type: CONSTRAINT; Schema: edan; Owner: sinagersat
--

ALTER TABLE ONLY edan.grupo_etario
    ADD CONSTRAINT grupo_etario_pkey PRIMARY KEY (id_grupo_etario);


--
-- Name: grupo_vulnerable grupo_vulnerable_codigo_key; Type: CONSTRAINT; Schema: edan; Owner: sinagersat
--

ALTER TABLE ONLY edan.grupo_vulnerable
    ADD CONSTRAINT grupo_vulnerable_codigo_key UNIQUE (codigo);


--
-- Name: grupo_vulnerable grupo_vulnerable_pkey; Type: CONSTRAINT; Schema: edan; Owner: sinagersat
--

ALTER TABLE ONLY edan.grupo_vulnerable
    ADD CONSTRAINT grupo_vulnerable_pkey PRIMARY KEY (id_grupo_vulnerable);


--
-- Name: tipo_localidad tipo_localidad_nombre_key; Type: CONSTRAINT; Schema: edan; Owner: sinagersat
--

ALTER TABLE ONLY edan.tipo_localidad
    ADD CONSTRAINT tipo_localidad_nombre_key UNIQUE (nombre);


--
-- Name: tipo_localidad tipo_localidad_pkey; Type: CONSTRAINT; Schema: edan; Owner: sinagersat
--

ALTER TABLE ONLY edan.tipo_localidad
    ADD CONSTRAINT tipo_localidad_pkey PRIMARY KEY (id_tipo_localidad);


--
-- Name: edan_id_local_key; Type: INDEX; Schema: edan; Owner: sinagersat
--

CREATE UNIQUE INDEX edan_id_local_key ON edan.edan USING btree (id_local) WHERE (id_local IS NOT NULL);


--
-- Name: edan_localidades_id_local_key; Type: INDEX; Schema: edan; Owner: sinagersat
--

CREATE UNIQUE INDEX edan_localidades_id_local_key ON edan.edan_localidades USING btree (id_local) WHERE (id_local IS NOT NULL);


--
-- Name: edan_origen_id_key; Type: INDEX; Schema: edan; Owner: sinagersat
--

CREATE UNIQUE INDEX edan_origen_id_key ON edan.edan USING btree (origen_id) WHERE (origen_id IS NOT NULL);


--
-- Name: idx_edan_agricultura_cultivo; Type: INDEX; Schema: edan; Owner: sinagersat
--

CREATE INDEX idx_edan_agricultura_cultivo ON edan.edan_localidades_danos_agricultura USING btree (id_cultivo);


--
-- Name: idx_edan_agricultura_localidad; Type: INDEX; Schema: edan; Owner: sinagersat
--

CREATE INDEX idx_edan_agricultura_localidad ON edan.edan_localidades_danos_agricultura USING btree (id_edan_localidad);


--
-- Name: idx_edan_dep; Type: INDEX; Schema: edan; Owner: sinagersat
--

CREATE INDEX idx_edan_dep ON edan.edan USING btree (id_departamento);


--
-- Name: idx_edan_educacion_localidad; Type: INDEX; Schema: edan; Owner: sinagersat
--

CREATE INDEX idx_edan_educacion_localidad ON edan.edan_localidades_unidades_educativas USING btree (id_edan_localidad);


--
-- Name: idx_edan_fecha_creacion; Type: INDEX; Schema: edan; Owner: sinagersat
--

CREATE INDEX idx_edan_fecha_creacion ON edan.edan USING btree (fecha_creacion DESC);


--
-- Name: idx_edan_fecha_evento; Type: INDEX; Schema: edan; Owner: sinagersat
--

CREATE INDEX idx_edan_fecha_evento ON edan.edan USING btree (fecha_evento);


--
-- Name: idx_edan_impacto_poblacion_localidad; Type: INDEX; Schema: edan; Owner: sinagersat
--

CREATE INDEX idx_edan_impacto_poblacion_localidad ON edan.edan_localidades_impacto_poblacion USING btree (id_edan_localidad);


--
-- Name: idx_edan_infra_prod_localidad; Type: INDEX; Schema: edan; Owner: sinagersat
--

CREATE INDEX idx_edan_infra_prod_localidad ON edan.edan_localidades_infra_productiva USING btree (id_edan_localidad);


--
-- Name: idx_edan_infra_publica_local; Type: INDEX; Schema: edan; Owner: sinagersat
--

CREATE INDEX idx_edan_infra_publica_local ON edan.edan_localidades_danos_infra_publica USING btree (id_edan_localidad);


--
-- Name: idx_edan_localidades_consolidar; Type: INDEX; Schema: edan; Owner: sinagersat
--

CREATE INDEX idx_edan_localidades_consolidar ON edan.edan_localidades USING btree (id_municipio, id_tipo_evento, id_edan_localidad_estado);


--
-- Name: idx_edan_localidades_dep; Type: INDEX; Schema: edan; Owner: sinagersat
--

CREATE INDEX idx_edan_localidades_dep ON edan.edan_localidades USING btree (id_departamento);


--
-- Name: idx_edan_localidades_edan; Type: INDEX; Schema: edan; Owner: sinagersat
--

CREATE INDEX idx_edan_localidades_edan ON edan.edan_localidades USING btree (id_edan);


--
-- Name: idx_edan_localidades_estado; Type: INDEX; Schema: edan; Owner: sinagersat
--

CREATE INDEX idx_edan_localidades_estado ON edan.edan_localidades USING btree (id_edan_localidad_estado);


--
-- Name: idx_edan_localidades_evento; Type: INDEX; Schema: edan; Owner: sinagersat
--

CREATE INDEX idx_edan_localidades_evento ON edan.edan_localidades USING btree (id_tipo_evento);


--
-- Name: idx_edan_localidades_imp; Type: INDEX; Schema: edan; Owner: sinagersat
--

CREATE INDEX idx_edan_localidades_imp ON edan.edan_localidades USING btree (imp_poblacion, imp_salud, imp_infraestructura);


--
-- Name: idx_edan_localidades_mun; Type: INDEX; Schema: edan; Owner: sinagersat
--

CREATE INDEX idx_edan_localidades_mun ON edan.edan_localidades USING btree (id_municipio);


--
-- Name: idx_edan_localidades_origen_id; Type: INDEX; Schema: edan; Owner: sinagersat
--

CREATE INDEX idx_edan_localidades_origen_id ON edan.edan_localidades USING btree (origen_id);


--
-- Name: idx_edan_localidades_procedencia; Type: INDEX; Schema: edan; Owner: sinagersat
--

CREATE INDEX idx_edan_localidades_procedencia ON edan.edan_localidades USING btree (procedencia);


--
-- Name: idx_edan_localidades_prov; Type: INDEX; Schema: edan; Owner: sinagersat
--

CREATE INDEX idx_edan_localidades_prov ON edan.edan_localidades USING btree (id_provincia);


--
-- Name: idx_edan_localidades_sync_pull; Type: INDEX; Schema: edan; Owner: sinagersat
--

CREATE INDEX idx_edan_localidades_sync_pull ON edan.edan_localidades USING btree (id_usuario, fecha_modificacion);


--
-- Name: idx_edan_localidades_tipo; Type: INDEX; Schema: edan; Owner: sinagersat
--

CREATE INDEX idx_edan_localidades_tipo ON edan.edan_localidades USING btree (id_tipo_localidad);


--
-- Name: idx_edan_mun; Type: INDEX; Schema: edan; Owner: sinagersat
--

CREATE INDEX idx_edan_mun ON edan.edan USING btree (id_municipio);


--
-- Name: idx_edan_municipio2; Type: INDEX; Schema: edan; Owner: sinagersat
--

CREATE INDEX idx_edan_municipio2 ON edan.edan USING btree (id_municipio);


--
-- Name: idx_edan_origen_id; Type: INDEX; Schema: edan; Owner: sinagersat
--

CREATE INDEX idx_edan_origen_id ON edan.edan USING btree (origen_id);


--
-- Name: idx_edan_pecuario_especie; Type: INDEX; Schema: edan; Owner: sinagersat
--

CREATE INDEX idx_edan_pecuario_especie ON edan.edan_localidades_danos_pecuario USING btree (id_especie);


--
-- Name: idx_edan_pecuario_localidad; Type: INDEX; Schema: edan; Owner: sinagersat
--

CREATE INDEX idx_edan_pecuario_localidad ON edan.edan_localidades_danos_pecuario USING btree (id_edan_localidad);


--
-- Name: idx_edan_procedencia; Type: INDEX; Schema: edan; Owner: sinagersat
--

CREATE INDEX idx_edan_procedencia ON edan.edan USING btree (procedencia);


--
-- Name: idx_edan_proteccion_grupo_fk; Type: INDEX; Schema: edan; Owner: sinagersat
--

CREATE INDEX idx_edan_proteccion_grupo_fk ON edan.edan_localidades_proteccion USING btree (id_grupo_vulnerable_catalogo);


--
-- Name: idx_edan_proteccion_local; Type: INDEX; Schema: edan; Owner: sinagersat
--

CREATE INDEX idx_edan_proteccion_local ON edan.edan_localidades_proteccion USING btree (id_edan_localidad);


--
-- Name: idx_edan_provincia; Type: INDEX; Schema: edan; Owner: sinagersat
--

CREATE INDEX idx_edan_provincia ON edan.edan USING btree (id_provincia);


--
-- Name: idx_edan_salud_localidad; Type: INDEX; Schema: edan; Owner: sinagersat
--

CREATE INDEX idx_edan_salud_localidad ON edan.edan_localidades_salud_establecimientos USING btree (id_edan_localidad);


--
-- Name: idx_edan_servicio_localidad; Type: INDEX; Schema: edan; Owner: sinagersat
--

CREATE INDEX idx_edan_servicio_localidad ON edan.edan_localidades_servicios_basicos USING btree (id_edan_localidad);


--
-- Name: idx_edan_sync_pull; Type: INDEX; Schema: edan; Owner: sinagersat
--

CREATE INDEX idx_edan_sync_pull ON edan.edan USING btree (id_usuario_ugr, fecha_modificacion);


--
-- Name: idx_edan_tipo_evento2; Type: INDEX; Schema: edan; Owner: sinagersat
--

CREATE INDEX idx_edan_tipo_evento2 ON edan.edan USING btree (id_tipo_evento);


--
-- Name: idx_edan_usuario_alcalde; Type: INDEX; Schema: edan; Owner: sinagersat
--

CREATE INDEX idx_edan_usuario_alcalde ON edan.edan USING btree (id_usuario_alcalde);


--
-- Name: idx_edan_usuario_ugr; Type: INDEX; Schema: edan; Owner: sinagersat
--

CREATE INDEX idx_edan_usuario_ugr ON edan.edan USING btree (id_usuario_ugr);


--
-- Name: idx_edan_vial_localidad; Type: INDEX; Schema: edan; Owner: sinagersat
--

CREATE INDEX idx_edan_vial_localidad ON edan.edan_localidades_danos_viales USING btree (id_edan_localidad);


--
-- Name: idx_edan_vivienda_localidad; Type: INDEX; Schema: edan; Owner: sinagersat
--

CREATE INDEX idx_edan_vivienda_localidad ON edan.edan_localidades_danos_vivienda USING btree (id_edan_localidad);


--
-- Name: idx_grupo_etario_activo; Type: INDEX; Schema: edan; Owner: sinagersat
--

CREATE INDEX idx_grupo_etario_activo ON edan.grupo_etario USING btree (activo, orden);


--
-- Name: idx_grupo_vulnerable_activo; Type: INDEX; Schema: edan; Owner: sinagersat
--

CREATE INDEX idx_grupo_vulnerable_activo ON edan.grupo_vulnerable USING btree (activo, orden);


--
-- Name: idx_seccion_danos_agricultura; Type: INDEX; Schema: edan; Owner: sinagersat
--

CREATE UNIQUE INDEX idx_seccion_danos_agricultura ON edan.edan_localidades_danos_agricultura USING btree (id_seccion);


--
-- Name: idx_seccion_danos_infra_publica; Type: INDEX; Schema: edan; Owner: sinagersat
--

CREATE UNIQUE INDEX idx_seccion_danos_infra_publica ON edan.edan_localidades_danos_infra_publica USING btree (id_seccion);


--
-- Name: idx_seccion_danos_pecuario; Type: INDEX; Schema: edan; Owner: sinagersat
--

CREATE UNIQUE INDEX idx_seccion_danos_pecuario ON edan.edan_localidades_danos_pecuario USING btree (id_seccion);


--
-- Name: idx_seccion_danos_viales; Type: INDEX; Schema: edan; Owner: sinagersat
--

CREATE UNIQUE INDEX idx_seccion_danos_viales ON edan.edan_localidades_danos_viales USING btree (id_seccion);


--
-- Name: idx_seccion_danos_vivienda; Type: INDEX; Schema: edan; Owner: sinagersat
--

CREATE UNIQUE INDEX idx_seccion_danos_vivienda ON edan.edan_localidades_danos_vivienda USING btree (id_seccion);


--
-- Name: idx_seccion_impacto_poblacion; Type: INDEX; Schema: edan; Owner: sinagersat
--

CREATE UNIQUE INDEX idx_seccion_impacto_poblacion ON edan.edan_localidades_impacto_poblacion USING btree (id_seccion);


--
-- Name: idx_seccion_infra_productiva; Type: INDEX; Schema: edan; Owner: sinagersat
--

CREATE UNIQUE INDEX idx_seccion_infra_productiva ON edan.edan_localidades_infra_productiva USING btree (id_seccion);


--
-- Name: idx_seccion_necesidades_humanitarias; Type: INDEX; Schema: edan; Owner: sinagersat
--

CREATE UNIQUE INDEX idx_seccion_necesidades_humanitarias ON edan.edan_localidades_necesidades_humanitarias USING btree (id_seccion);


--
-- Name: idx_seccion_primera_respuesta; Type: INDEX; Schema: edan; Owner: sinagersat
--

CREATE UNIQUE INDEX idx_seccion_primera_respuesta ON edan.edan_localidades_primera_respuesta USING btree (id_seccion);


--
-- Name: idx_seccion_proteccion; Type: INDEX; Schema: edan; Owner: sinagersat
--

CREATE UNIQUE INDEX idx_seccion_proteccion ON edan.edan_localidades_proteccion USING btree (id_seccion);


--
-- Name: idx_seccion_salud_establecimientos; Type: INDEX; Schema: edan; Owner: sinagersat
--

CREATE UNIQUE INDEX idx_seccion_salud_establecimientos ON edan.edan_localidades_salud_establecimientos USING btree (id_seccion);


--
-- Name: idx_seccion_salud_necesidades; Type: INDEX; Schema: edan; Owner: sinagersat
--

CREATE UNIQUE INDEX idx_seccion_salud_necesidades ON edan.edan_localidades_salud_necesidades USING btree (id_seccion);


--
-- Name: idx_seccion_servicios_basicos; Type: INDEX; Schema: edan; Owner: sinagersat
--

CREATE UNIQUE INDEX idx_seccion_servicios_basicos ON edan.edan_localidades_servicios_basicos USING btree (id_seccion);


--
-- Name: idx_seccion_unidades_educativas; Type: INDEX; Schema: edan; Owner: sinagersat
--

CREATE UNIQUE INDEX idx_seccion_unidades_educativas ON edan.edan_localidades_unidades_educativas USING btree (id_seccion);


--
-- Name: edan trg_edan_crear_aprobaciones; Type: TRIGGER; Schema: edan; Owner: sinagersat
--

CREATE TRIGGER trg_edan_crear_aprobaciones AFTER INSERT ON edan.edan FOR EACH ROW EXECUTE FUNCTION edan.fn_crear_aprobaciones_edan();


--
-- Name: aprobaciones_edan aprobaciones_edan_id_edan_fkey; Type: FK CONSTRAINT; Schema: edan; Owner: sinagersat
--

ALTER TABLE ONLY edan.aprobaciones_edan
    ADD CONSTRAINT aprobaciones_edan_id_edan_fkey FOREIGN KEY (id_edan) REFERENCES edan.edan(id_edan) ON DELETE CASCADE;


--
-- Name: aprobaciones_edan aprobaciones_edan_id_usuario_aprobacion_fkey; Type: FK CONSTRAINT; Schema: edan; Owner: sinagersat
--

ALTER TABLE ONLY edan.aprobaciones_edan
    ADD CONSTRAINT aprobaciones_edan_id_usuario_aprobacion_fkey FOREIGN KEY (id_usuario_aprobacion) REFERENCES usuarios.usuario(id_usuario);


--
-- Name: aprobaciones_edan aprobaciones_edan_id_usuario_devolucion_fkey; Type: FK CONSTRAINT; Schema: edan; Owner: sinagersat
--

ALTER TABLE ONLY edan.aprobaciones_edan
    ADD CONSTRAINT aprobaciones_edan_id_usuario_devolucion_fkey FOREIGN KEY (id_usuario_devolucion) REFERENCES usuarios.usuario(id_usuario);


--
-- Name: aprobaciones_edan aprobaciones_edan_por_fkey; Type: FK CONSTRAINT; Schema: edan; Owner: sinagersat
--

ALTER TABLE ONLY edan.aprobaciones_edan
    ADD CONSTRAINT aprobaciones_edan_por_fkey FOREIGN KEY (id_usuario_ultima_accion) REFERENCES usuarios.usuario(id_usuario);


--
-- Name: edan edan_id_estado_fkey; Type: FK CONSTRAINT; Schema: edan; Owner: sinagersat
--

ALTER TABLE ONLY edan.edan
    ADD CONSTRAINT edan_id_estado_fkey FOREIGN KEY (id_estado) REFERENCES edan.estado_edan(id_estado);


--
-- Name: edan edan_id_importacion_fk; Type: FK CONSTRAINT; Schema: edan; Owner: sinagersat
--

ALTER TABLE ONLY edan.edan
    ADD CONSTRAINT edan_id_importacion_fk FOREIGN KEY (id_importacion) REFERENCES edan.edan_importacion_log(id_importacion) ON DELETE SET NULL;


--
-- Name: edan edan_id_provincia_fkey; Type: FK CONSTRAINT; Schema: edan; Owner: sinagersat
--

ALTER TABLE ONLY edan.edan
    ADD CONSTRAINT edan_id_provincia_fkey FOREIGN KEY (id_provincia) REFERENCES shared.provincia(id);


--
-- Name: edan edan_id_tipo_evento_fkey; Type: FK CONSTRAINT; Schema: edan; Owner: sinagersat
--

ALTER TABLE ONLY edan.edan
    ADD CONSTRAINT edan_id_tipo_evento_fkey FOREIGN KEY (id_tipo_evento) REFERENCES edan.tipo_evento(id_tipo_evento);


--
-- Name: edan edan_id_usuario_alcalde_fkey; Type: FK CONSTRAINT; Schema: edan; Owner: sinagersat
--

ALTER TABLE ONLY edan.edan
    ADD CONSTRAINT edan_id_usuario_alcalde_fkey FOREIGN KEY (id_usuario_alcalde) REFERENCES usuarios.usuario(id_usuario) ON DELETE SET NULL;


--
-- Name: edan edan_id_usuario_ugr_fkey; Type: FK CONSTRAINT; Schema: edan; Owner: sinagersat
--

ALTER TABLE ONLY edan.edan
    ADD CONSTRAINT edan_id_usuario_ugr_fkey FOREIGN KEY (id_usuario_ugr) REFERENCES usuarios.usuario(id_usuario) ON DELETE SET NULL;


--
-- Name: edan_importacion_log edan_importacion_log_id_usuario_fkey; Type: FK CONSTRAINT; Schema: edan; Owner: sinagersat
--

ALTER TABLE ONLY edan.edan_importacion_log
    ADD CONSTRAINT edan_importacion_log_id_usuario_fkey FOREIGN KEY (id_usuario) REFERENCES usuarios.usuario(id_usuario) ON DELETE SET NULL;


--
-- Name: edan_localidades_danos_agricultura edan_localidades_danos_agricultura_id_cultivo_fkey; Type: FK CONSTRAINT; Schema: edan; Owner: sinagersat
--

ALTER TABLE ONLY edan.edan_localidades_danos_agricultura
    ADD CONSTRAINT edan_localidades_danos_agricultura_id_cultivo_fkey FOREIGN KEY (id_cultivo) REFERENCES shared.cultivo(id);


--
-- Name: edan_localidades_danos_agricultura edan_localidades_danos_agricultura_id_edan_localidad_fkey; Type: FK CONSTRAINT; Schema: edan; Owner: sinagersat
--

ALTER TABLE ONLY edan.edan_localidades_danos_agricultura
    ADD CONSTRAINT edan_localidades_danos_agricultura_id_edan_localidad_fkey FOREIGN KEY (id_edan_localidad) REFERENCES edan.edan_localidades(id_edan_localidad) ON DELETE CASCADE;


--
-- Name: edan_localidades_danos_infra_publica edan_localidades_danos_infra_publica_id_edan_localidad_fkey; Type: FK CONSTRAINT; Schema: edan; Owner: sinagersat
--

ALTER TABLE ONLY edan.edan_localidades_danos_infra_publica
    ADD CONSTRAINT edan_localidades_danos_infra_publica_id_edan_localidad_fkey FOREIGN KEY (id_edan_localidad) REFERENCES edan.edan_localidades(id_edan_localidad) ON DELETE CASCADE;


--
-- Name: edan_localidades_danos_pecuario edan_localidades_danos_pecuario_id_edan_localidad_fkey; Type: FK CONSTRAINT; Schema: edan; Owner: sinagersat
--

ALTER TABLE ONLY edan.edan_localidades_danos_pecuario
    ADD CONSTRAINT edan_localidades_danos_pecuario_id_edan_localidad_fkey FOREIGN KEY (id_edan_localidad) REFERENCES edan.edan_localidades(id_edan_localidad) ON DELETE CASCADE;


--
-- Name: edan_localidades_danos_pecuario edan_localidades_danos_pecuario_id_especie_fkey; Type: FK CONSTRAINT; Schema: edan; Owner: sinagersat
--

ALTER TABLE ONLY edan.edan_localidades_danos_pecuario
    ADD CONSTRAINT edan_localidades_danos_pecuario_id_especie_fkey FOREIGN KEY (id_especie) REFERENCES shared.pecuario(id);


--
-- Name: edan_localidades_danos_viales edan_localidades_danos_viales_id_edan_localidad_fkey; Type: FK CONSTRAINT; Schema: edan; Owner: sinagersat
--

ALTER TABLE ONLY edan.edan_localidades_danos_viales
    ADD CONSTRAINT edan_localidades_danos_viales_id_edan_localidad_fkey FOREIGN KEY (id_edan_localidad) REFERENCES edan.edan_localidades(id_edan_localidad) ON DELETE CASCADE;


--
-- Name: edan_localidades_danos_vivienda edan_localidades_danos_vivienda_id_edan_localidad_fkey; Type: FK CONSTRAINT; Schema: edan; Owner: sinagersat
--

ALTER TABLE ONLY edan.edan_localidades_danos_vivienda
    ADD CONSTRAINT edan_localidades_danos_vivienda_id_edan_localidad_fkey FOREIGN KEY (id_edan_localidad) REFERENCES edan.edan_localidades(id_edan_localidad) ON DELETE CASCADE;


--
-- Name: edan_localidades edan_localidades_id_departamento_fkey; Type: FK CONSTRAINT; Schema: edan; Owner: sinagersat
--

ALTER TABLE ONLY edan.edan_localidades
    ADD CONSTRAINT edan_localidades_id_departamento_fkey FOREIGN KEY (id_departamento) REFERENCES shared.departamento(id) ON DELETE SET NULL;


--
-- Name: edan_localidades edan_localidades_id_edan_fkey; Type: FK CONSTRAINT; Schema: edan; Owner: sinagersat
--

ALTER TABLE ONLY edan.edan_localidades
    ADD CONSTRAINT edan_localidades_id_edan_fkey FOREIGN KEY (id_edan) REFERENCES edan.edan(id_edan) ON DELETE SET NULL;


--
-- Name: edan_localidades edan_localidades_id_edan_localidad_estado_fkey; Type: FK CONSTRAINT; Schema: edan; Owner: sinagersat
--

ALTER TABLE ONLY edan.edan_localidades
    ADD CONSTRAINT edan_localidades_id_edan_localidad_estado_fkey FOREIGN KEY (id_edan_localidad_estado) REFERENCES edan.edan_localidades_estado(id_edan_localidad_estado) ON DELETE SET NULL;


--
-- Name: edan_localidades edan_localidades_id_importacion_fk; Type: FK CONSTRAINT; Schema: edan; Owner: sinagersat
--

ALTER TABLE ONLY edan.edan_localidades
    ADD CONSTRAINT edan_localidades_id_importacion_fk FOREIGN KEY (id_importacion) REFERENCES edan.edan_importacion_log(id_importacion) ON DELETE SET NULL;


--
-- Name: edan_localidades edan_localidades_id_municipio_fkey; Type: FK CONSTRAINT; Schema: edan; Owner: sinagersat
--

ALTER TABLE ONLY edan.edan_localidades
    ADD CONSTRAINT edan_localidades_id_municipio_fkey FOREIGN KEY (id_municipio) REFERENCES shared.municipio(id) ON DELETE SET NULL;


--
-- Name: edan_localidades edan_localidades_id_provincia_fkey; Type: FK CONSTRAINT; Schema: edan; Owner: sinagersat
--

ALTER TABLE ONLY edan.edan_localidades
    ADD CONSTRAINT edan_localidades_id_provincia_fkey FOREIGN KEY (id_provincia) REFERENCES shared.provincia(id) ON DELETE SET NULL;


--
-- Name: edan_localidades edan_localidades_id_tipo_evento_fkey; Type: FK CONSTRAINT; Schema: edan; Owner: sinagersat
--

ALTER TABLE ONLY edan.edan_localidades
    ADD CONSTRAINT edan_localidades_id_tipo_evento_fkey FOREIGN KEY (id_tipo_evento) REFERENCES edan.tipo_evento(id_tipo_evento) ON DELETE SET NULL;


--
-- Name: edan_localidades edan_localidades_id_tipo_localidad_fkey; Type: FK CONSTRAINT; Schema: edan; Owner: sinagersat
--

ALTER TABLE ONLY edan.edan_localidades
    ADD CONSTRAINT edan_localidades_id_tipo_localidad_fkey FOREIGN KEY (id_tipo_localidad) REFERENCES edan.tipo_localidad(id_tipo_localidad) ON DELETE SET NULL;


--
-- Name: edan_localidades edan_localidades_id_usuario_fkey; Type: FK CONSTRAINT; Schema: edan; Owner: sinagersat
--

ALTER TABLE ONLY edan.edan_localidades
    ADD CONSTRAINT edan_localidades_id_usuario_fkey FOREIGN KEY (id_usuario) REFERENCES usuarios.usuario(id_usuario) ON DELETE SET NULL;


--
-- Name: edan_localidades_impacto_poblacion edan_localidades_impacto_poblacion_id_edan_localidad_fkey; Type: FK CONSTRAINT; Schema: edan; Owner: sinagersat
--

ALTER TABLE ONLY edan.edan_localidades_impacto_poblacion
    ADD CONSTRAINT edan_localidades_impacto_poblacion_id_edan_localidad_fkey FOREIGN KEY (id_edan_localidad) REFERENCES edan.edan_localidades(id_edan_localidad) ON DELETE CASCADE;


--
-- Name: edan_localidades_infra_productiva edan_localidades_infra_productiva_id_edan_localidad_fkey; Type: FK CONSTRAINT; Schema: edan; Owner: sinagersat
--

ALTER TABLE ONLY edan.edan_localidades_infra_productiva
    ADD CONSTRAINT edan_localidades_infra_productiva_id_edan_localidad_fkey FOREIGN KEY (id_edan_localidad) REFERENCES edan.edan_localidades(id_edan_localidad) ON DELETE CASCADE;


--
-- Name: edan_localidades_necesidades_humanitarias edan_localidades_necesidades_humanitaria_id_edan_localidad_fkey; Type: FK CONSTRAINT; Schema: edan; Owner: sinagersat
--

ALTER TABLE ONLY edan.edan_localidades_necesidades_humanitarias
    ADD CONSTRAINT edan_localidades_necesidades_humanitaria_id_edan_localidad_fkey FOREIGN KEY (id_edan_localidad) REFERENCES edan.edan_localidades(id_edan_localidad) ON DELETE CASCADE;


--
-- Name: edan_localidades_primera_respuesta edan_localidades_primera_respuesta_id_edan_localidad_fkey; Type: FK CONSTRAINT; Schema: edan; Owner: sinagersat
--

ALTER TABLE ONLY edan.edan_localidades_primera_respuesta
    ADD CONSTRAINT edan_localidades_primera_respuesta_id_edan_localidad_fkey FOREIGN KEY (id_edan_localidad) REFERENCES edan.edan_localidades(id_edan_localidad) ON DELETE CASCADE;


--
-- Name: edan_localidades_proteccion edan_localidades_proteccion_id_edan_localidad_fkey; Type: FK CONSTRAINT; Schema: edan; Owner: sinagersat
--

ALTER TABLE ONLY edan.edan_localidades_proteccion
    ADD CONSTRAINT edan_localidades_proteccion_id_edan_localidad_fkey FOREIGN KEY (id_edan_localidad) REFERENCES edan.edan_localidades(id_edan_localidad) ON DELETE CASCADE;


--
-- Name: edan_localidades_proteccion edan_localidades_proteccion_id_grupo_vulnerable_catalogo_fkey; Type: FK CONSTRAINT; Schema: edan; Owner: sinagersat
--

ALTER TABLE ONLY edan.edan_localidades_proteccion
    ADD CONSTRAINT edan_localidades_proteccion_id_grupo_vulnerable_catalogo_fkey FOREIGN KEY (id_grupo_vulnerable_catalogo) REFERENCES edan.grupo_vulnerable(id_grupo_vulnerable) ON DELETE RESTRICT;


--
-- Name: edan_localidades_salud_establecimientos edan_localidades_salud_establecimientos_id_edan_localidad_fkey; Type: FK CONSTRAINT; Schema: edan; Owner: sinagersat
--

ALTER TABLE ONLY edan.edan_localidades_salud_establecimientos
    ADD CONSTRAINT edan_localidades_salud_establecimientos_id_edan_localidad_fkey FOREIGN KEY (id_edan_localidad) REFERENCES edan.edan_localidades(id_edan_localidad) ON DELETE CASCADE;


--
-- Name: edan_localidades_salud_necesidades edan_localidades_salud_necesidades_id_edan_localidad_fkey; Type: FK CONSTRAINT; Schema: edan; Owner: sinagersat
--

ALTER TABLE ONLY edan.edan_localidades_salud_necesidades
    ADD CONSTRAINT edan_localidades_salud_necesidades_id_edan_localidad_fkey FOREIGN KEY (id_edan_localidad) REFERENCES edan.edan_localidades(id_edan_localidad) ON DELETE CASCADE;


--
-- Name: edan_localidades_servicios_basicos edan_localidades_servicios_basicos_id_edan_localidad_fkey; Type: FK CONSTRAINT; Schema: edan; Owner: sinagersat
--

ALTER TABLE ONLY edan.edan_localidades_servicios_basicos
    ADD CONSTRAINT edan_localidades_servicios_basicos_id_edan_localidad_fkey FOREIGN KEY (id_edan_localidad) REFERENCES edan.edan_localidades(id_edan_localidad) ON DELETE CASCADE;


--
-- Name: edan_localidades_unidades_educativas edan_localidades_unidades_educativas_id_edan_localidad_fkey; Type: FK CONSTRAINT; Schema: edan; Owner: sinagersat
--

ALTER TABLE ONLY edan.edan_localidades_unidades_educativas
    ADD CONSTRAINT edan_localidades_unidades_educativas_id_edan_localidad_fkey FOREIGN KEY (id_edan_localidad) REFERENCES edan.edan_localidades(id_edan_localidad) ON DELETE CASCADE;


--
-- Name: edan_localidades_impacto_poblacion impacto_poblacion_id_grupo_etario_fkey; Type: FK CONSTRAINT; Schema: edan; Owner: sinagersat
--

ALTER TABLE ONLY edan.edan_localidades_impacto_poblacion
    ADD CONSTRAINT impacto_poblacion_id_grupo_etario_fkey FOREIGN KEY (id_grupo_etario) REFERENCES edan.grupo_etario(id_grupo_etario) ON DELETE RESTRICT;


--
-- PostgreSQL database dump complete
--

\unrestrict 4CKtTZwKzNV9fRk8bo1TtCgRgKtZ2ZBXThISbzZvBWAWKqhuWe6ZpfVtcm8Y8wN

