# Infraestructura, software, frameworks y licencias — Web SINAGER-SAT (API / BaseData)

**Documento:** inventario técnico y legal de la capa web-API  
**Generado:** 2026-12-07  
**Alcance verificado:** repo `SINAGER-SAT` / carpeta `BaseData` (backend FastAPI + servicios + deploy). No hay frontend web en este repo (la “web” expuesta aquí es la API REST v1/v2 y Swagger `/docs`).  
**Método:** `package`/versiones reales (`pip show`, `python3 --version`, `psql --version`), `requirements.txt`, `.env` (solo nombres/valores no sensibles), `api/main.py`, `deploy/` (systemd/scripts), README y configuración en ejecución.

> **“Vigencia”:** en software libre la licencia no vence (es perpetua), condicionada al cumplimiento de sus términos. En servicios externos/credenciales la vigencia depende del plan, contrato o política del proveedor.

---

## 1. Resumen del stack

| Componente | Software / framework | Versión (observada) | Licencia | Vigencia | Estado |
|---|---|---:|---|---|---|
| Sistema operativo | Ubuntu Server | 24.04.4 LTS (noble) | Licencias Ubuntu/Canonical | Soporte LTS (según Canonical) | Producción |
| Lenguaje runtime | Python | 3.12.3 | PSF License | Perpetua (ciclo de soporte por versión) | Producción |
| Framework API | FastAPI | 0.141.0 | MIT | Perpetua | Producción |
| Servidor ASGI | Uvicorn (standard) | 0.52.0 | BSD-3-Clause | Perpetua | Producción |
| ORM / SQL | SQLAlchemy | 2.0.51 | MIT | Perpetua | Producción |
| Driver BD | psycopg2-binary | 2.9.12 | LGPL-3.0 (con excepciones) | Perpetua | Producción |
| Validación | Pydantic | 2.13.4 | MIT | Perpetua | Producción |
| Base de datos | PostgreSQL (+ PostGIS, pgvector) | 16.15 (Ubuntu 16.15-0ubuntu0.24.04.1) | PostgreSQL License / PostGIS GPLv2+ / pgvector PostgreSQL | Perpetua (soporte por distro/upstream) | Producción |
| Embeddings (RAG) | fastembed (ONNX) | 0.9.1 | Apache-2.0 | Perpetua | Producción |
| PDF | PyMuPDF | 2.1 | AGPL-3.0 o comercial (dual) | Perpetua (sujeta a elección de licencia) | Producción |
| STT (voz) | openai-whisper | 20250625 | MIT | Perpetua | Producción |
| Cliente LLM | openai (SDK) | >=1.0 (req.) | Apache-2.0 | Perpetua | Producción |
| Control de versiones | Git / GitHub | remoto configurado | GPL-2.0 (git) | Perpetua | Uso interno |

---

## 2. Dependencias de producción (Python, `requirements.txt` / instaladas)

| Paquete | Requisito | Instalado (observado) | Licencia (upstream) | Uso |
|---|---|---:|---|---|
| fastapi | >=0.115 | 0.141.0 | MIT | Framework API REST |
| uvicorn[standard] | >=0.30 | 0.52.0 | BSD-3-Clause | Servidor ASGI |
| sqlalchemy | >=2.0 | 2.0.51 | MIT | ORM/consultas BD |
| psycopg2-binary | >=2.9 | 2.9.12 | LGPL-3.0 | Conexión PostgreSQL |
| pydantic | >=2.0 | 2.13.4 | MIT | Esquemas/validación |
| pydantic-settings | >=2.0 | (req.) | MIT | Configuración |
| python-jose[cryptography] | >=3.3 | (req.) | MIT | JWT |
| bcrypt | ==4.2.1 | (fijado) | Apache-2.0 | Hash de contraseñas |
| python-multipart | >=0.0.9 | (req.) | Apache-2.0 | Upload/form-data |
| httpx | >=0.27 | (req.) | BSD-3-Clause | Cliente HTTP |
| openpyxl | >=3.1 | (req.) | MIT | Excel (import/export) |
| pyarrow | >=15 | (req.) | Apache-2.0 | Lectura parquet Censo 2024 |
| PyMuPDF | >=1.24 | 2.1 | AGPL-3.0 / comercial (dual) | Extracción texto PDF (MotorIA) |
| fastembed | >=0.4.0 | 0.9.1 | Apache-2.0 | Embeddings locales |
| openai | >=1.0 | (req.) | Apache-2.0 | Cliente LLM compatible OpenAI |
| openai-whisper | >=20231117 | 20250625 | MIT | Transcripción voz |
| sentence-transformers | >=3.0 | (req.) | Apache-2.0 | Modelado embeddings (soporte) |

## 3. Herramientas / infraestructura de ejecución

