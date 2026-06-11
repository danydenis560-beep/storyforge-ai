# 04 · Complete Architecture

## 1. Architectural principles

1. **Modular monolith first.** One FastAPI deployable with strictly-bounded internal
   modules. Microservices are an extraction we *earn* with scale, not a starting tax.
   Boundaries are enforced now (import-linting, per-module routers) so extraction is
   mechanical later.
2. **Everything generative is async.** LLM calls take 2–90s; no generation inside a
   request handler. CRUD is sync-fast; generation enqueues a job, progress streams
   over SSE.
3. **The graph is the truth.** Postgres holds the canonical creative graph. AI
   outputs are *proposals* written into the graph only on acceptance (or
   auto-accepted in pipeline mode, but always versioned).
4. **Compile, don't template.** Platform prompts are compiled from PromptIR with
   capability checking and warnings — never `f"{vibe} {style}"` string soup.
5. **Run anywhere.** Laptop (compose), single VM, or Kubernetes. No cloud-vendor
   primitives in core (S3 API and Postgres are the only assumed services).
6. **Key-free dev.** `AI_PROVIDER=mock` gives deterministic outputs; every feature,
   test, and CI run works without paid keys.

## 2. System context (C4 level 1)

```mermaid
flowchart LR
    Creator((Creator /
    Team))
    Dev((Plugin
    developer))

    subgraph SF [StoryForge AI]
        WEB[Web App — Next.js]
        API[API — FastAPI]
        WK[Workers — Celery]
    end

    LLM[(LLM providers
    Anthropic · OpenAI · Ollama)]
    GEN[Generation platforms
    Veo · Kling · Runway · Pika
    Luma · MJ · Flux · SD]
    VOICE[Voice/Music
    ElevenLabs · Suno · Udio]

    Creator -->|HTTPS| WEB
    WEB -->|REST + SSE| API
    API --> WK
    WK -->|BYOK API calls| LLM
    Creator -.->|pastes compiled prompts| GEN
    Creator -.->|pastes VO/music prompts| VOICE
    Dev -->|plugins: compilers, engines| API
```

Note the dotted lines: in MVP the **user** carries prompts to generation platforms
(zero ToS/API risk, zero GPU cost). V3 connectors optionally automate that hop.

## 3. Container view (C4 level 2)

```mermaid
flowchart TB
    subgraph Edge
        CDN[CDN / static]
        LB[Ingress / LB]
    end

    subgraph Apps
        WEB["apps/web · Next.js 15
        SSR shell + React UI"]
        API["apps/api · FastAPI
        REST /api/v1 + SSE"]
        WORKER["Celery workers
        generation DAGs"]
        BEAT["Celery beat
        schedules, cleanup"]
    end

    subgraph Data
        PG[("PostgreSQL 16
        + pgvector
        creative graph, auth,
        jobs, marketplace")]
        REDIS[("Redis 7
        queue · cache ·
        rate limits · SSE pub/sub")]
        S3[("S3 / MinIO
        assets, exports,
        character sheets")]
    end

    subgraph AI
        GW["LLM Gateway
        (in-process module)
        providers · fallback ·
        cost ledger · cache"]
    end

    CDN --> WEB
    LB --> WEB
    LB --> API
    WEB -->|fetch| API
    API --> PG
    API --> REDIS
    API --> S3
    API -->|enqueue| REDIS
    WORKER -->|consume| REDIS
    WORKER --> PG
    WORKER --> S3
    WORKER --> GW
    API -->|sync small calls| GW
    GW -->|HTTPS| EXT[Anthropic / OpenAI / Ollama]
    BEAT --> REDIS
```

## 4. Module map (inside `apps/api/storyforge/`)

| Module | Owns | May import | Never imports |
| --- | --- | --- | --- |
| `core/` | config, security, errors | — | anything else |
| `db/` | models, session | core | api, engines |
| `schemas/` | Pydantic DTOs | core | db (keeps DTOs decoupled) |
| `api/` | routers, deps, SSE | schemas, db, engines, promptir, core | workers internals |
| `engines/` | LLM gateway + story/character/world/scene/voice/music/thumbnail/shorts/director | core, schemas, promptir | api, db (engines are pure: graph I/O happens in api/workers) |
| `promptir/` | IR models + compilers | core only | everything else (zero-dependency heart) |
| `workers/` | Celery app, DAG tasks | engines, db, core | api |

