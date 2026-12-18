# Local Compose
Use Linux containers with Compose v2. From the project root on PowerShell 7.3+ run `./scripts/bootstrap.ps1 -Collect`. This generates missing .env only, checks ports, builds, runs migrations once, waits for health and requests one collection. Omit -Collect on subsequent runs.

On Linux use the following in a fresh checkout. Preserve any pre-existing .env.
```bash
if [ ! -e .env ]; then
  (umask 077; printf 'EFIS_SECRET_KEY=%s\nPOSTGRES_PASSWORD=%s\n' "$(openssl rand -hex 48)" "$(openssl rand -hex 48)" > .env)
fi
docker compose config -q
docker compose up --build -d
docker compose exec backend python manage.py migrate --noinput
docker compose up --wait
docker compose exec backend python manage.py collect
```

Open http://localhost:3000/ and http://localhost:8000/api/health/ or http://localhost:8000/admin/. Use docker compose ps and docker compose logs --tail 50 backend. Stop with `docker compose down`. **down -v can permanently destroy PostgreSQL data.** Restart using `docker compose up --build -d`. Apply pending migrations before use.
The frontend proxies relative API calls to Django. Source mounts are read-only and dependencies are image-local. Rebuild after lockfile edits. No production hosting.
