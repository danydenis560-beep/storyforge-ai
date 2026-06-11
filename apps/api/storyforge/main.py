"""StoryForge API — app factory, middleware, error shape, health probes."""

from __future__ import annotations

import uuid

from fastapi import FastAPI, Request, status
from fastapi.exceptions import RequestValidationError
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from sqlalchemy import text
from starlette.exceptions import HTTPException as StarletteHTTPException

from storyforge import __version__
from storyforge.api.v1 import api_router
from storyforge.core.config import get_settings

_STATUS_SLUG = {
    400: "bad-request",
    401: "unauthorized",
    403: "forbidden",
    404: "not-found",
    409: "conflict",
    422: "validation-error",
    429: "rate-limited",
}


def _problem(request: Request, status_code: int, title: str, detail: str = "") -> JSONResponse:
    """RFC 9457 problem+json (docs/06 §1)."""
    slug = _STATUS_SLUG.get(status_code, "error")
    return JSONResponse(
        status_code=status_code,
        media_type="application/problem+json",
        content={
            "type": f"https://storyforge.dev/errors/{slug}",
            "title": title,
            "status": status_code,
            "detail": detail,
            "instance": str(request.url.path),
            "request_id": getattr(request.state, "request_id", ""),
        },
    )


def create_app() -> FastAPI:
    settings = get_settings()
    docs_off = settings.is_production and settings.disable_docs
    app = FastAPI(
        title="StoryForge AI",
        version=__version__,
        description="The open-source AI video creation OS — idea → production pipeline.",
        docs_url=None if docs_off else "/docs",
        redoc_url=None,
        openapi_url=None if docs_off else "/api/v1/openapi.json",
    )

    app.add_middleware(
        CORSMiddleware,
        allow_origins=settings.cors_origins,
        allow_credentials=True,
        allow_methods=["*"],
        allow_headers=["*"],
    )

    @app.middleware("http")
    async def request_id_middleware(request: Request, call_next):
        request.state.request_id = request.headers.get("X-Request-ID", uuid.uuid4().hex[:12])
        response = await call_next(request)
        response.headers["X-Request-ID"] = request.state.request_id
        return response

    @app.exception_handler(StarletteHTTPException)
    async def http_exc_handler(request: Request, exc: StarletteHTTPException):
        return _problem(request, exc.status_code, str(exc.detail))

    @app.exception_handler(RequestValidationError)
    async def validation_exc_handler(request: Request, exc: RequestValidationError):
        return _problem(
            request,
            status.HTTP_422_UNPROCESSABLE_ENTITY,
            "Request validation failed",
            "; ".join(f"{'.'.join(map(str, e['loc']))}: {e['msg']}" for e in exc.errors()[:5]),
        )

    @app.get("/healthz", include_in_schema=False)
    async def healthz() -> dict[str, str]:
        return {"status": "ok", "version": __version__}

    @app.get("/readyz", include_in_schema=False)
    async def readyz() -> dict[str, str]:
        from storyforge.db.base import get_sessionmaker  # lazy: healthz must not need DB

        async with get_sessionmaker()() as session:
            await session.execute(text("SELECT 1"))
        return {"status": "ready"}

    app.include_router(api_router, prefix="/api/v1")
    return app


app = create_app()
