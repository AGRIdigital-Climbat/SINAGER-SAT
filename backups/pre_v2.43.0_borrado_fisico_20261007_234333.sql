--
-- PostgreSQL database dump
--

\restrict 3EU2ytHWYYvjLuZEzCujkWVKPWN8k073Vkoeh8NzC43YAstHSiFXa9Vq81HmRbA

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
-- Data for Name: categoria_pronostico; Type: TABLE DATA; Schema: sinb; Owner: sinagersat
--

COPY sinb.categoria_pronostico (id, nombre, descripcion, estado) FROM stdin;
fed0effb-ec87-4318-b749-c13bc6160801	Dezlisamiento	\N	ACTIVO
ca03552f-e1e3-4b39-bccb-dfb6887abac2	Granizada	\N	ACTIVO
01f7aa3d-5736-44b5-8004-d9b56becd265	Helada	\N	ACTIVO
09115276-94fa-4cbb-91ca-3b524b361b8f	Incendios	\N	ACTIVO
7f064a1f-d7b5-4b5a-ad92-afaeb40534b8	Inundación	\N	ACTIVO
f8996cb0-dd0e-4501-bf26-fa9bebb3bcf3	Lluvia	\N	ACTIVO
9e74ac74-f8b0-4bc7-9b53-0cf34b89d9a8	Mucho calor	\N	ACTIVO
89ba1c25-2fa4-4f9f-9985-a67544109ce0	Nevada	\N	ACTIVO
53028942-2c82-4886-8569-63eb208508a4	Riada	\N	ACTIVO
dc3d430d-a5fa-424b-a914-d58ee0c6d4b2	Sequía	\N	ACTIVO
002ec6d5-d28a-43e5-8c9e-29bd5d8a2e7c	ZZTEST categoria 354521 editada	ZZTEST editado	ELIMINADO
5c103093-bce4-43e8-9b27-93369be386a3	ZZTEST categoria 354521 editada P354521	ZZTEST P354521	ELIMINADO
6ef25b27-6b28-4dfd-ac18-a76343b22757	ZZTEST rol2 354521 editada	ZZTEST r2	ELIMINADO
60cd70af-3162-45bc-b917-162c0a7cd244	ZZTEST categoria 355817 editada	ZZTEST editado	ELIMINADO
7f848c05-8d29-4514-9e33-543a816a9bd2	ZZTEST categoria 355817 editada P355817	ZZTEST P355817	ELIMINADO
0226ecb8-3f3e-4b37-9870-0d149ecf509e	ZZTEST rol2 355817 editada	ZZTEST r2	ELIMINADO
03ff7d98-82ad-47c7-944a-365c7a9ebbb6	ZZTEST categoria 392297 editada	ZZTEST editado	ELIMINADO
a714e69f-3d73-4090-95cb-513f3b13af11	Cosecha	Cosecha	ACTIVO
ae372cff-ec17-45b4-a9bf-813ed1ef453e	terremoto	terremoto	ACTIVO
664dec0e-0c71-48e1-b1e3-7ea8de605cf1	PRUEBA-ALTA-MODAL	temporal de prueba	ELIMINADO
532c043b-3ea2-49f4-b494-2fc52cc247b0	Granizo	\N	ACTIVO
dc3b9ef8-0755-434f-9e2a-8bbda08c1d90	ZZTEST categoria 392297 editada P392297	ZZTEST P392297	ELIMINADO
e57402da-24d8-4a32-99e9-8c08f39bbfe1	ZZTEST rol2 392297 editada	ZZTEST r2	ELIMINADO
\.


--
-- Data for Name: avisos; Type: TABLE DATA; Schema: sinb; Owner: sinagersat
--

COPY sinb.avisos (id, codigo, id_categoria, codigo_comunidad, id_municipio, mensaje, fecha_emision, vigencia_horas, fecha_vencimiento, estado, id_usuario_subio, id_aviso_off, texto_observador) FROM stdin;
17a5371f-0711-420f-9416-146221d0908a	AV-20261004165237	ca03552f-e1e3-4b39-bccb-dfb6887abac2	02104563322-M	10101	Test granizo desde admin	2026-10-04 12:52:37.69038-04	6	2026-10-04 22:52:37.691581-04	ELIMINADO	2	\N	\N
b2d68501-88eb-4e31-aca0-b43c5242868f	AV-20261004170020	a714e69f-3d73-4090-95cb-513f3b13af11	02104563322-M	10101	Se alerta sobre granizo para la comunidad El Carmen durante las próximas 6 horas.	2026-10-04 13:00:20.806802-04	6	2026-10-04 23:00:20.808219-04	ELIMINADO	2	\N	\N
6069300f-fc60-471e-9120-5d57b8bae107	AV-20261004171854	ca03552f-e1e3-4b39-bccb-dfb6887abac2	07432983711-D	20404	mensaje editado	2026-10-04 13:18:54.764916-04	3	2026-10-04 20:18:54.766465-04	ELIMINADO	2	\N	\N
a7dbe0cc-5f6b-4224-8d71-c1a88e276172	AV-20261007013029	a714e69f-3d73-4090-95cb-513f3b13af11	02417371843-M	51001	mensaje editado	2026-10-06 21:30:29.992481-04	48	2026-10-08 21:30:29.992481-04	ELIMINADO	27	\N	\N
9edcd2ea-8980-427f-8f11-210e4666ffc2	AV-20261007013035	a714e69f-3d73-4090-95cb-513f3b13af11	02417371843-M	51001	mensaje editado	2026-10-06 21:30:35.370726-04	48	2026-10-08 21:30:35.370726-04	ELIMINADO	27	\N	\N
caff260c-59b0-416f-95d3-c53186793fdf	AV-20261007132558	ca03552f-e1e3-4b39-bccb-dfb6887abac2	05552419920-D	20302	granizara en las proximas hora de la tarde	2026-10-07 09:25:58.69826-04	3	2026-10-07 16:25:58.699111-04	ACTIVO	2	\N	\N
\.


--
-- Data for Name: grupo; Type: TABLE DATA; Schema: sinb; Owner: sinagersat
--

COPY sinb.grupo (id, codigo, nombre, descripcion, estado, creado_en, actualizado_en) FROM stdin;
2de3aeef-e0d7-45cc-8cf5-b2ed31fd6e21	G-7	Eventos tradicionales	\N	ACTIVO	2026-10-03 11:49:36.477207-04	2026-10-03 11:49:36.477207-04
7f45083f-daed-48a8-bf40-bde0d3ade5cd	TST39329	Grupo prueba alta	alta en linea	ELIMINADO	2026-10-04 19:51:02.428076-04	2026-10-04 19:51:03.794943-04
f0142cf0-3a30-4f72-8e62-e2180c877878	TP336570	Grupo prueba permisos	tmp	ELIMINADO	2026-10-06 21:29:31.291196-04	2026-10-06 21:29:31.512489-04
d240f4f9-9202-445b-b983-ebdfd773a0b9	TP336570B	Grupo prueba permisos	tmp	ELIMINADO	2026-10-06 21:29:31.455951-04	2026-10-06 21:29:31.596796-04
2891d12c-5795-4a17-abb5-afe39ab8859b	TP336628	Grupo prueba permisos	tmp	ELIMINADO	2026-10-06 21:30:28.527783-04	2026-10-06 21:30:28.726253-04
fe278bd8-ca7c-443f-be3a-4ebcc60d36fb	TP336628B	Grupo prueba permisos	tmp	ELIMINADO	2026-10-06 21:30:28.571351-04	2026-10-06 21:30:28.755325-04
aa4e5128-e4db-4d0b-882a-bd47f7cdc132	TP336633	Grupo prueba permisos	tmp	ELIMINADO	2026-10-06 21:30:33.475616-04	2026-10-06 21:30:34.191185-04
90855a13-0a5c-492d-981e-1c96c3e7addf	TP336633B	Grupo prueba permisos	tmp	ELIMINADO	2026-10-06 21:30:34.131203-04	2026-10-06 21:30:34.221114-04
a97a54ca-a4d2-4c73-81b5-18184c88a592	G-1	Animales	Registro de la presencia, comportamiento, movimientos, sonidos, reproducción, migración o cambios observados en animales, aves, insectos y otros organismos.	ACTIVO	2026-10-03 11:49:36.477207-04	2026-10-07 12:17:03.299634-04
6a1d59fc-96b2-458c-94bd-4b89d60aaeb0	G-2	Plantas	Registro de cambios observados en plantas silvestres y cultivadas, como brotación, floración, fructificación, crecimiento, marchitez, caída de hojas, aparición o desaparición de especies y otras características fenológicas.	ACTIVO	2026-10-03 11:49:36.477207-04	2026-10-07 12:17:48.540191-04
f582a4ba-05ee-4074-a930-9b9af5be1be2	G-3	Condiciones meteorológicas	Registro de las características observadas directamente en la atmósfera, como temperatura percibida, viento, nubes, humedad, lluvia, nieve, granizo, heladas, arcoíris, niebla y otros cambios del tiempo.	ACTIVO	2026-10-03 11:49:36.477207-04	2026-10-07 12:18:33.398349-04
8f134215-ac7f-4f25-9ca0-bdabffeb841e	G-4	Astros	Registro de observaciones relacionadas con el Sol, la Luna y otros cuerpos celestes, considerando aspectos como posición, brillo, color, fases, halos, nitidez o cambios visibles.	ACTIVO	2026-10-03 11:49:36.477207-04	2026-10-07 12:19:37.886972-04
0808c1a4-29c1-435c-b91b-fd31ba3eba72	G-5	Constelaciones	Registro de la aparición, posición, visibilidad, brillo o características particulares de determinadas constelaciones y estrellas utilizadas tradicionalmente como referencia temporal y climática.	ACTIVO	2026-10-03 11:49:36.477207-04	2026-10-07 12:20:13.273914-04
fb4defc9-45bb-4790-8554-277b278d2097	G-6	Eventos atmosféricos	Registro de fenómenos atmosféricos o meteorológicos particulares y de mayor relevancia, como tormentas, granizadas, nevadas, heladas, vientos fuertes, rayos, arcoíris, sequías u otros eventos extremos.	ACTIVO	2026-10-03 11:49:36.477207-04	2026-10-07 12:20:47.852706-04
\.


--
-- Data for Name: indicador_natural; Type: TABLE DATA; Schema: sinb; Owner: sinagersat
--

