# StoryForge AI — developer entrypoints
# `make help` lists everything. All targets work on macOS/Linux; Windows users
# can use `make` via Git Bash/WSL or run the underlying commands directly.

.DEFAULT_GOAL := help

help: ## Show this help
	@grep -E '^[a-zA-Z_-]+:.*?## .*$$' $(MAKEFILE_LIST) | awk 'BEGIN {FS = ":.*?## "}; {printf "  \033[36m%-18s\033[0m %s\n", $$1, $$2}'

# ── Stack ────────────────────────────────────────────────────────────────────
up: ## Start the full stack (db, redis, minio, api, worker, web)
	docker compose up -d --build

down: ## Stop the stack
	docker compose down

logs: ## Tail logs from all services
	docker compose logs -f --tail=100

infra: ## Start only infrastructure (db, redis, minio) for local dev
	docker compose up -d db redis minio createbucket

# ── Backend (apps/api) ───────────────────────────────────────────────────────
api-install: ## Install backend deps into a venv (requires Python 3.12+)
	cd apps/api && python -m venv .venv && . .venv/bin/activate && pip install -e ".[dev]"

api-dev: ## Run the API with reload (expects `make infra` running)
	cd apps/api && uvicorn storyforge.main:app --reload --port 8000

api-worker: ## Run a Celery worker locally
	cd apps/api && celery -A storyforge.workers.tasks.celery_app worker --loglevel=INFO

migrate: ## Apply database migrations
	cd apps/api && alembic upgrade head

migration: ## Autogenerate a migration: make migration m="add foo table"
	cd apps/api && alembic revision --autogenerate -m "$(m)"

test: ## Run backend tests
	cd apps/api && pytest -q

lint: ## Lint + typecheck backend
	cd apps/api && ruff check . && ruff format --check . && mypy storyforge

fmt: ## Auto-format backend
	cd apps/api && ruff check --fix . && ruff format .

# ── Frontend (apps/web) ──────────────────────────────────────────────────────
web-install: ## Install frontend deps (requires Node 20+ / pnpm 9+)
	cd apps/web && pnpm install

web-dev: ## Run the Next.js dev server
	cd apps/web && pnpm dev

web-build: ## Production build of the frontend
	cd apps/web && pnpm build

# ── Quality gates (run before pushing) ───────────────────────────────────────
check: lint test ## Everything CI runs on the backend

.PHONY: help up down logs infra api-install api-dev api-worker migrate migration test lint fmt web-install web-dev web-build check
