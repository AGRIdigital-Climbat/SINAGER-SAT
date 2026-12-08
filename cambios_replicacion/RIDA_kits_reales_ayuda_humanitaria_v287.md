# RIDA — Kits reales de Ayuda Humanitaria (seed nacional/departamental/municipal)

## 1. Contexto
- Esquema(s): `rida` (`cat_kit`, `cat_kit_detalle`); lee catálogos `rida.cat_categoria_ayuda`, `rida.cat_articulo`, `shared.municipio/departamento`.
- Módulo/API: `api/ayuda_humanitaria` (router `api/ayuda_humanitaria/router.py`, service `service.py`, motor `motor_asignacion.py`). Sin cambio de código.
- Rama: `actualizaciones`. Fecha: 2026-12-08.
- Motivo: solo existían 2 kits "de ejemplo" (KIT-TEST-ALM, KIT-SCZ-MUN) con datos de prueba; se requerían kits reales para población general y grupos vulnerables (familia y persona) en alcances NACIONAL, DEPARTAMENTAL y MUNICIPAL (énfasis municipal; cada municipio puede tener kits únicos según zona altiplano/zonas bajas).

## 2. Objetivo y decisiones
- Sembrar kits reales (catálogo vivo `rida.cat_kit` + BOM `rida.cat_kit_detalle`) para usar con el motor único v2.85 (asignación por necesidades, Ley 602 / DS 2342).
- **Sin cambios de esquema/DDL/tabla**. Solo datos (seed). No se toca estructura.
- Reemplazo de los 2 ejemplos por versiones reales (mismo `codigo`): `KIT-TEST-ALM` (queda NACIONAL, POR_PERSONA, alimentario base real) y `KIT-SCZ-MUN` (queda MUNICIPAL 70101, POR_FAMILIA, inundación/riada zonas bajas real).
- Alcances: NACIONAL (base país), DEPARTAMENTAL (Santa Cruz id=7, refuerzo SEDES zonas bajas/inundación y canasta), MUNICIPAL (Santa Cruz de la Sierra `id_municipio=70101`, `id_departamento=7`, municipio con datos de prueba UGRSCZ; kits diferenciados para zona baja/inundación y vulnerables).
- Objetivos: `POR_FAMILIA` (1x familia) y `POR_PERSONA` (x integrante elegible por `condicion`). Condiciones usadas: `TODOS, GESTANTE, LACTANTE, NNA_0_5, ADULTO_MAYOR, DISCAPACIDAD`.
- Cantidades = propuesta base operativa (ajustable; redondeo `ceil` lo aplica el motor). Artículos usados son los existentes en `rida.cat_articulo` (v2.35.0): ALM-002/003/004/005, TEST001, HIG-001/002/003, COC-001, CAM-001/002/003, REF-001, AGU-001/002.
- No se agregaron artículos nuevos ni se crearon tablas. No se modificó código API.

## 3. Archivos
### NUEVOS
- `database/migrations/v2.87.0_seed_kits_reales_ayuda_humanitaria.sql` — seed idempotente (upsert por `codigo` + refresh detalles) de 21 kits.
- `despliegue/migraciones/v2.87.0_seed_kits_reales_ayuda_humanitaria.sql` — copia espejo textual idéntica.
- `cambios_replicacion/RIDA_kits_reales_ayuda_humanitaria_v287.md` — este handoff.

### MODIFICADOS
- `cambios_replicacion/INSTRUCCIONES.md` — fila índice AR.

### FUERA DEL REPO
- Datos en BD `rida.cat_kit` / `rida.cat_kit_detalle` (insert/update). No se tocaron archivos fuera del repo ni unidades systemd.

## 4. Migraciones
- Nombre exacto: `v2.87.0_seed_kits_reales_ayuda_humanitaria.sql`.
- Ubicación: `database/migrations/v2.87.0_seed_kits_reales_ayuda_humanitaria.sql` y espejo `despliegue/migraciones/v2.87.0_seed_kits_reales_ayuda_humanitaria.sql` (idénticos, verificado `diff -q`).
- Idempotencia: `BEGIN..COMMIT`; por kit: `INSERT ... ON CONFLICT (codigo) DO UPDATE` (actualiza campos + `fecha_modificacion=NOW()`), luego `DELETE FROM rida.cat_kit_detalle WHERE id_kit=...` e `INSERT` de detalles. 2ª pasada probada sin error (aplicada 2x en dev, resultado 21 kits).
- Orden: después de `v2.84.0` y `v2.85.0` (requiere tablas `rida.cat_kit/cat_kit_detalle` y columnas geográficas/unidad_base). Requiere catálogos `v2.35.0`.
- Comando:
  - `psql "$DATABASE_URL" -v ON_ERROR_STOP=1 -f database/migrations/v2.87.0_seed_kits_reales_ayuda_humanitaria.sql`
  - o vía `despliegue/scripts/actualizar.sh` (incluye espejo).

