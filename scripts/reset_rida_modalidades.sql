BEGIN;

-- Reset solo de la capa operativa de las 3 modalidades compatibles:
-- 1=AYUDA_HUMANITARIA, 2=RESPUESTA_RAPIDA_UMEE, 3=REHABILITACION_INSUMOS.
-- Conserva: EDAN, evento_rida, formulario_rida, familia, integrante,
-- ubicacion_familia, necesidad, catálogos, usuarios/roles y documentos generales
-- del evento no vinculados a solicitudes/entregas/actas/evidencias.

CREATE TEMP TABLE _tmp_rida_mod_sol ON COMMIT DROP AS
SELECT id_solicitud
FROM rida.solicitud
WHERE id_modalidad IN (1, 2, 3);

CREATE TEMP TABLE _tmp_rida_mod_entrega ON COMMIT DROP AS
SELECT id_entrega
FROM rida.entrega
WHERE id_solicitud IN (SELECT id_solicitud FROM _tmp_rida_mod_sol);

CREATE TEMP TABLE _tmp_rida_mod_eb ON COMMIT DROP AS
SELECT id_entrega_beneficiario
FROM rida.entrega_beneficiario
WHERE id_entrega IN (SELECT id_entrega FROM _tmp_rida_mod_entrega);

CREATE TEMP TABLE _tmp_rida_mod_acta ON COMMIT DROP AS
SELECT id_acta_entrega
FROM rida.acta_entrega
WHERE id_entrega IN (SELECT id_entrega FROM _tmp_rida_mod_entrega)
   OR id_solicitud IN (SELECT id_solicitud FROM _tmp_rida_mod_sol);

CREATE TEMP TABLE _tmp_rida_mod_docs ON COMMIT DROP AS
SELECT DISTINCT id_documento
FROM (
    SELECT sd.id_documento
    FROM rida.solicitud_documento sd
    WHERE sd.id_solicitud IN (SELECT id_solicitud FROM _tmp_rida_mod_sol)

    UNION

    SELECT e.id_documento
    FROM rida.entrega e
    WHERE e.id_entrega IN (SELECT id_entrega FROM _tmp_rida_mod_entrega)

    UNION

    SELECT eb.id_documento_lista_firmada
    FROM rida.entrega_beneficiario eb
    WHERE eb.id_entrega IN (SELECT id_entrega FROM _tmp_rida_mod_entrega)

    UNION

    SELECT ae.id_documento
    FROM rida.acta_entrega ae
    WHERE ae.id_acta_entrega IN (SELECT id_acta_entrega FROM _tmp_rida_mod_acta)

    UNION

    SELECT ev.id_documento_servidor
    FROM rida.entrega_evidencia ev
    WHERE ev.id_entrega IN (SELECT id_entrega FROM _tmp_rida_mod_entrega)
       OR ev.id_entrega_beneficiario IN (SELECT id_entrega_beneficiario FROM _tmp_rida_mod_eb)

    UNION

    SELECT ae.id_documento
    FROM rida.apoyo_externo ae
    WHERE ae.id_solicitud IN (SELECT id_solicitud FROM _tmp_rida_mod_sol)
) q
WHERE id_documento IS NOT NULL;

-- Reconstrucción/proforma/contratación: solo si quedaron ligadas a las 3
-- modalidades. Reconstrucción sigue fuera del foco operativo.
DELETE FROM rida.proforma
WHERE id_solicitud IN (SELECT id_solicitud FROM _tmp_rida_mod_sol);

DELETE FROM rida.contratacion
WHERE id_solicitud IN (SELECT id_solicitud FROM _tmp_rida_mod_sol);

DELETE FROM rida.proyecto
WHERE id_solicitud IN (SELECT id_solicitud FROM _tmp_rida_mod_sol);

-- Limpieza en cascada manual, preservando evento/familias/necesidades.
TRUNCATE
    rida.entrega_evidencia,
    rida.entrega_beneficiario,
    rida.almacen_entrega_beneficiario_detalle,
    rida.acta_entrega,
    rida.entrega_maquinaria,
    rida.entrega_detalle,
    rida.entrega,
    rida.almacen_solicitud_detalle,
    rida.almacen_solicitud,
    rida.ejecucion_calculo_detalle,
    rida.ejecucion_calculo,
    rida.solicitud_evaluacion,
    rida.solicitud_articulo,
    rida.solicitud_documento,
    rida.comando_incidente,
    rida.requerimiento_umee,
    rida.workflow_aprobacion,
    rida.bitacora,
    rida.apoyo_externo,
    rida.almacen_movimiento,
    rida.almacen_stock,
    rida.almacen_entrada_detalle,
    rida.almacen_entrada,
    rida.almacen_entrega_evidencia_offline
RESTART IDENTITY;

DELETE FROM rida.solicitud
WHERE id_modalidad IN (1, 2, 3);

-- Elimina solo documentos creados/ligados a solicitudes, entregas, actas,
-- evidencias o apoyos de las 3 modalidades. No borra documentos generales del
-- evento RIDA.
DELETE FROM repositorio.documentos
WHERE id_documento IN (SELECT id_documento FROM _tmp_rida_mod_docs);

-- Restablece la secuencia de solicitudes si no quedaron solicitudes de otras
-- modalidades.
DO $$
DECLARE
    v_count bigint;
BEGIN
    SELECT COUNT(*) INTO v_count FROM rida.solicitud;
    IF v_count = 0 THEN
        PERFORM setval('rida.solicitud_id_solicitud_seq', 1, false);
    END IF;
END $$;

COMMIT;
