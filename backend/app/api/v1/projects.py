from fastapi import APIRouter, Depends, HTTPException, Query, status
from uuid import UUID
from sqlalchemy.ext.asyncio import AsyncSession
from ..deps.auth import get_current_user
from ..deps.db import get_db
from ...schemas.project import (
    ProjectCreate,
    ProjectUpdate,
    ProjectResponse,
    ProjectStatusUpdate,
)
from ...services.project_service import (
    create_project,
    get_project,
    list_open_projects,
    list_my_projects,
    update_project,
    update_project_status,
    delete_project,
)

router = APIRouter(prefix="/projects", tags=["Projects"])


@router.get("/", response_model=list[ProjectResponse])
async def list_projects(
    tech_stack: str | None = Query(None),
    skills: list[UUID] | None = Query(None),
    duration_weeks_max: int | None = Query(None),
    budget_range: str | None = Query(None),
    page: int = Query(1, ge=1),
    per_page: int = Query(20, ge=1, le=100),
    sort_by: str = Query("created_at"),
    order: str = Query("desc"),
    db: AsyncSession = Depends(get_db),
):
    filters = {
        "tech_stack": tech_stack,
        "skills": skills,
        "duration_weeks_max": duration_weeks_max,
        "budget_range": budget_range,
    }
    projects, _ = await list_open_projects(db, filters, page, per_page, sort_by, order)
    return projects


@router.get("/my", response_model=list[ProjectResponse])
async def my_projects(
    status: str | None = Query(None),
    page: int = Query(1, ge=1),
    per_page: int = Query(20, ge=1, le=100),
    db: AsyncSession = Depends(get_db),
    current_user=Depends(get_current_user),
):
    projects, _ = await list_my_projects(db, current_user, status, page, per_page)
    return projects


@router.get("/{project_id}", response_model=ProjectResponse)
async def read_project(
    project_id: UUID,
    db: AsyncSession = Depends(get_db),
):
    try:
        return await get_project(db, project_id)
    except ValueError:
        raise HTTPException(status_code=404, detail="Project not found")


@router.post("/", response_model=ProjectResponse)
async def create_new_project(
    payload: ProjectCreate,
    db: AsyncSession = Depends(get_db),
    current_user=Depends(get_current_user),
):
    try:
        return await create_project(db, current_user, payload)
    except PermissionError as e:
        raise HTTPException(status_code=403, detail=str(e))
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))


@router.patch("/{project_id}", response_model=ProjectResponse)
async def update_existing_project(
    project_id: UUID,
    payload: ProjectUpdate,
    db: AsyncSession = Depends(get_db),
    current_user=Depends(get_current_user),
):
    try:
        return await update_project(db, current_user, project_id, payload)
    except PermissionError as e:
        raise HTTPException(status_code=403, detail=str(e))
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))


@router.patch("/{project_id}/status", response_model=ProjectResponse)
async def change_status(
    project_id: UUID,
    payload: ProjectStatusUpdate,
    db: AsyncSession = Depends(get_db),
    current_user=Depends(get_current_user),
):
    try:
        return await update_project_status(db, current_user, project_id, payload)
    except PermissionError as e:
        raise HTTPException(status_code=403, detail=str(e))
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))


@router.delete("/{project_id}", status_code=status.HTTP_204_NO_CONTENT)
async def remove_project(
    project_id: UUID,
    db: AsyncSession = Depends(get_db),
    current_user=Depends(get_current_user),
):
    try:
        await delete_project(db, current_user, project_id)
    except PermissionError as e:
        raise HTTPException(status_code=403, detail=str(e))
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))