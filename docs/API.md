# Local REST
All endpoints return JSON except Django CSRF rejection and admin. GET /api/health/ checks required tables. GET /api/overview/ establishes the CSRF cookie. GET /api/instruments/{symbol}/history/ accepts inclusive ISO start and end. POST /api/refresh/ requires the same-origin X-CSRFToken. These market routes take ?provider=h10 (default), ecb or paprika. Invalid provider or date returns 400, unknown symbol 404, busy 409, cooldown 429, upstream failure 502, storage failure 503. Unsupported history is empty. Daily history is ordered and includes source and revision identifiers. JSON numeric prices support charts. Use stored decimals for exact arithmetic.
- GET /api/v1/providers/ lists metadata, last success/failure, health and background pulse.
- GET /api/v1/collections/?provider=ecb&page=1 returns attempts newest first, 15 per page. Records begin with Phase 2.
- GET /api/v1/data-quality/?provider=paprika reports per-symbol age, status and flagged and retired row counts.
- GET /api/v1/instruments/EURUSD/comparison/ gives the latest common date and descriptive spread or an ineligibility reason.

Read access and throttled, CSRF-protected sessionless refresh are for trusted single-user loopback use only. Admin requires staff authentication.
