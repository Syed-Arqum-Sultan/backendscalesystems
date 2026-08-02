# ScaleEats — Production-grade food delivery backend (learning project)

Modular monolith (Django + DRF) evolving toward distributed architecture.
See [docs/architecture/](docs/architecture/) and [PROJECT_SPEC.md](PROJECT_SPEC.md).

## Quick start (local, no Docker)

```bash
py -3.12 -m venv .venv
.\.venv\Scripts\activate          # Windows
pip install -r requirements.txt
copy .env.example .env
python manage.py migrate
python manage.py createsuperuser  # optional
python manage.py runserver
```

Health: `GET http://127.0.0.1:8000/health/`

## Docker Compose

```bash
docker compose up --build
```

Services: API, Postgres, Redis, RabbitMQ, Celery worker, Celery beat, Nginx (profile `full`).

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
