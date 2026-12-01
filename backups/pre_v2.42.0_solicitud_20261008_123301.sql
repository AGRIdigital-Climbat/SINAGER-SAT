--
-- PostgreSQL database dump
--

\restrict 6PB9GsAw03ohH8ugrC42plkRn2kMd84okayAb0ecsUssAdgqT1kxdPms6TKPrPF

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
-- Name: solicitud; Type: TABLE; Schema: rida; Owner: -
--

CREATE TABLE rida.solicitud (
    id_solicitud integer NOT NULL,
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
    id_evento_rida integer NOT NULL,
    CONSTRAINT solicitud_etapa_check CHECK (((etapa)::text = ANY ((ARRAY['BORRADOR'::character varying, 'ENVIADA'::character varying, 'EN_REVISION'::character varying, 'OBSERVADA'::character varying, 'VALIDADA'::character varying, 'EN_APROBACION'::character varying, 'APROBADA'::character varying, 'RECHAZADA'::character varying, 'AUTORIZADA'::character varying, 'EN_SUMINISTROS'::character varying, 'DESPACHO_AUTORIZADO'::character varying, 'DESPACHADA'::character varying, 'EN_TRANSPORTE'::character varying, 'RECIBIDA'::character varying, 'EN_DISTRIBUCION'::character varying, 'ENTREGADA'::character varying, 'CERRADA'::character varying])::text[])))
);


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
-- Name: solicitud id_solicitud; Type: DEFAULT; Schema: rida; Owner: -
--

ALTER TABLE ONLY rida.solicitud ALTER COLUMN id_solicitud SET DEFAULT nextval('rida.solicitud_id_solicitud_seq'::regclass);


--
-- Data for Name: solicitud; Type: TABLE DATA; Schema: rida; Owner: -
--

COPY rida.solicitud (id_solicitud, id_modalidad, etapa, id_municipio, id_departamento, fecha_inicio, aprob_ugr, aprob_ugr_fecha, aprob_ugr_por, aprob_alcalde, aprob_alcalde_fecha, aprob_alcalde_por, aprob_dgr, aprob_dgr_fecha, aprob_dgr_por, aprob_videcid, aprob_videcid_fecha, aprob_videcid_por, aprob_direccion, aprob_direccion_fecha, aprob_direccion_por, observaciones, fecha_cierre, id_usuario_crea, id_evento_rida) FROM stdin;
7	1	ENVIADA	70101	7	2026-10-05 11:55:53.910986	f	\N	\N	f	\N	\N	f	\N	\N	f	\N	\N	f	\N	\N	\N	\N	28	3
\.


--
-- Name: solicitud_id_solicitud_seq; Type: SEQUENCE SET; Schema: rida; Owner: -
--

SELECT pg_catalog.setval('rida.solicitud_id_solicitud_seq', 9, true);


--
-- Name: solicitud solicitud_pkey; Type: CONSTRAINT; Schema: rida; Owner: -
--

ALTER TABLE ONLY rida.solicitud
    ADD CONSTRAINT solicitud_pkey PRIMARY KEY (id_solicitud);


--
-- Name: idx_solicitud_etapa; Type: INDEX; Schema: rida; Owner: -
--

CREATE INDEX idx_solicitud_etapa ON rida.solicitud USING btree (etapa);


--
-- Name: idx_solicitud_id_departamento_id_municipio; Type: INDEX; Schema: rida; Owner: -
--

CREATE INDEX idx_solicitud_id_departamento_id_municipio ON rida.solicitud USING btree (id_departamento, id_municipio);


--
-- Name: idx_solicitud_id_evento_rida; Type: INDEX; Schema: rida; Owner: -
--

CREATE INDEX idx_solicitud_id_evento_rida ON rida.solicitud USING btree (id_evento_rida);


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
-- Name: solicitud solicitud_id_departamento_fkey; Type: FK CONSTRAINT; Schema: rida; Owner: -
--

ALTER TABLE ONLY rida.solicitud
    ADD CONSTRAINT solicitud_id_departamento_fkey FOREIGN KEY (id_departamento) REFERENCES shared.departamento(id);


--
-- Name: solicitud solicitud_id_evento_rida_fkey; Type: FK CONSTRAINT; Schema: rida; Owner: -
--

ALTER TABLE ONLY rida.solicitud
    ADD CONSTRAINT solicitud_id_evento_rida_fkey FOREIGN KEY (id_evento_rida) REFERENCES rida.evento_rida(id_evento_rida);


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

\unrestrict 6PB9GsAw03ohH8ugrC42plkRn2kMd84okayAb0ecsUssAdgqT1kxdPms6TKPrPF

