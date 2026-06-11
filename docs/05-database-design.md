# 05 · Database Design

PostgreSQL 16 + `pgvector`. One database, one schema (`public`), Alembic-managed.
SQLAlchemy models live in [`apps/api/storyforge/db/models.py`](../apps/api/storyforge/db/models.py).

## 1. Design rules

1. **IDs:** `uuid` PKs, generated app-side as UUIDv7 (time-ordered → friendly B-tree
   locality); `gen_random_uuid()` as DB default fallback.
2. **Columns vs JSONB:** anything filtered/joined/aggregated is a column; open-ended
   creative attributes (personality, appearance, IR documents) are validated-by-
   Pydantic JSONB. JSONB fields each have exactly one owning Pydantic schema —
   no free-form writes.
3. **Tenancy:** every creative row carries `project_id`; every access path checks
   project membership (owner / team / project member). Cross-project FKs are
   forbidden except marketplace snapshots (which *copy*, never reference).
4. **Soft deletes** (`deleted_at`) only on user-facing creative entities (projects →
   shots, characters…); hard deletes for auth/system rows. A nightly job purges
   soft-deleted rows after 30 days (GDPR-friendly).
5. **Versioning:** mutations to creative entities write a snapshot row to
   `entity_versions` in the same transaction (SQLAlchemy event hook).
6. **Timestamps:** `created_at` / `updated_at` `timestamptz` everywhere, UTC.

## 2. Entity-relationship diagram

```mermaid
erDiagram
    users ||--o{ oauth_accounts : has
    users ||--o{ refresh_tokens : has
    users ||--o{ provider_keys : "BYOK keys"
    users ||--o{ teams : owns
    teams ||--o{ team_members : has
    users ||--o{ team_members : joins
    users ||--o{ projects : owns
    teams |o--o{ projects : "optionally owns"
    projects ||--o{ project_members : "direct shares"
    projects ||--o{ stories : contains
    projects ||--o{ characters : contains
    projects ||--o{ world_entities : contains
    projects ||--o{ assets : contains
    projects ||--o{ generation_jobs : runs
    stories ||--o{ story_bibles : "versioned bible"
    stories ||--o{ episodes : has
    episodes ||--o{ scenes : has
    scenes ||--o{ shots : has
    scenes ||--o{ voiceovers : has
    characters ||--o{ character_relationships : "a-side"
    characters ||--o{ voiceovers : speaks
    world_entities ||--o{ world_entities : "parent of"
    scenes }o--o| world_entities : "located at"
    shots ||--o{ prompts : "compiled into"
    users ||--o{ templates : creates
    users ||--o{ marketplace_items : sells
    marketplace_items ||--o{ marketplace_reviews : receives
    projects ||--o{ embeddings : "story memory"
    projects ||--o{ comments : discussion
    projects ||--o{ entity_versions : history
```

## 3. DDL (canonical reference)

> Alembic autogenerates from the SQLAlchemy models; this DDL is the human-readable
> contract. Types: `uuid`, `text`, `timestamptz`, `jsonb`, `vector(1536)`.

### 3.1 Identity & access

