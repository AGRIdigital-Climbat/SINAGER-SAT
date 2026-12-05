# RIDA — Almacenes: kardex/alcance, donaciones y trazabilidad de entradas (v2.81.0)

## Objetivo
Corregir 500 de kardex con filtros, endurecer roles/alcance en escrituras de almacenes, impedir eliminación de almacenes con datos, agregar reportes, y habilitar registro de entradas/donaciones con trazabilidad por **proveedor/entidad donante** y **evento RIDA**, incluyendo unidad/peso/volumen para reportes.

## Decisiones
- **Kardex 500**: se corrigió bind SQLAlchemy `text()` (`:param::date/timestamp` → `CAST(:param AS date/timestamp)`) y se normalizan/validan `tipo_movimiento`, `referencia_tipo`, fechas ISO; errores de validación retornan 422/400, no 500.
- **Alcance/roles**: helper `_get_almacen_or_404(..., write=...)` y `_puede_escribir_almacenes`. **Rol 1 (Superadmin) solo lectura** en almacenes; **Rol 6 (UGR)** solo su municipio; rol 2 admin; rol 14 almacén en territorio. Se aplica en router+service para escrituras.
- **Eliminar almacén**: `DELETE /almacenes/{id}` bloquea si hay stock con cantidad, movimientos, entradas, salidas/entregas o solicitudes; responde 400 con detalle.
- **Donantes/entidades**: se reutiliza `rida.proveedor` como maestro (no tabla paralela). Se extiende con campos de contacto/sigla/país/auditoría y tipos de donante ampliados.
- **Donación trazable**: `almacen_entrada` vincula `id_proveedor`, `id_evento_rida`, `id_solicitud`. Para `tipo=DONACION` se exige donante e `id_evento_rida`.
- **Unidad/peso/volumen**: `almacen_entrada_detalle` guarda snapshot `unidad_de_medida,peso_unitario_kg,volumen_unitario_m3,peso_total_kg,volumen_total_m3`. Se valida contra `rida.cat_articulo`; si el cliente envía unidad, debe coincidir.
- **Integración opcional**: si existe `rida.apoyo_externo`, se inserta espejo en savepoint; si falla, no bloquea la NEA.
- **Reportes**: endpoints agregados para evitar N+1 en frontend.

## Archivos

### Nuevos
- `database/migrations/v2.81.0_almacen_entrada_trazabilidad_donaciones.sql`
- `despliegue/migraciones/v2.81.0_almacen_entrada_trazabilidad_donaciones.sql` (espejo)
- `cambios_replicacion/RIDA_almacenes_entradas_donaciones_trazabilidad_v281.md`

### Modificados
- `api/almacenes/router.py`
- `api/almacenes/schemas.py`
- `api/almacenes/service.py`
- `api/rida/donantes/schemas.py`
- `api/rida/donantes/service.py`
- `cambios_replicacion/INSTRUCCIONES.md`

## Migración
Aplicar idempotente:

```bash
psql "$DATABASE_URL" -v ON_ERROR_STOP=1 -f database/migrations/v2.81.0_almacen_entrada_trazabilidad_donaciones.sql
```

Espejo: `despliegue/migraciones/v2.81.0_almacen_entrada_trazabilidad_donaciones.sql`.

## BD (objetos tocados)

### `rida.proveedor` (maestro donantes/entidades)
Agrega si falta: `sigla,email,direccion,pais,contacto,observaciones,fecha_creacion,fecha_modificacion,id_usuario_crea,id_usuario_modifica`. `tipo_donante` CHECK ampliado: `INSTITUCION,ONG,GOBIERNO,EMPRESA,OTRO,ORGANISMO_INTERNACIONAL,INSTITUCION_PUBLICA,INSTITUCION_PRIVADA,PERSONA`. Índices `idx_proveedor_tipo_donante`, `idx_proveedor_activo_nombre`.

### `rida.almacen_entrada`
Agrega: `id_proveedor FK rida.proveedor`, `id_evento_rida FK rida.evento_rida`, `id_solicitud FK rida.solicitud`. Índices por proveedor/evento/solicitud/tipo+fecha. Backfill `proveedor_donante`→`id_proveedor` solo coincidencia exacta única.

### `rida.almacen_entrada_detalle`
Agrega: `unidad_de_medida,peso_unitario_kg,volumen_unitario_m3,peso_total_kg,volumen_total_m3,observaciones`. Backfill snapshots desde `rida.cat_articulo` donde falten.

## APIs

Auth: JWT (`get_current_user`) como el resto de `/api/v2/almacenes/*`.

