# 09 · UI/UX Design

## 1. Design principles

1. **The pipeline is the interface.** Users always know where they are in
   idea → story → characters → scenes → prompts → export, and what's next.
2. **Forms first, graphs optional.** Creators get guided panels and buttons;
   power users get the same data as editable structure. Never require node-wiring
   (the ComfyUI lesson).
3. **Everything AI is a *draft*.** Generated content arrives visually marked as
   proposal (dashed accent border + ✦) until accepted — acceptance is one click,
   editing it is acceptance.
4. **Copy is a first-class action.** The most-used button in the app is
   "Copy for {platform}". It is always one click away, never buried.
5. **Keyboard-native.** `⌘K` command palette does everything; editors never force
   mouse round-trips.

## 2. Brand & theme — "Midnight Studio"

Dark-first (creators work at night; video review demands dark surrounds).

| Token | Value | Use |
| --- | --- | --- |
| `--bg` | `#0B0D12` | app background |
| `--surface` | `#12151D` | panels, cards |
| `--surface-2` | `#1A1E29` | raised cards, inputs |
| `--border` | `#262B3A` | hairlines |
| `--text` | `#E8EAF2` | primary text |
| `--text-dim` | `#9AA1B5` | secondary |
| `--accent` | `#F5B83D` | "tungsten" gold — actions, the forge |
| `--accent-2` | `#5B8CFF` | links, info |
| `--ai` | `#B07CFF` | AI-draft markers, ✦ affordances |
| `--ok / --warn / --err` | `#3DD68C / #F5B83D / #FF6B6B` | status |
| Type | Inter (UI), JetBrains Mono (prompts/scripts), Fraunces (display) | |
| Radius / spacing | 10 px cards, 6 px controls; 4 px grid | |

Light theme ships too (tokens swap); AA contrast verified for both.

## 3. Information architecture & navigation

```mermaid
flowchart LR
    L[Landing/Login] --> D[Dashboard\nall projects]
    D --> P[Project Studio]
    P --> S1[📖 Story\nlogline·synopsis·episodes]
    P --> S2[👤 Characters\ncards·relationships]
    P --> S3[🌍 World\nhierarchy tree·map]
    P --> S4[🎬 Scenes\nbreakdowns·shot lists]
    P --> S5[⚡ Prompts\nmanager·compile]
    P --> S6[🎙 Audio\nVO·music]
    P --> S7[📦 Export]
    D --> M[Marketplace]
    D --> T[Team & Settings]
```

- **Top bar:** project switcher · pipeline progress pills (Story ▸ Characters ▸
  Scenes ▸ Prompts ▸ Export) · job indicator (spinning ✦ with live count) · avatar.
- **Left rail (within project):** the 7 studio sections above.
- **Right rail (contextual):** AI Copilot panel — suggestions, director notes,
  consistency warnings for whatever is focused.

## 4. Key screens (wireframes)

### 4.1 Dashboard

```
┌──────────────────────────────────────────────────────────────────────┐
│ ⚒ StoryForge      [⌘K Search…]                       ✦ 2 jobs   (M) │
├──────────────────────────────────────────────────────────────────────┤
│  Your productions                                  [+ New production]│
│  ┌───────────────┐ ┌───────────────┐ ┌───────────────┐               │
│  │ ▓▓ keyart ▓▓  │ │ ▓▓▓▓▓▓▓▓▓▓▓▓ │ │ ▓▓▓▓▓▓▓▓▓▓▓▓  │               │
│  │ The Carrier   │ │ Moss & Stars │ │ Grim Tides    │               │
│  │ Mystery·6 eps │ │ Sci-Fi short │ │ Horror shorts │               │
│  │ ●●●●○ Prompts │ │ ●●○○○ Chars  │ │ ●●●●● Done    │               │
│  │ 2h ago        │ │ yesterday    │ │ Tue           │               │
│  └───────────────┘ └───────────────┘ └───────────────┘               │
│                                                                      │
│  Continue where you left off                                         │
│  ▸ The Carrier — Scene 3 "The Doorstep" has 2 consistency warnings   │
│  ▸ Export ready: Moss & Stars prompt pack (Veo, Kling)               │
└──────────────────────────────────────────────────────────────────────┘
```

### 4.2 New production (the magic-moment flow)

