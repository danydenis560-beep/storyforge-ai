# 06 · API Design

REST over HTTPS at `/api/v1`. FastAPI serves the live OpenAPI spec at `/docs`
(Swagger) and `/api/v1/openapi.json`; the typed TS client in `apps/web/src/lib/`
is generated from it.

## 1. Conventions

| Concern | Rule |
| --- | --- |
| Versioning | URL prefix `/api/v1`; breaking changes → `/api/v2` with ≥6-month overlap |
| Auth | `Authorization: Bearer <access_jwt>` (15 min TTL) + refresh rotation |
| IDs | UUIDs; clients treat them as opaque strings |
| Pagination | cursor-based: `?limit=50&cursor=…`; responses: `{"items": [...], "next_cursor": "…"}` |
| Errors | RFC 9457 problem+json (below) |
| Idempotency | mutating generation endpoints accept `Idempotency-Key` header; retried keys return the original job |
| Rate limits | `X-RateLimit-Limit/Remaining/Reset` headers; `429` + `Retry-After` |
| Naming | plural nouns; sub-resources nested one level max; verbs only for non-CRUD actions as `POST …/{action}` |
| Timestamps | ISO-8601 UTC (`2026-06-11T14:30:00Z`) |

### Error shape (RFC 9457)

```json
{
  "type": "https://storyforge.dev/errors/quota-exceeded",
  "title": "Monthly generation quota exceeded",
  "status": 429,
  "detail": "Team 'northlight' used 1,000,000/1,000,000 LLM tokens this period.",
  "instance": "/api/v1/projects/9f1c…/stories/generate",
  "request_id": "req_8Yh2k"
}
```

Stable `type` slugs: `validation-error`, `unauthorized`, `forbidden`, `not-found`,
`conflict`, `quota-exceeded`, `provider-error`, `consistency-violation`, `rate-limited`.

## 2. Authentication flows

### Email + password

```
POST /auth/register {email, password, display_name} → 201 {user} + token pair
POST /auth/login    {email, password}               → 200 {access_token, refresh_token, expires_in}
POST /auth/refresh  {refresh_token}                 → 200 new pair (old refresh revoked — rotation)
POST /auth/logout   {refresh_token}                 → 204 (revokes the token family)
GET  /auth/me                                       → 200 {user, teams[], plan}
```

Refresh **rotation with reuse detection**: each refresh issues a new token in the
same `family_id`; presenting a *previously used* token revokes the whole family
(stolen-token defense). See [08 §4](08-security-design.md).

### OAuth (GitHub, Google) — authorization-code + PKCE

```mermaid
sequenceDiagram
    participant B as Browser
    participant W as Web app
    participant A as API
    participant G as GitHub

    B->>W: click "Continue with GitHub"
    W->>A: GET /auth/oauth/github/start
    A-->>B: 302 github.com/authorize?code_challenge=…&state=…
    B->>G: authenticate + consent
    G-->>B: 302 /auth/oauth/github/callback?code=…&state=…
    B->>A: callback hits API
    A->>G: exchange code (+verifier) for GH token
    A->>G: GET /user (id, email)
    A->>A: upsert users + oauth_accounts
    A-->>B: 302 web app with one-time auth code
    W->>A: POST /auth/oauth/exchange {code} → token pair
```

## 3. Endpoint catalog

### Auth & account
| Method | Path | Notes |
| --- | --- | --- |
| POST | `/auth/register` `/auth/login` `/auth/refresh` `/auth/logout` | above |
| GET | `/auth/me` | profile + memberships |
| GET | `/auth/oauth/{provider}/start` · `/callback` · POST `/auth/oauth/exchange` | github\|google |
| GET/POST/DELETE | `/account/provider-keys` | BYOK keys (write-only; GET returns `last4` + label only) |
| GET | `/account/usage` | quota meters |