### Entradas / NEA
- `POST /api/v2/almacenes/{id_almacen}/entradas` — crea NEA. Escritura: no rol 1; rol 6 solo su municipio.
  - Body: `tipo, id_proveedor?, donante?{id_proveedor,nombre,tipo_donante,sigla,nit,rubro,representante,telefono,email,direccion,pais,contacto,observaciones}, proveedor_donante?` (compat), `id_evento_rida?, id_solicitud?, id_documento_soporte?, fecha_entrada, hora_entrada?, observaciones?, detalle[]`.
  - Detalle: `id_articulo,cantidad,unidad_de_medida?,lote?,fecha_vencimiento?,valor_unitario_bs?,valor_total_bs?,peso_unitario_kg?,volumen_unitario_m3?,observaciones?`.
  - Regla: `DONACION` requiere donante e `id_evento_rida`.
  - Respuesta `SuccessResponse`: `data.id_entrada,nro_nea,tipo,id_almacen,id_proveedor,proveedor_donante,id_evento_rida,id_solicitud,totales{items,cantidad_total,peso_total_kg,volumen_total_m3,valor_total_bs}`.
- `GET /api/v2/almacenes/entradas` — filtros `limit,skip,todos,id_almacen,tipo,estado,id_evento_rida,id_proveedor,donante_q,q,fecha_desde,fecha_hasta,order_by`. Respuesta incluye donante/evento/totales.
- `GET /api/v2/almacenes/entradas/{id_entrada}` — detalle con unidad/peso/volumen snapshot y totales.

### Kardex / stock
- `GET /api/v2/almacenes/{id_almacen}/kardex` — filtros `limit,skip,todos,id_articulo,tipo_movimiento,referencia_tipo,referencia_id,fecha_desde,fecha_hasta,q,lote,nro_documento,nro_orden,id_usuario,cantidad_min,cantidad_max,order_by,incluir_saldo`. Respuesta aditiva: conserva campos originales y agrega `fecha,nombre_articulo,articulo,unidad,cantidad,observaciones,nro_orden,motivo,saldo_resultante?`.
- `GET /api/v2/almacenes/{id_almacen}/stock` — filtros `limit,skip,todos,q,id_articulo,lote,fecha_vencimiento_desde/hasta,stock_bajo,con_stock,order_by`.

### Reportes
- `GET /api/v2/almacenes/reportes/resumen` — agrega bloque `donaciones`.
- `GET /api/v2/almacenes/reportes/stock-por-articulo`
- `GET /api/v2/almacenes/reportes/movimientos`
- `GET /api/v2/almacenes/reportes/donaciones?group_by=donante|evento|almacen|articulo|detalle&...` — cantidad/kg/m3/valor por agrupación.

## Ejemplo curl (DONACION)

```bash
curl -X POST "$API/api/v2/almacenes/1/entradas" \
  -H "Authorization: Bearer $TOKEN" -H "Content-Type: application/json" \
  -d '{
    "tipo":"DONACION",
    "id_evento_rida":123,
    "id_documento_soporte":789,
    "donante":{"nombre":"Cruz Roja Boliviana","tipo_donante":"ONG","nit":"123"},
    "fecha_entrada":"2026-12-04",
    "observaciones":"Donación para evento",
    "detalle":[{"id_articulo":10,"cantidad":50,"unidad_de_medida":"kg","lote":"L1","fecha_vencimiento":"2027-01-01"}]
  }'
```

## Verificación
- `python3 -m py_compile api/almacenes/schemas.py api/almacenes/service.py api/almacenes/router.py api/rida/donantes/schemas.py api/rida/donantes/service.py` OK.
- Kardex: `GET /api/v2/almacenes/{id}/kardex?tipo_movimiento=ENTRADA&fecha_desde=2026-01-01&todos=true` ya no debe dar 500 por bind SQL; con auth válida devuelve 200.
- Escritura rol 1: 403. UGR rol 6 fuera de municipio: 403/404 según caso. Eliminar almacén con datos: 400.

## Rollback
- Código: revertir commit de archivos modificados.
- BD: no se eliminan columnas por rollback simple; para reversión manual, retirar FKs/columnas agregadas solo si no hay datos dependientes. Mantener backup antes de aplicar.

## Notas
- `rida.proveedor` ya existía; se extendió en lugar de crear tabla nueva.
- `rida.apoyo_externo` integración opcional; no bloquea NEA.
- Reiniciar API tras despliegue: `sudo systemctl restart sinagersat-api.service`.


