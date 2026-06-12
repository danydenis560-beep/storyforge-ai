<div align="center">

# ⚒ StoryForge AI

**The open-source AI video creation OS.**
Type one idea. Leave with a production.

[![CI](https://img.shields.io/github/actions/workflow/status/danydenis560-beep/storyforge-ai/ci.yml?label=CI)](https://github.com/danydenis560-beep/storyforge-ai/actions)
[![License: MIT](https://img.shields.io/badge/license-MIT-yellow.svg)](LICENSE)
[![Discord](https://img.shields.io/badge/discord-join-5B8CFF)](https://discord.gg/storyforge)
[![PRs welcome](https://img.shields.io/badge/PRs-welcome-3DD68C)](CONTRIBUTING.md)

</div>

---

Give StoryForge one line —

> *“A story about a detective who discovers a mysterious package.”*

— and get back a complete, internally-consistent production package:

```
Story & episodes ─▶ Characters (consistent!) ─▶ World ─▶ Scenes & shot lists
                                │
                                ▼  PromptIR (open intermediate representation)
   ┌─────────┬─────────┬───────┴──┬─────────┬─────────┬────────────┬──────┬──────┐
   ▼         ▼         ▼          ▼         ▼         ▼            ▼      ▼      ▼
  Veo      Kling    Runway      Pika      Luma   Midjourney      Flux    SD   + voice,
prompts   prompts   prompts   prompts   prompts   keyframes    images  images  music,
                                                                              thumbnails,
                                                                              shorts kits
```

The generation platforms render the pixels. **StoryForge owns the part they all
ignore: the story, the continuity, and the translation into every platform's
prompt dialect.** One canonical creative graph; everything compiled from it.

## Why creators use it

- 🎭 **Character consistency that's enforced, not hoped for.** Locked appearance
  fields become verbatim *consistency tokens* in every prompt on every platform.
  Change the detective's coat once — 41 prompts update.
- 🎬 **Real direction.** Shot lists with camera grammar (sizes, angles, movement,
  lighting) — not "cinematic, 8k, trending".
- 🧠 **Story memory.** A live story bible + retrieval keeps episode 6 consistent
  with episode 1. Drift gets flagged before you render.
- ⚡ **Every platform, one click.** Compile a scene for Veo *and* Kling *and*
  Midjourney keyframes. New model launches are a community PR away (~150 lines).
- 🔓 **Yours, forever.** MIT licensed. Self-host the whole studio with one
  command. Export everything (Markdown, JSON, CSV, Fountain, PromptIR bundles).

## Quickstart

**Docker (everything):**

```bash
git clone https://github.com/danydenis560-beep/storyforge-ai.git && cd storyforge-ai
cp .env.example .env        # defaults work — AI_PROVIDER=mock needs no API keys
docker compose up -d --build
docker compose exec api alembic upgrade head
```

→ Studio at **http://localhost:3000** · interactive API at **http://localhost:8000/docs**

**Local dev:** `make infra && make api-install && make migrate && make api-dev`
(plus `make api-worker` and `make web-dev`). Details: [CONTRIBUTING.md](CONTRIBUTING.md).

**Real models:** set `AI_PROVIDER=anthropic` (or `openai` / `ollama`) and your key
in `.env`. Bring-your-own-key — we never proxy or mark up your tokens.

**Demo project:** `python scripts/seed_demo.py` loads *The Carrier* — then:

```bash
curl -X POST localhost:8000/api/v1/scenes/<scene-id>/prompts/compile \
  -H "Authorization: Bearer <token>" -H "Content-Type: application/json" \
  -d '{"platforms": ["veo", "kling", "midjourney"]}'
```

## What's in the box

| Module | Status | What it does |
| --- | --- | --- |
| Story Engine | 🚧 MVP | idea → story, episodes, dialogue, twists, story bible (12 genres) |
| Character Engine | 🚧 MVP | full cards, relationship graph, consistency tokens, sheet export |
| Scene Director | 🚧 MVP | scene breakdowns, shot lists, camera/lighting grammar |
| **PromptIR + compilers** | ✅ | neutral scene IR → **Veo, Kling, Runway, Pika, Luma, Midjourney, Flux, SD** with capability warnings |
| Voiceover Engine | 🔜 | emotion-tagged scripts → ElevenLabs/OpenAI/Azure/Polly/Cartesia payloads |
| World Builder · Music · Thumbnails · Shorts | V2 | [roadmap](ROADMAP.md) |
| Teams & review · AI Director | V2 | roles, comments, versions · critique/revise loops |
| Marketplace · Plugin SDK | V3 | share characters/worlds/prompt packs · extend everything |

**The promise we hold ourselves to:** if a solo self-hosting creator needs it to
make their film, it's free and open — forever. Cloud pays for convenience
(hosting, collab at scale, managed keys), never capability.

## Documentation

| | | |
| --- | --- | --- |
| [01 Product Vision](docs/01-product-vision.md) | [02 Market Research](docs/02-market-research.md) | [03 Competitor Analysis](docs/03-competitor-analysis.md) |
| [04 Architecture](docs/04-architecture.md) | [05 Database Design](docs/05-database-design.md) | [06 API Design](docs/06-api-design.md) |
| [07 Folder Structure](docs/07-folder-structure.md) | [08 Security Design](docs/08-security-design.md) | [09 UI/UX Design](docs/09-ui-ux-design.md) |
| [10 AI Architecture](docs/10-ai-architecture.md) | [11 Open Source Strategy](docs/11-open-source-strategy.md) | [12 Community Growth](docs/12-community-growth-plan.md) |
| [13 MVP Roadmap](docs/13-roadmap-mvp.md) | [14 V2 Roadmap](docs/14-roadmap-v2.md) | [15 V3 Roadmap](docs/15-roadmap-v3.md) |
| [16 Contributor Guide](docs/16-contributor-guide.md) | [17 Deployment Guide](docs/17-deployment-guide.md) | [18 Repo Structure](docs/18-github-repo-structure.md) |
| [19 Tech Specifications](docs/19-technical-specifications.md) | [20 Implementation Plan](docs/20-implementation-plan.md) | |

## Tech stack

**Backend** Python 3.12 · FastAPI · SQLAlchemy 2 · PostgreSQL 16 + pgvector ·
Redis · Celery · S3 — **Frontend** Next.js 15 · React 19 · TypeScript · Tailwind —
**AI** provider-agnostic gateway (Anthropic / OpenAI / Ollama / deterministic mock) —
**Infra** Docker · Kubernetes · GitHub Actions. Decisions & rationale:
[ADR table](docs/04-architecture.md#10-architecture-decision-records).

## Contributing

The most-wanted PR is a **new platform compiler** — one file, one golden test
([recipe](docs/16-contributor-guide.md#7-recipe-add-a-platform-compiler-the-full-worked-example)).
Prompt engineers, writers, and designers are as welcome as Python devs:
[CONTRIBUTING.md](CONTRIBUTING.md) maps contributions to skills.

Everything runs key-free with `AI_PROVIDER=mock` — including the full test suite:
`make check`.

## License

[MIT](LICENSE) © StoryForge AI Contributors. Your stories are yours.
