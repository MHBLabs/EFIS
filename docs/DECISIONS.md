# Decisions · v0.1

1. Use Django 5.2 LTS, DRF and built-in admin for typed data, migrations, operations and REST in a modular monolith. SQLite supports local single-writer use without provisioning. Revisit PostgreSQL for concurrent writers or long histories.
2. Use React, TypeScript, Vite, locally packaged fonts and SVG charts. One interactive line series does not require Plotly or ECharts. Reconsider ECharts for multi-panel or high-density analysis.
3. Start with Federal Reserve H.10 reference FX via a public GitHub CSV mirror. No key or recurring fee. Report missing values, source age and inversion explicitly. A date does not establish intraday availability. Data licensing and credits are separate from code licensing.
4. Use standard library CSV and Decimal. Defer Pandas and NumPy to analytics, Polars to demonstrated batch bottlenecks. Defer scikit-learn, XGBoost and PyTorch until baseline experiments warrant them.
5. On-demand collection avoids a Redis broker, Celery workers and Beat scheduler. Revisit for scheduled or long-running jobs. Native installation is simpler across Windows and Linux than requiring Docker and Compose now. Add hosted GitHub Actions after confirming workflow permissions and budget. Keep checks reproducible locally.
## 0.1.5
Use PostgreSQL 17 for Docker and SQLite for lightweight native use. Keep explicit migrations outside container entrypoints. Use an internal database, local port publishing, same-origin proxy and generated secrets. Verify portable backups by full row digests.
## 0.2
Keep daily canonical instruments, isolate revisions by provider and use PostgreSQL session advisory locks across HTTP, CLI and Celery. Keep schedules optional. Persist H.10 bytes once in the same recoverable database as their hash. Limit comparison to descriptive common-date differences pending credible session alignment.
