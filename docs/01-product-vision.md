# 01 · Product Vision

> **StoryForge AI** — the open-source AI video creation OS.
> Type one idea. Leave with a production.

## 1. The one-sentence pitch

StoryForge turns *"a detective discovers a mysterious package"* into a complete,
internally-consistent video production package — story, characters, world, episodes,
scripts, shot lists, and **ready-to-paste prompts for every major AI generation
platform** — in minutes instead of weeks.

## 2. The problem

AI video generation got astonishing. AI video **production** did not.

A creator making a 5-minute AI film today juggles 6–10 disconnected tools:

```
ChatGPT (story) → Google Docs (script) → Notion (character notes) → Midjourney
(keyframes) → Veo/Kling/Runway (shots) → ElevenLabs (voice) → Suno (music)
→ CapCut (edit) → Canva (thumbnail) → spreadsheet of prompts nobody can find again
```

Four failures compound across that chain:

1. **Consistency collapse.** The detective's coat changes color in shot 14. Her age
   drifts. The city's name mutates. Every platform gets a slightly different
   description because the "source of truth" is the creator's memory.
2. **Prompt-dialect tax.** Veo wants cinematic natural language with audio cues.
   Midjourney wants visual tokens and `--ar 16:9`. Runway wants terse
   camera-first phrasing. Creators hand-translate every scene N times, badly.
3. **No creative memory.** Episode 2 doesn't know what happened in Episode 1.
   Nothing accumulates: no story bible, no world database, no relationship graph.
4. **Pipeline amnesia.** The "project" lives nowhere. Re-rendering scene 3 with a
   new model means archaeology through chat histories.

The generation models are interchangeable commodities racing each other. **The
pre-production layer — where the creative intelligence lives — is the missing
operating system.** That layer should be open, because creators' stories, characters,
and worlds are their assets and should never be locked inside a vendor's database.

## 3. The product

StoryForge is a **creative compiler**. It maintains one canonical creative graph
(story → episodes → scenes → shots, cross-linked to characters, locations, lore)
and compiles it into whatever each downstream AI platform needs.

```
                 ┌──────────────────────────────────────────────┐
   one idea ──▶  │   STORYFORGE: the canonical creative graph   │
                 │  story bible · characters · world · scenes   │
                 └──────────────────┬───────────────────────────┘
                                    │  PromptIR (neutral scene representation)
        ┌──────────┬──────────┬─────┴────┬──────────┬───────────┬─────────┐
        ▼          ▼          ▼          ▼          ▼           ▼         ▼
      Veo        Kling     Runway      Pika      Luma     Midjourney   Suno /
     prompts    prompts    prompts    prompts   prompts    /Flux/SD   ElevenLabs
```

The **magic moment** (must happen in the first 10 minutes of first use): a new user
types a one-line idea and receives a navigable production — clickable characters with
consistent visual identities, a scene list with camera direction, and a "Copy for
Veo" button that just works.

## 4. Who it's for (personas)

| Persona | Who | Core job | What they pay with |
| --- | --- | --- | --- |
| **The Channel Operator** ("Dario") | Runs 2–4 faceless YouTube/TikTok channels, ships 5–20 videos/week | Volume with consistency: same characters, new episodes, fast | Money — already pays for 4+ AI subscriptions; time is the bottleneck |
| **The AI Filmmaker** ("Yuki") | Indie creator making narrative shorts for festivals/X | Craft: precise camera/lighting control, character continuity across a 10-min film | Advocacy — the demanding user whose showcase work markets the tool |
| **The Storyteller** ("Amara") | Novelist/screenwriter exploring visual adaptation, low technical skill | Get from manuscript to "I can see it" without learning prompt dialects | Patience — needs guidance, becomes the most loyal user |
| **The Studio Team** ("Northlight") | 3–15 person agency/animation studio producing client work | Coordination: roles, review gates, versioning, asset reuse across client projects | Real budgets — the Team/Enterprise revenue base |
| **The Developer** ("Sam") | OSS contributor / tool builder | Extend the pipeline: new compilers, engines, exporters | Code — the moat |

