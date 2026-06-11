# 15 · V3 Roadmap — "Studio" (H2 2027 → 2028)

**Thesis:** V2 made StoryForge complete for a team; V3 makes it an *economy and a
platform*. Bets are bigger and gated on V2 metrics — each epic lists its
go/no-go signal.

## Epics

### 1 · Marketplace (the economy)
Characters, worlds, templates, prompt packs, thumbnail packs, voice packs —
ratings/reviews, licensing metadata, frozen-snapshot acquisition, seller
dashboards, payouts (Stripe Connect; 8–10% fee), moderation pipeline + DMCA.
*Gate:* ≥30% of V2 users use free templates (proves demand for supply).

### 2 · Plugin SDK (the platform)
Stable extension points — exactly the seams the architecture already has:
`Engine` (new generators), `Compiler` (new platforms), `Exporter` (new formats),
`Importer`. Python entry-point packages + manifest, sandboxed execution policy,
plugin registry with verified publishers, `storyforge plugin install`.
*Gate:* ≥10 community PRs/month sustained against those seams.

### 3 · Direct generation connectors (opt-in automation)
BYOK API connectors that *submit* compiled prompts to platforms with official
APIs (Runway, Kling, Luma, SD endpoints…) and pull results into the asset
library; render-queue UI; per-shot cost preview; retry/seed management.
Strictly optional — paste-workflow remains first-class. *Gate:* legal review per
platform ToS + stable public APIs.

### 4 · Realtime Writers' Room
CRDT co-editing (Yjs) on scripts/scenes, presence, live cursors, session
recording → version checkpoints; WebSocket service extracted per the
[scaling plan](04-architecture.md). *Gate:* ≥25% of cloud revenue from Team plan.

### 5 · Showrunner Mode (the moonshot)
Season-level autonomy: give it a series bible + episode order; it drafts
episode→scenes→shots→prompts overnight, files a "morning report" of decisions +
consistency diffs for human approval. Built on the existing DAG with
checkpointed gates — the agentic layer, not a new system. *Gate:* AI Director
quality-panel scores ≥ human-baseline on 2 consecutive monthly evals.

### 6 · Local & open models
First-class Ollama profiles (engine prompts tuned for open-weight models),
ComfyUI round-trip (export workflow ↔ import renders), optional local embedding
models — the fully-offline studio. *Gate:* community demand signal (top-voted issue cluster).

### 7 · Enterprise & scale
SSO/SAML/SCIM, audit log retention, EU residency, private marketplaces,
SOC 2 Type II, 99.9% SLA, usage analytics API. Stage-3 architecture extractions
(generation service, marketplace service) as load demands.

### 8 · Mobile companion
Review/approve/comment + prompt copy on phone (PWA first); capture ideas →
inbox. Creation stays desktop.

## Sequencing & the year map

| | H2 2027 | H1 2028 |
| --- | --- | --- |
| Economy | Marketplace beta → GA, payouts | private marketplaces |
| Platform | Plugin SDK alpha, registry | verified publishers, connector certification |
| Automation | connectors (2–3 platforms), showrunner alpha | showrunner beta |
| Collab | CRDT beta | GA |
| Trust | SOC 2 Type I | Type II, SLA |

## v3.0 exit picture (the "Studio" claim)

A 10-person studio runs client productions end-to-end: marketplace-sourced world,
plugins for their house export format, overnight showrunner drafts, morning review
on mobile, renders queued through connectors — and a solo creator on a laptop
still gets the whole core free. 50k★, 1M registered creators, marketplace GMV
$250k/mo, cloud ARR $8–12M.

---

*Previous: [14 · V2 Roadmap](14-roadmap-v2.md) · Next: [16 · Contributor Guide](16-contributor-guide.md)*
