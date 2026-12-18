# Local Compose
Use Linux containers with Compose v2. From the project root on PowerShell 7.3+ run `./scripts/bootstrap.ps1 -Collect`. This generates missing .env only, checks ports, builds, runs migrations once, waits for health and requests one collection per provider. Omit -Collect on subsequent runs.

On Linux use the following in a fresh checkout. Preserve any pre-existing .env.
```bash
if [ ! -e .env ]; then
  (umask 077; printf 'EFIS_SECRET_KEY=%s\nPOSTGRES_PASSWORD=%s\n' "$(openssl rand -hex 48)" "$(openssl rand -hex 48)" > .env)
fi
docker compose config -q
docker compose up --build -d
docker compose exec backend python manage.py migrate --noinput
docker compose up --wait
docker compose exec backend python manage.py collect --provider all
```

Open http://localhost:3000/ and http://localhost:8000/api/health/ or http://localhost:8000/admin/. Use docker compose ps and docker compose logs --tail 50 backend. Stop with `docker compose down`. **down -v can permanently destroy PostgreSQL data.** Restart using `docker compose up --build -d`. Apply pending migrations before use.
The frontend proxies relative API calls to Django. Source mounts are read-only and dependencies are image-local. Rebuild after lockfile edits. No production hosting.
## Optional jobs profile
After migrations, use `docker compose --profile jobs up --build -d --wait`. Stop all six services with `docker compose --profile jobs down`. The core requires no Redis. Run only one Beat. Worker and Beat reuse the backend image. Restart them after Python edits. Redis has no host port. Schedules use UTC. H.10 Tuesday 01:20, ECB weekdays 17:10, CoinPaprika daily 02:15. These are polling choices, not publication guarantees. A 60-second Beat task sets a 150-second Redis heartbeat via the worker. No dashboard visits required.
Advisory locks exclude same-source PostgreSQL writers. SQLite is single-process. Cooldown is at least ten seconds after completion. HTTP retries twice with exponential delays and honors Retry-After. Transient failures retry via Celery twice at 60 and 120 seconds or longer as requested, with delays above an hour deferred to later runs. Worker soft/hard limits are 165/180 seconds. Jobs missed while offline require a manual run. No dependency on ChatGPT automations.
