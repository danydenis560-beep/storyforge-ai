"""Prompt Engine endpoints — synchronous, deterministic compilation (docs/04 §5c).

The pipeline's payoff: graph → PromptIR → platform dialects, with consistency
tokens injected verbatim from the bible.
"""

from __future__ import annotations

import uuid

from fastapi import APIRouter, Depends, HTTPException, status
from pydantic import ValidationError
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from storyforge.api.deps import get_current_user, require_project_access
from storyforge.api.v1.scenes import load_scene_checked
from storyforge.db.base import get_session
from storyforge.db.models import Character, Project, Prompt, Shot, User, WorldEntity
from storyforge.engines.scene import ShotPlan, build_prompt_ir
from storyforge.promptir import PromptIR, get_compiler, list_profiles
from storyforge.promptir.platforms import __all__ as _ensure_registered  # noqa: F401
from storyforge.schemas import (
    CompiledPromptOut,
    CompileSceneIn,
    CompileSceneOut,
    RawIRCompileIn,
)

router = APIRouter()


@router.get("/promptir/platforms")
async def platform_profiles() -> list[dict]:
    """Public: capability profiles of every registered compiler."""
    return [p.model_dump() for p in list_profiles()]


@router.post("/promptir/compile", response_model=list[CompiledPromptOut])
async def compile_raw_ir(payload: RawIRCompileIn) -> list[CompiledPromptOut]:
    """Public dev tool: bring-your-own PromptIR JSON → compiled prompts."""
    try:
        ir = PromptIR.model_validate(payload.ir)
    except ValidationError as exc:
        raise HTTPException(status.HTTP_422_UNPROCESSABLE_ENTITY, f"invalid IR: {exc}") from exc
    out: list[CompiledPromptOut] = []
    for platform in payload.platforms:
        try:
            compiled = get_compiler(platform).compile(ir)
        except KeyError as exc:
            raise HTTPException(status.HTTP_400_BAD_REQUEST, str(exc)) from exc
        out.append(
            CompiledPromptOut(
                platform=compiled.platform,
                kind=compiled.kind,
                content=compiled.text,
                params=compiled.params,
                warnings=compiled.warnings,
                compiler_version=compiled.compiler_version,
            )
        )
    return out


@router.post("/scenes/{scene_id}/prompts/compile", response_model=CompileSceneOut)
async def compile_scene(
    scene_id: uuid.UUID,
    payload: CompileSceneIn,
    user: User = Depends(get_current_user),
    session: AsyncSession = Depends(get_session),
) -> CompileSceneOut:
    scene, project_id = await load_scene_checked(session, user, scene_id, "writer")

    # Validate platforms before doing any work.
    try:
        compilers = [get_compiler(p) for p in payload.platforms]
    except KeyError as exc:
        raise HTTPException(status.HTTP_400_BAD_REQUEST, str(exc)) from exc

    shots = list(
        await session.scalars(
            select(Shot)
            .where(Shot.scene_id == scene_id, Shot.deleted_at.is_(None))
            .order_by(Shot.number)
        )
    )
    if not shots:
        raise HTTPException(status.HTTP_409_CONFLICT, "Scene has no shots — generate shots first")

    # Bible lookups: cast consistency tokens (verbatim) + location visual token.
    cast: list[tuple[str, str]] = []
    if scene.character_ids:
        chars = await session.scalars(
            select(Character).where(Character.id.in_(scene.character_ids))
        )
        cast = [(c.name, c.consistency_token) for c in chars if c.deleted_at is None]
    location_token = ""
    if scene.location_id is not None:
        loc = await session.get(WorldEntity, scene.location_id)
        if loc is not None:
            location_token = loc.visual_token or loc.description

    project = await session.get(Project, project_id)
    project_settings = (project.settings if project else None) or {}
    aspect = payload.aspect_ratio or project_settings.get("aspect_ratio", "16:9")
    aesthetic = project_settings.get("aesthetic", [])

    results: list[CompiledPromptOut] = []
    prev_shot_id = ""
    for shot in shots:
        ir = build_prompt_ir(
            shot=ShotPlan(
                number=shot.number,
                description=shot.description,
                shot_size=shot.shot_size,
                angle=shot.angle,
                movement=shot.movement,
                duration_s=float(shot.duration_s),
                dialogue=shot.dialogue,
            ),
            scene_description=scene.description,
            int_ext=scene.int_ext,
            time_of_day=scene.time_of_day,
            weather=scene.weather,
            mood=scene.mood,
            visual_style=scene.visual_style,
            sound_design=scene.sound_design,
            cast=cast,
            location_token=location_token,
            aesthetic=aesthetic,
            aspect_ratio=aspect,
            prev_shot_id=prev_shot_id,
        )
        shot.ir = ir.model_dump(mode="json")  # cache the IR on the shot
        prev_shot_id = str(shot.id)

        for compiler in compilers:
            compiled = compiler.compile(ir)
            session.add(
                Prompt(
                    project_id=project_id,
                    shot_id=shot.id,
                    scene_id=scene.id,
                    platform=compiled.platform,
                    kind=compiled.kind,
                    content=compiled.text,
                    params=compiled.params,
                    warnings=compiled.warnings,
                    ir_version=compiled.ir_version,
                    compiler_version=compiled.compiler_version,
                )
            )
            results.append(
                CompiledPromptOut(
                    shot_id=shot.id,
                    shot_number=shot.number,
                    platform=compiled.platform,
                    kind=compiled.kind,
                    content=compiled.text,
                    params=compiled.params,
                    warnings=compiled.warnings,
                    compiler_version=compiled.compiler_version,
                )
            )
    return CompileSceneOut(scene_id=scene.id, results=results)


@router.get("/projects/{project_id}/prompts", response_model=list[CompiledPromptOut])
async def list_prompts(
    platform: str | None = None,
    kind: str | None = None,
    scene_id: uuid.UUID | None = None,
    project: Project = Depends(require_project_access("viewer")),
    session: AsyncSession = Depends(get_session),
) -> list[CompiledPromptOut]:
    q = select(Prompt).where(Prompt.project_id == project.id)
    if platform:
        q = q.where(Prompt.platform == platform)
    if kind:
        q = q.where(Prompt.kind == kind)
    if scene_id:
        q = q.where(Prompt.scene_id == scene_id)
    rows = await session.scalars(q.order_by(Prompt.created_at.desc()).limit(200))
    return [
        CompiledPromptOut(
            shot_id=p.shot_id,
            platform=p.platform,
            kind=p.kind,
            content=p.content,
            params=p.params,
            warnings=p.warnings,
            compiler_version=p.compiler_version,
        )
        for p in rows
    ]
