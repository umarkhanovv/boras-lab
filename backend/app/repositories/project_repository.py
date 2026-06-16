from typing import List, Optional, Tuple
from uuid import UUID

from sqlalchemy.orm import Session, joinedload

from ..models.project import Project
from ..models.profile import OwnerProfile


def create(db: Session, owner_id: UUID, data) -> Project:
    proj = Project(
        owner_id=owner_id,
        title=data.title,
        description=data.description,
        tech_stack=data.tech_stack,
        required_skills=[str(s) for s in data.required_skills],
        team_size=data.team_size,
        duration_weeks=data.duration_weeks,
        budget_range=data.budget_range,
        deadline=data.deadline,
        status="DRAFT",
    )
    db.add(proj)
    db.commit()
    db.refresh(proj)
    return proj


def get_by_id(db: Session, project_id: UUID) -> Optional[Project]:
    return (
        db.query(Project)
        .options(joinedload(Project.owner_profile))
        .filter(Project.id == project_id)
        .first()
    )


def get_by_owner(db: Session, owner_id: UUID, status: Optional[str] = None, page: int = 1, per_page: int = 20) -> Tuple[List[Project], int]:
    query = db.query(Project).filter(Project.owner_id == owner_id)
    if status:
        query = query.filter(Project.status == status)
    total = query.count()
    items = (
        query.order_by(Project.created_at.desc())
        .offset((page - 1) * per_page)
        .limit(per_page)
        .all()
    )
    return items, total


def get_open_projects(
    db: Session,
    filters: dict,
    page: int = 1,
    per_page: int = 20,
    sort_by: str = "created_at",
    order: str = "desc",
) -> Tuple[List[Project], int]:
    query = db.query(Project).filter(Project.status == "OPEN")
    if skills := filters.get("skills"):
        query = query.filter(Project.required_skills.overlap([str(s) for s in skills]))
    if tech := filters.get("tech_stack"):
        query = query.filter(Project.tech_stack.contains([tech]))
    if max_weeks := filters.get("duration_weeks_max"):
        query = query.filter(Project.duration_weeks <= max_weeks)
    if budget := filters.get("budget_range"):
        query = query.filter(Project.budget_range == budget)
    total = query.count()
    sort_col = getattr(Project, sort_by, Project.created_at)
    if order.lower() == "desc":
        sort_col = sort_col.desc()
    else:
        sort_col = sort_col.asc()
    items = (
        query.order_by(sort_col)
        .offset((page - 1) * per_page)
        .limit(per_page)
        .all()
    )
    return items, total


def update(db: Session, project_id: UUID, **kwargs) -> Project:
    proj = db.query(Project).filter(Project.id == project_id).first()
    if not proj:
        raise ValueError("Project not found")
    for key, value in kwargs.items():
        if hasattr(proj, key) and value is not None:
            setattr(proj, key, value)
    db.commit()
    db.refresh(proj)
    return proj


def delete(db: Session, project_id: UUID) -> None:
    proj = db.query(Project).filter(Project.id == project_id).first()
    if not proj:
        raise ValueError("Project not found")
    if proj.status != "DRAFT":
        raise ValueError("Only DRAFT projects can be deleted")
    db.delete(proj)
    db.commit()


def get_team_members(db: Session, project_id: UUID) -> List[OwnerProfile]:
    from ..models.project_member import ProjectMember
    return (
        db.query(OwnerProfile)
        .join(ProjectMember, ProjectMember.student_id == OwnerProfile.id)
        .filter(ProjectMember.project_id == project_id)
        .all()
    )


def add_member(db: Session, project_id: UUID, student_id: UUID, role: str = "Member") -> None:
    from ..models.project_member import ProjectMember
    member = ProjectMember(project_id=project_id, student_id=student_id, role=role)
    db.add(member)
    db.commit()


def get_applications_count(db: Session, project_id: UUID) -> int:
    from ..models.application import Application
    return db.query(Application).filter(Application.project_id == project_id).count()
