# StoryForge API — production image
FROM python:3.12-slim AS base

ENV PYTHONUNBUFFERED=1 \
    PYTHONDONTWRITEBYTECODE=1 \
    PIP_NO_CACHE_DIR=1

WORKDIR /app

# Install deps first for layer caching
COPY pyproject.toml ./
COPY storyforge ./storyforge
COPY alembic.ini ./
COPY migrations ./migrations
RUN pip install --no-cache-dir ".[ai]"

# Non-root runtime user
RUN useradd --create-home --uid 10001 storyforge
USER storyforge

EXPOSE 8000

# Migrations are applied by an init container / pre-deploy job in k8s, or by
# `docker compose exec api alembic upgrade head` for compose deployments.
CMD ["uvicorn", "storyforge.main:app", "--host", "0.0.0.0", "--port", "8000"]