**The dependency arrow points inward to `promptir/`** — it's the stable kernel other
projects can vendor.

```mermaid
flowchart LR
    api --> engines --> promptir
    api --> promptir
    workers --> engines
    api --> db
    workers --> db
    engines -. never .-> db
```

## 5. Request lifecycles

### 5a. Synchronous CRUD (e.g. rename a character) — target p95 < 300 ms

```
client → API: PATCH /characters/{id}
  auth middleware (JWT) → RBAC check (project member?)
  → UPDATE + version snapshot (same tx) → 200 JSON
```

### 5b. Generation (e.g. "create story from idea") — async with SSE

```mermaid
sequenceDiagram
    participant U as Web client
    participant A as API
    participant R as Redis
    participant W as Worker
    participant L as LLM Gateway

    U->>A: POST /projects/{id}/stories/generate {idea, genre}
    A->>A: validate, quota check, create GenerationJob(queued)
    A->>R: enqueue task(job_id)
    A-->>U: 202 {job_id}
    U->>A: GET /jobs/{job_id}/events  (SSE)
    W->>R: dequeue
    W->>L: story draft (structured JSON)
    L-->>W: StoryDraft
    W->>R: publish progress 35% "characters"
    A-->>U: event: progress 35%
    W->>L: characters, episode skeletons
    W->>W: consistency pass vs bible
    W->>A: write graph rows + job=succeeded (Postgres)
    W->>R: publish done
    A-->>U: event: done {story_id}
    U->>A: GET /stories/{story_id}
```

Job contract details (states, retries, idempotency keys): [06 · API Design §7](06-api-design.md).

### 5c. Prompt compilation — synchronous (pure function, < 50 ms, no LLM)

`POST /scenes/{id}/prompts/compile?platforms=veo,kling` loads the scene's shots +
bible refs, builds PromptIR, runs each compiler, persists `Prompt` rows, returns
texts + warnings. Deterministic → cacheable → snapshot-testable.

## 6. The pipeline DAG (full "idea → production")

`POST /projects/{id}/pipeline/run` executes the staged graph; every stage is
individually re-runnable and human-editable between runs ("director's gate" mode
pauses at ✋):

```mermaid
flowchart TD
    IDEA[idea + genre + format] --> STORY[story draft ✋]
    STORY --> CHARS[characters ✋] & WORLD[world entities ✋]
    CHARS --> BIBLE[story bible assembly]
    WORLD --> BIBLE
    STORY --> EPS[episode breakdown ✋]
    EPS --> SCENES[scene breakdowns + dialogue ✋]
    BIBLE --> SCENES
    SCENES --> SHOTS[shot lists + camera/lighting]
    SHOTS --> IR[PromptIR build + consistency check]
    IR --> P1[video prompts ×platforms] & P2[image/keyframe prompts] & P3[VO scripts] & P4[music prompts] & P5[thumbnail + shorts pack]
    P1 & P2 & P3 & P4 & P5 --> EXPORT[export center]
```

Stage outputs are graph writes; re-running a stage creates new versions, never
destroys accepted canon.

## 7. Data architecture (summary — full design in [05](05-database-design.md))

- **Postgres**: source of truth. JSONB for flexible creative attributes
  (personality, appearance, IR), columns+FKs for everything queried/joined.
- **pgvector**: embeddings for story memory (scene/lore retrieval) — one extension,
  no second vector DB to operate.
- **Redis**: Celery broker/results, SSE pub/sub fan-out, rate-limit buckets,
  hot-cache for bible context blocks (keyed by `project_id:bible_version` — content-
  addressed, so never stale).
- **S3**: immutable artifacts (exports, character sheets, uploaded refs);
  DB stores keys + SHA-256, never bytes.

## 8. Scaling path (deliberate, staged)

