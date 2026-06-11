# StoryForge AI — Roadmap (summary)

> Detailed plans: [MVP](docs/13-roadmap-mvp.md) · [V2](docs/14-roadmap-v2.md) · [V3](docs/15-roadmap-v3.md)
> Status legend: ✅ shipped · 🚧 in progress · 🔜 next · 💡 proposed
> Last updated: 2026-06-11. The roadmap is directional, not a promise — issues + RFCs steer it.

## Now → v1.0 “Director’s Cut” (MVP, Q3 2026)

The single-creator pipeline: **idea → story → characters → scenes → platform-ready prompts → export**.

- ✅ Repo scaffold, PromptIR + 8 platform compilers, mock-first LLM gateway
- 🚧 Story Engine (story, episodes, dialogue, story bible)
- 🚧 Character Engine with consistency tokens + character sheets
- 🚧 Scene Director (shot lists, camera/lighting vocabulary)
- 🔜 Creator Workspace v1 (dashboard, story editor, prompt manager)
- 🔜 Export center (Markdown/JSON/CSV prompt packs, character sheets, story bible)
- 🔜 Voiceover scripts with ElevenLabs-ready SSML-ish markup
- 🔜 Single-command self-host (`docker compose up`)

## v2.0 “Writers’ Room” (H1 2027)

The team workflow + full sensory pipeline.

- 🔜 World Builder (hierarchical world database, maps, lore timelines)
- 🔜 Music Engine (Suno/Udio) · Thumbnail Engine · Short-Form Engine (hooks/captions/hashtags)
- 🔜 AI Director v1 (pacing/dialogue/hook critique + revise loops)
- 🔜 Teams: roles (writer/artist/editor/reviewer), comments, version history
- 🔜 StoryForge Cloud beta (managed hosting, Free/Pro/Team plans)
- 💡 Direct generation: optional API connectors that call Veo/Runway/Kling for you

## v3.0 “Studio” (H2 2027 → 2028)

The ecosystem.

- 💡 Marketplace: characters, worlds, templates, prompt packs (ratings/reviews/rev-share)
- 💡 Plugin SDK: third-party engines, compilers, exporters
- 💡 Realtime co-editing (CRDT), live writers' room
- 💡 Showrunner Mode: season-level autonomous drafting with human gates
- 💡 Local model support (Ollama-served story models, open video models)
- 💡 Enterprise: SSO/SAML, audit logs, private marketplaces

## How to influence this roadmap

1. 👍 existing issues (we sort by reactions quarterly)
2. Open an RFC in [Discussions](https://github.com/storyforge-ai/storyforge/discussions)
3. Build it — PRs move items from 💡 to ✅ faster than anything else
