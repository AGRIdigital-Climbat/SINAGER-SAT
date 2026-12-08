#!/usr/bin/env python3
import argparse
import json
import os
import sys
from datetime import datetime, timezone

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from api.motor_ia.core.secrets import decrypt_secret
from api.motor_ia.core.llm import probar_conexion_proveedor
from api.motor_ia.db.queries import obtener_proveedores_internos, actualizar_estado_modelo_proveedor


def main():
    parser = argparse.ArgumentParser(description="Verifica proveedores LLM externos y actualiza estado_modelo.")
    parser.add_argument("--solo-caidos", action="store_true", help="Probar solo proveedores habilitados con estado_modelo=false")
    parser.add_argument("--json", action="store_true", help="Salida en JSON")
    args = parser.parse_args()

    proveedores = obtener_proveedores_internos()
    proveedores = [p for p in proveedores if p.get("estado_manual")]
    if args.solo_caidos:
        proveedores = [p for p in proveedores if not p.get("estado_modelo")]

    resultados = []
    for prov in proveedores:
        item = {
            "proveedor_id": prov["id"],
            "nombre": prov["nombre"],
            "modelo": prov["modelo_base"],
            "base_url": prov["base_url"],
            "estado_anterior": bool(prov.get("estado_modelo")),
        }
        try:
            apikey = decrypt_secret(prov.get("apikey"))
        except Exception as e:
            ok, error = False, f"No se pudo descifrar apikey: {type(e).__name__}"
            actualizar_estado_modelo_proveedor(prov["id"], False)
            item.update({"estado_modelo": ok, "error": error})
            resultados.append(item)
            if not args.json:
                print(f"[FAIL] id={prov['id']} nombre={prov['nombre']} modelo={prov['modelo_base']} error={error}")
            continue

        ok, error = probar_conexion_proveedor(prov["base_url"], apikey, prov["modelo_base"])
        actualizar_estado_modelo_proveedor(prov["id"], ok)
        item.update({"estado_modelo": ok, "error": error})
        resultados.append(item)
        if not args.json:
            estado = "OK" if ok else "FAIL"
            extra = f" error={error}" if error else ""
            print(f"[{estado}] id={prov['id']} nombre={prov['nombre']} modelo={prov['modelo_base']}{extra}")

    resumen = {
        "fecha": datetime.now(timezone.utc).isoformat(),
        "total": len(resultados),
        "ok": sum(1 for r in resultados if r["estado_modelo"]),
        "fallidos": sum(1 for r in resultados if not r["estado_modelo"]),
        "resultados": resultados,
    }
    if args.json:
        print(json.dumps(resumen, ensure_ascii=False))
    else:
        print(f"RESUMEN total={resumen['total']} ok={resumen['ok']} fallidos={resumen['fallidos']}")
    return 0


if __name__ == "__main__":
    try:
        raise SystemExit(main())
    except Exception as e:
        print(f"ERROR_FATAL: {type(e).__name__}: {e}", file=sys.stderr)
        raise SystemExit(2)
