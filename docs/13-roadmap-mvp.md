# 13 · MVP Roadmap — v1.0 "Director's Cut"

**Window:** 12 weeks (mid-June → mid-Sept 2026) · **Team assumption:** 2 full-stack
engineers + 1 founder doing AI/product/community (scales linearly if more).
**Definition:** a solo creator goes from idea → exported, platform-ready prompt
packs with consistent characters, self-hosted or on a hosted alpha.

## 1. Scope fence

| IN (MVP) | OUT (deliberately) |
| --- | --- |
| Story Engine: story/episodes/scenes/dialogue from idea; story bible v1; twists | World Builder UI (world entities exist as data via story gen; no dedicated editor) |
| Character Engine: cards, consistency tokens, relationships, sheet export | Voice *rendering* (we export provider-ready scripts, not audio) |
| Scene Director: breakdowns, shot lists, camera/lighting grammar | Music/Thumbnail/Shorts engines (V2) |
| PromptIR + 8 compilers (Veo, Kling, Runway, Pika, Luma, MJ, Flux, SD) | AI Director critique loops (V2) — basic consistency warnings only |
| Voiceover *scripts* with emotion tags + ElevenLabs export payloads | Teams/roles/comments (V2) |
| Creator Workspace: dashboard, new-production flow, story/character/scene/prompt screens, export center | Marketplace (V3) |
| Auth (email + GitHub OAuth), single-user projects | Realtime collab, mobile |
| Jobs + SSE progress; mock/anthropic/openai/ollama providers; BYOK | Direct platform API connectors |
| docker-compose self-host + hosted alpha (invite) | Kubernetes polish (manifests exist, untuned) |

## 2. Sprint plan (6 × 2 weeks)

| Sprint | Theme | Ships at demo day | Exit gate |
| --- | --- | --- | --- |
| **S1** (wk 1–2) | Skeleton that runs | repo scaffold (✅ done), auth, projects CRUD, models+migrations, mock gateway, CI green, compose up | `curl` through auth→project→story stub; CI <10 min |
| **S2** (wk 3–4) | The spine: idea → story | StoryEngine (story/episodes), jobs+SSE, story screens (outline/editor), bible v1 assembly | live demo: idea → readable 6-ep story in UI <3 min |
| **S3** (wk 5–6) | Characters & consistency | CharacterEngine, consistency tokens, relationship graph, character UI, drift detector v1 (lexical) | Mara Voss's coat survives 20 prompts; sheet exports |
| **S4** (wk 7–8) | Scenes → prompts (the payoff) | SceneEngine shot lists, PromptIR builder, all 8 compilers w/ golden tests, prompt manager UI, copy/export | scene compiles to all 8 platforms <50 ms; warnings render |
| **S5** (wk 9–10) | Round it out | VO scripts + ElevenLabs payloads, export center (bible MD/PDF, prompts CSV/JSON, fountain), onboarding polish, seed demo project | full pipeline E2E test green; new user → export <10 min unassisted (tested on 3 strangers) |
| **S6** (wk 11–12) | Harden & launch | quotas/rate limits, security pass (§08 checklist), docs site, hosted alpha infra, launch content w/ design partners | launch checklist ([20 §8](20-implementation-plan.md)) 100%; 5 partner films exist |

```mermaid
gantt
    dateFormat  YYYY-MM-DD
    title MVP — 12 weeks to v1.0
    section Build
    S1 Skeleton           :2026-06-15, 14d
    S2 Story spine        :14d
    S3 Characters         :14d
    S4 Prompts payoff     :14d
    S5 Round out          :14d
    section Launch
    S6 Harden + launch    :14d
    Public launch         :milestone, 2026-09-07, 0d
```

## 3. Success metrics (90 days post-launch)

North star **Completed Productions/wk ≥ 400**; time-to-magic <10 min median;
pipeline completion >35%; consistency-check pass >95%; W4 retention >25%;
5k★, 40 contributors, ≥2 community compilers merged. (Defined in [01 §7](01-product-vision.md).)

## 4. Risk register

| Risk | L×I | Mitigation |
| --- | --- | --- |
| Story quality underwhelms on weak models | M×H | model-tier routing; ship strongest default; eval suite from S2, not after |
| Compiler dialects stale at launch | M×M | freeze a tested matrix 2 wks pre-launch; dialect re-verify in launch checklist |
| Scope creep into V2 (it's all tempting) | H×H | this doc's fence + a public "not yet" list; founder owns "no" |
| Two-person bus factor | M×H | docs-as-code (this set), no tribal knowledge, everything in PRs |
| LLM cost surprises in hosted alpha | M×M | invite-only alpha, hard budgets, BYOK pushed early |

---

*Previous: [12 · Community Growth](12-community-growth-plan.md) · Next: [14 · V2 Roadmap](14-roadmap-v2.md)*
