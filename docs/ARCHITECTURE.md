# EFIS architecture

One Django process and one React client. The registry maps instrument identities and quote conventions to a fixed market provider. The collector requests a batch. Validation checks dates, denominations and numeric bounds. Storage owns source metadata and revisions. REST exposes the latest view and ordered observations. Monitoring owns database readiness, ingestion failures and freshness. The dashboard reads this API. A refresh is an explicit write. No trading interface.

## Future boundaries

Macro providers supply reference periods, release timestamps and vintages. News collection preserves the original item and corrections. News intelligence clusters and labels evidence. Geopolitical analysis records facts separately from transmission hypotheses. Analytics consumes time-bounded observations. Forecasts store immutable predictions, horizon, uncertainty, information cutoff and model ID. Evaluation joins matured outcomes only, uses walk-forward folds and a locked holdout, fits transforms within each fold and reports calibration against naive baselines. Test future-data perturbations, multiple comparisons and costs before claiming an advantage.

Decision support proposes actions given evidence and constraints. Risk independently vetoes them. Track policy compliance separately from realized outcomes. Reports cite evidence. Notifications deliver approved reports. An optional assistant can explain evidence without modifying records. The independent twice-daily ChatGPT automation offers reporting ideas only. It has no assumed software connection. External research engines remain optional future adapters.

Planned asset coverage includes Iranian free and official FX (distinct IRR and IRT), metals and coins, Tehran equities, global equities, indices, currencies, digital assets, commodities, energy and bonds. Add market calendars, adjusted series, contract identity and settlement rules before extending coverage.
