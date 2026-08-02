# ScaleEats — Production-grade food delivery backend (learning project)

Modular monolith (Django + DRF) evolving toward distributed architecture.
See [docs/architecture/](docs/architecture/) and [PROJECT_SPEC.md](PROJECT_SPEC.md).

## Prerequisites (Docker — recommended)

Install on your **local machine**:

- [Docker Desktop](https://www.docker.com/products/docker-desktop/) (Windows / macOS), or Docker Engine + Compose (Linux)

Check:

```bash
docker --version
docker compose version
```

## Quick start with Docker (local)

```bash
git clone https://github.com/syed-arqum-sultan/backendscalesystems.git
cd backendscalesystems

# optional: override secrets used by compose (${VAR} substitution)
cp .env.example .env

docker compose up --build
# or detached:  make up
```

First run downloads Postgres, Redis, and RabbitMQ images and builds the API image.

### Services & ports

| Service | Address |
|---------|---------|
| API | http://localhost:8000 |
| Health | http://localhost:8000/health/ |
| Postgres | `localhost:5432` (user/password/db: `scaleeats`) |
| Redis | `localhost:6379` |
| RabbitMQ AMQP | `localhost:5672` |
| RabbitMQ UI | http://localhost:15672 (`guest` / `guest`) |
| Nginx (optional) | http://localhost:8080 |

Celery **worker** and **beat** run as containers (no browser UI).

### Optional Nginx front door

```bash
docker compose --profile full up --build
# or: make up-full
```

### Useful commands

```bash
docker compose ps                 # which containers are up
docker compose logs -f api        # API logs
docker compose down               # stop
docker compose down -v            # stop + wipe Postgres volume

# inspect data
docker compose exec db psql -U scaleeats -d scaleeats
docker compose exec redis redis-cli
# RabbitMQ queues: open http://localhost:15672
```

Or use the Makefile: `make up`, `make ps`, `make logs`, `make health`, `make db-shell`, `make redis-cli`.

You do **not** install Postgres, Redis, RabbitMQ, or Celery on the host — Docker Compose runs them as containers.

## Quick start (local, no Docker)

```bash
# Linux / macOS
python3.12 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
cp .env.example .env
python manage.py migrate
python manage.py createsuperuser  # optional
python manage.py runserver

# Windows
# py -3.12 -m venv .venv
# .\.venv\Scripts\activate
# pip install -r requirements.txt
# copy .env.example .env
# python manage.py migrate
# python manage.py runserver
```

Uses SQLite by default (`DATABASE_URL` in `.env`). Health: `GET http://127.0.0.1:8000/health/`

## Tests

```bash
pytest
```

## Project layout

```
apps/
  config/           # settings, urls, celery, middleware
  identity/ catalog/ ordering/ payments/ dispatch/ notifications/ ops/
docs/architecture/
k8s/ terraform/ nginx/ .github/workflows/
```
