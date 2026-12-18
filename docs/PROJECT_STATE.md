# EFIS project state

## Phase 0 · 2026-12-18 · v0.0.0

- CWD was /workspace, project root /workspace/EFIS. Public origin https://github.com/pouya-mhb/EFIS.git.
- GitHub and origin/main both had one commit, bc685d23ddf6907ba61529d241517422a57eeea0 (Add project README), and only main. The checkout initially had an unborn work branch and a clean, empty file tree. Created feature/efis-foundation from origin/main.
- The complete upstream tree contained README.md only. No application, dependencies, tests, other documentation or repository instructions. No user edits to reconcile.
- Next deliverable is an independent local dashboard and collection API. No public deployment, trading, scheduled ChatGPT report integration or third-party project dependency.

## Phase 1 · 2026-12-18 · v0.1.0

**Working locally.** Branch feature/efis-foundation. See [README](../README.md) for clean setup, [environment](ENVIRONMENT.md) for constraints and [architecture](ARCHITECTURE.md) for data and HTTP semantics.

- Backend 5771ff2 and admin tests 56c7158. Django settings and routing in backend/efis, ORM, migrations, admin, provider, ingestion, logging, API and tests in backend/markets. Frontend 8c4f6ef in frontend/src with Playwright checks under frontend/tests. Dependencies pinned via requirements.txt and frontend/package-lock.json.
- Real H.10 integration. Initial import on 2026-12-18 covered 2023-12-18 to 2026-12-11. Ten pairs, 7,470 saved observations, 330 blank cells skipped. Two subsequent browser refreshes inserted zero records. Same SHA-256 on all three runs, 44f45ffad6b363032b29504bb22e49c6bd6eb3bd5c3cc64e1031afbb46bb2661. Counts will change as the archive advances. Database and build products stay outside Git.
- Checks executed in Cloud Linux. Ten Django tests passed, including authenticated instrument registration, unsupported Iranian pairs, storage invariants, atomic revisions, validation, network failures, CSRF, throttle and API filtering. Five Chromium flows passed including live refresh, CSV export, simulated errors, favorites, date ranges, RTL, theme persistence and responsive widths. TypeScript, Vite, pip check, migrations and Django checks passed. Fresh install and build repeated in a separate clean tree. Visual inspection in Cloud Chrome and headless captures. Windows commands documented but not run.
- Dashboard uses http://127.0.0.1:3000/ on the development computer. Only SSH was configured. Restart with the README command after sleep if needed. No hosted deployment.
- Limits and debt include a single delayed mirror, absent bid/ask and intraday timestamps, no raw snapshot retention, no historical release reconstruction, process-local locks, synchronous fetch and a local development server. New instruments require mappings. No scheduled jobs, news, macro, forecasts, trading or external automation integration. No production security review.
- Next: phase 2. Add a licensed second provider and per-provider series keys, reconcile conventions, test outages and source disagreements, archive original snapshots, and introduce bounded retries with backoff.

## Resume

Check git status -sb and compare git rev-parse HEAD to git ls-remote origin refs/heads/feature/efis-foundation. Do not infer publication from a local commit. Keep main unchanged pending approval.
## Phase 1.5 · 2026-12-18 · 0.1.5
Branch feature/local-docker-infrastructure from verified 2be0d37. Local main d33716e was an identical merge tree. Compose and driver 9644441, recovery tools 8d36622. Use [Docker](DOCKER.md) on Windows. The private local .env selects public ECR for Python. No archive available. A newly reconstructed PostgreSQL dataset has 10 instruments, 7,470 observations dated 2023-12-18 through 2026-12-11, 330 blank cells per snapshot, four real successful collections and no superseded prices. First local retrieval 2026-12-18T12:14:47.429735Z. No cloud ingestion times imported.
Verified Compose config, builds, health, explicit migrations, replay, restart, rebuild, pip check, TypeScript/Vite, 12 tests on each engine, five Chrome flows including CSRF and RTL, and visual inspection. A concurrent refresh returned 409 and a missing tsconfig broke an intermediate build. Final full suite passed. At three batches the PostgreSQL dump restored separately with matching full market digests. Default JSON truncated microseconds. The precise fixture roundtrip through SQLite into another fresh PostgreSQL database preserved all 7,483 rows exactly. Isolated verification databases retained. Host reboot untested. Next implement provider keys before ingesting a second source.
## Phase 2 · 2026-12-18 · 0.2.0
Continue on feature/multi-source-market-data from 0fc840c. Data layer 770b46d, API and worker 0e8f9e2, UI 7210308. Check git status and compare HEAD with git ls-remote origin refs/heads/feature/multi-source-market-data. Do not merge. No external automation touched.
Start with [Docker](DOCKER.md), [recovery](BACKUP_RESTORE.md), [quality](DATA_QUALITY.md) and [API](API.md). For an initialized checkout run docker compose --profile jobs up --build -d --wait. Visit http://localhost:3000/ and http://localhost:8000/api/health/. Stop with docker compose --profile jobs down. The local .env and backups are ignored. Maintain the same Compose project name to reuse pgdata.

| Source | Current observations | Inclusive UTC calendar coverage |
|---|---:|---|
|H.10|7,470|2023-12-18 to 2026-12-11|
|ECB EURUSD|64|2026-09-21 to 2026-12-17|
|CoinPaprika BTCUSD and ETHUSD|360|2026-06-21 to 2026-12-17|

Last audit at 11 successful collections (four predating attempt tracking), seven attempts, 12 instruments, three sources, 7,894 current observations, no superseded or flagged rows and one unique compressed H.10 file. Raw decimal text populated for all current prices. The H.10 mirror was seven days behind and had 330 blank cells. Common EURUSD date 2026-12-11 showed a descriptive difference of about 0.280 percent relative to H.10. No accuracy inference.
Migration 0003 tested first on the isolated Phase 1.5 restore. Applied through 0004 on primary PostgreSQL. Repeated fetches inserted zero. Verified all six service health checks, actual worker jobs, duplicate contention, periodic pulse, live CSRF refresh, backup/isolated restore matching six market model digests, gzip validation, typecheck, production build and visual desktop/mobile inspection. Twenty deterministic tests passed on PostgreSQL and on SQLite, six Chrome flows passed with both opt-ins. One earlier failure tested upstream outage inside the new throttle window. The fixture now separates these conditions.
Remaining limits include no real-time feeds, no intraday or executable quotes, no verified Iranian data entitlement, no full point-in-time reconstruction, no automatic archive expiration, no durable catch-up for offline schedules and no cross-source accuracy verdict for unlike sessions. No host reboot or full calendar cycle observed. Before Phase 3 validate longer scheduled operation and review licensing and retention. Keep forecasting, execution and public deployment out of scope.
After a full Compose down without volume removal, the core-only and six-service starts both matched the pre-stop digests. Inspected PostgreSQL indexes and verified the price sequence was at or above the maximum stored ID.
