# 18 · GitHub Repository Structure

## 1. Organization layout

| Repo (`github.com/storyforge-ai/…`) | Purpose | When |
| --- | --- | --- |
| **`storyforge`** | the monorepo: product, docs, infra (this repo) | now |
| `promptir-spec` | versioned JSON Schema + spec text of PromptIR (extracted from `packages/`) | when first external tool adopts it |
| `plugins` | curated index of community plugins (registry data, not code) | V3 |
| `examples` | sample productions, seed projects, tutorial repos | post-launch |
| `brand` | logos, trademark policy, press kit | launch |

Monorepo until it hurts — issues, stars, and contributor attention concentrate in
one place; splitting the spec out is the only planned extraction.

## 2. Branch & protection model

- `main` — only branch with history; always releasable; squash-merge only
  (linear history, PR title becomes the conventional commit).
- Protection on `main`: required checks (`api`, `web`, `docker`), 1 maintainer
  review (2 for `core/security.py`, `promptir/ir.py`, auth, and workflows —
  via CODEOWNERS), no force-push, signed-off commits (DCO app), conversation
  resolution required.
- Release tags `vX.Y.Z` trigger [release.yml](../.github/workflows/release.yml);
  no long-lived release branches until we support >1 minor (then `release/x.y`).

## 3. Labels taxonomy (three axes, color-coded)

| Axis | Labels |
| --- | --- |
| `type:` | `bug` · `feature` · `platform` · `docs` · `security` · `dependencies` · `rfc` |
| `area:` | `story-engine` · `character` · `world` · `scene` · `promptir` · `voice-audio` · `web` · `api` · `db` · `infra` · `marketplace` |
| `status:` | `needs-triage` · `needs-repro` · `confirmed` · `discussing` · `blocked` · `stale` |
| meta | `good first issue` (always with file pointers) · `help wanted` · `pinned` |

## 4. Issues, discussions, projects

- **Issue forms** (live in [.github/ISSUE_TEMPLATE/](../.github/ISSUE_TEMPLATE/)):
  bug, feature, **platform-support** (the compiler funnel), config routes
  questions → Discussions, security → private advisories.
- **Discussions categories:** Announcements (maintainers-post) · Q&A · Ideas ·
  **RFCs** (template: problem/proposal/alternatives/impact; 1-week window) ·
  Show & Tell (Forge Friday archive).
- **Projects (org-level boards):** *Release board* (per-milestone kanban) and
  *Platform coverage* (one card per AI platform: supported version, dialect
  freshness date, owner) — the coverage board is public-facing proof of the
  neutrality promise.
- **Milestones** = versions (`v0.2`, `v1.0`…) mapping to [13–15](13-roadmap-mvp.md).

## 5. Automation inventory

| Workflow | Trigger | Does |
| --- | --- | --- |
| [`ci.yml`](../.github/workflows/ci.yml) | PR/push | backend lint+type+test (key-free), web typecheck+build, docker build |
| [`release.yml`](../.github/workflows/release.yml) | tag `v*` | GHCR images (api, web), GitHub Release w/ notes |
| [`stale.yml`](../.github/workflows/stale.yml) | nightly | humane stale handling (exempts confirmed/security/GFI) |
| DCO app | PR | sign-off enforcement |
| Dependabot | weekly/monthly | grouped dep PRs ([config](../.github/dependabot.yml)) |
| *(V2)* `eval.yml` | template changes | runs `make eval`, posts report to PR |
| *(V2)* `openapi-drift.yml` | PR | regenerates TS client, fails on uncommitted drift |

## 6. Repo front-door quality bar

README answers in <30 s: what it is (gif of idea→prompt flow), quickstart
(3 commands), what's free (everything core — stated), docs index, how to help.
Social preview image, topics
(`ai-video`, `veo`, `kling`, `runway`, `storytelling`, `fastapi`, `nextjs`),
pinned issues: "Start here", "Platform coverage status", current release thread.

---

*Previous: [17 · Deployment Guide](17-deployment-guide.md) · Next: [19 · Technical Specifications](19-technical-specifications.md)*
