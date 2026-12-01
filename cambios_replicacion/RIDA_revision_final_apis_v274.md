# RIDA — Revisión final de APIs (puro v2, working tree)

## 1. Objetivo
Cerrar inconsistencias de la revisión final de APIs RIDA: estados terminales, pendientes por rol, rechazo y bitácora de documentos. Solo endpoints v2.

## 2. Archivos modificados
- `api/motor_aprobacion/service.py`
- `api/rida/solicitudes/service.py`
- `api/rida/solicitudes/router.py`
- `api/rida/procesos/service.py`
- `docs/MOTOR_APROBACION_RIDA.md`
- `doc_rida.md`
- `cambios_replicacion/INSTRUCCIONES.md`

## 3. Cambios
- `estado_global_proceso` devuelve `RECHAZADA` o `CERRADA` para etapas terminales.
- `_enriquecer_aprobaciones` devuelve el estado terminal.
- `mis-pendientes` excluye `RECHAZADA` y `CERRADA`.
- Filtro `estado=RECHAZADA` funciona en procesos.
- `POST /api/v2/rida/solicitudes/{id}/rechazar` delega al motor correspondiente.
- Bitácora de documentos permite `id_usuario` nulo.

## 4. Cuándo usar
- Badge/filtro de bandeja: usar `estado_global`.
- Trabajo accionable: usar `mis-pendientes`.
- Rechazo operativo: usar motor `/api/v2/rida/{motor}/expedientes/{id}/rechazar`.
- Compatibilidad: `POST /api/v2/rida/solicitudes/{id}/rechazar` delega al motor.
- Auditoría: usar `/api/v2/rida/procesos/{id}/seguimiento`.

## 5. Verificación
- `py_compile` OK.
- `import api.main` OK.
- TestClient: `/api/v2/rida/solicitudes/25`, `/api/v2/rida/procesos/25`, `mis-pendientes`, filtro `RECHAZADA` OK.
- API reiniciada.
