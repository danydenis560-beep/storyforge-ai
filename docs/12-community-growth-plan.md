# 12 · Community Growth Plan

Two communities, one flywheel: **creators** (use → showcase → attract creators)
and **contributors** (build → coverage/quality → attract users). Every program
below feeds one loop and names an owner + metric.

## 1. The flywheel

```mermaid
flowchart LR
    A[New model launches] --> B[Compiler PR within days]
    B --> C[We're the only tool supporting everything]
    C --> D[Creators adopt & publish films/tutorials]
    D --> E[Stars, traffic, marketplace supply]
    E --> F[More contributors]
    F --> A
```

## 2. Phases & targets

| Phase | Window | Star/community targets | Focus |
| --- | --- | --- | --- |
| **0 · Quiet build** | now → MVP-2 wks | 30 design partners in private Discord | ship, dogfood with 5 creators making real videos |
| **1 · Launch** | MVP week | 2k★ wk-1, 5k★ mo-1; Discord 1k | launch burst (below) |
| **2 · Rhythm** | mo 2–6 | 12k★, 60 contributors, 10 regulars, MAU 8k | weekly cadence, contributor funnel |
| **3 · Ecosystem** | mo 6–18 | 25k★, marketplace live, plugin authors | V2/V3 programs, ambassadors |

## 3. Launch playbook (one week, sequenced)

- **T-14:** 5 design partners produce launch films *made with StoryForge* (the
  proof). Demo video (90 s, made with our own pipeline, obviously). Docs site live.
- **T-1:** seed `good first issue` ×20 and `platform/*` ×8; CONTRIBUTING dry-run
  with two outside devs; load-test the repo README links.
- **Day 1 — Hacker News** "Show HN: StoryForge — open-source OS that turns one
  idea into a full AI video production". Founder in thread all day; technical
  comments answered with code links, not marketing.
- **Day 2 — Product Hunt** + X/Twitter thread (the Mara Voss pipeline, screenshot
  by screenshot) + the launch films drop from partners' channels.
- **Day 3–5 — Reddit** (r/aivideo, r/StableDiffusion, r/artificial — each with
  subreddit-native framing, no copy-paste), Discords of Runway/Pika/Kling
  communities (where allowed), AI newsletters (Ben's Bites/TLDR class) pitched
  with the open-source angle.
- **Day 7 —** "What we learned + what's next" post; triage everything; thank-you
  release `v0.1.1` shipping the 3 most-asked fixes — *visible responsiveness is
  the launch's real message.*

## 4. Content engine (the durable channel)

| Program | Cadence | Owner | Metric |
| --- | --- | --- | --- |
| **Forge Friday** — community showcase (best films/templates of the week, credited) | weekly, Discord+X+site | DevRel | submissions/wk |
| **Pipeline tutorials** — "idea → finished short on {platform}" | 2/mo YouTube | DevRel + partners | watch-through, signups |
| **New-model-day posts** — compiler PR + comparison thread within 48 h of any model launch | event-driven | maintainers | traffic spikes, ★/day |
| **Prompt clinic** — community rates real engine outputs; worst become template issues | monthly | AI maintainer | eval deltas |
| **Creator interviews** — how working filmmakers use the stack | monthly blog | community mgr | backlinks |

## 5. Contributor funnel (measured like a sales funnel)

```
visitor → star → Discord/#contributors → first issue → first PR → regular → maintainer
```

| Stage conversion lever | Mechanism |
| --- | --- |
| star → Discord | README + post-install CLI message link |
| Discord → first issue | `good first issue` always ≥15 open, each with file pointers + "claim it" norm; office hours Thu 17:00 UTC |
| first issue → merged PR | 72 h first-response SLA; maintainers finish abandoned PRs *with* credit, never silently |
| merged → regular | first-PR shoutout in release notes + Discord role; "compiler owner" badges (your name on the Veo compiler) |
| regular → maintainer | documented ladder in GOVERNANCE.md; triage rights at ~5 quality PRs |

**Hacktoberfest/hackathons:** compiler-and-template focused (bounded, reviewable);
judged film-jam with platform-partner credits as prizes ("48-hour AI film jam,
must use ≥2 platforms" — showcases neutrality).

## 6. Discord structure (kept small until it strains)

`#welcome · #showcase (forge-friday) · #help · #prompt-clinic · #contributors ·
#compilers (per-platform threads) · #marketplace-creators · #off-topic`
Moderation: CoC applies; 2 mods per 1k members; no unanswered #help question older
than 24 h (rotation).

## 7. Partnerships

- **Generation platforms** (Runway/Kling/Pika/Luma DevRel): we drive *paying*
  render customers to them — pursue co-marketing, credits for film jams, early
  dialect-change notice. Strict neutrality: any co-marketing available to all.
- **Voice/music** (ElevenLabs, Suno): export-integration showcases.
- **Creator educators** (AI-film YouTubers): early access + revenue-share
  marketplace packs, not paid shilling.

## 8. Metrics dashboard (reviewed weekly, public monthly)

Stars/forks velocity · contributors (first-time/regular) · median time-to-first-
response (target <72 h) · open `platform/*` coverage gap days · Discord WAU ·
MAU/WAU of product · pipeline completion rate · Forge Friday submissions ·
tutorial-attributed signups. Public monthly "State of the Forge" post keeps us
honest and gives the press something steady to cite.

---

*Previous: [11 · Open Source Strategy](11-open-source-strategy.md) · Next: [13 · MVP Roadmap](13-roadmap-mvp.md)*
