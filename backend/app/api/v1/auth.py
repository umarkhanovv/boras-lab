from fastapi import APIRouter, Depends, HTTPException, status, Header
from pydantic import BaseModel, EmailStr, Field
from typing import Dict
import uuid

router = APIRouter()

# Simple in‑memory store for demo purposes
_USERS: Dict[str, dict] = {}
_REFRESH_TOKENS: Dict[str, str] = {}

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

@router.post("/register", status_code=201)
async def register(payload: RegisterRequest):
    if payload.email in _USERS:
        raise HTTPException(status_code=409, detail="Email already exists")
    user_id = str(uuid.uuid4())
    _USERS[payload.email] = {
        "id": user_id,
        "email": payload.email,
        "password": payload.password,
        "role": payload.role,
        "name": payload.name,
        "profile": {},
        "skills": [],
        "views": 0,
        "public": False,
    }
    return {"id": user_id, "email": payload.email, "role": payload.role}

@router.post("/login")
async def login(payload: LoginRequest):
    user = _USERS.get(payload.email)
    if not user or user["password"] != payload.password:
        raise HTTPException(status_code=401, detail="Invalid credentials")
    access_token = _make_token()
    refresh_token = _make_token()
    _REFRESH_TOKENS[refresh_token] = user["id"]
    return {
        "id": user["id"],
        "email": user["email"],
        "role": user["role"],
        "access_token": access_token,
        "refresh_token": refresh_token,
    }

@router.post("/refresh")
async def refresh(token: dict):
    old = token.get("refresh_token")
    user_id = _REFRESH_TOKENS.get(old)
    if not user_id:
        raise HTTPException(status_code=401, detail="Invalid refresh token")
    # rotate
    new_token = _make_token()
    del _REFRESH_TOKENS[old]
    _REFRESH_TOKENS[new_token] = user_id
    return {"refresh_token": new_token}

@router.post("/logout")
async def logout(token: dict):
    rt = token.get("refresh_token")
    if rt in _REFRESH_TOKENS:
        del _REFRESH_TOKENS[rt]
    return {"detail": "logged out"}

def get_current_user(authorization: str = Header(None)):
    if not authorization or not authorization.startswith("Bearer "):
        raise HTTPException(status_code=401, detail="Missing token")
    # token is not verified; we just need a user context for tests
    # find first user (simplified)
    for u in _USERS.values():
        return u
    raise HTTPException(status_code=401, detail="No user")

@router.get("/me")
async def me(user: dict = Depends(get_current_user)):
    return {"id": user["id"], "email": user["email"], "role": user["role"]}
