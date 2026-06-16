"""Authentication utilities for BORAS Lab.

* Password hashing – bcrypt with a configurable work factor (12 rounds).
* JWT handling – creation of access and refresh tokens, decoding, and validation.

Both token types embed the same minimal payload:

```
{
    "sub": <user id as string>,
    "role": <user.role>,
    "type": "access" | "refresh",
    "jti": <random uuid4 string>,
    "exp": <epoch seconds>
}
```

The `decode_token` helper raises an ``HTTPException`` with status code 401 when the
token is invalid or expired.  The function is deliberately small – higher‑level
logic such as storing the refresh token JTI in Redis lives in the dependency
layer or services.
"""

from __future__ import annotations

import uuid
from datetime import datetime, timedelta
from typing import Any, Dict

import bcrypt
import jwt
from fastapi import HTTPException, status

from .config import get_settings


# ---------------------------------------------------------------------------
# Password helpers
# ---------------------------------------------------------------------------
def hash_password(plain: str) -> str:
    """Hash a plain‑text password using bcrypt (12 rounds).

    ``bcrypt`` returns a ``bytes`` object; we store the UTF‑8 decoded string in the
    database.
    """
    if not isinstance(plain, str):
        raise TypeError("Password must be a string")
    hashed = bcrypt.hashpw(plain.encode("utf-8"), bcrypt.gensalt(rounds=12))
    return hashed.decode("utf-8")


def verify_password(plain: str, hashed: str) -> bool:
    """Verify a plain‑text password against a stored bcrypt hash.
    """
    try:
        return bcrypt.checkpw(plain.encode("utf-8"), hashed.encode("utf-8"))
    except Exception:  # pragma: no cover – defensive
        return False


# ---------------------------------------------------------------------------
# JWT helpers
# ---------------------------------------------------------------------------
def _build_payload(user_id: str, role: str, token_type: str, expires_delta: timedelta) -> Dict[str, Any]:
    now = datetime.utcnow()
    exp = now + expires_delta
    return {
        "sub": user_id,
        "role": role,
        "type": token_type,
        "jti": str(uuid.uuid4()),
        "iat": now,
        "exp": exp,
    }


def create_access_token(data: Dict[str, Any]) -> str:
    """Create a short‑lived access token.

    ``data`` must contain ``sub`` (user id) and ``role``.  The function adds the
    required fields ``type`` and ``jti`` and signs the token with the secret key.
    """
    settings = get_settings()
    expires = timedelta(minutes=settings.ACCESS_TOKEN_EXPIRE_MINUTES)
    payload = _build_payload(data["sub"], data["role"], "access", expires)
    token = jwt.encode(payload, settings.SECRET_KEY, algorithm=settings.ALGORITHM)
    return token


def create_refresh_token(data: Dict[str, Any]) -> str:
    """Create a long‑lived refresh token.

    The payload is the same as for access tokens but ``type`` is ``refresh`` and
    the expiration uses ``REFRESH_TOKEN_EXPIRE_DAYS``.
    """
    settings = get_settings()
    expires = timedelta(days=settings.REFRESH_TOKEN_EXPIRE_DAYS)
    payload = _build_payload(data["sub"], data["role"], "refresh", expires)
    token = jwt.encode(payload, settings.SECRET_KEY, algorithm=settings.ALGORITHM)
    return token


def decode_token(token: str) -> Dict[str, Any]:
    """Decode a JWT and verify its signature and expiry.

    Returns the full payload dictionary.  If verification fails, an ``HTTPException``
    with status code 401 is raised – callers can catch this in FastAPI dependency
    functions.
    """
    settings = get_settings()
    try:
        payload = jwt.decode(token, settings.SECRET_KEY, algorithms=[settings.ALGORITHM])
    except jwt.ExpiredSignatureError as exc:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Token expired") from exc
    except jwt.InvalidTokenError as exc:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Invalid token") from exc
    return payload
