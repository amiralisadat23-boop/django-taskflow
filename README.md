# Django TaskFlow

A production-minded background job API built with Django REST Framework, Celery, Redis, and PostgreSQL.

## Features
- Create and inspect background jobs through a REST API.
- Execute jobs asynchronously with Celery workers.
- Track queued, running, succeeded, and failed states.
- Retry transient failures with bounded exponential backoff.
- Health endpoint and Django admin.
- Docker Compose development environment and automated tests.

## Quick start

1. Copy the environment template:
   `cp .env.example .env`
2. Start the services:
   `docker compose up --build`
3. In another terminal, apply migrations:
   `docker compose exec web python manage.py migrate`
4. Open the API at [http://localhost:8000/api/jobs/](http://localhost:8000/api/jobs/) and health at [http://localhost:8000/health/](http://localhost:8000/health/).

The API currently permits unauthenticated access for local development. Add authentication and permissions before exposing it publicly.

## Create a job

```bash
curl -X POST http://localhost:8000/api/jobs/ \
  -H "Content-Type: application/json" \
  -d '{"task_type":"demo.echo","payload":{"message":"Hello from TaskFlow"}}'
```

Supported task types: `demo.echo` and `demo.fail_once`.

## Run tests

```bash
python -m pip install -r requirements.txt
python manage.py test
```

## Architecture

- **Django + DRF** expose the job API.
- **PostgreSQL** stores durable job state.
- **Redis** is the Celery broker.
- **Celery worker** executes jobs outside the request/response cycle.

## Project status

Initial MVP. Recommended next steps: authentication, per-user quotas, scheduled jobs, idempotency keys, dead-letter handling, metrics, and integration tests against real Redis/PostgreSQL.

## License

MIT