```sql
CREATE TABLE users (
    id              uuid PRIMARY KEY DEFAULT gen_random_uuid(),
    email           citext UNIQUE NOT NULL,
    password_hash   text,                          -- NULL for OAuth-only accounts (argon2id)
    display_name    text NOT NULL,
    avatar_url      text,
    locale          text NOT NULL DEFAULT 'en',
    plan            text NOT NULL DEFAULT 'free',  -- free|pro|team|enterprise (cloud only)
    is_active       boolean NOT NULL DEFAULT true,
    email_verified_at timestamptz,
    created_at      timestamptz NOT NULL DEFAULT now(),
    updated_at      timestamptz NOT NULL DEFAULT now()
);

CREATE TABLE oauth_accounts (
    id               uuid PRIMARY KEY DEFAULT gen_random_uuid(),
    user_id          uuid NOT NULL REFERENCES users(id) ON DELETE CASCADE,
    provider         text NOT NULL,                -- github|google
    provider_user_id text NOT NULL,
    created_at       timestamptz NOT NULL DEFAULT now(),
    UNIQUE (provider, provider_user_id)
);

CREATE TABLE refresh_tokens (                      -- rotation family per session
    id           uuid PRIMARY KEY DEFAULT gen_random_uuid(),
    user_id      uuid NOT NULL REFERENCES users(id) ON DELETE CASCADE,
    family_id    uuid NOT NULL,                    -- reuse-detection group
    token_hash   text NOT NULL,                    -- sha256; raw token never stored
    expires_at   timestamptz NOT NULL,
    revoked_at   timestamptz,
    user_agent   text,
    created_at   timestamptz NOT NULL DEFAULT now()
);
CREATE INDEX ON refresh_tokens (user_id, family_id);

CREATE TABLE provider_keys (                       -- BYOK, envelope-encrypted
    id            uuid PRIMARY KEY DEFAULT gen_random_uuid(),
    user_id       uuid NOT NULL REFERENCES users(id) ON DELETE CASCADE,
    provider      text NOT NULL,                   -- anthropic|openai|elevenlabs|...
    label         text NOT NULL DEFAULT 'default',
    ciphertext    bytea NOT NULL,                  -- AES-256-GCM(data_key, api_key)
    enc_data_key  bytea NOT NULL,                  -- data key wrapped by master key
    key_version   int  NOT NULL DEFAULT 1,         -- master-key rotation pointer
    last_used_at  timestamptz,
    created_at    timestamptz NOT NULL DEFAULT now(),
    UNIQUE (user_id, provider, label)
);
```

### 3.2 Teams & projects

```sql
CREATE TABLE teams (
    id         uuid PRIMARY KEY DEFAULT gen_random_uuid(),
    name       text NOT NULL,
    slug       citext UNIQUE NOT NULL,
    owner_id   uuid NOT NULL REFERENCES users(id),
    plan       text NOT NULL DEFAULT 'free',
    created_at timestamptz NOT NULL DEFAULT now(),
    updated_at timestamptz NOT NULL DEFAULT now()
);

CREATE TABLE team_members (
    team_id    uuid NOT NULL REFERENCES teams(id) ON DELETE CASCADE,
    user_id    uuid NOT NULL REFERENCES users(id) ON DELETE CASCADE,
    role       text NOT NULL DEFAULT 'writer',     -- owner|admin|writer|artist|editor|reviewer|viewer
    created_at timestamptz NOT NULL DEFAULT now(),
    PRIMARY KEY (team_id, user_id)
);

CREATE TABLE projects (
    id          uuid PRIMARY KEY DEFAULT gen_random_uuid(),
    owner_id    uuid NOT NULL REFERENCES users(id),
    team_id     uuid REFERENCES teams(id),
    title       text NOT NULL,
    description text NOT NULL DEFAULT '',
    genre       text NOT NULL DEFAULT 'drama',     -- action|horror|scifi|fantasy|romance|comedy|thriller|documentary|educational|mystery|anime|drama
    format      text NOT NULL DEFAULT 'short_film',-- short_film|series|shorts_channel|music_video|commercial|documentary
    status      text NOT NULL DEFAULT 'active',    -- active|archived
    settings    jsonb NOT NULL DEFAULT '{}',       -- ProjectSettings: language, default platforms, aspect ratio, style presets
    created_at  timestamptz NOT NULL DEFAULT now(),
    updated_at  timestamptz NOT NULL DEFAULT now(),
    deleted_at  timestamptz
);
CREATE INDEX ON projects (owner_id) WHERE deleted_at IS NULL;
CREATE INDEX ON projects (team_id)  WHERE deleted_at IS NULL;

CREATE TABLE project_members (                     -- direct shares outside team
    project_id uuid NOT NULL REFERENCES projects(id) ON DELETE CASCADE,
    user_id    uuid NOT NULL REFERENCES users(id) ON DELETE CASCADE,
    role       text NOT NULL DEFAULT 'writer',
    created_at timestamptz NOT NULL DEFAULT now(),
    PRIMARY KEY (project_id, user_id)
);
```

