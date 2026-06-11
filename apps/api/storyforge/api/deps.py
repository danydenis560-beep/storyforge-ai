"""Auth & access-control dependencies (docs/08 §5).

Tenancy rule: every access path resolves through `check_project_access` — handlers
never roll their own membership filters.
"""

from __future__ import annotations

import uuid

import jwt as pyjwt
from fastapi import Depends, HTTPException, Request, status
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from storyforge.core.security import ACCESS_KIND, decode_token
from storyforge.db.base import get_session
from storyforge.db.models import Project, ProjectMember, TeamMember, User

ROLE_ORDER: dict[str, int] = {
    "viewer": 0,
    "reviewer": 1,
    "artist": 2,
    "writer": 2,
    "editor": 3,
    "admin": 4,
    "owner": 5,
}


def _bearer_token(request: Request) -> str:
    auth = request.headers.get("Authorization", "")
    scheme, _, token = auth.partition(" ")
    if scheme.lower() != "bearer" or not token:
        raise HTTPException(status.HTTP_401_UNAUTHORIZED, "Missing bearer token")
    return token


async def get_current_user(request: Request, session: AsyncSession = Depends(get_session)) -> User:
    token = _bearer_token(request)
    try:
        payload = decode_token(token, ACCESS_KIND)
    except pyjwt.PyJWTError as exc:
        raise HTTPException(status.HTTP_401_UNAUTHORIZED, "Invalid or expired token") from exc
    user = await session.get(User, uuid.UUID(payload["sub"]))
    if user is None or not user.is_active:
        raise HTTPException(status.HTTP_401_UNAUTHORIZED, "Unknown user")
    return user


async def resolve_role(session: AsyncSession, user: User, project: Project) -> str | None:
    """owner > explicit project membership > team membership > None."""
    if project.owner_id == user.id:
        return "owner"
    pm = await session.scalar(
        select(ProjectMember.role).where(
            ProjectMember.project_id == project.id, ProjectMember.user_id == user.id
        )
    )
    if pm:
        return pm
    if project.team_id is not None:
        tm = await session.scalar(
            select(TeamMember.role).where(
                TeamMember.team_id == project.team_id, TeamMember.user_id == user.id
            )
        )
        if tm:
            return tm
    return None


async def check_project_access(
    session: AsyncSession, user: User, project_id: uuid.UUID, min_role: str = "viewer"
) -> Project:
    """Plain helper for nested resources (scene→episode→story→project paths)."""
    project = await session.get(Project, project_id)
    if project is None or project.deleted_at is not None:
        # 404 (not 403) for unknown AND unauthorized: don't leak existence.
        raise HTTPException(status.HTTP_404_NOT_FOUND, "Project not found")
    role = await resolve_role(session, user, project)
    if role is None or ROLE_ORDER[role] < ROLE_ORDER[min_role]:
        raise HTTPException(status.HTTP_404_NOT_FOUND, "Project not found")
    return project


def require_project_access(min_role: str = "viewer"):
    """Dependency factory for routes shaped /projects/{project_id}/…"""

    async def dep(
        project_id: uuid.UUID,
        user: User = Depends(get_current_user),
        session: AsyncSession = Depends(get_session),
    ) -> Project:
        return await check_project_access(session, user, project_id, min_role)

    return dep