COPY sinb.indicador_natural (id, codigo, nombre_cientifico, nombre_comun, id_grupo, descripcion, requiere_consentimiento, estado, creado_en, actualizado_en) FROM stdin;
346a15ec-89a6-49f2-b90e-b95a4fed53de	I-50	Prilorelys resplendens	Qiri Qiri	a97a54ca-a4d2-4c73-81b5-18184c88a592	Ave rapaz de zonas abiertas y llanuras, reconocida por su llamado agudo. Mide aproximadamente entre 28 y 40 cm. Presenta plumaje principalmente marrón oscuro en el dorso y alas, con cabeza y partes inferiores de color blanco crema o amarillento. Tiene piel amarillenta alrededor de los ojos y patas grisáceas.	f	ACTIVO	2026-10-03 11:49:36.535254-04	2026-10-07 17:03:29.911849-04
94fa9644-9b49-4b98-8a24-3d54dff31d23	I-1	Lycalopex culpaeus andinus	Zorro	a97a54ca-a4d2-4c73-81b5-18184c88a592	Animal carnívoro, se alimenta de gallinas y ovejas. De tamaño mediano, tiene un pelaje entre \nanaranjado a ladrillo. \nIndica el lugar donde deben hacerse las siembras	f	ACTIVO	2026-10-03 11:49:36.535254-04	2026-10-07 17:36:10.702341-04
82885f78-c9d3-4cd6-8ce5-8a8d70390c18	I-101	Ctenomys opimus	Topo	a97a54ca-a4d2-4c73-81b5-18184c88a592	es un roedor subterráneo del Altiplano considerado un indicador natural del clima y la producción agrícola. Las comunidades andinas observan su comportamiento, madrigueras, acumulación de tierra y sonidos para interpretar las condiciones de la próxima campaña agrícola y anticipar posibles lluvias, sequías, heladas y el rendimiento de los cultivos.	f	ACTIVO	2026-10-03 11:49:36.535254-04	2026-10-07 18:15:44.031206-04
69d348f2-f635-4acf-bf43-2735a5ef19c5	I-47	Colaptes rupicola	Yaca yaca	a97a54ca-a4d2-4c73-81b5-18184c88a592	Ave nativa del Altiplano boliviano. Mide aprox. 32 cm de longitud. Presenta plumaje con franjas oscuras y claras, pico largo, fuerte y ligeramente curvado. Se alimenta de insectos y sus larvas, que busca en el suelo, entre piedras y en paredes de adobe. Los machos presentan coloración rojiza en la nuca y debajo del pico, mientras que las hembras presentan estas zonas de coloración negra.	f	ACTIVO	2026-10-03 11:49:36.535254-04	2026-10-07 15:26:20.152565-04
b0e31123-8232-4a0c-90a6-e1bc9c3fce1c	I-51	Phrygilus punensis	Ch'ijta	a97a54ca-a4d2-4c73-81b5-18184c88a592	Pequeña ave de las zonas altas y secas de Bolivia. El macho presenta cabeza gris y cuerpo amarillo, mientras que la hembra tiene una coloración más opaca. Habita en matorrales, áreas abiertas y zonas agrícolas, y se alimenta principalmente de semillas, frutos de cactus e insectos.	f	ACTIVO	2026-10-03 11:49:36.535254-04	2026-10-07 16:53:13.196088-04
c88cec8d-f54a-4421-8a6a-eba3d908684a	I-48	Trichomycterus sp.	Mauri	a97a54ca-a4d2-4c73-81b5-18184c88a592	Pez nativo del Altiplano boliviano, de cuerpo alargado y sin escamas visibles, con pequeñas barbillas alrededor de la boca. Habita en ríos y lagunas altoandinas.	f	ACTIVO	2026-10-03 11:49:36.535254-04	2026-10-07 17:04:03.493463-04
e733ae51-7ff4-4788-8309-9be6e8cdfe85	I-2	Prilorelys resplendensf	Liqi liqi /Tero tero /leuqi leuqi	a97a54ca-a4d2-4c73-81b5-18184c88a592	Ave zancuda de las zonas altas de los Andes, presente en bofedales, lagunas y pastizales. Tiene plumaje gris, blanco y negro y patas largas. Es considerado un indicador natural; la ubicación de su nido, la coloración de sus huevos y los materiales utilizados en él son observados tradicionalmente para interpretar posibles condiciones de lluvia, sequía, granizo o tormentas.	f	ACTIVO	2026-10-03 11:49:36.535254-04	2026-10-07 17:11:11.735855-04
ad04acdd-24bb-4393-98a7-f6b295b1089c	I-6	Ctenomys cf. opimus	Tuju	a97a54ca-a4d2-4c73-81b5-18184c88a592	Roedor que camina por el altiplano paceño y se parece mucho al cuy. Presenta una cola más larga al igual que sus orejas\nIndicador de lluvias y producción.	f	ACTIVO	2026-10-03 11:49:36.535254-04	2026-10-07 17:46:18.113131-04
9544c7f2-009e-449b-9187-0b902a06cfbd	I-67	Prilorelys resplendens	Puku puku	a97a54ca-a4d2-4c73-81b5-18184c88a592	Ave que se encuentra normalmente en los cerros, es de color café y de tamaño pequeño.\nIndicador de cosecha.	f	ACTIVO	2026-10-03 11:49:36.535254-04	2026-10-07 18:26:58.085644-04
6ab87232-6361-4db6-a547-35a4929eb332	I-93		Siembra de la papa	2de3aeef-e0d7-45cc-8cf5-b2ed31fd6e21	\N	f	ACTIVO	2026-10-03 11:49:36.535254-04	2026-10-07 14:56:30.939258-04
c7c732c3-6cca-40c1-bd3c-0bf9d35cf191	I-4		Pájaros (pichitanka, cocinero, espíritu y otros)	a97a54ca-a4d2-4c73-81b5-18184c88a592	\N	f	ACTIVO	2026-10-03 11:49:36.535254-04	2026-10-07 14:56:30.939258-04
fb532b89-fea3-4037-bbb7-8181cc347635	I-5		Araña	a97a54ca-a4d2-4c73-81b5-18184c88a592	\N	f	ACTIVO	2026-10-03 11:49:36.535254-04	2026-10-07 14:56:30.939258-04
570b72f6-a1b4-4b0d-bc88-861fe34feea0	I-7		Hormiga	a97a54ca-a4d2-4c73-81b5-18184c88a592	\N	f	ACTIVO	2026-10-03 11:49:36.535254-04	2026-10-07 14:56:30.939258-04
cdfee50f-8725-48e4-a328-b3de38b064ae	I-85		Zorrino	a97a54ca-a4d2-4c73-81b5-18184c88a592	\N	f	ACTIVO	2026-10-03 11:49:36.535254-04	2026-10-07 14:56:30.939258-04
e8078f2d-bfcc-4d41-a744-aeacc0a70098	I-100		Sapo	a97a54ca-a4d2-4c73-81b5-18184c88a592	\N	f	ACTIVO	2026-10-03 11:49:36.535254-04	2026-10-07 14:56:30.939258-04
589031b5-46ed-4c64-bc13-f8bd8eb6692d	I-94		Chiri chiri	a97a54ca-a4d2-4c73-81b5-18184c88a592	\N	f	ACTIVO	2026-10-03 11:49:36.535254-04	2026-10-07 14:56:30.939258-04
5e6d57cf-c9bf-4e8b-b12f-9c748b5bd2e6	I-44		Flamenco	a97a54ca-a4d2-4c73-81b5-18184c88a592	\N	f	ACTIVO	2026-10-03 11:49:36.535254-04	2026-10-07 14:56:30.939258-04
cc079cb9-dede-433b-a53b-3c0a02a3db6e	I-45		Ratón	a97a54ca-a4d2-4c73-81b5-18184c88a592	\N	f	ACTIVO	2026-10-03 11:49:36.535254-04	2026-10-07 14:56:30.939258-04
081f8ef0-89ff-486b-9485-6c520d832897	I-46		Suerte María	a97a54ca-a4d2-4c73-81b5-18184c88a592	\N	f	ACTIVO	2026-10-03 11:49:36.535254-04	2026-10-07 14:56:30.939258-04
a9a95280-d0eb-4c23-883d-9fb5a3649eed	I-53		Airampu	6a1d59fc-96b2-458c-94bd-4b89d60aaeb0	\N	f	ACTIVO	2026-10-03 11:49:36.535254-04	2026-10-07 14:56:30.939258-04
5a10dd8f-da1f-40a0-a2ba-25d102c7fd7c	I-54		Ñakatola	6a1d59fc-96b2-458c-94bd-4b89d60aaeb0	\N	f	ACTIVO	2026-10-03 11:49:36.535254-04	2026-10-07 14:56:30.939258-04
8d819be3-b095-4fc4-881c-b191de469d3f	I-98		Achacana	6a1d59fc-96b2-458c-94bd-4b89d60aaeb0	\N	f	ACTIVO	2026-10-03 11:49:36.535254-04	2026-10-07 14:56:30.939258-04
7fa2d6c9-1f00-4a8f-9fa7-aa5c21e3abc5	I-66		Mango	6a1d59fc-96b2-458c-94bd-4b89d60aaeb0	\N	f	ACTIVO	2026-10-03 11:49:36.535254-04	2026-10-07 14:56:30.939258-04
4e6f760e-fa53-46fe-ad96-f56d87458732	I-97		Jiruta	6a1d59fc-96b2-458c-94bd-4b89d60aaeb0	\N	f	ACTIVO	2026-10-03 11:49:36.535254-04	2026-10-07 14:56:30.939258-04
d8cb2014-29c0-4b51-b419-51ed9ebb7b43	I-96		Chinchircoma	6a1d59fc-96b2-458c-94bd-4b89d60aaeb0	\N	f	ACTIVO	2026-10-03 11:49:36.535254-04	2026-10-07 14:56:30.939258-04
fdabf843-e3a1-4371-ba89-e45746f7df65	I-95		Durazno	6a1d59fc-96b2-458c-94bd-4b89d60aaeb0	\N	f	ACTIVO	2026-10-03 11:49:36.535254-04	2026-10-07 14:56:30.939258-04
d4f179d0-4e67-4a08-8ecd-159e65feaadc	I-91		Papa	6a1d59fc-96b2-458c-94bd-4b89d60aaeb0	\N	f	ACTIVO	2026-10-03 11:49:36.535254-04	2026-10-07 14:56:30.939258-04
145c5758-dc98-48e5-bdbe-3e97b66bb1ba	I-90		Kantuta	6a1d59fc-96b2-458c-94bd-4b89d60aaeb0	\N	f	ACTIVO	2026-10-03 11:49:36.535254-04	2026-10-07 14:56:30.939258-04
401dd777-3a2f-4e70-bd8a-6f32ea1de956	I-76		Ulumppiña	6a1d59fc-96b2-458c-94bd-4b89d60aaeb0	\N	f	ACTIVO	2026-10-03 11:49:36.535254-04	2026-10-07 14:56:30.939258-04
370af40c-94cc-4467-bb0a-71fbf574ddca	I-75		Chilliwa/Paja	6a1d59fc-96b2-458c-94bd-4b89d60aaeb0	\N	f	ACTIVO	2026-10-03 11:49:36.535254-04	2026-10-07 14:56:30.939258-04
d95ebcc7-d467-43d6-bcbe-a18d1d835c93	I-89		Supu t´ula	6a1d59fc-96b2-458c-94bd-4b89d60aaeb0	\N	f	ACTIVO	2026-10-03 11:49:36.535254-04	2026-10-07 14:56:30.939258-04
d0c67cc3-6158-483d-9670-dafa3cd2dd18	I-88		Supu t´ula	6a1d59fc-96b2-458c-94bd-4b89d60aaeb0	\N	f	ACTIVO	2026-10-03 11:49:36.535254-04	2026-10-07 14:56:30.939258-04
d9cf4ad7-8c74-4503-b376-390abaf570e4	I-79		Cactus	6a1d59fc-96b2-458c-94bd-4b89d60aaeb0	\N	f	ACTIVO	2026-10-03 11:49:36.535254-04	2026-10-07 14:56:30.939258-04
9400e856-6fe0-4ad5-8cd6-b00404bc12d1	I-80		Ñuñumaya	6a1d59fc-96b2-458c-94bd-4b89d60aaeb0	\N	f	ACTIVO	2026-10-03 11:49:36.535254-04	2026-10-07 14:56:30.939258-04
6861a2e6-f617-42b5-ae4e-c178eb3004ff	I-8		Totora	6a1d59fc-96b2-458c-94bd-4b89d60aaeb0	\N	f	ACTIVO	2026-10-03 11:49:36.535254-04	2026-10-07 14:56:30.939258-04
7e4c57f5-928d-4dd2-961e-299a2cd598d5	I-9		Phuskalla	6a1d59fc-96b2-458c-94bd-4b89d60aaeb0	\N	f	ACTIVO	2026-10-03 11:49:36.535254-04	2026-10-07 14:56:30.939258-04
6728db37-00e4-4d60-87a7-fb69b8441d63	I-10		Qariwa	6a1d59fc-96b2-458c-94bd-4b89d60aaeb0	\N	f	ACTIVO	2026-10-03 11:49:36.535254-04	2026-10-07 14:56:30.939258-04
0b3e99be-e544-4eca-8c9f-0aae0c6211ed	I-11		T´ula	6a1d59fc-96b2-458c-94bd-4b89d60aaeb0	\N	f	ACTIVO	2026-10-03 11:49:36.535254-04	2026-10-07 14:56:30.939258-04
a18f5b7e-ac99-47c7-b9b3-417aba41c59a	I-12		Laqhu	6a1d59fc-96b2-458c-94bd-4b89d60aaeb0	\N	f	ACTIVO	2026-10-03 11:49:36.535254-04	2026-10-07 14:56:30.939258-04
9d17b33b-7059-4f30-a118-eb77b7eac1ab	I-13		Koa	6a1d59fc-96b2-458c-94bd-4b89d60aaeb0	\N	f	ACTIVO	2026-10-03 11:49:36.535254-04	2026-10-07 14:56:30.939258-04
37f36960-d754-45d4-a829-cecdf3791a69	I-14		Amañoque	6a1d59fc-96b2-458c-94bd-4b89d60aaeb0	\N	f	ACTIVO	2026-10-03 11:49:36.535254-04	2026-10-07 14:56:30.939258-04
6695b68c-f630-4d46-848b-337065466b18	I-15		Qhuta	6a1d59fc-96b2-458c-94bd-4b89d60aaeb0	\N	f	ACTIVO	2026-10-03 11:49:36.535254-04	2026-10-07 14:56:30.939258-04
36ef07c1-2552-4c6a-af98-d6f9749be201	I-17		Lirio	6a1d59fc-96b2-458c-94bd-4b89d60aaeb0	\N	f	ACTIVO	2026-10-03 11:49:36.535254-04	2026-10-07 14:56:30.939258-04
00eb3f4e-8b1a-4866-9e16-8e8a3ecbd6f5	I-18		Chiwanwayu	6a1d59fc-96b2-458c-94bd-4b89d60aaeb0	\N	f	ACTIVO	2026-10-03 11:49:36.535254-04	2026-10-07 14:56:30.939258-04
cd5d2239-c41c-4d2f-87d1-0330a05c09c9	I-19		Muthisu blanco	6a1d59fc-96b2-458c-94bd-4b89d60aaeb0	\N	f	ACTIVO	2026-10-03 11:49:36.535254-04	2026-10-07 14:56:30.939258-04
715bdd53-217a-44cc-9af0-3c47e97a71f1	I-20		Marancela	6a1d59fc-96b2-458c-94bd-4b89d60aaeb0	\N	f	ACTIVO	2026-10-03 11:49:36.535254-04	2026-10-07 14:56:30.939258-04
833c5abe-35d5-4052-ae1f-566d68d71341	I-40		Tipa	6a1d59fc-96b2-458c-94bd-4b89d60aaeb0	\N	f	ACTIVO	2026-10-03 11:49:36.535254-04	2026-10-07 14:56:30.939258-04
0708d660-33b8-49b0-8439-f6a93b12aa54	I-41		Sancayo	6a1d59fc-96b2-458c-94bd-4b89d60aaeb0	\N	f	ACTIVO	2026-10-03 11:49:36.535254-04	2026-10-07 14:56:30.939258-04
d1ba500c-1a50-4444-883b-344f3ac4dfe4	I-52		Quiruta	6a1d59fc-96b2-458c-94bd-4b89d60aaeb0	\N	f	ACTIVO	2026-10-03 11:49:36.535254-04	2026-10-07 14:56:30.939258-04
3cb90da7-1684-4b78-826c-14c8b1c87d11	I-58		Lluvia	f582a4ba-05ee-4074-a930-9b9af5be1be2	\N	f	ACTIVO	2026-10-03 11:49:36.535254-04	2026-10-07 14:56:30.939258-04
b1d4c5af-fb70-450e-ab01-bdb3ed6c7ed5	I-33		Escarcha (jump'ita)	f582a4ba-05ee-4074-a930-9b9af5be1be2	\N	f	ACTIVO	2026-10-03 11:49:36.535254-04	2026-10-07 14:56:30.939258-04
56f28161-09d4-4d08-a1b8-12308be78860	I-36		Arco iris	f582a4ba-05ee-4074-a930-9b9af5be1be2	\N	f	ACTIVO	2026-10-03 11:49:36.535254-04	2026-10-07 14:56:30.939258-04
02c015c5-d4ee-4487-8c8b-c1dabd7f2607	I-37		Khunu o Nevada	f582a4ba-05ee-4074-a930-9b9af5be1be2	\N	f	ACTIVO	2026-10-03 11:49:36.535254-04	2026-10-07 14:56:30.939258-04
88068b9f-3ea3-4613-b7f7-c0cfc4d131c4	I-56		Vientos	f582a4ba-05ee-4074-a930-9b9af5be1be2	\N	f	ACTIVO	2026-10-03 11:49:36.535254-04	2026-10-07 14:56:30.939258-04
0376e399-9a6b-40fd-afb1-64a97025fe79	I-59		Nubes	f582a4ba-05ee-4074-a930-9b9af5be1be2	\N	f	ACTIVO	2026-10-03 11:49:36.535254-04	2026-10-07 14:56:30.939258-04
d5eb1800-2ef2-4ce2-bc52-5e33743a3a64	I-92		Corrida de toros	2de3aeef-e0d7-45cc-8cf5-b2ed31fd6e21	\N	f	ACTIVO	2026-10-03 11:49:36.535254-04	2026-10-07 14:56:30.939258-04
06c1044e-5a41-406e-8790-111fdc66f498	ITST39329	Prueba	Prueba sp	7f45083f-daed-48a8-bf40-bde0d3ade5cd	\N	f	ELIMINADO	2026-10-04 19:51:02.567723-04	2026-10-07 14:56:30.939258-04
4d60b4e2-b5a5-4a35-b7e0-845b982feba8	ZZT-392297	ZZTEST comun editada	ZZTEST especie 392297 editado	a97a54ca-a4d2-4c73-81b5-18184c88a592	ZZTEST editado	t	ELIMINADO	2026-10-07 12:58:18.963927-04	2026-10-07 14:56:30.939258-04
78c1fecd-5754-40e6-bd42-e03d52069a8f	I-81		Nubes y vientos en carnaval	f582a4ba-05ee-4074-a930-9b9af5be1be2	\N	f	ACTIVO	2026-10-03 11:49:36.535254-04	2026-10-07 14:56:30.939258-04
b4808ddf-0532-47b6-8628-481c99836865	I-82		Nubes y lluvia en carnaval	f582a4ba-05ee-4074-a930-9b9af5be1be2	\N	f	ACTIVO	2026-10-03 11:49:36.535254-04	2026-10-07 14:56:30.939258-04
4eceb590-4fb6-4c27-be65-ec41b3763fc0	I-83		Nubes y vientos	f582a4ba-05ee-4074-a930-9b9af5be1be2	\N	f	ACTIVO	2026-10-03 11:49:36.535254-04	2026-10-07 14:56:30.939258-04
17ee97d8-f6f7-4478-907f-f4f6cfd81699	I-86		Urpu o Neblina	f582a4ba-05ee-4074-a930-9b9af5be1be2	\N	f	ACTIVO	2026-10-03 11:49:36.535254-04	2026-10-07 14:56:30.939258-04
e917e87b-a67c-4f5d-bd9f-99fdeb8bf38f	I-87		Nieblina	f582a4ba-05ee-4074-a930-9b9af5be1be2	\N	f	ACTIVO	2026-10-03 11:49:36.535254-04	2026-10-07 14:56:30.939258-04
2bd6200b-7866-49da-b4c7-e34a1dbc2140	I-38		Cruz del Sur	8f134215-ac7f-4f25-9ca0-bdabffeb841e	\N	f	ACTIVO	2026-10-03 11:49:36.535254-04	2026-10-07 14:56:30.939258-04
fd1bb2d0-df3b-49f2-a3ed-82cbf67d0e16	I-62		Luna	8f134215-ac7f-4f25-9ca0-bdabffeb841e	\N	f	ACTIVO	2026-10-03 11:49:36.535254-04	2026-10-07 14:56:30.939258-04
21ee6b18-42b5-4ca2-b6ed-8fec411a9c8b	I-42		karwilla	8f134215-ac7f-4f25-9ca0-bdabffeb841e	\N	f	ACTIVO	2026-10-03 11:49:36.535254-04	2026-10-07 14:56:30.939258-04
c0269cc8-87ba-468e-986d-b5cb4ae315aa	I-84		Sol y luna	8f134215-ac7f-4f25-9ca0-bdabffeb841e	\N	f	ACTIVO	2026-10-03 11:49:36.535254-04	2026-10-07 14:56:30.939258-04
6db133ff-d3d4-473f-a0ae-336ee0613ac7	I-39		Qutu	8f134215-ac7f-4f25-9ca0-bdabffeb841e	\N	f	ACTIVO	2026-10-03 11:49:36.535254-04	2026-10-07 14:56:30.939258-04
85026d6b-5bac-41d9-a371-6e4777399846	I-70		montes	0808c1a4-29c1-435c-b91b-fd31ba3eba72	\N	f	ACTIVO	2026-10-03 11:49:36.535254-04	2026-10-07 14:56:30.939258-04
eba36609-7f66-4984-a6d1-6724dfdf7747	I-69		lunas	0808c1a4-29c1-435c-b91b-fd31ba3eba72	\N	f	ACTIVO	2026-10-03 11:49:36.535254-04	2026-10-07 14:56:30.939258-04
aad5050a-498d-4142-b03b-384c0a8d7851	I-68		estrella	0808c1a4-29c1-435c-b91b-fd31ba3eba72	\N	f	ACTIVO	2026-10-03 11:49:36.535254-04	2026-10-07 14:56:30.939258-04
1f6adf81-3d11-4e0e-ab70-761bea6e4a24	I-73		Nube	fb4defc9-45bb-4790-8554-277b278d2097	\N	f	ACTIVO	2026-10-03 11:49:36.535254-04	2026-10-07 14:56:30.939258-04
c6f81e70-80e1-42ee-872d-f7c3cd7f75d3	I-72		Escarcha	fb4defc9-45bb-4790-8554-277b278d2097	\N	f	ACTIVO	2026-10-03 11:49:36.535254-04	2026-10-07 14:56:30.939258-04
c854e0f5-8431-44b8-b330-0ea9cca3e8b4	I-77		Nube mes agosto	fb4defc9-45bb-4790-8554-277b278d2097	\N	f	ACTIVO	2026-10-03 11:49:36.535254-04	2026-10-07 14:56:30.939258-04
55cde9f6-00de-4f59-8cf7-fc032a32e59a	I-74		Nube día San Juan	fb4defc9-45bb-4790-8554-277b278d2097	\N	f	ACTIVO	2026-10-03 11:49:36.535254-04	2026-10-07 14:56:30.939258-04
b03c6189-b17d-42ce-b197-fce5df240011	I-99		Arena	fb4defc9-45bb-4790-8554-277b278d2097	\N	f	ACTIVO	2026-10-03 11:49:36.535254-04	2026-10-07 14:56:30.939258-04
d0e56940-13df-4fe9-b11b-d558f7de05a4	I-78		Humo	fb4defc9-45bb-4790-8554-277b278d2097	\N	f	ACTIVO	2026-10-03 11:49:36.535254-04	2026-10-07 14:56:30.939258-04
ce7e0117-2612-4864-93a7-eeab297bd274	Z392297	ZZTEST comun P392297	ZZTEST especie 392297 P392297	a97a54ca-a4d2-4c73-81b5-18184c88a592	ZZTEST P392297	f	ELIMINADO	2026-10-07 12:58:19.128452-04	2026-10-07 14:56:30.939258-04
4e6d457a-da6a-4cbf-82c9-14d8ea5a917d	ZZT-354521	ZZTEST comun editada	ZZTEST especie 354521 editado	a97a54ca-a4d2-4c73-81b5-18184c88a592	ZZTEST editado	t	ELIMINADO	2026-10-07 02:28:42.297229-04	2026-10-07 14:56:30.939258-04
49ab3cbb-d7eb-43da-b059-0a63275ea8f8	Z354521	ZZTEST comun P354521	ZZTEST especie 354521 P354521	a97a54ca-a4d2-4c73-81b5-18184c88a592	ZZTEST P354521	f	ELIMINADO	2026-10-07 02:28:42.610373-04	2026-10-07 14:56:30.939258-04
f489a18a-fc89-4ede-9598-55f977664fc4	ZZT-355817	ZZTEST comun editada	ZZTEST especie 355817 editado	a97a54ca-a4d2-4c73-81b5-18184c88a592	ZZTEST editado	t	ELIMINADO	2026-10-07 02:50:18.622653-04	2026-10-07 14:56:30.939258-04
f02aef9e-8dfb-40b2-9d55-69d7217017f6	Z355817	ZZTEST comun P355817	ZZTEST especie 355817 P355817	a97a54ca-a4d2-4c73-81b5-18184c88a592	ZZTEST P355817	f	ELIMINADO	2026-10-07 02:50:18.786176-04	2026-10-07 14:56:30.939258-04
24cf21b2-453c-4ea9-a0b8-c709edc031ce	I-3	Liolaemus sp.	Lagartija	a97a54ca-a4d2-4c73-81b5-18184c88a592	Pequeña lagartija del Altiplano boliviano, de cuerpo robusto, cabeza ancha y extremidades cortas. Presenta escamas con textura rugosa y coloración marrón, gris, verde o amarillenta, generalmente con manchas o bandas oscuras. Vive en zonas áridas, rocosas y con vegetación baja, donde se asolea para regular su temperatura.	f	ACTIVO	2026-10-03 11:49:36.535254-04	2026-10-07 17:26:02.964696-04
b0044991-656e-4c3a-9522-806fd0e2b027	I-102	Orobothriurus / Bothriurus	Alacrán	a97a54ca-a4d2-4c73-81b5-18184c88a592	Alacrán del Altiplano: Se caracteriza por su coloración oscura o marrón y su adaptación a ambientes fríos, secos y de gran altitud. Vive principalmente bajo piedras y en grietas, y cumple una función importante como controlador natural de insectos.	f	ACTIVO	2026-10-03 11:49:36.535254-04	2026-10-07 18:01:57.493244-04
\.


--
-- Data for Name: caracteristica; Type: TABLE DATA; Schema: sinb; Owner: sinagersat
--

COPY sinb.caracteristica (id, id_indicador_natural, caracteristica, estado, creado_en) FROM stdin;
57fe3a82-c3db-4679-9267-954579061513	94fa9644-9b49-4b98-8a24-3d54dff31d23	Tipo de aullido	ACTIVO	2026-10-03 11:49:36.623407-04
d4208890-6e0c-4a0a-945b-8962503a85aa	94fa9644-9b49-4b98-8a24-3d54dff31d23	Lugar del aullido	ACTIVO	2026-10-03 11:49:36.623407-04
34582642-8693-4c98-9a17-59e412ef555a	94fa9644-9b49-4b98-8a24-3d54dff31d23	Color, posición y tipo de heces	ACTIVO	2026-10-03 11:49:36.623407-04
6b46d9d4-d23b-4c1e-9e63-bf68df815440	94fa9644-9b49-4b98-8a24-3d54dff31d23	Mes del aullido	ACTIVO	2026-10-03 11:49:36.623407-04
12347216-2d19-47fb-94a7-98d6bb8e8262	e733ae51-7ff4-4788-8309-9be6e8cdfe85	Ubicación del nido	ACTIVO	2026-10-03 11:49:36.623407-04
b742ecc9-5bc6-4429-bce4-2b471db58120	e733ae51-7ff4-4788-8309-9be6e8cdfe85	Materiales en el nido	ACTIVO	2026-10-03 11:49:36.623407-04
ee41490b-b906-44cf-8583-105170581158	e733ae51-7ff4-4788-8309-9be6e8cdfe85	Color de los huevos	ACTIVO	2026-10-03 11:49:36.623407-04
7aeaf331-a896-42bf-8732-14913300d046	e733ae51-7ff4-4788-8309-9be6e8cdfe85	Manchas en los huevos	ACTIVO	2026-10-03 11:49:36.623407-04
81299475-2826-4ee0-bd8c-de7d54d29e85	e733ae51-7ff4-4788-8309-9be6e8cdfe85	Canto del liqi liqi	ACTIVO	2026-10-03 11:49:36.623407-04
3e88c6d2-c70c-4144-bd46-161db2c0f42d	e733ae51-7ff4-4788-8309-9be6e8cdfe85	Color del plumaje	ACTIVO	2026-10-03 11:49:36.623407-04
7fb6f786-da46-42fb-a358-d9b5ceeb81d0	24cf21b2-453c-4ea9-a0b8-c709edc031ce	Orientación de la madriguera	ACTIVO	2026-10-03 11:49:36.623407-04
2b676672-1276-4060-8da9-5a702c24c015	c7c732c3-6cca-40c1-bd3c-0bf9d35cf191	Ubicación del nido	ACTIVO	2026-10-03 11:49:36.623407-04
27aef56d-5715-41d9-9a3f-7e12131c1844	c7c732c3-6cca-40c1-bd3c-0bf9d35cf191	Presencia	ACTIVO	2026-10-03 11:49:36.623407-04
a4cba9cd-2db5-4528-8664-072c4b542ea2	c7c732c3-6cca-40c1-bd3c-0bf9d35cf191	Postura de huevos	ACTIVO	2026-10-03 11:49:36.623407-04
0ec4dc9d-64fa-4cf5-9be3-812c3e46bd39	fb532b89-fea3-4037-bbb7-8181cc347635	Forma de la bolsa de huevos	ACTIVO	2026-10-03 11:49:36.623407-04
2bd0ec20-ae78-4420-b1bf-258109128b37	ad04acdd-24bb-4393-98a7-f6b295b1089c	Ubicación madriguera	ACTIVO	2026-10-03 11:49:36.623407-04
ac788d4a-4cb4-4028-ad8d-916961f3b7ec	570b72f6-a1b4-4b0d-bc88-861fe34feea0	Orientación del nido	ACTIVO	2026-10-03 11:49:36.623407-04
75e2c13a-04ec-4c6f-94e9-17227b700a71	6861a2e6-f617-42b5-ae4e-c178eb3004ff	Daño en la floración	ACTIVO	2026-10-03 11:49:36.623407-04
3df94861-7bdf-4b7d-971d-77ccfcd1b2e8	7e4c57f5-928d-4dd2-961e-299a2cd598d5	Daño en la floración	ACTIVO	2026-10-03 11:49:36.623407-04
2693bafb-6367-4030-86c4-3a823b6e6c3e	7e4c57f5-928d-4dd2-961e-299a2cd598d5	Cantidad de frutos	ACTIVO	2026-10-03 11:49:36.623407-04
c5343331-11bb-4945-8552-b897e6c0388d	6728db37-00e4-4d60-87a7-fb69b8441d63	Daño en la floración	ACTIVO	2026-10-03 11:49:36.623407-04
2ac81167-4912-4d34-9e24-9eb179a188ea	6728db37-00e4-4d60-87a7-fb69b8441d63	Cantidad de flores	ACTIVO	2026-10-03 11:49:36.623407-04
4ea773c8-be7a-4500-9aaf-8656eaacb23c	6728db37-00e4-4d60-87a7-fb69b8441d63	Lugar donde florecen	ACTIVO	2026-10-03 11:49:36.623407-04
b366a9eb-307b-42fe-bc47-3d65e5d961ae	6728db37-00e4-4d60-87a7-fb69b8441d63	Daño en la floración por heladas	ACTIVO	2026-10-03 11:49:36.623407-04
7b9cfe60-94d2-4e0a-82b3-b2d203bed7a8	0b3e99be-e544-4eca-8c9f-0aae0c6211ed	Daño en la floración	ACTIVO	2026-10-03 11:49:36.623407-04
367e687a-49cf-44e7-82ef-03ba886fda5e	0b3e99be-e544-4eca-8c9f-0aae0c6211ed	Cantidad de flores	ACTIVO	2026-10-03 11:49:36.623407-04
e347b95d-6350-41df-aa34-64590812f814	0b3e99be-e544-4eca-8c9f-0aae0c6211ed	Cantidad de frutos	ACTIVO	2026-10-03 11:49:36.623407-04
edb6b432-7854-4bc4-91b3-283b75f05d89	a18f5b7e-ac99-47c7-b9b3-417aba41c59a	Mes de aparición	ACTIVO	2026-10-03 11:49:36.623407-04
a338c93f-27f4-4b41-8fd4-2f5f0f05732f	a18f5b7e-ac99-47c7-b9b3-417aba41c59a	Color del alga	ACTIVO	2026-10-03 11:49:36.623407-04
dce34c59-3caa-4bd4-b11d-0fae910b5abd	a18f5b7e-ac99-47c7-b9b3-417aba41c59a	Posición en el cauce del rio	ACTIVO	2026-10-03 11:49:36.623407-04
7be0c22f-9ae5-4873-a0a4-fbf34022d37d	a18f5b7e-ac99-47c7-b9b3-417aba41c59a	Estado del alga	ACTIVO	2026-10-03 11:49:36.623407-04
dee4e383-eb40-40a1-bfe3-0e6ccf82af69	9d17b33b-7059-4f30-a118-eb77b7eac1ab	Cantidad de flores	ACTIVO	2026-10-03 11:49:36.623407-04
e751a7bf-4763-4569-9072-390407079e09	9d17b33b-7059-4f30-a118-eb77b7eac1ab	Color de las flores	ACTIVO	2026-10-03 11:49:36.623407-04
401fe523-be37-4426-950c-72f356492b7a	9d17b33b-7059-4f30-a118-eb77b7eac1ab	Tamaño de las hojas	ACTIVO	2026-10-03 11:49:36.623407-04
303af256-d9d6-4967-918e-aa0d46b0ea15	9d17b33b-7059-4f30-a118-eb77b7eac1ab	Color de las hojas	ACTIVO	2026-10-03 11:49:36.623407-04
139f910c-af53-4617-a436-7e32ecb091a2	9d17b33b-7059-4f30-a118-eb77b7eac1ab	Daño en la floración	ACTIVO	2026-10-03 11:49:36.623407-04
05c6207c-b386-4ea3-871c-c280f742581e	37f36960-d754-45d4-a829-cecdf3791a69	Forma de los frutos	ACTIVO	2026-10-03 11:49:36.623407-04
9fc5d9ec-8e51-4f65-a10b-369ee3ff9cd5	6695b68c-f630-4d46-848b-337065466b18	Daño en la floración	ACTIVO	2026-10-03 11:49:36.623407-04
8330e1d3-b4b8-48b9-9e36-c6f3bff66ac0	36ef07c1-2552-4c6a-af98-d6f9749be201	Daño en la floración	ACTIVO	2026-10-03 11:49:36.623407-04
2ca17d6b-69a6-463b-871c-360322370eed	36ef07c1-2552-4c6a-af98-d6f9749be201	Inclinación del tallo	ACTIVO	2026-10-03 11:49:36.623407-04
59e59552-4746-43f7-8e0e-fe8e70f15682	36ef07c1-2552-4c6a-af98-d6f9749be201	Altura de los brotes florales	ACTIVO	2026-10-03 11:49:36.623407-04
6339adcf-80c4-474a-869c-3154ab93f720	00eb3f4e-8b1a-4866-9e16-8e8a3ecbd6f5	Daño en la floración	ACTIVO	2026-10-03 11:49:36.623407-04
d7daee58-97f0-442f-936a-5be7d664371f	00eb3f4e-8b1a-4866-9e16-8e8a3ecbd6f5	Inclinación de la planta	ACTIVO	2026-10-03 11:49:36.623407-04
5b591048-2a1e-4fa6-87be-ca0f875b2d4a	00eb3f4e-8b1a-4866-9e16-8e8a3ecbd6f5	Factor de daño en la planta	ACTIVO	2026-10-03 11:49:36.623407-04
12ffd842-1b7a-41e0-8d55-17097b95b15e	cd5d2239-c41c-4d2f-87d1-0330a05c09c9	Duración de la floración	ACTIVO	2026-10-03 11:49:36.623407-04
060a2735-3acb-4447-b87c-04633eeb9503	715bdd53-217a-44cc-9af0-3c47e97a71f1	Lugar de cremiento	ACTIVO	2026-10-03 11:49:36.623407-04
de1f652c-ff6b-42a1-aafd-46b1009ce4ec	715bdd53-217a-44cc-9af0-3c47e97a71f1	Daño en la floración	ACTIVO	2026-10-03 11:49:36.623407-04
80730e3b-5d50-46c7-abed-932f0df6828e	b1d4c5af-fb70-450e-ab01-bdb3ed6c7ed5	Presencia de escarcha	ACTIVO	2026-10-03 11:49:36.623407-04
b0e32201-48a6-43a2-979a-e4cd92f9ae1f	56f28161-09d4-4d08-a1b8-12308be78860	Presencia	ACTIVO	2026-10-03 11:49:36.623407-04
82685de8-8ef7-4762-ad8d-69cdc788637a	02c015c5-d4ee-4487-8c8b-c1dabd7f2607	Presencia de nevadas entre julio y agosto	ACTIVO	2026-10-03 11:49:36.623407-04
a481aac6-87b7-4ec4-a02e-10c4721b6d53	2bd6200b-7866-49da-b4c7-e34a1dbc2140	Fecha de salida o aparición	ACTIVO	2026-10-03 11:49:36.623407-04
c630c1e3-95cb-48a9-8f35-cb5a4f4ee630	6db133ff-d3d4-473f-a0ae-336ee0613ac7	Tamaño y brillo	ACTIVO	2026-10-03 11:49:36.623407-04
1d3946f6-96b8-4035-9f57-218c140e2059	0708d660-33b8-49b0-8439-f6a93b12aa54	Cantidad de flores	ACTIVO	2026-10-03 11:49:36.623407-04
ff65b67f-0d2c-4e84-bcd3-d853febfb468	0708d660-33b8-49b0-8439-f6a93b12aa54	Afección por la helada	ACTIVO	2026-10-03 11:49:36.623407-04
ed52ce1c-6b2e-4df4-a7f0-b479f8ae15d7	833c5abe-35d5-4052-ae1f-566d68d71341	Cantidad de flores	ACTIVO	2026-10-03 11:49:36.623407-04
36ad4594-a6d9-44da-8732-a7688cd1f3cb	21ee6b18-42b5-4ca2-b6ed-8fec411a9c8b	Tamaño de las estrellas	ACTIVO	2026-10-03 11:49:36.623407-04
888a0445-b016-45f8-b5bd-f93f1a0df73d	21ee6b18-42b5-4ca2-b6ed-8fec411a9c8b	Época del nacimiento de karwilla	ACTIVO	2026-10-03 11:49:36.623407-04
d7fa46ae-75fc-4493-80ae-39a37a9615f4	b1d4c5af-fb70-450e-ab01-bdb3ed6c7ed5	Granulación de la escarcha	ACTIVO	2026-10-03 11:49:36.623407-04
c7cbce81-9bcd-4e68-8422-ae8a882e8dde	56f28161-09d4-4d08-a1b8-12308be78860	Altura del arco iris	ACTIVO	2026-10-03 11:49:36.623407-04
62055229-08d9-448f-88dd-e70fc12ad19b	56f28161-09d4-4d08-a1b8-12308be78860	Lugar donde se presenta el arco iris	ACTIVO	2026-10-03 11:49:36.623407-04
f0347f7b-82c7-4557-8292-46431e14a94c	5e6d57cf-c9bf-4e8b-b12f-9c748b5bd2e6	Llegada de flamencos	ACTIVO	2026-10-03 11:49:36.623407-04
4e8aa090-64a9-43a1-8f9c-79d742040f82	cc079cb9-dede-433b-a53b-3c0a02a3db6e	Color de las heces del Ratón	ACTIVO	2026-10-03 11:49:36.623407-04
2f9f8828-24b5-4fbd-87af-ddb5e21aaba1	cc079cb9-dede-433b-a53b-3c0a02a3db6e	Material en el nido	ACTIVO	2026-10-03 11:49:36.623407-04
9da39383-86e3-4a24-952b-fbcb8049a193	081f8ef0-89ff-486b-9485-6c520d832897	Presencia	ACTIVO	2026-10-03 11:49:36.623407-04
f8c03b3f-daff-4f50-a97b-ff21e0c82312	69d348f2-f635-4acf-bf43-2735a5ef19c5	Canto del ave	ACTIVO	2026-10-03 11:49:36.623407-04
46040a76-2d32-4def-a4b1-ac91a56138d7	c88cec8d-f54a-4421-8a6a-eba3d908684a	Multiplicación de los peces	ACTIVO	2026-10-03 11:49:36.623407-04
6cfefa91-5455-41d7-abd7-6f6165b92a5f	346a15ec-89a6-49f2-b90e-b95a4fed53de	Altura de la ubicación del nido	ACTIVO	2026-10-03 11:49:36.623407-04
1a5d8a14-0473-4c6a-9ab3-9c1806285ca5	b0e31123-8232-4a0c-90a6-e1bc9c3fce1c	Ubicación del nido	ACTIVO	2026-10-03 11:49:36.623407-04
9d44f9a8-5b11-4f66-a7b6-8ccb9ffa7b42	d1ba500c-1a50-4444-883b-344f3ac4dfe4	Floración de la quiruta	ACTIVO	2026-10-03 11:49:36.623407-04
e6b399ca-2407-4408-b8c5-f6e51d9d1621	a9a95280-d0eb-4c23-883d-9fb5a3649eed	Floración del airampo	ACTIVO	2026-10-03 11:49:36.623407-04
eebac7da-6fc3-4f06-ab4b-967bf5247f73	fb532b89-fea3-4037-bbb7-8181cc347635	Periodo de construcción de su casa	ACTIVO	2026-10-03 11:49:36.623407-04
9c5e877b-0860-43ed-9e48-809313f1b453	0b3e99be-e544-4eca-8c9f-0aae0c6211ed	Etapas de Floración	ACTIVO	2026-10-03 11:49:36.623407-04
cec8e69d-ac2e-4e76-945f-67be031a7122	5a10dd8f-da1f-40a0-a2ba-25d102c7fd7c	presencia y forma del flujo de savia	ACTIVO	2026-10-03 11:49:36.623407-04
f73453df-e379-4ad5-ad9f-6fc773ece252	5a10dd8f-da1f-40a0-a2ba-25d102c7fd7c	Afección de la savia por la lluvia	ACTIVO	2026-10-03 11:49:36.623407-04
b8053d48-f262-42a5-bb30-0c5a2c6851a5	94fa9644-9b49-4b98-8a24-3d54dff31d23	Ausencia de aullido	ACTIVO	2026-10-03 11:49:36.623407-04
200f3f26-cfea-47aa-8a36-db890c5da5fc	88068b9f-3ea3-4613-b7f7-c0cfc4d131c4	Intensidad de vientos en abril y mayo	ACTIVO	2026-10-03 11:49:36.623407-04
4baa03ae-6383-45c5-966a-4ed2b5db9f0b	3cb90da7-1684-4b78-826c-14c8b1c87d11	Presencia de lluvias	ACTIVO	2026-10-03 11:49:36.623407-04
434b90d3-af9d-422e-a6c9-7b1cc56a0c1e	0376e399-9a6b-40fd-afb1-64a97025fe79	Presencia de nubes	ACTIVO	2026-10-03 11:49:36.623407-04
3f438699-2d22-4606-8a9d-daecbed51a2e	0376e399-9a6b-40fd-afb1-64a97025fe79	Presencia de nubes el 19 de marzo	ACTIVO	2026-10-03 11:49:36.623407-04
c4752927-2b2f-43d2-abbc-42073540336b	fd1bb2d0-df3b-49f2-a3ed-82cbf67d0e16	Posición de la luna nueva	ACTIVO	2026-10-03 11:49:36.623407-04
5a22bb87-fa54-4129-b942-724308c46257	7fa2d6c9-1f00-4a8f-9fa7-aa5c21e3abc5	Cantidad de frutos	ACTIVO	2026-10-03 11:49:36.623407-04
94abc3cd-c174-44b2-a69a-451c398b635b	0708d660-33b8-49b0-8439-f6a93b12aa54	Afección por las lluvias o nevada	ACTIVO	2026-10-03 11:49:36.623407-04
fd7d8ba0-5e05-4bd3-8f3a-0a7ed2aa95ef	9544c7f2-009e-449b-9187-0b902a06cfbd	Tipo de canto	ACTIVO	2026-10-03 11:49:36.623407-04
3184978a-331a-4044-8238-24f5bdfeb519	570b72f6-a1b4-4b0d-bc88-861fe34feea0	Presencia de hormigas aladas	ACTIVO	2026-10-03 11:49:36.623407-04
20d78c38-f14c-4fbc-bb85-27c92b54649c	aad5050a-498d-4142-b03b-384c0a8d7851	luz	ACTIVO	2026-10-03 11:49:36.623407-04
324e5664-800d-4841-a0d7-bdaaed96f3c7	eba36609-7f66-4984-a6d1-6724dfdf7747	oscuridad	ACTIVO	2026-10-03 11:49:36.623407-04
4227fa9d-9846-4f09-abc4-da92623c70fb	85026d6b-5bac-41d9-a371-6e4777399846	altura	ACTIVO	2026-10-03 11:49:36.623407-04
a21d2346-2745-4668-a342-6b612ae63e81	c6f81e70-80e1-42ee-872d-f7c3cd7f75d3	Formación de escarcha debajo de piedras	ACTIVO	2026-10-03 11:49:36.623407-04
3460bb1b-3dfc-4610-9b84-4e80ca828acc	2bd6200b-7866-49da-b4c7-e34a1dbc2140	Inclinación de la cruz del sur	ACTIVO	2026-10-03 11:49:36.623407-04
2baffc7f-5ea5-455b-9cf8-a5460d83a422	1f6adf81-3d11-4e0e-ab70-761bea6e4a24	Presencia de nubes	ACTIVO	2026-10-03 11:49:36.623407-04
31914041-3d41-49e7-bddc-b78757f6fd56	55cde9f6-00de-4f59-8cf7-fc032a32e59a	Presencia de nubes	ACTIVO	2026-10-03 11:49:36.623407-04
10e6160a-fd25-4a30-9baa-f87ddec5cd98	370af40c-94cc-4467-bb0a-71fbf574ddca	Floración	ACTIVO	2026-10-03 11:49:36.623407-04
812da77b-0777-4551-8b46-5c4fed0b5836	401dd777-3a2f-4e70-bd8a-6f32ea1de956	Orientación de la flor	ACTIVO	2026-10-03 11:49:36.623407-04
a45060c9-e811-40c0-936a-52efd7fbaac6	370af40c-94cc-4467-bb0a-71fbf574ddca	Calidad de la flor en las puntas	ACTIVO	2026-10-03 11:49:36.623407-04
52556dfe-743d-45aa-a0aa-dd2cd742bb19	c854e0f5-8431-44b8-b330-0ea9cca3e8b4	Presencia de nubes	ACTIVO	2026-10-03 11:49:36.623407-04
6a13289b-9713-4920-ace2-12a878807688	6728db37-00e4-4d60-87a7-fb69b8441d63	Cantidad de flores primera época	ACTIVO	2026-10-03 11:49:36.623407-04
d310ddcb-ef83-4f4c-b1e9-1a0839ba54d1	6728db37-00e4-4d60-87a7-fb69b8441d63	Cantidad de flores segunda época	ACTIVO	2026-10-03 11:49:36.623407-04
3b6a93cb-67fa-4a62-a7e0-b7f6f3182b0e	401dd777-3a2f-4e70-bd8a-6f32ea1de956	Demochado (despunte)	ACTIVO	2026-10-03 11:49:36.623407-04
e4bc4d2a-188a-42a5-997b-90447c04cc3f	fd1bb2d0-df3b-49f2-a3ed-82cbf67d0e16	Salida de la luna	ACTIVO	2026-10-03 11:49:36.623407-04
207f8eab-c056-49b6-8196-3e8a97994369	d0e56940-13df-4fe9-b11b-d558f7de05a4	Desplazamiento del humo	ACTIVO	2026-10-03 11:49:36.623407-04
828783ed-06c0-4e93-a2db-307eaee13ab9	d9cf4ad7-8c74-4503-b376-390abaf570e4	Estado de la floración	ACTIVO	2026-10-03 11:49:36.623407-04
322985ac-5067-4053-b86f-e930b8b84a1a	7e4c57f5-928d-4dd2-961e-299a2cd598d5	Desarrollo de la planta	ACTIVO	2026-10-03 11:49:36.623407-04
21a64011-3c97-4021-a77a-7e799a9a5be4	24cf21b2-453c-4ea9-a0b8-c709edc031ce	Forma de la cola	ACTIVO	2026-10-03 11:49:36.623407-04
0c83038a-47d2-4a01-8076-e86e0d5d1983	3cb90da7-1684-4b78-826c-14c8b1c87d11	Ausencia de lluvias	ACTIVO	2026-10-03 11:49:36.623407-04
064bc270-e994-4f7a-8dd0-1e5754027f9f	0376e399-9a6b-40fd-afb1-64a97025fe79	Presencia de nubes en el mes de agosto	ACTIVO	2026-10-03 11:49:36.623407-04
fedb07be-c15d-46a9-83b3-245741965a60	88068b9f-3ea3-4613-b7f7-c0cfc4d131c4	Vientos en las fiestas patronales (3 de mayo, 24 de junio y 16 de julio	ACTIVO	2026-10-03 11:49:36.623407-04
03d95c9a-a397-48ff-a1e7-44a0c6644fd8	88068b9f-3ea3-4613-b7f7-c0cfc4d131c4	Dirección de los vientos de agosto	ACTIVO	2026-10-03 11:49:36.623407-04
5146b5e6-67a8-4562-89d8-e2ad08671341	88068b9f-3ea3-4613-b7f7-c0cfc4d131c4	Intensidad de los viento de agosto	ACTIVO	2026-10-03 11:49:36.623407-04
8e13bc86-e544-4d7a-98ae-7ccc3f79dac7	88068b9f-3ea3-4613-b7f7-c0cfc4d131c4	Vientos de octubre	ACTIVO	2026-10-03 11:49:36.623407-04
cc328c7e-4f61-4d73-b426-37c7e005c75f	78c1fecd-5754-40e6-bd42-e03d52069a8f	Presencia de lluvia y nubes	ACTIVO	2026-10-03 11:49:36.623407-04
ecfafe4d-e13c-4f60-92f7-978447f2fe1c	b4808ddf-0532-47b6-8628-481c99836865	Presencia de lluvia y nubes	ACTIVO	2026-10-03 11:49:36.623407-04
2a17a1cc-73ca-4109-bd5e-f05cd1a1a086	d0e56940-13df-4fe9-b11b-d558f7de05a4	Presencia de humo	ACTIVO	2026-10-03 11:49:36.623407-04
9491f5c0-3a30-46da-b586-d90e995c8c02	88068b9f-3ea3-4613-b7f7-c0cfc4d131c4	Presencia de vientos	ACTIVO	2026-10-03 11:49:36.623407-04
3a9c62ec-9cf5-4db4-ae14-2c9ce32b7890	0376e399-9a6b-40fd-afb1-64a97025fe79	Presencia de nubes, lluvias y viento	ACTIVO	2026-10-03 11:49:36.623407-04
154b6da9-428d-418d-9e4a-b8679b09e345	0376e399-9a6b-40fd-afb1-64a97025fe79	presencia de nubes y vientos	ACTIVO	2026-10-03 11:49:36.623407-04
33337036-398b-450c-8738-51b2921f1d8e	88068b9f-3ea3-4613-b7f7-c0cfc4d131c4	Vientos en el mes de julio	ACTIVO	2026-10-03 11:49:36.623407-04
a4066f57-008e-4373-a46e-6835e4e0cb81	c0269cc8-87ba-468e-986d-b5cb4ae315aa	Salida de la luna y el sol	ACTIVO	2026-10-03 11:49:36.623407-04
fd926043-45ec-4297-9625-032c9b9a2a59	cdfee50f-8725-48e4-a328-b3de38b064ae	Excavación del suelo	ACTIVO	2026-10-03 11:49:36.623407-04
f1d2f0b5-584b-4c0e-8414-7a6d4b9c0d20	cdfee50f-8725-48e4-a328-b3de38b064ae	Escarbación del suelo	ACTIVO	2026-10-03 11:49:36.623407-04
4a8df256-663f-4a28-b463-e0bbdfcf26e4	c6f81e70-80e1-42ee-872d-f7c3cd7f75d3	Ausencia de de escarcha debajo de las piedras el 1 de agosto	ACTIVO	2026-10-03 11:49:36.623407-04
7b551b12-439b-4929-9ea2-1c841f31d3a2	c6f81e70-80e1-42ee-872d-f7c3cd7f75d3	Presencia de escarcha (Humedad)	ACTIVO	2026-10-03 11:49:36.623407-04
ac3cf03a-c539-43b5-bc8d-b54bed1d284c	4eceb590-4fb6-4c27-be65-ec41b3763fc0	Presencia de nubes y vientos	ACTIVO	2026-10-03 11:49:36.623407-04
89ebdf04-57e2-4ea7-8009-f103de8b524d	b1d4c5af-fb70-450e-ab01-bdb3ed6c7ed5	Presencia de humedad	ACTIVO	2026-10-03 11:49:36.623407-04
c7518d31-b07f-4b74-9d0f-f89ea494d831	94fa9644-9b49-4b98-8a24-3d54dff31d23	Apareamiento del zorro	ACTIVO	2026-10-03 11:49:36.623407-04
2773bbbd-e5c3-49bd-b599-902f25a055a6	d9cf4ad7-8c74-4503-b376-390abaf570e4	Etapa de floración	ACTIVO	2026-10-03 11:49:36.623407-04
ce774dec-e7ab-4f76-b96c-2d3a2f157e70	d9cf4ad7-8c74-4503-b376-390abaf570e4	Susceptibilidad de la floración a la helada	ACTIVO	2026-10-03 11:49:36.623407-04
73828e06-e1e6-4f32-842c-589e341ce5e6	6db133ff-d3d4-473f-a0ae-336ee0613ac7	Color y tamaño	ACTIVO	2026-10-03 11:49:36.623407-04
18aabb2c-475f-46fa-bb09-904262e195c2	9400e856-6fe0-4ad5-8cd6-b00404bc12d1	Primera floración de la ñuñumaya	ACTIVO	2026-10-03 11:49:36.623407-04
40c8db04-16b9-4568-9851-4d43c080ddc7	88068b9f-3ea3-4613-b7f7-c0cfc4d131c4	Dirección de vientos de enero	ACTIVO	2026-10-03 11:49:36.623407-04
73e32ed3-00bf-423f-9daf-ce54a8df6167	b4808ddf-0532-47b6-8628-481c99836865	El lunes  y martes de carnaval estaba nublado con presencia de lluvia	ACTIVO	2026-10-03 11:49:36.623407-04
68b6a306-7ab1-409e-a227-44c7e63c97de	b4808ddf-0532-47b6-8628-481c99836865	El lunes  y martes de carnaval estaba nublado con presencia de lluvia	ACTIVO	2026-10-03 11:49:36.623407-04
89425fd6-af99-43c0-b8b2-c645696bbf13	17ee97d8-f6f7-4478-907f-f4f6cfd81699	Presencia de nieblina	ACTIVO	2026-10-03 11:49:36.623407-04
7dc033b9-8a7e-4b45-b626-61fde4bf24c9	88068b9f-3ea3-4613-b7f7-c0cfc4d131c4	Dirección de vientos	ACTIVO	2026-10-03 11:49:36.623407-04
d34e296e-1cce-489a-88c6-f546a7c82e95	d0c67cc3-6158-483d-9670-dafa3cd2dd18	Floración de la supu t´ula	ACTIVO	2026-10-03 11:49:36.623407-04
cd59f626-2c6d-4bb3-9fff-ef73cad4433c	6db133ff-d3d4-473f-a0ae-336ee0613ac7	Tamaño	ACTIVO	2026-10-03 11:49:36.623407-04
68b7ee0c-e020-4d47-baa6-df8d85bc6257	6db133ff-d3d4-473f-a0ae-336ee0613ac7	Tamaño	ACTIVO	2026-10-03 11:49:36.623407-04
654b21d3-42f5-4c18-91ce-fcb3048165c0	145c5758-dc98-48e5-bdbe-3e97b66bb1ba	Floración de la kantuta	ACTIVO	2026-10-03 11:49:36.623407-04
86b1e7bc-5670-40fa-b1f1-c345090a5ea0	88068b9f-3ea3-4613-b7f7-c0cfc4d131c4	Presencia de vientos en el mes de agosto	ACTIVO	2026-10-03 11:49:36.623407-04
36a5471f-d8e2-4952-8eba-9491c2e1543a	88068b9f-3ea3-4613-b7f7-c0cfc4d131c4	Época de inicio de vientos	ACTIVO	2026-10-03 11:49:36.623407-04
2ac78fe2-02a9-4929-b6cb-b03e2e1631a9	d4f179d0-4e67-4a08-8ecd-159e65feaadc	Cantidad de brotes de papa	ACTIVO	2026-10-03 11:49:36.623407-04
f09afaf0-9fd0-4232-9e5d-87123ba40bd2	6728db37-00e4-4d60-87a7-fb69b8441d63	Tercera floración de la qariwa	ACTIVO	2026-10-03 11:49:36.623407-04
64b3ea87-cd0d-4c73-b4e2-27ac6b99d6a0	d5eb1800-2ef2-4ce2-bc52-5e33743a3a64	Hora de la corrida de toros	ACTIVO	2026-10-03 11:49:36.623407-04
829417c8-07ed-449b-81be-0474e1a951d3	589031b5-46ed-4c64-bc13-f8bd8eb6692d	Ubicación de los nidos	ACTIVO	2026-10-03 11:49:36.623407-04
713ff6d1-b69f-4795-a9a8-accc94b2db2d	5a10dd8f-da1f-40a0-a2ba-25d102c7fd7c	Floración	ACTIVO	2026-10-03 11:49:36.623407-04
5b7525c0-20cc-4944-9bf4-d85bbb733135	fdabf843-e3a1-4371-ba89-e45746f7df65	Floración	ACTIVO	2026-10-03 11:49:36.623407-04
883f9607-3534-4240-99d4-501fcecc3937	c7c732c3-6cca-40c1-bd3c-0bf9d35cf191	Color de plumas	ACTIVO	2026-10-03 11:49:36.623407-04
e6f68218-40d1-4037-8180-c7e054738744	d8cb2014-29c0-4b51-b419-51ed9ebb7b43	Floración	ACTIVO	2026-10-03 11:49:36.623407-04
aaaa5b11-0df5-4bc7-9796-b64f49f43e1a	0b3e99be-e544-4eca-8c9f-0aae0c6211ed	Floración	ACTIVO	2026-10-03 11:49:36.623407-04
77576d81-a332-46dc-b279-ddbee9069808	c7c732c3-6cca-40c1-bd3c-0bf9d35cf191	Cavado en el suelo	ACTIVO	2026-10-03 11:49:36.623407-04
dddce046-3dc7-4da4-8f65-822e43b5b572	0376e399-9a6b-40fd-afb1-64a97025fe79	Ausencia de nubes y lluvias	ACTIVO	2026-10-03 11:49:36.623407-04
0684a108-0a95-4415-a767-314dfb5483f7	6695b68c-f630-4d46-848b-337065466b18	Floración	ACTIVO	2026-10-03 11:49:36.623407-04
540ebbcc-0ff5-430c-b6e6-240ba1a1797e	88068b9f-3ea3-4613-b7f7-c0cfc4d131c4	Vientos fuertes de diferentes puntos en los meses de junio, julio y agosto	ACTIVO	2026-10-03 11:49:36.623407-04
d68e51d7-4294-45c7-9988-3680ad0fc94a	fb532b89-fea3-4037-bbb7-8181cc347635	Telaraña	ACTIVO	2026-10-03 11:49:36.623407-04
e41ca701-9828-4352-84a2-1631657489a3	b1d4c5af-fb70-450e-ab01-bdb3ed6c7ed5	Ausencia de escarcha	ACTIVO	2026-10-03 11:49:36.623407-04
3e2ef60f-9bc5-4586-ae8d-0fa516c10c11	4e6f760e-fa53-46fe-ad96-f56d87458732	Floración	ACTIVO	2026-10-03 11:49:36.623407-04
15655c98-aaeb-4413-892d-4f94ffd8a355	8d819be3-b095-4fc4-881c-b191de469d3f	Floración	ACTIVO	2026-10-03 11:49:36.623407-04
e1e0d1dc-2dcc-4421-b7b7-282300c650a5	b03c6189-b17d-42ce-b197-fce5df240011	Formación de los arenales	ACTIVO	2026-10-03 11:49:36.623407-04
14363886-cc9c-4011-bd82-92ae68d7eb52	e8078f2d-bfcc-4d41-a744-aeacc0a70098	Postura de huevos	ACTIVO	2026-10-03 11:49:36.623407-04
a19a6181-d971-428b-9659-1a54ac562b2f	82885f78-c9d3-4cd6-8ce5-8a8d70390c18	El cabado del topo fue en montón	ACTIVO	2026-10-03 11:49:36.623407-04
f7d0553d-edf1-43bd-b655-69f36c617160	b0044991-656e-4c3a-9522-806fd0e2b027	Fisionomía externa	ACTIVO	2026-10-03 11:49:36.623407-04
04114560-8ecf-4963-873b-5971292f138f	b0044991-656e-4c3a-9522-806fd0e2b027	Características externas del alacrán	ACTIVO	2026-10-03 11:49:36.623407-04
d5d46e7c-bbd3-4310-8c67-06c833269081	06c1044e-5a41-406e-8790-111fdc66f498	Caracteristica prueba	ELIMINADO	2026-10-04 19:51:02.80146-04
3b761eb4-d247-4787-976f-ed5a134c0fa3	69d348f2-f635-4acf-bf43-2735a5ef19c5	ZZTEST caracteristica 354521 editada	ELIMINADO	2026-10-07 02:28:42.855523-04
b64322b4-9e09-4361-82d2-efb012a81bb7	69d348f2-f635-4acf-bf43-2735a5ef19c5	ZZTEST caracteristica 354521 editada P354521	ELIMINADO	2026-10-07 02:28:43.113594-04
0dbe1e8f-cbf2-457d-8684-135593091391	69d348f2-f635-4acf-bf43-2735a5ef19c5	ZZTEST caracteristica 355817 editada	ELIMINADO	2026-10-07 02:50:18.885819-04
168b3987-f688-4239-afb9-19335e96cb68	69d348f2-f635-4acf-bf43-2735a5ef19c5	ZZTEST caracteristica 355817 editada P355817	ELIMINADO	2026-10-07 02:50:19.21224-04
6c134c5e-4fbc-4463-ae4a-1f31fb0d162a	69d348f2-f635-4acf-bf43-2735a5ef19c5	ZZTEST caracteristica 392297 editada	ELIMINADO	2026-10-07 12:58:19.305271-04
bf5a2c10-a36a-4c2d-86b7-826d5e451fdf	69d348f2-f635-4acf-bf43-2735a5ef19c5	ZZTEST caracteristica 392297 editada P392297	ELIMINADO	2026-10-07 12:58:19.433595-04
\.


--
-- Data for Name: comportamiento; Type: TABLE DATA; Schema: sinb; Owner: sinagersat
--

COPY sinb.comportamiento (id, id_grupo, id_caracteristica, comportamiento, estado, creado_en) FROM stdin;
ea9c032f-c37c-489b-a7f8-5fc53d25b8d4	\N	57fe3a82-c3db-4679-9267-954579061513	Aullido ronco	ACTIVO	2026-10-03 11:49:36.747234-04
3e871337-fe2f-4aaa-9a4c-a98195bf5ab3	\N	57fe3a82-c3db-4679-9267-954579061513	Aullido incompleto	ACTIVO	2026-10-03 11:49:36.747234-04
7ad032bf-0c25-4986-bc31-393e58e6a130	\N	57fe3a82-c3db-4679-9267-954579061513	Aullido hacia adelante	ACTIVO	2026-10-03 11:49:36.747234-04
9cf41b17-fc82-4a16-a4ef-15ec224a437c	\N	57fe3a82-c3db-4679-9267-954579061513	Aullido de día	ACTIVO	2026-10-03 11:49:36.747234-04
ad6e6f20-04ff-4dff-a01c-6086d2d0bac3	\N	d4208890-6e0c-4a0a-945b-8962503a85aa	Parte alta	ACTIVO	2026-10-03 11:49:36.747234-04
506903de-041f-4d6c-9f10-070854c15579	\N	d4208890-6e0c-4a0a-945b-8962503a85aa	Parte baja	ACTIVO	2026-10-03 11:49:36.747234-04
ba01dcf5-7ccd-47f2-a746-35a27ee8b90b	\N	34582642-8693-4c98-9a17-59e412ef555a	Blanco	ACTIVO	2026-10-03 11:49:36.747234-04
9cd23a18-0ae9-454a-995d-33f34332b94b	\N	34582642-8693-4c98-9a17-59e412ef555a	Oscuro	ACTIVO	2026-10-03 11:49:36.747234-04
bc46d79e-9464-4362-b684-ac64b5d24bf3	\N	34582642-8693-4c98-9a17-59e412ef555a	Negro con manchas blancas y en monton	ACTIVO	2026-10-03 11:49:36.747234-04
b26a96ae-a6b0-4663-a561-4fc158504aa4	\N	34582642-8693-4c98-9a17-59e412ef555a	Líquido tipo diarrea	ACTIVO	2026-10-03 11:49:36.747234-04
3ca5228c-0522-4d21-9cb8-a0f18643b9c2	\N	6b46d9d4-d23b-4c1e-9e63-bf68df815440	Agosto	ACTIVO	2026-10-03 11:49:36.747234-04
ee82a1fb-a981-4fd3-94bb-eea8ccf4e8b4	\N	6b46d9d4-d23b-4c1e-9e63-bf68df815440	Septiembre	ACTIVO	2026-10-03 11:49:36.747234-04
7dacccd3-599e-4bd7-8107-c767fc9caba3	\N	6b46d9d4-d23b-4c1e-9e63-bf68df815440	Octubre	ACTIVO	2026-10-03 11:49:36.747234-04
f42eba8f-a7f3-4782-bf3e-0b55e27546f3	\N	12347216-2d19-47fb-94a7-98d6bb8e8262	Lugar alto	ACTIVO	2026-10-03 11:49:36.747234-04
8ac05fae-e05f-4127-b953-2e38b4761308	\N	12347216-2d19-47fb-94a7-98d6bb8e8262	Lugar bajo	ACTIVO	2026-10-03 11:49:36.747234-04
7311e01f-fd78-484f-8f80-75b2621c25a2	\N	b742ecc9-5bc6-4429-bce4-2b471db58120	Nido con clavos, paja y estiercol	ACTIVO	2026-10-03 11:49:36.747234-04
9c3334f9-e5f1-4ba3-9157-b16199f264c8	\N	ee41490b-b906-44cf-8583-105170581158	Color verde	ACTIVO	2026-10-03 11:49:36.747234-04
b55294e6-2b44-482c-9e23-3b8f2cff34bb	\N	ee41490b-b906-44cf-8583-105170581158	Color gris o plomo	ACTIVO	2026-10-03 11:49:36.747234-04
f8331191-ed3e-4b04-aded-e80fe7e504d4	\N	7aeaf331-a896-42bf-8732-14913300d046	Manchas grandes	ACTIVO	2026-10-03 11:49:36.747234-04
45242906-441b-48be-a41c-f9f463db6653	\N	81299475-2826-4ee0-bd8c-de7d54d29e85	No cantó ni gritó	ACTIVO	2026-10-03 11:49:36.747234-04
70694b24-0b86-4fbb-9f59-da1084f7072b	\N	3e88c6d2-c70c-4144-bd46-161db2c0f42d	Verde brilloso	ACTIVO	2026-10-03 11:49:36.747234-04
cc9f141e-1613-43d1-bb60-baae3a7a90fd	\N	7fb6f786-da46-42fb-a358-d9b5ceeb81d0	Vista al norte	ACTIVO	2026-10-03 11:49:36.747234-04
4f41d689-0f34-4649-98e5-77aae5086cd5	\N	7fb6f786-da46-42fb-a358-d9b5ceeb81d0	Vista al sur	ACTIVO	2026-10-03 11:49:36.747234-04
6b129582-ef10-4d3e-bc27-52c0713fb676	\N	1a5d8a14-0473-4c6a-9ab3-9c1806285ca5	Lugar intermedio	ACTIVO	2026-10-03 11:49:36.747234-04
667aa523-678a-4c21-bf13-bb2b8ff4c230	\N	1a5d8a14-0473-4c6a-9ab3-9c1806285ca5	Lugar bajo	ACTIVO	2026-10-03 11:49:36.747234-04
fe49831e-834e-4624-baef-48fe52243913	\N	27aef56d-5715-41d9-9a3f-7e12131c1844	No hay presencia de pajaritos	ACTIVO	2026-10-03 11:49:36.747234-04
7588741e-b417-47b3-a156-d71e272a4f71	\N	a4cba9cd-2db5-4528-8664-072c4b542ea2	No pusieron huevos	ACTIVO	2026-10-03 11:49:36.747234-04
957164cb-68fc-4864-8d0c-92de5ac605b8	\N	0ec4dc9d-64fa-4cf5-9be3-812c3e46bd39	Bolsa llena de huevos y azul	ACTIVO	2026-10-03 11:49:36.747234-04
c31b388e-4f2d-4f1b-b532-5872e535496a	\N	2bd0ec20-ae78-4420-b1bf-258109128b37	Parte alta del río	ACTIVO	2026-10-03 11:49:36.747234-04
fba3710c-1934-495e-9d97-aadaf5b76ffe	\N	2bd0ec20-ae78-4420-b1bf-258109128b37	Parte baja del río	ACTIVO	2026-10-03 11:49:36.747234-04
b86205dc-c210-483a-82f4-12f5e3e21d74	\N	ac788d4a-4cb4-4028-ad8d-916961f3b7ec	Al norte	ACTIVO	2026-10-03 11:49:36.747234-04
909430dc-bdec-4fe4-82c6-08bc2e60800b	\N	8330e1d3-b4b8-48b9-9e36-c6f3bff66ac0	1ra floración dañada	ACTIVO	2026-10-03 11:49:36.747234-04
019e76c9-1082-4646-a9f9-abb96f26fd67	\N	8330e1d3-b4b8-48b9-9e36-c6f3bff66ac0	1ra floración no dañada	ACTIVO	2026-10-03 11:49:36.747234-04
4cac8374-72f5-46f2-875b-b7a3f08633ca	\N	8330e1d3-b4b8-48b9-9e36-c6f3bff66ac0	2da floración dañada	ACTIVO	2026-10-03 11:49:36.747234-04
19dfca11-ef2a-4382-98d5-3d08298f2b44	\N	8330e1d3-b4b8-48b9-9e36-c6f3bff66ac0	2da floración no dañada	ACTIVO	2026-10-03 11:49:36.747234-04
557cbad3-3162-43ca-8dd5-5fb0e4407c9f	\N	8330e1d3-b4b8-48b9-9e36-c6f3bff66ac0	3ra floración dañada	ACTIVO	2026-10-03 11:49:36.747234-04
abc45673-a09d-46e8-b834-fb0674b91f64	\N	8330e1d3-b4b8-48b9-9e36-c6f3bff66ac0	3ra floración no dañada	ACTIVO	2026-10-03 11:49:36.747234-04
2a31b0db-7bba-4b10-86d5-eadbf0fa773c	\N	139f910c-af53-4617-a436-7e32ecb091a2	1ra floración dañada	ACTIVO	2026-10-03 11:49:36.747234-04
500b51ab-03d8-4789-ba8e-f177c881898a	\N	139f910c-af53-4617-a436-7e32ecb091a2	1ra floración no dañada	ACTIVO	2026-10-03 11:49:36.747234-04
7fc07bae-36c8-41cc-b953-f6eb8e4906b0	\N	139f910c-af53-4617-a436-7e32ecb091a2	2da floración dañada	ACTIVO	2026-10-03 11:49:36.747234-04
797411dc-7d7e-4a14-96fc-d6bfadc15e98	\N	139f910c-af53-4617-a436-7e32ecb091a2	2da floración no dañada	ACTIVO	2026-10-03 11:49:36.747234-04
81253f37-989a-4afa-9c06-f7408b5f3e8f	\N	139f910c-af53-4617-a436-7e32ecb091a2	3ra floración dañada	ACTIVO	2026-10-03 11:49:36.747234-04
929dc9e0-1e13-483a-9330-09f8fa1215aa	\N	139f910c-af53-4617-a436-7e32ecb091a2	3ra floración no dañada	ACTIVO	2026-10-03 11:49:36.747234-04
f5406e44-73e7-41ee-936b-d51759865300	\N	2693bafb-6367-4030-86c4-3a823b6e6c3e	Frutos normales	ACTIVO	2026-10-03 11:49:36.747234-04
348a0561-6d5d-4957-850c-7366f657b4e9	\N	2693bafb-6367-4030-86c4-3a823b6e6c3e	Frutos pequeños	ACTIVO	2026-10-03 11:49:36.747234-04
4ca2b77b-a701-4f82-831e-459c7681cdfa	\N	2693bafb-6367-4030-86c4-3a823b6e6c3e	Sin frutos	ACTIVO	2026-10-03 11:49:36.747234-04
e8442c93-01b1-444d-be7b-79b9a726cfc7	\N	de1f652c-ff6b-42a1-aafd-46b1009ce4ec	1ra floración dañada	ACTIVO	2026-10-03 11:49:36.747234-04
162c8e36-f312-4c9e-81c0-89023888457a	\N	de1f652c-ff6b-42a1-aafd-46b1009ce4ec	1ra floración no dañada	ACTIVO	2026-10-03 11:49:36.747234-04
7a3a27a8-6fa3-4e15-944a-430947181eea	\N	de1f652c-ff6b-42a1-aafd-46b1009ce4ec	2da floración dañada	ACTIVO	2026-10-03 11:49:36.747234-04
fd796a86-a372-4d57-b67a-b278799de77f	\N	de1f652c-ff6b-42a1-aafd-46b1009ce4ec	2da floración no dañada	ACTIVO	2026-10-03 11:49:36.747234-04
c6a7637a-9722-43ef-8223-3fe73c037107	\N	de1f652c-ff6b-42a1-aafd-46b1009ce4ec	3ra floración dañada	ACTIVO	2026-10-03 11:49:36.747234-04
cc407bbf-cb5f-4ee4-bb58-ef31302d4d8b	\N	de1f652c-ff6b-42a1-aafd-46b1009ce4ec	3ra floración no dañada	ACTIVO	2026-10-03 11:49:36.747234-04
9009f13b-59b9-4aa0-8d75-2f3161a9e4c1	\N	dee4e383-eb40-40a1-bfe3-0e6ccf82af69	Mucho	ACTIVO	2026-10-03 11:49:36.747234-04
e9223491-f468-47ef-a182-03b31faf589f	\N	dee4e383-eb40-40a1-bfe3-0e6ccf82af69	Normal	ACTIVO	2026-10-03 11:49:36.747234-04
16d508fd-4301-43f8-92c6-04f0afe8aa6f	\N	dee4e383-eb40-40a1-bfe3-0e6ccf82af69	Poco	ACTIVO	2026-10-03 11:49:36.747234-04
1ae80ae1-4d0b-4065-bb26-e079a611f43f	\N	dee4e383-eb40-40a1-bfe3-0e6ccf82af69	Sin flores	ACTIVO	2026-10-03 11:49:36.747234-04
2c271f9c-d3b7-4625-88df-f4753b13bca1	\N	4ea773c8-be7a-4500-9aaf-8656eaacb23c	Zonas altas	ACTIVO	2026-10-03 11:49:36.747234-04
30dbb068-d9ba-4d99-8608-e1ac90d92cbe	\N	4ea773c8-be7a-4500-9aaf-8656eaacb23c	Zonas bajas	ACTIVO	2026-10-03 11:49:36.747234-04
a4328b7c-d293-43c8-bf7e-3b7b3b97265b	\N	b366a9eb-307b-42fe-bc47-3d65e5d961ae	Sin afectación	ACTIVO	2026-10-03 11:49:36.747234-04
fc82f9be-3dcf-4a2e-ab7d-37fbb1dfd721	\N	b366a9eb-307b-42fe-bc47-3d65e5d961ae	Afectación por helada	ACTIVO	2026-10-03 11:49:36.747234-04
cc4b4b06-fcb5-4f3f-a9d9-cd9f76de5779	\N	75e2c13a-04ec-4c6f-94e9-17227b700a71	1ra floración dañada	ACTIVO	2026-10-03 11:49:36.747234-04
28ef1d13-2bc3-4ac5-b97b-803bc8114088	\N	75e2c13a-04ec-4c6f-94e9-17227b700a71	1ra floración no dañada	ACTIVO	2026-10-03 11:49:36.747234-04
175604bf-3d17-49f7-8f68-52505bdfcd04	\N	75e2c13a-04ec-4c6f-94e9-17227b700a71	2da floración dañada	ACTIVO	2026-10-03 11:49:36.747234-04
35bcb0f5-0b78-4920-ab24-faa757ff4e9a	\N	75e2c13a-04ec-4c6f-94e9-17227b700a71	2da floración no dañada	ACTIVO	2026-10-03 11:49:36.747234-04
a0c784d4-3f5e-46de-8e2a-78118ef1e39e	\N	75e2c13a-04ec-4c6f-94e9-17227b700a71	3ra floración dañada	ACTIVO	2026-10-03 11:49:36.747234-04
4294045c-c0d8-4fa0-a667-53f66f10a67f	\N	75e2c13a-04ec-4c6f-94e9-17227b700a71	3ra floración no dañada	ACTIVO	2026-10-03 11:49:36.747234-04
2ced69c9-2974-4589-b71b-2bd58bb2e689	\N	2ac81167-4912-4d34-9e24-9eb179a188ea	Abundante	ACTIVO	2026-10-03 11:49:36.747234-04
acd208aa-2dda-4fef-abd9-ffa26006fd30	\N	2ac81167-4912-4d34-9e24-9eb179a188ea	Regular	ACTIVO	2026-10-03 11:49:36.747234-04
89573cac-823b-4b3b-b51d-856eaf30326f	\N	2ac81167-4912-4d34-9e24-9eb179a188ea	Escasa	ACTIVO	2026-10-03 11:49:36.747234-04
fe495487-cdab-43cb-b05f-d5750c7affb1	\N	5a22bb87-fa54-4129-b942-724308c46257	Abundante	ACTIVO	2026-10-03 11:49:36.747234-04
efd5cde2-40de-4c0a-8032-12166d42ac79	\N	5a22bb87-fa54-4129-b942-724308c46257	Regular	ACTIVO	2026-10-03 11:49:36.747234-04
c31ba240-5a50-436e-bfd8-d5c901788cb1	\N	5a22bb87-fa54-4129-b942-724308c46257	Escasa	ACTIVO	2026-10-03 11:49:36.747234-04
9b7e9df8-f5e3-4233-b0c3-ceb8f5496699	\N	edb6b432-7854-4bc4-91b3-283b75f05d89	Agosto	ACTIVO	2026-10-03 11:49:36.747234-04
7c316b92-f608-4b9e-91a7-9afaec8fdb7c	\N	edb6b432-7854-4bc4-91b3-283b75f05d89	Septiembre	ACTIVO	2026-10-03 11:49:36.747234-04
024e0aa7-4b96-40d9-9daf-132b9398693d	\N	edb6b432-7854-4bc4-91b3-283b75f05d89	Octubre	ACTIVO	2026-10-03 11:49:36.747234-04
48c23159-2a91-4668-8e2b-80462c06c204	\N	a338c93f-27f4-4b41-8fd4-2f5f0f05732f	Verde oscuro	ACTIVO	2026-10-03 11:49:36.747234-04
a575a2f8-6c48-468b-8ea9-5a1e2615b2cf	\N	a338c93f-27f4-4b41-8fd4-2f5f0f05732f	Verde lechuga	ACTIVO	2026-10-03 11:49:36.747234-04
60ba36e2-3403-429c-ac17-2b9100f8e599	\N	a338c93f-27f4-4b41-8fd4-2f5f0f05732f	Café	ACTIVO	2026-10-03 11:49:36.747234-04
588eef53-3411-401c-b91c-581ee540de7d	\N	dce34c59-3caa-4bd4-b11d-0fae910b5abd	A la orilla	ACTIVO	2026-10-03 11:49:36.747234-04
8250869e-0e06-4b22-a819-149440b6324c	\N	dce34c59-3caa-4bd4-b11d-0fae910b5abd	Al medio	ACTIVO	2026-10-03 11:49:36.747234-04
e3ebb416-5dea-42ff-94f9-7474a548b11d	\N	dce34c59-3caa-4bd4-b11d-0fae910b5abd	Profundo	ACTIVO	2026-10-03 11:49:36.747234-04
4b04799d-b290-4162-bdcf-5e472e468f9f	\N	7be0c22f-9ae5-4873-a0a4-fbf34022d37d	Alga congelada	ACTIVO	2026-10-03 11:49:36.747234-04
3f7e315c-c6ab-4e38-81f2-90c698107b62	\N	7be0c22f-9ae5-4873-a0a4-fbf34022d37d	Alga no congelada	ACTIVO	2026-10-03 11:49:36.747234-04
8cb2cd41-ba21-4731-9abc-cfcae32b776c	\N	367e687a-49cf-44e7-82ef-03ba886fda5e	Mucho	ACTIVO	2026-10-03 11:49:36.747234-04
877ee350-3033-44ea-aacb-11e203c9a9f6	\N	367e687a-49cf-44e7-82ef-03ba886fda5e	Normal	ACTIVO	2026-10-03 11:49:36.747234-04
2fe0becf-3c2d-4b9d-8038-d7ac52dbb35b	\N	367e687a-49cf-44e7-82ef-03ba886fda5e	Poco	ACTIVO	2026-10-03 11:49:36.747234-04
f13ef07d-8791-44ed-882c-35e6d40b4c6f	\N	367e687a-49cf-44e7-82ef-03ba886fda5e	Sin flores	ACTIVO	2026-10-03 11:49:36.747234-04
cc356168-7dfa-4d5e-8eb2-d27051a24213	\N	e751a7bf-4763-4569-9072-390407079e09	Blanco pasankalla	ACTIVO	2026-10-03 11:49:36.747234-04
6836722d-efe4-4db2-a8a0-7d3bd287cb65	\N	e751a7bf-4763-4569-9072-390407079e09	Blanco amarillento	ACTIVO	2026-10-03 11:49:36.747234-04
512b451a-3f7c-467a-8591-c9167e92ed26	\N	401fe523-be37-4426-950c-72f356492b7a	Grandes	ACTIVO	2026-10-03 11:49:36.747234-04
c9a83802-c4f9-436d-9bd1-d8f409fba3bf	\N	401fe523-be37-4426-950c-72f356492b7a	Medianas	ACTIVO	2026-10-03 11:49:36.747234-04
b452027f-740d-4de1-ba96-ea73ca019a42	\N	401fe523-be37-4426-950c-72f356492b7a	Pequeñas	ACTIVO	2026-10-03 11:49:36.747234-04
344a13df-62ee-41b5-ba84-140a8a1342bb	\N	303af256-d9d6-4967-918e-aa0d46b0ea15	Verde oscuro	ACTIVO	2026-10-03 11:49:36.747234-04
bcb1dba1-33cd-42b2-8f10-c58212efec13	\N	303af256-d9d6-4967-918e-aa0d46b0ea15	Verde claro	ACTIVO	2026-10-03 11:49:36.747234-04
ad5af730-c39f-465c-aeaf-df7c58b0cda9	\N	7b9cfe60-94d2-4e0a-82b3-b2d203bed7a8	1ra floración dañada	ACTIVO	2026-10-03 11:49:36.747234-04
efe3cd97-fcd3-4ba6-9822-b70a722b0a2e	\N	7b9cfe60-94d2-4e0a-82b3-b2d203bed7a8	1ra floración no dañada	ACTIVO	2026-10-03 11:49:36.747234-04
39f1dd85-5bdb-42db-9113-9e6ec367ad5d	\N	7b9cfe60-94d2-4e0a-82b3-b2d203bed7a8	2da floración dañada	ACTIVO	2026-10-03 11:49:36.747234-04
cfd44a2f-e218-4fe8-8028-c44a5a789278	\N	7b9cfe60-94d2-4e0a-82b3-b2d203bed7a8	2da floración no dañada	ACTIVO	2026-10-03 11:49:36.747234-04
ed81b16a-5730-47c1-8956-8b48cd96391d	\N	7b9cfe60-94d2-4e0a-82b3-b2d203bed7a8	3ra floración dañada	ACTIVO	2026-10-03 11:49:36.747234-04
5e14edf6-87d3-4d85-b860-597fe954cad9	\N	7b9cfe60-94d2-4e0a-82b3-b2d203bed7a8	3ra floración no dañada	ACTIVO	2026-10-03 11:49:36.747234-04
77757f41-55ad-4c90-b3de-ffd2e30d9c22	\N	05c6207c-b386-4ea3-871c-c280f742581e	Redondo	ACTIVO	2026-10-03 11:49:36.747234-04
089de2e1-ce92-4010-bdba-f364b44aa36b	\N	05c6207c-b386-4ea3-871c-c280f742581e	Poco alargada	ACTIVO	2026-10-03 11:49:36.747234-04
9a1b521a-5ef9-407e-bacb-cff8c0384b15	\N	05c6207c-b386-4ea3-871c-c280f742581e	Alargado	ACTIVO	2026-10-03 11:49:36.747234-04
3c5e4dfc-a986-4beb-9cb9-a8ce8662b695	\N	75e2c13a-04ec-4c6f-94e9-17227b700a71	1ra floración dañada	ACTIVO	2026-10-03 11:49:36.747234-04
a95432dc-42de-497f-92df-a2f5dd5cede0	\N	75e2c13a-04ec-4c6f-94e9-17227b700a71	1ra floración no dañada	ACTIVO	2026-10-03 11:49:36.747234-04
d2f2984e-149a-41a9-b944-7198bea4b177	\N	75e2c13a-04ec-4c6f-94e9-17227b700a71	2da floración dañada	ACTIVO	2026-10-03 11:49:36.747234-04
9c4cc07a-c713-4abd-a241-27eea91f6919	\N	75e2c13a-04ec-4c6f-94e9-17227b700a71	2da floración no dañada	ACTIVO	2026-10-03 11:49:36.747234-04
58d1ebde-924e-45a1-bb30-636fc041bdd1	\N	75e2c13a-04ec-4c6f-94e9-17227b700a71	3ra floración dañada	ACTIVO	2026-10-03 11:49:36.747234-04
7b9925d5-f36f-4c42-b876-9aa1c8134298	\N	75e2c13a-04ec-4c6f-94e9-17227b700a71	3ra floración no dañada	ACTIVO	2026-10-03 11:49:36.747234-04
0732a982-b5f4-466e-b881-42b7beb19b94	\N	75e2c13a-04ec-4c6f-94e9-17227b700a71	1ra floración dañada	ACTIVO	2026-10-03 11:49:36.747234-04
2611f138-e865-46ad-89f6-91a360dacd6c	\N	75e2c13a-04ec-4c6f-94e9-17227b700a71	1ra floración no dañada	ACTIVO	2026-10-03 11:49:36.747234-04
051f0416-f64a-416f-9ad2-d71165c76884	\N	75e2c13a-04ec-4c6f-94e9-17227b700a71	2da floración dañada	ACTIVO	2026-10-03 11:49:36.747234-04
b8c2fa16-7592-44cf-adbf-12516609ec28	\N	75e2c13a-04ec-4c6f-94e9-17227b700a71	2da floración no dañada	ACTIVO	2026-10-03 11:49:36.747234-04
a991e017-e83b-4c0a-b214-db94d0b9322f	\N	75e2c13a-04ec-4c6f-94e9-17227b700a71	3ra floración dañada	ACTIVO	2026-10-03 11:49:36.747234-04
24036b5d-d9f3-44cb-b56f-b1a568c5cf7e	\N	75e2c13a-04ec-4c6f-94e9-17227b700a71	3ra floración no dañada	ACTIVO	2026-10-03 11:49:36.747234-04
c44979d6-6a72-469b-90ea-7c00dcc84a7e	\N	2ca17d6b-69a6-463b-871c-360322370eed	Tallo recto	ACTIVO	2026-10-03 11:49:36.747234-04
b78aaf5d-6854-4a23-94a3-c90c571dc257	\N	2ca17d6b-69a6-463b-871c-360322370eed	Tallo caido	ACTIVO	2026-10-03 11:49:36.747234-04
8ecdef3c-e0c2-49b7-99fd-1a330310e5a9	\N	59e59552-4746-43f7-8e0e-fe8e70f15682	En la punta	ACTIVO	2026-10-03 11:49:36.747234-04
6bdad180-79c7-4ba5-97c9-3d52e5eb9ab1	\N	59e59552-4746-43f7-8e0e-fe8e70f15682	En el centro	ACTIVO	2026-10-03 11:49:36.747234-04
cc8aa82f-2b44-41d1-aa7a-20c7633b3b92	\N	de1f652c-ff6b-42a1-aafd-46b1009ce4ec	1ra floración dañada	ACTIVO	2026-10-03 11:49:36.747234-04
d1e5aee1-f27c-45ba-a21e-42ba21932257	\N	de1f652c-ff6b-42a1-aafd-46b1009ce4ec	1ra floración no dañada	ACTIVO	2026-10-03 11:49:36.747234-04
7ec47028-cf8b-4fe5-a831-b2af31bcd312	\N	de1f652c-ff6b-42a1-aafd-46b1009ce4ec	2da floración dañada	ACTIVO	2026-10-03 11:49:36.747234-04
5a9e84ba-b9a4-48fe-bd80-52c26582b3b3	\N	de1f652c-ff6b-42a1-aafd-46b1009ce4ec	2da floración no dañada	ACTIVO	2026-10-03 11:49:36.747234-04
a55956d1-139a-4145-a34f-8aace7a66bb4	\N	de1f652c-ff6b-42a1-aafd-46b1009ce4ec	3ra floración dañada	ACTIVO	2026-10-03 11:49:36.747234-04
792532a7-69df-43c3-8aa4-939871780594	\N	de1f652c-ff6b-42a1-aafd-46b1009ce4ec	3ra floración no dañada	ACTIVO	2026-10-03 11:49:36.747234-04
fa0821ce-84b0-496c-b3ec-ce800f205030	\N	d7daee58-97f0-442f-936a-5be7d664371f	Inclinada hacia el Oeste	ACTIVO	2026-10-03 11:49:36.747234-04
bd723e97-18c5-42f3-bdd2-387c5feb1b1f	\N	d7daee58-97f0-442f-936a-5be7d664371f	Inclinada hacia el Este	ACTIVO	2026-10-03 11:49:36.747234-04
97de2ae0-0cc0-4ea5-a30f-ee6f78997ff1	\N	5b591048-2a1e-4fa6-87be-ca0f875b2d4a	Daño por helada	ACTIVO	2026-10-03 11:49:36.747234-04
6cee1723-e81e-45f8-936d-6be155c9601e	\N	5b591048-2a1e-4fa6-87be-ca0f875b2d4a	Daño por granizada	ACTIVO	2026-10-03 11:49:36.747234-04
e38fbeac-54fe-4563-85c8-c70a23599e2a	\N	5b591048-2a1e-4fa6-87be-ca0f875b2d4a	Daño por inundación	ACTIVO	2026-10-03 11:49:36.747234-04
2754f982-bc12-4d8e-96a2-13e4284b12a6	\N	12ffd842-1b7a-41e0-8d55-17097b95b15e	Mayor a tres días	ACTIVO	2026-10-03 11:49:36.747234-04
e6ca8025-b19c-4edc-b5d4-a7949b29095c	\N	12ffd842-1b7a-41e0-8d55-17097b95b15e	Menor a tres días	ACTIVO	2026-10-03 11:49:36.747234-04
f65b2ed7-1fa5-4f1c-bfea-c9680a5e4140	\N	060a2735-3acb-4447-b87c-04633eeb9503	En lugares secos	ACTIVO	2026-10-03 11:49:36.747234-04
976b42a0-4cd5-4c04-953c-602bf1273faa	\N	060a2735-3acb-4447-b87c-04633eeb9503	En lugares húmedos	ACTIVO	2026-10-03 11:49:36.747234-04
ed412b6b-f163-4f5a-bdec-d975fc88c229	\N	8330e1d3-b4b8-48b9-9e36-c6f3bff66ac0	Sin afectación por helada	ACTIVO	2026-10-03 11:49:36.747234-04
86b85419-f63d-4c7c-ac65-697d66bc99cf	\N	8330e1d3-b4b8-48b9-9e36-c6f3bff66ac0	Afectación por helada	ACTIVO	2026-10-03 11:49:36.747234-04
ec93b491-8d79-4ad4-bf3c-c2ae78048de9	\N	57fe3a82-c3db-4679-9267-954579061513	Aullido atorado	ACTIVO	2026-10-03 11:49:36.747234-04
5ea118db-90af-4ead-8533-ad0ac0873c4f	\N	57fe3a82-c3db-4679-9267-954579061513	Aullido casi completo	ACTIVO	2026-10-03 11:49:36.747234-04
b038de67-fd48-4963-960a-a4419e86fafa	\N	57fe3a82-c3db-4679-9267-954579061513	Aullido completo	ACTIVO	2026-10-03 11:49:36.747234-04
bcd57196-7a62-4189-a529-19c2cefc554a	\N	57fe3a82-c3db-4679-9267-954579061513	Aullido atrasado	ACTIVO	2026-10-03 11:49:36.747234-04
ce0ea9c1-2045-4d71-b2dd-fb0b41c01bf9	\N	d4208890-6e0c-4a0a-945b-8962503a85aa	Parte alta	ACTIVO	2026-10-03 11:49:36.747234-04
8559d0a5-7b0e-4a80-84a5-ccdfed6e4aee	\N	d4208890-6e0c-4a0a-945b-8962503a85aa	Parte baja	ACTIVO	2026-10-03 11:49:36.747234-04
36e8ad02-95d3-40fe-8302-9adb60622f52	\N	34582642-8693-4c98-9a17-59e412ef555a	Blanco	ACTIVO	2026-10-03 11:49:36.747234-04
4f33cce7-085d-472a-a841-3d2010140b12	\N	34582642-8693-4c98-9a17-59e412ef555a	Oscuro	ACTIVO	2026-10-03 11:49:36.747234-04
773beeaf-eed2-4df4-84b6-3320831ca59b	\N	34582642-8693-4c98-9a17-59e412ef555a	Negro con manchas blancas y en monton	ACTIVO	2026-10-03 11:49:36.747234-04
3b2ab779-645f-4b19-96a9-867448e9fa37	\N	34582642-8693-4c98-9a17-59e412ef555a	Líquido tipo diarrea	ACTIVO	2026-10-03 11:49:36.747234-04
87e6eb94-da3f-4e2c-ad75-bb8f97943bf5	\N	6b46d9d4-d23b-4c1e-9e63-bf68df815440	Agosto	ACTIVO	2026-10-03 11:49:36.747234-04
352fa6ed-a328-49b7-9e7f-9f30f731ef90	\N	6b46d9d4-d23b-4c1e-9e63-bf68df815440	Septiembre	ACTIVO	2026-10-03 11:49:36.747234-04
07cf6c97-46d3-4c9a-aefa-6a02756b746c	\N	6b46d9d4-d23b-4c1e-9e63-bf68df815440	Octubre	ACTIVO	2026-10-03 11:49:36.747234-04
4f1a1d9b-de03-462c-bd61-5f81af6691a6	\N	b742ecc9-5bc6-4429-bce4-2b471db58120	Nido solo con paja	ACTIVO	2026-10-03 11:49:36.747234-04
effa0a21-c3c4-497f-81f4-413e902bd989	\N	b742ecc9-5bc6-4429-bce4-2b471db58120	Nido con granos, cáscaras y piedras	ACTIVO	2026-10-03 11:49:36.747234-04
a4f8cb30-4c06-4e59-94db-c5afa9603a30	\N	7aeaf331-a896-42bf-8732-14913300d046	Manchas pequeñas	ACTIVO	2026-10-03 11:49:36.747234-04
5d7f4dc9-af2a-4e8c-8020-bf4845e6aab2	\N	81299475-2826-4ee0-bd8c-de7d54d29e85	Si cantó o gritó	ACTIVO	2026-10-03 11:49:36.747234-04
44bf24bb-0af4-4791-8a60-390aec3c8107	\N	3e88c6d2-c70c-4144-bd46-161db2c0f42d	Verde oscuro	ACTIVO	2026-10-03 11:49:36.747234-04
8f21f58a-befa-4e1d-ad2e-e22b6e9817f7	\N	1a5d8a14-0473-4c6a-9ab3-9c1806285ca5	Lugar alto	ACTIVO	2026-10-03 11:49:36.747234-04
2a54faa7-77c9-4354-9c4a-00ffa9c498b7	\N	27aef56d-5715-41d9-9a3f-7e12131c1844	Presencia de pajaritos en grupos	ACTIVO	2026-10-03 11:49:36.747234-04
160f9ae6-4fa1-4078-ba6c-92550a06dd41	\N	a4cba9cd-2db5-4528-8664-072c4b542ea2	Ya pusieron huevos	ACTIVO	2026-10-03 11:49:36.747234-04
adb31f7b-e0a1-4061-ab37-f0f68771cd73	\N	0ec4dc9d-64fa-4cf5-9be3-812c3e46bd39	Bolsa con pocos huevos y blanco	ACTIVO	2026-10-03 11:49:36.747234-04
5c1e5807-9145-40df-b7bc-27404a9a7a8f	\N	0ec4dc9d-64fa-4cf5-9be3-812c3e46bd39	Bolsa sin huevos	ACTIVO	2026-10-03 11:49:36.747234-04
7ea0e807-73cf-45f5-a7c0-613bc7292a77	\N	2bd0ec20-ae78-4420-b1bf-258109128b37	Parte alta del río	ACTIVO	2026-10-03 11:49:36.747234-04
584ce3fa-b941-4fab-b680-b76d96f5bb8f	\N	2bd0ec20-ae78-4420-b1bf-258109128b37	Parte baja del río	ACTIVO	2026-10-03 11:49:36.747234-04
ecbbdf04-4068-4102-a871-393ccd008fe2	\N	ac788d4a-4cb4-4028-ad8d-916961f3b7ec	Al sur	ACTIVO	2026-10-03 11:49:36.747234-04
23f2984c-7e9b-4dc5-a6c7-70c66fb23177	\N	b0e32201-48a6-43a2-979a-e4cd92f9ae1f	Presencia de vientos	ACTIVO	2026-10-03 11:49:36.747234-04
a1c9ecad-d25d-4fdc-8bc7-1a0ec237b798	\N	b0e32201-48a6-43a2-979a-e4cd92f9ae1f	Poco viento	ACTIVO	2026-10-03 11:49:36.747234-04
6119ed5c-b8e9-495f-b4bc-6670e6e5fb65	\N	9da39383-86e3-4a24-952b-fbcb8049a193	Con nubes	ACTIVO	2026-10-03 11:49:36.747234-04
6661c7a9-b859-4ff6-a7ee-01bfb7518842	\N	9da39383-86e3-4a24-952b-fbcb8049a193	Sin nubes	ACTIVO	2026-10-03 11:49:36.747234-04
325e5656-1ec0-42d6-a1bc-291168988eba	\N	9da39383-86e3-4a24-952b-fbcb8049a193	Con nubes	ACTIVO	2026-10-03 11:49:36.747234-04
d2c6a76d-4bfe-4560-93fe-8d215abcc1f6	\N	9da39383-86e3-4a24-952b-fbcb8049a193	Con nubes en la mañana y lluvia en la tarde	ACTIVO	2026-10-03 11:49:36.747234-04
fc0ef2cd-13ee-4fb0-9128-4655eb9cee8c	\N	9da39383-86e3-4a24-952b-fbcb8049a193	Sin nubes	ACTIVO	2026-10-03 11:49:36.747234-04
45ccf2a9-d304-456c-9674-9fdc601103c0	\N	9da39383-86e3-4a24-952b-fbcb8049a193	Con nubes	ACTIVO	2026-10-03 11:49:36.747234-04
3ef74fd9-14d8-4855-9fdf-c84bb8f243a5	\N	9da39383-86e3-4a24-952b-fbcb8049a193	Sin nubes	ACTIVO	2026-10-03 11:49:36.747234-04
2bddc9a1-0e48-40b2-9571-5ebb7a8fcfd7	\N	80730e3b-5d50-46c7-abed-932f0df6828e	Ausencia de escarcha antes de salir el sol	ACTIVO	2026-10-03 11:49:36.747234-04
6eec67a7-716a-428c-8843-fa9fb3299c16	\N	80730e3b-5d50-46c7-abed-932f0df6828e	Presencia de escarcha antes de salir el sol	ACTIVO	2026-10-03 11:49:36.747234-04
9bd99341-b1fa-407d-9726-141a829c6acc	\N	27aef56d-5715-41d9-9a3f-7e12131c1844	Con lluvia	ACTIVO	2026-10-03 11:49:36.747234-04
09962b30-bb64-410c-baa3-85e454dd57e4	\N	27aef56d-5715-41d9-9a3f-7e12131c1844	Sin lluvuia	ACTIVO	2026-10-03 11:49:36.747234-04
74a601da-27e9-468c-8066-2bf0438ea37c	\N	b0e32201-48a6-43a2-979a-e4cd92f9ae1f	Color del arco iris opaco	ACTIVO	2026-10-03 11:49:36.747234-04
52b6fdb4-93d0-40dc-af7d-752db5be5565	\N	82685de8-8ef7-4762-ad8d-69cdc788637a	Con nevadas	ACTIVO	2026-10-03 11:49:36.747234-04
e9dc9e49-079a-4d0f-b153-19f6c08ce659	\N	82685de8-8ef7-4762-ad8d-69cdc788637a	Sin nevadas	ACTIVO	2026-10-03 11:49:36.747234-04
e6ac9161-8372-40d9-b09e-3206cc7b6971	\N	a481aac6-87b7-4ec4-a02e-10c4721b6d53	No sale antes del 3 de mayo 	ACTIVO	2026-10-03 11:49:36.747234-04
8252181a-dda1-4de1-81bd-8f928e802d59	\N	a481aac6-87b7-4ec4-a02e-10c4721b6d53	Sale antes del 3 de mayo	ACTIVO	2026-10-03 11:49:36.747234-04
b97ead9f-a6fc-46a6-ac44-2a282e9b7e71	\N	a481aac6-87b7-4ec4-a02e-10c4721b6d53	No sale el 3 de mayo	ACTIVO	2026-10-03 11:49:36.747234-04
31bec0f4-a146-45b2-b01f-810575d9fd9a	\N	a481aac6-87b7-4ec4-a02e-10c4721b6d53	Sale el 3 de mayo	ACTIVO	2026-10-03 11:49:36.747234-04
67a66bac-a137-47f7-bb07-ec06c4ca4141	\N	c630c1e3-95cb-48a9-8f35-cb5a4f4ee630	Estrellas grandes y brillosas	ACTIVO	2026-10-03 11:49:36.747234-04
59e17668-0929-4b1d-93d9-58f6c22adcf7	\N	c630c1e3-95cb-48a9-8f35-cb5a4f4ee630	Estrellas pequeñas y opacas	ACTIVO	2026-10-03 11:49:36.747234-04
dfb4a7a0-3681-429d-9671-18c72217fbfd	\N	ff65b67f-0d2c-4e84-bcd3-d853febfb468	Floración dañada	ACTIVO	2026-10-03 11:49:36.747234-04
b37966ff-0661-44e1-b755-e44d25cd8714	\N	ff65b67f-0d2c-4e84-bcd3-d853febfb468	Floración no afectada	ACTIVO	2026-10-03 11:49:36.747234-04
45c6624b-d22c-4472-a83a-c81cf9bfbd2d	\N	ed52ce1c-6b2e-4df4-a7f0-b479f8ae15d7	Cantidad buena de flores	ACTIVO	2026-10-03 11:49:36.747234-04
18e21205-d47a-4a32-ba80-c3fe5bbd0ca7	\N	ed52ce1c-6b2e-4df4-a7f0-b479f8ae15d7	Buena floración	ACTIVO	2026-10-03 11:49:36.747234-04
c0cc9d1e-3f3a-4acd-b0df-1608fc85f61e	\N	36ad4594-a6d9-44da-8732-a7688cd1f3cb	Estrellas grandes	ACTIVO	2026-10-03 11:49:36.747234-04
dcb9cff5-3826-499a-9127-69c8ad999e81	\N	36ad4594-a6d9-44da-8732-a7688cd1f3cb	Estrellas pequeñas	ACTIVO	2026-10-03 11:49:36.747234-04
2ff158ad-6120-4bce-b3ab-f024ef2bd857	\N	36ad4594-a6d9-44da-8732-a7688cd1f3cb	Estrellas mezcladas (grandes y pequeñas)	ACTIVO	2026-10-03 11:49:36.747234-04
9a00a7e6-7748-490f-8bf7-b7a01d171ca0	\N	888a0445-b016-45f8-b5bd-f93f1a0df73d	Nacimiento en Espíritu	ACTIVO	2026-10-03 11:49:36.747234-04
169d7548-33e1-4257-b1be-05591697bc28	\N	888a0445-b016-45f8-b5bd-f93f1a0df73d	Nacimiento en Corpus Cristi	ACTIVO	2026-10-03 11:49:36.747234-04
86b608e7-98b3-4cf8-bdf7-98c2a9248e53	\N	888a0445-b016-45f8-b5bd-f93f1a0df73d	Nacimiento anticipado	ACTIVO	2026-10-03 11:49:36.747234-04
429e2fa7-9145-4e7b-90a7-49d9047fd22d	\N	80730e3b-5d50-46c7-abed-932f0df6828e	Presencia de escarcha debajo de las piedras	ACTIVO	2026-10-03 11:49:36.747234-04
965b5a81-e8b5-46bf-a4d2-7a862b402233	\N	d7fa46ae-75fc-4493-80ae-39a37a9615f4	Copos muy granulados	ACTIVO	2026-10-03 11:49:36.747234-04
94b02c92-ca90-40b5-bf9a-4a8cf44cafdf	\N	d7fa46ae-75fc-4493-80ae-39a37a9615f4	Copos poco granulados	ACTIVO	2026-10-03 11:49:36.747234-04
8cbceb74-aea8-4439-a1e2-652b9b9337b0	\N	d7fa46ae-75fc-4493-80ae-39a37a9615f4	Copos no granulados	ACTIVO	2026-10-03 11:49:36.747234-04
347edacd-2965-408a-96b3-71e060324a6d	\N	b0e32201-48a6-43a2-979a-e4cd92f9ae1f	Color nítido del Arco iris	ACTIVO	2026-10-03 11:49:36.747234-04
74dcb7d8-82fa-4c45-92c2-3bf421e88bc8	\N	b0e32201-48a6-43a2-979a-e4cd92f9ae1f	Altura del arco iris	ACTIVO	2026-10-03 11:49:36.747234-04
693d485f-53f5-4bcc-ac50-f19f9556cd89	\N	c7cbce81-9bcd-4e68-8422-ae8a882e8dde	Formación del arco iris  alto	ACTIVO	2026-10-03 11:49:36.747234-04
74b2d657-ca56-4207-a23c-bc99eacbd9ab	\N	c7cbce81-9bcd-4e68-8422-ae8a882e8dde	Formación del arco iris altura regular	ACTIVO	2026-10-03 11:49:36.747234-04
74beea07-02cf-4859-a384-e3d2e4e49fa2	\N	62055229-08d9-448f-88dd-e70fc12ad19b	Formación del arco iris en el cerro	ACTIVO	2026-10-03 11:49:36.747234-04
891bee72-1428-4200-b550-6b8e2d6a3c7a	\N	f0347f7b-82c7-4557-8292-46431e14a94c	Llegada de flamencos en grupos	ACTIVO	2026-10-03 11:49:36.747234-04
e7f93396-f3a2-4214-842b-9be9a97f7c82	\N	4e8aa090-64a9-43a1-8f9c-79d742040f82	Heces del ratón color café	ACTIVO	2026-10-03 11:49:36.747234-04
16c5cb72-173f-4f84-95c8-44cfaea0af13	\N	2f9f8828-24b5-4fbd-87af-ddb5e21aaba1	Presencia de Lana de oveja en el nido	ACTIVO	2026-10-03 11:49:36.747234-04
79694e5e-029f-43bf-a779-06287a73e598	\N	2f9f8828-24b5-4fbd-87af-ddb5e21aaba1	Ausencia de lana de oveja en el nido	ACTIVO	2026-10-03 11:49:36.747234-04
30575ba2-3247-4c4d-9ca2-906363abf822	\N	b0e32201-48a6-43a2-979a-e4cd92f9ae1f	Se observaron a las aves en los sembradíos	ACTIVO	2026-10-03 11:49:36.747234-04
8d44c763-daf5-4b29-b41b-f610af923ffa	\N	f8c03b3f-daff-4f50-a97b-ff21e0c82312	Canto en la mañana	ACTIVO	2026-10-03 11:49:36.747234-04
1f03d26f-b90d-4fcc-ab18-5f0993a26e2f	\N	46040a76-2d32-4def-a4b1-ac91a56138d7	Menor multiplicación de los peces	ACTIVO	2026-10-03 11:49:36.747234-04
4e99d9c9-c3ee-464c-9b86-04b0924a46d8	\N	6cfefa91-5455-41d7-abd7-6f6165b92a5f	Mayor altura	ACTIVO	2026-10-03 11:49:36.747234-04
c638610c-a870-44ee-b822-b23c86a43cd2	\N	6cfefa91-5455-41d7-abd7-6f6165b92a5f	Altura media	ACTIVO	2026-10-03 11:49:36.747234-04
e4bb3822-90be-453f-bec6-0ccb540e9f58	\N	6cfefa91-5455-41d7-abd7-6f6165b92a5f	Menor altura (muy próxima al agua)	ACTIVO	2026-10-03 11:49:36.747234-04
52a3c6bd-d82f-425f-b59e-84930f363f74	\N	1a5d8a14-0473-4c6a-9ab3-9c1806285ca5	Nido en medio de la thola	ACTIVO	2026-10-03 11:49:36.747234-04
ff96780b-054b-4c62-a6b2-3884bcb3f275	\N	1a5d8a14-0473-4c6a-9ab3-9c1806285ca5	Nido en el suelo	ACTIVO	2026-10-03 11:49:36.747234-04
016af945-94c0-46b8-8db7-261951d612b6	\N	9d44f9a8-5b11-4f66-a7b6-8ccb9ffa7b42	Floración completa	ACTIVO	2026-10-03 11:49:36.747234-04
78b0f1cd-6016-4309-b228-1d2e0bd6d7f5	\N	9d44f9a8-5b11-4f66-a7b6-8ccb9ffa7b42	Poca floración	ACTIVO	2026-10-03 11:49:36.747234-04
bd7f3cba-d040-4ed9-9920-c9b620f23ce6	\N	e6b399ca-2407-4408-b8c5-f6e51d9d1621	Flores agrupadas	ACTIVO	2026-10-03 11:49:36.747234-04
a4ccb38b-736f-4d82-b019-392d7bbb71de	\N	eebac7da-6fc3-4f06-ab4b-967bf5247f73	Construyó su casa en cuatros etapas	ACTIVO	2026-10-03 11:49:36.747234-04
ee44a9c0-55ce-4cc7-af1d-f6755499b0c5	\N	9c5e877b-0860-43ed-9e48-809313f1b453	No hay floración a tiempo	ACTIVO	2026-10-03 11:49:36.747234-04
d4370216-6e34-41e5-96c9-cd18887a69a8	\N	f73453df-e379-4ad5-ad9f-6fc773ece252	Primer flujo de sabia lavada por la lluvia	ACTIVO	2026-10-03 11:49:36.747234-04
2f5cc8d1-c6bc-429d-8a20-af1a08f687fb	\N	f73453df-e379-4ad5-ad9f-6fc773ece252	Primer flujo de sabia no fue lavada por la lluvia	ACTIVO	2026-10-03 11:49:36.747234-04
6e177fa0-def4-4a21-85c0-4b9645821993	\N	f73453df-e379-4ad5-ad9f-6fc773ece252	Segundo flujo de sabia lavada por la lluvia	ACTIVO	2026-10-03 11:49:36.747234-04
ca8734bc-0700-4ecb-93ff-d1a6221929dd	\N	f73453df-e379-4ad5-ad9f-6fc773ece252	Seguno flujo de sabia no fue lavada por la lluvia	ACTIVO	2026-10-03 11:49:36.747234-04
5ad4ee62-26a7-4b60-ba35-00863bad8d5a	\N	cec8e69d-ac2e-4e76-945f-67be031a7122	El flujo de savia caía como llovizna	ACTIVO	2026-10-03 11:49:36.747234-04
1bb390c8-0d77-441c-b5f4-c9d591ecfa6a	\N	cec8e69d-ac2e-4e76-945f-67be031a7122	El flujo de savia era regular	ACTIVO	2026-10-03 11:49:36.747234-04
e9590078-fdeb-4def-958b-fef9449d214b	\N	9c5e877b-0860-43ed-9e48-809313f1b453	Floración adelantada	ACTIVO	2026-10-03 11:49:36.747234-04
5b31e28e-4a1e-4dc4-b2eb-8540ed534a50	\N	9c5e877b-0860-43ed-9e48-809313f1b453	Floración retrasada	ACTIVO	2026-10-03 11:49:36.747234-04
3a510f7d-3f69-4612-8d3e-a18c34744503	\N	b8053d48-f262-42a5-bb30-0c5a2c6851a5	No hubo aullido	ACTIVO	2026-10-03 11:49:36.747234-04
03f3ff54-167a-45a8-8a19-1edca566d848	\N	200f3f26-cfea-47aa-8a36-db890c5da5fc	Vientos muy fuertes	ACTIVO	2026-10-03 11:49:36.747234-04
7c452278-c8e2-40ce-9d55-a0f77fd7b58b	\N	46040a76-2d32-4def-a4b1-ac91a56138d7	Mayor multiplicación de peces	ACTIVO	2026-10-03 11:49:36.747234-04
e550ac0a-247a-4c8f-9bc9-fbfcf8cfb1a4	\N	4baa03ae-6383-45c5-966a-4ed2b5db9f0b	Se presentaron lluvias en septiembre	ACTIVO	2026-10-03 11:49:36.747234-04
acb2810e-0621-40f6-8558-b1397dc7b88e	\N	4baa03ae-6383-45c5-966a-4ed2b5db9f0b	Se presentaron lluvias el 19 de marzo	ACTIVO	2026-10-03 11:49:36.747234-04
697345a3-f2e7-4816-8156-cbbde92d2fee	\N	4baa03ae-6383-45c5-966a-4ed2b5db9f0b	Se presentaron lluvias en la primera semana de noviembre	ACTIVO	2026-10-03 11:49:36.747234-04
9e4f9a5b-fced-460c-8780-292233d9840a	\N	2baffc7f-5ea5-455b-9cf8-a5460d83a422	Se presentaron nubes el 1 de enero	ACTIVO	2026-10-03 11:49:36.747234-04
ad788b2b-c169-45e1-a1c9-9ef024d9f7e4	\N	2baffc7f-5ea5-455b-9cf8-a5460d83a422	Se presentaron nubes el 19 de marzo	ACTIVO	2026-10-03 11:49:36.747234-04
423702f2-59ec-421f-af8d-14b82606f3cf	\N	2baffc7f-5ea5-455b-9cf8-a5460d83a422	Se presentaron nubes el 2 de septiembre	ACTIVO	2026-10-03 11:49:36.747234-04
25973aa4-468f-4972-b500-b150872a2c54	\N	3f438699-2d22-4606-8a9d-daecbed51a2e	Se presentaron pocas nubes	ACTIVO	2026-10-03 11:49:36.747234-04
0cb31eee-7f77-4c8a-b2cb-3b3c7d1f6e21	\N	c4752927-2b2f-43d2-abbc-42073540336b	Inclinada hacia el norte	ACTIVO	2026-10-03 11:49:36.747234-04
cdcb84e9-b0ca-4989-9a55-d9b1b87f3380	\N	5a22bb87-fa54-4129-b942-724308c46257	Frutos abundantes	ACTIVO	2026-10-03 11:49:36.747234-04
220fe43b-2fc9-47f7-924f-39af3faa6cde	\N	94abc3cd-c174-44b2-a69a-451c398b635b	La nevada de julio mojó las flores del sancayo	ACTIVO	2026-10-03 11:49:36.747234-04
38e29ff9-517b-415b-ac28-6f529d2624f2	\N	5a22bb87-fa54-4129-b942-724308c46257	Frutos escasos	ACTIVO	2026-10-03 11:49:36.747234-04
a268c3c7-903f-4264-b749-e236c4bf4eff	\N	fd7d8ba0-5e05-4bd3-8f3a-0a7ed2aa95ef	Tono "tupo jukhu sará , irasita apacita"	ACTIVO	2026-10-03 11:49:36.747234-04
abaa4085-b0ca-4175-80af-0b4feefb6dbc	\N	fd7d8ba0-5e05-4bd3-8f3a-0a7ed2aa95ef	Tono “tuxuwaca, tuxuwaca”	ACTIVO	2026-10-03 11:49:36.747234-04
e33ee580-cca1-444a-a3c3-22135026e3b4	\N	5a22bb87-fa54-4129-b942-724308c46257	Frutos en regular cantidad	ACTIVO	2026-10-03 11:49:36.747234-04
18ad5d3a-63b1-4c14-b485-33a52ba6fad1	\N	5a22bb87-fa54-4129-b942-724308c46257	Sin frutos	ACTIVO	2026-10-03 11:49:36.747234-04
ef29d631-6f7c-45fe-91af-f7815d2b2ba7	\N	a21d2346-2745-4668-a342-6b612ae63e81	Presencia de escarcha	ACTIVO	2026-10-03 11:49:36.747234-04
e65e20d5-f101-41c7-b252-e2b1247cacd5	\N	a21d2346-2745-4668-a342-6b612ae63e81	Ausencia de escarcha	ACTIVO	2026-10-03 11:49:36.747234-04
56145dde-f6d4-4d8d-a72b-768f9c862a57	\N	3460bb1b-3dfc-4610-9b84-4e80ca828acc	Inclinación hacia el norte	ACTIVO	2026-10-03 11:49:36.747234-04
dd3cbead-f7be-4dbc-ba75-51011591b2b1	\N	434b90d3-af9d-422e-a6c9-7b1cc56a0c1e	Cielo despejado	ACTIVO	2026-10-03 11:49:36.747234-04
9f660e4c-496a-46de-9628-2f87f4b8b898	\N	434b90d3-af9d-422e-a6c9-7b1cc56a0c1e	Cielo con nube	ACTIVO	2026-10-03 11:49:36.747234-04
e50698df-aa67-4ff6-b0ab-58ebe574591f	\N	52556dfe-743d-45aa-a0aa-dd2cd742bb19	Cielo despejado	ACTIVO	2026-10-03 11:49:36.747234-04
d579b2fa-08d8-4c55-a218-f729a77c6757	\N	52556dfe-743d-45aa-a0aa-dd2cd742bb19	Poca nube	ACTIVO	2026-10-03 11:49:36.747234-04
f446345c-2c2f-46ea-9eb7-862e578eea4f	\N	52556dfe-743d-45aa-a0aa-dd2cd742bb19	Mucha nube	ACTIVO	2026-10-03 11:49:36.747234-04
22344ebc-7fa2-44f5-a447-45fe7e117bed	\N	15655c98-aaeb-4413-892d-4f94ffd8a355	Floración despuntado	ACTIVO	2026-10-03 11:49:36.747234-04
62df6c44-813c-4836-91d2-e292854237dc	\N	812da77b-0777-4551-8b46-5c4fed0b5836	Flor orientada al oeste	ACTIVO	2026-10-03 11:49:36.747234-04
4a659837-0e6d-4bb8-b91d-33bf94f73b15	\N	a45060c9-e811-40c0-936a-52efd7fbaac6	Flores secas en la punta	ACTIVO	2026-10-03 11:49:36.747234-04
fc9bdcb6-69a9-48b3-a24c-228731c42e12	\N	434b90d3-af9d-422e-a6c9-7b1cc56a0c1e	Poca nube al finalizar agosto	ACTIVO	2026-10-03 11:49:36.747234-04
9dbabcc1-fcd0-4af4-8b01-d592ca40398a	\N	6a13289b-9713-4920-ace2-12a878807688	Pocas flores	ACTIVO	2026-10-03 11:49:36.747234-04
10ad1de6-0db3-41e1-9948-cf36f3add777	\N	6a13289b-9713-4920-ace2-12a878807688	Muchas flores	ACTIVO	2026-10-03 11:49:36.747234-04
ff9d1d6e-6ef7-41ed-911e-83d38a8b49b3	\N	d310ddcb-ef83-4f4c-b1e9-1a0839ba54d1	Pocas flores	ACTIVO	2026-10-03 11:49:36.747234-04
dd67aab0-7a74-4299-aef4-03337b5ee4e4	\N	d310ddcb-ef83-4f4c-b1e9-1a0839ba54d1	Muchas flores	ACTIVO	2026-10-03 11:49:36.747234-04
317e66f7-bb21-487c-96b2-4dc38c4c6a0a	\N	3460bb1b-3dfc-4610-9b84-4e80ca828acc	Inclinación de la cruz del sur al Oeste	ACTIVO	2026-10-03 11:49:36.747234-04
99814e5c-befb-4172-aa7e-d27166d1d2d9	\N	434b90d3-af9d-422e-a6c9-7b1cc56a0c1e	Cielo despejado color blanquiso	ACTIVO	2026-10-03 11:49:36.747234-04
5e36bc7d-1f50-4576-9285-0a1129c7faed	\N	812da77b-0777-4551-8b46-5c4fed0b5836	La floración de la ulumpiña  florecio con dirección al lago	ACTIVO	2026-10-03 11:49:36.747234-04
7515223f-032a-401b-8cbb-578d2515aa21	\N	9da39383-86e3-4a24-952b-fbcb8049a193	El 19 de marzo el cielo estaba nublado con presencia de chubascos	ACTIVO	2026-10-03 11:49:36.747234-04
5b3cec0b-1d64-4ffa-a706-6b1b2253d9f6	\N	2baffc7f-5ea5-455b-9cf8-a5460d83a422	el 02 de mayo el cielo estaba totalmente nublado con presencia de poca lluvia	ACTIVO	2026-10-03 11:49:36.747234-04
9efa70df-928a-4692-a0ab-1b8d4eab8e8e	\N	2baffc7f-5ea5-455b-9cf8-a5460d83a422	El 01 de agosto el cielo estaba totalmente despejado sin presencia de nubes con vientos normales del Norte al Sur por la mañana y por la tarde con vientos fuertes  de Este a Oeste tambien con presencia de helada fuerte	ACTIVO	2026-10-03 11:49:36.747234-04
ab60f575-e0bd-43af-9926-551e075fb3c4	\N	2baffc7f-5ea5-455b-9cf8-a5460d83a422	El 15 de agosto (Asunción) el cielo estaba despejado con presencia de vientos normales del Norte al Sur por la tarde con vientos fuertes del Norte al Este	ACTIVO	2026-10-03 11:49:36.747234-04
af45996e-92e6-4111-97bf-92db7075a2a3	\N	9da39383-86e3-4a24-952b-fbcb8049a193	El dia del padre el cielo estaba despejado parcialmente con presencia de pocas nubes	ACTIVO	2026-10-03 11:49:36.747234-04
b0fef833-bf10-4e6f-b936-1350fb5dd9e5	\N	e4bc4d2a-188a-42a5-997b-90447c04cc3f	El 21 de junio la luna salio un poco antes que el sol se entro y luego volvio a salir y se miraron frente a frente	ACTIVO	2026-10-03 11:49:36.747234-04
85342489-e95d-4053-9dd7-21eb81bed178	\N	207f8eab-c056-49b6-8196-3e8a97994369	El humo estaba ubicado en las laderas	ACTIVO	2026-10-03 11:49:36.747234-04
25881c75-7497-44ec-81c2-ad6f8224867e	\N	2ac81167-4912-4d34-9e24-9eb179a188ea	La primera floración de la tola fue en abundancia y no le esta afectando la helada	ACTIVO	2026-10-03 11:49:36.747234-04
9a031934-87c1-4e7b-83dc-0d05c6c930ba	\N	9c5e877b-0860-43ed-9e48-809313f1b453	La primera floración de la t`ula fue en abundancia y no le esta afectando la helada	ACTIVO	2026-10-03 11:49:36.747234-04
2dd81129-59ea-4fca-8fa7-596d14329fa1	\N	828783ed-06c0-4e93-a2db-307eaee13ab9	Se mantuvo la floración, no fue afectado por la helada	ACTIVO	2026-10-03 11:49:36.747234-04
422b3f86-ab40-42c4-b0b3-617efa95fd26	\N	322985ac-5067-4053-b86f-e930b8b84a1a	El desarrollo y la floración de la phuscalla fue regular	ACTIVO	2026-10-03 11:49:36.747234-04
65a8310c-270d-4ced-818b-cb8bd74af393	\N	f73453df-e379-4ad5-ad9f-6fc773ece252	La flor fue afectada tanto por la lluvia como por los vientos	ACTIVO	2026-10-03 11:49:36.747234-04
af774814-eea3-4361-b851-a50c941a5522	\N	21a64011-3c97-4021-a77a-7e799a9a5be4	Cola con terminación puteaguda	ACTIVO	2026-10-03 11:49:36.747234-04
4746668f-15fa-4b95-b397-2cb2f195cc01	\N	3184978a-331a-4044-8238-24f5bdfeb519	Lluvias fuertes	ACTIVO	2026-10-03 11:49:36.747234-04
251b3da3-8eff-483c-a82c-4b111ca4e39a	\N	0c83038a-47d2-4a01-8076-e86e0d5d1983	No se presentaron lluvias para San José	ACTIVO	2026-10-03 11:49:36.747234-04
b70a878d-d36d-49a6-81ea-f2cdd394634b	\N	0c83038a-47d2-4a01-8076-e86e0d5d1983	No se presentaron lluvias en los primeros días de agosto	ACTIVO	2026-10-03 11:49:36.747234-04
b0e3c5c9-bae7-4d91-9ae9-ae137d9cb8c3	\N	064bc270-e994-4f7a-8dd0-1e5754027f9f	Muchas nubes	ACTIVO	2026-10-03 11:49:36.747234-04
1fd09ef2-306d-4b78-b46c-e5c8863429f7	\N	064bc270-e994-4f7a-8dd0-1e5754027f9f	Pocas nubes	ACTIVO	2026-10-03 11:49:36.747234-04
26d7e084-eb7d-4842-979c-6f774a44e978	\N	fedb07be-c15d-46a9-83b3-245741965a60	Vientos fuertes	ACTIVO	2026-10-03 11:49:36.747234-04
37e5ad19-e45c-4ec4-9744-7b172674fd70	\N	03d95c9a-a397-48ff-a1e7-44a0c6644fd8	Vientos del este (De Brasil)	ACTIVO	2026-10-03 11:49:36.747234-04
63aeef7b-aab0-42f7-8e7a-5bc116a373e1	\N	03d95c9a-a397-48ff-a1e7-44a0c6644fd8	Intensidad de los vientos	ACTIVO	2026-10-03 11:49:36.747234-04
e80b00c8-1b1a-4acb-8dea-7cda7b1c0782	\N	03d95c9a-a397-48ff-a1e7-44a0c6644fd8	Vientos del norte (De Perú)	ACTIVO	2026-10-03 11:49:36.747234-04
50cf28e9-ad6e-4b50-bc90-a99e450db2aa	\N	5146b5e6-67a8-4562-89d8-e2ad08671341	Poco viento	ACTIVO	2026-10-03 11:49:36.747234-04
b60bc466-759c-45fc-a201-a9fd2756f006	\N	8e13bc86-e544-4d7a-98ae-7ccc3f79dac7	Mucho viento	ACTIVO	2026-10-03 11:49:36.747234-04
0c3cd763-9dfb-4b3d-83d1-a80463d5a664	\N	8e13bc86-e544-4d7a-98ae-7ccc3f79dac7	Poco viento	ACTIVO	2026-10-03 11:49:36.747234-04
9dc9ed68-5883-4785-9443-c0cce122a410	\N	3f438699-2d22-4606-8a9d-daecbed51a2e	Nubes en la mañana y lluvias por la tarde	ACTIVO	2026-10-03 11:49:36.747234-04
2cee2e1f-4f42-42a9-864c-19c73640db0a	\N	cc328c7e-4f61-4d73-b426-37c7e005c75f	El lunes de carnaval estaba nublado y el martes de carnaval llovió	ACTIVO	2026-10-03 11:49:36.747234-04
22a8f693-b1b6-407d-ba8d-95f766ac4c90	\N	ecfafe4d-e13c-4f60-92f7-978447f2fe1c	El lunes de carnaval estaba nublado y el martes de carnaval llovio	ACTIVO	2026-10-03 11:49:36.747234-04
ea6e0ffc-df60-45bd-b970-5dc80db81707	\N	207f8eab-c056-49b6-8196-3e8a97994369	Humo concentrado en zonas bajas	ACTIVO	2026-10-03 11:49:36.747234-04
2a5e24b9-1031-4e9f-8d0c-137b0a631a7a	\N	3f438699-2d22-4606-8a9d-daecbed51a2e	El día del padre estaba nublado	ACTIVO	2026-10-03 11:49:36.747234-04
6c89da6e-a14d-40dc-ac6c-565e4b772c0b	\N	e4bc4d2a-188a-42a5-997b-90447c04cc3f	El jueves santo la luna salió atrasado	ACTIVO	2026-10-03 11:49:36.747234-04
dac7fae5-1b9e-4ae2-975a-3b58fc3cb83f	\N	064bc270-e994-4f7a-8dd0-1e5754027f9f	El 01 de agosto por la tarde estaba nublado	ACTIVO	2026-10-03 11:49:36.747234-04
140166cd-7cb8-4ddc-83e1-40624f0738fa	\N	9c5e877b-0860-43ed-9e48-809313f1b453	La segunda floración de la t'ula fue buena	ACTIVO	2026-10-03 11:49:36.747234-04
fa5e4a7a-fd1f-49dd-8ea7-16047c51036e	\N	828783ed-06c0-4e93-a2db-307eaee13ab9	La segunda floración del cactus floreció bien y no fue afectado por la helada	ACTIVO	2026-10-03 11:49:36.747234-04
85153248-26ef-4375-a8cb-af5b718f2d52	\N	21a64011-3c97-4021-a77a-7e799a9a5be4	Las crias del lagarto tenian la cola punteaguda	ACTIVO	2026-10-03 11:49:36.747234-04
eac1c1ec-6ab8-45f5-86d0-8d4c0a15b154	\N	ecfafe4d-e13c-4f60-92f7-978447f2fe1c	Lunes y martes de carnaval el día estuvo lluvioso	ACTIVO	2026-10-03 11:49:36.747234-04
7cfe8d74-925a-43bf-bc56-1d5c9bf98c52	\N	2baffc7f-5ea5-455b-9cf8-a5460d83a422	El 03 de mayo (fiesta de la Cruz) el día estaba nublado	ACTIVO	2026-10-03 11:49:36.747234-04
894f0b08-0afe-4cc0-a1a2-f0e5c8896bd4	\N	2baffc7f-5ea5-455b-9cf8-a5460d83a422	El 01 de agosto el día estaba nublado	ACTIVO	2026-10-03 11:49:36.747234-04
f85d0c96-6736-4315-8ffb-2176ad47a4f0	\N	9491f5c0-3a30-46da-b586-d90e995c8c02	El mes de agosto hubo vientos fuertes del Norte al Sur	ACTIVO	2026-10-03 11:49:36.747234-04
43441353-ec3e-4fec-b4d7-d1c226a00753	\N	3a9c62ec-9cf5-4db4-ae14-2c9ce32b7890	El 30 de agosto amaneció con pocas nubes por la tarde chubascos con presencia de relámpagos  y a partir de la 17 horas se despejo y no hubo vientos	ACTIVO	2026-10-03 11:49:36.747234-04
97ce5ec5-f4fa-4136-b2a5-63fc028f1652	\N	3f438699-2d22-4606-8a9d-daecbed51a2e	El cielo estaba despejado con presencia de pocas nubes, sin presencia de vientos	ACTIVO	2026-10-03 11:49:36.747234-04
d1575706-8c19-4f86-92ed-b360f0a896f4	\N	064bc270-e994-4f7a-8dd0-1e5754027f9f	el 01 de agosto el dia estaba tranquilo, despejado sin presencia de nubes, los vientos eran normales	ACTIVO	2026-10-03 11:49:36.747234-04
af1cbd7c-fda2-4922-be47-707a7035ca03	\N	154b6da9-428d-418d-9e4a-b8679b09e345	El 15 de agosto el cielo estaba nublado parcialmente con presencia de vientos normales del Norte a Oeste	ACTIVO	2026-10-03 11:49:36.747234-04
0e2d1304-27c1-44f8-8760-c5fdcec77d0a	\N	1a5d8a14-0473-4c6a-9ab3-9c1806285ca5	El pajarito ch´ijta coloco su nido al medio de la leña (t'ula)	ACTIVO	2026-10-03 11:49:36.747234-04
ed8ae486-f9ff-4346-865b-e4f0b978126f	\N	33337036-398b-450c-8738-51b2921f1d8e	Hubo vientos locos en el mes de julio solo una vez	ACTIVO	2026-10-03 11:49:36.747234-04
f2790592-4771-465d-b8a3-18fe1ff6adee	\N	9491f5c0-3a30-46da-b586-d90e995c8c02	En el mes de junio y julio no hubo vientos	ACTIVO	2026-10-03 11:49:36.747234-04
44fabcee-a4cc-47b8-a633-a78ca586ee7b	\N	3f438699-2d22-4606-8a9d-daecbed51a2e	El día de San José el cielo estaba despejado parcialmente	ACTIVO	2026-10-03 11:49:36.747234-04
efb3b42d-b93e-44cc-9d06-643551e8f418	\N	e4bc4d2a-188a-42a5-997b-90447c04cc3f	El jueves santo la salida de la luna fue recién el viernes	ACTIVO	2026-10-03 11:49:36.747234-04
17787842-2fad-40f4-801b-a9d5c0d078f5	\N	a4066f57-008e-4373-a46e-6835e4e0cb81	En San Juan la luna y el solo se han mirado	ACTIVO	2026-10-03 11:49:36.747234-04
11e52b7e-4d35-4961-9856-b5779e42fb77	\N	a4066f57-008e-4373-a46e-6835e4e0cb81	En San Juan la luna y el solo se han mirado	ACTIVO	2026-10-03 11:49:36.747234-04
3430bd77-5139-47dc-9258-1bf8c4d8a3be	\N	57fe3a82-c3db-4679-9267-954579061513	El aullido del zorro era regular ( ni claro ni ronco)	ACTIVO	2026-10-03 11:49:36.747234-04
a5e867c3-3fbf-4a85-a43f-9656f221c2bd	\N	f1d2f0b5-584b-4c0e-8414-7a6d4b9c0d20	El zorrino escarbó en lugares arenales	ACTIVO	2026-10-03 11:49:36.747234-04
c66565d7-5e5d-4669-90f0-533f579681a6	\N	ee41490b-b906-44cf-8583-105170581158	El huevo del liqi liqi es de color verde pacay con pequeñas manchas negras como el relámpago	ACTIVO	2026-10-03 11:49:36.747234-04
dbe00c5c-9f5f-44cf-b6d9-0149c06f24f2	\N	0c83038a-47d2-4a01-8076-e86e0d5d1983	El 19 de marzo no hubo lluvia pero llovió dos días antes	ACTIVO	2026-10-03 11:49:36.747234-04
830831a9-d5ce-4de0-8db8-2b6cb209a5bc	\N	9491f5c0-3a30-46da-b586-d90e995c8c02	Del 15 al 30 de junio iniciaron los vientos fuertes de norte hacia el sur	ACTIVO	2026-10-03 11:49:36.747234-04
02a22d84-0724-46ef-bfa5-10300de1f735	\N	2a17a1cc-73ca-4109-bd5e-f05cd1a1a086	El humo salió recién el 26 de junio y en poca cantidad	ACTIVO	2026-10-03 11:49:36.747234-04
ef0f4f0e-eee7-4157-9b84-9c22f54fd31f	\N	4a8df256-663f-4a28-b463-e0bbdfcf26e4	Ausencia de de escarcha debajo de las piedras el 1 de agosto	ACTIVO	2026-10-03 11:49:36.747234-04
10dba58f-49d5-47e7-b828-39f630db839a	\N	a481aac6-87b7-4ec4-a02e-10c4721b6d53	La cruz del sur salió un poco tarde y el brillo eran opacas y tamaño mediano	ACTIVO	2026-10-03 11:49:36.747234-04
c61ab4cd-24fe-4578-acf7-ba62bb662593	\N	ac3cf03a-c539-43b5-bc8d-b54bed1d284c	En San Juan el cielo estaba despejado sin presencia de nubes y vientos	ACTIVO	2026-10-03 11:49:36.747234-04
ed6faf1b-d642-4edf-821e-50bbf207cbc6	\N	80730e3b-5d50-46c7-abed-932f0df6828e	El 1 de agosto, debajo de las piedras se encontró pequeñas gotas de agua y poca cantidad	ACTIVO	2026-10-03 11:49:36.747234-04
baf97e55-eb71-407c-84f5-648171180dd9	\N	80730e3b-5d50-46c7-abed-932f0df6828e	El 30 de agosto por la mañana amaneció con escarcha en los pastos	ACTIVO	2026-10-03 11:49:36.747234-04
6869f9cd-c91a-46a9-96f2-7fca431409ec	\N	57fe3a82-c3db-4679-9267-954579061513	El zorro aulló a finales de septiembre como queriéndose atragantar al final	ACTIVO	2026-10-03 11:49:36.747234-04
a5037775-cfdc-4e6f-bee6-e6b9726aecca	\N	3f438699-2d22-4606-8a9d-daecbed51a2e	El 19 de marzo el cielo estaba nublado con presencia de chubascos	ACTIVO	2026-10-03 11:49:36.747234-04
f9b04cd4-b940-4b70-a28a-69ba90690f61	\N	064bc270-e994-4f7a-8dd0-1e5754027f9f	El 01 de agosto el cielo estaba totalmente despejado sin presencia de nubes con vientos normales del Norte al Sur por la mañana y por la tarde con vientos fuertes  de Este a Oeste también con presencia de helada fuerte	ACTIVO	2026-10-03 11:49:36.747234-04
00db4521-0396-45b5-b37c-967987e4c4a3	\N	3460bb1b-3dfc-4610-9b84-4e80ca828acc	La cruz del sur salió inclinado con poca estrellas	ACTIVO	2026-10-03 11:49:36.747234-04
81033c7a-9756-4046-900a-2631afe60a30	\N	2baffc7f-5ea5-455b-9cf8-a5460d83a422	El 21 de junio (año nuevo andino)	ACTIVO	2026-10-03 11:49:36.747234-04
13de8ae3-560e-40a4-8788-5a3b4dff021c	\N	2baffc7f-5ea5-455b-9cf8-a5460d83a422	El 16 de julio (Fiesta del Carmen) amaneció con helada regular, el cielo estaba despejado con presencia de pocas nubes	ACTIVO	2026-10-03 11:49:36.747234-04
dcd2c371-af09-44f4-adce-5de7543039de	\N	2baffc7f-5ea5-455b-9cf8-a5460d83a422	El 1 de agosto amaneció con helada poco, el cielo estaba despejado sin presencia de nubes	ACTIVO	2026-10-03 11:49:36.747234-04
d13121e8-b119-4104-bd43-05d75ee8ba94	\N	89ebdf04-57e2-4ea7-8009-f103de8b524d	Debajo de la piedra no había presencia de humedad	ACTIVO	2026-10-03 11:49:36.747234-04
204fe770-5502-42b0-a20b-40c3841adf01	\N	15655c98-aaeb-4413-892d-4f94ffd8a355	La primera floración de la chilliwa estaba bien cargado pero eran pequeños	ACTIVO	2026-10-03 11:49:36.747234-04
d413cbfe-dbf2-4463-98dc-757773c5fd4d	\N	2baffc7f-5ea5-455b-9cf8-a5460d83a422	El 14 de agosto el cielo estaba poco nuboso	ACTIVO	2026-10-03 11:49:36.747234-04
155f86d4-fe83-44ed-ad54-d6867ea92744	\N	ecfafe4d-e13c-4f60-92f7-978447f2fe1c	El domingo de tentación el cielo estuvo despejado hasta medio día, se nubló parcialmente en la tare y llovió fuerte en la noche	ACTIVO	2026-10-03 11:49:36.747234-04
136ecc8b-63a8-4bbc-be00-2b119fbb86e4	\N	2baffc7f-5ea5-455b-9cf8-a5460d83a422	El 3 de mayo el cielo estaba despejado por la mañana y en la tarde llovió poco	ACTIVO	2026-10-03 11:49:36.747234-04
e666290e-1875-4ce9-a45d-6970941de22d	\N	2baffc7f-5ea5-455b-9cf8-a5460d83a422	El 4 de mayo estuvo nublado con presencia de lluvia normal	ACTIVO	2026-10-03 11:49:36.747234-04
34c2816c-3d1d-4a5e-8709-57e3c69f49be	\N	2baffc7f-5ea5-455b-9cf8-a5460d83a422	El 24 de junio hubo presencia de neblina	ACTIVO	2026-10-03 11:49:36.747234-04
40f27e1d-6b78-446e-926e-cef69d51a89b	\N	2baffc7f-5ea5-455b-9cf8-a5460d83a422	El 2 de agosto por la mañana el cielo estaba despejado y por la tarde apareció neblina en poca cantidad	ACTIVO	2026-10-03 11:49:36.747234-04
50f8237b-bba9-4360-9435-5a6be965d0d3	\N	c7518d31-b07f-4b74-9d0f-f89ea494d831	El apareamiento de los zorros fue a finales de septiembre e inicios de octubre	ACTIVO	2026-10-03 11:49:36.747234-04
b219c8c7-968d-4cb6-a37a-04321ada771d	\N	57fe3a82-c3db-4679-9267-954579061513	El aullido del zorro fue como con comida regular en su boca	ACTIVO	2026-10-03 11:49:36.747234-04
154c9785-31b6-4ca9-9d7e-d4ab6321da09	\N	2773bbbd-e5c3-49bd-b599-902f25a055a6	La primera floración de huaraco fue completamente afectada por la helada	ACTIVO	2026-10-03 11:49:36.747234-04
3a100402-75ab-4567-a388-9bcb4f1d08bd	\N	ce774dec-e7ab-4f76-b96c-2d3a2f157e70	La segunda floración de huaraco fue afectado por la helada	ACTIVO	2026-10-03 11:49:36.747234-04
8f809045-3c2a-4d48-a78b-5b4666f64bcc	\N	73828e06-e1e6-4f32-842c-589e341ce5e6	La constelación de estrellas (qutu)era opaco y pequeños	ACTIVO	2026-10-03 11:49:36.747234-04
4a8d082d-b4e6-45b7-a82d-50b2dea24cb8	\N	2baffc7f-5ea5-455b-9cf8-a5460d83a422	La fiesta del Carmen 16 de julio el cielo estaba despejado con presencia de pocas nubes	ACTIVO	2026-10-03 11:49:36.747234-04
763723b1-08dd-44d6-b21b-548ba00fe3dc	\N	2baffc7f-5ea5-455b-9cf8-a5460d83a422	El 25 de julio (Fiesta de Santiago) el día estaba con pocas nubes  y congeló poco	ACTIVO	2026-10-03 11:49:36.747234-04
f92017a2-c980-4152-93c6-1143913691ef	\N	2baffc7f-5ea5-455b-9cf8-a5460d83a422	El 25 de julio (Fiesta de Santiago) el día estaba con pocas nubes  y congeló poco	ACTIVO	2026-10-03 11:49:36.747234-04
a76b116e-29a9-4593-8b94-0429f78eb547	\N	2baffc7f-5ea5-455b-9cf8-a5460d83a422	El 1 de agosto el cielo estaba despejado y congeló fuerte	ACTIVO	2026-10-03 11:49:36.747234-04
0d92e6b3-b350-4362-bc41-2aadde4de1dd	\N	a338c93f-27f4-4b41-8fd4-2f5f0f05732f	El color del laxu (algas) es de color café negruzco	ACTIVO	2026-10-03 11:49:36.747234-04
e67adb9c-6a76-433a-b6dc-afc091cb87ec	\N	89ebdf04-57e2-4ea7-8009-f103de8b524d	Debajo de la piedra no hubo humedad	ACTIVO	2026-10-03 11:49:36.747234-04
cae34f8b-c0f7-43c0-9568-a6e27f2d5015	\N	a481aac6-87b7-4ec4-a02e-10c4721b6d53	La cruz del salió adelantado luego se perdió y volvió a salir	ACTIVO	2026-10-03 11:49:36.747234-04
110d742e-50ea-4feb-a9f4-7bf5ddd4e35c	\N	2baffc7f-5ea5-455b-9cf8-a5460d83a422	El 24 de junio (San Juan) llego la helada más fuerte y el cielo estaba despejado	ACTIVO	2026-10-03 11:49:36.747234-04
d9aa7968-a5a0-42fe-bf94-a26d23ea6d75	\N	2baffc7f-5ea5-455b-9cf8-a5460d83a422	El 25 de julio (Fiesta de Santiago) el cielo estaba despejado con presencia de poca nube y mucho viento	ACTIVO	2026-10-03 11:49:36.747234-04
80e60e1e-b88f-4509-86fc-bd0af0553975	\N	812da77b-0777-4551-8b46-5c4fed0b5836	La primera floración de la Ulumpiña empezó desde25 de julio con dirección al norte y la floración era regular	ACTIVO	2026-10-03 11:49:36.747234-04
b0957639-a47e-4f7c-8ec8-a802b659f73f	\N	18aabb2c-475f-46fa-bb09-904262e195c2	La primera floración  de la ñuñumaya fue regular	ACTIVO	2026-10-03 11:49:36.747234-04
ad41c6c2-3ce1-4bc3-b00f-2565358ae9ad	\N	03d95c9a-a397-48ff-a1e7-44a0c6644fd8	La dirección del viento de enero hasta octubre es de norte a sur	ACTIVO	2026-10-03 11:49:36.747234-04
314edc71-aeba-413b-b5df-c2b258fe6834	\N	73e32ed3-00bf-423f-9daf-ce54a8df6167	El lunes  y martes de carnaval estaba nublado con presencia de lluvia	ACTIVO	2026-10-03 11:49:36.747234-04
4b8c3c21-7d83-461a-af48-1f627e980308	\N	89425fd6-af99-43c0-b8b2-c645696bbf13	En San Juan la nieblina estaba extendido por todo lugar	ACTIVO	2026-10-03 11:49:36.747234-04
87000861-8169-4f4e-9cec-08ba94e967b9	\N	7dc033b9-8a7e-4b45-b626-61fde4bf24c9	El 29 de junio (San Pedro) la dirección del viento fue de Norte a Sur	ACTIVO	2026-10-03 11:49:36.747234-04
cb36f710-ca76-4c7b-bab9-0ede540e460e	\N	2baffc7f-5ea5-455b-9cf8-a5460d83a422	El 15 de agosto (Asunción) estaba nublado por las serranías	ACTIVO	2026-10-03 11:49:36.747234-04
0eaf1952-322f-4765-af70-7fc884c4cb8d	\N	4baa03ae-6383-45c5-966a-4ed2b5db9f0b	el 12-13-14 de septiembre hubo mucha precipitación	ACTIVO	2026-10-03 11:49:36.747234-04
31111d12-4586-4390-a279-2a886d607e6f	\N	d34e296e-1cce-489a-88c6-f546a7c82e95	La segunda floración de la supu t'ula no fue afectado por la helada	ACTIVO	2026-10-03 11:49:36.747234-04
bcf7d1eb-e275-45cf-914b-ba4c67422218	\N	80730e3b-5d50-46c7-abed-932f0df6828e	Presencia de escarcha (humedad)	ACTIVO	2026-10-03 11:49:36.747234-04
880110d5-1411-48f8-9cb3-407212aef1de	\N	2baffc7f-5ea5-455b-9cf8-a5460d83a422	Cielo despejado color blanquísimo	ACTIVO	2026-10-03 11:49:36.747234-04
3d10d5c9-9d34-4c34-8e5a-b5bc192d09ca	\N	2baffc7f-5ea5-455b-9cf8-a5460d83a422	En San Juan amaneció con pocas nubes del oeste	ACTIVO	2026-10-03 11:49:36.747234-04
74066a22-b3fc-4ec8-8198-a52b0f4b8c38	\N	89ebdf04-57e2-4ea7-8009-f103de8b524d	Presencia de escarcha (humedad)	ACTIVO	2026-10-03 11:49:36.747234-04
0ebd2a3e-5ba3-4edf-8f4d-9b31e79f3eae	\N	812da77b-0777-4551-8b46-5c4fed0b5836	La floración de la ulumpiña  floreció con dirección al lago	ACTIVO	2026-10-03 11:49:36.747234-04
3441de1b-1a1b-4440-94e4-8e10c0535f7b	\N	2baffc7f-5ea5-455b-9cf8-a5460d83a422	El 30 de agosto amaneció con pocas del sector de Ancoraimes	ACTIVO	2026-10-03 11:49:36.747234-04
e54c4d17-1dbd-4e93-84ca-625e04049d80	\N	2baffc7f-5ea5-455b-9cf8-a5460d83a422	El 30 de agosto amaneció con pocas del sector de Ancoraimes	ACTIVO	2026-10-03 11:49:36.747234-04
d672f3ed-f241-450c-8b90-88c527d689f9	\N	dee4e383-eb40-40a1-bfe3-0e6ccf82af69	La primera floración de la qariwa fue poco	ACTIVO	2026-10-03 11:49:36.747234-04
02d2430d-09e3-45a8-8f92-2b21091db906	\N	d310ddcb-ef83-4f4c-b1e9-1a0839ba54d1	La segunda floración de la qariwa fue en abundancia	ACTIVO	2026-10-03 11:49:36.747234-04
80d07248-62f0-420c-a3fe-debf51da6b62	\N	cd59f626-2c6d-4bb3-9fff-ef73cad4433c	Las estrellas que forman el qutu son de tamaño pequeño	ACTIVO	2026-10-03 11:49:36.747234-04
3de264f2-1f12-48b1-bcf0-baf74d6b9adb	\N	2baffc7f-5ea5-455b-9cf8-a5460d83a422	En San Juan el cielo estaba parcialmente nublado	ACTIVO	2026-10-03 11:49:36.747234-04
5276e5a7-4804-4e0d-a8c9-30c73dbacf82	\N	654b21d3-42f5-4c18-91ce-fcb3048165c0	La primera floración de la kantuta fue afectada por la helada	ACTIVO	2026-10-03 11:49:36.747234-04
3e84e19f-7a4e-458b-89c5-48cc6af2e8d7	\N	2baffc7f-5ea5-455b-9cf8-a5460d83a422	El 1 de agosto el cielo estaba despejado con pocas nubes	ACTIVO	2026-10-03 11:49:36.747234-04
783621ad-5d6f-4271-b122-8cf42b9c6a15	\N	4baa03ae-6383-45c5-966a-4ed2b5db9f0b	Los días de carnavales 24-25 de febrero (Lunes, Martes) era lluvioso	ACTIVO	2026-10-03 11:49:36.747234-04
eadf5fab-ada6-4555-84ee-b287488a5659	\N	4baa03ae-6383-45c5-966a-4ed2b5db9f0b	El 03 de mayo (fiesta de la Cruz) el día estaba nublado	ACTIVO	2026-10-03 11:49:36.747234-04
6ccaf75a-1184-429c-a720-6d681c178731	\N	064bc270-e994-4f7a-8dd0-1e5754027f9f	El 01 de agosto el día estaba nublado	ACTIVO	2026-10-03 11:49:36.747234-04
cb5b1ec6-5544-438e-984e-7e4250bcf4b5	\N	86b1e7bc-5670-40fa-b1f1-c345090a5ea0	Durante el mes de agosto hubo vientos fuertes del Norte al Sur	ACTIVO	2026-10-03 11:49:36.747234-04
de7e53de-3314-4b90-adcb-4a3df0c3b239	\N	2baffc7f-5ea5-455b-9cf8-a5460d83a422	El dia del padre el cielo estaba despejado parcialmente con presencia de pocas nubes	ACTIVO	2026-10-03 11:49:36.747234-04
4f41a71b-580f-4822-9a71-403ee3357465	\N	2baffc7f-5ea5-455b-9cf8-a5460d83a422	En San Juan el cielo estaba despejado sin presencia de nubes	ACTIVO	2026-10-03 11:49:36.747234-04
d523b53b-0ce8-4056-a14b-623cd0dfc428	\N	2baffc7f-5ea5-455b-9cf8-a5460d83a422	El 1 de agosto el cielo estaba despejado con presencia de nubes que estaban alejados	ACTIVO	2026-10-03 11:49:36.747234-04
53fa6ff1-ebc2-4242-9c7b-ea5801a7ab20	\N	36a5471f-d8e2-4952-8eba-9491c2e1543a	El 1 de agosto el cielo estaba despejado con presencia de nubes que estaban alejados	ACTIVO	2026-10-03 11:49:36.747234-04
5c7daf34-a050-42ca-8a45-eb5725264797	\N	6b46d9d4-d23b-4c1e-9e63-bf68df815440	El zorro aulló a finales de agosto	ACTIVO	2026-10-03 11:49:36.747234-04
4660cabe-9dc7-4c43-95bb-8419465aa22d	\N	2ac78fe2-02a9-4929-b6cb-b03e2e1631a9	Los primeros brotes de papa fue afectado por la helada en poca cantidad	ACTIVO	2026-10-03 11:49:36.747234-04
b16646dc-1ca8-42bf-8cd4-4e5f780d834f	\N	d310ddcb-ef83-4f4c-b1e9-1a0839ba54d1	La  segunda floración de la qariwa estaba bien florecido	ACTIVO	2026-10-03 11:49:36.747234-04
36cf5de2-fe9c-402d-a8a8-62f5a7091531	\N	f09afaf0-9fd0-4232-9e5d-87123ba40bd2	La tercera floración de la qariwa estaba bien cubierto de flores	ACTIVO	2026-10-03 11:49:36.747234-04
2fa09c8a-1f45-4297-8a85-fdc9c6edb65d	\N	6cfefa91-5455-41d7-abd7-6f6165b92a5f	El pájaro Quiri Quiri hizo un nido en la mitad de la totora	ACTIVO	2026-10-03 11:49:36.747234-04
b39346e1-87eb-4416-a165-194afb4d9e9a	\N	3460bb1b-3dfc-4610-9b84-4e80ca828acc	La cruz del sur estaba con vista al Noroeste y estaba inclinado	ACTIVO	2026-10-03 11:49:36.747234-04
650330d1-a1f9-4020-be90-99cf35bfc247	\N	2baffc7f-5ea5-455b-9cf8-a5460d83a422	El día de la madre hubo presencia de pocas nubes a media noche	ACTIVO	2026-10-03 11:49:36.747234-04
37ae94f1-a261-4b96-a165-3d5754098ec9	\N	2baffc7f-5ea5-455b-9cf8-a5460d83a422	En San Juan amaneció con pocas nubes del Sureste	ACTIVO	2026-10-03 11:49:36.747234-04
4839b00b-de82-4171-96c2-16239287aa83	\N	89ebdf04-57e2-4ea7-8009-f103de8b524d	En San Juan la parte inferior de la piedra estaba humedad	ACTIVO	2026-10-03 11:49:36.747234-04
964b6c86-78f6-48d0-843e-0cc4f32b3eab	\N	15655c98-aaeb-4413-892d-4f94ffd8a355	La floración de la paja chilliwa estaba derramado la mitad	ACTIVO	2026-10-03 11:49:36.747234-04
61912a72-da04-4aeb-a6e3-a1ce801ea5b2	\N	812da77b-0777-4551-8b46-5c4fed0b5836	La floración de la Ullumpiña ha florecido con dirección al lago	ACTIVO	2026-10-03 11:49:36.747234-04
2a8dea69-3271-4e02-a7cb-21cf7db45007	\N	64b3ea87-cd0d-4c73-b4e2-27ac6b99d6a0	En la primera corrida de toro a las 16:00 el toro corneó a una señora que llegó a fallecer	ACTIVO	2026-10-03 11:49:36.747234-04
8a0460c7-76f4-445a-92ab-a6d1533bf26e	\N	3a9c62ec-9cf5-4db4-ae14-2c9ce32b7890	Se observaron: vientos, nubes y lluvias el 18, 19 y 20 de marzo hubo poco sol, no hubo vientos y el 4, 5, 6, 8 y 12 de marzo se presentaron pocas lluvias.	ACTIVO	2026-10-03 11:49:36.747234-04
d25b6fd7-db22-4bea-a17d-8733368ca965	\N	829417c8-07ed-449b-81be-0474e1a951d3	Sus nidos estaban ubicados debajo de piedras planas grandes y amontonadas.	ACTIVO	2026-10-03 11:49:36.747234-04
54f9b687-87bd-4597-bbf3-375b94a665cd	\N	a4cba9cd-2db5-4528-8664-072c4b542ea2	La primera puesta de 25/04 al 20/05 puso 3 huevos debajo del churqui salieron los 3 polluelos y no murió ninguno, en la segunda puesta el 1 de julio estaba debajo de la cebada y solo puso 2 huevos y la tercera puesta fue en la paja con 3 huevos a fines de agosto	ACTIVO	2026-10-03 11:49:36.747234-04
3c2441b7-6a6b-4821-8fb5-766c3055531b	\N	f73453df-e379-4ad5-ad9f-6fc773ece252	Primera floración fue pasó normal con un poco de helada y lluvias, la segunda floración no terminó bien, se pasmaron las flores, la tercera floración fue buena.	ACTIVO	2026-10-03 11:49:36.747234-04
126ec759-0965-4958-895a-da9e3e4a5daa	\N	b742ecc9-5bc6-4429-bce4-2b471db58120	El 20 de septiembre no había paja en el nido, el 5 de octubre el nido tenia paja.	ACTIVO	2026-10-03 11:49:36.747234-04
938ece3a-9dd5-46ba-87c3-33b2478a8f05	\N	ee41490b-b906-44cf-8583-105170581158	Los huevos puestos del 5 de octubre eran de solo verde intenso.	ACTIVO	2026-10-03 11:49:36.747234-04
fc6617ba-bbab-44c6-82ad-b9e3a78523cf	\N	7aeaf331-a896-42bf-8732-14913300d046	Los huevos puestos del 5 de octubre tenían buenas manchas	ACTIVO	2026-10-03 11:49:36.747234-04
e5920668-1aec-4a9b-bfc1-f1beb1f61c8a	\N	2baffc7f-5ea5-455b-9cf8-a5460d83a422	En la tarde se nubló y por la tarde comenzó a llover	ACTIVO	2026-10-03 11:49:36.747234-04
ad56eeab-6741-48cf-8d49-5539ce574c86	\N	64b3ea87-cd0d-4c73-b4e2-27ac6b99d6a0	Los toros en la primera hora estuvieron tranquilos, al madio día más bravos y en la tarde fueron agresivos cornearon a una persona que murió.	ACTIVO	2026-10-03 11:49:36.747234-04
4cf8e9db-0adb-4a7a-8e2f-82babf287f58	\N	4baa03ae-6383-45c5-966a-4ed2b5db9f0b	Se observaron lloviznas en los últimos días de agosto	ACTIVO	2026-10-03 11:49:36.747234-04
91de2f98-b23a-4b56-a1a3-dd674ca3dc4f	\N	6cfefa91-5455-41d7-abd7-6f6165b92a5f	El nido estaba orientado al norte y se encontraba a 35 a 45 cm sobre el agua.	ACTIVO	2026-10-03 11:49:36.747234-04
3ce16044-b038-4e0e-9232-bd854a3be1cf	\N	6cfefa91-5455-41d7-abd7-6f6165b92a5f	El nido estaba orientado al norte y se encontraba a 35 a 45 cm sobre el agua.	ACTIVO	2026-10-03 11:49:36.747234-04
f9bf360a-a763-4b7e-9f25-d59c19138fbf	\N	12347216-2d19-47fb-94a7-98d6bb8e8262	El nido se encuentra encima del surco y en el nido se observó kemillo.	ACTIVO	2026-10-03 11:49:36.747234-04
98f8d84f-8427-4339-acc1-5fa4350ff0a2	\N	7aeaf331-a896-42bf-8732-14913300d046	Los  huevos tienen manchas grandes	ACTIVO	2026-10-03 11:49:36.747234-04
d8d675cc-e599-4dbd-9778-dfb7c1d19c4d	\N	9491f5c0-3a30-46da-b586-d90e995c8c02	Se observaron vientos fuertes en junio, julio y agosto	ACTIVO	2026-10-03 11:49:36.747234-04
78953e17-d11b-44ad-8da7-4433f8a2f1d9	\N	03d95c9a-a397-48ff-a1e7-44a0c6644fd8	Los vientos de agosto fueron de Oeste a Este y Noreste a Sudeste.	ACTIVO	2026-10-03 11:49:36.747234-04
3710334b-622f-4eb4-ab44-e4a2fbe7901c	\N	15655c98-aaeb-4413-892d-4f94ffd8a355	La Floración en septiembre no fue afectado por la helada.	ACTIVO	2026-10-03 11:49:36.747234-04
1f704b76-2be5-47fb-9a43-a648d5855edf	\N	883f9607-3534-4240-99d4-501fcecc3937	Las plumas del chiwancu fueron opacas.	ACTIVO	2026-10-03 11:49:36.747234-04
cdd986ba-efe5-4a2f-95aa-8849184401e2	\N	2773bbbd-e5c3-49bd-b599-902f25a055a6	Algunos florecieron y otros se secaron antes del 15 de septiembre	ACTIVO	2026-10-03 11:49:36.747234-04
f334ac22-5467-461a-8387-f178b49be143	\N	e6f68218-40d1-4037-8180-c7e054738744	La floración se secó todo no floreció	ACTIVO	2026-10-03 11:49:36.747234-04
0790f634-a123-4e8b-8af6-241a323954b4	\N	0684a108-0a95-4415-a767-314dfb5483f7	La primera floración fue afectada por las primeras lluvias y heladas	ACTIVO	2026-10-03 11:49:36.747234-04
144ee3f7-79e6-40f4-9515-1b6d62d56e1c	\N	77576d81-a332-46dc-b279-ddbee9069808	El pájaro carpintero cavó en el suelo en lugares gredosos	ACTIVO	2026-10-03 11:49:36.747234-04
5cbde0cd-809f-43c4-9028-acdeb4f38132	\N	0684a108-0a95-4415-a767-314dfb5483f7	La tola floreció en el mes de septiembre y se cayeron sus flores para mal año	ACTIVO	2026-10-03 11:49:36.747234-04
dbe9764a-5ea8-4cdb-b66b-959dfb93c829	\N	dddce046-3dc7-4da4-8f65-822e43b5b572	El 19 de marzo amaneció soleado	ACTIVO	2026-10-03 11:49:36.747234-04
28cdd4bc-8784-449f-ad3f-6086e4e8618f	\N	3e2ef60f-9bc5-4586-ae8d-0fa516c10c11	La Qhuta floreció recién en octubre	ACTIVO	2026-10-03 11:49:36.747234-04
ffadfa28-c9d4-47cd-b170-cdae3df0c173	\N	12347216-2d19-47fb-94a7-98d6bb8e8262	Los huevos del leke leke estaban encima del surco	ACTIVO	2026-10-03 11:49:36.747234-04
2b4f1a06-01ca-47c6-9b48-124ef0704737	\N	dddce046-3dc7-4da4-8f65-822e43b5b572	El 19 de marzo no llovió	ACTIVO	2026-10-03 11:49:36.747234-04
34cc8d40-c30a-452b-ad3e-fe6e4dfd48cf	\N	0684a108-0a95-4415-a767-314dfb5483f7	La floración de la t´ula en el mes de septiembre la primera floración no se hizo llevar con la helada	ACTIVO	2026-10-03 11:49:36.747234-04
2e6a9068-88e1-4516-919b-e2cbc6fec0df	\N	f1d2f0b5-584b-4c0e-8414-7a6d4b9c0d20	El zorrino escarbó en lugares de tierra poroma en el mes de abril	ACTIVO	2026-10-03 11:49:36.747234-04
ad2aa5fa-ed1a-4956-82d9-05fb47bf53ff	\N	2773bbbd-e5c3-49bd-b599-902f25a055a6	El cactus floreció al inicio del me de septiembre y el 30 de septiembre se quemó con  la helada	ACTIVO	2026-10-03 11:49:36.747234-04
3d0ad32b-aa23-42ba-87f3-0087875a9234	\N	2baffc7f-5ea5-455b-9cf8-a5460d83a422	Se observó el amanecer despejado y pocas nubes en la tarde del 19 de marzo	ACTIVO	2026-10-03 11:49:36.747234-04
6690af1e-c600-4f83-8fd7-c43a52f5faed	\N	d68e51d7-4294-45c7-9988-3680ad0fc94a	La telaraña tiene 4 etapas	ACTIVO	2026-10-03 11:49:36.747234-04
487827ff-6bec-4693-a51b-42fef6648702	\N	86b1e7bc-5670-40fa-b1f1-c345090a5ea0	El 24, 25 y 26 de agosto se presentó mucho viento y muchos remolinos	ACTIVO	2026-10-03 11:49:36.747234-04
b2c1c9bd-2fa0-4bf0-882c-37ff3859fa4f	\N	2baffc7f-5ea5-455b-9cf8-a5460d83a422	El 2 de septiembre se observaron pocas nubes de 13:00 a 17:00 pm	ACTIVO	2026-10-03 11:49:36.747234-04
b63f773b-b9fb-4ae8-9a03-501c07208a60	\N	9c5e877b-0860-43ed-9e48-809313f1b453	La primera floración de la t´ula se quemó con la helada, la segunda floración fue bueno	ACTIVO	2026-10-03 11:49:36.747234-04
a1404d8f-c880-498b-a6b4-b991a75047d9	\N	0684a108-0a95-4415-a767-314dfb5483f7	La floración de la t´ula en septiembre terminó sin contratiempos	ACTIVO	2026-10-03 11:49:36.747234-04
b4208428-48b3-4986-96e8-f4abc6373a40	\N	89ebdf04-57e2-4ea7-8009-f103de8b524d	Presencia de humedad debajo de las piedras	ACTIVO	2026-10-03 11:49:36.747234-04
374e724f-e04f-4ce3-9c40-78ccf0b5b279	\N	e41ca701-9828-4352-84a2-1631657489a3	No había escarcha en el suelo antes de la salida del sol en el mes de julio	ACTIVO	2026-10-03 11:49:36.747234-04
e18ed3b5-55bf-48b8-9730-589df8c115cf	\N	f73453df-e379-4ad5-ad9f-6fc773ece252	La primera savia fue lavada por la lluvia	ACTIVO	2026-10-03 11:49:36.747234-04
91fddda6-cf31-41e4-b5ae-9585637ade04	\N	0684a108-0a95-4415-a767-314dfb5483f7	A la t´ula le falta florecer totalmente esta atrasada	ACTIVO	2026-10-03 11:49:36.747234-04
f95c9345-121b-4613-8036-6736bd6d0f7d	\N	0684a108-0a95-4415-a767-314dfb5483f7	La t´ula no floreció completamente	ACTIVO	2026-10-03 11:49:36.747234-04
dc0f5298-640e-483f-a118-28f44da02246	\N	064bc270-e994-4f7a-8dd0-1e5754027f9f	Aparición de nube en forma de algodón en agosto	ACTIVO	2026-10-03 11:49:36.747234-04
2748c646-6fcf-4df4-8d7e-43a2d1603140	\N	9491f5c0-3a30-46da-b586-d90e995c8c02	Presencia de vientos discontinuos en mes de junio, julio y agosto	ACTIVO	2026-10-03 11:49:36.747234-04
0f5e447a-4942-4c85-aa31-1badd35f6fca	\N	cec8e69d-ac2e-4e76-945f-67be031a7122	Presencia de savia en el mes de abril	ACTIVO	2026-10-03 11:49:36.747234-04
624404b9-da27-4dd6-bd3c-4576312d7bcb	\N	5b7525c0-20cc-4944-9bf4-d85bbb733135	Las flores de la jiruta se cargaron más	ACTIVO	2026-10-03 11:49:36.747234-04
012220ea-2251-42e1-adf1-8aefb5623d07	\N	4baa03ae-6383-45c5-966a-4ed2b5db9f0b	El 18, 19 y 20 fue un día lluvioso normal	ACTIVO	2026-10-03 11:49:36.747234-04
d304287e-b33a-4831-bfd3-3cd5b4ab351b	\N	9c5e877b-0860-43ed-9e48-809313f1b453	La primera floración de la t´ula ser hizo llevar con la helada	ACTIVO	2026-10-03 11:49:36.747234-04
a0618dfb-ea1b-469e-9401-f329273d7cec	\N	ac3cf03a-c539-43b5-bc8d-b54bed1d284c	Presencia de nubes y vientos en los días de fiesta patronal 19 de marzo	ACTIVO	2026-10-03 11:49:36.747234-04
db9db903-66fc-44f0-8519-83f304757927	\N	e6f68218-40d1-4037-8180-c7e054738744	La primera floración se hizo pescar con la helada	ACTIVO	2026-10-03 11:49:36.747234-04
74653597-1181-4fde-8154-e1d9da92da7c	\N	3f438699-2d22-4606-8a9d-daecbed51a2e	El 19 de marzo amaneció nublado normal y por la tarde llovió un poco	ACTIVO	2026-10-03 11:49:36.747234-04
1deb573c-952a-46ee-a469-556735a1aae9	\N	03d95c9a-a397-48ff-a1e7-44a0c6644fd8	El 1 de agosto en la mañana fue sin vientos, en la tarde apareció viento del norte	ACTIVO	2026-10-03 11:49:36.747234-04
b66d6f9e-7ab8-4271-920a-6be28ab71354	\N	3e2ef60f-9bc5-4586-ae8d-0fa516c10c11	Pocas flores	ACTIVO	2026-10-03 11:49:36.747234-04
ad5d6a96-0a1a-4406-ae67-81d436331872	\N	d34e296e-1cce-489a-88c6-f546a7c82e95	Primera y segundada floración poca y la tercera exitosa	ACTIVO	2026-10-03 11:49:36.747234-04
dcbe1e22-f44b-430e-bbd4-12cca41bfc94	\N	1a5d8a14-0473-4c6a-9ab3-9c1806285ca5	Hizo su nido en el suelo	ACTIVO	2026-10-03 11:49:36.747234-04
ebb95a0a-5324-4187-adfa-aafc2a8f6bc7	\N	9491f5c0-3a30-46da-b586-d90e995c8c02	Se observó viento solo por la noche, muy tardíos y variados.	ACTIVO	2026-10-03 11:49:36.747234-04
d2ff92b5-3144-403c-a088-ae2f5454387e	\N	e1e0d1dc-2dcc-4421-b7b7-282300c650a5	Los arenales se encuentran en líneas muy ceñidas por el exceso de viento	ACTIVO	2026-10-03 11:49:36.747234-04
4f77c557-7748-4dc4-8010-49176e5fb427	\N	2baffc7f-5ea5-455b-9cf8-a5460d83a422	Se observaron muchas nubes el día 3 de agosto	ACTIVO	2026-10-03 11:49:36.747234-04
5be32323-3905-4935-896a-f76e65064d69	\N	a4cba9cd-2db5-4528-8664-072c4b542ea2	La paloma derramó sus huevos fuera del nido	ACTIVO	2026-10-03 11:49:36.747234-04
4677b210-da79-4555-af7f-a109d966edff	\N	d34e296e-1cce-489a-88c6-f546a7c82e95	Floreció por completo la supu t´ula	ACTIVO	2026-10-03 11:49:36.747234-04
3f6a44d7-0732-484c-8db5-c1b34b5f6c84	\N	57fe3a82-c3db-4679-9267-954579061513	El aullido del zorro fue completo	ACTIVO	2026-10-03 11:49:36.747234-04
a4048175-a3d6-4724-93f9-d274f3e555ec	\N	1a5d8a14-0473-4c6a-9ab3-9c1806285ca5	Puso huevos en media de la túla	ACTIVO	2026-10-03 11:49:36.747234-04
71161f53-ed5d-492c-a65a-984b8d0847cc	\N	064bc270-e994-4f7a-8dd0-1e5754027f9f	El 2 de agosto hubo nubes	ACTIVO	2026-10-03 11:49:36.747234-04
25ddae89-a159-4aaf-9030-10de51c930e2	\N	14363886-cc9c-4011-bd82-92ae68d7eb52	El sapo puso muchos huevos	ACTIVO	2026-10-03 11:49:36.747234-04
b90b5447-3612-4f22-b732-2a20d34d3b35	\N	0684a108-0a95-4415-a767-314dfb5483f7	La floración de la t´ula fue bueno	ACTIVO	2026-10-03 11:49:36.747234-04
1a17fe67-9b12-41b4-95da-982ce7131b17	\N	4baa03ae-6383-45c5-966a-4ed2b5db9f0b	Hubo lluvia pasajera en noviembre	ACTIVO	2026-10-03 11:49:36.747234-04
456c98b5-3295-47c7-8af9-22ce6ca36fd6	\N	0684a108-0a95-4415-a767-314dfb5483f7	La floración de la t´ula fue bueno	ACTIVO	2026-10-03 11:49:36.747234-04
097401e4-0575-4cc5-9f85-ec9d706bae60	\N	b0e32201-48a6-43a2-979a-e4cd92f9ae1f	se observó la presencia del alq´amari en los sembradíos	ACTIVO	2026-10-03 11:49:36.747234-04
e64626a1-c210-458b-91fa-ba31091f22bd	\N	86b1e7bc-5670-40fa-b1f1-c345090a5ea0	Se observó vientos con un poco de frío	ACTIVO	2026-10-03 11:49:36.747234-04
93381a3e-20fe-4fc3-8f50-d7b2cbef440d	\N	9c5e877b-0860-43ed-9e48-809313f1b453	Laleña floreció muy adelantada y se congeló un poco a mediados de septiembre	ACTIVO	2026-10-03 11:49:36.747234-04
79262cbf-dbf8-4f0f-8de4-cc183daea94c	\N	4baa03ae-6383-45c5-966a-4ed2b5db9f0b	El 1 de noviembre no se presentaron lluvias	ACTIVO	2026-10-03 11:49:36.747234-04
57537eaa-c284-4e24-ad19-08dc4a9ebb5e	\N	1a5d8a14-0473-4c6a-9ab3-9c1806285ca5	El ch´ijta puso huevo en media de la leña	ACTIVO	2026-10-03 11:49:36.747234-04
f260169f-ebc7-4791-ac8f-e2726bb37a9e	\N	34582642-8693-4c98-9a17-59e412ef555a	El zorro defecó líquido (diarrea)	ACTIVO	2026-10-03 11:49:36.747234-04
e11cc25d-9b87-435c-a02b-54b624839c5b	\N	a19a6181-d971-428b-9659-1a54ac562b2f	El cavado del topo fue en montón	ACTIVO	2026-10-03 11:49:36.747234-04
8e22f702-d4be-41a6-aa1f-490a99997025	\N	d34e296e-1cce-489a-88c6-f546a7c82e95	La primera floración se congeló	ACTIVO	2026-10-03 11:49:36.747234-04
131e459c-128c-43b6-b600-434aa08b1914	\N	064bc270-e994-4f7a-8dd0-1e5754027f9f	el 1 y 2 de agosto no fue muy nublado, el 3 de agosto estuvo muy nublado	ACTIVO	2026-10-03 11:49:36.747234-04
ad22b84e-cc97-4166-8475-7cc537a37d46	\N	80730e3b-5d50-46c7-abed-932f0df6828e	En el invierno hubo mucha escarcha en el suelo.	ACTIVO	2026-10-03 11:49:36.747234-04
418bd608-c7c6-4ba1-8045-98d60a4fff40	\N	e6b399ca-2407-4408-b8c5-f6e51d9d1621	Se observó muchas flores y agrupados.	ACTIVO	2026-10-03 11:49:36.747234-04
026e57d0-a3cb-4655-87b8-dd955ac5bd2c	\N	f7d0553d-edf1-43bd-b655-69f36c617160	El alacrán posee varios puntos de quinua en su estómago	ACTIVO	2026-10-03 11:49:36.747234-04
39b3e0fd-d86e-43ee-811d-eebd67344fe1	\N	f0347f7b-82c7-4557-8292-46431e14a94c	Los flamencos llegaron a las lagunas para invierno	ACTIVO	2026-10-03 11:49:36.747234-04
36b20c9b-d619-45d7-935b-2c4b92d2401a	\N	d5d46e7c-bbd3-4310-8c67-06c833269081	Comportamiento prueba	ELIMINADO	2026-10-04 19:51:03.00878-04
452e705e-c7b3-4548-b13f-18160510ad8e	a97a54ca-a4d2-4c73-81b5-18184c88a592	57fe3a82-c3db-4679-9267-954579061513	ZZTEST comportamiento 354521 editado	ELIMINADO	2026-10-07 02:28:43.187037-04
5d2ec415-4dc2-4227-b5f4-34db7f319df4	a97a54ca-a4d2-4c73-81b5-18184c88a592	57fe3a82-c3db-4679-9267-954579061513	ZZTEST comportamiento 354521 editado P354521	ELIMINADO	2026-10-07 02:28:43.290269-04
6dea3c8b-04a6-4f0b-81fe-4b596d111c61	a97a54ca-a4d2-4c73-81b5-18184c88a592	57fe3a82-c3db-4679-9267-954579061513	ZZTEST comportamiento 355817 editado P355817	ELIMINADO	2026-10-07 02:50:19.619564-04
9e104f0f-77bf-4e0a-a755-c2a47d76a041	a97a54ca-a4d2-4c73-81b5-18184c88a592	57fe3a82-c3db-4679-9267-954579061513	ZZTEST comportamiento 355817 editado	ELIMINADO	2026-10-07 02:50:19.442771-04
eb4b8988-3bf1-465f-8c2e-561cb4451e17	a97a54ca-a4d2-4c73-81b5-18184c88a592	57fe3a82-c3db-4679-9267-954579061513	ZZTEST comportamiento 392297 editado	ELIMINADO	2026-10-07 12:58:19.506488-04
28ec9967-b0f1-45b0-9a33-af36b1ebfdf5	a97a54ca-a4d2-4c73-81b5-18184c88a592	57fe3a82-c3db-4679-9267-954579061513	ZZTEST comportamiento 392297 editado P392297	ELIMINADO	2026-10-07 12:58:19.654761-04
\.


--
-- Data for Name: escenario; Type: TABLE DATA; Schema: sinb; Owner: sinagersat
--

COPY sinb.escenario (id, id_categoria, nombre, descripcion, valor_min, valor_max, estado) FROM stdin;
3ee0ce42-4bd9-4680-95b4-ad41a4e3a13f	a714e69f-3d73-4090-95cb-513f3b13af11	Ninguno	\N	\N	\N	ACTIVO
4acceb80-2150-4d94-9306-c5889c1c578e	a714e69f-3d73-4090-95cb-513f3b13af11	Buena	\N	\N	\N	ACTIVO
66505d32-c208-4424-a6e2-c9da164212bc	a714e69f-3d73-4090-95cb-513f3b13af11	Regular	\N	\N	\N	ACTIVO
80959aab-5097-4923-ad55-3cfc5c991e5b	a714e69f-3d73-4090-95cb-513f3b13af11	Mala	\N	\N	\N	ACTIVO
ecf0b0c1-bc43-4b82-985d-6478bf905230	ae372cff-ec17-45b4-a9bf-813ed1ef453e	ninguno	\N	\N	\N	ACTIVO
5d1dfe0a-d0a5-44c2-90a8-5fdebc8c748a	ae372cff-ec17-45b4-a9bf-813ed1ef453e	poco	\N	\N	\N	ACTIVO
a63a7c9d-e495-4eae-bc0a-815efc307b52	01f7aa3d-5736-44b5-8004-d9b56becd265	ZZTEST escenario 355817 editado P355817	ZZTEST P355817	0.0	1.0	ELIMINADO
3104cd54-ac2f-4e79-aab1-98ea0e63f24d	f8996cb0-dd0e-4501-bf26-fa9bebb3bcf3	Escenario prueba	\N	0.0	5.0	ELIMINADO
6edaa504-c79b-4922-924c-af0207c014d4	01f7aa3d-5736-44b5-8004-d9b56becd265	ZZTEST escenario 392297 editado	ZZTEST editado	0.0	1.0	ELIMINADO
12162c47-6f2e-4449-8410-079b4c113283	01f7aa3d-5736-44b5-8004-d9b56becd265	ZZTEST escenario 392297 editado P392297	ZZTEST P392297	0.0	1.0	ELIMINADO
088531c1-a8b3-4e77-a6cc-f7c1decff989	01f7aa3d-5736-44b5-8004-d9b56becd265	ZZTEST escenario 354521 editado	ZZTEST editado	0.0	1.0	ELIMINADO
b08abab9-7783-4804-bef5-e4003ff02e7b	01f7aa3d-5736-44b5-8004-d9b56becd265	ZZTEST escenario 354521 editado P354521	ZZTEST P354521	0.0	1.0	ELIMINADO
421e8dc5-8af6-466c-bcfb-26df3b64c18a	01f7aa3d-5736-44b5-8004-d9b56becd265	ZZTEST escenario 355817 editado	ZZTEST editado	0.0	1.0	ELIMINADO
a91196f6-5af3-4d0c-8f98-a202a870f00c	01f7aa3d-5736-44b5-8004-d9b56becd265	Ninguno	\N	\N	\N	ACTIVO
7eaa97e3-5138-4597-8212-5bae28348e79	01f7aa3d-5736-44b5-8004-d9b56becd265	Sin helada	\N	\N	\N	ACTIVO
5f028719-7f55-488b-a4f3-be413e0e1173	01f7aa3d-5736-44b5-8004-d9b56becd265	Leve	\N	\N	\N	ACTIVO
9dd808be-49b1-4394-962f-dc5ab4cf7d24	01f7aa3d-5736-44b5-8004-d9b56becd265	Moderada	\N	\N	\N	ACTIVO
e67decf3-ffa2-46ea-b05e-d4a3e7419b8d	01f7aa3d-5736-44b5-8004-d9b56becd265	Intensa	\N	\N	\N	ACTIVO
119a5894-e18b-4818-bc01-af99a7963720	f8996cb0-dd0e-4501-bf26-fa9bebb3bcf3	Ninguno	\N	\N	\N	ACTIVO
b75cd01e-81b0-483e-be5c-95076f0be3c5	f8996cb0-dd0e-4501-bf26-fa9bebb3bcf3	Normal	\N	\N	\N	ACTIVO
1d4479dd-c06c-4fc3-b371-1aa6b45e0c2e	f8996cb0-dd0e-4501-bf26-fa9bebb3bcf3	Poco	\N	\N	\N	ACTIVO
77e655de-1b02-431f-821a-75f36ca6bc3a	f8996cb0-dd0e-4501-bf26-fa9bebb3bcf3	Irregular	\N	\N	\N	ACTIVO
af5f9122-c4c1-4f24-bc70-59dc2b8f6470	f8996cb0-dd0e-4501-bf26-fa9bebb3bcf3	Mucho	\N	\N	\N	ACTIVO
6d9a011e-b137-477b-bd9b-533de21b176a	f8996cb0-dd0e-4501-bf26-fa9bebb3bcf3	Atrasada	\N	\N	\N	ACTIVO
9c0e3bbe-01af-4e36-96b8-51ea6ca0b0f8	f8996cb0-dd0e-4501-bf26-fa9bebb3bcf3	Adelantada	\N	\N	\N	ACTIVO
80ed9cfd-bf82-4942-8f14-4049afffb08e	ca03552f-e1e3-4b39-bccb-dfb6887abac2	Ninguno	\N	\N	\N	ACTIVO
352fb7ca-8aba-4384-b685-d66e6096ea0e	ca03552f-e1e3-4b39-bccb-dfb6887abac2	Sin granizo	\N	\N	\N	ACTIVO
1c4fb01f-b95d-47b1-9259-20aac0abf480	ca03552f-e1e3-4b39-bccb-dfb6887abac2	Leve	\N	\N	\N	ACTIVO
49ad42ff-32eb-477d-8d4e-820c6b4fc4f5	ca03552f-e1e3-4b39-bccb-dfb6887abac2	Moderado	\N	\N	\N	ACTIVO
af4edb4b-6993-4d30-8ac2-9f855ee73b58	ca03552f-e1e3-4b39-bccb-dfb6887abac2	Intenso	\N	\N	\N	ACTIVO
\.


--
-- Data for Name: indicador_foto; Type: TABLE DATA; Schema: sinb; Owner: sinagersat
--

COPY sinb.indicador_foto (id, id_indicador_natural, path_foto, descripcion, id_usuario_subio, creado_en, actualizado_en) FROM stdin;
34816679-2cf7-4818-9386-7054a29ce1f9	82885f78-c9d3-4cd6-8ce5-8a8d70390c18	/uploads/reports/general/upload_9141154482a4.png	es un roedor subterráneo del Altiplano considerado un indicador natural del clima y la producción agrícola. Las comunidades andinas observan su comportamiento, madrigueras, acumulación de tierra y sonidos para interpretar las condiciones de la próxima campaña agrícola y anticipar posibles lluvias, sequías, heladas y el rendimiento de los cultivos.	2	2026-10-07 18:19:04.610611-04	2026-10-07 18:19:04.610611-04
2754a648-da5b-4da6-8445-dd55a0c0787f	9544c7f2-009e-449b-9187-0b902a06cfbd	/uploads/reports/general/upload_91412169f8e2.jpg	Canto del puku: “Phukuro phujti” indica buena cosecha y abundancia; mientras que “t´uqux t´uqux” se interpreta como señal de baja producción.	2	2026-10-07 18:29:29.253761-04	2026-10-07 18:29:29.253761-04
ea40b443-e7fd-4db0-ada1-5a7f094237d6	8d819be3-b095-4fc4-881c-b191de469d3f	/uploads/reports/general/upload_91343983211e.jpg	planta	2	2026-10-06 23:33:03.171376-04	2026-10-06 23:33:03.171376-04
95a8f36d-660e-4108-ba61-6b09676439bd	69d348f2-f635-4acf-bf43-2735a5ef19c5	/uploads/reports/general/upload_914013587eae.jpg	ave yaca yaca hembra	2	2026-10-07 15:29:18.085572-04	2026-10-07 15:29:18.085572-04
92a66c55-16d5-44e3-9621-824b1a363cac	69d348f2-f635-4acf-bf43-2735a5ef19c5	/uploads/reports/general/upload_91401314bfe0.jpg	ave yaca yaca macho	2	2026-10-07 15:28:34.552713-04	2026-10-07 15:29:41.874026-04
2dcb13f4-de35-4f83-8f9e-6965a8a804ff	346a15ec-89a6-49f2-b90e-b95a4fed53de	/uploads/reports/general/upload_914057034253.jpg	Ave del Qiri Qiri	2	2026-10-07 16:41:43.032852-04	2026-10-07 16:41:43.032852-04
e309fa38-966e-40df-ba1c-6bb5f12f6b18	346a15ec-89a6-49f2-b90e-b95a4fed53de	/uploads/reports/general/upload_91406014116e.jpg	Nido del qiri qiri: La altura a la que se construye el nido en relación con el nivel del lago se utiliza como indicador natural. Un nido construido cerca del nivel del lago se interpreta como señal de un período seco, mientras que un nido ubicado a mayor altura se asocia con una posible temporada de lluvias.	2	2026-10-07 16:46:54.700442-04	2026-10-07 16:46:54.700442-04
41f266c9-502b-4ad2-9240-a660f2cf69bb	b0e31123-8232-4a0c-90a6-e1bc9c3fce1c	/uploads/reports/general/upload_91406959259a.jpg	ave Ch'ijta	2	2026-10-07 17:02:39.352393-04	2026-10-07 17:02:39.352393-04
d666c1a0-b0f2-43d6-ae3f-54afa56158f6	e733ae51-7ff4-4788-8309-9be6e8cdfe85	/uploads/reports/general/upload_91407755bf31.jpg	imagen del liqi liqi	2	2026-10-07 17:15:55.438484-04	2026-10-07 17:15:55.438484-04
60defb3b-911c-4127-baef-78f86425aaf3	e733ae51-7ff4-4788-8309-9be6e8cdfe85	/uploads/reports/general/upload_91407814c61c.jpg	Huevos de Liqi Liqi: su coloración y manchas son observadas tradicionalmente como indicadores naturales del comportamiento esperado del clima y la temporada agrícola.	2	2026-10-07 17:16:54.367032-04	2026-10-07 17:16:54.367032-04
0b0e96a0-f1ec-4ac9-9492-b8d9d65cbff4	e733ae51-7ff4-4788-8309-9be6e8cdfe85	/uploads/reports/general/upload_91407923c04e.jpg	Huevos de Liqi Liqi: su coloración y manchas son observadas tradicionalmente como indicadores naturales del comportamiento esperado del clima y la temporada agrícola.	2	2026-10-07 17:18:43.453561-04	2026-10-07 17:18:43.453561-04
376bb6e2-6a87-4d62-92d2-aff6e70ccb1a	e733ae51-7ff4-4788-8309-9be6e8cdfe85	/uploads/reports/general/upload_91407981b37f.jpg	Huevos de Liqi Liqi ubicados sobre un surco de cultivo. Esta ubicación se interpreta tradicionalmente como una señal de posibles condiciones lluviosas durante la temporada agrícola.	2	2026-10-07 17:19:41.993967-04	2026-10-07 17:19:41.993967-04
d11844e4-87fe-4a95-bce3-a5fe554fd3ac	24cf21b2-453c-4ea9-a0b8-c709edc031ce	/uploads/reports/general/upload_91408598f2dd.jpg	Lagartija con cola\r\nIndicador: Ausencia de heladas.\r\nLa observación de una lagartija activa y con su cola completa se interpreta como señal de que no se esperan heladas en la zona	2	2026-10-07 17:29:58.676945-04	2026-10-07 17:29:58.676945-04
206f0147-7f27-46f8-9282-da3915c03608	24cf21b2-453c-4ea9-a0b8-c709edc031ce	/uploads/reports/general/upload_91408660c55a.jpg	Lagartija sin cola: Su presencia es interpretada como una señal natural de posible riesgo de heladas, por lo que se recomienda tomar precauciones para proteger los cultivos.	2	2026-10-07 17:31:00.067737-04	2026-10-07 17:31:00.067737-04
0e1dcf38-f5cc-493d-847b-3d383cde13ea	24cf21b2-453c-4ea9-a0b8-c709edc031ce	/uploads/reports/general/upload_914088379905.jpg	La orientación de la entrada de la cueva de la lagartija permite interpretar las condiciones climáticas esperadas: hacia el norte indica un buen año; hacia el sur, riesgo de heladas y granizadas; y hacia el este, posibilidad de heladas de menor intensidad.	2	2026-10-07 17:33:57.545703-04	2026-10-07 17:33:57.545703-04
b5013ec6-2952-42b9-9fa0-8a6947c431c0	94fa9644-9b49-4b98-8a24-3d54dff31d23	/uploads/reports/general/upload_914091932389.jpg	El color de las heces del zorro es considerado un indicador natural de la producción agrícola. Cuando las heces presentan una coloración clara o blanquecina, se interpreta como señal de que se tendrá una buena producción agrícola. En cambio, cuando presentan una coloración oscura, se relacionan con una posible baja producción durante la campaña agrícola.	2	2026-10-07 17:39:53.009061-04	2026-10-07 17:39:53.009061-04
e334d008-b437-4cfc-aece-f4742812727a	94fa9644-9b49-4b98-8a24-3d54dff31d23	/uploads/reports/general/upload_9140931767ba.jpg	imagen del zorro: Lugar donde aúlla el zorro, se interpreta como una señal que indica el lugar adecuado para realizar la siembra.	2	2026-10-07 17:41:57.016163-04	2026-10-07 17:41:57.016163-04
7aef0a3e-d998-4b02-90dc-db5099eb0a8c	ad04acdd-24bb-4393-98a7-f6b295b1089c	/uploads/reports/general/upload_914097806a9c.jpg	imagen del tuju	2	2026-10-07 17:49:40.984377-04	2026-10-07 17:49:40.984377-04
c82a6e1c-b7b8-4cfd-88e7-efefad4263f1	ad04acdd-24bb-4393-98a7-f6b295b1089c	/uploads/reports/general/upload_914103230ae5.jpg	Madriguera del tuju: La forma, ubicación y tierra de la madriguera son interpretadas como señales del comportamiento del clima y la producción. Tierra grumosa y montones de tierra indican buena producción; tierra suelta y ausencia de montones se relacionan con baja producción y tiempo anormal. Las madrigueras en laderas o lugares altos anuncian un año lluvioso, mientras que en la pampa indican pocas lluvias.	2	2026-10-07 17:58:43.259521-04	2026-10-07 17:58:43.259521-04
1a9d8a8b-f1aa-48c4-9d11-346e742f4ac8	b0044991-656e-4c3a-9522-806fd0e2b027	/uploads/reports/general/upload_914106901c50.jpg	El alacrán es considerado un indicador natural del inicio de la época agrícola y de la producción de quinua. Su aparición entre agosto y octubre coincide con la época de siembra. Cuando se observa gordo, de color plomizo y con manchas en la parte inferior del abdomen similares a granos de quinua blanca, se interpreta como una señal de buena producción y buen augurio para la cosecha.	2	2026-10-07 18:04:50.214387-04	2026-10-07 18:04:50.214387-04
\.


--
-- Data for Name: observador_indice; Type: TABLE DATA; Schema: sinb; Owner: sinagersat
--

COPY sinb.observador_indice (id, id_usuario, id_indicador_natural, tipo, valor, fecha_calculo) FROM stdin;
\.


--
-- Data for Name: pronostico_corto; Type: TABLE DATA; Schema: sinb; Owner: sinagersat
--

COPY sinb.pronostico_corto (id, codigo, id_categoria, fecha_emision, fecha_inicio, fecha_fin, texto_observador, confianza, estado, creado_en, id_pt_off, id_usuario_subio, id_municipio, es_ingesta, codigo_comunidad) FROM stdin;
ddfb0c18-7be5-4cb8-907c-ce9e662f2a2e	PT-4	fed0effb-ec87-4318-b749-c13bc6160801	2020-11-04	2020-11-04	2020-11-07	Sensacion termica de calor muy fuerte 	MEDIA	EMITIDO	2026-10-03 12:34:09.768829-04	ddfb0c18-7be5-4cb8-907c-ce9e662f	1045	20302	t	05507675566-D
1c1117b3-224f-464f-8e1c-962d50973a1a	PT-5	fed0effb-ec87-4318-b749-c13bc6160801	2020-11-04	2020-11-04	2020-11-05	Canto de ave Chijta	MEDIA	EMITIDO	2026-10-03 12:34:09.768829-04	1c1117b3-224f-464f-8e1c-962d5097	1045	20302	t	05507675566-D
cc16f029-8f61-4776-b519-f2a53b6d8a09	PT-6	fed0effb-ec87-4318-b749-c13bc6160801	2020-11-04	2020-11-04	2020-11-05	Canto de Chijta	MEDIA	EMITIDO	2026-10-03 12:34:09.768829-04	cc16f029-8f61-4776-b519-f2a53b6d	1045	20302	t	05507675566-D
25e5e25a-8951-4bf2-90a8-70cc6aa755c3	PT-7	fed0effb-ec87-4318-b749-c13bc6160801	2020-12-07	2020-12-07	2020-12-08	Chaqueo sin control	MEDIA	EMITIDO	2026-10-03 12:34:09.768829-04	25e5e25a-8951-4bf2-90a8-70cc6aa7	1045	20302	t	05507675566-D
bec6975f-18fd-423f-83a1-308da18aa0fe	PT-1	fed0effb-ec87-4318-b749-c13bc6160801	2020-10-20	2020-10-20	2020-10-21	Pronostico temporal de prueba	MEDIA	EMITIDO	2026-10-03 12:34:09.768829-04	bec6975f-18fd-423f-83a1-308da18a	809	20302	t	05507675566-D
8ca10213-f73e-4af4-b58f-f00f5326bc5c	PT-2	fed0effb-ec87-4318-b749-c13bc6160801	2020-11-03	2020-11-03	2020-11-04	Hormigas con alas desaparecen del ambiente	MEDIA	EMITIDO	2026-10-03 12:34:09.768829-04	8ca10213-f73e-4af4-b58f-f00f5326	1045	20302	t	05507675566-D
aa3e98a4-21a5-41ec-b2af-63a87faca36c	PT-3	fed0effb-ec87-4318-b749-c13bc6160801	2020-11-04	2020-11-04	2020-11-06	Presencia de hormigas rojas en abundancia	MEDIA	EMITIDO	2026-10-03 12:34:09.768829-04	aa3e98a4-21a5-41ec-b2af-63a87fac	1045	20302	t	05507675566-D
\.


--
-- Data for Name: pronostico_corto_observador; Type: TABLE DATA; Schema: sinb; Owner: sinagersat
--

COPY sinb.pronostico_corto_observador (id_pronostico_corto, id_usuario, confianza, fecha_asignacion) FROM stdin;
bec6975f-18fd-423f-83a1-308da18aa0fe	809	MEDIA	2026-10-04 17:37:15.66559-04
8ca10213-f73e-4af4-b58f-f00f5326bc5c	1045	MEDIA	2026-10-04 17:37:15.66559-04
aa3e98a4-21a5-41ec-b2af-63a87faca36c	1045	MEDIA	2026-10-04 17:37:15.66559-04
ddfb0c18-7be5-4cb8-907c-ce9e662f2a2e	1045	MEDIA	2026-10-04 17:37:15.66559-04
1c1117b3-224f-464f-8e1c-962d50973a1a	1045	MEDIA	2026-10-04 17:37:15.66559-04
cc16f029-8f61-4776-b519-f2a53b6d8a09	1045	MEDIA	2026-10-04 17:37:15.66559-04
25e5e25a-8951-4bf2-90a8-70cc6aa755c3	1045	MEDIA	2026-10-04 17:37:15.66559-04
\.


--
-- Data for Name: significado; Type: TABLE DATA; Schema: sinb; Owner: sinagersat
--

COPY sinb.significado (id, id_grupo, id_comportamiento, significado, categoria, estado, creado_en) FROM stdin;
579aa755-aacd-4961-b3d0-04a984edb3d4	\N	ea9c032f-c37c-489b-a7f8-5fc53d25b8d4	Siembra atrasada	\N	ACTIVO	2026-10-03 11:49:36.899758-04
3d651a8e-79c3-4ef8-9d5c-c2937f605ced	\N	ea9c032f-c37c-489b-a7f8-5fc53d25b8d4	Lugares bajos	\N	ACTIVO	2026-10-03 11:49:36.899758-04
85f63b42-76b4-4ee3-85bb-b1f2f56bf211	\N	7ad032bf-0c25-4986-bc31-393e58e6a130	Siembra intermedia	\N	ACTIVO	2026-10-03 11:49:36.899758-04
af2d9f25-0f37-460e-bd60-6303c730e72e	\N	9cf41b17-fc82-4a16-a4ef-15ec224a437c	Producción regular	\N	ACTIVO	2026-10-03 11:49:36.899758-04
65599458-b84c-4471-ad5c-847ce2ed9c52	\N	9cf41b17-fc82-4a16-a4ef-15ec224a437c	Lluvia variable	\N	ACTIVO	2026-10-03 11:49:36.899758-04
882cae81-cfb8-451c-aa0a-a967628d3a6a	\N	ba01dcf5-7ccd-47f2-a746-35a27ee8b90b	Siembra intermedia	\N	ACTIVO	2026-10-03 11:49:36.899758-04
95c34ae7-54a0-46d1-9791-90efb6b200e9	\N	773beeaf-eed2-4df4-84b6-3320831ca59b	Producción regular	\N	ACTIVO	2026-10-03 11:49:36.899758-04
c3bf62bd-643a-4caa-b68f-1e06326b2a66	\N	773beeaf-eed2-4df4-84b6-3320831ca59b	Helada leve	\N	ACTIVO	2026-10-03 11:49:36.899758-04
c1d689bb-5680-4e1d-aea9-2c8a77e0aeb5	\N	3b2ab779-645f-4b19-96a9-867448e9fa37	Helada fuerte	\N	ACTIVO	2026-10-03 11:49:36.899758-04
5f0cb902-0c1c-4092-bd99-d2749ae4160d	\N	ee82a1fb-a981-4fd3-94bb-eea8ccf4e8b4	Siembra intermedia	\N	ACTIVO	2026-10-03 11:49:36.899758-04
9012c023-b9ca-4299-afdb-7e0d79c529d0	\N	f42eba8f-a7f3-4782-bf3e-0b55e27546f3	Lugares altos	\N	ACTIVO	2026-10-03 11:49:36.899758-04
fbcd29a0-5685-4a8a-beaa-c40128a6b1f6	\N	f42eba8f-a7f3-4782-bf3e-0b55e27546f3	Mucha lluvia	\N	ACTIVO	2026-10-03 11:49:36.899758-04
56e47b97-f323-4274-b609-a8f8eae73a99	\N	667aa523-678a-4c21-bf13-bb2b8ff4c230	Lugares bajos	\N	ACTIVO	2026-10-03 11:49:36.899758-04
d8dd4b0a-3852-4080-bf5b-8d5ccce3d9b1	\N	667aa523-678a-4c21-bf13-bb2b8ff4c230	Poca lluvia	\N	ACTIVO	2026-10-03 11:49:36.899758-04
45b1870e-c29c-4f3c-aa0c-0c37c30aeef1	\N	7311e01f-fd78-484f-8f80-75b2621c25a2	Helada suave	\N	ACTIVO	2026-10-03 11:49:36.899758-04
65b5cd00-4fa5-4a7e-ad50-7af14f051ef3	\N	7311e01f-fd78-484f-8f80-75b2621c25a2	Granizada suave	\N	ACTIVO	2026-10-03 11:49:36.899758-04
dfc2fece-3af9-4c4c-934b-7ef842e3d852	\N	9c3334f9-e5f1-4ba3-9157-b16199f264c8	Mucha lluvia	\N	ACTIVO	2026-10-03 11:49:36.899758-04
576ed3bb-da7a-4190-a11b-302fc4bcce81	\N	b55294e6-2b44-482c-9e23-3b8f2cff34bb	Poca lluvia	\N	ACTIVO	2026-10-03 11:49:36.899758-04
1bba91fe-b8b1-4460-9067-3665fe269461	\N	f8331191-ed3e-4b04-aded-e80fe7e504d4	Buena producción de papa	\N	ACTIVO	2026-10-03 11:49:36.899758-04
503a9ff7-d92c-42ab-86de-b7d7766e9db1	\N	45242906-441b-48be-a41c-f9f463db6653	Poca lluvia	\N	ACTIVO	2026-10-03 11:49:36.899758-04
9392133a-9377-4e90-9b75-3649944247ae	\N	70694b24-0b86-4fbb-9f59-da1084f7072b	Mucha lluvia	\N	ACTIVO	2026-10-03 11:49:36.899758-04
435fd072-ac0d-4935-9e72-848fdd2e61cb	\N	cc9f141e-1613-43d1-bb60-baae3a7a90fd	Poca lluvia	\N	ACTIVO	2026-10-03 11:49:36.899758-04
51105562-3bb1-44aa-81ae-7e22bcf84993	\N	4f41d689-0f34-4649-98e5-77aae5086cd5	Mucha lluvia	\N	ACTIVO	2026-10-03 11:49:36.899758-04
f13db195-88f1-4f14-a3c4-1495f8905c5e	\N	6b129582-ef10-4d3e-bc27-52c0713fb676	Lluvia normal	\N	ACTIVO	2026-10-03 11:49:36.899758-04
ba6cfb97-33ea-4f63-bfb1-9eb1dd9a17d5	\N	6b129582-ef10-4d3e-bc27-52c0713fb676	Helada suave	\N	ACTIVO	2026-10-03 11:49:36.899758-04
7af98ecb-ac51-4b35-bf8e-5cc4578f0399	\N	667aa523-678a-4c21-bf13-bb2b8ff4c230	Poca lluvia	\N	ACTIVO	2026-10-03 11:49:36.899758-04
5993845a-1de6-474c-8af2-282635048d15	\N	fe49831e-834e-4624-baef-48fe52243913	Poca lluvia	\N	ACTIVO	2026-10-03 11:49:36.899758-04
5aca0bd5-cd70-4a69-8a16-d91de1c26c0c	\N	7588741e-b417-47b3-a156-d71e272a4f71	Poca lluvia	\N	ACTIVO	2026-10-03 11:49:36.899758-04
f7f4488e-f1e8-4287-99a4-cd7620fe4e7b	\N	957164cb-68fc-4864-8d0c-92de5ac605b8	Buena producción	\N	ACTIVO	2026-10-03 11:49:36.899758-04
57769e0e-81e1-42be-ae4d-8caa1ef9420d	\N	957164cb-68fc-4864-8d0c-92de5ac605b8	Lluvia normal	\N	ACTIVO	2026-10-03 11:49:36.899758-04
e26a3f99-1329-4cd1-9b3e-a5dea91403fd	\N	7ea0e807-73cf-45f5-a7c0-613bc7292a77	Mucha lluvia	\N	ACTIVO	2026-10-03 11:49:36.899758-04
e4bc6c0a-f113-4447-96d3-f927895bda90	\N	fba3710c-1934-495e-9d97-aadaf5b76ffe	Poca lluvia	\N	ACTIVO	2026-10-03 11:49:36.899758-04
35f95255-e9eb-4697-828b-21145efb3701	\N	b86205dc-c210-483a-82f4-12f5e3e21d74	Lluvia normal	\N	ACTIVO	2026-10-03 11:49:36.899758-04
c0d32c4b-8032-4edd-b509-3f3436f85ca2	\N	5ea118db-90af-4ead-8533-ad0ac0873c4f	Regular producción	\N	ACTIVO	2026-10-03 11:49:36.899758-04
55bc6ebc-082d-4e7c-9dbf-f8330362329b	\N	b038de67-fd48-4963-960a-a4419e86fafa	Buena producción	\N	ACTIVO	2026-10-03 11:49:36.899758-04
9993aa51-cda5-47a9-bfed-2980685695e6	\N	bcd57196-7a62-4189-a529-19c2cefc554a	Siembra intermedia	\N	ACTIVO	2026-10-03 11:49:36.899758-04
c43accee-8618-482b-b2e6-29e41bf05dc1	\N	ba01dcf5-7ccd-47f2-a746-35a27ee8b90b	Siembra intermedia	\N	ACTIVO	2026-10-03 11:49:36.899758-04
d74e0323-697c-4fcc-afca-cbbb0854f511	\N	bc46d79e-9464-4362-b684-ac64b5d24bf3	Producción regular	\N	ACTIVO	2026-10-03 11:49:36.899758-04
256a356f-13eb-4884-a4ef-afb0fd7974cb	\N	bc46d79e-9464-4362-b684-ac64b5d24bf3	Helada leve	\N	ACTIVO	2026-10-03 11:49:36.899758-04
c255ddf7-150a-4f13-9b01-fd60fe8c9dae	\N	b26a96ae-a6b0-4663-a561-4fc158504aa4	Helada fuerte	\N	ACTIVO	2026-10-03 11:49:36.899758-04
5ae59f28-15ff-4141-b3d6-ba3958b47e3d	\N	ee82a1fb-a981-4fd3-94bb-eea8ccf4e8b4	Siembra intermedia	\N	ACTIVO	2026-10-03 11:49:36.899758-04
250e6850-c2d5-4416-b7f2-7de4d2f0010a	\N	4f1a1d9b-de03-462c-bd61-5f81af6691a6	Lugares altos	\N	ACTIVO	2026-10-03 11:49:36.899758-04
f1d5b1c3-693d-4548-bfd4-626ccb0f6141	\N	4f1a1d9b-de03-462c-bd61-5f81af6691a6	Mucha lluvia	\N	ACTIVO	2026-10-03 11:49:36.899758-04
685e4705-0bfa-41de-82f0-9250657d6d10	\N	effa0a21-c3c4-497f-81f4-413e902bd989	Granizada fuerte	\N	ACTIVO	2026-10-03 11:49:36.899758-04
bdea16e4-a6e5-4259-9115-57a2ca57803b	\N	a4f8cb30-4c06-4e59-94db-c5afa9603a30	Mala producción de papa	\N	ACTIVO	2026-10-03 11:49:36.899758-04
4fcc4d5b-25c1-436a-88c3-c2f38bf085e4	\N	5d7f4dc9-af2a-4e8c-8020-bf4845e6aab2	Mucha lluvia	\N	ACTIVO	2026-10-03 11:49:36.899758-04
623c18f6-ced5-4fef-a449-6c2e88a77956	\N	48c23159-2a91-4668-8e2b-80462c06c204	Poca lluvia	\N	ACTIVO	2026-10-03 11:49:36.899758-04
ced4b4f9-3fb4-4934-9583-b759055c2256	\N	2a54faa7-77c9-4354-9c4a-00ffa9c498b7	Siembra intermedia	\N	ACTIVO	2026-10-03 11:49:36.899758-04
6219347d-267b-476b-a0cf-6c01def0879e	\N	2a54faa7-77c9-4354-9c4a-00ffa9c498b7	Mucha lluvia	\N	ACTIVO	2026-10-03 11:49:36.899758-04
f79cb15e-e7f1-4dfb-bb9e-0dc1d5adff6f	\N	160f9ae6-4fa1-4078-ba6c-92550a06dd41	Mucha lluvioa	\N	ACTIVO	2026-10-03 11:49:36.899758-04
b6120cad-5c4a-443f-b7dc-4b3b34d6d2af	\N	adb31f7b-e0a1-4061-ab37-f0f68771cd73	Regular producción	\N	ACTIVO	2026-10-03 11:49:36.899758-04
4874ddb4-02a0-44f0-b62b-cbc32bd6aff2	\N	5c1e5807-9145-40df-b7bc-27404a9a7a8f	Mala producción	\N	ACTIVO	2026-10-03 11:49:36.899758-04
696efaac-7a35-4eef-9f87-9607f0624c1e	\N	7ea0e807-73cf-45f5-a7c0-613bc7292a77	Mucha lluvia	\N	ACTIVO	2026-10-03 11:49:36.899758-04
f20b7eb2-fa76-4bbc-a080-4b0b524f98a9	\N	fba3710c-1934-495e-9d97-aadaf5b76ffe	Poca lluvia	\N	ACTIVO	2026-10-03 11:49:36.899758-04
70469146-5bf7-44b5-af34-acf78024ae93	\N	ecbbdf04-4068-4102-a871-393ccd008fe2	Poca lluvia	\N	ACTIVO	2026-10-03 11:49:36.899758-04
fda48780-ba53-4101-a24c-b777f9c29218	\N	b60bc466-759c-45fc-a201-a9fd2756f006	Siembra intermedia	\N	ACTIVO	2026-10-03 11:49:36.899758-04
2a6b30d0-92f8-4b17-9259-674504218a8e	\N	b60bc466-759c-45fc-a201-a9fd2756f006	Lugares bajos	\N	ACTIVO	2026-10-03 11:49:36.899758-04
f8ad7c75-9cca-42e3-afa9-fed118ef9ddd	\N	b60bc466-759c-45fc-a201-a9fd2756f006	Regular producción	\N	ACTIVO	2026-10-03 11:49:36.899758-04
bab585d3-eec6-42f4-a607-55d9db8a918a	\N	b60bc466-759c-45fc-a201-a9fd2756f006	Lluvia adelantada	\N	ACTIVO	2026-10-03 11:49:36.899758-04
4cabf095-c177-48c7-91c4-a913e1951f2d	\N	b60bc466-759c-45fc-a201-a9fd2756f006	Helada suave	\N	ACTIVO	2026-10-03 11:49:36.899758-04
39c4b466-9c0a-4b0b-915a-8ce6d11f2cf8	\N	a1c9ecad-d25d-4fdc-8bc7-1a0ec237b798	Poca lluvia	\N	ACTIVO	2026-10-03 11:49:36.899758-04
8f85de07-fa96-4e69-9af7-d9e956454f00	\N	b60bc466-759c-45fc-a201-a9fd2756f006	Lluvia irregular	\N	ACTIVO	2026-10-03 11:49:36.899758-04
676a8bad-5b1d-47b7-aa85-875037ab5873	\N	b60bc466-759c-45fc-a201-a9fd2756f006	Helada suave	\N	ACTIVO	2026-10-03 11:49:36.899758-04
1cc52e26-bbd8-4bd7-a5da-38a807f7ea35	\N	b60bc466-759c-45fc-a201-a9fd2756f006	Granizada intensa	\N	ACTIVO	2026-10-03 11:49:36.899758-04
cea26a70-7c3a-465e-b723-ac17703a06e5	\N	23f2984c-7e9b-4dc5-a6c7-70c66fb23177	Lugares altos	\N	ACTIVO	2026-10-03 11:49:36.899758-04
8a3a37c1-e645-4f47-b534-bbd83116355d	\N	23f2984c-7e9b-4dc5-a6c7-70c66fb23177	Lluvias adelantadas	\N	ACTIVO	2026-10-03 11:49:36.899758-04
d8d102f0-f497-4b08-a2a7-a5e4c944834e	\N	23f2984c-7e9b-4dc5-a6c7-70c66fb23177	Helada suave	\N	ACTIVO	2026-10-03 11:49:36.899758-04
9dae2f99-ea29-428f-88b1-eb0f95527ecf	\N	23f2984c-7e9b-4dc5-a6c7-70c66fb23177	Granizada intensa	\N	ACTIVO	2026-10-03 11:49:36.899758-04
5176e5f8-b189-4261-a8e0-a1c0e65ce262	\N	50cf28e9-ad6e-4b50-bc90-a99e450db2aa	Poca lluvia	\N	ACTIVO	2026-10-03 11:49:36.899758-04
139be3ab-bab2-4f7a-881b-f58ca9d508b3	\N	b60bc466-759c-45fc-a201-a9fd2756f006	Siembra atrasada	\N	ACTIVO	2026-10-03 11:49:36.899758-04
62a14cef-0259-4c39-82c6-ddfe2839b024	\N	325e5656-1ec0-42d6-a1bc-291168988eba	Lluvia normal	\N	ACTIVO	2026-10-03 11:49:36.899758-04
16f75539-c1bf-4e42-b312-569cd6c077d1	\N	fc0ef2cd-13ee-4fb0-9128-4655eb9cee8c	Poca lluvia	\N	ACTIVO	2026-10-03 11:49:36.899758-04
cf2ce495-c27a-4ebf-a3aa-e253448d4ccd	\N	1fd09ef2-306d-4b78-b46c-e5c8863429f7	Siembra intermedia	\N	ACTIVO	2026-10-03 11:49:36.899758-04
0917cd29-b7b3-4a59-bdd9-f0122b7eab6b	\N	1fd09ef2-306d-4b78-b46c-e5c8863429f7	Regular producción	\N	ACTIVO	2026-10-03 11:49:36.899758-04
ed66f247-e645-4302-8294-247d2d1c2e22	\N	1fd09ef2-306d-4b78-b46c-e5c8863429f7	Helada suave	\N	ACTIVO	2026-10-03 11:49:36.899758-04
f436ae55-d72f-464b-ab0b-bc1682803c9e	\N	b0e3c5c9-bae7-4d91-9ae9-ae137d9cb8c3	Siembra adelantada	\N	ACTIVO	2026-10-03 11:49:36.899758-04
0597f05e-3173-420a-9c20-8059a049b47a	\N	d2c6a76d-4bfe-4560-93fe-8d215abcc1f6	Buena producción	\N	ACTIVO	2026-10-03 11:49:36.899758-04
766542c0-604e-48b6-96f1-c5039b00fbc4	\N	d2c6a76d-4bfe-4560-93fe-8d215abcc1f6	Lluvia atrasada	\N	ACTIVO	2026-10-03 11:49:36.899758-04
ccf22370-c5f0-4dd9-b16a-78d4f0e705f7	\N	d2c6a76d-4bfe-4560-93fe-8d215abcc1f6	Sin helada	\N	ACTIVO	2026-10-03 11:49:36.899758-04
684662fb-fa07-4859-a830-08bd0360891a	\N	1fd09ef2-306d-4b78-b46c-e5c8863429f7	Siembra intermedia	\N	ACTIVO	2026-10-03 11:49:36.899758-04
6118c338-9234-4c07-b427-ebb5f41ce5e5	\N	1fd09ef2-306d-4b78-b46c-e5c8863429f7	Lugares bajos	\N	ACTIVO	2026-10-03 11:49:36.899758-04
5ad9ef12-011d-4a69-90a2-166376029f32	\N	1fd09ef2-306d-4b78-b46c-e5c8863429f7	Buena producción	\N	ACTIVO	2026-10-03 11:49:36.899758-04
c6f27c85-1255-4152-af47-c47660e33890	\N	1fd09ef2-306d-4b78-b46c-e5c8863429f7	Lluvia normal	\N	ACTIVO	2026-10-03 11:49:36.899758-04
95c9771d-b353-4378-b211-f3376c7f782a	\N	1fd09ef2-306d-4b78-b46c-e5c8863429f7	Helada suave	\N	ACTIVO	2026-10-03 11:49:36.899758-04
25766b8b-eb38-4d1c-8c9f-a7c9cd66c40a	\N	6661c7a9-b859-4ff6-a7ee-01bfb7518842	Poca lluvia	\N	ACTIVO	2026-10-03 11:49:36.899758-04
128179eb-6bbe-4537-8719-3b0b91798a5e	\N	b0e3c5c9-bae7-4d91-9ae9-ae137d9cb8c3	Helada suave	\N	ACTIVO	2026-10-03 11:49:36.899758-04
2d454df0-b859-44b9-9680-c39efa7f1819	\N	2bddc9a1-0e48-40b2-9571-5ebb7a8fcfd7	Sin heladas	\N	ACTIVO	2026-10-03 11:49:36.899758-04
a6cd72c5-31f4-47ee-8410-486dc958488c	\N	6eec67a7-716a-428c-8843-fa9fb3299c16	Helada fuerte	\N	ACTIVO	2026-10-03 11:49:36.899758-04
32a7e27a-bf74-4774-9c14-b0044b1317f4	\N	9bd99341-b1fa-407d-9726-141a829c6acc	Siembra intermedia	\N	ACTIVO	2026-10-03 11:49:36.899758-04
20d91a1d-a8de-414c-9b08-cc4d32a63f68	\N	9bd99341-b1fa-407d-9726-141a829c6acc	Regular producción	\N	ACTIVO	2026-10-03 11:49:36.899758-04
dfa012a0-e8c6-47c1-b15a-543e81967194	\N	9bd99341-b1fa-407d-9726-141a829c6acc	Lluvia irregular	\N	ACTIVO	2026-10-03 11:49:36.899758-04
a3f828eb-e578-447a-9e3f-65ff9f90d9c6	\N	9bd99341-b1fa-407d-9726-141a829c6acc	Heladas suave	\N	ACTIVO	2026-10-03 11:49:36.899758-04
aa81b557-8cad-4973-b87f-93b110a21886	\N	9bd99341-b1fa-407d-9726-141a829c6acc	Granizada intensa	\N	ACTIVO	2026-10-03 11:49:36.899758-04
2db36b64-47b3-468c-b2f6-6885e5943218	\N	9bd99341-b1fa-407d-9726-141a829c6acc	Buena producción	\N	ACTIVO	2026-10-03 11:49:36.899758-04
8119eea7-968d-47be-8eb9-a8aa40afd9d0	\N	9bd99341-b1fa-407d-9726-141a829c6acc	Poca lluvia	\N	ACTIVO	2026-10-03 11:49:36.899758-04
3a9b33f6-b159-4c46-bd91-51d78c06130f	\N	74a601da-27e9-468c-8066-2bf0438ea37c	Poca lluvia	\N	ACTIVO	2026-10-03 11:49:36.899758-04
ec055609-6b9a-4b18-9ec5-70e71e188474	\N	52b6fdb4-93d0-40dc-af7d-752db5be5565	Buena producción	\N	ACTIVO	2026-10-03 11:49:36.899758-04
5d913803-d6a9-470c-9259-2670cd237d45	\N	e9dc9e49-079a-4d0f-b153-19f6c08ce659	Mala producción	\N	ACTIVO	2026-10-03 11:49:36.899758-04
b07355bb-9554-435a-964c-462c53280c60	\N	e6ac9161-8372-40d9-b09e-3206cc7b6971	Siembra adelantada	\N	ACTIVO	2026-10-03 11:49:36.899758-04
5f93a245-d6cc-4572-a9a9-c56fac25ab12	\N	8252181a-dda1-4de1-81bd-8f928e802d59	Siembra intermedia	\N	ACTIVO	2026-10-03 11:49:36.899758-04
b36a2d69-1e82-4c31-be6f-e143ccc170b9	\N	b97ead9f-a6fc-46a6-ac44-2a282e9b7e71	Siembra intermedia	\N	ACTIVO	2026-10-03 11:49:36.899758-04
56cd18f5-9cd9-4eaa-bb73-e55cc198956e	\N	67a66bac-a137-47f7-bb07-ec06c4ca4141	Buena produccion	\N	ACTIVO	2026-10-03 11:49:36.899758-04
1b3db5c4-49fb-4634-b75b-b0e48f5bf979	\N	59e17668-0929-4b1d-93d9-58f6c22adcf7	Mala producción	\N	ACTIVO	2026-10-03 11:49:36.899758-04
01de3ea6-fb0d-4b5b-9c6e-bc882dcb512d	\N	dfb4a7a0-3681-429d-9671-18c72217fbfd	Lluvia normal	\N	ACTIVO	2026-10-03 11:49:36.899758-04
e3808204-e105-4873-8f85-7a04fbd7a8db	\N	dfb4a7a0-3681-429d-9671-18c72217fbfd	Lluvia normal	\N	ACTIVO	2026-10-03 11:49:36.899758-04
6f666347-013a-43b1-bc35-73b7e2468f73	\N	b37966ff-0661-44e1-b755-e44d25cd8714	Poca lluvia	\N	ACTIVO	2026-10-03 11:49:36.899758-04
fc348f71-434f-452b-8fa8-3d0656c822a6	\N	b37966ff-0661-44e1-b755-e44d25cd8714	Cocecha buena	\N	ACTIVO	2026-10-03 11:49:36.899758-04
184c0d8f-cdbf-4e32-be60-e7d963481287	\N	b37966ff-0661-44e1-b755-e44d25cd8714	Lugar de siembra Alta	\N	ACTIVO	2026-10-03 11:49:36.899758-04
a6304c4e-e8e1-4a44-8b0e-1447a3d0e924	\N	dfb4a7a0-3681-429d-9671-18c72217fbfd	Cocecha buena	\N	ACTIVO	2026-10-03 11:49:36.899758-04
ae25e8d4-0ebe-44cc-aa20-17bb7286d023	\N	dfb4a7a0-3681-429d-9671-18c72217fbfd	Lugar de siembra Alta	\N	ACTIVO	2026-10-03 11:49:36.899758-04
19a7ff5d-d684-4ac9-8929-2a3fdac41f0a	\N	dfb4a7a0-3681-429d-9671-18c72217fbfd	Poca lluvia	\N	ACTIVO	2026-10-03 11:49:36.899758-04
80f6a9e4-62fd-4857-87ef-f2cc608c9f46	\N	dfb4a7a0-3681-429d-9671-18c72217fbfd	Poca lluvia	\N	ACTIVO	2026-10-03 11:49:36.899758-04
a77b68d7-8bdc-4ed9-a592-541e9fdc3924	\N	45c6624b-d22c-4472-a83a-c81cf9bfbd2d	Lluvia normal	\N	ACTIVO	2026-10-03 11:49:36.899758-04
6e9a2cac-d9d9-44b5-b5db-49da4c8a4514	\N	45c6624b-d22c-4472-a83a-c81cf9bfbd2d	Cocecha buena	\N	ACTIVO	2026-10-03 11:49:36.899758-04
8f2aef1b-ef95-4691-aa62-4ad973828ea4	\N	45c6624b-d22c-4472-a83a-c81cf9bfbd2d	Lugar de siembra humeda	\N	ACTIVO	2026-10-03 11:49:36.899758-04
58cd9a81-83c1-4bba-b542-ca2399884921	\N	45c6624b-d22c-4472-a83a-c81cf9bfbd2d	Lugar de siembra humeda	\N	ACTIVO	2026-10-03 11:49:36.899758-04
9d7d077c-d74c-44ee-bdf5-0de99bf1bffb	\N	45c6624b-d22c-4472-a83a-c81cf9bfbd2d	Lugar de siembra Alta	\N	ACTIVO	2026-10-03 11:49:36.899758-04
cbcf410a-3006-494f-bcb3-a041b90f60e2	\N	18e21205-d47a-4a32-ba80-c3fe5bbd0ca7	Cocecha buena	\N	ACTIVO	2026-10-03 11:49:36.899758-04
7d3f347d-a5d2-4d01-9875-2f01c2664231	\N	18e21205-d47a-4a32-ba80-c3fe5bbd0ca7	Cocecha buena	\N	ACTIVO	2026-10-03 11:49:36.899758-04
df1e7b9e-cd23-4119-97bd-c4eea6238e10	\N	c0cc9d1e-3f3a-4acd-b0df-1608fc85f61e	Cocecha buena	\N	ACTIVO	2026-10-03 11:49:36.899758-04
a151adae-5484-4f21-9b84-fddbe37737ae	\N	2ff158ad-6120-4bce-b3ab-f024ef2bd857	Cocecha regular	\N	ACTIVO	2026-10-03 11:49:36.899758-04
ca50f787-d9a1-4844-9905-8f9c7425d5d4	\N	dcb9cff5-3826-499a-9127-69c8ad999e81	Cocecha mala	\N	ACTIVO	2026-10-03 11:49:36.899758-04
9a5b8a56-389e-4cfe-94f8-f6e0fb3d7144	\N	2ff158ad-6120-4bce-b3ab-f024ef2bd857	Lluvia irregular	\N	ACTIVO	2026-10-03 11:49:36.899758-04
1e4d11f7-9ec2-429a-a72c-6a0eb9c6d355	\N	169d7548-33e1-4257-b1be-05591697bc28	Lluvia atrasada	\N	ACTIVO	2026-10-03 11:49:36.899758-04
796b56bf-0d1d-4b9f-a20f-b5b6f975960a	\N	169d7548-33e1-4257-b1be-05591697bc28	Cocecha regular	\N	ACTIVO	2026-10-03 11:49:36.899758-04
5ea0685b-79dc-455d-a75c-3b34be1738e6	\N	169d7548-33e1-4257-b1be-05591697bc28	Epoca de siembra adelantada	\N	ACTIVO	2026-10-03 11:49:36.899758-04
58b80a6d-fa86-433e-b860-d5b845b3ff16	\N	86b608e7-98b3-4cf8-bdf7-98c2a9248e53	Lluvia adelantada	\N	ACTIVO	2026-10-03 11:49:36.899758-04
81ce9dfb-0756-46b8-b789-a3632a26e46b	\N	86b608e7-98b3-4cf8-bdf7-98c2a9248e53	Epoca de siembra adelantada	\N	ACTIVO	2026-10-03 11:49:36.899758-04
e1f26463-1522-4de7-bac5-edf906dc1041	\N	86b608e7-98b3-4cf8-bdf7-98c2a9248e53	Cocecha regular	\N	ACTIVO	2026-10-03 11:49:36.899758-04
b1b47607-3eb4-43d8-bd73-ddb08fc3d0bf	\N	9a00a7e6-7748-490f-8bf7-b7a01d171ca0	Epoca de siembra adelantada	\N	ACTIVO	2026-10-03 11:49:36.899758-04
3373b4e6-84d6-484b-9b6f-774b55022e67	\N	9a00a7e6-7748-490f-8bf7-b7a01d171ca0	Cocecha buena	\N	ACTIVO	2026-10-03 11:49:36.899758-04
9ccbd9d9-27d2-465f-a4e8-75b44356efe1	\N	94b02c92-ca90-40b5-bf9a-4a8cf44cafdf	Cocecha regular	\N	ACTIVO	2026-10-03 11:49:36.899758-04
4dc777bf-fa23-45b2-99cd-e10146471a7f	\N	8cbceb74-aea8-4439-a1e2-652b9b9337b0	Cocecha buena	\N	ACTIVO	2026-10-03 11:49:36.899758-04
a9efaf47-865d-4939-9083-8dbbbe65fede	\N	965b5a81-e8b5-46bf-a4d2-7a862b402233	Cocecha mala	\N	ACTIVO	2026-10-03 11:49:36.899758-04
91f4492c-0e91-45db-890c-6217d5a9e628	\N	347edacd-2965-408a-96b3-71e060324a6d	Mucha lluvia	\N	ACTIVO	2026-10-03 11:49:36.899758-04
e4f7c9ec-07bd-4791-9b3e-318731056790	\N	693d485f-53f5-4bcc-ac50-f19f9556cd89	Poca lluvia	\N	ACTIVO	2026-10-03 11:49:36.899758-04
83d7dc28-edb5-44c5-8c4b-5b4eb1a2f154	\N	74b2d657-ca56-4207-a23c-bc99eacbd9ab	Mucha lluvia	\N	ACTIVO	2026-10-03 11:49:36.899758-04
5429bc42-dff9-4221-90ec-a8ef353b34cf	\N	74beea07-02cf-4859-a384-e3d2e4e49fa2	Cocecha buena	\N	ACTIVO	2026-10-03 11:49:36.899758-04
78555c63-8098-4357-b1a6-68b5baf172f1	\N	74beea07-02cf-4859-a384-e3d2e4e49fa2	Lugar de siembra Alta	\N	ACTIVO	2026-10-03 11:49:36.899758-04
472d1013-46c2-427f-8c4d-d7d59b8cf3e3	\N	891bee72-1428-4200-b550-6b8e2d6a3c7a	Helada leve	\N	ACTIVO	2026-10-03 11:49:36.899758-04
b8bd4acd-f233-400c-99d9-02561f28a43d	\N	e7f93396-f3a2-4214-842b-9be9a97f7c82	Lluvia normal	\N	ACTIVO	2026-10-03 11:49:36.899758-04
dce11124-b5e1-4c18-b395-8cddca8599bf	\N	e7f93396-f3a2-4214-842b-9be9a97f7c82	Cocecha buena	\N	ACTIVO	2026-10-03 11:49:36.899758-04
60cab2e5-4e87-424d-b099-6b2c6be39c26	\N	e7f93396-f3a2-4214-842b-9be9a97f7c82	Epoca de siembra adelantada	\N	ACTIVO	2026-10-03 11:49:36.899758-04
edfd6c0d-3b23-43cf-a4c9-6bc5151dd731	\N	16c5cb72-173f-4f84-95c8-44cfaea0af13	Cocecha buena	\N	ACTIVO	2026-10-03 11:49:36.899758-04
ce48e9a8-57be-4909-bda9-b8640c28849c	\N	16c5cb72-173f-4f84-95c8-44cfaea0af13	Cocecha regular	\N	ACTIVO	2026-10-03 11:49:36.899758-04
0498fe28-caec-4c05-9932-8dae80afc643	\N	79694e5e-029f-43bf-a779-06287a73e598	Cocecha buena	\N	ACTIVO	2026-10-03 11:49:36.899758-04
a03e9940-3bc6-40b4-86e9-e2f4e409fc47	\N	30575ba2-3247-4c4d-9ca2-906363abf822	Cocecha buena	\N	ACTIVO	2026-10-03 11:49:36.899758-04
ac1b2e64-68ad-4ea0-aa4c-eff42cdc80c1	\N	8d44c763-daf5-4b29-b41b-f610af923ffa	Helada leve	\N	ACTIVO	2026-10-03 11:49:36.899758-04
8f95e5ca-def0-4084-b0d1-eabdc0176b24	\N	1f03d26f-b90d-4fcc-ab18-5f0993a26e2f	Poca lluvia	\N	ACTIVO	2026-10-03 11:49:36.899758-04
3d15df8f-5414-4f5b-bc08-d7409e68166d	\N	c638610c-a870-44ee-b822-b23c86a43cd2	Poca lluvia	\N	ACTIVO	2026-10-03 11:49:36.899758-04
e131ca6a-e36d-4af0-95c6-5e2f4956980c	\N	4e99d9c9-c3ee-464c-9b86-04b0924a46d8	Mucha lluvia	\N	ACTIVO	2026-10-03 11:49:36.899758-04
fbf17c3c-3497-43d4-ad9b-2842c41413fc	\N	e4bb3822-90be-453f-bec6-0ccb540e9f58	Poca lluvia	\N	ACTIVO	2026-10-03 11:49:36.899758-04
d30c366b-3e09-4fae-a9eb-79ac7c1934c7	\N	c638610c-a870-44ee-b822-b23c86a43cd2	Lluvia normal	\N	ACTIVO	2026-10-03 11:49:36.899758-04
949a1fac-c9ae-4b1e-87f1-45083eeeeccf	\N	ff96780b-054b-4c62-a6b2-3884bcb3f275	Epoca de siembra tardia	\N	ACTIVO	2026-10-03 11:49:36.899758-04
32e6f56d-dce5-4485-b57c-ce7572d38484	\N	52a3c6bd-d82f-425f-b59e-84930f363f74	Lluvia normal	\N	ACTIVO	2026-10-03 11:49:36.899758-04
0dcc349b-b7a0-4e63-8a5f-06832921d36d	\N	016af945-94c0-46b8-8db7-261951d612b6	Cocecha buena	\N	ACTIVO	2026-10-03 11:49:36.899758-04
5483ff5b-e55f-4cc5-ae42-66a12ea50739	\N	78b0f1cd-6016-4309-b228-1d2e0bd6d7f5	Cocecha regular	\N	ACTIVO	2026-10-03 11:49:36.899758-04
d107ef38-a58f-4dc3-9748-3a962e3198b7	\N	bd7f3cba-d040-4ed9-9920-c9b620f23ce6	Cocecha buena	\N	ACTIVO	2026-10-03 11:49:36.899758-04
66d21473-cdc3-4054-84c1-dea52ced1e78	\N	a4ccb38b-736f-4d82-b019-392d7bbb71de	Lluvia normal	\N	ACTIVO	2026-10-03 11:49:36.899758-04
36af09ee-e77c-4039-bf26-f4dde4d2f93f	\N	a4ccb38b-736f-4d82-b019-392d7bbb71de	Epoca de siembra intermedia	\N	ACTIVO	2026-10-03 11:49:36.899758-04
fc156960-0068-4f53-966f-76769e672533	\N	a4ccb38b-736f-4d82-b019-392d7bbb71de	Epoca de siembra tardia	\N	ACTIVO	2026-10-03 11:49:36.899758-04
edf98087-68ff-4721-9831-d6a81a891aad	\N	ee44a9c0-55ce-4cc7-af1d-f6755499b0c5	Epoca de siembra intermedia	\N	ACTIVO	2026-10-03 11:49:36.899758-04
385ede0c-3356-46b4-968a-f219d09e0458	\N	d4370216-6e34-41e5-96c9-cd18887a69a8	Epoca de siembra intermedia	\N	ACTIVO	2026-10-03 11:49:36.899758-04
b0241b8c-4847-46b2-b51f-887bc5cb3a5b	\N	2f5cc8d1-c6bc-429d-8a20-af1a08f687fb	Epoca de siembra adelantada	\N	ACTIVO	2026-10-03 11:49:36.899758-04
20d8c409-12cf-456f-a806-e9d8a1bd05c2	\N	6e177fa0-def4-4a21-85c0-4b9645821993	Epoca de siembra tardia	\N	ACTIVO	2026-10-03 11:49:36.899758-04
261de285-db42-4e5c-bc25-7563d4436701	\N	ca8734bc-0700-4ecb-93ff-d1a6221929dd	Epoca de siembra tardia	\N	ACTIVO	2026-10-03 11:49:36.899758-04
563cbc5d-6409-483e-ab76-ac9c5f3892ba	\N	5b31e28e-4a1e-4dc4-b2eb-8540ed534a50	Epoca de siembra intermedia	\N	ACTIVO	2026-10-03 11:49:36.899758-04
7010f6d7-d9b1-4d17-80db-af4899bc1eaf	\N	7c452278-c8e2-40ce-9d55-a0f77fd7b58b	Lluvia normal	\N	ACTIVO	2026-10-03 11:49:36.899758-04
46885269-c684-48ea-b416-9949710d6ddf	\N	a4ccb38b-736f-4d82-b019-392d7bbb71de	Lluvia normal	\N	ACTIVO	2026-10-03 11:49:36.899758-04
1e1d9590-71ab-4c7c-968a-cc19fc6d4e3f	\N	e550ac0a-247a-4c8f-9bc9-fbfcf8cfb1a4	Helada intensa	\N	ACTIVO	2026-10-03 11:49:36.899758-04
a32bd628-d3bb-4273-af0d-fb523959dca6	\N	acb2810e-0621-40f6-8558-b1397dc7b88e	Lluvia irregular	\N	ACTIVO	2026-10-03 11:49:36.899758-04
e822dc67-bd3b-4262-a7ab-4fd64f5fe8ad	\N	acb2810e-0621-40f6-8558-b1397dc7b88e	Granizo intenso	\N	ACTIVO	2026-10-03 11:49:36.899758-04
ed1ef7a3-9113-41e4-8463-d0065fe5adf2	\N	acb2810e-0621-40f6-8558-b1397dc7b88e	Epoca de siembra intermedia	\N	ACTIVO	2026-10-03 11:49:36.899758-04
fbb0009f-1ee2-4535-8d99-8df235dde7c3	\N	acb2810e-0621-40f6-8558-b1397dc7b88e	Cocecha regular	\N	ACTIVO	2026-10-03 11:49:36.899758-04
02c690bc-154b-4771-9c83-b3751ad08c14	\N	acb2810e-0621-40f6-8558-b1397dc7b88e	Helada leve	\N	ACTIVO	2026-10-03 11:49:36.899758-04
075f97bf-c3b2-495e-9567-b9d1179a88dd	\N	697345a3-f2e7-4816-8156-cbbde92d2fee	Poca lluvia	\N	ACTIVO	2026-10-03 11:49:36.899758-04
a838ebe1-279e-45a3-99ca-6ed7095a860a	\N	697345a3-f2e7-4816-8156-cbbde92d2fee	Cocecha buena	\N	ACTIVO	2026-10-03 11:49:36.899758-04
9bafdc45-c7fe-416b-9de9-18cd1d86cfa4	\N	e550ac0a-247a-4c8f-9bc9-fbfcf8cfb1a4	Helada intensa	\N	ACTIVO	2026-10-03 11:49:36.899758-04
1c29c783-ebc1-45e5-8685-5c2a04a36648	\N	9e4f9a5b-fced-460c-8780-292233d9840a	Poca lluvia	\N	ACTIVO	2026-10-03 11:49:36.899758-04
223741b1-bd42-4f04-a03f-9a846526d7c8	\N	ad788b2b-c169-45e1-a1c9-9ef024d9f7e4	Lluvia irregular	\N	ACTIVO	2026-10-03 11:49:36.899758-04
1fa7bc54-3ad3-43fd-95c8-a451bc712754	\N	ad788b2b-c169-45e1-a1c9-9ef024d9f7e4	Helada leve	\N	ACTIVO	2026-10-03 11:49:36.899758-04
2d7c708c-b10c-430c-8322-e49b3f0f787b	\N	ad788b2b-c169-45e1-a1c9-9ef024d9f7e4	Granizo intenso	\N	ACTIVO	2026-10-03 11:49:36.899758-04
8c8b177c-d934-4662-83b7-22aa2432a99e	\N	ad788b2b-c169-45e1-a1c9-9ef024d9f7e4	Epoca de siembra intermedia	\N	ACTIVO	2026-10-03 11:49:36.899758-04
d061243f-b338-464f-a872-c4e25bb2ed8b	\N	ad788b2b-c169-45e1-a1c9-9ef024d9f7e4	Cocecha regular	\N	ACTIVO	2026-10-03 11:49:36.899758-04
924cb7ad-cef1-4bb0-8b72-589ace3e4418	\N	25973aa4-468f-4972-b500-b150872a2c54	Lluvia normal	\N	ACTIVO	2026-10-03 11:49:36.899758-04
9fd4c634-bd82-4c22-80dc-f0db5807e7a6	\N	25973aa4-468f-4972-b500-b150872a2c54	Helada leve	\N	ACTIVO	2026-10-03 11:49:36.899758-04
34a5ed58-07a1-46ed-b5e9-16a2d61fa719	\N	25973aa4-468f-4972-b500-b150872a2c54	Lugar de siembra Baja	\N	ACTIVO	2026-10-03 11:49:36.899758-04
8b012bfe-d673-4fb9-97b4-66056ee51d95	\N	25973aa4-468f-4972-b500-b150872a2c54	Cocecha regular	\N	ACTIVO	2026-10-03 11:49:36.899758-04
2bc0672f-d824-40be-b3a6-d16d3be8a5d0	\N	25973aa4-468f-4972-b500-b150872a2c54	Cocecha buena	\N	ACTIVO	2026-10-03 11:49:36.899758-04
cf87a8af-867e-4448-b1a2-b0ad912763c9	\N	e6ac9161-8372-40d9-b09e-3206cc7b6971	Epoca de siembra tardia	\N	ACTIVO	2026-10-03 11:49:36.899758-04
51ee4745-dbe2-419f-9dd6-440f990c17f4	\N	a268c3c7-903f-4264-b749-e236c4bf4eff	Lluvia normal	\N	ACTIVO	2026-10-03 11:49:36.899758-04
fc453e35-f478-4052-8d72-0fe65f2ec0f5	\N	a268c3c7-903f-4264-b749-e236c4bf4eff	Cocecha buena	\N	ACTIVO	2026-10-03 11:49:36.899758-04
5df86683-420b-4d54-b3fa-9cdea78c0805	\N	abaa4085-b0ca-4175-80af-0b4feefb6dbc	Mucha lluvia	\N	ACTIVO	2026-10-03 11:49:36.899758-04
caea598f-1921-4794-900e-92c4f65772db	\N	abaa4085-b0ca-4175-80af-0b4feefb6dbc	Cocecha mala	\N	ACTIVO	2026-10-03 11:49:36.899758-04
c220b5ff-7a15-4572-a39d-d86ad097906a	\N	ef29d631-6f7c-45fe-91af-f7815d2b2ba7	Lluvia Normal	\N	ACTIVO	2026-10-03 11:49:36.899758-04
a51eb97c-5413-4277-9ca1-c54cbac1249b	\N	e65e20d5-f101-41c7-b252-e2b1247cacd5	Lluvia Poco	\N	ACTIVO	2026-10-03 11:49:36.899758-04
78a96ae8-87e6-4a04-bfcb-26d31c3fdad2	\N	56145dde-f6d4-4d8d-a72b-768f9c862a57	Epoca de siembra Intermedia	\N	ACTIVO	2026-10-03 11:49:36.899758-04
c05abc8a-2919-42a8-a01b-6aa482657c25	\N	e50698df-aa67-4ff6-b0ab-58ebe574591f	Helada Intensa	\N	ACTIVO	2026-10-03 11:49:36.899758-04
a806199a-3730-43bb-bff4-8397533f4db8	\N	9f660e4c-496a-46de-9628-2f87f4b8b898	Helada Sin helada	\N	ACTIVO	2026-10-03 11:49:36.899758-04
ba855bd2-1702-46be-b3bb-f77f9faa560c	\N	9f660e4c-496a-46de-9628-2f87f4b8b898	Lluvia Normal	\N	ACTIVO	2026-10-03 11:49:36.899758-04
b136ecd1-ad72-43cd-85c1-be0776dbaca9	\N	e50698df-aa67-4ff6-b0ab-58ebe574591f	Lluvia Poco	\N	ACTIVO	2026-10-03 11:49:36.899758-04
dd9c639d-accf-4b36-901f-e3054fc16b68	\N	d579b2fa-08d8-4c55-a218-f729a77c6757	Lluvia Normal	\N	ACTIVO	2026-10-03 11:49:36.899758-04
19e713d6-bbc1-4d7e-a9e8-306ae5ce3201	\N	f446345c-2c2f-46ea-9eb7-862e578eea4f	Lluvia Mucho	\N	ACTIVO	2026-10-03 11:49:36.899758-04
7dd3254f-5702-48f2-8ca2-a15634c6bd9e	\N	22344ebc-7fa2-44f5-a447-45fe7e117bed	 Granizo Leve	\N	ACTIVO	2026-10-03 11:49:36.899758-04
2075e1ff-4336-47fa-8117-8af0a758ce8e	\N	62df6c44-813c-4836-91d2-e292854237dc	Lluvia Normal	\N	ACTIVO	2026-10-03 11:49:36.899758-04
a58784c3-afa8-4bec-a072-06f00ea007b0	\N	4a659837-0e6d-4bb8-b91d-33bf94f73b15	Helada Intensa	\N	ACTIVO	2026-10-03 11:49:36.899758-04
23fb96f7-7729-498f-a78c-3b0bc1a0115a	\N	fc9bdcb6-69a9-48b3-a24c-228731c42e12	Lluvia Normal	\N	ACTIVO	2026-10-03 11:49:36.899758-04
0936acb8-baec-41ea-824b-1c1b63652cea	\N	9dbabcc1-fcd0-4af4-8b01-d592ca40398a	Cosecha Mala	\N	ACTIVO	2026-10-03 11:49:36.899758-04
e969e159-10ed-4a13-97d1-e6f861216ccf	\N	dd67aab0-7a74-4299-aef4-03337b5ee4e4	 Cosecha Buena	\N	ACTIVO	2026-10-03 11:49:36.899758-04
31e76e83-0a10-4a0b-a46d-7fdcb41ddc06	\N	ff9d1d6e-6ef7-41ed-911e-83d38a8b49b3	Cosecha Mala	\N	ACTIVO	2026-10-03 11:49:36.899758-04
4aeed041-2283-4919-a047-dbf1f1f1a26c	\N	10ad1de6-0db3-41e1-9948-cf36f3add777	 Cosecha Buena	\N	ACTIVO	2026-10-03 11:49:36.899758-04
e42aa943-8de1-4923-bfeb-7ef55e3474a2	\N	f8331191-ed3e-4b04-aded-e80fe7e504d4	Cocecha buena	\N	ACTIVO	2026-10-03 11:49:36.899758-04
2f8565d1-b431-460d-ba39-bd32c2faaf1d	\N	a4f8cb30-4c06-4e59-94db-c5afa9603a30	Cocecha mala	\N	ACTIVO	2026-10-03 11:49:36.899758-04
24d9dacf-c7c3-4110-81f6-e1f8336cfa6b	\N	251b3da3-8eff-483c-a82c-4b111ca4e39a	Poca lluvia	\N	ACTIVO	2026-10-03 11:49:36.899758-04
45be6b47-0c49-4436-a8eb-9e151809c89c	\N	b0e3c5c9-bae7-4d91-9ae9-ae137d9cb8c3	Epoca de siembra adelantada	\N	ACTIVO	2026-10-03 11:49:36.899758-04
4f014507-1399-41f3-b398-d3f701455e5c	\N	1fd09ef2-306d-4b78-b46c-e5c8863429f7	Epoca de siembra intermedia	\N	ACTIVO	2026-10-03 11:49:36.899758-04
986ab7f7-e7e6-414c-83c7-9a9c2e08613e	\N	1fd09ef2-306d-4b78-b46c-e5c8863429f7	Cocecha regular	\N	ACTIVO	2026-10-03 11:49:36.899758-04
3fb1d9d9-487f-4e42-ad55-9b87a1969d3a	\N	1fd09ef2-306d-4b78-b46c-e5c8863429f7	Helada leve	\N	ACTIVO	2026-10-03 11:49:36.899758-04
464e348d-6d18-40cc-bf44-f775e6bbf5d1	\N	26d7e084-eb7d-4842-979c-6f774a44e978	Lugar de siembra alta	\N	ACTIVO	2026-10-03 11:49:36.899758-04
5d2850b9-d496-4e6e-8423-0e4666dae51f	\N	26d7e084-eb7d-4842-979c-6f774a44e978	Lluvia adelantada	\N	ACTIVO	2026-10-03 11:49:36.899758-04
19e70c95-690b-4762-909f-7fc0d6c391d8	\N	26d7e084-eb7d-4842-979c-6f774a44e978	Helada leve	\N	ACTIVO	2026-10-03 11:49:36.899758-04
1da5e268-71f7-461b-9e6b-69c31694c119	\N	26d7e084-eb7d-4842-979c-6f774a44e978	Granizo intenso	\N	ACTIVO	2026-10-03 11:49:36.899758-04
bf93af15-7718-4e42-8656-c543f7a525ff	\N	37e5ad19-e45c-4ec4-9744-7b172674fd70	Cocecha buena	\N	ACTIVO	2026-10-03 11:49:36.899758-04
6f2d1b39-b2b4-4f38-ab5b-508e883f60d2	\N	37e5ad19-e45c-4ec4-9744-7b172674fd70	Lluvia normal	\N	ACTIVO	2026-10-03 11:49:36.899758-04
51defa86-1484-478f-806b-856700d3b2f6	\N	37e5ad19-e45c-4ec4-9744-7b172674fd70	Sin helada	\N	ACTIVO	2026-10-03 11:49:36.899758-04
d38b789a-405c-4414-89ac-2e92b1a6e4d4	\N	e80b00c8-1b1a-4acb-8dea-7cda7b1c0782	Lluvia atrasada	\N	ACTIVO	2026-10-03 11:49:36.899758-04
683c46b7-c84c-4977-beac-b8468a6062d3	\N	e80b00c8-1b1a-4acb-8dea-7cda7b1c0782	Epoca de siembra tardia	\N	ACTIVO	2026-10-03 11:49:36.899758-04
391dbcd7-9c7b-4857-8c04-2ffecc1b12ff	\N	e80b00c8-1b1a-4acb-8dea-7cda7b1c0782	Cocecha regular	\N	ACTIVO	2026-10-03 11:49:36.899758-04
1137106e-4fe7-479c-b149-d144d9cd20a6	\N	e80b00c8-1b1a-4acb-8dea-7cda7b1c0782	Helada leve	\N	ACTIVO	2026-10-03 11:49:36.899758-04
0c66fc2b-d992-4110-b2d0-4d370b244a51	\N	50cf28e9-ad6e-4b50-bc90-a99e450db2aa	Poca lluvia	\N	ACTIVO	2026-10-03 11:49:36.899758-04
586138d9-da25-4807-85ac-5120c9e60975	\N	b60bc466-759c-45fc-a201-a9fd2756f006	Epoca de siembra tardia	\N	ACTIVO	2026-10-03 11:49:36.899758-04
9b8a0b83-f6c5-4608-b8e2-7009a3e38f01	\N	0c3cd763-9dfb-4b3d-83d1-a80463d5a664	Epoca de siembra intermedia	\N	ACTIVO	2026-10-03 11:49:36.899758-04
51ea10ab-ac48-4ece-bead-9089baecc5f8	\N	25973aa4-468f-4972-b500-b150872a2c54	Epoca de siembra intermedia	\N	ACTIVO	2026-10-03 11:49:36.899758-04
3f8fb1c5-205a-4f39-80ef-a46ae54c72e5	\N	9dc9ed68-5883-4785-9443-c0cce122a410	Lluvia atrasada	\N	ACTIVO	2026-10-03 11:49:36.899758-04
8144d57a-1ddc-40b8-af1d-13368be0fc80	\N	9dc9ed68-5883-4785-9443-c0cce122a410	Cocecha buena	\N	ACTIVO	2026-10-03 11:49:36.899758-04
70dec543-866d-4c82-95a8-4058f4718c81	\N	9dc9ed68-5883-4785-9443-c0cce122a410	Sin helada	\N	ACTIVO	2026-10-03 11:49:36.899758-04
bc4f728a-f5b3-4aa0-9a24-7f8819639067	a97a54ca-a4d2-4c73-81b5-18184c88a592	ea9c032f-c37c-489b-a7f8-5fc53d25b8d4	ZZTEST significado 355817 editado	ZZTEST2	ELIMINADO	2026-10-07 02:50:19.720677-04
478289a7-26b0-4dc6-9cde-2d4a4255e56d	a97a54ca-a4d2-4c73-81b5-18184c88a592	ea9c032f-c37c-489b-a7f8-5fc53d25b8d4	ZZTEST significado 355817 editado P355817	ZZTEST P355817	ELIMINADO	2026-10-07 02:50:19.848458-04
1196ae7b-2e90-4380-adbd-7b8b0a73d7c0	a97a54ca-a4d2-4c73-81b5-18184c88a592	ea9c032f-c37c-489b-a7f8-5fc53d25b8d4	ZZTEST significado 354521 editado	ZZTEST2	ELIMINADO	2026-10-07 02:28:43.410847-04
09048bd8-f316-4bc0-8c34-9a026a69064d	a97a54ca-a4d2-4c73-81b5-18184c88a592	ea9c032f-c37c-489b-a7f8-5fc53d25b8d4	ZZTEST significado 354521 editado P354521	ZZTEST P354521	ELIMINADO	2026-10-07 02:28:43.516538-04
c85b347d-976b-4971-be9d-3d7e23648b4a	a97a54ca-a4d2-4c73-81b5-18184c88a592	ea9c032f-c37c-489b-a7f8-5fc53d25b8d4	ZZTEST significado 392297 editado	ZZTEST2	ELIMINADO	2026-10-07 12:58:19.741318-04
ae723f42-6bb8-4e6f-86eb-88f372339bba	a97a54ca-a4d2-4c73-81b5-18184c88a592	ea9c032f-c37c-489b-a7f8-5fc53d25b8d4	ZZTEST significado 392297 editado P392297	ZZTEST P392297	ELIMINADO	2026-10-07 12:58:19.919416-04
\.


--
-- Data for Name: zona_geografica; Type: TABLE DATA; Schema: sinb; Owner: sinagersat
--

COPY sinb.zona_geografica (id, codigo, nombre, descripcion, estado) FROM stdin;
c12242e4-a84b-47ec-b629-efe409241d98	ZG-1	Zona Andina	Se ubica entre los 3.000 a 4.000 msnm, entre las cordilleras Occidental y Oriental o Real, donde se presentan algunas de las cumbres más elevadas de América. El clima en toda la región es fría llegando a templado(0 ºC a 18ºC). Departamentos comprendidos en esta región La Paz, Oruro y Potosí.	ACTIVO
b01f6adf-3594-4a30-a123-2da38f43a55a	ZG-2	Zona Subandina 	Región intermedia entre el altiplano y los llanos orientales, abarca el 13% del territorio. Comprende los valles y los yungas que se ubican entre los 1.500 a 2.500 msnm. Se caracteriza por su actividad agrícola y su clima que va de templado a cálido (15 a 25ºC). Departamentos: Comprenden a esa región Cochabamba, Chuquisaca (Sucre) y Tarija.	ACTIVO
bf5b9f4a-51a7-4b45-bcaa-e7d1784100c9	ZG-3	Zona Orienta	Abarca el 59% del territorio, se ubica al norte de la cordillera Oriental o Real y comprende las llanuras y las extensas selvas, ricas en flora y fauna. Se ubica entre los 200 a 400 msnm. Registra una temperatura media anual de 22 a 25ºC. Departamentos: Comprenden a esa región Santa Cruz, Beni y Pando.	ACTIVO
e1df180b-0e36-4de8-964a-d90144efc8ad	ZZT-354521	ZZTEST zona 354521 editada	ZZTEST editado	ELIMINADO
4fef3d0e-145a-4cea-af80-c7410c9ffc6f	Z354521	ZZTEST zona 354521 P354521	ZZTEST P354521	ELIMINADO
ab0b21f1-a28d-474a-acd0-aa262d4603e5	ZZT-355817	ZZTEST zona 355817 editada	ZZTEST editado	ELIMINADO
fc185c23-197e-4512-9a2e-9204c22dd85e	Z355817	ZZTEST zona 355817 P355817	ZZTEST P355817	ELIMINADO
fbb9d6fe-e1e4-415a-ad1e-f14f09767bca	ZZT-392297	ZZTEST zona 392297 editada	ZZTEST editado	ELIMINADO
ee983bed-6ce2-40ec-80c3-692fa432e507	Z392297	ZZTEST zona 392297 P392297	ZZTEST P392297	ELIMINADO
\.


--
-- PostgreSQL database dump complete
--

\unrestrict 3EU2ytHWYYvjLuZEzCujkWVKPWN8k073Vkoeh8NzC43YAstHSiFXa9Vq81HmRbA

