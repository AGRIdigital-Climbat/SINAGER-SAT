# RIDA — Activación de almacenes y ajustes operativos (working tree)

## 1. Objetivo
Activar el módulo de almacenes en la API y corregir puntos operativos detectados en la documentación RIDA, sin tocar empadronamiento ni registro de necesidades.

## 2. Decisiones
- Se registró `api/almacenes/router.py` en `api/main.py` para exponer sus endpoints.
- Se corrigió el filtro del kardex: `ENTRAGEN` → `ENTRADA`.
- Se habilitó el rol 14 (Almacén) en los niveles `almacen` y `despacho` de ayuda humanitaria.
- Al despachar, se acumula `cantidad_despachada` en `rida.solicitud_articulo.cantidad_atendida_acumulada`.
- Se desactivó el registro residual `HABILITAR` en `rida.cat_estado_evento`.
- Se agregaron shims de compatibilidad `api/common` y `api/core` para que el módulo legacy de almacenes importe en la app actual.

## 3. Archivos
### MODIFICADOS
- `api/main.py`
- `api/almacenes/router.py`
- `api/ayuda_humanitaria/service.py`
- `cambios_replicacion/INSTRUCCIONES.md`

### NUEVOS
- `api/common/__init__.py`
- `api/common/responses.py`
- `api/core/__init__.py`
- `api/core/auth.py`
- `api/core/db.py`
- `cambios_replicacion/RIDA_almacenes_operacion_catalogo_v273.md`

## 4. Migración
- No hay migración nueva.
- Cambio de BD aplicado directamente:
```sql
UPDATE rida.cat_estado_evento SET activo = FALSE WHERE codigo = 'HABILITAR';
```

## 5. BD
- `rida.cat_estado_evento`: registro `HABILITAR` queda inactivo.
- `rida.solicitud_articulo.cantidad_atendida_acumulada` se actualiza al despachar.

## 6. APIs
- `/api/v2/almacenes/*` ahora queda registrado y disponible.
- Kardex acepta `tipo_movimiento=ENTRADA`.
- Ayuda humanitaria permite actuación del rol 14 en almacen/despacho.

## 7. Replicación
1. `git pull`.
2. Ejecutar SQL de desactivación de `HABILITAR`.
3. Reiniciar API.
4. Verificar `/api/v2/almacenes` y kardex.

## 8. Verificación
- `import api.main` OK.
- OpenAPI expone rutas `/api/v2/almacenes`.
- `systemctl restart sinagersat-api.service` OK.

## 9. Notas
- No se modificó empadronamiento ni registro de necesidades.
- Quedan pendientes los módulos complejos documentados en `doc_rida.md` sección 9 (UMEE completo, reportes, monitoreo, etc.).