| Stage | Users | Topology | The change that gets you there |
| --- | --- | --- | --- |
| 0 | 1–100 (self-host) | docker compose, 1 box | — (this repo, day one) |
| 1 | 10k | K8s: 2×API, 2×worker, managed PG/Redis | HPA on API CPU + queue depth; CDN on web |
| 2 | 100k | + read replicas, pgbouncer, worker pools per queue (`interactive` vs `batch`), Redis cluster | split LLM-bound vs CPU-bound queues; per-team rate limiting |
| 3 | 1M+ | extract services along existing module seams: `generation` (workers+gateway), `marketplace`, `realtime` (collab WS); Postgres partitioning (jobs, analytics by month); multi-region read | the monolith's module map *is* the service map — extraction is repackaging, not rewrite |

What we deliberately do **not** build early: event sourcing, CQRS, multi-region
writes, a service mesh. The version-snapshot table gives us audit/undo without
event-sourcing complexity.

## 9. Cross-cutting concerns

| Concern | Approach |
| --- | --- |
| Observability | structlog JSON logs w/ request-id; OpenTelemetry traces (API→worker→LLM spans); Prometheus metrics (`job_duration`, `llm_tokens_total`, `compile_warnings_total`); Sentry |
| Caching | LLM response cache (Redis, keyed by template-version+input hash, opt-in per engine); bible context cache; HTTP caching on public marketplace reads |
| Rate limiting | Redis token buckets: per-IP (auth), per-user (API), per-team (LLM tokens/day) — see [08 §7](08-security-design.md) |
| Migrations | Alembic, expand→migrate→contract discipline for zero-downtime |
| Feature flags | simple DB-backed flags table read at login (no SaaS dependency in OSS core) |
| i18n | UI strings via next-intl from day one; engine output language is a project setting passed to prompts |

## 10. Architecture Decision Records

| # | Decision | Alternatives | Why |
| --- | --- | --- | --- |
| ADR-1 | **Modular monolith** (FastAPI) | microservices; serverless | 2-pizza team, one deployable, self-host simplicity; seams pre-cut for extraction (§8) |
| ADR-2 | **PromptIR compiler pattern** | per-platform templates; LLM-rewrites-per-platform | deterministic, testable (golden snapshots), free of per-call LLM cost/latency; platform knowledge accumulates as *code reviewable by community* |
| ADR-3 | **Postgres + pgvector** | Pinecone/Qdrant/Weaviate | one database to operate/self-host; our retrieval corpus per project is small (10²–10⁴ chunks) — pgvector is far past sufficient |
| ADR-4 | **Celery + Redis** | arq, Dramatiq, Temporal | boring & known by contributors; Temporal reconsidered at Stage 2+ if DAG complexity demands it |
| ADR-5 | **BYOK-first LLM gateway, in-process** | proxy services (LiteLLM server) | no extra deployable for self-hosters; provider protocol is ~1 page; LiteLLM-style lib can back it later without API change |
| ADR-6 | **SSE for job progress** (WS only for V3 collab) | WebSockets everywhere | SSE survives proxies/serverless, trivial client, unidirectional fits jobs; CRDT collab genuinely needs WS — added when collab lands |
| ADR-7 | **REST + OpenAPI-generated TS client** | GraphQL; tRPC | lowest contributor friction, FastAPI gives the spec for free; no resolver N+1 culture; tRPC couples to TS monorepo |
| ADR-8 | **MIT license, open-core boundary at "collab cloud"** | AGPL, BSL | adoption-maximizing; defensive layer is trademark + cloud + velocity, not copyleft (full reasoning: [11 §2](11-open-source-strategy.md)) |
| ADR-9 | **User-carries-prompts in MVP** (no platform APIs) | direct generation integrations | zero API-ToS risk, zero GPU margin trap, ships 6 months sooner; connectors are V3 opt-in |
| ADR-10 | **Version snapshots over event sourcing** | ES/CQRS | undo/history/blame with one table and zero conceptual overhead for contributors |

---

*Previous: [03 · Competitor Analysis](03-competitor-analysis.md) · Next: [05 · Database Design](05-database-design.md)*
