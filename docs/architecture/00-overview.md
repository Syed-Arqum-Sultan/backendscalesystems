# ScaleEats — Overview

## Domain choice

**Food delivery** (DoorDash / Uber Eats style) maximizes senior interview coverage:
high traffic, geo, matching, state machines, caching, queues, events, rate limits, HA,
observability — plus a payments bounded context for Stripe-style questions.

## Architecture principle: modular monolith first

One deployable Django app, one Postgres, clear Django-app bounded contexts.
Extract services later when independent scale, failure isolation, or team ownership justifies it.

### Why not microservices day one?

| Approach | Pros | Cons |
|----------|------|------|
| Modular monolith | Simple ops, ACID within DB, clear learning path | Risk of spaghetti without boundaries |
| Microservices first | Independent deploy/scale | Distributed transactions, ops tax, premature |
| Serverless | Elastic | Hides infra lessons this project targets |

### Failure scenarios (monolith)

- Single process crash takes all modules down → mitigate with multiple replicas + health checks.
- Noisy neighbor (heavy catalog reads) can starve order writes → mitigate with connection pools, caches, later extract.

### Scaling limitations

Vertical + replica scale works until write contention on hot tables (orders, driver locations).
Then: read replicas, cache menus, shard by geography, extract dispatch/notifications.

## Logical runtime

```
Clients → Nginx (TLS, rate limit) → Django/DRF → Postgres
                                 ↘ Redis (cache, locks, rate counters)
                                 ↘ RabbitMQ ← Celery workers
                                 ↘ OpenTelemetry → Prometheus/Grafana
```

## Stack

Python 3.12+, Django + DRF, PostgreSQL, Redis, Celery, RabbitMQ, Docker, Kubernetes (later),
Nginx, Prometheus, Grafana, OpenTelemetry, GitHub Actions, Terraform (later).
