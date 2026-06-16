import os
from jose import jwt, JWTError
from ..core.config import get_settings
from ..models import User
from ..core.database import get_db_session

def decode_access_token(token: str) -> str:
    """Decode JWT and return the ``sub`` (user id) as string.
    Raises JWTError on invalid token.
    """
    settings = get_settings()
    payload = jwt.decode(token, settings.JWT_SECRET, algorithms=[settings.JWT_ALGORITHM])
    sub = payload.get("sub")
    if not sub:
        raise JWTError("Missing sub claim")
    return str(sub)

async def get_user_from_token(db, token: str) -> User:
    user_id = decode_access_token(token)
    user = db.query(User).filter(User.id == user_id).first()
    if not user:
        raise JWTError("User not found")
    return user
