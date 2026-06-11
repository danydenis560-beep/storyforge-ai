"""Pydantic DTOs — the REST contract (docs/06). Kept separate from db models."""

from __future__ import annotations

import uuid
from datetime import datetime
from typing import Any

from pydantic import BaseModel, ConfigDict, EmailStr, Field


class ORMModel(BaseModel):
    model_config = ConfigDict(from_attributes=True)


# ── Auth ─────────────────────────────────────────────────────────────────────
class RegisterIn(BaseModel):
    email: EmailStr
    password: str = Field(min_length=10, max_length=200)
    display_name: str = Field(min_length=1, max_length=80)


class LoginIn(BaseModel):
    email: EmailStr
    password: str


class RefreshIn(BaseModel):
    refresh_token: str


class TokenPair(BaseModel):
    access_token: str
    refresh_token: str
    token_type: str = "bearer"
    expires_in: int


class UserOut(ORMModel):
    id: uuid.UUID
    email: str
    display_name: str
    avatar_url: str | None = None
    plan: str
    locale: str
    created_at: datetime


# ── Projects ─────────────────────────────────────────────────────────────────
class ProjectCreate(BaseModel):
    title: str = Field(min_length=1, max_length=200)
    description: str = Field(default="", max_length=2000)
    genre: str = "drama"
    format: str = "short_film"
    settings: dict[str, Any] = Field(default_factory=dict)


class ProjectUpdate(BaseModel):
    title: str | None = Field(default=None, min_length=1, max_length=200)
    description: str | None = Field(default=None, max_length=2000)
    genre: str | None = None
    format: str | None = None
    status: str | None = None
    settings: dict[str, Any] | None = None


class ProjectOut(ORMModel):
    id: uuid.UUID
    owner_id: uuid.UUID
    team_id: uuid.UUID | None
    title: str
    description: str
    genre: str
    format: str
    status: str
    settings: dict[str, Any]
    created_at: datetime
    updated_at: datetime


# ── Stories ──────────────────────────────────────────────────────────────────
class StoryGenerateIn(BaseModel):
    idea: str = Field(min_length=3, max_length=2000)
    genre: str = "mystery"
    format: str = "series"
    episodes: int = Field(default=3, ge=1, le=50)
    tone: str = Field(default="", max_length=300)
    language: str = "en"


class StoryOut(ORMModel):
    id: uuid.UUID
    project_id: uuid.UUID
    title: str
    logline: str
    synopsis: str
    genre: str
    themes: list[str]
    tone: str
    structure: str
    status: str
    source_idea: str
    created_at: datetime


class EpisodeOut(ORMModel):
    id: uuid.UUID
    story_id: uuid.UUID
    number: int
    title: str
    synopsis: str
    status: str


# ── Characters ───────────────────────────────────────────────────────────────
class CharacterBriefIn(BaseModel):
    name: str = ""
    role: str = "supporting"
    brief: str = Field(default="", max_length=500)


class CharacterGenerateIn(BaseModel):
    briefs: list[CharacterBriefIn] = Field(min_length=1, max_length=10)
    story_id: uuid.UUID | None = None  # context source


class CharacterUpdate(BaseModel):
    name: str | None = None
    role: str | None = None
    age: str | None = None
    background: str | None = None
    personality: dict[str, Any] | None = None
    appearance: dict[str, Any] | None = None
    voice_profile: dict[str, Any] | None = None


class CharacterOut(ORMModel):
    id: uuid.UUID
    project_id: uuid.UUID
    name: str
    role: str
    age: str
    background: str
    personality: dict[str, Any]
    appearance: dict[str, Any]
    voice_profile: dict[str, Any]
    consistency_token: str
    created_at: datetime
    updated_at: datetime


# ── Scenes & shots ───────────────────────────────────────────────────────────
class SceneOut(ORMModel):
    id: uuid.UUID
    episode_id: uuid.UUID
    number: int
    title: str
    description: str
    int_ext: str
    time_of_day: str
    weather: str
    mood: str
    visual_style: str
    sound_design: str
    character_ids: list[uuid.UUID]
    status: str


class ShotCreate(BaseModel):
    number: int = Field(ge=1)
    description: str = Field(min_length=1, max_length=2000)
    shot_size: str = "medium"
    angle: str = "eye_level"
    movement: str = "static"
    duration_s: float = Field(default=8.0, gt=0, le=60)
    dialogue: str = Field(default="", max_length=500)


class ShotOut(ORMModel):
    id: uuid.UUID
    scene_id: uuid.UUID
    number: int
    description: str
    shot_size: str
    angle: str
    movement: str
    duration_s: float
    dialogue: str


# ── Prompt compilation ───────────────────────────────────────────────────────
class CompileSceneIn(BaseModel):
    platforms: list[str] = Field(min_length=1, max_length=10)
    aspect_ratio: str | None = None  # override project default


class CompiledPromptOut(BaseModel):
    shot_id: uuid.UUID | None = None
    shot_number: int | None = None
    platform: str
    kind: str
    content: str
    params: dict[str, Any]
    warnings: list[str]
    compiler_version: str


class CompileSceneOut(BaseModel):
    scene_id: uuid.UUID
    results: list[CompiledPromptOut]


class RawIRCompileIn(BaseModel):
    ir: dict[str, Any]
    platforms: list[str] = Field(min_length=1, max_length=10)


# ── Jobs ─────────────────────────────────────────────────────────────────────
class JobOut(ORMModel):
    id: uuid.UUID
    project_id: uuid.UUID
    kind: str
    status: str
    progress: int
    stage: str
    output: dict[str, Any]
    error: str | None
    created_at: datetime


class JobEnqueued(BaseModel):
    job_id: uuid.UUID
    status: str = "queued"
    kind: str
    events_url: str
