from fastapi import APIRouter, Depends, HTTPException, status, Header
from passlib.context import CryptContext
from pydantic import BaseModel, EmailStr, Field
import uuid
import jwt
from datetime import datetime, timedelta

from ...core.database import get_db, engine
from sqlalchemy import select, delete
from sqlalchemy.ext.asyncio import AsyncSession
from ...models import User, RefreshToken
from ...core.config import get_settings

router = APIRouter()

# Password hashing context
_pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")

# JWT helpers
_settings = get_settings()

def _create_access_token(data: dict, expires_delta: timedelta | None = None) -> str:
    to_encode = data.copy()
    expire = datetime.utcnow() + (expires_delta or timedelta(minutes=_settings.ACCESS_TOKEN_EXPIRE_MINUTES))
    to_encode.update({"exp": expire})
    encoded_jwt = jwt.encode(to_encode, _settings.SECRET_KEY, algorithm=_settings.ALGORITHM)
    return encoded_jwt

def _create_refresh_token(user_id: str) -> tuple[str, datetime]:
    token = str(uuid.uuid4())
    expire = datetime.utcnow() + timedelta(days=_settings.REFRESH_TOKEN_EXPIRE_DAYS)
    return token, expire

class RegisterRequest(BaseModel):
    email: EmailStr
    password: str = Field(..., min_length=6)
    role: str
    name: str

class LoginRequest(BaseModel):
    email: EmailStr
    password: str

def _make_token() -> str:
    return str(uuid.uuid4())

class RegisterResponse(BaseModel):
    id: str
    email: EmailStr
    role: str

class LoginResponse(BaseModel):
    id: str
    email: EmailStr
    role: str
    access_token: str
    refresh_token: str

class RefreshResponse(BaseModel):
    refresh_token: str

@router.post("/register", response_model=RegisterResponse, status_code=201)
async def register(payload: RegisterRequest, db: AsyncSession = Depends(get_db)):
    # Check for existing email
    result = await db.execute(select(User).where(User.email == payload.email))
    if result.scalar_one_or_none():
        raise HTTPException(status_code=409, detail="Email already exists")
    # Create user
    user = User(
        email=payload.email,
        hashed_password=_pwd_context.hash(payload.password),
        name=payload.name,
        role=payload.role,
    )
    db.add(user)
    await db.commit()
    await db.refresh(user)
    return RegisterResponse(id=user.id, email=user.email, role=user.role)

@router.post("/login", response_model=LoginResponse)
async def login(payload: LoginRequest, db: AsyncSession = Depends(get_db)):
    result = await db.execute(select(User).where(User.email == payload.email))
    user = result.scalar_one_or_none()
    if not user or not _pwd_context.verify(payload.password, user.hashed_password):
        raise HTTPException(status_code=401, detail="Invalid credentials")
    access_token = _create_access_token({"sub": user.id})
    refresh_token_str, expires_at = _create_refresh_token(user.id)
    # Store refresh token
    refresh_token = RefreshToken(token=refresh_token_str, user_id=user.id, expires_at=expires_at)
    db.add(refresh_token)
    await db.commit()
    return LoginResponse(
        id=user.id,
        email=user.email,
        role=user.role,
        access_token=access_token,
        refresh_token=refresh_token_str,
    )

@router.post("/refresh", response_model=RefreshResponse)
async def refresh(token: dict, db: AsyncSession = Depends(get_db)):
    old_token = token.get("refresh_token")
    if not old_token:
        raise HTTPException(status_code=400, detail="Refresh token required")
    result = await db.execute(select(RefreshToken).where(RefreshToken.token == old_token))
    old_rt = result.scalar_one_or_none()
    if not old_rt or old_rt.is_expired:
        raise HTTPException(status_code=401, detail="Invalid or expired refresh token")
    # Rotate token
    new_token_str, new_expires = _create_refresh_token(old_rt.user_id)
    new_rt = RefreshToken(token=new_token_str, user_id=old_rt.user_id, expires_at=new_expires)
    db.add(new_rt)
    db.delete(old_rt)
    await db.commit()
    return RefreshResponse(refresh_token=new_token_str)

@router.post("/logout")
async def logout(token: dict, db: AsyncSession = Depends(get_db)):
    rt = token.get("refresh_token")
    if rt:
        await db.execute(delete(RefreshToken).where(RefreshToken.token == rt))
        await db.commit()
    return {"detail": "logged out"}

async def get_current_user(authorization: str = Header(None), db: AsyncSession = Depends(get_db)):
    if not authorization or not authorization.startswith("Bearer "):
        raise HTTPException(status_code=401, detail="Missing token")
    token = authorization.removeprefix("Bearer ")
    try:
        payload = jwt.decode(token, _settings.SECRET_KEY, algorithms=[_settings.ALGORITHM])
        user_id: str = payload.get("sub")
        if not user_id:
            raise HTTPException(status_code=401, detail="Invalid token")
    except jwt.PyJWTError:
        raise HTTPException(status_code=401, detail="Invalid token")
    result = await db.execute(select(User).where(User.id == user_id))
    user = result.scalar_one_or_none()
    if not user:
        raise HTTPException(status_code=401, detail="User not found")
    return user

@router.get("/me")
async def me(user: User = Depends(get_current_user)):
    return {"id": user.id, "email": user.email, "role": user.role}