### 3.3 The creative graph

```sql
CREATE TABLE stories (
    id         uuid PRIMARY KEY DEFAULT gen_random_uuid(),
    project_id uuid NOT NULL REFERENCES projects(id) ON DELETE CASCADE,
    title      text NOT NULL,
    logline    text NOT NULL DEFAULT '',
    synopsis   text NOT NULL DEFAULT '',
    genre      text NOT NULL,
    themes     text[] NOT NULL DEFAULT '{}',
    tone       text NOT NULL DEFAULT '',
    structure  text NOT NULL DEFAULT 'three_act',  -- three_act|heros_journey|kishotenketsu|episodic|anthology
    status     text NOT NULL DEFAULT 'draft',      -- draft|in_progress|complete
    source_idea text NOT NULL DEFAULT '',          -- the original one-liner, preserved
    created_at timestamptz NOT NULL DEFAULT now(),
    updated_at timestamptz NOT NULL DEFAULT now(),
    deleted_at timestamptz
);
CREATE INDEX ON stories (project_id) WHERE deleted_at IS NULL;

CREATE TABLE story_bibles (                        -- assembled canon, versioned
    id         uuid PRIMARY KEY DEFAULT gen_random_uuid(),
    story_id   uuid NOT NULL REFERENCES stories(id) ON DELETE CASCADE,
    version    int  NOT NULL,
    content    jsonb NOT NULL,                     -- BibleDoc: canon facts, timeline, lore, rules, relationships digest
    created_by uuid REFERENCES users(id),
    created_at timestamptz NOT NULL DEFAULT now(),
    UNIQUE (story_id, version)
);

CREATE TABLE characters (
    id                uuid PRIMARY KEY DEFAULT gen_random_uuid(),
    project_id        uuid NOT NULL REFERENCES projects(id) ON DELETE CASCADE,
    name              text NOT NULL,
    role              text NOT NULL DEFAULT 'supporting', -- protagonist|antagonist|supporting|minor
    age               text NOT NULL DEFAULT '',
    background        text NOT NULL DEFAULT '',
    personality       jsonb NOT NULL DEFAULT '{}',  -- traits, motivations, fears, speech style, emotional profile
    appearance        jsonb NOT NULL DEFAULT '{}',  -- face, hair, build, clothing, distinguishing marks
    voice_profile     jsonb NOT NULL DEFAULT '{}',  -- pitch, pace, accent, provider voice ids
    consistency_token text NOT NULL DEFAULT '',     -- canonical visual descriptor block injected into prompts
    reference_asset_ids uuid[] NOT NULL DEFAULT '{}',
    created_at        timestamptz NOT NULL DEFAULT now(),
    updated_at        timestamptz NOT NULL DEFAULT now(),
    deleted_at        timestamptz
);
CREATE INDEX ON characters (project_id) WHERE deleted_at IS NULL;

CREATE TABLE character_relationships (
    id           uuid PRIMARY KEY DEFAULT gen_random_uuid(),
    project_id   uuid NOT NULL REFERENCES projects(id) ON DELETE CASCADE,
    character_a  uuid NOT NULL REFERENCES characters(id) ON DELETE CASCADE,
    character_b  uuid NOT NULL REFERENCES characters(id) ON DELETE CASCADE,
    kind         text NOT NULL,                    -- ally|enemy|family|romantic|mentor|rival|unknown
    description  text NOT NULL DEFAULT '',
    CHECK (character_a <> character_b),
    UNIQUE (character_a, character_b, kind)
);

CREATE TABLE world_entities (                      -- hierarchical world database
    id          uuid PRIMARY KEY DEFAULT gen_random_uuid(),
    project_id  uuid NOT NULL REFERENCES projects(id) ON DELETE CASCADE,
    parent_id   uuid REFERENCES world_entities(id) ON DELETE SET NULL,
    kind        text NOT NULL,                     -- planet|country|city|district|building|room|organization|culture|technology|event|artifact
    name        text NOT NULL,
    description text NOT NULL DEFAULT '',
    attributes  jsonb NOT NULL DEFAULT '{}',       -- per-kind schema: era, climate, visual signature, rules
    visual_token text NOT NULL DEFAULT '',         -- canonical look descriptor for prompts
    created_at  timestamptz NOT NULL DEFAULT now(),
    updated_at  timestamptz NOT NULL DEFAULT now(),
    deleted_at  timestamptz
);
CREATE INDEX ON world_entities (project_id, kind) WHERE deleted_at IS NULL;
CREATE INDEX ON world_entities (parent_id);

CREATE TABLE episodes (
    id         uuid PRIMARY KEY DEFAULT gen_random_uuid(),
    story_id   uuid NOT NULL REFERENCES stories(id) ON DELETE CASCADE,
    number     int  NOT NULL,
    title      text NOT NULL,
    synopsis   text NOT NULL DEFAULT '',
    script     text NOT NULL DEFAULT '',           -- Fountain-formatted screenplay
    status     text NOT NULL DEFAULT 'outline',    -- outline|scripted|in_production|complete
    created_at timestamptz NOT NULL DEFAULT now(),
    updated_at timestamptz NOT NULL DEFAULT now(),
    deleted_at timestamptz,
    UNIQUE (story_id, number)
);

CREATE TABLE scenes (
    id           uuid PRIMARY KEY DEFAULT gen_random_uuid(),
    episode_id   uuid NOT NULL REFERENCES episodes(id) ON DELETE CASCADE,
    number       int  NOT NULL,
    title        text NOT NULL,
    description  text NOT NULL DEFAULT '',
    location_id  uuid REFERENCES world_entities(id),
    int_ext      text NOT NULL DEFAULT 'ext',      -- int|ext
    time_of_day  text NOT NULL DEFAULT 'day',      -- dawn|day|dusk|night
    weather      text NOT NULL DEFAULT '',
    mood         text NOT NULL DEFAULT '',
    visual_style text NOT NULL DEFAULT '',
    script       text NOT NULL DEFAULT '',         -- scene-level Fountain excerpt
    sound_design text NOT NULL DEFAULT '',
    character_ids uuid[] NOT NULL DEFAULT '{}',
    status       text NOT NULL DEFAULT 'draft',
    created_at   timestamptz NOT NULL DEFAULT now(),
    updated_at   timestamptz NOT NULL DEFAULT now(),
    deleted_at   timestamptz,
    UNIQUE (episode_id, number)
);

CREATE TABLE shots (
    id          uuid PRIMARY KEY DEFAULT gen_random_uuid(),
    scene_id    uuid NOT NULL REFERENCES scenes(id) ON DELETE CASCADE,
    number      int  NOT NULL,
    description text NOT NULL DEFAULT '',
    shot_size   text NOT NULL DEFAULT 'medium',    -- extreme_wide|wide|full|medium|close_up|extreme_close_up
    angle       text NOT NULL DEFAULT 'eye_level', -- eye_level|low|high|overhead|dutch|pov
    movement    text NOT NULL DEFAULT 'static',    -- static|pan|tilt|dolly_in|dolly_out|tracking|crane|handheld|orbit|zoom_in|zoom_out
    duration_s  numeric(5,2) NOT NULL DEFAULT 8,
    dialogue    text NOT NULL DEFAULT '',
    ir          jsonb,                             -- cached PromptIR document for this shot
    created_at  timestamptz NOT NULL DEFAULT now(),
    updated_at  timestamptz NOT NULL DEFAULT now(),
    deleted_at  timestamptz,
    UNIQUE (scene_id, number)
);
```

