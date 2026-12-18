# EFIS architecture

One Django process and one React client. The registry maps instrument identities and quote conventions to a fixed market provider. The collector requests a batch. Validation checks dates, denominations and numeric bounds. Storage owns source metadata and revisions. REST exposes the latest view and ordered observations. Monitoring owns database readiness, ingestion failures and freshness. The dashboard reads this API. A refresh is an explicit write. No trading interface.

## Future boundaries

Macro providers supply reference periods, release timestamps and vintages. News collection preserves the original item and corrections. News intelligence clusters and labels evidence. Geopolitical analysis records facts separately from transmission hypotheses. Analytics consumes time-bounded observations. Forecasts store immutable predictions, horizon, uncertainty, information cutoff and model ID. Evaluation joins matured outcomes only, uses walk-forward folds and a locked holdout, fits transforms within each fold and reports calibration against naive baselines. Test future-data perturbations, multiple comparisons and costs before claiming an advantage.

Decision support proposes actions given evidence and constraints. Risk independently vetoes them. Track policy compliance separately from realized outcomes. Reports cite evidence. Notifications deliver approved reports. An optional assistant can explain evidence without modifying records. The independent twice-daily ChatGPT automation offers reporting ideas only. It has no assumed software connection. External research engines remain optional future adapters.

Planned asset coverage includes Iranian free and official FX (distinct IRR and IRT), metals and coins, Tehran equities, global equities, indices, currencies, digital assets, commodities, energy and bonds. Add market calendars, adjusted series, contract identity and settlement rules before extending coverage.

## v0.1 runtime contract

- `markets.providers.MarketProvider` declares name, URL, supports(instrument) and fetch(symbols). H10Provider reads one bounded CSV over HTTPS with a 20-second socket timeout and 16 MiB response cap. A bad schema, conflict, invalid decimal, missing instrument or future date aborts the batch. Empty cells count as missing and leave history untouched.
- The [mirror](https://github.com/datasets/exchange-rates) credits the [Federal Reserve Board H.10](https://www.federalreserve.gov/releases/h10/) via FRED and declares PDDL 1.0. The archive is local currency per USD. EFIS takes reciprocals for EUR, GBP, AUD and NZD to display conventional pairs. These are derived from rounded inputs and can differ slightly from primary quotes. No bid, ask or intraday publication time is supplied. Null means unknown.
- The instrument code identifies a unique series. Register different symbols for IRR and IRT, official and free exchange rates, spot and dated futures. Reference observations are distinct from executable prices. The initial registry only maps the ten configured H.10 spot reference series.
- Collection records the actual UTC retrieval time, dataset hash and blank count. Price records the observation date, optional exact timestamp, quality and originating collection. Only the latest revision is current. Corrections retire the old row and insert the replacement atomically. An unchanged value retains the original retrieval link. Chart queries use the latest revisions. This view cannot support point-in-time historical forecasts. Retain complete original files, publication history and a true as-of query before such evaluations.
- The ingestion window spans the latest 1,098 calendar days plus the retrieval day. Existing history is retained. The API exposes all retained current observations. Chart periods approximate months as 30 days. Date range endpoints are inclusive. Missing dates have no records. The chart connects adjacent observations. Cards show changes over up to 30 observations and the list compares consecutive available rates. Age uses calendar days in UTC.

## Local HTTP surface

| Method and path | Behavior |
|---|---|
|GET /api/health/|Connectivity and table readiness, 503 on database failure|
|GET /api/overview/|Active registry, latest rate, available metadata, source and recent series. Sets CSRF cookie|
|GET /api/instruments/USDJPY/history/?start=2025-01-01&end=2025-01-31|Ordered current rates with optional ISO dates. Invalid range returns 400, unknown symbol 404|
|POST /api/refresh/|Same-origin CSRF token required in X-CSRFToken. Returns insertion count, 429 on local throttle, 409 if busy, 502 on provider failure or 503 on database write failure|
|/admin/|Staff management of instruments. Existing quoted series have immutable identity fields|

Public reads and CSRF-protected sessionless refresh are intended for a single-user loopback installation. The throttle is process-local. Do not expose it on a shared network without access controls, shared rate limits, secure static hosting and authenticated writes.
## 0.1.5 runtime
Compose runs Vite, Django and PostgreSQL. Django retains the native built-dashboard route for non-container use. Docker serves the dashboard via Vite only. See [Docker](DOCKER.md) and [database](DATABASE.md).
## 0.2 supersedes single-provider assumptions
Source adapters, collection services, optional workers and dashboard use one Django schema. Read [contracts](DATA_CONTRACTS.md), [quality](DATA_QUALITY.md), [API](API.md), [providers](DATA_SOURCES.md) and [jobs](DOCKER.md). Versioned monitoring augments legacy H.10 defaults. Only FX and daily crypto reference data are enabled.
