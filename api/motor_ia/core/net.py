import os
import socket

_patched = False
_env_loaded = False


def _load_proxy_env():
    """Carga proxy desde /etc/environment si el proceso no lo tiene.

    systemd no importa /etc/environment por defecto; la API corre como servicio
    y necesita el proxy institucional para salir a proveedores externos.
    """
    global _env_loaded
    if _env_loaded:
        return
    _env_loaded = True
    keys = ("http_proxy", "https_proxy", "no_proxy", "HTTP_PROXY", "HTTPS_PROXY", "NO_PROXY")
    if any(os.getenv(k) for k in keys):
        return
    try:
        with open("/etc/environment", encoding="utf-8") as f:
            for line in f:
                line = line.strip()
                if not line or line.startswith("#") or "=" not in line:
                    continue
                k, v = line.split("=", 1)
                k = k.strip()
                v = v.strip().strip('"').strip("'")
                if k in keys and v:
                    os.environ.setdefault(k, v)
    except Exception:
        pass


def ensure_ipv4_preferred():
    """Prefiere IPv4 en resolucion DNS.

    Este servidor no tiene ruta IPv6 funcional; httpx/openai pueden intentar
    IPv6 primero y fallar con Network is unreachable. Se aplica una vez por
    proceso y conserva IPv6 como fallback si no hay registros A.
    """
    global _patched
    _load_proxy_env()
    if _patched:
        return
    orig = socket.getaddrinfo

    def _ipv4_preferred(*args, **kwargs):
        res = orig(*args, **kwargs)
        v4 = [r for r in res if r[0] == socket.AF_INET]
        return v4 or res

    socket.getaddrinfo = _ipv4_preferred
    _patched = True
