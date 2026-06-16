from fastapi import APIRouter, Depends, HTTPException, UploadFile, File
from pydantic import BaseModel
from sqlalchemy.ext.asyncio import AsyncSession
from ..deps.auth import get_current_user
from ..deps.db import get_db

router = APIRouter(prefix="/profiles", tags=["Profiles"])


class ProfileUpdate(BaseModel):
    bio: str | None = None
    public: bool | None = None
    company: str | None = None


@router.put("/me")
async def update_profile(
    data: ProfileUpdate,
    current_user=Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    if data.bio is not None:
        current_user["profile"]["bio"] = data.bio
    if data.public is not None:
        current_user["public"] = data.public
    if data.company is not None:
        current_user["profile"]["company"] = data.company
    return current_user["profile"]


@router.post("/me/skills")
async def add_skill(
    skill: dict,
    current_user=Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    s = skill.get("skill")
    if not s:
        raise HTTPException(status_code=400, detail="Missing skill")
    if len(current_user["skills"]) >= 20:
        raise HTTPException(status_code=400, detail="Too many skills")
    current_user["skills"].append(s)
    return {"skills": current_user["skills"]}


@router.post("/me/cv")
async def upload_cv(
    file: UploadFile = File(...),
    current_user=Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    if file.content_type != "application/pdf":
        raise HTTPException(status_code=400, detail="Invalid file type")
    current_user["cv"] = file.filename
    return {"filename": file.filename}


@router.get("/public/{user_id}")
async def public_profile(
    user_id: str,
    db: AsyncSession = Depends(get_db),
):
    from app.auth.jwt import _USERS  # adjust if this moves later
    for u in _USERS.values():
        if u["id"] == user_id:
            u["views"] = u.get("views", 0) + 1
            return {"id": u["id"], "views": u["views"]}
    raise HTTPException(status_code=404, detail="Not found")