### 3.4 Outputs: prompts, voiceovers, assets

```sql
CREATE TABLE prompts (                             -- compiled, platform-specific
    id          uuid PRIMARY KEY DEFAULT gen_random_uuid(),
    project_id  uuid NOT NULL REFERENCES projects(id) ON DELETE CASCADE,
    shot_id     uuid REFERENCES shots(id) ON DELETE CASCADE,
    scene_id    uuid REFERENCES scenes(id) ON DELETE CASCADE,
    platform    text NOT NULL,                     -- veo|kling|runway|pika|luma|midjourney|flux|stable_diffusion|suno|udio
    kind        text NOT NULL,                     -- video|image|keyframe|music|thumbnail
    content     text NOT NULL,                     -- the paste-ready prompt text
    params      jsonb NOT NULL DEFAULT '{}',       -- structured params (--ar, negative_prompt, seed, duration…)
    warnings    text[] NOT NULL DEFAULT '{}',      -- compiler capability warnings
    ir_version  text NOT NULL DEFAULT '1.0',
    compiler_version text NOT NULL DEFAULT '',
    version     int NOT NULL DEFAULT 1,
    created_at  timestamptz NOT NULL DEFAULT now()
);
CREATE INDEX ON prompts (shot_id, platform);
CREATE INDEX ON prompts (project_id, kind, created_at DESC);

CREATE TABLE voiceovers (
    id           uuid PRIMARY KEY DEFAULT gen_random_uuid(),
    scene_id     uuid NOT NULL REFERENCES scenes(id) ON DELETE CASCADE,
    character_id uuid REFERENCES characters(id),   -- NULL = narrator
    line_no      int  NOT NULL DEFAULT 1,
    text         text NOT NULL,
    emotion      text NOT NULL DEFAULT 'neutral',
    direction    text NOT NULL DEFAULT '',         -- "whispered, exhausted"
    provider     text NOT NULL DEFAULT 'elevenlabs',
    provider_voice_id text NOT NULL DEFAULT '',
    ssml         text NOT NULL DEFAULT '',         -- provider-ready markup
    audio_asset_id uuid REFERENCES assets(id),
    status       text NOT NULL DEFAULT 'draft',    -- draft|exported|recorded
    created_at   timestamptz NOT NULL DEFAULT now(),
    updated_at   timestamptz NOT NULL DEFAULT now()
);
CREATE INDEX ON voiceovers (scene_id, line_no);

CREATE TABLE assets (
    id          uuid PRIMARY KEY DEFAULT gen_random_uuid(),
    project_id  uuid NOT NULL REFERENCES projects(id) ON DELETE CASCADE,
    kind        text NOT NULL,                     -- image|video|audio|document
    source      text NOT NULL DEFAULT 'uploaded',  -- uploaded|generated|imported
    storage_key text NOT NULL,                     -- s3 key; bucket from config
    mime_type   text NOT NULL,
    size_bytes  bigint NOT NULL DEFAULT 0,
    sha256      text NOT NULL DEFAULT '',
    metadata    jsonb NOT NULL DEFAULT '{}',       -- dims, duration, source platform, prompt_id
    created_by  uuid REFERENCES users(id),
    created_at  timestamptz NOT NULL DEFAULT now(),
    deleted_at  timestamptz
);
CREATE INDEX ON assets (project_id, kind) WHERE deleted_at IS NULL;
```

