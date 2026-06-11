# 17 · Deployment Guide

Three blessed paths, in order of effort: **compose on a VM** (most self-hosters),
**Kubernetes** (teams/scale), **hybrid managed** (cheapest ops). All paths run the
same images: `ghcr.io/storyforge-ai/storyforge-api` and `…-web`.

## 1. Local / evaluation

```bash
cp .env.example .env && docker compose up -d --build
# web :3000 · api :8000/docs · minio console :9001
```

## 2. Production on a single VM (compose + Caddy)

Good to ~5k users / small team. 4 vCPU / 8 GB / 80 GB SSD is comfortable.

1. VM with Docker; DNS `A` records for `app.example.com` + `api.example.com`.
2. Clone repo (or just the compose file + `.env`).
3. **Harden `.env`** (§9): real `SECRET_KEY`, `BYOK_MASTER_KEY`, strong DB/MinIO
   passwords, `ENVIRONMENT=production`, `WEB_ORIGIN=https://app.example.com`.
4. Remove public port mappings for db/redis/minio from the compose file
   (compose-internal network only).
5. Caddy in front (auto-TLS):

```caddyfile
app.example.com  { reverse_proxy web:3000 }
api.example.com  {
  reverse_proxy api:8000
  header { Strict-Transport-Security "max-age=31536000; includeSubDomains" }
}
```

6. `docker compose up -d` → run migrations: `docker compose exec api alembic upgrade head`
7. Set up backups (§8) and a [healthchecks.io](https://healthchecks.io)-style ping on `/healthz`.

**Upgrades:** `git pull && docker compose pull && docker compose up -d`
(images are migration-safe: API waits for `alembic upgrade` via entrypoint;
expand→contract discipline in [05 §4](05-database-design.md) makes N→N+1 zero-downtime).

## 3. Kubernetes (manifests in [`infra/k8s/`](../infra/k8s/))

```bash
kubectl apply -k infra/k8s/        # namespace, api, web, worker, ingress, hpa
```

What the manifests assume — and where to point them:

| Dependency | Recommendation |
| --- | --- |
| PostgreSQL 16 + pgvector | managed (RDS/Cloud SQL/Neon) — don't run stateful PG in-cluster unless you know why |
| Redis 7 | managed (Elasticache/Upstash) or a single in-cluster replica (it holds only queues/caches — losable) |
| S3 | real S3/R2/GCS-interop; MinIO only if you must self-host storage |
| Secrets | `secrets.example.yaml` shows the shape; use external-secrets → your secret manager in real life |
| Ingress | nginx-ingress or cloud LB + cert-manager for TLS |

Topology per [04 §8](04-architecture.md): API ×2 (HPA on CPU), worker ×2 (KEDA on
queue depth at Stage 2), web ×2, Celery beat ×1. Migrations run as a pre-deploy
`Job` (manifest included, commented).

## 4. Hybrid managed (lowest ops, ~$25–60/mo)

Vercel (web) + Fly/Render/Railway (api+worker containers) + Neon (PG w/ pgvector)
+ Upstash (Redis) + R2 (S3). Set `NEXT_PUBLIC_API_URL` on Vercel, everything else
on the API host. Fine to ~10k users; the migration path to K8s is just re-pointing
the same env vars.

## 5. Configuration reference

The canonical list lives in [`.env.example`](../.env.example) (annotated) and is
enforced by `core/config.py` — those two never drift (CI greps for parity).
Production-critical: `SECRET_KEY` (32+ bytes), `BYOK_MASTER_KEY`,
`DATABASE_URL`, `REDIS_URL`, `S3_*`, `WEB_ORIGIN`, `ENVIRONMENT=production`
(switches secure cookies, disables docs UI if `DISABLE_DOCS=1`, enables HSTS
expectations), provider keys or `AI_PROVIDER=mock` for a demo box.

## 6. Observability

- `/healthz` (liveness — process up) vs `/readyz` (readiness — DB+Redis reachable).
- Prometheus: API exposes `/metrics` (latency histograms, job counts, LLM tokens,
  compile warnings). Grafana dashboard JSON ships in `infra/` (V2).
- Logs: JSON to stdout → your collector (Loki/CloudWatch). `request_id` joins
  API↔worker lines.
- Errors: set `SENTRY_DSN` (api + web both honor it).
- Worker health: celery's built-in heartbeats + queue-age alert
  (`storyforge_jobs_oldest_seconds > 300` is the page-worthy signal).

## 7. Scaling triggers (when to do what)

| Symptom | Action |
| --- | --- |
| API p95 >300 ms on CRUD | add API replica; check missing index before adding hardware |
| jobs queue age >2 min sustained | add workers; split `interactive` vs `batch` queues (config flag exists) |
| PG CPU >70% | pgbouncer + read replica; partition `analytics_events` if it's the writer |
| SSE connection counts high | enable Redis pub/sub fan-out mode (`SSE_BACKEND=redis`, default in k8s manifests) |

## 8. Backup & restore

- **Postgres:** nightly `pg_dump` + WAL archiving (managed PG: turn on PITR; done).
  Restore drill quarterly — an untested backup is a hope, not a backup.
- **S3:** versioning on; lifecycle to cold storage at 90 d for exports.
- **Redis:** intentionally not backed up (queues/caches only).
- **Disaster runbook:** restore PG → point fresh stack at it → re-run
  `alembic upgrade` → invalidate sessions (rotate `SECRET_KEY` if compromise-related).

## 9. Production hardening checklist

- [ ] Unique `SECRET_KEY` + `BYOK_MASTER_KEY` (32+ random bytes each)
- [ ] DB/Redis/MinIO unreachable from the internet (private network/VPC only)
- [ ] TLS everywhere; HSTS on; `WEB_ORIGIN` exact (no `*`)
- [ ] `ENVIRONMENT=production`; docs UI disabled if the API is public-facing
- [ ] Non-root containers (default in our images); resource limits set
- [ ] Backups configured **and restore-tested**
- [ ] Log redaction verified (search logs for a test key — must not appear)
- [ ] Rate limits enabled (default-on); quotas sized to your hardware
- [ ] Subscribed to repo security advisories (Watch → Custom → Security alerts)
- [ ] `analytics_events` retention configured (or `ANALYTICS_ENABLED=false`)

---

*Previous: [16 · Contributor Guide](16-contributor-guide.md) · Next: [18 · GitHub Repository Structure](18-github-repo-structure.md)*