```
┌──────────────── New production ────────────────┐
│  What's the idea?                              │
│  ┌──────────────────────────────────────────┐  │
│  │ A detective discovers a mysterious        │  │
│  │ package.                                  │  │
│  └──────────────────────────────────────────┘  │
│  Genre   [Mystery ▾]   Format [Series ▾]       │
│  Episodes [6]  Tone [neo-noir, slow burn   ]   │
│  Platforms you'll render on                    │
│  [✓Veo] [✓Kling] [ Runway] [ Pika] [✓MJ]…      │
│                                                │
│            [✦ Forge the production]            │
│  ────────────────────────────────────────────  │
│  or: [Import script (.fountain/.fdx)]          │
│      [Start from a marketplace template]       │
└────────────────────────────────────────────────┘
   ↓ live progress (SSE): story ✓ → characters ✦… → scenes → prompts
```

### 4.3 Story editor (three-pane)

```
┌──────────┬──────────────────────────────────┬───────────────────────┐
│ OUTLINE  │  EPISODE 1 — "Signed, Unknown"   │  ✦ AI COPILOT         │
│ ▾ Story  │  ──────────────────────────────  │  Director's notes     │
│   Logline│  Synopsis                        │  ⚠ Pacing: cold open  │
│   Themes │  Mara Voss hasn't carried a      │    runs 3 scenes      │
│ ▾ Ep 1 ● │  badge in three years…           │    before the hook.   │
│   Sc 1   │                                  │    [Fix with AI]      │
│   Sc 2   │  Scenes                          │  ── Consistency ──    │
│   Sc 3 ⚠ │  1. The Doorstep      EXT·night  │  ⚠ Sc3 calls the      │
│ ▸ Ep 2   │  2. Signature Required INT·day   │    package "crate"    │
│ ▸ Ep 3   │  3. The Harbor Master EXT·dusk   │    (bible: "package") │
│          │                                  │  [Apply] [Dismiss]    │
│ [+ Ep]   │  [✦ Generate Ep 2 draft]         │  ── Ask anything ──   │
│          │                                  │  [What if the package │
│          │                                  │   is empty?        ➤] │
└──────────┴──────────────────────────────────┴───────────────────────┘
```

### 4.4 Character editor

```
┌───────────────────────────── Mara Voss · Protagonist ────────────────┐
│ ┌────────┐  Age 47 · Ex-detective, Port Halden PD                    │
│ │ ref    │  Personality: dry, methodical, guilt-driven  [edit]       │
│ │ image  │  Voice: low, measured, harbor accent         [edit]       │
│ │ grid   │  ── Consistency token (auto-built, locked fields ⚿) ──    │
│ └────────┘  "woman late 40s, sharp gray eyes, short silver-streaked  │
│   [+ ref]    black hair, worn charcoal trench coat over navy         │
│              turtleneck, faded scar through left eyebrow"            │
│              ⚿ face ⚿ hair ⚿ scar  ◯ outfit (per-scene allowed)      │
│  Relationships:  Eli Brandt (informant·ally) ── Capt. Rios (rival)   │
│  Appears in: 14 scenes · 41 prompts        [View drift report]       │
│  [✦ Regenerate field…]  [Export sheet ▾ PDF/MD/JSON]                 │
└──────────────────────────────────────────────────────────────────────┘
```

### 4.5 Scene & shot editor

```
┌─ Scene 1 · "The Doorstep" · EXT · Night · Rain ─────────────────────┐
│ Location: Voss brownstone, Harbor District  Mood: uneasy stillness  │
│ Cast: Mara Voss                                                     │
│ ┌─Shot 1───────────────┬─Shot 2───────────────┬─Shot 3────────────┐ │
│ │ Wide, static, high   │ Medium→CU dolly-in   │ Insert: package   │ │
│ │ "Street, one lit     │ "Mara crouches over  │ "string-tied,     │ │
│ │  doorway"            │  the package"        │  no postage"      │ │
│ │ 6s · ☂ rain          │ 8s · 💬 1 line       │ 4s                │ │
│ │ [✦ IR] [Compile ▾]   │ [✦ IR] [Compile ▾]   │ [✦ IR][Compile ▾] │ │
│ └──────────────────────┴──────────────────────┴───────────────────┘ │
│ [+ shot] [✦ Re-break scene] [🎙 VO lines] [Compile all → Veo,Kling] │
└─────────────────────────────────────────────────────────────────────┘
```

