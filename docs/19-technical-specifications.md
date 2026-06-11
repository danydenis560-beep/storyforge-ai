# 19 · Technical Specifications

Functional specs with acceptance criteria for the 12 core modules, plus
non-functional requirements, limits, export formats, and telemetry. Each spec
links its primary surface. "AC" = acceptance criteria (testable).

## 1. Module specs

### M1 · Story Engine
Generates story/plot/episodes/dialogue/twists from an idea within genre
conventions; maintains the story bible; supports 12 genres
(action, horror, sci-fi, fantasy, romance, comedy, thriller, documentary,
educational, mystery, anime, drama) via the genre-conventions YAML.
**AC:** idea→story draft job completes <90 s (creative tier); output validates
`STORY_SCHEMA` ≥98% first-try; every scene description passes the
"visualizable" rubric ≥90% on the quality panel; regenerating episode N includes
memory context from episodes <N (verified by planted-fact test); twist endpoint
returns 3 candidates tagged with setup-requirements.

### M2 · Character Engine
Full cards (name/age/background/personality/clothing/appearance/voice/emotional
profile), relationship graph, consistency tokens, sheet export (MD/JSON/PDF).
**AC:** locked appearance fields produce byte-identical token text across all
compilers; editing a locked field flags every affected prompt (count shown)
within 2 s; relationship graph round-trips create/read/delete; sheet PDF renders
non-Latin names correctly.

### M3 · World Builder
Hierarchical entities (planet→country→city→district→building→room +
organization/culture/technology/event/artifact), per-kind attribute schemas,
visual tokens, permanent per-project world DB. **AC:** tree endpoint returns
≤5-level hierarchy in one call <100 ms @1k entities; deleting a parent re-parents
children (never cascades silently); scene compile pulls `location.visual_token`
verbatim.

### M4 · Scene Director
Scene breakdowns (description/mood/lighting/sound/environment) and shot lists
(size/angle/movement/duration/dialogue) using controlled camera grammar.
**AC:** every generated shot uses only enum grammar (no free-text camera verbs);
scene→shots job <45 s; shots renumber stably on insert/delete; output ready for
all 6 video platforms without manual edits in ≥80% of quality-panel samples.

### M5 · Video Prompt Engine (PromptIR + compilers)
Neutral IR compiled to Veo/Kling/Runway/Pika/Luma/MJ/Flux/SD with capability
warnings; 5 intents (cinematic/animation/realistic/commercial/documentary).
**AC:** compile is deterministic (same IR+version → identical output, enforced by
golden tests); <50 ms per shot per platform; 100% of IR features either compiled
or warned (no silent drops — property-based test); adding a compiler touches ≤3
files.

### M6 · Voiceover Engine
Narration + per-character dialogue with emotion/direction tags; export payloads
for ElevenLabs, OpenAI Voice, Cartesia, Azure, Polly. **AC:** every line carries
speaker + emotion; ElevenLabs payload passes their API schema (contract test,
recorded fixtures); per-character voice profile consistently applied across
scenes; podcast/documentary narration modes produce single-narrator scripts.

### M7 · Music Engine
Per-scene/episode mood arcs → Suno/Udio prompt sets (BGM, theme, stingers, SFX
beds, ambience). **AC:** prompts include structure tags ([verse]/[chorus] where
platform-relevant), BPM/key suggestions, and duration targets matching scene
lengths; theme prompt reuses story themes vocabulary (bible-linked).

### M8 · Thumbnail Engine
Per-platform thumbnails (YouTube 1280×720, TikTok 1080×1920, IG 1080×1350, FB)
as image prompts + layout suggestions (focal subject, text zone, emotion) +
template library. **AC:** prompts inject character consistency tokens; layout
spec machine-readable (zones as percentages); 3 variants per request; MJ/Flux/SD
variants compiled via M5.

### M9 · Short-Form Engine
Hooks (5 variants), captions, hashtags, titles, clip plans (scene refs +
timestamps) for TikTok/Shorts/Reels. **AC:** hooks ≤8 words and front-load the
question/threat; hashtag sets split broad/niche/trending-slot; clip plan
durations sum within platform limits (15/30/60 s presets); fast-tier only (cheap).

### M10 · Creator Workspace
Dashboard, story/character/scene/prompt/voice managers, export center
([09](09-ui-ux-design.md)). **AC:** time-to-magic <10 min for a new user (usability-
tested); every AI draft visually distinct until accepted; ⌘K reaches every
entity by name <200 ms; copy-prompt always one click from any prompt view.