### Projects & teams
| Method | Path | Notes |
| --- | --- | --- |
| GET/POST | `/projects` | list mine / create |
| GET/PATCH/DELETE | `/projects/{id}` | soft delete |
| GET/PUT | `/projects/{id}/settings` | language, default platforms, aspect ratio |
| GET/POST | `/teams` · `/teams/{id}/members` | roles per [08 §5](08-security-design.md) |
| PATCH/DELETE | `/teams/{id}/members/{user_id}` | change role / remove |

### Story Engine
| Method | Path | Notes |
| --- | --- | --- |
| POST | `/projects/{id}/stories/generate` | **async** → 202 job (idea → full draft) |
| GET/POST | `/projects/{id}/stories` | |
| GET/PATCH/DELETE | `/stories/{id}` | |
| POST | `/stories/{id}/episodes/generate` | async; `{count, arc_notes}` |
| GET/POST | `/stories/{id}/episodes` · GET/PATCH/DELETE `/episodes/{id}` | |
| POST | `/stories/{id}/twists/generate` | sync-ish small call: 3 twist candidates |
| GET | `/stories/{id}/bible` · POST `/stories/{id}/bible/rebuild` | latest bible / re-assemble (async) |
| GET | `/stories/{id}/timeline` | chronological event list from bible |

### Character Engine
| Method | Path | Notes |
| --- | --- | --- |
| POST | `/projects/{id}/characters/generate` | async; `{brief, role, count}` |
| GET/POST | `/projects/{id}/characters` · GET/PATCH/DELETE `/characters/{id}` | PATCH regenerates `consistency_token` when appearance changes |
| GET | `/characters/{id}/sheet?format=md\|json\|pdf` | export character sheet |
| GET/POST/DELETE | `/projects/{id}/relationships` | relationship graph edges |

### World Builder
| Method | Path | Notes |
| --- | --- | --- |
| POST | `/projects/{id}/world/generate` | async; seed from story or brief |
| GET/POST | `/projects/{id}/world` | `?kind=city&parent_id=…` filters |
| GET/PATCH/DELETE | `/world/{id}` | |
| GET | `/projects/{id}/world/tree` | full hierarchy in one call |

### Scene Director & shots
| Method | Path | Notes |
| --- | --- | --- |
| POST | `/episodes/{id}/scenes/generate` | async scene breakdown |
| GET/POST | `/episodes/{id}/scenes` · GET/PATCH/DELETE `/scenes/{id}` | |
| POST | `/scenes/{id}/shots/generate` | async shot list w/ camera + lighting |
| GET/POST | `/scenes/{id}/shots` · GET/PATCH/DELETE `/shots/{id}` | |
| POST | `/scenes/{id}/director/review` | async AI Director critique (pacing/dialogue/hook) |

### Prompt Engine (sync — pure compilation)
| Method | Path | Notes |
| --- | --- | --- |
| POST | `/scenes/{id}/prompts/compile` | body: `{platforms: [...], kinds: [...]}` → compiled for every shot |
| POST | `/shots/{id}/prompts/compile` | single shot |
| GET | `/projects/{id}/prompts` | prompt manager list (`?platform=&kind=&scene_id=`) |
| GET | `/promptir/platforms` | capability profiles of all registered compilers (public) |
| POST | `/promptir/compile` | bring-your-own IR JSON → compiled (public dev tool, rate-limited) |

### Voice, music, thumbnails, shorts
| Method | Path | Notes |
| --- | --- | --- |
| POST | `/scenes/{id}/voiceovers/generate` | async; narration + per-character lines, emotion-tagged |
| GET/PATCH | `/scenes/{id}/voiceovers` · `/voiceovers/{id}` | |
| GET | `/voiceovers/{id}/export?provider=elevenlabs\|openai\|azure\|polly\|cartesia` | provider-ready payload |
| POST | `/stories/{id}/music/generate` | async → Suno/Udio prompt set per scene mood |
| POST | `/episodes/{id}/thumbnails/generate` | async → image prompts + layout suggestions (per platform) |
| POST | `/episodes/{id}/shorts/generate` | async → hooks, captions, hashtags, clip plan |

