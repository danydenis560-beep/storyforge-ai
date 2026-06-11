# 20 · Complete Implementation Plan

The execution synthesis: build order, dependency graph, team plan, testing
strategy, budget, launch checklist, and operating cadence. Sprint detail lives in
[13 · MVP Roadmap](13-roadmap-mvp.md); this doc is *how* the whole program runs.

## 1. Build order & dependency graph

The order minimizes rework: contracts before consumers, the deterministic kernel
before the probabilistic layers.

```mermaid
flowchart TD
    A[0 · scaffold: repo, CI, compose ✅] --> B[1 · db models + migrations]
    A --> C[1 · core config/security]
    B --> D[2 · auth + projects API]
    C --> D
    A --> E["2 · promptir: IR + compilers + golden tests
    (zero deps — parallel track)"]
    D --> F[3 · LLM gateway w/ mock]
    F --> G[4 · story engine + jobs/SSE]
    G --> H[5 · character engine + consistency]
    H --> I[6 · scene engine + shot lists]
    E --> J[7 · IR builder: graph → PromptIR]
    I --> J
    J --> K[8 · prompt endpoints + manager]
    G --> L[web: story screens]
    H --> M[web: character screens]
    K --> N[web: prompt screens + export]
    N --> O[9 · VO scripts + export center]
    O --> P[10 · quotas, hardening, seed, launch]
```

Two tracks run in parallel from day 1: **graph track** (db→api→engines) and
**compiler track** (promptir, pure code) — they meet at step 7. This scaffold
already ships steps 0, 1-models, 2-partial, 3, E, and compiler tests.

## 2. Team plan

| Phase | People | Allocation |
| --- | --- | --- |
| MVP (wk 1–12) | 2 eng + founder | eng A: graph track (api/db/workers) · eng B: web + compiler track · founder: AI templates/evals, design partners, community |
| Post-launch (mo 4–6) | +1 eng (from community, ideally) | triage rotation begins; founder shifts 50% to community |
| V2 (mo 7–12) | 4–5 eng + 1 DevRel | squads: pipeline-completion / collab+cloud |
| V3 (yr 2) | 8–10 + 1 PM + moderation contractor | per-epic squads, paid maintainer program |

Bus-factor rule: every subsystem has a second who has merged ≥3 PRs in it.

## 3. Testing strategy (the pyramid, concretely)

| Layer | What | Gate |
| --- | --- | --- |
| Unit (fast, thousands) | compilers (golden snapshots), token builder, security utils, schema validators | every PR |
| Integration (hundreds) | API + real Postgres (testcontainers): auth flows, RBAC sweep (every endpoint × every role), job lifecycle, versioning hooks | every PR |
| Contract | provider payload fixtures (ElevenLabs schema, OpenAPI client drift) | every PR |
| E2E (tens) | Playwright: signup → idea → accept story → compile → copy/export, on compose stack w/ mock provider | main + nightly |
| AI evals | schema conformance, consistency benchmark, quality panel ([10 §7](10-ai-architecture.md)) | nightly + template PRs |
| Load | k6: 200 rps CRUD, 50 concurrent jobs (Stage-1 targets) | pre-release |
| Security | pip-audit/npm-audit (PR), ZAP baseline (weekly), authz sweep (PR), restore drill (quarterly) | scheduled |

**Definition of Done (every feature):** code + tests + docs-set updates + works
with `AI_PROVIDER=mock` + demo-able from the UI or `/docs`.

## 4. Quality gates by milestone

| Gate | Bar |
| --- | --- |
| Alpha (S4 end) | E2E green; 3 design partners produce a real video; compile determinism verified |
| Beta (S5 end) | 10-minute test passes with 3 strangers; load targets met; zero P0/P1 open |
| **Launch (S6 end)** | checklist §8 = 100% |
| v1.0 tag | 2 weeks post-launch stability (error rate <0.5%, no sev-1) |

## 5. Budget (MVP → month 6, order of magnitude)

| Item | Monthly |
| --- | --- |
| Infra (hosted alpha: small k8s or Fly + Neon + Upstash + R2) | $300–800 |
| LLM (evals + hosted-alpha credits, mock-first dev keeps this low) | $500–2,000 |
| Tooling (Sentry, domains, mail, status page) | $150 |
| **Total burn excl. salaries** | **≤$3k/mo** |

Salaries dominate; the plan assumes founder-funded/seed for 2 eng. Cloud beta
revenue target by month 9 covers infra + 1 maintainer ([11 §6](11-open-source-strategy.md)).

## 6. Operating cadence

- **Weekly:** metrics review (north star + funnel + triage SLA), Forge Friday.
- **Biweekly:** sprint demo *recorded and posted publicly* (build-in-public is the
  marketing), retro.
- **Monthly:** release + notes, State of the Forge post, eval trend review,
  roadmap re-sort by issue reactions.
- **Quarterly:** restore drill, dependency major-bump window, roadmap doc updates
  (13/14/15 are living documents).

## 7. Top risks & standing mitigations

(Consolidated from docs 02/11/13.) Model-quality dependency → eval suite + tier
routing + provider plurality. Platform-dialect churn → community compiler program +
coverage board. Scope creep → the MVP fence + public "not yet" list. Burnout →
paid maintainers from month 9, triage rotations. Trust (AI + creators' IP) →
open format, export-everything, content policy enforced.

## 8. Launch checklist (the S6 contract)

- [ ] E2E + load + security gates green; error budget dashboard live
- [ ] Self-host path tested clean-room on Linux/macOS/Windows-WSL (timed: <15 min)
- [ ] Docs: README, quickstart video, 20-doc set current, API reference published
- [ ] Seed demo ("The Carrier") ships; onboarding tested on 3 cold users
- [ ] Compiler dialect matrix re-verified against live platforms (dated in coverage board)
- [ ] 20 `good first issue` + 8 `platform/*` issues seeded; triage rota staffed for launch week
- [ ] 5 partner films scheduled; demo GIF in README; Show HN draft peer-reviewed
- [ ] Security: hardening checklist on the hosted alpha; SECURITY.md contact tested end-to-end
- [ ] Rollback rehearsed: previous image redeploy <10 min; status page wired
- [ ] On-call + comms owner named for launch week

## 9. What exists today vs next actions

**In this repo now:** the full design set (docs 01–20), runnable scaffold — DB
models, auth/projects/stories/characters/scenes/prompts/jobs APIs, LLM gateway
(mock/anthropic/openai/ollama), story/character/scene engines, PromptIR + 8
compilers with golden tests, Celery pipeline tasks, Next.js shell, compose stack,
K8s manifests, CI.

**Next 5 PRs (S1 completion):** (1) Alembic initial revision + entrypoint
migration; (2) refresh-rotation table wiring + OAuth GitHub; (3) SSE endpoint
backed by Redis pub/sub (currently poll-based); (4) story-accept flow writing
`entity_versions`; (5) seed_demo.py "The Carrier" fixture.

---

*Previous: [19 · Technical Specifications](19-technical-specifications.md) · Index: [README](../README.md)*
