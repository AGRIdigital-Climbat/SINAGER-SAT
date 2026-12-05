import os
import hmac
from dotenv import load_dotenv
from fastapi import Depends, HTTPException, Security
from fastapi.security import APIKeyHeader

from ..dependencies import get_current_user
from .config import ENV_FILE

load_dotenv(ENV_FILE)

_API_AUTH_TOKEN = os.getenv("API_AUTH_TOKEN", "")

_token_bytes = b""
if _API_AUTH_TOKEN:
    _token_bytes = _API_AUTH_TOKEN.encode("utf-8")

# Esquema legado (X-API-Key). MotorIA usa JWT admin/superadmin en endpoints protegidos.
api_key_scheme = APIKeyHeader(
    name="X-API-Key",
    auto_error=False,
    description=(
        "Legado. Los endpoints protegidos de MotorIA usan JWT Bearer de "
        "administrador/superadmin (inicio de sesión existente)."
    ),
)


def _token_es_valido(x_api_key) -> bool:
    if not _token_bytes or not x_api_key:
        return False
    try:
        provided = x_api_key.encode("utf-8")
    except Exception:
        return False
    return hmac.compare_digest(provided, _token_bytes)


def _validar_token_api(x_api_key: str = Security(api_key_scheme)):
    """Dependency estricta: exige X-API-Key valido (tiempo constante)."""
    if not _token_bytes:
        raise HTTPException(
            status_code=500,
            detail="API_AUTH_TOKEN no configurado en el servidor.",
        )
    if not _token_es_valido(x_api_key):
        raise HTTPException(status_code=401, detail="Token invalido.")


ADMIN_ROLES_MOTORIA = (1, 2)  # 1=superadmin, 2=admin


def require_admin_motoria(usuario: dict = Depends(get_current_user)):
    """Escritura/admin MotorIA: solo JWT de rol administrador o superadmin."""
    if usuario.get("id_rol") not in ADMIN_ROLES_MOTORIA:
        raise HTTPException(
            status_code=403,
            detail="Solo administradores o superadministradores pueden realizar esta accion.",
        )
    return usuario
