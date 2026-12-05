# RIDA — Ayuda Humanitaria: manual por rol + alineación backend al motor real (Ley 602/DS 2342)

## 1. Objetivo
Alinear el módulo de **Ayuda Humanitaria** a la **fuente de verdad** del motor de aprobaciones en BD (`rida.workflow_definicion`/`rida.workflow_nivel`, ejecutado por `api/motor_aprobacion/service.py`) y al marco legal de referencia **Ley 602/2014** y **DS 2342/2015** (SISRADE/COE, respuesta y rehabilitación). Actualizar el manual operativo para que sea real/funcional y **personalizado por rol**, indicando qué hace cada rol en cada paso.

## 2. Decisiones
- **Fuente de verdad (NO cambiar):** workflow BD `AYUDA_HUMANITARIA` (7 niveles secuenciales, gates y alcances). El backend de AH delega al motor híbrido (`api.motor_aprobacion.service`) para iniciar/aprobar/devolver/consultar.
- **No se crean roles nuevos** (los existentes son suficientes). La participación por rol se documenta; si se requiere visto bueno extra, se configura rol existente en `rida.workflow_nivel` (migración idempotente), no se duplica rol.
- **Sin cambios de BD / sin migración**. Sin cambios de contrato de endpoints.
- **Backend ajustado solo en módulo ayuda humanitaria** (`api/ayuda_humanitaria/service.py`) para eliminar referencias legadas a tabla inexistente `rida.aprobacion_cadena_ayuda` y constantes divergentes; se mantienen firmas de compatibilidad usadas por `api/rida/solicitudes/service.py`.
- **Prerequisito real (v2.60.0+):** solicitud `ENVIADA` + checklist instancia 1 completo + `POST /expedientes/{id}/iniciar` (gate `checklist_instancia_1`). No existe paso “VALIDADA por revisión”.

## 3. Workflow real (BD, verificado)
`workflow_definicion`: `AYUDA_HUMANITARIA` (id 3, activo).

| # | nivel | roles | alcance | etapa_exigida -> etapa_resultante | gate |
|---|---|---:|---|---|---|
| 1 | evaluacion | 3,9 | nacional | EN_APROBACION -> EN_APROBACION | checklist_instancia_1 |
| 2 | determinacion | 3,9 | nacional | EN_APROBACION -> EN_APROBACION | calculo_operativo |
| 3 | autorizacion | 3,9 | nacional | EN_APROBACION -> APROBADA | - |
| 4 | almacen | 14,3,9 | departamental | APROBADA -> AUTORIZADA | orden_despacho |
| 5 | despacho | 14,9 | departamental | AUTORIZADA -> DESPACHADA | despacho_registrado |
| 6 | entrega | 6,3,9 | departamental | DESPACHADA -> ENTREGADA | acta_recepcion |
| 7 | cierre | 3,9 | nacional | ENTREGADA -> CERRADA | - |

Roles (BD): 1 superadmin,2 admin,3 VIDECI Regional,4 UGR Sectores,5 DGR Gobernación,6 UGR Municipio,7 Responsable Local,8 Alcalde,9 VIDECI Departamental,12 Usuario recolector,13 Observador local,14 Almacen,15 Viceministro,16 DGEA,17 Gestion de Suministro,18 Sistemas,19 DGPR.

## 4. Archivos modificados
- `api/ayuda_humanitaria/service.py` — alineado a workflow BD: `listar_cadena()` delega a `listar_cadena_flujo()` (lee `rida.workflow_nivel`); `resolver_cadena/asegurar_aprobaciones` usan `workflow_definicion/workflow_aprobacion` (elimina `rida.aprobacion_cadena_ayuda` inexistente); `iniciar_motor/aprobar_nivel/devolver_nivel/get_aprobaciones` delegan a `api.motor_aprobacion.service` (fuente de verdad); `validar_nivel` valida contra workflow BD; constantes viejas quedan como referencia (`*_REF`) y compatibilidad; corrige uso de tabla real `workflow_aprobacion`. (Solo AH).
- `ManualAyudaHumanitaria.md` — reescrito completo: marco Ley 602/DS 2342, prerequisito real, flujo 7 niveles con gates/alcances, matriz por rol y sección detallada “qué hace cada rol en cada paso” (roles 1-19).
- `AYUDA_HUMANITARIA_BACKEND.md` — nota de alineación (fuente de verdad + prerequisito real + referencia al manual).

## 5. DB / migraciones
- **Ninguna.** No se crean/modifican tablas, columnas, vistas, índices ni constraints. No se crean roles.

## 6. Endpoints / APIs (sin cambio de contrato)
Base `/api/v2/ayuda-humanitaria` (JWT + permiso módulo RIDA). Relevantes al flujo:
- `GET /aprobacion/cadena` (lee workflow BD) — verificado 200.
- `POST /expedientes/{id}/iniciar` (gate checklist_instancia_1, etapa ENVIADA)
- `GET /expedientes/{id}/aprobacion` / `PUT /expedientes/{id}/aprobacion/{nivel}` (secuencial, observación >=10 al devolver)
- `POST /expedientes/{id}/evaluacion|autorizar|rechazar|orden-despacho|preparar|despachar|acta-recepcion|cerrar`
- `POST /expedientes/{id}/motor-calculo|motor-calculo/preview` (gate calculo_operativo)
- También expuestos: `/expedientes`, `/expedientes/{id}`, `/calculos*`, `/reglas-calculo*`, `/reglas-necesidad*`, `/estados`.
Rutas espejo: `/api/v2/rida/ayuda-humanitaria/expedientes/{id}/(iniciar|aprobacion|rechazar)`.

## 7. Verificación (realizada)
- `python3 -m py_compile api/ayuda_humanitaria/service.py api/ayuda_humanitaria/router.py api/motor_aprobacion/service.py api/rida/solicitudes/service.py` → OK.
- `sudo systemctl restart sinagersat-api.service` → `active`.
- `GET /api/v2/ayuda-humanitaria/aprobacion/cadena` (token UGRSCZ) → 200, devuelve 7 niveles con roles/alcance/gates/etapas iguales a BD (incluye rol 6 en `entrega`, 14/9 en `despacho`, 14/3/9 en `almacen`).
- OpenAPI (`/openapi.json`) lista 35 rutas de ayuda-humanitaria (incluye cadena, expedientes, aprobación, cálculo, despacho, acta, reglas). 
- Swagger UI: revisar `/docs` → tag `RIDA > Ayuda Humanitaria`.

## 8. Replicación
1. Desplegar código (`api/ayuda_humanitaria/service.py`, `ManualAyudaHumanitaria.md`, `AYUDA_HUMANITARIA_BACKEND.md`).
2. No ejecutar migraciones (no hay).
3. Reiniciar API: `sudo systemctl restart sinagersat-api.service`.
4. Verificar: `GET /api/v2/ayuda-humanitaria/aprobacion/cadena` (200, 7 niveles) y flujo AH en Swagger.
5. Rollback: revertir los 3 archivos y reiniciar API.

## 9. Seguridad / git
- No se hizo `git push` (SSH a github.com bloqueado en este entorno: `Connection closed by UNKNOWN port 65535`). Se creó respaldo local `backup/seguridad-actualizaciones-20261205`.
- Cambios de esta tarea quedan en working tree (hay otros cambios previos no relacionados en el árbol). No commitear secretos.