### Jobs & pipeline
| Method | Path | Notes |
| --- | --- | --- |
| GET | `/jobs/{id}` | status, progress, output refs |
| GET | `/jobs/{id}/events` | **SSE** progress stream |
| POST | `/jobs/{id}/cancel` | best-effort |
| GET | `/projects/{id}/jobs` | history |
| POST | `/projects/{id}/pipeline/run` | full DAG; body: `{from_stage, gates: "auto"\|"manual"}` |

### Assets, templates, marketplace, export
| Method | Path | Notes |
| --- | --- | --- |
| POST | `/projects/{id}/assets/presign` | → presigned PUT URL (direct-to-S3) |
| POST | `/projects/{id}/assets/confirm` | register uploaded object (server verifies head+sha) |
| GET/DELETE | `/projects/{id}/assets` · `/assets/{id}` | GET returns presigned GET URLs |
| GET/POST | `/templates` · GET/PATCH/DELETE `/templates/{id}` | `?kind=&public=true` |
| GET | `/marketplace/items` | public; full-text + facet filters |
| POST | `/marketplace/items` · `/items/{id}/publish` | publish runs moderation pipeline |
| POST | `/marketplace/items/{id}/acquire` | free: instant copy-into-project; paid: checkout session |
| GET/POST | `/marketplace/items/{id}/reviews` | one per buyer |
| POST | `/projects/{id}/export` | async; `{format: bible_md\|bible_pdf\|prompts_csv\|prompts_json\|fountain\|shotlist_csv\|promptir_bundle}` → S3 download link |

### Collaboration (V2) & system
| Method | Path | Notes |
| --- | --- | --- |
| GET/POST | `/projects/{id}/comments` · PATCH `/comments/{id}` | `{resolved: true}` |
| GET | `/{entity}/{id}/versions` · POST `/{entity}/{id}/revert` | `{to_version}` |
| GET | `/healthz` `/readyz` | liveness/readiness (no auth, no version prefix) |

**Total surface: ~70 endpoints.** Anything not listed (admin, billing webhooks) is
documented in the OpenAPI spec only.

## 4. Worked examples (canonical project: *The Carrier*)

### 4.1 Generate a story from an idea

```http
POST /api/v1/projects/9f1c2a/stories/generate
Authorization: Bearer eyJ…
Idempotency-Key: 7d1e44c0-aa10-4b3f-9b6e-2f4a
Content-Type: application/json

{
  "idea": "A story about a detective who discovers a mysterious package.",
  "genre": "mystery",
  "format": "series",
  "episodes": 6,
  "tone": "neo-noir, rain-soaked, slow-burn",
  "language": "en"
}
```

```http
HTTP/1.1 202 Accepted
Location: /api/v1/jobs/0b7e19

{"job_id": "0b7e19", "status": "queued", "kind": "story",
 "events_url": "/api/v1/jobs/0b7e19/events"}
```

SSE stream (`GET /jobs/0b7e19/events`):

```
event: progress
data: {"progress": 20, "stage": "story_draft"}

event: progress
data: {"progress": 55, "stage": "characters"}

event: progress
data: {"progress": 80, "stage": "consistency_check"}

event: done
data: {"status": "succeeded", "output": {"story_id": "a3d2f1",
       "character_ids": ["c1aa..", "c2bb.."], "episode_ids": ["e1..","e2.."]}}
```

Result (`GET /stories/a3d2f1`):

```json
{
  "id": "a3d2f1",
  "title": "The Carrier",
  "logline": "When a package with no sender appears on her doorstep, a disgraced detective must deliver it across a city that wants them both to disappear.",
  "genre": "mystery",
  "themes": ["guilt", "identity", "who watches the couriers"],
  "tone": "neo-noir, rain-soaked, slow-burn",
  "structure": "episodic",
  "synopsis": "Port Halden, present day. Ex-detective Mara Voss…",
  "source_idea": "A story about a detective who discovers a mysterious package.",
  "status": "draft",
  "created_at": "2026-06-11T14:30:00Z"
}
```