### 3.5 Reuse & marketplace

```sql
CREATE TABLE templates (
    id          uuid PRIMARY KEY DEFAULT gen_random_uuid(),
    owner_id    uuid NOT NULL REFERENCES users(id),
    kind        text NOT NULL,                     -- story_structure|character_archetype|world|scene_pack|prompt_style|thumbnail_layout
    title       text NOT NULL,
    description text NOT NULL DEFAULT '',
    content     jsonb NOT NULL,                    -- kind-specific schema
    is_public   boolean NOT NULL DEFAULT false,
    downloads   int NOT NULL DEFAULT 0,
    created_at  timestamptz NOT NULL DEFAULT now(),
    updated_at  timestamptz NOT NULL DEFAULT now()
);

CREATE TABLE marketplace_items (
    id           uuid PRIMARY KEY DEFAULT gen_random_uuid(),
    seller_id    uuid NOT NULL REFERENCES users(id),
    kind         text NOT NULL,                    -- character|world|template|prompt_pack|thumbnail_pack|voice_pack
    title        text NOT NULL,
    slug         citext UNIQUE NOT NULL,
    description  text NOT NULL DEFAULT '',
    content      jsonb NOT NULL,                   -- frozen snapshot (no live FKs into seller's project)
    preview_asset_ids uuid[] NOT NULL DEFAULT '{}',
    price_cents  int NOT NULL DEFAULT 0,           -- 0 = free
    currency     text NOT NULL DEFAULT 'USD',
    license      text NOT NULL DEFAULT 'cc-by-4.0',
    status       text NOT NULL DEFAULT 'draft',    -- draft|in_review|published|delisted
    downloads    int NOT NULL DEFAULT 0,
    rating_avg   numeric(3,2) NOT NULL DEFAULT 0,
    rating_count int NOT NULL DEFAULT 0,
    published_at timestamptz,
    created_at   timestamptz NOT NULL DEFAULT now(),
    updated_at   timestamptz NOT NULL DEFAULT now()
);
CREATE INDEX ON marketplace_items (kind, status, rating_avg DESC);

CREATE TABLE marketplace_reviews (
    id         uuid PRIMARY KEY DEFAULT gen_random_uuid(),
    item_id    uuid NOT NULL REFERENCES marketplace_items(id) ON DELETE CASCADE,
    user_id    uuid NOT NULL REFERENCES users(id) ON DELETE CASCADE,
    rating     int NOT NULL CHECK (rating BETWEEN 1 AND 5),
    review     text NOT NULL DEFAULT '',
    created_at timestamptz NOT NULL DEFAULT now(),
    UNIQUE (item_id, user_id)
);
```

