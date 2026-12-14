import base64
import hashlib
import hmac
import json
import os
import time
from fastapi import HTTPException

DEFAULT_DEV_SECRET = "researchflow-demo-secret-change-in-production"
TOKEN_TTL_SECONDS = int(os.getenv("AUTH_TOKEN_TTL_SECONDS", "86400"))


def _get_secret_key() -> str:
    return os.getenv("AUTH_SECRET_KEY", DEFAULT_DEV_SECRET)


def _hash_password(password: str, salt: str) -> str:
    digest = hashlib.pbkdf2_hmac(
        "sha256",
        password.encode("utf-8"),
        salt.encode("utf-8"),
        100_000,
    )
    return digest.hex()


def verify_password(plain_password: str, salt: str, password_hash: str) -> bool:
    candidate = _hash_password(plain_password, salt)
    return hmac.compare_digest(candidate, password_hash)


USERS = {
    "admin": {
        "salt": "rf_admin_salt",
        "password_hash": _hash_password("admin123", "rf_admin_salt"),
        "role": "admin",
    },
    "analyst": {
        "salt": "rf_analyst_salt",
        "password_hash": _hash_password("analyst123", "rf_analyst_salt"),
        "role": "analyst",
    },
    "viewer": {
        "salt": "rf_viewer_salt",
        "password_hash": _hash_password("viewer123", "rf_viewer_salt"),
        "role": "viewer",
    },
}


def _b64url_encode(data: bytes) -> str:
    return base64.urlsafe_b64encode(data).rstrip(b"=").decode("ascii")


def _b64url_decode(text: str) -> bytes:
    padding = "=" * (-len(text) % 4)
    return base64.urlsafe_b64decode(text + padding)


def create_access_token(
    username: str,
    role: str,
    ttl_seconds: int | None = None,
) -> str:
    ttl = TOKEN_TTL_SECONDS if ttl_seconds is None else ttl_seconds
    payload = {
        "sub": username,
        "role": role,
        "exp": int(time.time()) + ttl,
    }
    payload_b64 = _b64url_encode(
        json.dumps(payload, separators=(",", ":"), sort_keys=True).encode("utf-8")
    )
    signature = hmac.new(
        _get_secret_key().encode("utf-8"),
        payload_b64.encode("ascii"),
        hashlib.sha256,
    ).digest()
    return f"{payload_b64}.{_b64url_encode(signature)}"


def verify_access_token(token: str) -> dict:
    clean_token = (token or "").strip()
    if not clean_token or "." not in clean_token:
        raise HTTPException(status_code=401, detail="Invalid authentication token")

    payload_b64, sig_b64 = clean_token.split(".", 1)
    if not payload_b64 or not sig_b64:
        raise HTTPException(status_code=401, detail="Invalid authentication token")

    expected_sig = hmac.new(
        _get_secret_key().encode("utf-8"),
        payload_b64.encode("ascii"),
        hashlib.sha256,
    ).digest()
    if not hmac.compare_digest(_b64url_encode(expected_sig), sig_b64):
        raise HTTPException(
            status_code=401,
            detail="Invalid authentication token signature",
        )

    try:
        payload = json.loads(_b64url_decode(payload_b64).decode("utf-8"))
    except (ValueError, json.JSONDecodeError) as exc:
        raise HTTPException(
            status_code=401,
            detail="Malformed authentication token",
        ) from exc

    if not isinstance(payload, dict):
        raise HTTPException(status_code=401, detail="Malformed authentication token")

    exp = payload.get("exp")
    if not isinstance(exp, (int, float)) or exp <= time.time():
        raise HTTPException(status_code=401, detail="Authentication token expired")

    username = payload.get("sub", "")
    role = payload.get("role", "")
    user_record = USERS.get(username)
    if (
        not isinstance(username, str)
        or not user_record
        or role not in ("admin", "analyst", "viewer")
        or user_record["role"] != role
    ):
        raise HTTPException(status_code=401, detail="Invalid token claims")

    return {"username": username, "role": role}


def login_user(username: str, password: str) -> dict:
    clean_username = (username or "").strip()
    user = USERS.get(clean_username)

    if not user or not verify_password(password or "", user["salt"], user["password_hash"]):
        raise HTTPException(
            status_code=401,
            detail="Invalid username or password",
        )

    return {
        "username": clean_username,
        "role": user["role"],
        "token": create_access_token(clean_username, user["role"]),
    }


def resolve_identity(
    allowed_roles,
    authorization: str = "",
) -> tuple[str, str]:
    """Authenticate via signed Authorization: Bearer <token> and enforce RBAC."""
    auth_header = (authorization or "").strip()
    if not auth_header:
        raise HTTPException(
            status_code=401,
            detail="Authentication required: missing Bearer token",
        )

    parts = auth_header.split(" ", 1)
    if len(parts) != 2 or parts[0].lower() != "bearer" or not parts[1].strip():
        raise HTTPException(
            status_code=401,
            detail="Invalid Authorization header; expected Bearer token",
        )

    claims = verify_access_token(parts[1])
    role = claims["role"]
    username = claims["username"]

    if role not in allowed_roles:
        raise HTTPException(
            status_code=403,
            detail="Forbidden: insufficient permissions",
        )

    return username, role
