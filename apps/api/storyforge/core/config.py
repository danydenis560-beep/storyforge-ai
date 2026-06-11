"""Application settings.

Single source of truth for configuration. Every variable here must also be
documented in the repo-root `.env.example` — the two files must never drift
(checked in review; CI parity grep planned).
"""

from functools import lru_cache

from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env", env_file_encoding="utf-8", extra="ignore")

    # ── Core ────────────────────────────────────────────────────────────────
    environment: str = "development"  # development | staging | production
    api_host: str = "0.0.0.0"
    api_port: int = 8000
    web_origin: str = "http://localhost:3000"  # comma-separated CORS allowlist
    secret_key: str = "dev-only-secret-change-me-in-production-minimum-32b"

    # ── Data stores ─────────────────────────────────────────────────────────
    database_url: str = "postgresql+asyncpg://storyforge:storyforge@localhost:5432/storyforge"
    redis_url: str = "redis://localhost:6379/0"

    # ── Object storage ──────────────────────────────────────────────────────
    s3_endpoint_url: str = "http://localhost:9000"
    s3_bucket: str = "storyforge-assets"
    s3_access_key: str = "storyforge"
    s3_secret_key: str = "storyforge-secret"
    s3_region: str = "us-east-1"

    # ── AI providers ────────────────────────────────────────────────────────
    ai_provider: str = "mock"  # mock | anthropic | openai | ollama
    ai_model_fast: str = "claude-haiku-4-5-20251001"
    ai_model_creative: str = "claude-sonnet-4-6"
    ai_model_director: str = "claude-opus-4-8"
    anthropic_api_key: str = ""
    openai_api_key: str = ""
    ollama_base_url: str = "http://localhost:11434"

    # ── OAuth ───────────────────────────────────────────────────────────────
    github_client_id: str = ""
    github_client_secret: str = ""
    google_client_id: str = ""
    google_client_secret: str = ""
    oauth_redirect_base: str = "http://localhost:8000/api/v1/auth/oauth"

    # ── Tokens & crypto ─────────────────────────────────────────────────────
    access_token_ttl_minutes: int = 15
    refresh_token_ttl_days: int = 30
    byok_master_key: str = ""  # base64 32 bytes; empty disables stored BYOK

    # ── Observability ───────────────────────────────────────────────────────
    sentry_dsn: str = ""
    log_level: str = "INFO"
    analytics_enabled: bool = False
    disable_docs: bool = False

    @property
    def cors_origins(self) -> list[str]:
        return [o.strip() for o in self.web_origin.split(",") if o.strip()]

    @property
    def is_production(self) -> bool:
        return self.environment == "production"


@lru_cache
def get_settings() -> Settings:
    return Settings()