| Herramienta | Detalle observado | Licencia | Vigencia | Uso |
|---|---|---|---|---|
| systemd: `sinagersat-api.service` | uvicorn `api.main:app --host 0.0.0.0 --port 8000 --workers 3` (user `prosuco`) | GPL/LGPL (systemd) | N/A | Servicio API |
| systemd: `motoria-embeddings.service` | uvicorn `services.motoria_embeddings.main:app --host 127.0.0.1 --port 8001 --workers 1` | GPL/LGPL (systemd) | N/A | Servicio embeddings |
| systemd: `sinagersat-verificar-llm.timer/.service` | verificación periódica proveedores LLM | GPL/LGPL (systemd) | N/A | Tarea programada |
| ffmpeg (sistema) | instalado en OS | LGPL/GPL (según build distro) | N/A | Decodificación audio para Whisper |
| Scripts deploy | `deploy/desplegar_todo.sh`, `start_api.sh`, `stop.sh` | Propio (repo) | N/A | Despliegue/operación |

---

## 4. Servicios y recursos externos en tiempo de ejecución

| Servicio / recurso | Endpoint / referencia | Tipo | Licencia / términos | Vigencia | Obligaciones / notas |
|---|---|---|---|---|---|
| API SINAGER-SAT v1 | `/api/v1/*` | Backend propio | Propio (AGRIdigital-Climbat / VIDECI) | Interna | Legacy |
| API SINAGER-SAT v2 | `/api/v2/*` (Swagger `/docs/v2`) | Backend propio | Propio | Interna | Base operativa actual |
| Motor IA (RAG) | `/api/v2/motor-ia/*` (chat SSE, búsqueda, documentos) | Backend propio | Propio | Interna | Chat sin auth; subida docs con auth (según endpoint) |
| Proveedor LLM externo | `LLM_API_BASE` (ej. `https://api.groq.com/openai/v1`, configurable) | API externa IA | Términos/contrato del proveedor | **Depende de API key/plan/cuotas (puede vencer/agotar)** | Claves en `.env`; verificación periódica |
| AGETIC – Firma Digital | `https://validar.firmadigital.bo/backend` (`AGETIC_BASE_URL`) | Servicio externo gobierno | Términos AGETIC/Estado | Según disponibilidad/política del servicio | Validación de firmas PDF |
| EarthSearch STAC (Sentinel-2) | declarado en README (módulo NDVI) | API externa | Política EarthSearch/AWS Open Data | Según política del proveedor | Sin API key (según README) |
| Open-Meteo | declarado en README (SINB pronósticos) | API externa | Términos Open-Meteo | Según plan/política | Verificar límites de uso |
| Datos Censo 2024 (INE) | fichas/parquet INE importados (`shared`/censo) | Datos | Fuente INE Bolivia (dato público) | Según publicación INE | Citar fuente/año |

---

## 5. Base de datos y módulos expuestos (web/API)

| Esquema / módulo | Contenido | Estado |
|---|---|---|
| `shared` | Geografía INE 2024, Censo 2024, catálogos | Producción |
| `usuarios` | Cuentas, roles, sesiones, RBAC, auditoría | Producción |
| `edan` | EDAN cabecera/localidades/aprobaciones | Producción |
| `rida` | Empadronamiento, necesidades, solicitudes, ayuda | Producción |
| `sinb` | Indicadores bioculturales, predicciones, NDVI | Producción |
| `repositorio` | Documentos PDF | Producción |
| `motor_ia` | RAG documentos/chunks/embeddings | Producción |
| `rea` | Reportes de eventos adversos | Producción (según repo) |
| `ond`, `publico`, `almacenes`, `umee` | Módulos API correspondientes | Producción / según despliegue |

---

## 6. Riesgos y puntos a resolver

| # | Hallazgo | Impacto | Acción recomendada |
|---|---|---|---|
| 1 | No existe archivo `LICENSE` en el repo | Licencia del proyecto no declarada | Definir y agregar `LICENSE` + aviso de terceros |
| 2 | **PyMuPDF 2.1** es dual **AGPL-3.0 / comercial** | Obligaciones AGPL si se distribuye/modifica sin licencia comercial | Confirmar licencia comercial o cumplir AGPL |
| 3 | `psycopg2-binary` (LGPL-3.0) | Obligación de aviso/licencia al distribuir | Incluir en avisos de terceros |
| 4 | Claves/plan de **LLM externo** (Groq/OpenAI-compatible) | Servicio depende de vigencia/cuota | Monitorear cuotas/renovar contrato; rotar claves |
| 5 | Certificado TLS / dominio de producción | Vigencia no verificada desde este repo | Verificar cert y renovación (si aplica Apache/dominio) |
| 6 | `JWT_SECRET` / credenciales en `.env` | Riesgo de seguridad si se exponen | Mantener fuera de git; rotar en producción |
| 7 | Frontend web no está en este repo | Inventario de “toda la web” queda incompleto sin el repo front | Complementar con el MD del repo `PaginaSINAGER-SAT` |

---

## 7. Estado del repositorio

| Campo | Valor |
|---|---|
| Repositorio | `SINAGER-SAT` (`/home/prosuco/SINAGERSAT/BaseData`) |
| Remoto | `https://github.com/AGRIdigital-Climbat/SINAGER-SAT.git` |
| Rama actual | `actualizaciones` |
| API (local observada) | `http://127.0.0.1:8000` (v2 activa, health OK) |
| BD | PostgreSQL 16.15, `db_sinagersat`, puerto 5432 |
| Generado | 2026-12-07 (a partir de inspección real del repo/entorno) |