### 3.6 Collaboration & history

```sql
CREATE TABLE comments (
    id          uuid PRIMARY KEY DEFAULT gen_random_uuid(),
    project_id  uuid NOT NULL REFERENCES projects(id) ON DELETE CASCADE,
    entity_type text NOT NULL,                     -- story|episode|scene|shot|character|world_entity|prompt
    entity_id   uuid NOT NULL,
    author_id   uuid NOT NULL REFERENCES users(id),
    body        text NOT NULL,
    resolved_at timestamptz,
    created_at  timestamptz NOT NULL DEFAULT now()
);
CREATE INDEX ON comments (project_id, entity_type, entity_id);

CREATE TABLE entity_versions (                     -- snapshot on every mutation
    id          uuid PRIMARY KEY DEFAULT gen_random_uuid(),
    project_id  uuid NOT NULL REFERENCES projects(id) ON DELETE CASCADE,
    entity_type text NOT NULL,
    entity_id   uuid NOT NULL,
    version     int  NOT NULL,
    snapshot    jsonb NOT NULL,                    -- full row at that version
    changed_by  uuid REFERENCES users(id),
    change_note text NOT NULL DEFAULT '',          -- 'ai:story_engine' | 'user_edit' | 'pipeline:run 42'
    created_at  timestamptz NOT NULL DEFAULT now(),
    UNIQUE (entity_type, entity_id, version)
);
CREATE INDEX ON entity_versions (entity_type, entity_id, version DESC);
```

### 3.7 Jobs, memory, usage, analytics

