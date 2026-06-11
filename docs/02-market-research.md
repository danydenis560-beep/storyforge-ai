# 02 · Market Research

> Figures are best-effort estimates compiled from public analyst reports and platform
> disclosures as of early 2026, rounded aggressively. Directionally reliable; verify
> independently before using in fundraising materials.

## 1. Market sizing

### The layers we sit between

```
┌──────────────────────────────────────────────────────────────────┐
│ Creator economy: ~$250B (2024) → ~$480–500B by 2027 (Goldman)    │  demand
├──────────────────────────────────────────────────────────────────┤
│ Video-creation software (editing/motion/tools): ~$10–15B/yr      │  budget pool
├──────────────────────────────────────────────────────────────────┤
│ Generative-AI video tools: ~$0.7–1B (2025) → est. $3–6B by 2030  │  our wave
│ (25–35% CAGR range across Grand View/MarketsandMarkets-class     │
│  estimates; treat as order-of-magnitude)                         │
├──────────────────────────────────────────────────────────────────┤
│ AI image/voice/music tools (MJ ~$200–300M ARR class, ElevenLabs  │  adjacent spend
│ unicorn-scale, Suno/Udio fast-growing): several $B combined      │
└──────────────────────────────────────────────────────────────────┘
```

### TAM / SAM / SOM (cloud monetization; OSS itself is the wedge, not the revenue)

| Level | Definition | Estimate | Basis |
| --- | --- | --- | --- |
| TAM | Creators + teams producing video with AI tooling, globally | ~$8–12B/yr by 2029 | gen-video + adjacent prompt/workflow spend |
| SAM | Narrative/serial AI-video creators & small studios needing pipeline tooling (EN/ES/PT/JP/KR first) | ~$1.2–2B/yr | ~3–5M active AI-video creators × $30–50/mo blended × team multiplier |
| SOM (36 mo) | StoryForge Cloud paid seats | $8–15M ARR | 60–100k cloud users, 8–12% paid conversion, ~$22 ARPU — comparable to OSS-devtool trajectories (n8n, Penpot class) |

**Sanity check from the bottom up:** a single active "faceless channel" operator
already spends $50–200/mo (Midjourney $10–60, Runway $15–95, ElevenLabs $5–99,
Kling/Pika/Luma $10–80, ChatGPT/Claude $20). Pipeline tooling at $19/mo is a
rounding error in that stack *if* it saves hours — willingness-to-pay is not the risk;
becoming the daily habit is.

## 2. Demand signals

| Signal | Evidence (2024–2026) |
| --- | --- |
| "AI film" is a category | Runway's AIFF film festival entries grew ~10x in two years; dedicated AI-film channels with 100k–1M+ subs |
| Faceless-channel industrialization | Entire sub-economy of courses/tools for AI story channels (horror shorts, Reddit-stories, kids' animation, lore explainers) |
| Tool-fatigue complaints | Top recurring asks on r/aivideo & creator Discords: *character consistency*, *organizing prompts*, *keeping scenes coherent* — precisely our modules 1–5 |
| Platform velocity | 2024–25 shipped Veo 3 (native audio), Kling 2.x, Runway Gen-4, Luma Ray2, Pika 2.x — each with new prompt dialects → translation pain compounds |
| Short-form supply chain | YouTube Shorts/TikTok/Reels each report tens of billions of daily views; serialized micro-drama apps (ReelShort class) proved appetite for episodic short video |

## 3. Segmentation & prioritization

| Segment | Size (est.) | Pain intensity | Reachability | Priority |
| --- | --- | --- | --- | --- |
| Faceless channel operators | 500k–1.5M worldwide | ★★★★★ volume + consistency | High (YouTube/Discord/Reddit) | **P0** |
| Indie AI filmmakers | 100–300k | ★★★★★ craft + continuity | High (X, festivals, Discord) | **P0** |
| Hobbyist storytellers | 5–10M curious | ★★★ guidance | Medium (virality-dependent) | P1 (free tier fuel) |
| Agencies & micro-studios | 30–80k orgs | ★★★★ coordination | Medium (outbound + content) | P1 → Team plan |
| Education / brand in-house | large but slow | ★★★ | Low at first | P2 (Enterprise later) |

## 4. Pricing benchmarks (what our users already pay, early 2026)

| Tool | Entry | Mid | Power |
| --- | --- | --- | --- |
| Midjourney | $10 | $30 | $60–120 |
| Runway | $15 | $35 | $95+ |
| Kling | ~$10 | ~$37 | ~$92 |
| ElevenLabs | $5 | $22–99 | $330 |
| Suno | $10 | $30 | — |
| LTX Studio (closest pipeline analog) | ~$15 | ~$35 | $125+ |
| Notion/Docs (where bibles live today) | $0–10 | — | — |

→ Our Free/self-host + **Pro $19/mo** + **Team $49/mo (5 seats)** sits deliberately
below the median single-generation-tool subscription: we're the cheap connective
tissue across expensive renderers. Full plan design: [11 · Open Source Strategy §6](11-open-source-strategy.md).

## 5. Trends we're surfing (and their half-life)

1. **Native audio-video generation** (Veo 3 onward) — collapses VO/SFX into the shot
   prompt → raises the value of one canonical scene spec that includes audio. *Durable.*
2. **Reference-based character consistency** (Kling Elements, Runway references,
   `--cref`-style) — platforms expose knobs; someone must manage the reference
   library. *Durable, accelerating.*
3. **Prompt dialects diverging, not converging** — every lab differentiates via
   control syntax. *Durable ≥3 years; our compiler moat grows with it.*
4. **Serialized micro-content** — episodic shorts monetize; episodic = bible +
   continuity = us. *Durable.*
5. **Agents doing multi-step creative work** — "showrunner mode" expectations will
   rise; our DAG pipeline is the substrate. *Emerging.*

## 6. Risks & counter-positions

| Risk | Likelihood | Mitigation |
| --- | --- | --- |
| Foundation labs ship full pipelines (Flow, LTX-class) and bundle for free | High | They bundle **their own model only**. Multi-platform neutrality + open format + self-host is structurally unavailable to them. |
| Prompt dialects converge → compiler value shrinks | Low-Med | The creative graph (bible/continuity) is the deeper moat; compilers are the wedge. |
| Model APIs restrict third-party prompt tooling | Low | We output text the user pastes; no ToS surface. Connectors (V3) are optional. |
| OSS clone with our schema | Med | Healthy — validates the format. Win on community velocity + cloud convenience. |
| AI-content backlash / platform demonetization of AI media | Med | Story-first positioning (tools for storytellers, not spam mills); provenance/labeling exports (C2PA-friendly metadata). |

## 7. Conclusions → product decisions

1. P0 personas already pay for 4+ tools → **integrate, don't replace**; export
   buttons matter more than embedded generation. *(MVP = prompts + exports.)*
2. Consistency is the #1 voiced pain → **story bible + consistency tokens are the
   MVP core**, not a V2 nicety.
3. Dialect churn is constant → **compilers must be plugin-simple** (one file, one
   test) so the community absorbs the treadmill.
4. The free/self-host tier must be genuinely complete → adoption *is* the
   go-to-market; monetize convenience (cloud, collab), never capability.

---

*Previous: [01 · Product Vision](01-product-vision.md) · Next: [03 · Competitor Analysis](03-competitor-analysis.md)*
