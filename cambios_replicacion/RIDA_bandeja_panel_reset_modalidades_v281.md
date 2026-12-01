# RIDA — Reset de modalidades + nueva bandeja operativa v2.81

## 1. Contexto

- Esquemas afectados: `rida`, `repositorio`, `usuarios` (solo usuarios temporales de prueba eliminados al final).
- Módulos afectados: `api/rida/procesos`, `api/rida/solicitudes`, `api/motor_aprobacion`, `api/almacenes`.
- Rama: `migraciones`.
- Fecha: 2026-11-28.
- Pedido: limpiar solo las modalidades AH/UMEE/Rehab, conservando eventos y
  empadronamiento, y revisar la bandeja con un enfoque operativo compatible por
  modalidad y rol.

## 2. Objetivo y decisiones

1. **No borrar EDAN, eventos, formularios, familias, integrantes, ubicaciones ni
   necesidades.** Eso ya es correcto para el flujo del usuario.
2. **Borrar solo la capa operativa de modalidades**:
   - solicitudes `AYUDA_HUMANITARIA` (1),
   - `RESPUESTA_RAPIDA_UMEE` (2),
   - `REHABILITACION_INSUMOS` (3).
3. Borrar dependencias de esas solicitudes: workflow, bitácora, documentos
   vinculados a solicitudes/entregas/actas/evidencias, entregas, beneficiarios,
   actas, maquinaria, almacén transaccional de prueba.
4. **Conservar catálogos**, almacenes, roles, usuarios de producción y documentos
   generales del evento no vinculados a modalidades.
5. **Bandeja nueva**: no es campana. Es un panel operativo.
   - `mis-pendientes` ahora incluye solo `ACCIONABLE`, `BLOQUEADO` u `OBSERVADO`.
   - `POR_INICIAR` queda en pestaña/vista aparte.
   - `SEGUIMIENTO` no cuenta como trabajo del usuario.
   - `CERRADO`/`RECHAZADO` son historial.
6. **Compatibilidad roles/modo motor**: se probó con usuarios temporales para
   roles 3, 9, 14, 15, 19, 6. Luego se eliminaron.
7. **OND sigue público** como estaba: no se agrega auth.

## 3. Archivos

### Nuevos

| Archivo | Contenido |
|---|---|
| `scripts/reset_rida_modalidades.sql` | Script idempotente para limpiar solo capa operativa de las 3 modalidades. |
| `cambios_replicacion/RIDA_bandeja_panel_reset_modalidades_v281.md` | Este handoff. |

### Modificados

| Archivo | Cambio |
|---|---|
| `api/rida/procesos/service.py` | Fix 500 con resultado vacío; `_scope_usuario`; clasificación `categoria/accion/faltante`; filtros por `vista`; nuevo `panel_procesos`; `obtener_proceso` con scope helper. |
| `api/rida/procesos/router.py` | Query `vista`; `mis-pendientes` operativo; endpoint `GET /rida/procesos/panel`; scope centralizado. |
| `api/rida/procesos/schemas.py` | Campos nuevos `categoria`, `accion`, `faltante` en banderas/seguimiento. |
| `api/rida/solicitudes/service.py` | Scope ampliado: roles 6/7/14 con geográfía; 6/7 por municipio si lo tienen. |
| `api/motor_aprobacion/service.py` | Nuevo `gate_estado()` no-excepción; `_validar_gate` lo usa. |
| `docs/MOTOR_APROBACION_RIDA.md` | Secciones 7.1 y 14: nueva bandeja, panel, vistas, categorías, roles, compatibilidad por modalidad y reset aplicado. |
| `cambios_replicacion/INSTRUCCIONES.md` | Índice del paquete. |

## 4. Reset ejecutado

Backup previo:

```bash
bash despliegue/scripts/generar_dump.sh
```

Script:

```bash
psql "$DATABASE_URL" -v ON_ERROR_STOP=1 -f scripts/reset_rida_modalidades.sql
```

El script:

1. Captura solicitudes con `id_modalidad IN (1,2,3)`.
2. Captura entregas, beneficiarios, actas y documentos vinculados.
3. Elimina `repositorio.documentos` solo de documentos vinculados a solicitudes,
   entregas, actas, evidencias o apoyos de esas modalidades.
