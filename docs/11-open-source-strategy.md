# 11 · Open Source Strategy

## 1. Why open source (strategy, not charity)

| Audience | What the repo gives them | What they give back |
| --- | --- | --- |
| Developers | A real, modern FastAPI/Next.js codebase + a fun plugin surface (compilers) | platform-coverage treadmill, fixes, features |
| Creators | A free studio they own; their IP in their database | tutorials = distribution; templates = marketplace supply |
| AI enthusiasts | The prompt-engineering layer as reviewable code | dialect research, golden examples |
| YouTubers/filmmakers | Workflow content that markets itself | reach |
| The company | Trust, talent funnel, format gravity | sustainable cloud revenue |

The strategic core: **the format (PromptIR + bible schema) must be open to become a
standard, and the platform-coverage treadmill must be community-powered to be
winnable.** Closed competitors can copy features; they can't copy a contributor base.

## 2. License: MIT (decided — ADR-8)

| Option | Pros | Cons | Verdict |
| --- | --- | --- | --- |
| **MIT** | maximal adoption, zero legal friction for studios/agencies, contributor-familiar | a cloud vendor could resell it | ✅ chosen |
| Apache-2.0 | patent grant | marginal benefit at our patent surface; longer | close second; revisit if patent trolling appears |
| AGPL-3.0 | blocks closed SaaS resellers | chills the exact studio/agency adoption we need; agencies' legal depts auto-reject | ❌ |
| BSL/fair-source | revenue protection | not open source; kills the trust pitch ("your IP, your database") | ❌ |

**Defense without copyleft:** trademark ("StoryForge" name/logo registered; forks
must rename), release velocity, community gravity, and the cloud being genuinely
better *operationally* (not feature-gated). A hyperscaler reselling vanilla
StoryForge hosting is an acceptable, survivable outcome — n8n/Ghost/Plausible
survived equivalents with stronger restrictions than we'd need.

**DCO, not CLA.** Contributors keep copyright (`git commit -s`). A CLA would
let us relicense later — and that optionality is exactly what makes contributors
distrust projects. We give it up loudly.

## 3. Open-core boundary (the line we publish and keep)

**Always free & open (the product):** all 9 engines, all compilers, PromptIR,
story bible/memory/consistency, full Creator Workspace, exports, self-host stack,
single-user + small-team usage, BYOK.

**Cloud/paid (the convenience):** managed hosting + backups, managed AI keys with
included credits, real-time collaboration at scale, marketplace *payments*
(free items work everywhere), SSO/SAML + audit retention (Enterprise), priority
support.

**Litmus test for every future feature:** "does a solo self-hosting creator need
this to make their film?" Yes → open. It's only about money/ops/scale → cloud.
This sentence goes in the README and we accept being held to it.

## 4. Governance

- **Phase 1 (now):** BDFL + 2–4 maintainers. Decisions in public issues/RFCs;
  merge rights documented in GOVERNANCE.md (V2 doc).
- **Phase 2 (>20 regular contributors):** maintainer council per area (engines,
  compilers, web, infra) with CODEOWNERS routing; RFC process for breaking
  changes (1-week comment window, maintainer quorum).
- **Phase 3:** PromptIR spec moves to `packages/promptir-spec` with its own
  versioning and a cross-vendor working group if adoption justifies it.
- Releases: monthly minors (`0.x` until v1.0), patch on demand, SemVer; release
  notes always credit first-time contributors by name.

## 5. Repository & contribution machinery

Already in place (see [.github/](../.github/)): issue forms (bug / feature /
**platform-support** — the funnel for our most valuable PRs), PR template with
golden-test checklist, CI that runs key-free (`AI_PROVIDER=mock`), Dependabot,
stale-bot with humane copy, CODEOWNERS. Labels taxonomy + project boards:
[18 · GitHub Repository Structure](18-github-repo-structure.md).

**The "good first compiler" program** is our signature onboarding: a new platform
compiler is ~150 lines + a golden test, self-contained, instantly gratifying, and
visibly shipped in the next release. Every new model launch becomes a labeled
`platform/*` issue within 24 h.

## 6. Monetization (plans)

| | **Free** (cloud) / **Self-host** | **Pro** $19/mo | **Team** $49/mo (5 seats, +$8/seat) | **Enterprise** custom |
| --- | --- | --- | --- | --- |
| Projects | 3 / unlimited | unlimited | unlimited | unlimited |
| Generations | 50/mo managed *or* unlimited BYOK | 1,000/mo managed + BYOK | 5,000/mo pooled + BYOK | custom |
| Collaboration | — / DIY | — | roles, comments, versions | + SSO/SAML, audit |
| Marketplace | buy free items | sell (10% fee) | sell (8% fee) | private marketplace |
| Support | community | standard | priority | SLA + onboarding |

Revenue order-of-magnitude at 100k cloud users × 9% paid × ~$22 ARPU ≈ **$2.4M ARR**
— funds 6–8 people; marketplace fees and Enterprise are upside. Self-host remains
free forever (it's the marketing budget).

## 7. Trademark & brand policy

"StoryForge" wordmark + logo registered; OSS code usable for anything (MIT), but
derived *hosted services* may not use the name/logo. Community projects use
"for StoryForge" naming ("Blender exporter for StoryForge"). Policy file ships
in V2 (`TRADEMARK.md`).

## 8. Risks

| Risk | Mitigation |
| --- | --- |
| Hostile fork after a controversial decision | decisions in public RFCs *before* code; DCO keeps trust |
| Cloud cannibalized by self-host | by design — self-host converts to cloud at team-formation moment, our data shows when |
| Maintainer burnout | paid maintainers from cloud revenue by month 9 (see [20 §6](20-implementation-plan.md)); triage rotations; aggressive scope-saying-no |
| Marketplace IP disputes | DMCA process, license metadata on every item, frozen-snapshot model avoids derivative-chain confusion |

---

*Previous: [10 · AI Architecture](10-ai-architecture.md) · Next: [12 · Community Growth Plan](12-community-growth-plan.md)*
