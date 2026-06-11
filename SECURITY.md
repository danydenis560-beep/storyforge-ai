# Security Policy

## Reporting a vulnerability

**Please do not open public issues for security vulnerabilities.**

Report privately via one of:

1. GitHub: [Security → Report a vulnerability](https://github.com/storyforge-ai/storyforge/security/advisories/new) (preferred)
2. Email: **security@storyforge.dev** (PGP key published at `https://storyforge.dev/.well-known/security.txt`)

Include: affected version/commit, reproduction steps, impact assessment, and any
suggested fix. You'll receive an acknowledgment within **48 hours** and a triage
decision within **5 business days**.

## Our commitments

| Stage | SLA |
| --- | --- |
| Acknowledge report | 48 hours |
| Triage & severity (CVSS) | 5 business days |
| Fix for Critical/High | 30 days target |
| Fix for Medium/Low | 90 days target |
| Coordinated disclosure | After fix release, credited in advisory (opt-out available) |

We currently run no paid bounty program; we credit researchers in release notes and
advisories, and maintain a [Hall of Fame](https://storyforge.dev/security/thanks).

## Supported versions

| Version | Supported |
| --- | --- |
| latest minor (0.x) | ✅ fixes + advisories |
| previous minor | ✅ critical fixes for 90 days |
| older | ❌ upgrade required |

## Scope

In scope: this repository's code (API, web, workers, compilers), official Docker
images, Helm/K8s manifests, dependency configurations.

Out of scope: third-party AI platforms' behavior, social engineering, denial of
service against the hosted cloud (load tests require written permission), and
vulnerabilities requiring a compromised host.

Of special interest (see [docs/08-security-design.md](docs/08-security-design.md)):

- BYOK key handling (envelope encryption) — anything that exposes a stored provider key
- Prompt-injection paths from marketplace/imported content into engine context
- Tenant isolation (team-scoped data access)
- SSRF via asset-import-from-URL
- JWT/refresh-token rotation flaws

## Hardening guides

Self-hosters should follow the production checklist in
[docs/17-deployment-guide.md §9](docs/17-deployment-guide.md).
