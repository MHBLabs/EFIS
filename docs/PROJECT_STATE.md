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
