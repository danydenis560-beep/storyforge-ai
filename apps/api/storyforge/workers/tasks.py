"""Celery tasks — the generation DAG stages (docs/04 §6).

Pattern notes:
* Each task is a sync Celery entrypoint that `asyncio.run`s an async impl.
* A FRESH engine per task run: asyncpg pools are event-loop-bound, and every
  asyncio.run creates a new loop — sharing the API's cached engine would break.
* Tasks re-fetch the job with retries (the API enqueues right before its
  transaction commits, so the row may land a beat later).
* Cancellation is cooperative: stages check job.status between steps.
"""

from __future__ import annotations

import asyncio
import uuid
from collections.abc import Awaitable, Callable
from datetime import UTC, datetime
from typing import Any

from celery import Celery
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession, async_sessionmaker, create_async_engine

from storyforge.core.config import get_settings
from storyforge.db.models import (
    Character,
    Episode,
    GenerationJob,
    Scene,
    Shot,
    Story,
    StoryBible,
    UsageLedger,
)
from storyforge.engines.character import CharacterEngine, build_consistency_token
from storyforge.engines.llm import LLMResult, get_gateway
from storyforge.engines.scene import SceneEngine
from storyforge.engines.story import StoryEngine

settings = get_settings()

celery_app = Celery("storyforge", broker=settings.redis_url, backend=settings.redis_url)
celery_app.conf.update(
    task_acks_late=True,
    worker_prefetch_multiplier=1,
    task_time_limit=600,
    broker_connection_retry_on_startup=True,
)
app = celery_app  # `celery -A storyforge.workers.tasks` discovers this alias


def _now() -> datetime:
    return datetime.now(UTC).replace(tzinfo=None)


def _run(coro: Awaitable[None]) -> None:
    asyncio.run(coro)  # fresh loop per task


async def _with_session(fn: Callable[[AsyncSession], Awaitable[None]]) -> None:
    engine = create_async_engine(settings.database_url, pool_pre_ping=True)
    try:
        async with async_sessionmaker(engine, expire_on_commit=False)() as session:
            await fn(session)
            await session.commit()
    finally:
        await engine.dispose()


async def _fetch_job(session: AsyncSession, job_id: str) -> GenerationJob | None:
    for _ in range(6):  # tolerate enqueue-before-commit race
        job = await session.get(GenerationJob, uuid.UUID(job_id))
        if job is not None:
            return job
        await asyncio.sleep(0.5)
    return None


async def _progress(session: AsyncSession, job: GenerationJob, pct: int, stage: str) -> None:
    job.progress, job.stage = pct, stage
    await session.commit()


async def _cancelled(session: AsyncSession, job: GenerationJob) -> bool:
    await session.refresh(job, ["status"])
    return job.status == "cancelled"


def _record_usage(session: AsyncSession, job: GenerationJob, result: LLMResult) -> None:
    job.tokens_in += result.usage.input_tokens
    job.tokens_out += result.usage.output_tokens
    job.provider, job.model = result.provider, result.model
    session.add(
        UsageLedger(
            user_id=job.user_id,
            metric="llm_tokens",
            amount=result.usage.input_tokens + result.usage.output_tokens,
            job_id=job.id,
        )
    )


async def _start(session: AsyncSession, job_id: str) -> GenerationJob | None:
    job = await _fetch_job(session, job_id)
    if job is None or job.status not in ("queued", "running"):
        return None
    job.status, job.started_at = "running", _now()
    await session.commit()
    return job


async def _finish(session: AsyncSession, job: GenerationJob, output: dict[str, Any]) -> None:
    job.status, job.output, job.progress, job.finished_at = "succeeded", output, 100, _now()


async def _fail(session: AsyncSession, job_id: str, exc: Exception) -> None:
    job = await session.get(GenerationJob, uuid.UUID(job_id))
    if job is not None:
        job.status = "failed"
        job.error = f"{exc.__class__.__name__}: {exc}"
        job.finished_at = _now()
        await session.commit()