## 5. Product pillars (what we never compromise)

1. **Story-first.** Generation platforms render pixels; we own narrative
   intelligence. Every feature starts from "does this make the story better/more
   consistent?", not "does this generate more stuff?"
2. **Model-agnostic, forever.** No blessed platform. PromptIR compiles to all of
   them; when Veo 5 or a brand-new model ships, support is a plugin PR, not a
   rewrite. BYOK (bring-your-own-key) is a first-class citizen.
3. **Consistency is the product.** The story bible is a live database, not a
   document. Every prompt for every platform draws from canonical character/world
   records. Drift is a bug class we test for.
4. **Open core, open format.** The creative graph schema and PromptIR are open
   specifications. Self-hosting is fully functional, not a demo. Creators can
   export everything, always.
5. **Human is the director.** AI drafts, suggests, and critiques; the human
   approves. Every generated artifact is editable, and edits become canon.

## 6. Non-goals (explicitly out of scope)

- ❌ **Not a video editor.** We end at "assets + prompts + edit plan"; CapCut,
  Premiere, and Resolve do timelines better than we ever will. (We export EDL-style
  shot orders instead.)
- ❌ **Not a model host.** We don't run diffusion models; we orchestrate platforms
  that do. (V3 may add *connectors* that call their APIs — still their compute.)
- ❌ **Not a social network.** The marketplace shares creative assets; it is not a feed.
- ❌ **Not a general writing app.** Everything assumes the destination is video.

## 7. North star & metrics

**North star: Completed Productions per week** — a production "completes" when a
user exports ≥1 scene's compiled prompts (or marks it shot). This measures the full
promise, not vanity engagement.

Supporting metrics:

| Metric | Definition | MVP target (90 days post-launch) |
| --- | --- | --- |
| Time-to-magic | signup → first compiled prompt export | < 10 min median |
| Pipeline completion rate | ideas that reach ≥1 exported scene | > 35% |
| Consistency score | automated drift check pass rate across a project's prompts | > 95% |
| W4 retention (creators) | active in week 4 | > 25% |
| GitHub stars / contributors | community heartbeat | 5,000 ★ / 40 contributors |

## 8. Why now (2026)

- Veo 3-class models made *audio-visual* one-prompt shots real; quality crossed the
  "watchable narrative" threshold in 2025.
- Character-reference features (Kling Elements, Runway references, Midjourney
  `--cref`-style) finally make cross-shot consistency *possible* — but only if
  something manages the canonical references. That's us.
- Creator economy spend keeps compounding; "AI filmmaker" became a real job title.
- No open-source player owns pre-production. ComfyUI owns node-graph *generation*;
  the story layer above it is unclaimed.

## 9. Why open source wins this market

1. **Trust:** creators' IP (worlds, characters) must outlive any vendor — open
   schema + self-hosting is the only credible promise.
2. **Coverage:** dozens of generation platforms × monthly prompt-dialect changes is
   a treadmill no closed team can run; a contributor community can.
3. **Distribution:** every AI-film YouTuber explaining their workflow becomes a
   tutorial for us; the tool is shareable in a way subscriptions aren't.
4. **Talent:** the best prompt engineers are hobbyists; the repo is the recruiting
   funnel for the company behind the cloud.

## 10. 3-year picture

- **Year 1:** the default open toolkit for AI-video pre-production; 25k★;
  StoryForge Cloud beta sustains 2 maintainers.
- **Year 2:** the *format* — "exports PromptIR" appears in other tools' feature
  lists; marketplace flywheel begins; 100k registered creators.
- **Year 3:** the OS — plugins, showrunner-mode automation, studio adoption;
  1M+ creators; the company behind it is the GitHub of visual storytelling, not
  the Photoshop of it.

## 11. Brand voice

Cinematic, craftsperson-like, anti-hype. We say "production", "scene", "shot",
"canon" — not "content", "asset blast", "10x". The product speaks like a calm
first AD: *"Scene 3 compiled for Veo. Two continuity warnings."*

---

*Next: [02 · Market Research](02-market-research.md) · [03 · Competitor Analysis](03-competitor-analysis.md)*
