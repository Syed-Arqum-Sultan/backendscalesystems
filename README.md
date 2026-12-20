# ScaleEats: food-delivery backend

A food-delivery backend (DoorDash / Uber Eats style) built as a **modular monolith** on Django + DRF, designed to be split into services later. It is a learning project: every architectural choice is written up with alternatives, trade-offs and failure modes in [docs/architecture/](docs/architecture/).

## What's in it

| Context | Covers |
|---|---|
| `identity` | Registration, login, token refresh, `me` (JWT) |
| `catalog` | Restaurants and menus |
| `ordering` | Carts, orders, cancellation, **idempotent order creation**, transactional **outbox** events |
| `payments` | Payment webhook handling |
| `dispatch` | Driver location updates and delivery claiming |
| `notifications` | Signal-driven notifications with pluggable adapters, plus a worker service |
| `ops` | Admin order listing |

Cross-cutting: health (`/health/`), readiness (`/ready/`) and Prometheus metrics (`/metrics/`) endpoints, OpenAPI docs (`/api/docs/`), structured logging, pagination and uniform error handling.

## Architecture

```
Clients → Nginx → Django/DRF → Postgres
                 ↘ Redis (cache, locks, rate counters)
                 ↘ RabbitMQ ← Celery workers
                 ↘ Prometheus metrics
```

Why a modular monolith first, what breaks at 10x traffic and what gets extracted first: see [00-overview](docs/architecture/00-overview.md), [02-data-and-consistency](docs/architecture/02-data-and-consistency.md) and [05-distributed-evolution](docs/architecture/05-distributed-evolution.md).

## Quick start

```bash
python -m venv .venv && source .venv/bin/activate   # Windows: .\.venv\Scripts\activate
pip install -r requirements.txt
cp .env.example .env
python manage.py migrate
python manage.py runserver
```

Health check: `GET http://127.0.0.1:8000/health/`

### Docker Compose

```bash
docker compose up --build
```

Runs the API, Postgres, Redis, RabbitMQ, a Celery worker and Celery beat (Nginx under the `full` profile).

## Tests

```bash
pytest
```

Current tests cover health, auth, order idempotency with the payment webhook, and delivery claiming. CI runs on GitHub Actions.

## Deployment skeletons

`Dockerfile`, `k8s/deployment.yaml`, `nginx/nginx.conf`, `observability/prometheus.yml` and a Terraform starting point in `terraform/`.

## Roadmap

See [docs/architecture/04-roadmap.md](docs/architecture/04-roadmap.md).
