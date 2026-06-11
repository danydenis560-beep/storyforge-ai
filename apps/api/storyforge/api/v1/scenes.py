"""Scene Director endpoints: breakdowns (async), scenes & shots CRUD."""

from __future__ import annotations

import uuid

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from storyforge.api.deps import check_project_access, get_current_user
from storyforge.api.v1.jobs import create_and_enqueue, enqueued_response
from storyforge.db.base import get_session
from storyforge.db.models import Episode, Scene, Shot, Story, User
from storyforge.schemas import JobEnqueued, SceneOut, ShotCreate, ShotOut

router = APIRouter()


async def _project_id_of_episode(session: AsyncSession, episode_id: uuid.UUID) -> uuid.UUID:
    row = await session.execute(
        select(Episode, Story.project_id)
        .join(Story, Episode.story_id == Story.id)
        .where(Episode.id == episode_id)
    )
    pair = row.first()
    if pair is None or pair[0].deleted_at is not None:
        raise HTTPException(status.HTTP_404_NOT_FOUND, "Episode not found")
    return pair[1]


async def load_scene_checked(
    session: AsyncSession, user: User, scene_id: uuid.UUID, min_role: str = "viewer"
) -> tuple[Scene, uuid.UUID]:
    """Returns (scene, project_id) after the access check — shared with prompts.py."""
    scene = await session.get(Scene, scene_id)
    if scene is None or scene.deleted_at is not None:
        raise HTTPException(status.HTTP_404_NOT_FOUND, "Scene not found")
    project_id = await _project_id_of_episode(session, scene.episode_id)
    await check_project_access(session, user, project_id, min_role)
    return scene, project_id


@router.post(
    "/episodes/{episode_id}/scenes/generate",
    response_model=JobEnqueued,
    status_code=status.HTTP_202_ACCEPTED,
)
async def generate_scene_breakdown(
    episode_id: uuid.UUID,
    user: User = Depends(get_current_user),
    session: AsyncSession = Depends(get_session),
) -> JobEnqueued:
    project_id = await _project_id_of_episode(session, episode_id)
    await check_project_access(session, user, project_id, "writer")
    job = await create_and_enqueue(
        session,
        project_id=project_id,
        user_id=user.id,
        kind="scene_breakdown",
        payload={"episode_id": str(episode_id)},
        task_name="storyforge.jobs.generate_scenes",
    )
    return enqueued_response(job)


@router.get("/episodes/{episode_id}/scenes", response_model=list[SceneOut])
async def list_scenes(
    episode_id: uuid.UUID,
    user: User = Depends(get_current_user),
    session: AsyncSession = Depends(get_session),
) -> list[Scene]:
    project_id = await _project_id_of_episode(session, episode_id)
    await check_project_access(session, user, project_id, "viewer")
    rows = await session.scalars(
        select(Scene)
        .where(Scene.episode_id == episode_id, Scene.deleted_at.is_(None))
        .order_by(Scene.number)
    )
    return list(rows)


@router.get("/scenes/{scene_id}", response_model=SceneOut)
async def get_scene(
    scene_id: uuid.UUID,
    user: User = Depends(get_current_user),
    session: AsyncSession = Depends(get_session),
) -> Scene:
    scene, _ = await load_scene_checked(session, user, scene_id)
    return scene


@router.get("/scenes/{scene_id}/shots", response_model=list[ShotOut])
async def list_shots(
    scene_id: uuid.UUID,
    user: User = Depends(get_current_user),
    session: AsyncSession = Depends(get_session),
) -> list[Shot]:
    await load_scene_checked(session, user, scene_id)
    rows = await session.scalars(
        select(Shot)
        .where(Shot.scene_id == scene_id, Shot.deleted_at.is_(None))
        .order_by(Shot.number)
    )
    return list(rows)


@router.post(
    "/scenes/{scene_id}/shots", response_model=ShotOut, status_code=status.HTTP_201_CREATED
)
async def create_shot(
    scene_id: uuid.UUID,
    payload: ShotCreate,
    user: User = Depends(get_current_user),
    session: AsyncSession = Depends(get_session),
) -> Shot:
    await load_scene_checked(session, user, scene_id, "writer")
    shot = Shot(scene_id=scene_id, **payload.model_dump())
    session.add(shot)
    await session.flush()
    return shot


@router.post(
    "/scenes/{scene_id}/shots/generate",
    response_model=JobEnqueued,
    status_code=status.HTTP_202_ACCEPTED,
)
async def generate_shots(
    scene_id: uuid.UUID,
    user: User = Depends(get_current_user),
    session: AsyncSession = Depends(get_session),
) -> JobEnqueued:
    _, project_id = await load_scene_checked(session, user, scene_id, "writer")
    job = await create_and_enqueue(
        session,
        project_id=project_id,
        user_id=user.id,
        kind="shots",
        payload={"scene_id": str(scene_id)},
        task_name="storyforge.jobs.generate_shots",
    )
    return enqueued_response(job)