## 5. BD — objetos (datos sembrados; sin DDL)
Tablas afectadas (existentes, sin cambio de estructura):
- `rida.cat_kit` (PK `id_kit`, UNIQUE `codigo`). Columnas usadas: `codigo,nombre,id_categoria_ayuda,objetivo,version,base_normativa,activo,alcance,id_municipio,id_departamento,id_zona,id_tipo_evento,prioridad_resolucion,fecha_modificacion`.
- `rida.cat_kit_detalle` (PK `id_kit_detalle`, FK `id_kit`→cat_kit ON DELETE CASCADE, FK `id_articulo`→cat_articulo). UNIQUE `(id_kit,id_articulo,condicion,unidad_base)`. Columnas: `id_kit,id_articulo,cantidad_base,unidad_base,unidad,condicion,activo`.

Kits sembrados (21):

| codigo | alcance | objetivo | id_municipio | id_departamento | det | nombre |
|---|---|---|---|---|---|---|
| KAH-DEP-SCZ-ALIM-FAM | DEPARTAMENTAL | POR_FAMILIA | NULL | 7 | 4 | Kit departamental alimentario familiar (Santa Cruz) |
| KAH-DEP-SCZ-INUND-FAM | DEPARTAMENTAL | POR_FAMILIA | NULL | 7 | 5 | Kit departamental inundación familiar (Santa Cruz) |
| KAH-MUN-70101-ALIM-FAM | MUNICIPAL | POR_FAMILIA | 70101 | NULL | 5 | Kit alimentario familiar (Santa Cruz de la Sierra) |
| KAH-MUN-70101-HIG-FAM | MUNICIPAL | POR_FAMILIA | 70101 | NULL | 3 | Kit higiene y agua segura familiar (Santa Cruz de la Sierra) |
| KAH-MUN-70101-LLUVIA-PER | MUNICIPAL | POR_PERSONA | 70101 | NULL | 2 | Kit lluvia por persona (Santa Cruz de la Sierra) |
| KAH-MUN-70101-NNA05-PER | MUNICIPAL | POR_PERSONA | 70101 | NULL | 1 | Kit higiene NNA 0-5 (Santa Cruz de la Sierra) |
| KAH-MUN-70101-VULN-PER | MUNICIPAL | POR_PERSONA | 70101 | NULL | 6 | Kit apoyo vulnerable por persona (Santa Cruz de la Sierra) |
| KIT-SCZ-MUN | MUNICIPAL | POR_FAMILIA | 70101 | NULL | 6 | Kit familiar inundación/riada (Santa Cruz) (ex ejemplo, actualizado a real) |
| KAH-NAC-ABRIGO-PER | NACIONAL | POR_PERSONA | NULL | NULL | 1 | Kit abrigo por persona (nacional) |
| KAH-NAC-ADULMAYOR-PER | NACIONAL | POR_PERSONA | NULL | NULL | 2 | Kit abrigo adulto mayor (nacional) |
| KAH-NAC-ALIM-FAM | NACIONAL | POR_FAMILIA | NULL | NULL | 5 | Kit alimentario familiar (nacional) |
| KAH-NAC-COC-FAM | NACIONAL | POR_FAMILIA | NULL | NULL | 1 | Kit cocina familiar (nacional) |
| KAH-NAC-DISCAP-PER | NACIONAL | POR_PERSONA | NULL | NULL | 2 | Kit apoyo persona con discapacidad (nacional) |
| KAH-NAC-DORM-FAM | NACIONAL | POR_FAMILIA | NULL | NULL | 3 | Kit dormitorio/abrigo familiar (nacional) |
| KAH-NAC-GESTANTE-PER | NACIONAL | POR_PERSONA | NULL | NULL | 3 | Kit suplementario gestante (nacional) |
| KAH-NAC-HIG-FAM | NACIONAL | POR_FAMILIA | NULL | NULL | 3 | Kit higiene y limpieza familiar (nacional) |
| KAH-NAC-LACTANTE-PER | NACIONAL | POR_PERSONA | NULL | NULL | 3 | Kit suplementario lactante (nacional) |
| KAH-NAC-LLUVIA-PER | NACIONAL | POR_PERSONA | NULL | NULL | 2 | Kit lluvia por persona (nacional) |
| KAH-NAC-NNA05-PER | NACIONAL | POR_PERSONA | NULL | NULL | 1 | Kit higiene NNA 0-5 (nacional) |
| KAH-NAC-REF-FAM | NACIONAL | POR_FAMILIA | NULL | NULL | 1 | Kit refugio temporal familiar (nacional) |
| KIT-TEST-ALM | NACIONAL | POR_PERSONA | NULL | NULL | 3 | Kit alimentario básico por persona (nacional) (ex ejemplo, actualizado a real) |

