# Development
Follow [Docker](DOCKER.md) for the primary workflow. Use the README native path for SQLite. Compose reads .env, native Django reads process variables. Use EFIS_FRONTEND_PORT and EFIS_BACKEND_PORT for alternate loopback ports. Native Vite uses the Django port 3000 by default. Change EFIS_API_TARGET for other native backends. Avoid mixing native and Compose listeners.
Create a staff account with `docker compose exec backend python manage.py createsuperuser`.