# ── Story: idea → story + episodes + characters + bible v1 ───────────────────
@celery_app.task(name="storyforge.jobs.generate_story")
def generate_story(job_id: str) -> None:
    _run(_generate_story(job_id))


async def _generate_story(job_id: str) -> None:
    async def impl(session: AsyncSession) -> None:
        job = await _start(session, job_id)
        if job is None:
            return
        try:
            params = job.input
            gw = get_gateway()
            await _progress(session, job, 10, "story_draft")

            draft, res = await StoryEngine(gw).generate_story(
                idea=params["idea"],
                genre=params.get("genre", "drama"),
                format=params.get("format", "short_film"),
                tone=params.get("tone", ""),
                episodes=params.get("episodes", 3),
                language=params.get("language", "en"),
            )
            _record_usage(session, job, res)

            story = Story(
                project_id=job.project_id,
                title=draft.title,
                logline=draft.logline,
                synopsis=draft.synopsis,
                genre=params.get("genre", "drama"),
                themes=draft.themes,
                tone=draft.tone,
                structure=draft.structure,
                source_idea=params["idea"],
            )
            session.add(story)
            await session.flush()

            episode_ids: list[str] = []
            for skel in draft.episodes:
                ep = Episode(
                    story_id=story.id,
                    number=skel.number,
                    title=skel.title,
                    synopsis=skel.synopsis or f"{skel.hook} {skel.turn}".strip(),
                )
                session.add(ep)
                await session.flush()
                episode_ids.append(str(ep.id))

            if await _cancelled(session, job):
                return
            await _progress(session, job, 55, "characters")

            batch, res2 = await CharacterEngine(gw).generate_characters(
                briefs=[b.model_dump() for b in draft.characters],
                story_ctx=draft.synopsis,
                language=params.get("language", "en"),
            )
            _record_usage(session, job, res2)

            character_ids: list[str] = []
            for card in batch.characters:
                ch = Character(
                    project_id=job.project_id,
                    name=card.name,
                    role=card.role,
                    age=card.age,
                    background=card.background,
                    personality=card.personality.model_dump(),
                    appearance=card.appearance.model_dump(),
                    voice_profile=card.voice.model_dump(),
                    consistency_token=build_consistency_token(card.appearance),
                )
                session.add(ch)
                await session.flush()
                character_ids.append(str(ch.id))

            await _progress(session, job, 85, "bible")
            session.add(
                StoryBible(
                    story_id=story.id,
                    version=1,
                    content={
                        "canon_facts": [f"Source idea: {params['idea']}"],
                        "terminology": {},
                        "characters": {c.name: c.appearance.model_dump() for c in batch.characters},
                        "themes": draft.themes,
                        "tone": draft.tone,
                    },
                    created_by=job.user_id,
                )
            )

            await _finish(
                session,
                job,
                {
                    "story_id": str(story.id),
                    "episode_ids": episode_ids,
                    "character_ids": character_ids,
                },
            )
        except Exception as exc:
            await session.rollback()
            await _fail(session, job_id, exc)
            raise

    await _with_session(impl)


# ── Characters (standalone) ──────────────────────────────────────────────────
@celery_app.task(name="storyforge.jobs.generate_characters")
def generate_characters(job_id: str) -> None:
    _run(_generate_characters(job_id))


async def _generate_characters(job_id: str) -> None:
    async def impl(session: AsyncSession) -> None:
        job = await _start(session, job_id)
        if job is None:
            return
        try:
            await _progress(session, job, 20, "characters")
            story_ctx = ""
            if job.input.get("story_id"):
                story = await session.get(Story, uuid.UUID(job.input["story_id"]))
                story_ctx = story.synopsis if story else ""
            batch, res = await CharacterEngine(get_gateway()).generate_characters(
                briefs=job.input.get("briefs", []), story_ctx=story_ctx
            )
            _record_usage(session, job, res)
            ids = []
            for card in batch.characters:
                ch = Character(
                    project_id=job.project_id,
                    name=card.name,
                    role=card.role,
                    age=card.age,
                    background=card.background,
                    personality=card.personality.model_dump(),
                    appearance=card.appearance.model_dump(),
                    voice_profile=card.voice.model_dump(),
                    consistency_token=build_consistency_token(card.appearance),
                )
                session.add(ch)
                await session.flush()
                ids.append(str(ch.id))
            await _finish(session, job, {"character_ids": ids})
        except Exception as exc:
            await session.rollback()
            await _fail(session, job_id, exc)
            raise

    await _with_session(impl)