```sql
CREATE TABLE generation_jobs (
    id            uuid PRIMARY KEY DEFAULT gen_random_uuid(),
    project_id    uuid NOT NULL REFERENCES projects(id) ON DELETE CASCADE,
    user_id       uuid NOT NULL REFERENCES users(id),
    kind          text NOT NULL,                   -- story|characters|world|episodes|scene_breakdown|shots|prompts|voiceover|music|thumbnail|shorts|director_pass|pipeline
    status        text NOT NULL DEFAULT 'queued',  -- queued|running|succeeded|failed|cancelled
    progress      int  NOT NULL DEFAULT 0,         -- 0–100
    stage         text NOT NULL DEFAULT '',
    input         jsonb NOT NULL DEFAULT '{}',
    output        jsonb NOT NULL DEFAULT '{}',     -- result refs: created entity ids
    error         text,
    idempotency_key text,
    tokens_in     int NOT NULL DEFAULT 0,
    tokens_out    int NOT NULL DEFAULT 0,
    cost_usd      numeric(10,6) NOT NULL DEFAULT 0,
    provider      text NOT NULL DEFAULT '',
    model         text NOT NULL DEFAULT '',
    started_at    timestamptz,
    finished_at   timestamptz,
    created_at    timestamptz NOT NULL DEFAULT now()
);
CREATE UNIQUE INDEX ON generation_jobs (user_id, idempotency_key) WHERE idempotency_key IS NOT NULL;
CREATE INDEX ON generation_jobs (project_id, created_at DESC);
CREATE INDEX ON generation_jobs (status) WHERE status IN ('queued','running');

CREATE TABLE embeddings (                          -- story memory (pgvector)
    id          uuid PRIMARY KEY DEFAULT gen_random_uuid(),
    project_id  uuid NOT NULL REFERENCES projects(id) ON DELETE CASCADE,
    entity_type text NOT NULL,                     -- scene|lore|character|episode_summary
    entity_id   uuid NOT NULL,
    chunk       text NOT NULL,
    embedding   vector(1536) NOT NULL,
    created_at  timestamptz NOT NULL DEFAULT now()
);
CREATE INDEX ON embeddings USING hnsw (embedding vector_cosine_ops);
CREATE INDEX ON embeddings (project_id, entity_type);

CREATE TABLE usage_ledger (                        -- quota accounting (append-only)
    id         bigint GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    user_id    uuid NOT NULL REFERENCES users(id),
    team_id    uuid REFERENCES teams(id),
    metric     text NOT NULL,                      -- llm_tokens|generations|storage_bytes|exports
    amount     bigint NOT NULL,
    job_id     uuid,
    occurred_at timestamptz NOT NULL DEFAULT now()
);
CREATE INDEX ON usage_ledger (user_id, metric, occurred_at DESC);

CREATE TABLE analytics_events (                    -- product analytics (self-host: optional)
    id          bigint GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    user_id     uuid,
    anonymous_id text,
    event       text NOT NULL,                     -- see docs/19 telemetry spec
    properties  jsonb NOT NULL DEFAULT '{}',
    occurred_at timestamptz NOT NULL DEFAULT now()
) PARTITION BY RANGE (occurred_at);
```

## 4. Operational notes

- **Partitioning:** `analytics_events` monthly from day one; `generation_jobs` and
  `usage_ledger` partitioned at Stage 2 (100k users).
- **Migrations:** expand → backfill → contract. CI requires every migration to
  `upgrade` + `downgrade` cleanly against a scratch DB.
- **PII map (GDPR):** `users` (email, name), `oauth_accounts`, `refresh_tokens`,
  `provider_keys`, `analytics_events.user_id`. Account deletion = hard-delete these +
  anonymize `created_by`/`changed_by` refs; creative content owned by teams survives
  with authorship anonymized.
- **Backups:** nightly `pg_dump` + WAL archiving (see [17 §8](17-deployment-guide.md)).

## 5. Reference queries

```sql
-- Everything needed to compile scene prompts, one round trip
SELECT s.*, sc.mood, sc.time_of_day, sc.weather, w.visual_token AS location_token,
       (SELECT jsonb_agg(jsonb_build_object('name', c.name, 'token', c.consistency_token))
          FROM characters c WHERE c.id = ANY(sc.character_ids)) AS cast_tokens
FROM shots s
JOIN scenes sc ON sc.id = s.scene_id
LEFT JOIN world_entities w ON w.id = sc.location_id
WHERE s.scene_id = :scene_id AND s.deleted_at IS NULL
ORDER BY s.number;

-- Story-memory retrieval for episode N drafting (continuity context)
SELECT chunk FROM embeddings
WHERE project_id = :pid AND entity_type IN ('scene','episode_summary','lore')
ORDER BY embedding <=> :query_embedding
LIMIT 12;

-- A team's LLM spend this month (quota gate)
SELECT COALESCE(SUM(amount),0) FROM usage_ledger
WHERE team_id = :tid AND metric = 'llm_tokens'
  AND occurred_at >= date_trunc('month', now());
```

---

*Previous: [04 · Architecture](04-architecture.md) · Next: [06 · API Design](06-api-design.md)*
