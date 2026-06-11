"""Story Engine endpoints: generate (async), read stories & episodes."""

from __future__ import annotations

import uuid

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from storyforge.api.deps import check_project_access, get_current_user, require_project_access
from storyforge.api.v1.jobs import create_and_enqueue, enqueued_response
from storyforge.db.base import get_session
from storyforge.db.models import Episode, Project, Story, User
from storyforge.schemas import EpisodeOut, JobEnqueued, StoryGenerateIn, StoryOut

router = APIRouter()


@router.post(
    "/projects/{project_id}/stories/generate",
    response_model=JobEnqueued,
    status_code=status.HTTP_202_ACCEPTED,
)
async def generate_story(
    payload: StoryGenerateIn,
    project: Project = Depends(require_project_access("writer")),
    user: User = Depends(get_current_user),
    session: AsyncSession = Depends(get_session),
) -> JobEnqueued:
    """Idea → full story draft (story + episode skeletons + character briefs).
    Runs in a worker; follow progress via the SSE events_url."""
    job = await create_and_enqueue(
        session,
        project_id=project.id,
        user_id=user.id,
        kind="story",
        payload=payload.model_dump(),
        task_name="storyforge.jobs.generate_story",
    )
    return enqueued_response(job)


@router.get("/projects/{project_id}/stories", response_model=list[StoryOut])
async def list_stories(
    project: Project = Depends(require_project_access("viewer")),
    session: AsyncSession = Depends(get_session),
) -> list[Story]:
    rows = await session.scalars(
        select(Story)
        .where(Story.project_id == project.id, Story.deleted_at.is_(None))
        .order_by(Story.created_at.desc())
    )
    return list(rows)


async def _load_story(session: AsyncSession, user: User, story_id: uuid.UUID) -> Story:
    story = await session.get(Story, story_id)
    if story is None or story.deleted_at is not None:
        raise HTTPException(status.HTTP_404_NOT_FOUND, "Story not found")
    await check_project_access(session, user, story.project_id, "viewer")
    return story


@router.get("/stories/{story_id}", response_model=StoryOut)
async def get_story(
    story_id: uuid.UUID,
    user: User = Depends(get_current_user),
    session: AsyncSession = Depends(get_session),
) -> Story:
    return await _load_story(session, user, story_id)


@router.get("/stories/{story_id}/episodes", response_model=list[EpisodeOut])
async def list_episodes(
    story_id: uuid.UUID,
    user: User = Depends(get_current_user),
    session: AsyncSession = Depends(get_session),
) -> list[Episode]:
    await _load_story(session, user, story_id)
    rows = await session.scalars(
        select(Episode)
        .where(Episode.story_id == story_id, Episode.deleted_at.is_(None))
        .order_by(Episode.number)
    )
    return list(rows)