4. Trunca/reseteadora:
   `entrega_evidencia`, `entrega_beneficiario`,
   `almacen_entrega_beneficiario_detalle`, `acta_entrega`,
   `entrega_maquinaria`, `entrega_detalle`, `entrega`,
   `almacen_solicitud*`, `ejecucion_calculo*`, `solicitud_evaluacion`,
   `solicitud_articulo`, `solicitud_documento`, `comando_incidente`,
   `requerimiento_umee`, `workflow_aprobacion`, `bitacora`, `apoyo_externo`,
   `almacen_movimiento`, `almacen_stock`, `almacen_entrada*`,
   `almacen_entrega_evidencia_offline`.
5. Elimina solicitudes 1/2/3.
6. Restablece secuencia `rida.solicitud_id_solicitud_seq` si no quedan solicitudes.

Resultado final en dev:

```text
eventos = 2
formularios = 4
familias = 8
integrantes = 27
necesidades = 21
solicitudes = 0
workflow_aprobacion = 0
bitacora = 0
entregas = 0
almacen_movimiento = 0
almacen_stock = 0
TMP_BANDEJA_R* = 0
```

## 5. API nueva

### Panel

```http
GET /api/v2/rida/procesos/panel
```

Response:

```json
{
  "usuario_rol": 1,
  "alcance": {"tipo": "nacional"},
  "totales": {
    "ACCIONABLE": 0,
    "BLOQUEADO": 0,
    "OBSERVADO": 0,
    "POR_INICIAR": 0,
    "SEGUIMIENTO": 0,
    "CERRADO": 0,
    "RECHAZADO": 0
  },
  "mis_pendientes": 0,
  "eventos": [
    {
      "id_evento_rida": 16,
      "codigo": "070101/2026/002-R",
      "estado_evento": "HABILITADO",
      "municipio": "Santa Cruz de la Sierra",
      "solicitudes": 0,
      "pendientes": 0,
      "bloqueados": 0,
      "por_iniciar": 0
    }
  ],
  "acciones_recomendadas": []
}
```

### Listado por vista

```http
GET /api/v2/rida/procesos?vista=todas
GET /api/v2/rida/procesos?vista=pendientes
GET /api/v2/rida/procesos?vista=bloqueados
GET /api/v2/rida/procesos?vista=por_iniciar
GET /api/v2/rida/procesos?vista=seguimiento
GET /api/v2/rida/procesos?vista=historial
```

### Mis pendientes estrictos

```http
GET /api/v2/rida/procesos/mis-pendientes
```

Categorías incluidas:

```text
ACCIONABLE, BLOQUEADO, OBSERVADO
```

## 6. Compatibilidad de roles y motor probada

### Antes de limpiar, con una solicitud por modalidad

| Rol | Resultado observado |
|---|---|
| 1 admin | 3 expedientes, todos `BLOQUEADO` por checklist |
| 3 VIDECI Regional | 1 AH `BLOQUEADO` |
| 9 VIDECI Departamental | 3 `BLOQUEADO`: AH, UMEE, Rehab |
| 14 Almacén | 0 |
| 15 Viceministro | 0 antes de nivel viceministro |
| 19 DGPR | 0 antes de nivel dgpr |
| 6 UGR Municipio | 0 antes de nivel entrega |

Después de aprobar en Rehab `validacion` y `viceministro`:

```text
rol 19 mis-pendientes = 1
nivel = dgpr
categoria = ACCIONABLE
```

## 7. Verificación tras reset

```bash
curl -H "Authorization: Bearer $TOKEN" \
  http://localhost:8000/api/v2/rida/procesos/panel
```

Resultado observado:

```text
totales todos 0
mis_pendientes 0
eventos 2
```

También `200` sin crash:

```text
/rida/procesos?vista=pendientes
/rida/procesos?vista=por_iniciar
/rida/procesos?vista=historial
/rida/procesos/mis-pendientes
```

Fix importante:

- Antes, `/rida/procesos` con resultado vacío podía devolver 500 por
  `_documentos_por_solicitud` que devolvía dos diccionarios en lugar de tres.

## 8. Notas / pendientes

- OND no se protege. Sigue público por decisión.
- Las 2 cuentas legacy desactivadas `TEST_R3`, `TEST_R9`, `TEST_R14`, etc. siguen
  desactivadas. Las cuentas `TMP_BANDEJA_R*` creadas para prueba de compatibilidad
  se eliminaron junto con sesiones.
- La paginación de bandeja sigue siendo en memoria para filtros derivados
  `motor`/`estado`/`vista`. Para volumen alto se recomienda SQL con CTEs.
- Rollback: usar dump previo `db_sinagersat_20261128_223330.sql` si se necesitara
  restaurar los datos de prueba borrados. Dump final limpio:
  `db_sinagersat_20261129_004443.sql`.
