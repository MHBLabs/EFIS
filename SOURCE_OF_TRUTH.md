# EFIS — Source of Truth

**Economic and Financial Intelligence System** · Application **0.2.0** · Phase 2 daily market data

| Reference | Verified baseline |
|---|---|
| Repository | [pouya-mhb/EFIS](https://github.com/pouya-mhb/EFIS) |
| Application revision | [c15eab8](https://github.com/pouya-mhb/EFIS/commit/c15eab855ae3f4efc4a1137f27d90e4799db728d) on `main` |
| Last review | 2026-12-18, local development stack, approximately 20:02 UTC |
| Primary environment | Windows, Docker Desktop Linux containers, WSL2, PostgreSQL 17 |
| Intended use | Private research on delayed daily reference data |

Use this file for current scope, operating instructions and decisions. [Project state](docs/PROJECT_STATE.md) records earlier checkpoints. Its branch-specific resume instructions describe the time of each checkpoint. Both infrastructure and multi-source work have since merged. Start from the verified application revision or a reviewed successor. For observed behavior, check the referenced code and dated evidence before resolving any discrepancy.

## Contents

1. [Project Identity](#1-project-identity)
2. [Vision and Mission](#2-vision-and-mission)
3. [Scope and Boundaries](#3-scope-and-boundaries)
4. [Core Principles](#4-core-principles)
5. [Current State](#5-current-state)
6. [System Architecture](#6-system-architecture)
7. [Technology Stack](#7-technology-stack)
8. [Repository Structure](#8-repository-structure)
9. [Infrastructure](#9-infrastructure)
10. [Database Architecture](#10-database-architecture)
11. [Data Sources](#11-data-sources)
12. [Data Pipeline](#12-data-pipeline)
13. [Data Quality and Provenance](#13-data-quality-and-provenance)
14. [Financial Conventions](#14-financial-conventions)
15. [API Reference](#15-api-reference)
16. [Frontend and UX](#16-frontend-and-ux)
17. [Background Services](#17-background-services)
18. [Security and Privacy](#18-security-and-privacy)
19. [Testing and Validation](#19-testing-and-validation)
20. [Operations and Recovery](#20-operations-and-recovery)
21. [Architecture Decisions](#21-architecture-decisions)
22. [Development History](#22-development-history)
23. [Development Roadmap](#23-development-roadmap)
24. [Known Limitations and Technical Debt](#24-known-limitations-and-technical-debt)
25. [Research and Decision Validation](#25-research-and-decision-validation)
26. [Development Governance](#26-development-governance)
27. [AI Development Guidelines](#27-ai-development-guidelines)
28. [Next Development Steps](#28-next-development-steps)
29. [Document Maintenance](#29-document-maintenance)

## 1. Project Identity

EFIS is an independent economic and financial intelligence application. Its current working unit is a daily observation of a defined instrument from a named source. A local operator can collect observations, inspect provenance, compare reference rates and export a selected series. The public repository contains the software and documentation. Each installation owns its database, configuration and collection history.

Version identifiers describe application behavior. A Git commit identifies the code used, and a collection ID and content hash identify the input to a particular ingestion. Record all three when investigating a discrepancy. No release tag is implied by a version number here.

## 2. Vision and Mission

The long-term goal is to support decisions with evidence from Iranian and international markets, macroeconomic releases, news and geopolitical events. The first requirement is to explain what was observed, where it came from and when EFIS could have known it. The daily dashboard establishes that foundation.

Future analysis should make uncertainty visible, compare forecasts against simple baselines and evaluate decision quality separately from realized returns. Extending coverage is useful only when the new series has clear units, timestamps, rights and a defensible comparison method.

## 3. Scope and Boundaries

| Classification | Meaning in this document |
|---|---|
| IMPLEMENTED & VERIFIED | Working path exercised with recorded evidence |
| IMPLEMENTED | Present in code with limited operational evidence |
| PARTIAL | Some intended behavior remains incomplete |
| PLANNED | On the roadmap, no delivery claim |
| PROPOSED | Candidate requiring a later decision |
| BLOCKED | A known dependency or access condition prevents progress |
| OUT OF SCOPE | Excluded from the current product or authorization |

Current delivery covers local daily collection, revision history, basic validation, a bilingual dashboard, scheduled jobs and recovery. Public deployment, brokerage connectivity, order execution, automated trading and personalized investment advice are **OUT OF SCOPE**. Analytics, news, predictions and decision models remain future work.

## 4. Core Principles

1. Preserve observations and corrections. Associate each normalized value with its input and explicitly label transformations.
2. Keep unknown times unknown. A date, a provider bucket timestamp, first receipt and public availability answer different questions.
3. Prefer reproducible decimal calculations. Never substitute a displayed rounded number for the stored value in a financial calculation.
4. Keep sources independent. A second distribution endpoint for the same upstream series adds availability, not independent evidence.
5. Preserve unusual valid observations for review. Avoid interpreting every large move as bad data or every absence as a holiday.
6. Keep tests deterministic by default. Separate real external writes from synthetic test fixtures and report failed, skipped and untested paths.
7. For future research, enforce time cutoffs, prevent information leakage, account for costs and compare against simple baselines before making claims.

## 5. Current State

The local audit on **2026-12-18 at approximately 20:02 UTC** found all six services healthy. The health endpoint returned `ok` and `0.2.0`. Market migrations through `0004_snapshots` were applied. These observations describe one installation and will change.

| Provider | Instruments | Current rows | First date | Last date |
|---|---:|---:|---|---|
| Federal Reserve H.10 | 10 | 7,470 | 2023-12-18 | 2026-12-11 |
| European Central Bank | 1 | 65 | 2026-09-21 | 2026-12-18 |
| CoinPaprika | 2 | 360 | 2026-06-21 | 2026-12-17 |

There were **12 distinct instruments and 7,895 prices**. EURUSD appears twice across providers. The database held 12 successful collection records, eight tracked attempts, one unique compressed snapshot, zero retired price rows and zero rows with stored flags. Four collections predate attempt tracking. An ECB scheduled run retrieved data at `2026-12-18T17:10:02.657246Z` and added one row after the earlier 7,894-row checkpoint.

| Capability | State | Evidence or limit |
|---|---|---|
| Daily collection, per-provider history, UI and restoration | IMPLEMENTED & VERIFIED | Real imports, replay, browser checks and isolated restores |
| Periodic task delivery | IMPLEMENTED & VERIFIED | Worker heartbeat and a successful scheduled ECB write |
| Full schedule reliability and offline recovery | PARTIAL | Full weekly cycle and durable catch-up remain open |
| Rate validation and comparison | PARTIAL | Calendar heuristics and one shared pair |
| Archive storage | PARTIAL | Full bytes for H.10 only |
| Iranian market collection | BLOCKED | Access and usage rights unresolved |

The local dataset was reconstructed by fetching new snapshots. No original cloud archive was imported. Similar counts do not establish identical ingestion histories.

## 6. System Architecture

EFIS is a modular monolith. Django owns domain rules, persistence, the HTTP API and management commands. Worker processes reuse the same backend image and collection service. The browser reads the application API without direct access to provider credentials, PostgreSQL or Redis.

```mermaid
flowchart LR
  Browser[Browser] -->|localhost 3000| Vite[React and Vite]
  Vite -->|API proxy| Django[Django and DRF]
  Browser -->|localhost 8000| Django
  Django --> Collector[Shared collection service]
  CLI[Management command] --> Collector
  Beat[Single Celery Beat] --> Redis[Redis broker]
  Redis --> Worker[Celery worker]
  Worker --> Collector
  Collector -->|HTTPS| Sources[Market providers]
  Collector --> DB[(PostgreSQL)]
  Django --> DB
  Worker -->|Pulse| Redis
  Django -->|Read pulse| Redis
```

The three core containers support manual collection independently. The optional jobs profile adds the broker, worker and scheduler. Native development can use SQLite and a prebuilt React bundle. See [architecture](docs/ARCHITECTURE.md).

### Target architecture for future phases

Keep these responsibilities within the modular monolith until measured operational needs justify separation. These are design targets. Section 5 describes delivered capabilities.

1. Acquisition and validation preserve source identity, revisions, units, permissions and time evidence.
2. Market, news and macro analysis produce dated evidence. Intermarket analysis tests changing relationships by regime. Phase 6.5 will decide the scope of geopolitical analysis. Distinguish documented facts, interpretations, hypotheses and scenarios.
3. Forecasting produces distributions by horizon. Evidence fusion aligns inputs to a common cutoff, traces shared upstream sources, preserves conflicting evidence and records uncertainty. Compare combined estimates with individual baselines.
4. A replaceable decision policy proposes an action. Independent risk checks may reduce exposure or veto the proposal. The journal preserves the original inputs, forecast, policy version, risk checks and decision before outcomes arrive.

The **hybrid probabilistic decision engine** starts with interpretable rules. Its interface accepts time-bounded evidence, a forecast, current exposure, liquidity, costs and constraints. Return a proposed action, rationale, uncertainty and invalidation conditions. Support buy, sell, hold, no trade, reduce or increase exposure, close, hedge and remaining in cash. Insufficient evidence allows abstention. Evaluate Bayesian updates, regime conditioning, scenarios and expected utility against the initial policy before adoption.

## 7. Technology Stack

| Layer | Baseline | Authoritative files |
|---|---|---|
| Backend | Python 3.12, Django 5.2.20, DRF 3.17.2 | [Python dependencies](requirements.txt), [backend image](backend/Dockerfile) |
| Database | PostgreSQL 17, psycopg 3.2.13, optional SQLite | [settings](backend/efis/settings.py), [Compose](compose.yaml) |
| Jobs | Celery 5.5.3, Redis 7.4 Alpine | [scheduler](backend/efis/celery.py), [tasks](backend/markets/tasks.py) |
| Client | Node 24, React 19, TypeScript 5.9, Vite 7, SVG, Inter and Vazirmatn | [manifest](frontend/package.json), [lockfile](frontend/package-lock.json), [frontend image](frontend/Dockerfile) |
| Verification | Django test framework, Playwright, Chromium-compatible browser, PowerShell 7.3+ scripts | [testing](docs/TESTING.md) |

Use `npm ci` for locked frontend installs. Runtime image tags pin major versions and can move between patch releases. Record resolved versions for reproducibility. The [environment log](docs/ENVIRONMENT.md) distinguishes the original cloud run from the local machine.

## 8. Repository Structure

| Location | Responsibility |
|---|---|
| [backend/efis](backend/efis/) | Settings, URL routing, ASGI/WSGI entry points and Beat configuration |
| [backend/markets](backend/markets/) | Domain models, provider adapters, collection, REST, admin, tasks and tests |
| [Migrations](backend/markets/migrations/) | Ordered schema changes and registry seeds |
| [Commands](backend/markets/management/commands/) | `collect` and read-only `audit_market` |
| [frontend/src](frontend/src/) | Navigation, charts, market types, monitoring, styles and assets |
| [frontend/tests](frontend/tests/) | Browser scenarios including opt-in live data |
| [scripts](scripts/) | Environment setup, bootstrap, backup and isolated restore |
| [docs](docs/) | Topic guides, decisions, environment evidence and roadmap |
| [AGENTS.md](AGENTS.md) and [CHANGELOG.md](CHANGELOG.md) | Contributor instructions and version summaries |

The local `.env`, database volume, backup archives, build output and test captures are private runtime artifacts. They are unnecessary for reviewing source and must stay outside Git.

## 9. Infrastructure

[Compose](compose.yaml) publishes Vite on `127.0.0.1:3000` and Django on `127.0.0.1:8000` by default. Set `EFIS_FRONTEND_PORT` and `EFIS_BACKEND_PORT` to resolve conflicts. The Vite proxy uses `backend:8000` inside Compose. The database and broker use `db:5432` and `redis:6379` internally without host port publication.

Source mounts are read-only for application containers. Dependencies are installed in the images, avoiding cross-platform virtual environments and node_modules. Rebuild when dependencies change. Restart workers after code edits. Preserve the Compose project name so the existing `pgdata` volume remains attached.

PostgreSQL readiness uses `pg_isready`. Django checks table access, Vite checks its page, Redis checks ping, the worker uses Celery inspection and Beat checks its process and schedule file. A successful heartbeat provides additional evidence of scheduler-to-worker delivery. See [Docker](docs/DOCKER.md) and [local development](docs/LOCAL_DEVELOPMENT.md).

## 10. Database Architecture

```mermaid
erDiagram
  SOURCE ||--o{ ATTEMPT : tracks
  SOURCE ||--o{ COLLECTION : supplies
  SOURCE ||--o{ PRICE : identifies
  INSTRUMENT ||--o{ PRICE : denominates
  COLLECTION ||--o{ PRICE : contributes
  ATTEMPT o|--o| COLLECTION : completes
```

| Model | Responsibility and invariant |
|---|---|
| Instrument | Unique symbol, asset, currency pair, unit, market, venue, contract, expiry, rank and active state. Quoted identity fields are read-only in admin. |
| Source | Stable code, descriptive metadata, active state, last success, failure, error and next allowed request |
| Attempt | One admitted run with trigger, start, finish, status and optional unique successful batch |
| Collection | Successful batch with provider, retrieval, ingestion, content digest, missing and inserted counts and details |
| Price | One revision, with raw text when available, normalized price, optional bid/ask and timestamp, flags, current state and retirement time |
| SnapshotFile | Compressed bytes keyed by SHA-256. Collections match by digest without a required foreign key. |

The partial unique index `current_daily_provider_quote` permits one current row per instrument, provider and date. The existing price check enforces positive values and ordered bid/ask when present. Protected foreign keys retain referenced history. Prices use `Decimal(26,10)`. The collector assigns consistent provider IDs to the batch and its prices.

Migrations `0001` and `0002` establish the original schema and ten pairs. `0003` seeds sources and crypto, verifies the legacy source name and scopes uniqueness by provider. `0004` adds snapshots. Review collisions before upgrading custom registries. The registry migration is forward-only. See [models](backend/markets/models.py) and [database procedures](docs/DATABASE.md).

### Proposed long-term storage

Keep operational records in PostgreSQL. Evaluate Parquet for historical partitions, DuckDB for analytical queries and compressed archives for infrequently used records. Retain raw responses separately from processed observations where permitted. Keep independent, tested backups even when archives exist.

Model a ten-year horizon where source coverage and rights allow. Measure growth by instrument count, frequency, revisions, indexes and backup copies. Expose measured usage and projected capacity to administrators. Require an approved per-dataset policy before automatic deletion. Phase 3 benchmarks will determine which additional technologies to adopt.

Future temporal contracts must distinguish `observation_time`, `publication_time`, `availability_time`, `retrieval_time`, `ingestion_time`, `first_seen_at` and `effective_time`. Use `as_of` as a query cutoff. Keep public availability and first knowledge by EFIS separate. An unknown release time limits what a replay can establish.

## 11. Data Sources

| ID | Coverage and method | Access and retention |
|---|---|---|
| `h10` | [Federal Reserve H.10](https://www.federalreserve.gov/releases/h10/) via FRED and the [exchange-rates mirror](https://github.com/datasets/exchange-rates). CSV with a 1,098-day lookback plus retrieval day. | Public mirror, PDDL attribution recorded in the registry. Credit the Board, FRED and archive. Compressed bytes retained by default. |
| `ecb` | [ECB reference rates](https://www.ecb.europa.eu/stats/policy_and_exchange_rates/euro_reference_exchange_rates/html/index.en.html), 90-day XML, USD per EUR | Credit ECB. Review [usage terms](https://www.ecb.europa.eu/services/using-our-site/disclaimer/html/index.en.html). No full XML retention. |
| `paprika` | [CoinPaprika](https://coinpaprika.com/education/free-crypto-historical-data-api), BTCUSD and ETHUSD from daily USD aggregate tickers | Private personal-use baseline. Manual window of 180 completed UTC days. No full JSON retention. |

H.10 supports EURUSD, GBPUSD, USDJPY, USDCAD, AUDUSD, USDCHF, NZDUSD, USDCNY, USDINR and USDMXN. Provider mappings live in [adapters](backend/markets/providers.py). Descriptive registry metadata cannot install arbitrary adapters.

Phase 2 probes reached Frankfurter and CoinGecko. Kraken, Coin Metrics and Bitstamp returned 403, and Coinbase TLS negotiation failed. These are historical local results. Iranian candidates include Navasan for currency, gold and coins, CBI and the exchange center for official series, and TSETMC for equities. Public pages alone do not establish automated data rights. See [source investigation](docs/DATA_SOURCES.md) before any new integration.

## 12. Data Pipeline

```mermaid
flowchart TD
  Trigger[Manual POST, CLI or Celery] --> Gate{Lock and cooldown}
  Gate -->|Busy or throttled| Stop[Return without fetching]
  Gate -->|Admitted| Attempt[Record attempt]
  Attempt --> Fetch[Fetch bounded provider response]
  Fetch --> Parse[Parse, normalize and validate]
  Fetch -->|Failure| Fail[Log failure and retain saved prices]
  Parse -->|Invalid| Fail
  Parse -->|Valid| Tx[Begin atomic persistence]
  Tx --> Match{Existing current quote}
  Match -->|Identical| Keep[Keep original revision and link]
  Match -->|Changed| Retire[Retire prior revision]
  Retire --> Insert[Insert new revision]
  Match -->|Absent| Insert
  Keep --> Commit[Commit batch and attempt outcome]
  Insert --> Commit
```

[Collection services](backend/markets/services.py) acquire a PostgreSQL session advisory lock per provider. SQLite uses an in-process guard for lightweight use. Disabled sources, contention and cooldown checks occur before an attempt. A supported active instrument set defines required coverage. Adapters bound reads and use a 20-second socket timeout. H.10 caps bytes at 16 MiB. The other downloads default to 1 MiB each.

Successful persistence groups snapshot handling, collection creation, comparisons, retirements, bulk inserts and success bookkeeping in a transaction. Failures roll back the batch. The service records the failure separately when storage is available. An unchanged quote retains its original retrieval link even when a later collection succeeds with zero inserts. Legacy raw text can be filled from identical source bytes if the normalized value is unchanged.

## 13. Data Quality and Provenance

Malformed schemas, invalid decimals, future or unordered observations, contradictory duplicates and incomplete mapped coverage can reject an entire batch. Equivalent duplicates are counted. Missing cells remain missing. New observations are flagged using consecutive values in the fetched window.

| Rule | H.10 | ECB | CoinPaprika |
|---|---:|---:|---:|
| Stale when age exceeds calendar days | 10 | 4 | 2 |
| Gap flag when interval exceeds days | 4 | 4 | 1 |
| Suspicious when absolute relative move exceeds | 5% | 5% | 30% |

A suspicious move is retained. The API reports age and freshness separately from provider health. There is no prior baseline for the first row in a window. Legacy observations have no comprehensive retrospective scoring. Zero flags therefore give limited assurance.

To trace a price, read the history row's `pk`, `provider_id`, `collection_id`, `raw_value`, `source_date` and optional `source_timestamp`. Inspect the batch hash, retrieval and ingestion times. H.10 and ECB hash raw bytes. CoinPaprika hashes sorted symbol identifiers and the binary digests of their responses. Only H.10 supports full file verification here. `EFIS_RETAIN_SNAPSHOTS=0` stops new archive storage while preserving existing files.

EURUSD comparison selects the latest shared date and reports the absolute difference and its percentage of H.10. Different fixing methods and unknown observation instants make an accuracy verdict ineligible. The API returns both revision IDs, a null time difference and unverified disagreement. No blended quote is persisted. See [quality rules](docs/DATA_QUALITY.md) and [data contracts](docs/DATA_CONTRACTS.md).

## 14. Financial Conventions

- A symbol expresses quote currency per one base unit. EURUSD means USD per EUR. USDJPY means JPY per USD.
- The H.10 mirror expresses domestic units per USD. EFIS derives EURUSD, GBPUSD, AUDUSD and NZDUSD by taking reciprocals before decimal quantization. Rounded inputs can affect results. ECB EURUSD is direct.
- Crypto values use USD. Stablecoin pairs, exchange-specific trades, executable bids and asks require distinct definitions. The current feeds do not establish executable fills.
- Daily source dates retain calendar precision. UTC timestamps on CoinPaprika rows are bucket labels. Open UTC days are excluded. Known instants are stored in UTC and the UI formats retrieval times in Asia/Tehran. Publication and first market availability may be unknown.
- Keep reference, free-market, official, cash and remittance series distinct. Separate spot from futures and identify dated contracts by expiry. Require explicit IRR versus IRT units, buy/sell side, gold purity and weight, coin type, trading session and tested Solar Hijri conversion before enabling Iranian instruments.
- Treat returns, chart averages, reciprocal prices and cross-source spreads as derived values. Document denominator, horizon and missing-data treatment.

### Future investor analysis

Declare the investor's base currency, quote convention and conversion source. Report nominal, currency-adjusted and real returns separately. Match inflation vintages and periods to the purchasing-power question. For Iranian investors, document market access, liquidity, transfer limits, applicable geographic and regulatory constraints and the opportunity cost of an accessible alternative. Flag unavailable conversions and infeasible trades.

## 15. API Reference

Use the frontend's relative `/api/` prefix or the local Django origin. The selector `?provider=h10` defaults to H.10. Other allowed IDs are `ecb` and `paprika`. Selection applies to overview, history, refresh, collections and quality.

| Method and route | Contract |
|---|---|
| GET `/api/health/` | Table access and application version. A database error returns 503. |
| GET `/api/overview/` | Instrument summaries, recent series, change, age and latest source batch. Sets CSRF cookie. |
| GET `/api/instruments/{symbol}/history/` | Ordered current prices with provenance. Optional inclusive ISO `start` and `end` dates. |
| POST `/api/refresh/` | Synchronous refresh of the selected provider. Requires same-origin CSRF token. Returns inserted count and retrieval time. |
| GET `/api/v1/providers/` | Registry metadata, operating state and background pulse |
| GET `/api/v1/collections/` | Newest attempts first. `page` selects 15 records at a time. |
| GET `/api/v1/data-quality/` | Per-symbol age, status, flags and retired row count |
| GET `/api/v1/instruments/{symbol}/comparison/` | Latest shared EURUSD observation or reason comparison is unavailable |
| GET `/admin/` | Django staff interface for instrument management |

Example read: [ECB history over a date range](http://localhost:8000/api/instruments/EURUSD/history/?provider=ecb&start=2026-12-01&end=2026-12-11). Invalid input returns 400, invalid CSRF 403, unknown instruments 404, busy refresh 409, cooldown 429, upstream failure 502 and storage failure 503. An existing symbol may have an empty history for a particular provider. See [routing](backend/efis/urls.py), [views](backend/markets/views.py) and [API notes](docs/API.md).

## 16. Frontend and UX

The [React application](frontend/src/main.tsx) opens on the market overview. Switch between H.10, ECB and CoinPaprika, choose an instrument, inspect its [chart](frontend/src/Chart.tsx), then open the source view for batch information. Filters and CSV exports apply to the selected series. The expanded chart supports keyboard inspection and custom dates.

Cards compare up to 30 available observations. List changes compare the two latest observations. A chart connects adjacent stored points across missing periods. A visible line does not imply a value exists on every intervening date. Manually refreshing a provider may add zero rows while advancing the last successful retrieval.

English LTR, Persian RTL, light and dark themes, local favorites and search work across responsive layouts. [Monitoring](frontend/src/Sources.tsx) polls status every minute and surfaces source health, flagged rows, background status, recent attempts and eligible display of descriptive comparisons. Monitor polling does not initiate market ingestion.

## 17. Background Services

The optional `jobs` profile runs one Beat scheduler, a Redis broker and a two-process Celery worker. [Schedules](backend/efis/celery.py) use UTC. Local equivalents below use the offset at the review date.

| Task | UTC | Asia/Tehran | Fetch policy |
|---|---|---|---|
| H.10 | Tuesday 01:20 | Tuesday 04:50 | Weekly archive |
| ECB | Monday–Friday 17:10 | Monday–Friday 20:40 | Rolling 90-day XML |
| CoinPaprika | Daily 02:15 | Daily 05:45 | 7–180 days based on last success, 180 initially |
| Pulse | Every 60 seconds | Every 60 seconds | Worker writes a Redis key with 150-second expiry |

These times are polling choices. A recent pulse verifies the messaging path without establishing provider freshness. Source cooldown is at least ten seconds after completion. Retryable network and HTTP errors allow two additional HTTP attempts with backoff. Longer Retry-After delays propagate to the caller. [Worker tasks](backend/markets/tasks.py) retry transient failures up to twice, normally after 60 and 120 seconds. Delays above one hour defer to a later run. Soft and hard task limits are 165 and 180 seconds.

A running machine and active stack are required. Check attempts after downtime and manually backfill missed windows. Avoid starting another Beat instance.

## 18. Security and Privacy

The supported trust boundary is one trusted user on loopback. Reads and CSRF-protected refresh are sessionless. CSRF does not provide authorization for a shared service. Django administration requires staff access. Keep debug disabled, allow only intended hosts and origins, and retain TLS verification. The local database bootstrap role has elevated rights. A shared environment requires separate roles and a security review.

Generate local secrets with [init-env.ps1](scripts/init-env.ps1) or follow the Linux procedure. Keep [the template](.env.example) free of credentials. Never include secret values, cookies, tokens, expanded Compose configuration, backups, SQLite files, raw archives or exported financial data in commits or reports. Treat dumps as sensitive because they may include users and sessions. Review [security guidance](docs/SECURITY.md) and [Git exclusions](.gitignore).

## 19. Testing and Validation

| Evidence | Recorded result | Scope |
|---|---|---|
| Phase 1.5 | 12 tests per engine, five Chrome flows | Core Compose, replay, restart, isolated restore and precise fixture transfer |
| Phase 2 | 20 tests on PostgreSQL, 20 on SQLite, six Chrome flows | Source isolation, conflict detection, retry, concurrency, CSRF, comparison and bilingual UI |
| Phase 2 build | TypeScript, Vite, pip check and migration drift checks passed | Application revision merged into `c15eab8` |
| Phase 2 recovery | All six market model digests matched after isolated restore and Compose recreation | 7,894-row checkpoint |
| Documentation review | Health, migration list, database audit and successful scheduled ECB attempt inspected | 7,895-row checkpoint. Application suites were not rerun for this documentation change. |

Run these checks only against a development environment with isolated test databases. Confirm the test database name is safe before approving any recreation prompt.

```sh
docker compose config -q
docker compose --profile jobs config -q
docker compose exec backend python manage.py check
docker compose exec backend python manage.py makemigrations --check --dry-run
docker compose exec backend python manage.py test markets
docker compose exec -e EFIS_DB_ENGINE=sqlite backend python manage.py test markets
docker compose exec backend pip check
docker compose exec frontend npm run build
```

For browser verification, install locked frontend dependencies and Playwright Chromium or set `CHROMIUM_PATH` to an installed browser. Run `npm --prefix frontend test` against a populated local stack. `EFIS_MULTI_TEST=1` requires ECB and crypto history. `EFIS_LIVE_TEST=1` authorizes a real H.10 write during the test. Record enabled flags, failures, retries and skips. See [test guidance](docs/TESTING.md) and [browser scenarios](frontend/tests/market.spec.ts).

## 20. Operations and Recovery

**First run on Windows.** Start Docker Desktop with Linux containers. From the repository root in PowerShell 7.3+, run the following. The collection flag contacts all configured providers.

```powershell
./scripts/bootstrap.ps1 -Collect
```

The [bootstrap script](scripts/bootstrap.ps1) creates a missing environment file, checks ports, builds, runs migrations explicitly and waits for health. Omit `-Collect` to initialize without external ingestion. Linux setup and alternate image configuration are in [Docker](docs/DOCKER.md) and [troubleshooting](docs/TROUBLESHOOTING.md).

**Routine operation after initialization.** Choose the core or full profile. Use the same Compose project name each time.

```sh
# Core only
docker compose up --build -d

# Include scheduled work after migrations
docker compose --profile jobs up --build -d --wait
docker compose --profile jobs ps
docker compose exec backend python manage.py audit_market

# Explicit external write when required
docker compose exec backend python manage.py collect --provider all

# Stop the complete stack and keep named volumes
docker compose --profile jobs down
```

Open the [dashboard](http://localhost:3000/), [health endpoint](http://localhost:8000/api/health/) or [admin](http://localhost:8000/admin/). After schema changes, back up first, pause writers, validate upgrades on a separate database and run `docker compose exec backend python manage.py migrate --noinput` once before resuming jobs.

**Recovery drill.** Pause writers, capture `audit_market`, then run `./scripts/backup.ps1`. Store the archive and its reported hash privately. Verify the file with `Get-FileHash`. Run `./scripts/restore.ps1 -Dump ./backups/<file>.dump` with a trusted archive. Compare all digests, counts and coverage. The script creates an isolated database and leaves the primary unchanged. Use binary-safe Compose file transfer. For SQLite transfers use the `precise` serializer on matching schemas to preserve microseconds.

**Never run `docker compose down -v` on a populated installation.** Volume removal can destroy the database. If an apparently empty database appears, inspect the Compose project and volume identity before writing anything. See [backup and restore](docs/BACKUP_RESTORE.md).

## 21. Architecture Decisions

| Decision | Reason | Revisit when |
|---|---|---|
| Modular Django application with shared workers | One implementation of financial rules for API, CLI and jobs | Workloads require independently scaled or isolated ownership |
| PostgreSQL in Compose, SQLite for lightweight use | Concurrent writer coordination and convenient local testing | A change depends on engine-specific behavior |
| Daily keys scoped by source | Preserve conflicting observations and corrections | Intraday or multiple frequencies require a new uniqueness model |
| Decimal normalization and content digests | Trace transformations and verify retained bytes | New feeds exceed current precision or require a different canonical format |
| SVG charts and a relative API proxy | Keep the bilingual dashboard lightweight and same-origin | Multi-panel rendering or data volume exceeds measured limits |
| Optional scheduler and broker | Keep manual operation available during job outages | Durable catch-up or distributed scheduling becomes mandatory |
| Descriptive comparison | Fixings differ in time and method | Two feeds have compatible sessions, timestamps and measurement conventions |

See [decision history](docs/DECISIONS.md). Record the alternative considered, reason, tradeoff and migration impact when changing a decision.

## 22. Development History

| Milestone | Git evidence | Outcome |
|---|---|---|
| Phase 0 | `bc685d2` | Initial repository and environment assessment |
| Phase 1, 0.1.0 | `5771ff2`, `56c7158`, `8c4f6ef`, `2be0d37` | H.10 ingestion, admin, interactive UI, cloud validation |
| Foundation merge | `d33716e` | Foundation integrated into main |
| Phase 1.5, 0.1.5 | `9644441`, `8d36622`, `0fc840c` | Local Docker, PostgreSQL, scripts, recovery and fixture precision |
| Phase 2, 0.2.0 | `770b46d`, `0e8f9e2`, `7210308`, `13b6524` | Multi-source storage, tasks, monitoring and dashboard |
| Combined merge | [c15eab8](https://github.com/pouya-mhb/EFIS/commit/c15eab855ae3f4efc4a1137f27d90e4799db728d) | Both development branches integrated into main |

The Phase 2 branch descended from the Phase 1.5 branch. The combined merge therefore includes both histories. [Changelog](CHANGELOG.md) summarizes versions. [Project state](docs/PROJECT_STATE.md) preserves the circumstances of each validation run.

## 23. Development Roadmap

The [roadmap](docs/DEVELOPMENT_ROADMAP.md) defines sequencing. The following evidence describes what each phase should establish. Future rows are planning targets and carry no implementation authorization.

| Phase | State | Deliverable and evidence |
|---|---|---|
| 0 | Completed | Discovery, repository identity and environment baseline |
| 1 | Completed | Real H.10 observations, functional API and bilingual UI |
| 1.5 | Completed | Local Docker development, PostgreSQL persistence and recovery drill |
| 2 | Delivered daily baseline | Independent sources, overlapping EURUSD, crypto, quality and scheduled jobs with limits in section 24 |
| 3 | Planned | Historical infrastructure with revision replay, availability semantics and tested recovery |
| 4 | Planned | Advanced dashboard with accessible comparisons and reliable exports |
| 5 | Planned | News intelligence with usage rights, timestamps and deduplication |
| 6 | Planned | Macro releases with reference periods, release calendars and vintages |
| 6.5 | Decision deferred | Decide whether and how to pursue geopolitical intelligence when reached |
| 7 | Planned | Financial and intermarket analytics with validated returns, volatility and regime metrics |
| 8 | Planned | Forecasting and backtesting with temporal holdouts, costs and baselines |
| 9 | Planned | Evidence fusion, risk constraints, decision support and an auditable decision journal |
| 9.5 | Decision deferred | Decide scope and criteria for paper trading and forward validation when reached |
| 10 | Planned | Automated reporting and notifications with traceable evidence |
| 11 | Planned | Production deployment subject to approval, security and recovery review |
| 12 | Planned | Advanced AI and optional extensions with measured benefit |

## 24. Known Limitations and Technical Debt

| Limitation | Operational consequence | Mitigation or next check |
|---|---|---|
| Delayed daily sources | Dashboard values cannot support live execution | Display observation date and retrieval separately |
| Missing original availability information | Historical revisions alone cannot prove what was knowable | Track first-seen and release evidence before backtests |
| Calendar heuristics | A closure may look like a gap | Introduce source-specific publication calendars |
| Partial archives and indefinite H.10 retention | Some responses cannot be replayed and storage can grow | Review rights, storage growth and retention before changing policy |
| Single shared pair with different methods | Price differences have no reliable verdict | Keep both observations and label the spread descriptive |
| No durable offline catch-up | A sleeping host can miss scheduled work | Inspect attempts and manually refresh within available windows |
| Single-user development trust model | Remote or multi-user exposure is unsafe | Require security design and separate deployment approval |
| Incomplete operational evidence | Host reboot and a full weekly cycle remain unverified | Perform controlled recovery and observe scheduled runs |

## 25. Research and Decision Validation

Predefine hypotheses, horizons, eligible assets, benchmarks and metrics. Use point-in-time universes to control survivorship bias. Fit preprocessing and models within each chronological training window. Exclude overlapping labels across split boundaries. Run walk-forward validation and reserve an untouched final holdout. Record all trials and account for multiple testing and selection bias.

| Evaluation | Evidence |
|---|---|
| Forecast quality | Compare with naive baselines by horizon and regime. Check probability calibration, proper scores and interval coverage where applicable. |
| Decision quality | Evaluate policy compliance, expected utility, alternatives, conflicting evidence and risk limits using only information available at the cutoff. |
| Financial performance | Simulate feasible fills after the decision. Include spread, slippage, fees, sizing, overlapping positions and portfolio accounting. Report net performance, turnover and drawdown against accessible benchmarks. |

Version datasets, code, settings and models. Monitor distribution shifts, validate retraining independently and retain a tested rollback path. Model promotion requires review. No live execution is authorized. Any future consideration requires prior paper trading and forward validation with timestamped decisions and simulated fills.

## 26. Development Governance

### Coordination across development environments

Before proposing a phase, check the latest reviewed reference and roadmap against the target Git revision. Use the verified commit for implementation, a dated local audit for runtime facts, this document for current scope, the roadmap for sequence, project state for historical checkpoints and decision records for architectural rationale. Record unresolved discrepancies with their evidence. Preserve previous measurements.

Conversation proposals require owner approval before changing scope or sequencing. Synchronize both planning documents when sequencing changes. Record the branch and commit when handing work between environments. Distinguish branch proposals from merged changes.


GitHub is the authoritative code repository. Inspect the worktree and remote references before work. Preserve local changes, branch from a verified base and keep commits small enough to review. Inspect staged paths and content for secrets, generated files and unrelated changes. Push only authorized branches and compare the local SHA with the exact remote reference. Merging and deployment require explicit approval.

Keep application version declarations, health responses, frontend metadata and the changelog synchronized when shipping application changes. A documentation-only review can update the review timestamp without changing the product version. Preserve historical migrations. Add new migrations with an upgrade test on isolated data, documented recovery and explicit handling of populated installations.

Before closing a phase, complete the maintenance checklist in section 29 and follow [AGENTS.md](AGENTS.md). Keep source code, configuration, technical documentation and commit messages in English.

## 27. AI Development Guidelines

1. Read [project state](docs/PROJECT_STATE.md) first, then this reference and the relevant topic guides. Follow the current user request and repository instructions. Communicate with the user in Persian.
2. Check branch identity, local changes, relevant tests and actual service availability. Resolve stale status claims with evidence. Do not infer the contents of a database from a prior report.
3. Stay inside EFIS. Avoid external repositories, global machine settings and deployment changes unless separately authorized.
4. Work incrementally. Preserve source-specific history, units, decimal precision and timestamps. Use labeled synthetic fixtures only in tests. Report real provider access failures without bypassing restrictions.
5. Exercise affected paths and disclose what was executed, failed, skipped or blocked. Include reproduction steps and concrete evidence. Keep private datasets and credentials out of generated artifacts.
6. Review the final diff, maintain the reference at phase completion and report the actual branch and synchronization status. Avoid silently implementing later roadmap phases.

## 28. Next Development Steps

**Phase 3 — Historical Data & Research Infrastructure** targets version 0.3.0. Follow the [3.0–3.9 plan and exit criteria](docs/DEVELOPMENT_ROADMAP.md#phase-3--historical-data--research-infrastructure), starting with Phase 2 stabilization. Establish the following evidence before relying on the data for historical research.

1. Review at least one full weekly run of scheduled attempts, including the weekly archive, weekday releases and weekend crypto. Distinguish missing jobs from legitimate no-change batches.
2. Inventory available timestamps per source. Define explicit unknown values, release evidence, retrieval time, ingestion time and first availability to EFIS. Document what cannot be reconstructed.
3. Specify an as-of query for corrections and reversals. Verify with a test in which a later revision cannot change an earlier result. Include same-date quotes from multiple sources.
4. Decide retention and access policies per dataset. Measure backup size, validate integrity after restore and plan for a missing or corrupted archive.
5. Define safe catch-up rules for outages, duplicate deliveries and rate limits. Test that overlapping windows preserve independent revisions and do not manufacture retrieval events.

Exit evidence should include replay tests on isolated databases, a recovery drill, measured coverage and an explicit list of unsupported historical claims. Forecasting remains outside this phase.

## 29. Document Maintenance

**Update this file after every project phase, including intermediate phases, before declaring that phase complete.** The contributor closing the phase owns the update. Include it in the phase's reviewed changes. If a capability is unchanged, retain its verified scope and avoid assigning it a newer test date.

- [ ] Refresh the application revision, version, review date and phase status. Use an existing verified implementation commit to avoid self-referential commit hashes.
- [ ] Reconcile features, architecture diagrams, dependency versions, database changes, sources, endpoints, schedules and operator commands against the implementation.
- [ ] Run a read-only audit where available. Date the counts and coverage. If access is blocked, retain the previous dated snapshot and explain why it could not be refreshed.
- [ ] Separate newly executed checks from historical evidence. Record failures, skipped checks, recovery results and open risks.
- [ ] Update decisions, development history, roadmap, next actions and related topic documents. Preserve past measurements in the historical record.
- [ ] Verify all 29 sections, contents links, diagrams, file references and secret exclusions. Review the staged diff and confirm the remote SHA after an authorized push.

When the running system and this document differ, identify the code revision, environment and observation time first. Correct the affected claim or implementation and record the evidence. Never alter financial history to make an earlier report appear current.
