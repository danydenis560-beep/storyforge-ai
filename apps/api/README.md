# storyforge-api

FastAPI backend for StoryForge AI. Architecture: [docs/04](../../docs/04-architecture.md) ·
API contract: [docs/06](../../docs/06-api-design.md) · module map & import rules:
[docs/07 §3](../../docs/07-folder-structure.md).

```bash
# from the repo root
make infra          # postgres + redis + minio
make api-install    # venv + pip install -e ".[dev]"
make migrate
make api-dev        # http://localhost:8000/docs
make api-worker     # celery (generation jobs)
pytest -q           # key-free: AI_PROVIDER=mock
```

Layout: `storyforge/core` (config/security) · `db` (models) · `schemas` (DTOs) ·
`api/v1` (routers) · `engines` (AI) · `promptir` (IR + compilers — the
zero-dependency kernel) · `workers` (Celery).
