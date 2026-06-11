"""Projects CRUD (soft delete, owner/team scoped)."""

from __future__ import annotations

from datetime import UTC, datetime

from fastapi import APIRouter, Depends, status
from sqlalchemy import or_, select
from sqlalchemy.ext.asyncio import AsyncSession

from storyforge.api.deps import get_current_user, require_project_access
from storyforge.db.base import get_session
from storyforge.db.models import Project, ProjectMember, TeamMember, User
from storyforge.schemas import ProjectCreate, ProjectOut, ProjectUpdate

router = APIRouter()


@router.get("/projects", response_model=list[ProjectOut])
async def list_projects(
    user: User = Depends(get_current_user),
    session: AsyncSession = Depends(get_session),
) -> list[Project]:
    """Everything the user can see: owned, directly shared, or via team."""
    team_ids = select(TeamMember.team_id).where(TeamMember.user_id == user.id)
    shared_ids = select(ProjectMember.project_id).where(ProjectMember.user_id == user.id)
    rows = await session.scalars(
        select(Project)
        .where(
            Project.deleted_at.is_(None),
            or_(
                Project.owner_id == user.id,
                Project.team_id.in_(team_ids),
                Project.id.in_(shared_ids),
            ),
        )
        .order_by(Project.updated_at.desc())
        .limit(100)
    )
    return list(rows)


@router.post("/projects", response_model=ProjectOut, status_code=status.HTTP_201_CREATED)
async def create_project(
    payload: ProjectCreate,
    user: User = Depends(get_current_user),
    session: AsyncSession = Depends(get_session),
) -> Project:
    project = Project(owner_id=user.id, **payload.model_dump())
    session.add(project)
    await session.flush()
    return project


@router.get("/projects/{project_id}", response_model=ProjectOut)
async def get_project(project: Project = Depends(require_project_access("viewer"))) -> Project:
    return project


@router.patch("/projects/{project_id}", response_model=ProjectOut)
async def update_project(
    payload: ProjectUpdate,
    project: Project = Depends(require_project_access("editor")),
) -> Project:
    for field, value in payload.model_dump(exclude_unset=True).items():
        setattr(project, field, value)
    return project


@router.delete("/projects/{project_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_project(
    project: Project = Depends(require_project_access("owner")),
) -> None:
    project.deleted_at = datetime.now(UTC).replace(tzinfo=None)


@router.get("/projects/{project_id}/settings")
async def get_settings_blob(
    project: Project = Depends(require_project_access("viewer")),
) -> dict:
    return project.settings


@router.put("/projects/{project_id}/settings")
async def put_settings_blob(
    settings: dict,
    project: Project = Depends(require_project_access("editor")),
) -> dict:
    project.settings = settings
    return project.settings