## Hotfix aplicado (2026-12-04, mismo módulo)
- **P0 kardex 500**: corregido `e.motivo` inexistente → `e.observaciones` (kardex y búsqueda PECOSAs). Verificado `systemctl restart sinagersat-api`.
- **P0 filtros kardex**: ya soportados `tipo_movimiento,fecha_desde,fecha_hasta,id_articulo,limit,skip,todos` (y extras). Param desconocido no rompe.
- **Estados/conflictos**: aprobar/rechazar solo desde `SOLICITADA` (409 en doble transición, motivo_rechazo mínimo 10); despachar repetido → 409; cerrar PECOSA bloquea entregas posteriores y valida DESPACHADA; `entregar-beneficiario` rechaza PECOSA cerrada/no despachada.
- **DELETE almacén**: 409 con detalle cuando hay stock/movimientos/entradas/salidas/solicitudes.
- **Fase 1**: crear/actualizar/listar fuerzan `nivel=municipal` por defecto.
- **Solicitud salida**: acepta `fecha_solicitud`, valida `motivo` y `detalle`.
- **Pendiente entregar**: retorna `{id_entrega,total_pendiente,detalle_pendiente[],familias[]}` (contrato estable).
- **Actas**: nuevo `GET /api/v2/almacenes/salidas/{id_entrega}/actas`.
- **Cobertura RIDA**: acepta `id_evento_rida`; retorna `requerido,cubierto,pendiente,faltante,necesidad,id_evento_rida,codigo_rida,estado_evento,municipio`.
- **Migración extra**: `v2.82.0_almacen_entrada_tipo_transferencia.sql` (+ espejo) aplicada.

- **Fix adicional (listado/detalle NEA + reporte donaciones):** `rida.evento_rida` no tiene `fecha_evento/id_tipo_evento`; se corrigió a `LEFT JOIN edan.edan ed ON ed.id_edan=ev.id_edan` y se usa `ed.fecha_evento, ed.id_tipo_evento` (mantiene `ev.id_edan`). Afecta `GET /almacenes/entradas`, `GET /almacenes/entradas/{id}`, `cobertura` no (ya corregida), y `GET /almacenes/reportes/donaciones?group_by=evento|detalle`. Verificado en vivo con UGRSCZ: 200.

- **DELETE almacén (corregido):** antes hacía soft-delete (`estado=INACTIVO`) pero respondía `eliminado=true` y el registro seguía listando. Ahora: si el almacén está vacío (sin stock/movimientos/entradas/salidas/solicitudes, conteo total) se elimina físicamente (`DELETE FROM rida.almacen`); si tiene datos asociados responde 409 indicando usar INACTIVO. Verificado UGRSCZ: DELETE #5/#6 vacíos → 200 eliminado y luego 404/lista vacía.

## Volumen ocupado (opcional) en ingreso/reportes (2026-12-04)
- **Sin migración nueva**: se reutilizan columnas v2.81.0 (`almacen_entrada_detalle.volumen_unitario_m3/volumen_total_m3`, `peso_*`).
- **NEA/entrada (ya soportado, confirmado)**: `POST /api/v2/almacenes/{id}/entradas` acepta `detalle[].volumen_unitario_m3` (opcional, >=0). Si no se envía, usa `rida.cat_articulo.volumen_unitario_m3` y calcula `volumen_total_m3=cantidad*volumen_unitario_m3`; snapshot se guarda en detalle. `GET /entradas` y `GET /entradas/{id}` devuelven `volumen_total_m3` (y `totales.volumen_total_m3`).
- **Reportes/resúmenes (ampliado)**:
  - `GET /almacenes/reportes/resumen`: `stock` ahora incluye `peso_total_kg` y `volumen_total_m3` (estimado = stock_disponible * factor catálogo).
  - `GET /almacenes/reportes/stock-por-articulo`: agrega `peso_unitario_kg, volumen_unitario_m3, peso_total_kg, volumen_total_m3` (estimado), ordena por volumen desc.
  - `GET /almacenes/{id}/stock`: cada fila incluye `peso_unitario_kg, volumen_unitario_m3, peso_total_kg, volumen_total_m3` estimados.
  - `GET /almacenes/{id}/kardex`: cada movimiento incluye `peso_unitario_kg, volumen_unitario_m3, peso_total_kg, volumen_total_m3` estimados (por catálogo del artículo).
  - `GET /almacenes/reportes/donaciones` ya incluía `volumen_total_m3/peso_total_kg`.
- **Frontend pendiente (otro repo, no presente en este workspace)**: en modal "Registrar ingreso de mercadería" agregar campo opcional por ítem `Vol. unit. (m³)` → enviar `detalle[].volumen_unitario_m3`; mostrar total m³. Sugerencia: precargar desde catálogo (`cat_articulo.volumen_unitario_m3`).
- **Verificación**: py_compile OK; `sinagersat-api` reiniciado; `/reportes/resumen` muestra `stock.peso_total_kg/volumen_total_m3` y `donaciones.volumen_total_m3`; `/reportes/stock-por-articulo` y `/entradas` responden 200.
