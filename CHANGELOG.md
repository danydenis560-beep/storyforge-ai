# Changelog

All notable changes to StoryForge AI are documented here.
Format follows [Keep a Changelog](https://keepachangelog.com/en/1.1.0/); versioning follows [SemVer](https://semver.org/).

## [Unreleased]

## [0.1.0] — 2026-06-11

### Added
- Initial public scaffold: monorepo layout (`apps/api`, `apps/web`, `infra/`, `docs/`).
- **PromptIR** — platform-neutral scene intermediate representation with compilers for
  Veo, Kling, Runway, Pika, Luma, Midjourney, Flux, and Stable Diffusion.
- Story Engine, Character Engine, and Scene Director (LLM gateway with `mock`,
  `anthropic`, `openai`, and `ollama` providers; deterministic mock works key-free).
- FastAPI backend: auth (JWT + refresh rotation), projects, stories, characters,
  scenes, prompt compilation, async generation jobs with SSE progress.
- PostgreSQL 16 + pgvector schema (28 tables) and Alembic migration scaffolding.
- Next.js 15 frontend shell: landing page, dashboard, typed API client.
- Docker Compose dev stack (Postgres, Redis, MinIO, API, worker, web) and
  Kubernetes manifests.
- Complete design documentation set in [`docs/`](docs/) — 20 documents covering
  vision, market, architecture, database, API, security, UI/UX, AI architecture,
  roadmaps, and implementation plan.
