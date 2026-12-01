# RIDA — Limpieza total de documentos RIDA

## 1. Contexto

- Esquemas afectados: `repositorio`.
- Archivos fuera del repo: `uploads/rida/*`, `uploads/almacenes/entregas/*`.
- Fecha: 2026-11-29.
- Pedido: borrar documentos subidos con RIDA para empezar vacío.

## 2. Objetivo y decisiones

1. Borrar todos los documentos RIDA:
   - `repositorio.documentos WHERE origen='RIDA'`
   - o `id_evento_rida IS NOT NULL`.
2. Borrar archivos físicos:
   - `uploads/rida`
   - `uploads/almacenes/entregas`
3. Conservar documentos EDAN y otros orígenes.
4. Recrear directorios vacíos de RIDA para la subida futura.

## 3. Estado previo

BD:

```text
id_documento | nombre_original | origen | id_evento_rida
71 | RIDA_Evento_2_comunidades.pdf | RIDA | 15
72 | RIDA_Municipio_Santa_Cruz_de_la_Sierra.pdf | RIDA | 15
386 | test.pdf | RIDA | 15
387 | test.pdf | RIDA | 15
```

Disco:

```text
uploads/rida: 72 files, ~5.8 MB
uploads/almacenes/entregas: 6 files, ~32 KB
```

## 4. Respaldo

- Tar local antes del borrado:

```bash
/tmp/opencode/backup_rida_docs_20261129_004153/
```

- Dump BD antes del borrado:

```text
despliegue/dump/db_sinagersat_20261129_004153.sql
```

## 5. Ejecución

```bash
psql "$DATABASE_URL" -v ON_ERROR_STOP=1 \
  -c "BEGIN; DELETE FROM repositorio.documentos WHERE origen='RIDA' OR id_evento_rida IS NOT NULL; COMMIT;"

rm -rf uploads/rida uploads/almacenes/entregas
mkdir -p uploads/rida/documentos uploads/rida/solicitudes uploads/rida/umee uploads/almacenes/entregas
```

## 6. Verificación posterior

SQL:

```sql
SELECT count(*)
FROM repositorio.documentos
WHERE origen='RIDA' OR id_evento_rida IS NOT NULL;
```

Resultado observado:

```text
0
```

Documentos restantes:

```text
2 documentos, origen EDAN
```

Archivos:

```text
uploads/rida: 0 archivos
uploads/almacenes/entregas: 0 archivos
```

## 7. Replicación en gemelo

1. Respaldo:

```bash
bash despliegue/scripts/generar_dump.sh
```

2. Borrar documentos RIDA en BD:

```bash
psql "$DATABASE_URL" -v ON_ERROR_STOP=1 \
  -c "BEGIN; DELETE FROM repositorio.documentos WHERE origen='RIDA' OR id_evento_rida IS NOT NULL; COMMIT;"
```

3. Borrar archivos RIDA:

```bash
rm -rf uploads/rida uploads/almacenes/entregas
mkdir -p uploads/rida/documentos uploads/rida/solicitudes uploads/rida/umee uploads/almacenes/entregas
```

4. Verificar:

```sql
SELECT count(*) FROM repositorio.documentos
WHERE origen='RIDA' OR id_evento_rida IS NOT NULL;
```

Resultado esperado: `0`.

## 8. Notas

- No se borraron catálogos de tipos de documento.
- No se borraron documentos EDAN.
- No se tocaron `uploads/reports`, `uploads/edan`, `uploads/repositorio` ni
  `uploads/motor_ia`.