Detalle (artículos por código, referencia): ALIM-FAM usa ALM-004/ALM-002/ALM-003/ALM-005/TEST001; HIG-FAM HIG-002/HIG-003/HIG-001; DORM-FAM CAM-003/CAM-002/CAM-001; COC COC-001; REF REF-001; LLUVIA-PER AGU-002/AGU-001; ABRIGO-PER CAM-003; NNA05 HIG-002(NNA_0_5); GESTANTE ALM-004/ALM-003/ALM-005(GESTANTE); LACTANTE ALM-004/ALM-005/ALM-003(LACTANTE); ADULMAYOR CAM-003/CAM-002(ADULTO_MAYOR); DISCAP HIG-002/CAM-003(DISCAPACIDAD); MUN-70101-VULN-PER combina GESTANTE/LACTANTE/ADULTO_MAYOR/DISCAPACIDAD; MUN/DEP SCZ orientados a inundación/zonas bajas. (Valores exactos en la migración SQL.)

## 6. APIs y esquemas
- **Sin cambios de código ni de contrato**. Endpoints existentes (ya operativos) que exponen estos datos:
  - `GET /api/v2/ayuda-humanitaria/kits` (auth JWT + `module_permiso("RIDA")`) filtros `limit,skip,todos,id_categoria_ayuda,alcance,municipio,departamento,zona,objetivo,q,activo`. Respuesta `{success,message,data,total}`.
  - `POST/GET/PUT/DELETE /api/v2/ayuda-humanitaria/kits[/{id_kit}]` (rol 1/2 cualquier alcance; rol 6 solo MUNICIPAL propio).
  - `POST /api/v2/ayuda-humanitaria/kits/{id_kit}/calcular-familia/{id_familia}` y `POST /api/v2/ayuda-humanitaria/kits/calcular-necesidades`.
- Contratos existentes no cambian.

## 7. Config/entorno
- No aplica (sin variables nuevas, sin requirements).

## 8. Servicios/procesos
- API: `sinagersat-api.service` (User=prosuco, uvicorn `api.main:app --host 0.0.0.0 --port 8000 --workers 3`, WorkingDirectory `/home/prosuco/SINAGERSAT/BaseData`). En dev se reinició para dejar servicio gestionado por systemd activo.
- No se requiere reinicio por los datos en sí (la API lee kits de BD por request), pero se reinició la API en dev para normalizar (estaba inactiva bajo systemd y había un uvicorn manual root). Estado esperado: `active`, puerto 8000 escuchando.
- Comando: `sudo systemctl restart sinagersat-api.service` y verificar `systemctl is-active sinagersat-api.service` + `curl -s -o /dev/null -w "%{http_code}" http://127.0.0.1:8000/docs`.

## 9. Replicación en el gemelo (pasos)
0. **Respaldo antes de tocar nada**: `bash despliegue/scripts/generar_dump.sh` (o `pg_dump -Fc` equivalente) y verificar dump en `despliegue/dump/`.
1. `git pull <rama> <commit>` (trae migración v2.87.0 + este doc).
2. No hay dependencias nuevas (`pip install` no requerido).
3. Aplicar migración (idempotente): `psql "$DATABASE_URL" -v ON_ERROR_STOP=1 -f despliegue/migraciones/v2.87.0_seed_kits_reales_ayuda_humanitaria.sql`. Salida esperada: `BEGIN/INSERT/DELETE/INSERT.../COMMIT` sin error.
4. No requiere recarga de config.
5. Reinicio API (opcional pero recomendado para consistencia operativa): `sudo systemctl restart sinagersat-api.service`.
6. Sin precargas.

