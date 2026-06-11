"""LLM Gateway — one protocol, four providers (docs/10 §1).

* `mock` — deterministic canned outputs registered per schema. Everything in
  StoryForge (features, tests, CI) must work with the mock provider so that
  contributors never need paid keys.
* `anthropic` / `openai` / `ollama` — real providers behind guarded imports.

Structured output contract: callers pass a Pydantic `response_model`; the
gateway validates and retries once with validator feedback before failing.
"""

from __future__ import annotations

import json
from collections.abc import Callable
from dataclasses import dataclass, field
from functools import lru_cache
from typing import Any

import httpx
from pydantic import BaseModel, ValidationError

from storyforge.core.config import Settings, get_settings

TIER_FAST = "fast"
TIER_CREATIVE = "creative"
TIER_DIRECTOR = "director"


@dataclass
class LLMRequest:
    system: str
    prompt: str
    response_model: type[BaseModel] | None = None
    tier: str = TIER_CREATIVE
    max_tokens: int = 4096
    temperature: float = 0.8


@dataclass
class LLMUsage:
    input_tokens: int = 0
    output_tokens: int = 0


@dataclass
class LLMResult:
    text: str
    parsed: BaseModel | None
    provider: str
    model: str
    usage: LLMUsage = field(default_factory=LLMUsage)


class ProviderError(RuntimeError):
    """Terminal provider failure — jobs surface this loudly, never write garbage."""


# ── Mock provider machinery ──────────────────────────────────────────────────
MockFactory = Callable[[LLMRequest], BaseModel]
_MOCK_FACTORIES: dict[type[BaseModel], MockFactory] = {}


def register_mock(model_type: type[BaseModel]) -> Callable[[MockFactory], MockFactory]:
    """Engines register a deterministic factory for each response model."""

    def deco(fn: MockFactory) -> MockFactory:
        _MOCK_FACTORIES[model_type] = fn
        return fn

    return deco


