# 16 · Contributor Guide

The long-form companion to [CONTRIBUTING.md](../CONTRIBUTING.md). Read that first;
come here for setup detail and the recipes.

## 1. Development environment

**Prereqs:** Python 3.12+, Node 20+ & pnpm 9+ (frontend only), Docker, `make`
(Windows: Git Bash/WSL, or run the underlying commands from the Makefile).

```bash
git clone https://github.com/storyforge-ai/storyforge.git && cd storyforge
cp .env.example .env                # defaults work; AI_PROVIDER=mock = no keys
make infra                          # postgres + redis + minio (Docker)
make api-install                    # venv + pip install -e ".[dev]"
make migrate                        # alembic upgrade head
make api-dev                        # http://localhost:8000/docs
# in another terminal:
make api-worker                     # celery (needed for generation jobs)
make web-install && make web-dev    # http://localhost:3000
# optional: python scripts/seed_demo.py   → loads "The Carrier" demo project
```

**Verify:** `make check` (ruff + mypy + pytest) — if this passes, your environment
matches CI.

**Working with real models locally:** set `AI_PROVIDER=anthropic` (or `openai`,
`ollama`) and the matching key in `.env`. Tests always force `mock`.

## 2. Orientation — read these in order

1. [04 · Architecture](04-architecture.md) §4 module map — *where things live and
   what may import what*
2. [`promptir/ir.py`](../apps/api/storyforge/promptir/ir.py) — the central data
   structure (15 min, heavily commented)
3. [`engines/llm.py`](../apps/api/storyforge/engines/llm.py) — how AI calls work
4. One vertical slice: `api/v1/stories.py` → `workers/tasks.py` →
   `engines/story.py` — the idea→story path end to end

## 3. Standards

| Area | Tooling / rule |
| --- | --- |
| Python style | `ruff` (lint+format, config in pyproject); line length 100 |
| Python types | full annotations; `mypy storyforge` clean; `Any` needs a comment |
| TS style | `tsc --noEmit` clean; prettier defaults |
| Tests | pytest; async via pytest-asyncio; no network in unit tests (mock provider; respx for httpx) |
| Commits | Conventional Commits + DCO sign-off (`git commit -s`) |
| Branches | `feat/…  fix/…  docs/…  platform/…` |
| API changes | update DTOs + this docs set ([06](06-api-design.md)); breaking REST changes need an RFC |
| Migrations | autogenerate, then *hand-review*; must downgrade cleanly; one migration per PR |
| Prompt templates | bump `TEMPLATE_VERSION`, attach `make eval` report to the PR |

## 4. Recipe: add an API endpoint

1. DTOs in `storyforge/schemas/` (request + response models).
2. Handler in `storyforge/api/v1/<resource>.py`; auth via
   `Depends(require_project_access("writer"))`.
3. Long-running? → enqueue a task instead; return 202 + job id.
4. Tests: happy path + authz-denied + validation failure.
5. `make check`, update [06 · API Design](06-api-design.md) catalog table.

## 5. Recipe: add an engine capability

1. Add the method to the engine class with template + JSON Schema
   (`engines/<engine>.py`); template version bump.
2. Add a deterministic mock output for the schema in `llm.py`'s mock provider
   (this is what tests/CI exercise).
3. Worker task in `workers/tasks.py` that calls it and writes graph rows.
4. Endpoint per recipe 4; eval entry per [10 §7](10-ai-architecture.md).

## 6. Recipe: add a database entity

`db/models.py` model → `make migration m="add foo"` → hand-review the revision →
DTOs → endpoints → update [05 · Database Design](05-database-design.md) DDL +
ERD. Soft-delete + `entity_versions` hooks come free if you inherit the mixins.

## 7. Recipe: add a platform compiler (the full worked example)

Say "Acme Video" launches: 12 s max, no audio, supports negative prompts, wants
`[camera] | [subject] | [scene]` pipe-separated prompts.

**Step 1 — `storyforge/promptir/platforms/acme.py`:**

```python
from storyforge.promptir.compiler import (
    CapabilityProfile, CompiledPrompt, PromptCompiler, register,
    camera_phrase, lighting_phrase, subjects_phrase,
)
from storyforge.promptir.ir import PromptIR


class AcmeCompiler(PromptCompiler):
    profile = CapabilityProfile(
        platform="acme",
        modality="video",
        max_duration_s=12,
        aspect_ratios=("16:9", "9:16"),
        supports_audio=False,
        supports_negative=True,
        supports_camera_syntax=True,
    )

    def compile(self, ir: PromptIR) -> CompiledPrompt:
        warnings = self.capability_warnings(ir)          # audio dropped → warning, duration clamp, etc.
        parts = [
            camera_phrase(ir),                           # "slow dolly-in, eye level, 35mm"
            subjects_phrase(ir),                         # tokens + actions, verbatim from bible
            f"{ir.setting.token}, {ir.setting.time_of_day}, {lighting_phrase(ir)}",
        ]
        params: dict[str, object] = {
            "duration": min(ir.constraints.duration_s, self.profile.max_duration_s),
            "ar": ir.constraints.aspect_ratio,
        }
        if ir.negative:
            params["negative_prompt"] = ", ".join(ir.negative)
        return CompiledPrompt(
            platform="acme", kind="video",
            text=" | ".join(p for p in parts if p),
            params=params, warnings=warnings,
        )


register(AcmeCompiler)
```

**Step 2 —** import it in `promptir/platforms/__init__.py` (one line).

**Step 3 — golden test** in `tests/test_promptir.py`: compile the shared
`CANON_IR` fixture, assert the exact output text, params, and expected warnings
(`assert "audio" in w.lower()` for the dropped-audio warning).

**Step 4 —** add the row to the capability table in
[10 · AI Architecture §5](10-ai-architecture.md), with a link to the platform's
official prompting guide.

That's the whole PR: ~1 file + 1 test + 2 one-liners. Title it
`feat(promptir): add acme compiler`.

## 8. Issue triage (what labels mean)

`status: needs-triage` → maintainer adds `type:*` + area + one of
`status: confirmed / needs-repro / discussing`. `good first issue` always carries
file pointers and an acceptance test description. Claim by commenting — no
assignment needed for first-timers.

## 9. Release process (maintainers)

Monthly minor from `main` (always releasable): version bump PR → tag `vX.Y.Z` →
[release workflow](../.github/workflows/release.yml) publishes GHCR images +
GitHub Release → announce (Discord, X, release notes credit first-timers).
Patches cherry-picked to the latest minor only.

## 10. Where to ask

`#contributors` on [Discord](https://discord.gg/storyforge) · GitHub Discussions
(*Q&A*) · office hours Thursdays 17:00 UTC. Security: [SECURITY.md](../SECURITY.md),
never public issues.

---

*Previous: [15 · V3 Roadmap](15-roadmap-v3.md) · Next: [17 · Deployment Guide](17-deployment-guide.md)*
