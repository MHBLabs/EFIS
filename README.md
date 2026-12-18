# Economic and Financial Intelligence System (EFIS)

## Docker development · 0.2.0

Run `./scripts/bootstrap.ps1 -Collect` on PowerShell 7.3+ and open http://localhost:3000/. See [Docker and Linux setup](docs/DOCKER.md), [local development](docs/LOCAL_DEVELOPMENT.md), [recovery](docs/BACKUP_RESTORE.md) and [troubleshooting](docs/TROUBLESHOOTING.md).

Use `docker compose --profile jobs up --build -d --wait` after initialization for the optional Redis, worker and single Beat service. Stop the full stack with `docker compose --profile jobs down`. Never add -v unless permanently removing data is intended.

### Multi-source dashboard
Use Forex · H.10, Forex · ECB and Crypto · CoinPaprika to switch datasets. EURUSD shows the most recent shared reference date. BTCUSD and ETHUSD are personal-use daily USD aggregates. The sources page includes collection attempts. See [sources and licensing](docs/DATA_SOURCES.md), [API](docs/API.md), [quality](docs/DATA_QUALITY.md), [contracts](docs/DATA_CONTRACTS.md) and [testing](docs/TESTING.md).

### H.10 coverage

EFIS collects real Federal Reserve Board H.10 observations via FRED and the [Exchange Rates dataset](https://github.com/datasets/exchange-rates). The dashboard covers ten reference pairs with bilingual charts, favorites, date filters, CSV export and provenance. Data can be delayed by multiple days. No executable prices, predictions, investment advice or order execution.

### Start locally

Use Python 3.12 and Node 24 with npm. For native development, run the commands for your OS. No API credentials required. Full initialization needs HTTPS access to raw.githubusercontent.com, www.ecb.europa.eu and api.coinpaprika.com. Use collect --provider h10 to fetch only the archive. If unavailable, start the server without that step and use Refresh later. The empty state never substitutes test values.

#### Linux

```bash
python3.12 -m venv .venv
.venv/bin/python -m pip install -r requirements.txt
.venv/bin/python backend/manage.py migrate
.venv/bin/python backend/manage.py collect --provider all
npm --prefix frontend ci
npm --prefix frontend run build
.venv/bin/python backend/manage.py runserver 127.0.0.1:3000 --noreload
```

#### Windows PowerShell

```powershell
py -3.12 -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe backend/manage.py migrate
.\.venv\Scripts\python.exe backend/manage.py collect --provider all
npm.cmd --prefix frontend ci
npm.cmd --prefix frontend run build
.\.venv\Scripts\python.exe backend/manage.py runserver 127.0.0.1:3000 --noreload
```

Open [the dashboard](http://127.0.0.1:3000/) in a browser on the same machine. On Codex Cloud this means Cloud Desktop. Restart the last command after a runtime restart. Rebuild after UI changes. For Vite hot reload, keep Django running and use `npm --prefix frontend run dev` in a second shell.

### Configuration and management

Use shell environment variables as listed in [.env.example](.env.example). No dotenv loader. The default local signing key is generated in memory and invalidates sessions on restart. Set EFIS_SECRET_KEY privately for stable sessions. Never expose this development server. To manage instruments run the same Python executable with `backend/manage.py createsuperuser` and visit [/admin/](http://127.0.0.1:3000/admin/). Disable instruments to retain their history. Extra instruments require a matching provider mapping to receive quotes.

### Checks

From the repository root run `.venv/bin/python backend/manage.py test markets` and `.venv/bin/python backend/manage.py makemigrations --check --dry-run` (use the Windows interpreter path above if applicable). These tests use isolated synthetic fixtures. For browser tests start the populated development server, then run in frontend/

```bash
npx playwright install chromium
npm test
```

Alternatively set CHROMIUM_PATH to an installed Chromium executable. By default the live refresh test is skipped. Set EFIS_LIVE_TEST=1 to fetch and write a real snapshot to the local development database. Allow ten seconds after a manual refresh. EFIS_BASE_URL overrides the test server URL. EFIS_CAPTURES optionally points to a screenshot output directory outside Git.

### Technical guide

[Current state](docs/PROJECT_STATE.md) · [Environment](docs/ENVIRONMENT.md) · [Architecture](docs/ARCHITECTURE.md) · [Decisions](docs/DECISIONS.md) · [Roadmap](docs/DEVELOPMENT_ROADMAP.md)