class MockProvider:
    name = "mock"

    async def complete(self, req: LLMRequest, model: str) -> LLMResult:
        if req.response_model is not None:
            factory = _MOCK_FACTORIES.get(req.response_model)
            if factory is None:
                raise ProviderError(
                    f"mock provider has no factory for {req.response_model.__name__}; "
                    "register one with @register_mock (docs/16 §5)"
                )
            parsed = factory(req)
            text = parsed.model_dump_json()
        else:
            parsed, text = None, f"[mock:{model}] {req.prompt[:200]}"
        usage = LLMUsage(input_tokens=len(req.prompt) // 4, output_tokens=len(text) // 4)
        return LLMResult(text=text, parsed=parsed, provider=self.name, model=model, usage=usage)


# ── Real providers (guarded imports; install extras: pip install ".[ai]") ────
class AnthropicProvider:
    name = "anthropic"

    def __init__(self, settings: Settings) -> None:
        from anthropic import AsyncAnthropic  # noqa: PLC0415

        self._client = AsyncAnthropic(api_key=settings.anthropic_api_key)

    async def complete(self, req: LLMRequest, model: str) -> LLMResult:
        kwargs: dict[str, Any] = {
            "model": model,
            "system": req.system,
            "messages": [{"role": "user", "content": req.prompt}],
            "max_tokens": req.max_tokens,
            "temperature": req.temperature,
        }
        if req.response_model is not None:
            # Force a tool call to guarantee schema-shaped JSON.
            kwargs["tools"] = [
                {
                    "name": "emit",
                    "description": "Emit the structured result.",
                    "input_schema": req.response_model.model_json_schema(),
                }
            ]
            kwargs["tool_choice"] = {"type": "tool", "name": "emit"}
        resp = await self._client.messages.create(**kwargs)
        usage = LLMUsage(resp.usage.input_tokens, resp.usage.output_tokens)
        if req.response_model is not None:
            block = next(b for b in resp.content if b.type == "tool_use")
            data: Any = block.input
            return LLMResult(
                json.dumps(data), req.response_model.model_validate(data), self.name, model, usage
            )
        text = "".join(b.text for b in resp.content if b.type == "text")
        return LLMResult(text, None, self.name, model, usage)


class OpenAIProvider:
    name = "openai"

    def __init__(self, settings: Settings) -> None:
        from openai import AsyncOpenAI  # noqa: PLC0415

        self._client = AsyncOpenAI(api_key=settings.openai_api_key)

    async def complete(self, req: LLMRequest, model: str) -> LLMResult:
        kwargs: dict[str, Any] = {
            "model": model,
            "messages": [
                {"role": "system", "content": req.system},
                {"role": "user", "content": req.prompt},
            ],
            "max_tokens": req.max_tokens,
            "temperature": req.temperature,
        }
        if req.response_model is not None:
            kwargs["response_format"] = {
                "type": "json_schema",
                "json_schema": {
                    "name": req.response_model.__name__,
                    "schema": req.response_model.model_json_schema(),
                },
            }
        resp = await self._client.chat.completions.create(**kwargs)
        text = resp.choices[0].message.content or ""
        usage = LLMUsage(
            getattr(resp.usage, "prompt_tokens", 0), getattr(resp.usage, "completion_tokens", 0)
        )
        parsed = (
            req.response_model.model_validate_json(text) if req.response_model is not None else None
        )
        return LLMResult(text, parsed, self.name, model, usage)


class OllamaProvider:
    name = "ollama"

    def __init__(self, settings: Settings) -> None:
        self._base = settings.ollama_base_url.rstrip("/")

    async def complete(self, req: LLMRequest, model: str) -> LLMResult:
        payload: dict[str, Any] = {
            "model": model,
            "messages": [
                {"role": "system", "content": req.system},
                {"role": "user", "content": req.prompt},
            ],
            "stream": False,
            "options": {"temperature": req.temperature, "num_predict": req.max_tokens},
        }
        if req.response_model is not None:
            payload["format"] = req.response_model.model_json_schema()
        async with httpx.AsyncClient(timeout=180) as client:
            r = await client.post(f"{self._base}/api/chat", json=payload)
            r.raise_for_status()
        data = r.json()
        text = data.get("message", {}).get("content", "")
        usage = LLMUsage(data.get("prompt_eval_count", 0), data.get("eval_count", 0))
        parsed = (
            req.response_model.model_validate_json(text) if req.response_model is not None else None
        )
        return LLMResult(text, parsed, self.name, model, usage)


# ── Gateway ──────────────────────────────────────────────────────────────────
class LLMGateway:
    def __init__(self, settings: Settings | None = None) -> None:
        self.settings = settings or get_settings()
        name = self.settings.ai_provider
        if name == "mock":
            self.provider: Any = MockProvider()
        elif name == "anthropic":
            self.provider = AnthropicProvider(self.settings)
        elif name == "openai":
            self.provider = OpenAIProvider(self.settings)
        elif name == "ollama":
            self.provider = OllamaProvider(self.settings)
        else:
            raise ValueError(f"unknown AI_PROVIDER '{name}' (mock|anthropic|openai|ollama)")

    def model_for(self, tier: str) -> str:
        s = self.settings
        return {
            TIER_FAST: s.ai_model_fast,
            TIER_CREATIVE: s.ai_model_creative,
            TIER_DIRECTOR: s.ai_model_director,
        }.get(tier, s.ai_model_creative)

    async def complete(self, req: LLMRequest) -> LLMResult:
        """One repair-retry on schema validation failure, then fail loudly."""
        model = self.model_for(req.tier)
        try:
            return await self.provider.complete(req, model)
        except ValidationError as exc:
            repair = LLMRequest(
                system=req.system,
                prompt=(
                    f"{req.prompt}\n\nYour previous response failed schema validation:\n"
                    f"{exc}\n\nReturn ONLY corrected JSON matching the schema."
                ),
                response_model=req.response_model,
                tier=req.tier,
                max_tokens=req.max_tokens,
                temperature=min(req.temperature, 0.4),
            )
            try:
                return await self.provider.complete(repair, model)
            except ValidationError as exc2:  # pragma: no cover - depends on live models
                raise ProviderError(f"schema validation failed twice: {exc2}") from exc2


@lru_cache
def get_gateway() -> LLMGateway:
    return LLMGateway()
