# 03 · Competitor Analysis

> Snapshot: early 2026. Feature sets in this space change monthly — the *structural*
> positions (closed vs open, single-model vs neutral, story-depth) move slowly and
> are what this analysis is built on.

## 1. The landscape map

```
                        STORY/PIPELINE DEPTH
                               ▲
                               │
              LTX Studio ●     │     ★ STORYFORGE (open, neutral)
            (closed, deep)     │
                               │   ● Saga / NolanAI / Squibler
                Flow (Google)● │     (writing only, no video pipeline)
                               │
 SINGLE-MODEL ◀────────────────┼────────────────▶ MODEL-NEUTRAL
                               │
        Runway / Kling /     ● │ ● ComfyUI (neutral but node-level,
        Pika / Luma / Veo      │    generation-focused, no story layer)
        (generation only)      │ ● PromptBase-class marketplaces
                               │
                               ▼
                        GENERATION/RENDER DEPTH
```

**The empty quadrant is upper-right**: deep story/pipeline intelligence × model
neutrality × open source. That's the StoryForge position.

## 2. Competitor matrix

Legend: ● full · ◐ partial · ○ none

| Capability | **StoryForge** | LTX Studio | Flow (Veo) | Runway | Kling/Higgsfield | Saga/Nolan | ComfyUI | InVideo/Pictory | HeyGen/Synthesia | Opus Clip |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Story/episode generation | ● | ● | ◐ | ○ | ○ | ● | ○ | ◐ template | ○ | ○ |
| Story bible / memory | ● | ◐ | ○ | ○ | ○ | ◐ | ○ | ○ | ○ | ○ |
| Character consistency system | ● | ● | ◐ | ◐ refs | ◐ elements | ○ | ◐ manual | ○ | ● avatars | ○ |
| World building DB | ● | ◐ | ○ | ○ | ○ | ◐ | ○ | ○ | ○ | ○ |
| Shot lists / camera direction | ● | ● | ◐ | ◐ | ◐ | ◐ | ○ | ○ | ○ | ○ |
| **Multi-platform prompt output** | **●** | ○ (own renderer) | ○ (Veo only) | ○ | ○ | ○ | ◐ (own graph) | ○ | ○ | ○ |
| Voiceover scripts/export | ● | ● | ◐ | ○ | ○ | ◐ | ◐ | ● | ● | ◐ |
| Music prompts | ● | ◐ | ○ | ○ | ○ | ○ | ◐ | ◐ stock | ○ | ○ |
| Thumbnails/short-form repurposing | ● | ◐ | ○ | ○ | ◐ | ○ | ○ | ● | ◐ | ● |
| Team roles/review | ● (V2) | ◐ | ○ | ◐ | ○ | ◐ | ○ | ◐ | ● | ◐ |
| Marketplace | ● (V3) | ○ | ○ | ○ | ◐ | ○ | ◐ (workflows) | ◐ templates | ○ | ○ |
| **Open source** | **●** | ○ | ○ | ○ | ○ | ○ | ● | ○ | ○ | ○ |
| **Self-hostable** | **●** | ○ | ○ | ○ | ○ | ○ | ● | ○ | ○ | ○ |
| Own creative data (exportable graph) | ● | ◐ | ◐ | ◐ | ◐ | ◐ | ● | ○ | ○ | ○ |
| Price entry | $0 | ~$15 | Google One AI | $15 | ~$10 | $8–20 | $0 | $20+ | $24+ | $9+ |

## 3. Deep dives (the five that matter)

### LTX Studio (Lightricks) — the closest analog, closed
- **What:** idea→storyboard→generated video in one closed web app; strong character
  casting, shot editing, frame control. Proved the "pipeline product" thesis.
