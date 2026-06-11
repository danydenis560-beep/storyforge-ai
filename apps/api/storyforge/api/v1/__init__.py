"""API v1 router aggregation. Catalog: docs/06-api-design.md §3."""

from fastapi import APIRouter

from storyforge.api.v1 import auth, characters, jobs, projects, prompts, scenes, stories

api_router = APIRouter()
api_router.include_router(auth.router, prefix="/auth", tags=["auth"])
api_router.include_router(projects.router, tags=["projects"])
api_router.include_router(stories.router, tags=["stories"])
api_router.include_router(characters.router, tags=["characters"])
api_router.include_router(scenes.router, tags=["scenes"])
api_router.include_router(prompts.router, tags=["prompts"])
api_router.include_router(jobs.router, tags=["jobs"])
