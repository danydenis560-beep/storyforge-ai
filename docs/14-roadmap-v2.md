# 14 · V2 Roadmap — "Writers' Room" (Q4 2026 → H1 2027)

**Thesis:** MVP proved the solo pipeline; V2 makes it *complete* (every sensory
output) and *social* (teams), and turns on revenue (cloud beta). Sequencing favors
whatever launch data says retains creators — this is the default order.

## Themes & epics

### 1 · Full sensory pipeline (Q4 2026)
- **World Builder module**: dedicated editor for the hierarchy (planet→room),
  visual tokens, lore timeline, org/culture sheets, mermaid-style relationship maps;
  world entities become first-class in scene compilation.
- **Music Engine**: per-scene mood arc → Suno/Udio prompt sets (theme, cues, stingers);
  soundtrack plan export.
- **Thumbnail Engine**: per-platform specs (YT/TikTok/IG/FB), image prompts +
  layout/text-overlay suggestions, A/B variant packs, viral-pattern template library.
- **Short-Form Engine**: hooks (5 variants/scene), captions, hashtags, clip plans
  with timestamps; platform-length-aware (15/30/60s).
- **Voice upgrade**: multi-provider export (OpenAI/Azure/Polly/Cartesia), per-character
  voice-profile matching suggestions, pronunciation lexicon per project.

### 2 · AI Director v1 (Q4 2026 → Q1 2027)
Critique/revise loops per [10 §6](10-ai-architecture.md): pacing, dialogue, hook,
stakes rubrics; minimal-diff revisions; director report card per episode; auto-fix
gate restricted to continuity severity=high.

### 3 · Collaboration (Q1 2027)
Roles (owner/admin/writer/artist/editor/reviewer/viewer per [08 §5](08-security-design.md)),
invitations, per-entity comments with resolve, version history UI (diff + revert +
blame), review requests ("ready for review" state machine), activity feed.
*Not yet:* realtime co-editing (V3 — CRDT infra).

### 4 · StoryForge Cloud beta (Q1–Q2 2027)
Managed hosting GA-quality: billing (Stripe), plans per [11 §6](11-open-source-strategy.md),
managed keys with included credits, usage dashboards, webhooks, status page,
SOC 2 prep starts. Self-host → cloud migration importer (and the reverse — exit
freedom is the pitch).

### 5 · Platform expansion (continuous)
Target +6 compilers via community (audio platforms incl. Suno/Udio prompt dialects
formalized, new video models as they ship); importers: Fountain/FDX screenplay,
Notion/Markdown bible import; ComfyUI workflow exporter (bridge to local-model users).

## Quarter map

| | Q4 2026 | Q1 2027 | Q2 2027 |
| --- | --- | --- | --- |
| Pipeline | World Builder, Music, Thumbnails | Shorts, voice multi-provider | polish, importer suite |
| AI | Director critique | Director revise + report card | eval expansion, genre packs v2 |
| Collab | — | roles/comments/versions | review flows |
| Cloud | infra + billing build | private beta | public beta |
| Community | 2 hackathons | ambassador program | "State of the Forge" v1 report |

## Exit criteria for calling it v2.0

Team of 3 produces a 6-episode season with review gates entirely in-app; every
module 1–9 capability from the original spec demo-able; cloud beta ≥1k workspaces,
≥8% paid conversion; churn <6%/mo; 15k★.

---

*Previous: [13 · MVP Roadmap](13-roadmap-mvp.md) · Next: [15 · V3 Roadmap](15-roadmap-v3.md)*
