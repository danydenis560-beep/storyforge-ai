"""Character Engine endpoints: CRUD, generate (async), sheet export.

Consistency rule (docs/19 M2): PATCHing appearance rebuilds the consistency
token deterministically — tokens are derived state, never edited directly.
"""

from __future__ import annotations

import uuid

from fastapi import APIRouter, Depends, HTTPException, status
from fastapi.responses import JSONResponse, PlainTextResponse, Response
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from storyforge.api.deps import check_project_access, get_current_user, require_project_access
from storyforge.api.v1.jobs import create_and_enqueue, enqueued_response
from storyforge.db.base import get_session
from storyforge.db.models import Character, Project, User
from storyforge.engines.character import AppearanceSpec, build_consistency_token
from storyforge.schemas import CharacterGenerateIn, CharacterOut, CharacterUpdate, JobEnqueued

router = APIRouter()


@router.post(
    "/projects/{project_id}/characters/generate",
    response_model=JobEnqueued,
    status_code=status.HTTP_202_ACCEPTED,
)
async def generate_characters(
    payload: CharacterGenerateIn,
    project: Project = Depends(require_project_access("writer")),
    user: User = Depends(get_current_user),
    session: AsyncSession = Depends(get_session),
) -> JobEnqueued:
    job = await create_and_enqueue(
        session,
        project_id=project.id,
        user_id=user.id,
        kind="characters",
        payload=payload.model_dump(mode="json"),
        task_name="storyforge.jobs.generate_characters",
    )
    return enqueued_response(job)


@router.get("/projects/{project_id}/characters", response_model=list[CharacterOut])
async def list_characters(
    project: Project = Depends(require_project_access("viewer")),
    session: AsyncSession = Depends(get_session),
) -> list[Character]:
    rows = await session.scalars(
        select(Character)
        .where(Character.project_id == project.id, Character.deleted_at.is_(None))
        .order_by(Character.created_at)
    )
    return list(rows)


async def _load_character(session: AsyncSession, user: User, character_id: uuid.UUID) -> Character:
    ch = await session.get(Character, character_id)
    if ch is None or ch.deleted_at is not None:
        raise HTTPException(status.HTTP_404_NOT_FOUND, "Character not found")
    await check_project_access(session, user, ch.project_id, "viewer")
    return ch


@router.get("/characters/{character_id}", response_model=CharacterOut)
async def get_character(
    character_id: uuid.UUID,
    user: User = Depends(get_current_user),
    session: AsyncSession = Depends(get_session),
) -> Character:
    return await _load_character(session, user, character_id)


@router.patch("/characters/{character_id}", response_model=CharacterOut)
async def update_character(
    character_id: uuid.UUID,
    payload: CharacterUpdate,
    user: User = Depends(get_current_user),
    session: AsyncSession = Depends(get_session),
) -> Character:
    ch = await _load_character(session, user, character_id)
    await check_project_access(session, user, ch.project_id, "writer")
    for field, value in payload.model_dump(exclude_unset=True).items():
        setattr(ch, field, value)
    if payload.appearance is not None:  # derived state: rebuild, never hand-edit
        ch.consistency_token = build_consistency_token(AppearanceSpec(**payload.appearance))
    return ch


@router.get("/characters/{character_id}/sheet")
async def character_sheet(
    character_id: uuid.UUID,
    format: str = "md",
    user: User = Depends(get_current_user),
    session: AsyncSession = Depends(get_session),
) -> Response:
    """Export a character sheet (md | json). PDF lands with the export center."""
    ch = await _load_character(session, user, character_id)
    if format == "json":
        return JSONResponse(CharacterOut.model_validate(ch).model_dump(mode="json"))
    if format != "md":
        raise HTTPException(status.HTTP_400_BAD_REQUEST, "format must be md or json")

    p, a, v = ch.personality or {}, ch.appearance or {}, ch.voice_profile or {}
    lines = [
        f"# {ch.name}",
        "",
        f"**Role:** {ch.role} · **Age:** {ch.age or '—'}",
        "",
        "## Background",
        ch.background or "—",
        "",
        "## Personality",
        f"- Traits: {', '.join(p.get('traits', [])) or '—'}",
        f"- Motivations: {', '.join(p.get('motivations', [])) or '—'}",
        f"- Fears: {', '.join(p.get('fears', [])) or '—'}",
        f"- Speech: {p.get('speech_style', '—')}",
        "",
        "## Appearance",
        *[f"- {k.replace('_', ' ').title()}: {val}" for k, val in a.items() if val],
        "",
        "## Voice",
        ", ".join(f"{k}: {val}" for k, val in v.items() if val) or "—",
        "",
        "## Consistency token",
        "```",
        ch.consistency_token or "(locked appearance fields required)",
        "```",
        "",
        "*Inject the consistency token verbatim into every image/video prompt.*",
    ]
    return PlainTextResponse("\n".join(lines), media_type="text/markdown")