- **Strengths:** polish, integrated rendering, single bill.
- **Structural weaknesses we exploit:** locked to its own/partnered renderers (you
  can't take a scene to Veo); credits-based pricing creators resent; creative graph
  is not exportable in an open format; no self-host, no API ecosystem.
- **Our line:** *"LTX is a studio you rent. StoryForge is a studio you own."*

### Flow / Google (Veo ecosystem)
- **What:** Google's filmmaking tool around Veo — scene builder, ingredients
  (consistent elements), camera controls. Free-ish with Google AI plans.
- **Strengths:** best renderer (Veo), distribution, price bundling.
- **Weaknesses:** Veo-only by design; story tooling is thin; Google product-risk
  (creators remember Stadia/Podcasts); zero interest in exporting to Kling.
- **Our line:** neutral Switzerland. When Veo is the right renderer, we compile
  *great* Veo prompts — and Kling tomorrow if it wins the shot.

### Runway / Kling / Pika / Luma / Higgsfield (generation platforms)
- **What:** the renderers. Some sprout light pipeline features (storyboards,
  references, Higgsfield's marketing-clip flows).
- **Why they don't become us:** their economics push GPU-second consumption, not
  pre-production; multi-platform neutrality is anti-strategic for them. They are
  our **complements** — every improvement they ship raises the value of organized
  prompts. Risk to watch: one of them buying an LTX-class layer.

### Saga / NolanAI / Squibler (AI writing rooms)
- **What:** AI screenwriting/novel tools; some add storyboard images.
- **Gap:** they end at the script. No shot lists for video models, no per-platform
  prompt dialects, no asset pipeline. We overlap on Act 1 and own Acts 2–5.
  Import-from-Fountain/FDX makes them feeders, not threats.

### ComfyUI (the open-source heavyweight)
- **What:** node-graph orchestration for local/hosted generation; massive community.
- **Relationship:** *complement and cautionary tale.* Complement: V3 exporter can
  emit ComfyUI workflow JSON for local-model users. Caution: power-tool UX capped
  its audience to technical users — StoryForge must stay creator-grade (forms and
  buttons, graphs optional).
- **Also proves:** OSS in this space can hit 50k+★ and define a de-facto format.
  That's the playbook for PromptIR.

### Honorable mentions
- **InVideo/Pictory/Lumen5:** template+stock assembly for marketers; different job
  (explainer videos), zero narrative depth.
- **HeyGen/Synthesia:** talking-head avatars for corporate; adjacent, not competing.
- **Opus Clip/Vizard:** long→short repurposing; overlaps only with Module 9 — we
  generate shorts *from the story graph*, they slice existing footage. Potential partner.
- **PromptBase & prompt packs:** validates marketplace demand; no pipeline.
- **Notion/Obsidian templates ("story bible" templates):** the real incumbent for
  Module 1–3 is a docs template + copy-paste. Beating a doc means being faster
  *and* structured.

## 4. Differentiation summary (what only we can say)

1. **One canon, every platform.** The only tool where one scene compiles to
   Veo + Kling + Runway + Pika + Luma + MJ + Flux + SD with consistency enforced.
2. **Open creative graph.** Your story bible is a documented schema in your
   Postgres, exportable to Markdown/JSON forever — not a vendor's database row.
3. **Self-host the whole studio.** `docker compose up` = the entire product, free.
4. **Community-speed platform coverage.** New model? A compiler is ~150 lines + a
   golden test. The platform treadmill is our moat, not our cost center.
5. **BYOK economics.** We never mark up tokens; bring keys, pay vendors directly.

## 5. Moat construction (in defensibility order)

1. **Format gravity** — PromptIR + bible schema as the interchange standard
   (the thing competitors eventually *import*).
2. **Compiler corpus** — accumulated per-platform prompt know-how + golden tests;
   tedious to replicate, compounding weekly via community PRs.
3. **Community** — contributors, template/marketplace creators, tutorial makers.
4. **Cloud convenience** — collab, hosted reliability (the monetization, not the moat).

## 6. Watchlist & triggers

| Event | Response |
| --- | --- |
| LTX/Runway ships multi-platform export | Accelerate marketplace + plugin SDK (community breadth they can't match) |
| OpenAI/Google ships story-bible features | Lean into neutrality + self-host + open format messaging |
| A fork gains traction | Evaluate why (governance? feature?); fix the root cause publicly |
| New major video model (e.g. Veo 4-class) | Compiler PR within 7 days — this *is* the marketing event |

---

*Previous: [02 · Market Research](02-market-research.md) · Next: [04 · Architecture](04-architecture.md)*