### 4.6 Prompt manager (the payoff screen)

```
┌─ Prompts · The Carrier ──────────── filter: [Ep1▾][Veo▾][video▾] ───┐
│ ┌ Sc1·Shot2 ─ Veo ─ v3 ───────────────────────────── ⧉ Copy ───┐    │
│ │ Cinematic neo-noir scene, night. EXT: rain-soaked brownstone │    │
│ │ doorstep… Mara Voss — woman late 40s, sharp gray eyes…       │    │
│ │ Camera: slow dolly-in… Audio: steady rain, distant foghorn…  │    │
│ │ ✓ consistency · 8s · 16:9        [Open IR] [History] [Redo ✦]│    │
│ └──────────────────────────────────────────────────────────────┘    │
│ ┌ Sc1·Shot2 ─ Kling ─ v3 ──────────────────────────── ⧉ Copy ──┐    │
│ │ …                                    ⚠ duration clamped to 10s│    │
│ └──────────────────────────────────────────────────────────────┘    │
│ [⬇ Export filtered set: CSV · JSON · Markdown]                      │
└──────────────────────────────────────────────────────────────────────┘
```

### 4.7 Export center

One screen, three groups: **Documents** (story bible MD/PDF, character sheets,
Fountain script) · **Prompt packs** (per-platform TXT/CSV/JSON, PromptIR bundle) ·
**Social kit** (thumbnails brief, hooks/captions/hashtags pack). Each card: format
chips + size + [Generate] → job → [Download].

## 5. Core user flows

### 5.1 Idea → exported prompts (the 10-minute promise)

```mermaid
flowchart LR
    A[Sign up] --> B[New production\n1 idea + genre] --> C{Forge\npipeline runs}
    C -->|2–4 min, live progress| D[Review story\naccept/edit]
    D --> E[Skim characters\nlock consistency fields]
    E --> F[Open Scene 1\ncompile → Veo]
    F --> G[⧉ Copy / Export pack]
    G --> H[Paste in Veo → render 🎉]
```

Drop-off countermeasures: progress is entertaining (live logline/character reveals,
not a spinner); every accept screen has "looks good, continue" as the primary
action; first export triggers the aha → prompt to save/bookmark project.

### 5.2 Consistency repair loop

Warning chip on scene → drift report (bible says X, prompt says Y) → [Apply fix]
(recompile) or [Make this canon] (update bible + flag affected prompts for
recompile). Never silent auto-rewrites of accepted canon.

### 5.3 Marketplace publish

Select character/world/template → license + price → automated moderation →
(review queue if flagged) → live listing → acquisitions copy a frozen snapshot
into the buyer's project (no live links to seller data).

## 6. Component inventory (build order)

`Button/Input/Select/Dialog/Toast` (shadcn-style) → `PipelinePills`, `JobIndicator`
(SSE-aware), `AIDraftFrame` (the ✦ dashed wrapper with accept/redo), `PromptCard`
(mono, copy, warnings), `ConsistencyChip`, `CharacterCard`, `ShotCard`,
`OutlineTree`, `CopilotPanel`, `ExportCard`, `CommandPalette (⌘K)`.

## 7. States, a11y, responsive

- **Empty states teach:** empty project shows the pipeline as a checklist with the
  first ✦ action highlighted; empty prompts screen explains compile.
- **Loading:** skeletons for data, *narrated* progress for generation (stage names
  from the job's `stage` field).
- **Errors:** problem-json `title` surfaced verbatim + retry; quota errors link to
  BYOK setup.
- **A11y:** WCAG 2.1 AA; full keyboard nav; `aria-live=polite` for job updates;
  visible focus (2 px gold); prompts readable at 200% zoom; reduced-motion respected.
- **Responsive:** desktop-first (creation), tablet = review/comment-friendly,
  mobile = read + copy prompts + approve (no editors). Breakpoints 1280/1024/768.
- **Shortcuts:** `⌘K` palette · `⌘E` compile focused scene · `⌘⇧C` copy focused
  prompt · `A` accept draft · `R` regenerate · `[`/`]` prev/next scene.

---

*Previous: [08 · Security Design](08-security-design.md) · Next: [10 · AI Architecture](10-ai-architecture.md)*
