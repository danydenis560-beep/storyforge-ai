"""Generation jobs: enqueue helper, status, SSE progress, cancel.

Job contract: docs/06 §7. SSE is poll-backed in the scaffold (1 s tick against
Postgres); the Redis pub/sub upgrade is a planned S1 follow-up (docs/20 §9).
"""

from __future__ import annotations

import asyncio
import json
import uuid
from typing import Any

from fastapi import APIRouter, Depends, HTTPException, status
from fastapi.responses import StreamingResponse
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from storyforge.api.deps import check_project_access, get_current_user
from storyforge.db.base import get_session, get_sessionmaker
from storyforge.db.models import GenerationJob, User
from storyforge.schemas import JobEnqueued, JobOut

router = APIRouter()

_TERMINAL = {"succeeded", "failed", "cancelled"}


async def create_and_enqueue(
    session: AsyncSession,
    *,
    project_id: uuid.UUID,
    user_id: uuid.UUID,
    kind: str,
    payload: dict[str, Any],
    task_name: str,
    extra_args: list[Any] | None = None,
) -> GenerationJob:
    """Create the job row and hand it to Celery. If the broker is unreachable
    (e.g. laptop dev without Redis), the job fails loudly instead of hanging."""
    job = GenerationJob(project_id=project_id, user_id=user_id, kind=kind, input=payload)
    session.add(job)
    await session.flush()
    try:
        from storyforge.workers.tasks import celery_app  # local import: api avoids worker internals

        celery_app.send_task(task_name, args=[str(job.id), *(extra_args or [])])
    except Exception as exc:  # broker down — surface it, don't strand a queued row
        job.status = "failed"
        job.error = f"could not enqueue: {exc.__class__.__name__}: {exc}"
    return job


def enqueued_response(job: GenerationJob) -> JobEnqueued:
    return JobEnqueued(
        job_id=job.id, status=job.status, kind=job.kind, events_url=f"/api/v1/jobs/{job.id}/events"
    )


async def _load_job_checked(session: AsyncSession, user: User, job_id: uuid.UUID) -> GenerationJob:
    job = await session.get(GenerationJob, job_id)
    if job is None:
        raise HTTPException(status.HTTP_404_NOT_FOUND, "Job not found")
    await check_project_access(session, user, job.project_id, "viewer")
    return job


@router.get("/jobs/{job_id}", response_model=JobOut)
async def get_job(
    job_id: uuid.UUID,
    user: User = Depends(get_current_user),
    session: AsyncSession = Depends(get_session),
) -> GenerationJob:
    return await _load_job_checked(session, user, job_id)


@router.post("/jobs/{job_id}/cancel", response_model=JobOut)
async def cancel_job(
    job_id: uuid.UUID,
    user: User = Depends(get_current_user),
    session: AsyncSession = Depends(get_session),
) -> GenerationJob:
    job = await _load_job_checked(session, user, job_id)
    if job.status in ("queued", "running"):
        job.status = "cancelled"  # best-effort: workers check before each stage
    return job


@router.get("/projects/{project_id}/jobs", response_model=list[JobOut])
async def list_jobs(
    project_id: uuid.UUID,
    user: User = Depends(get_current_user),
    session: AsyncSession = Depends(get_session),
) -> list[GenerationJob]:
    await check_project_access(session, user, project_id, "viewer")
    rows = await session.scalars(
        select(GenerationJob)
        .where(GenerationJob.project_id == project_id)
        .order_by(GenerationJob.created_at.desc())
        .limit(50)
    )
    return list(rows)


@router.get("/jobs/{job_id}/events")
async def job_events(
    job_id: uuid.UUID,
    user: User = Depends(get_current_user),
    session: AsyncSession = Depends(get_session),
) -> StreamingResponse:
    """Server-Sent Events: `progress` events on change, terminal `done`/`error`."""
    await _load_job_checked(session, user, job_id)  # authz before streaming

    async def stream():
        last: tuple[int, str, str] | None = None
        for _ in range(600):  # hard stop at ~10 min
            async with get_sessionmaker()() as s:
                job = await s.get(GenerationJob, job_id)
            if job is None:
                break
            state = (job.progress, job.stage, job.status)
            if state != last:
                last = state
                if job.status in _TERMINAL:
                    event = "done" if job.status == "succeeded" else "error"
                    data = {"status": job.status, "output": job.output, "error": job.error}
                    yield f"event: {event}\ndata: {json.dumps(data)}\n\n"
                    return
                data = {"progress": job.progress, "stage": job.stage, "status": job.status}
                yield f"event: progress\ndata: {json.dumps(data)}\n\n"
            await asyncio.sleep(1.0)

    return StreamingResponse(
        stream(),
        media_type="text/event-stream",
        headers={"Cache-Control": "no-cache", "X-Accel-Buffering": "no"},
    )