## 10. Verificación
SQL:
```sql
-- 21 kits (19 KAH-* + 2 actualizados)
SELECT codigo,alcance,objetivo,activo,(SELECT count(*) FROM rida.cat_kit_detalle d WHERE d.id_kit=k.id_kit) det
FROM rida.cat_kit k WHERE codigo LIKE 'KAH-%' OR codigo IN ('KIT-TEST-ALM','KIT-SCZ-MUN')
ORDER BY alcance,codigo;
-- esperado: 21 filas; 2 DEPARTAMENTAL (SCZ, dep 7), 6 MUNICIPAL (mun 70101), 13 NACIONAL.
```
curl (con token JWT rol RIDA, ej. UGRSCZ/12345678 muni 70101):
```bash
TOKEN=$(curl -s -X POST http://127.0.0.1:8000/api/v2/auth/login -H 'Content-Type: application/json' \
  -d '{"usuario":"UGRSCZ","contrasena":"12345678"}' | python3 -c "import sys,json;print(json.load(sys.stdin)['data']['access_token'])")
# lista kits aplicables a municipio 70101 (devuelve MUNICIPAL 70101 + DEPARTAMENTAL SCZ + NACIONAL)
curl -s "http://127.0.0.1:8000/api/v2/ayuda-humanitaria/kits?municipio=70101&todos=true" -H "Authorization: Bearer $TOKEN" | python3 -m json.tool | head
# esperado: success=true, total >= 21 (incluye los 21 sembrados; puede haber otros)
```
- Negativo auth: `GET /api/v2/ayuda-humanitaria/kits` sin token → `401 {"detail":"Not authenticated"}` (verificado).
- Cálculo real (dato de prueba): `POST /api/v2/ayuda-humanitaria/kits/4/calcular-familia/58` (familia 58, evento RIDA 16, muni 70101) → devuelve `cantidad_sugerida` por detalle. (familia 58: 1 integrante, sin vulnerabilidades marcadas).

**Resultados reales observados (origen, 2026-12-08):** migración aplicada 2x OK (`kits: 21`); `systemctl is-active sinagersat-api.service`=`active`; `GET /docs`=200; `GET /api/v2/ayuda-humanitaria/kits?municipio=70101&todos=true` sin token → 401 `Not authenticated`. Datos de prueba: UGRSCZ (id_usuario 28, rol 6, muni 70101 Santa Cruz, depto 7), familias 54-58 / RIDA 16.

## 11. Notas
- Compatibilidad: sin ruptura de contrato; solo datos. Kits viejos de v2.57 (`regla_calculo_kit`) quedaron obsoletos por v2.85.0 (tablas dropeadas); este seed usa el modelo vigente `cat_kit/cat_kit_detalle`.
- Los kits MUNICIPALES son únicos por municipio (aquí solo 70101 porque es el municipio con datos de prueba/UGRSCZ). Otros municipios: crear sus kits por API (rol 6 de su muni) o extender seed con sus ids.
- Cantidades son base operativa y deben validarse/ajustarse con la norma/tabla VIDECI vigente del operativo; se pueden editar por PUT /kits/{id} o re-ejecutando migración ajustada (idempotente).
- Rollback preciso: `DELETE FROM rida.cat_kit_detalle WHERE id_kit IN (SELECT id_kit FROM rida.cat_kit WHERE codigo LIKE 'KAH-%'); DELETE FROM rida.cat_kit WHERE codigo LIKE 'KAH-%';` y restaurar manualmente los 2 ejemplos si se desea (o reinsertar sus valores previos). Preferible restaurar dump.
- No se regeneró dump en esta sesión (cambio menor de datos semilla; regenerar con `bash despliegue/scripts/generar_dump.sh` si se quiere paquete de dump actualizado).


## Dump de datos (catálogos)
- `cambios_replicacion/datos/catalogos_rida_kit_requisito_20261208.sql` (data-only, column-inserts): respaldo de `rida.cat_kit`, `rida.cat_kit_detalle`, `rida.cat_requisito` + reset de secuencias. Solo catálogos (no tablas transaccionales). Fuente de verdad = migración v2.87.0 (+ v2.83.0 para requisito).