### 4.2 Compile a scene for two platforms (sync)

```http
POST /api/v1/scenes/77ab21/prompts/compile
Content-Type: application/json

{"platforms": ["veo", "midjourney"], "kinds": ["video", "keyframe"]}
```

```json
{
  "scene_id": "77ab21",
  "results": [
    {
      "shot_id": "s1-01", "shot_number": 1, "platform": "veo", "kind": "video",
      "content": "Cinematic neo-noir scene, night. EXT: a rain-soaked brownstone doorstep in Port Halden's harbor district, sodium streetlights reflecting off wet asphalt. Mara Voss — a woman in her late 40s, sharp gray eyes, short silver-streaked black hair, worn charcoal trench coat over a navy turtleneck, faded scar through her left eyebrow — crouches over a brown paper package, string-tied, no postage. She looks up slowly, scanning the empty street. Camera: slow dolly-in from medium to close-up, eye level, 35mm, shallow depth of field. Lighting: hard sodium key from the streetlamp, cool blue fill from a flickering shop sign. Audio: steady rain, distant foghorn, a single low cello note as she touches the package. Mara whispers: \"No sender. Of course.\"",
      "params": {"duration_s": 8, "aspect_ratio": "16:9"},
      "warnings": []
    },
    {
      "shot_id": "s1-01", "platform": "midjourney", "kind": "keyframe",
      "content": "neo-noir film still, rain-soaked brownstone doorstep at night, woman late 40s sharp gray eyes short silver-streaked black hair charcoal trench coat scar through left eyebrow, crouched over string-tied brown paper package, sodium streetlight reflections on wet asphalt, cinematic lighting, shallow depth of field, 35mm --ar 16:9 --style raw --v 7",
      "params": {"ar": "16:9", "style": "raw", "v": "7"},
      "warnings": ["midjourney is image-only: dialogue and audio cues omitted"]
    }
  ]
}
```

Note: the bolded character description is **not stored in the prompt** — it's
injected at compile time from `characters.consistency_token`. Change Mara's coat
once; every future prompt on every platform updates.

### 4.3 Quota error

```json
{
  "type": "https://storyforge.dev/errors/quota-exceeded",
  "title": "Monthly generation quota exceeded",
  "status": 429,
  "detail": "Free plan includes 50 generations/month. Resets 2026-07-01. Add your own API key (BYOK) for unlimited self-powered generations.",
  "request_id": "req_x91k2"
}
```

## 5. Webhooks (cloud, V2)

Configured per team: `POST team.webhook_url` with HMAC-SHA256 signature header
`X-StoryForge-Signature: t=<ts>,v1=<hex>`. Events: `job.succeeded`, `job.failed`,
`export.ready`, `comment.created`, `marketplace.sale`. Retries: 5× exponential
backoff, dead-letter after 24 h.

## 6. SDK & codegen

- TS client: `pnpm openapi` regenerates `apps/web/src/lib/client/` from the running
  API spec — CI fails when the checked-in client drifts.
- Python SDK (`storyforge-sdk`) published from the same spec (V2).
- Public spec mirrored at `https://api.storyforge.dev/api/v1/openapi.json`.

## 7. Async job contract

| State | Meaning |
| --- | --- |
| `queued → running → succeeded` | happy path |
| `failed` | terminal; `error` populated; retried client-side only via new Idempotency-Key |
| `cancelled` | via `/cancel`; partial graph writes are kept and marked `draft` |

Workers send heartbeats; a job with no heartbeat for 120 s is marked failed by a
sweeper (Celery beat). SSE reconnects with `Last-Event-ID` resume.

---

*Previous: [05 · Database Design](05-database-design.md) · Next: [07 · Folder Structure](07-folder-structure.md)*
