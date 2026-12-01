--
-- PostgreSQL database dump
--

\restrict Cfq2UyYeAYkwB46Kd4rJnioz3HhsN88Syj9JmddBo9PT2yorjepvLNrnaiYrp85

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
-- Name: evento_rida; Type: TABLE; Schema: rida; Owner: -
--

CREATE TABLE rida.evento_rida (
    id_evento_rida integer NOT NULL,
    id_edan bigint NOT NULL,
    id_estado integer DEFAULT 1 NOT NULL,
    id_usuario_habilito integer,
    fecha_habilitacion timestamp without time zone DEFAULT (now() AT TIME ZONE 'America/La_Paz'::text),
    id_usuario_cierro integer,
    fecha_cierre timestamp without time zone,
    fecha_creacion timestamp without time zone DEFAULT (now() AT TIME ZONE 'America/La_Paz'::text),
    fecha_modificacion timestamp without time zone DEFAULT (now() AT TIME ZONE 'America/La_Paz'::text)
);


--
-- Name: TABLE evento_rida; Type: COMMENT; Schema: rida; Owner: -
--

COMMENT ON TABLE rida.evento_rida IS 'PADRE del RIDA. 1:1 con edan.edan aprobado. Solo guarda ids; el desglose se hace por JOIN en la API.';


--
-- Name: evento_rida_id_evento_rida_seq; Type: SEQUENCE; Schema: rida; Owner: -
--

CREATE SEQUENCE rida.evento_rida_id_evento_rida_seq
    AS integer
    START WITH 1
    INCREMENT BY 1
    NO MINVALUE
    NO MAXVALUE
    CACHE 1;


--
-- Name: evento_rida_id_evento_rida_seq; Type: SEQUENCE OWNED BY; Schema: rida; Owner: -
--

ALTER SEQUENCE rida.evento_rida_id_evento_rida_seq OWNED BY rida.evento_rida.id_evento_rida;


--
-- Name: evento_rida id_evento_rida; Type: DEFAULT; Schema: rida; Owner: -
--

ALTER TABLE ONLY rida.evento_rida ALTER COLUMN id_evento_rida SET DEFAULT nextval('rida.evento_rida_id_evento_rida_seq'::regclass);


--
-- Data for Name: evento_rida; Type: TABLE DATA; Schema: rida; Owner: -
--

COPY rida.evento_rida (id_evento_rida, id_edan, id_estado, id_usuario_habilito, fecha_habilitacion, id_usuario_cierro, fecha_cierre, fecha_creacion, fecha_modificacion) FROM stdin;
3	76	1	28	2026-10-01 12:45:07.383097	\N	\N	2026-10-01 12:45:07.383097	2026-10-01 12:45:07.383097
2	79	5	2	2026-09-29 20:33:29.448535	2	2026-09-29 20:37:19.169399	2026-09-29 20:33:29.448535	2026-09-29 20:37:19.169399
\.


--
-- Name: evento_rida_id_evento_rida_seq; Type: SEQUENCE SET; Schema: rida; Owner: -
--

SELECT pg_catalog.setval('rida.evento_rida_id_evento_rida_seq', 6, true);


--
-- Name: evento_rida evento_rida_id_edan_key; Type: CONSTRAINT; Schema: rida; Owner: -
--

ALTER TABLE ONLY rida.evento_rida
    ADD CONSTRAINT evento_rida_id_edan_key UNIQUE (id_edan);


--
-- Name: evento_rida evento_rida_pkey; Type: CONSTRAINT; Schema: rida; Owner: -
--

ALTER TABLE ONLY rida.evento_rida
    ADD CONSTRAINT evento_rida_pkey PRIMARY KEY (id_evento_rida);


--
-- Name: evento_rida trg_evento_rida_cierre; Type: TRIGGER; Schema: rida; Owner: -
--

CREATE TRIGGER trg_evento_rida_cierre BEFORE INSERT OR UPDATE ON rida.evento_rida FOR EACH ROW EXECUTE FUNCTION rida.f_trg_evento_rida_cierre();


--
-- Name: evento_rida evento_rida_id_edan_fkey; Type: FK CONSTRAINT; Schema: rida; Owner: -
--

ALTER TABLE ONLY rida.evento_rida
    ADD CONSTRAINT evento_rida_id_edan_fkey FOREIGN KEY (id_edan) REFERENCES edan.edan(id_edan);


--
-- Name: evento_rida evento_rida_id_estado_fkey; Type: FK CONSTRAINT; Schema: rida; Owner: -
--

ALTER TABLE ONLY rida.evento_rida
    ADD CONSTRAINT evento_rida_id_estado_fkey FOREIGN KEY (id_estado) REFERENCES rida.cat_estado_evento(id_estado_evento);


--
-- Name: evento_rida evento_rida_id_usuario_cierro_fkey; Type: FK CONSTRAINT; Schema: rida; Owner: -
--

ALTER TABLE ONLY rida.evento_rida
    ADD CONSTRAINT evento_rida_id_usuario_cierro_fkey FOREIGN KEY (id_usuario_cierro) REFERENCES usuarios.usuario(id_usuario);


--
-- Name: evento_rida evento_rida_id_usuario_habilito_fkey; Type: FK CONSTRAINT; Schema: rida; Owner: -
--

ALTER TABLE ONLY rida.evento_rida
    ADD CONSTRAINT evento_rida_id_usuario_habilito_fkey FOREIGN KEY (id_usuario_habilito) REFERENCES usuarios.usuario(id_usuario);


--
-- PostgreSQL database dump complete
--

\unrestrict Cfq2UyYeAYkwB46Kd4rJnioz3HhsN88Syj9JmddBo9PT2yorjepvLNrnaiYrp85