### M11 · Team Collaboration (V2)
Roles per [08 §5](08-security-design.md), comments w/ resolve, version
history/diff/revert, review states. **AC:** permission matrix enforced
server-side (authz test sweep); every mutation attributable (who/when/what in
`entity_versions`); reviewer can approve without edit rights; comment→resolve
round-trip notifies the author.

### M12 · Marketplace (V3)
Listings (6 kinds), ratings/reviews, frozen-snapshot acquisition, moderation,
payouts. **AC:** acquired items copy into buyer's project with zero live FKs to
seller data; one review per buyer per item; delisting hides from search but
preserves prior buyers' copies; every listing carries license metadata.

## 2. Non-functional requirements

| Category | Requirement |
| --- | --- |
| Performance | CRUD p95 <300 ms; compile p95 <50 ms/shot/platform; SSE first-event <1 s after enqueue; web LCP <2.5 s on the dashboard |
| Generation latency | story <90 s; scene breakdown <45 s; full 6-ep pipeline <8 min (parallel stages) |
| Availability | cloud 99.9% monthly (API), jobs may degrade to queued; self-host: no promise, graceful restarts (jobs resume/are re-runnable) |
| Capacity (Stage 1 ref. hardware) | 200 rps API on 2×(2 vCPU) pods; 50 concurrent generation jobs on 2×(2 vCPU) workers |
| Browser support | last 2 Chrome/Edge/Firefox/Safari; no IE |
| i18n | UI strings externalized; engine output language per project (en/es/pt/ja/ko launch-tested) |
| Accessibility | WCAG 2.1 AA ([09 §7](09-ui-ux-design.md)) |
| Data durability | RPO ≤24 h self-host default, ≤5 min cloud (PITR); RTO ≤4 h cloud |

## 3. Limits & quotas (defaults; env-tunable)

| Limit | Free/self-host default |
| --- | --- |
| Projects | 3 cloud-free / unlimited self-host |
| Episodes per story · scenes per episode · shots per scene | 50 · 100 · 30 |
| Characters/world entities per project | 200 / 1,000 |
| Idea length · script length | 2k chars · 200k chars |
| Upload size | 25 MB image · 100 MB audio/video ref |
| Concurrent jobs per user | 10 |
| API rate | 300 req/min/user ([08 §7](08-security-design.md) for full table) |

## 4. Export formats

| Export | Format | Contents |
| --- | --- | --- |
| Story bible | MD, PDF | canon facts, characters digest, world digest, timeline, rules, terminology |
| Character sheet | MD, JSON, PDF | full card + consistency token + relationship list |
| Script | Fountain (`.fountain`) | episode screenplay; FDX in V2 |
| Prompt pack | CSV, JSON, TXT-per-platform | prompts + params + warnings + scene/shot refs |
| PromptIR bundle | JSON (`.promptir.json`) | versioned IR documents — the interchange format |
| Shot list | CSV | production-table: scene, shot, size, move, duration, dialogue, status |
| VO pack | JSON per provider | provider-ready payloads + plain-text script |
| Social kit | MD + JSON | hooks, captions, hashtags, titles, clip plan |

All exports are S3 objects with 24 h signed URLs; bundles include a `manifest.json`
(versions, counts, generator fingerprint).

## 5. Telemetry events (product analytics; self-host opt-in)

`user.signed_up` · `project.created {genre, format}` · `pipeline.started/completed
{stages, duration}` · `story.generated/accepted` · `character.locked_fields` ·
`scene.compiled {platforms[]}` · `prompt.copied {platform}` ·
`export.created {format}` · `consistency.warning_shown/applied` ·
`job.failed {kind, error_class}`. Properties never include creative content text.
The funnel `project.created → prompt.copied|export.created` *is* the north-star
instrumentation.

## 6. Versioning contracts

| Surface | Policy |
| --- | --- |
| REST API | `/api/v1`; additive changes free; breaking → v2 + 6-mo overlap |
| PromptIR | semver in every document (`"version": "1.0"`); compilers declare supported range; majors require migration tooling |
| DB | Alembic linear; expand→contract for zero-downtime |
| Engine templates | `TEMPLATE_VERSION` strings; bumps logged in CHANGELOG (affect cache + evals) |
| Plugins (V3) | SDK semver; compatibility matrix published per release |

---

*Previous: [18 · GitHub Repository Structure](18-github-repo-structure.md) · Next: [20 · Implementation Plan](20-implementation-plan.md)*
