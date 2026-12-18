# Roadmap v0.2

Phases 0, 1 and 1.5 completed. Phase 2 delivers the daily multi-source baseline. See PROJECT_STATE.md for limits and remaining validation.

| Phase | Deliverable | Exit evidence |
|---|---|---|
|0|Environment and repository assessment|Recorded baseline and access probes|
|1|Market dashboard and collection MVP|Real series, API and browser tests|
|1.5|Local Docker development (0.1.5)|PostgreSQL, restore, browser and persistence checks|
|2|Multi-source market data (0.2.0)|Second licensed provider, unit and venue reconciliation|
|3|Historical infrastructure|As-of replay, corrections, retention and restore checks|
|4|Advanced dashboard|Comparison and accessible export workflows|
|5|News intelligence|Source rights, versioned ingestion, measured deduplication|
|6|Macro intelligence|Release calendars and vintage-aware observations|
|6.5|Decision point for geopolitical intelligence|Decide whether to proceed and define scope, evidence standards and data rights then|
|7|Financial analytics and intermarket relationships|Validated returns, volatility and regime metrics|
|8|Forecasting and backtesting|Locked temporal tests against simple benchmarks after costs|
|9|Evidence fusion, risk and decision support|Separate policy, risk veto and outcome journal|
|9.5|Decision point for paper trading and forward validation|Decide scope and acceptance criteria then. Live execution remains excluded|
|10|Automated reports and notifications|Auditable evidence links and delivery controls|
|11|Production readiness and deployment|Security, monitoring, recovery, explicit approval|
|12|Advanced AI and optional extensions|Measured incremental value against locked benchmarks|

Phases 6.5 and 9.5 reserve decisions only. Neither authorizes development. Any future consideration of live execution requires prior paper trading and forward validation, plus separate approval. Deployment in Phase 11 grants no trading authority.

## Phase 3 — Historical Data & Research Infrastructure

Target version **0.3.0**. This plan covers data and reproducibility. Forecasting, model training and signals remain outside Phase 3. See [current state and operating limits](../SOURCE_OF_TRUTH.md#5-current-state).

| Step | Scope | Evidence required to close |
|---|---|---|
| 3.0 | Phase 2 stabilization | Observe a full weekly schedule and test restart and offline recovery. Check gaps and jumps across collection boundaries and after corrections to adjacent prices. Review provider independence. |
| 3.1 | Market series architecture | Distinguish instrument, provider, venue, frequency, price type, session, currency, unit and contract. Test uniqueness and migration of populated daily series without collisions. |
| 3.2 | Temporal data model | Document observation, publication, availability, retrieval, ingestion, first receipt and effective times per source. Test unknown times and explicit query cutoffs. |
| 3.3 | Historical backfill | Demonstrate resumable, rate-limited imports with overlapping windows. Repeated inputs must preserve revisions and actual retrieval times. Report gaps and inaccessible history. |
| 3.4 | Raw storage and retention | Record permissions, retention and access per source. Verify hashes and demonstrate handling of missing or corrupt payloads. |
| 3.5 | Analytical storage and queries | Benchmark PostgreSQL against candidate Parquet and DuckDB workflows on the same permitted data. Check decimal and timestamp fidelity, latency, disk use and maintenance cost before adoption. |
| 3.6 | Capacity monitoring | Measure database, index, archive and backup growth. Show usage to the operator and document capacity estimates by series count, frequency and retention. |
| 3.7 | Point-in-time replay | Test corrections, reversals, same-date providers and late arrivals. Later inputs must leave earlier as-of results unchanged. Flag unsupported reconstruction. |
| 3.8 | Reproducible datasets | Record source and revision IDs, hashes, cutoff, code revision, schema and transformations. Rebuild and compare ordered rows and checksums. |
| 3.9 | Integrity and recovery | Restore isolated copies, verify counts, relationships, hashes and replay results, then publish coverage, recovery timings and remaining limitations. |

Record evidence and open limitations in [the project reference](../SOURCE_OF_TRUTH.md#29-document-maintenance) at each step. A target version does not establish a release date.
