from typing import List, Optional, Tuple
from uuid import UUID

from sqlalchemy.orm import Session

from ..models.project import Project
from ..models.project import Application
from ..models.profile import OwnerProfile
from app.schemas.project import (
    ProjectCreate,
    ProjectUpdate,
    ProjectResponse,
    ProjectStatusUpdate,
    SkillItem,
    OwnerProfileResponse,
)
from ..repositories.project_repository import (
    create as repo_create,
    get_by_id as repo_get_by_id,
    get_by_owner as repo_get_by_owner,
    get_open_projects as repo_get_open_projects,
    update as repo_update,
    delete as repo_delete,
    get_applications_count as repo_get_applications_count,
)

# Helper to map ORM Project to response schema
def _to_response(db: Session, project: Project) -> ProjectResponse:
    owner = project.owner_profile
    owner_resp = OwnerProfileResponse(id=owner.id, full_name=getattr(owner, "full_name", None))
    # Resolve required_skills to SkillItem list
    from ..models.skill import Skill
    skill_items: List[SkillItem] = []
    for sid in project.required_skills:
        skill = db.query(Skill).filter(Skill.id == UUID(sid)).first()
        if skill:
            skill_items.append(SkillItem(id=skill.id, name=skill.name))
    return ProjectResponse(
        id=project.id,
        owner_id=project.owner_id,
        owner=owner_resp,
        title=project.title,
        description=project.description,
        status=project.status,
        tech_stack=project.tech_stack,
        required_skills=skill_items,
        team_size=project.team_size,
        duration_weeks=project.duration_weeks,
        budget_range=project.budget_range,
        deadline=project.deadline,
        applications_count=repo_get_applications_count(db, project.id),
        created_at=project.created_at,
        updated_at=project.updated_at,
    )

def create_project(db: Session, current_user, data: ProjectCreate) -> ProjectResponse:
    if getattr(current_user, "role", None) != "OWNER":
        raise PermissionError("Only owners can create projects")
    # Validate skill IDs exist
    from ..models.skill import Skill
    skill_ids = [str(s) for s in data.required_skills]
    existing = db.query(Skill.id).filter(Skill.id.in_(skill_ids)).all()
    if len(existing) != len(skill_ids):
        raise ValueError("One or more required skill IDs are invalid")
    proj = repo_create(db, current_user.id, data)
    return _to_response(db, proj)

def get_project(db: Session, project_id: UUID, current_user: Optional[object] = None) -> ProjectResponse:
    proj = repo_get_by_id(db, project_id)
    if not proj:
        raise ValueError("Project not found")
    return _to_response(db, proj)

def list_open_projects(
    db: Session,
    filters: dict,
    page: int = 1,
    per_page: int = 20,
    sort_by: str = "created_at",
    order: str = "desc",
) -> Tuple[List[ProjectResponse], int]:
    projects, total = repo_get_open_projects(db, filters, page, per_page, sort_by, order)
    return [_to_response(db, p) for p in projects], total

def list_my_projects(
    db: Session,
    current_user,
    status: Optional[str] = None,
    page: int = 1,
    per_page: int = 20,
) -> Tuple[List[ProjectResponse], int]:
    projects, total = repo_get_by_owner(db, current_user.id, status, page, per_page)
    return [_to_response(db, p) for p in projects], total

def _validate_status_transition(current: str, new: str, db: Session, project_id: UUID) -> None:
    allowed = {
        "DRAFT": {"OPEN", "CANCELLED"},
        "OPEN": {"IN_PROGRESS", "CANCELLED"},
        "IN_PROGRESS": {"COMPLETED", "CANCELLED"},
    }
    if new == current:
        return
    if current not in allowed or new not in allowed[current]:
        raise ValueError(f"Invalid status transition from {current} to {new}. Allowed: {allowed.get(current, set())}")
    if current == "OPEN" and new == "IN_PROGRESS":
        count = (
            db.query(Application)
            .filter(Application.project_id == project_id, Application.status == "ACCEPTED")
            .count()
        )
        if count < 1:
            raise ValueError("Cannot move to IN_PROGRESS without any ACCEPTED application")

def update_project(db: Session, current_user, project_id: UUID, data: ProjectUpdate) -> ProjectResponse:
    proj = repo_get_by_id(db, project_id)
    if not proj:
        raise ValueError("Project not found")
    if proj.owner_id != current_user.id:
        raise PermissionError("Only the project owner can update the project")
    if data.required_skills is not None:
        from ..models.skill import Skill
        skill_ids = [str(s) for s in data.required_skills]
        existing = db.query(Skill.id).filter(Skill.id.in_(skill_ids)).all()
        if len(existing) != len(skill_ids):
            raise ValueError("One or more required skill IDs are invalid")
    updated = repo_update(db, project_id, **data.model_dump(exclude_unset=True))
    return _to_response(db, updated)

def update_project_status(db: Session, current_user, project_id: UUID, data: ProjectStatusUpdate) -> ProjectResponse:
    proj = repo_get_by_id(db, project_id)
    if not proj:
        raise ValueError("Project not found")
    if proj.owner_id != current_user.id:
        raise PermissionError("Only the project owner can change status")
    _validate_status_transition(proj.status, data.status, db, project_id)
    updated = repo_update(db, project_id, status=data.status)
    # On COMPLETED, recalculate trust scores – placeholder call
    if data.status == "COMPLETED":
        from ..services.rating_service import recalculate_trust_score  # noqa: F401
    return _to_response(db, updated)

def delete_project(db: Session, current_user, project_id: UUID) -> None:
    proj = repo_get_by_id(db, project_id)
    if not proj:
        raise ValueError("Project not found")
    if proj.owner_id != current_user.id:
        raise PermissionError("Only the project owner can delete the project")
    if proj.status != "DRAFT":
        raise ValueError("Only DRAFT projects can be deleted")
    repo_delete(db, project_id)
