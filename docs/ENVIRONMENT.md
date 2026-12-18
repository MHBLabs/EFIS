# Cloud assessment · 2026-12-18

Debian 13.7 x86-64. The shell reports 3 CPUs, with a cgroup quota of 2 CPU equivalents and an 8 GiB memory ceiling. Workspace overlay 7.9 GiB, about 7.4 GiB initially free. Python 3.12.14, pip 26.2.2, uv, SQLite 3.53.1, Node 24.22.3, npm 11.19.1, pnpm. No local psql, postgres or redis-server executable found. Managed Docker 29.9.2 and Compose 2.40.3 responded with appropriate session permissions. No container is required.

Restricted network. The ordinary command sandbox could not reach the proxy. The permitted network path reached PyPI, npm and raw.githubusercontent.com. Frankfurter's v1 latest API received a proxy 403. No grant changes or private keys required. Outside this workspace verify access independently.

Chromium and Playwright installed. Cloud Desktop tools offered. Only SSH appeared in the portal list. No hosted HTTP URL or automatic SSH preview forwarding tool. Use localhost in Cloud Desktop. This is a temporary development runtime. Windows compatibility is a design target and requires a separate Windows run.

Cloud Desktop was subsequently verified by opening the loopback dashboard in shared Chrome. Playwright used /usr/bin/chromium in separate test sessions. Browser launch, local socket binding and outbound provider/package traffic required the environment's approved execution path.
## Local Windows assessment · 2026-12-18
Windows 11 Pro build 28000, i7-7700HQ, about 16 GiB RAM, 419 GB free on project drive. PowerShell 7.7, Git 2.54, native Python 3.14.6, Node 26.4 and npm 11.17. Chrome and Edge available. Ports 3000 and 8000 initially free. Docker Desktop Linux engine 28.5.1, WSL2, Compose 2.40.2. Built with Python 3.12.16 from public ECR after Docker Hub HTTP 403, Node 24.24 and PostgreSQL 17.12. No EFIS database or migration archive found in checkout. GitHub and H.10 reachable from host.
## Phase 2
The jobs profile uses the same Python image as Django, Redis 7.4 Alpine, Celery 5.5.3 with a two-process worker and one Beat. Local private backups and validation databases were retained. No firewall, WSL or Docker Desktop security changes.