# ── Scene breakdown ──────────────────────────────────────────────────────────
@celery_app.task(name="storyforge.jobs.generate_scenes")
def generate_scenes(job_id: str) -> None:
    _run(_generate_scenes(job_id))


async def _generate_scenes(job_id: str) -> None:
    async def impl(session: AsyncSession) -> None:
        job = await _start(session, job_id)
        if job is None:
            return
        try:
            episode = await session.get(Episode, uuid.UUID(job.input["episode_id"]))
            if episode is None:
                raise ValueError("episode not found")
            await _progress(session, job, 25, "scene_breakdown")
            breakdown, res = await SceneEngine(get_gateway()).breakdown_episode(
                episode_ctx=f"{episode.title}\n{episode.synopsis}\n{episode.script}"
            )
            _record_usage(session, job, res)

            # Resolve character names → ids within this project.
            chars = {
                c.name.lower(): c.id
                for c in await session.scalars(
                    select(Character).where(
                        Character.project_id == job.project_id, Character.deleted_at.is_(None)
                    )
                )
            }
            scene_ids = []
            for d in breakdown.scenes:
                scene = Scene(
                    episode_id=episode.id,
                    number=d.number,
                    title=d.title,
                    description=d.description,
                    int_ext=d.int_ext,
                    time_of_day=d.time_of_day,
                    weather=d.weather,
                    mood=d.mood,
                    sound_design=d.sound_design,
                    script=d.script_excerpt,
                    character_ids=[
                        chars[n.lower()] for n in d.character_names if n.lower() in chars
                    ],
                )
                session.add(scene)
                await session.flush()
                scene_ids.append(str(scene.id))
            await _finish(session, job, {"scene_ids": scene_ids})
        except Exception as exc:
            await session.rollback()
            await _fail(session, job_id, exc)
            raise

    await _with_session(impl)


# ── Shot list ────────────────────────────────────────────────────────────────
@celery_app.task(name="storyforge.jobs.generate_shots")
def generate_shots(job_id: str) -> None:
    _run(_generate_shots(job_id))


async def _generate_shots(job_id: str) -> None:
    async def impl(session: AsyncSession) -> None:
        job = await _start(session, job_id)
        if job is None:
            return
        try:
            scene = await session.get(Scene, uuid.UUID(job.input["scene_id"]))
            if scene is None:
                raise ValueError("scene not found")
            await _progress(session, job, 30, "shot_list")
            plan, res = await SceneEngine(get_gateway()).generate_shots(
                scene_ctx=f"{scene.title}: {scene.description}. Mood: {scene.mood}. "
                f"{scene.int_ext}/{scene.time_of_day}/{scene.weather}. Script: {scene.script}"
            )
            _record_usage(session, job, res)
            shot_ids = []
            for sp in plan.shots:
                shot = Shot(
                    scene_id=scene.id,
                    number=sp.number,
                    description=sp.description,
                    shot_size=sp.shot_size,
                    angle=sp.angle,
                    movement=sp.movement,
                    duration_s=sp.duration_s,
                    dialogue=sp.dialogue,
                )
                session.add(shot)
                await session.flush()
                shot_ids.append(str(shot.id))
            await _finish(session, job, {"shot_ids": shot_ids})
        except Exception as exc:
            await session.rollback()
            await _fail(session, job_id, exc)
            raise

    await _with_session(impl)
