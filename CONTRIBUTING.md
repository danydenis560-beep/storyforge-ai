# Contributing to StoryForge AI

Thank you for helping build the open-source AI video creation OS. Contributions of every
kind are welcome: code, prompt engineering, platform research, docs, design, tutorials,
and bug reports. The full guide lives in
[docs/16-contributor-guide.md](docs/16-contributor-guide.md) — this file is the short version.

## Quick start (5 minutes)

```bash
git clone https://github.com/danydenis560-beep/storyforge-ai.git
cd storyforge-ai
cp .env.example .env          # defaults work; AI_PROVIDER=mock needs no keys
make infra                    # Postgres + Redis + MinIO via Docker
make api-install && make migrate && make api-dev    # API on :8000
make web-install && make web-dev                    # UI on :3000
```

Open http://localhost:8000/docs for the interactive API and http://localhost:3000 for the UI.

## Ways to contribute (you don't have to write Python)

| You are…            | Highest-impact contribution                                                                 |
| ------------------- | ------------------------------------------------------------------------------------------- |
| Developer           | Issues labeled [`good first issue`](https://github.com/danydenis560-beep/storyforge-ai/labels/good%20first%20issue), new platform compilers, engine improvements |
| Prompt engineer     | Improve engine templates in `apps/api/storyforge/engines/`, add golden examples              |
| AI video creator    | Test compiled prompts on real platforms, file `[platform]` issues with what worked/failed    |
| Writer / filmmaker  | Story-structure templates, genre packs, scene-direction vocabulary                           |
| Designer            | UI/UX proposals against [docs/09-ui-ux-design.md](docs/09-ui-ux-design.md)                   |
| Technical writer    | Docs, tutorials, translations                                                                |

## The 10 rules

1. **One PR, one concern.** Small PRs get reviewed in days; big ones sit.
2. **Open an issue before large changes.** For architecture-level changes, start a
   Discussion in the *RFC* category first.
3. **`make check` must pass** (ruff + mypy + pytest). CI enforces it.
4. **Tests accompany behavior changes.** Compiler changes update golden snapshots.
5. **Conventional Commits**: `feat(promptir): add veo audio cues`, `fix(api): …`,
   `docs: …`. Scope = module name.
6. **Sign off your commits** (DCO): `git commit -s`. No CLA — your code stays yours.
7. **Schema changes ship with reversible Alembic migrations.**
8. **No secrets, no real API keys** in code, tests, fixtures, or screenshots.
9. **Mock provider first.** Features must work with `AI_PROVIDER=mock` so contributors
   and CI never need paid keys.
10. **Be excellent to each other.** See [CODE_OF_CONDUCT.md](CODE_OF_CONDUCT.md).

## PR flow

```
fork → branch (feat/short-name) → commit -s → push → PR against main
     → CI green → maintainer review (≤5 business days) → squash-merge
```

A maintainer triages new issues within 72h. If your PR is waiting longer than a week,
ping `@storyforge-ai/maintainers` — that's not rude, it's helpful.

## Adding a new AI platform compiler (most-wanted contribution)

1. Open a `[platform]` issue with official prompt docs + 3 real working prompts.
2. Add `apps/api/storyforge/promptir/platforms/<name>.py` implementing `PromptCompiler`.
3. Register it in `promptir/platforms/__init__.py`.
4. Add golden tests in `apps/api/tests/test_promptir.py`.
5. Document quirks in `docs/10-ai-architecture.md` (capability table).

Recipe with a full worked example: [docs/16-contributor-guide.md §7](docs/16-contributor-guide.md).

## Community

- 💬 [Discord](https://discord.gg/storyforge) — `#contributors` channel, weekly office hours (Thu 17:00 UTC)
- 🗣 [GitHub Discussions](https://github.com/storyforge-ai/storyforge/discussions) — ideas, RFCs, show & tell
