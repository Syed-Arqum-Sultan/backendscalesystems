# Phase 5: Scale hardening

## Caching
- Menu lists cached 60s via `CatalogService` + Django cache
- Invalidate on menu write

## Rate limiting
- App middleware: fixed window per IP (120 req/min)
- Nginx `limit_req` for edge protection

## Indexes
- Orders: `(status, created_at)`, `(restaurant_id, status)`
- Drivers: `(is_available, updated_at)`
- Unique `(customer_id, idempotency_key)`

## Failure drills
1. Kill worker mid-outbox publish → republish unpublished rows
2. Replay payment webhook with same `provider_event_id` → no double transition
3. Concurrent claim on same order → one winner via unique + Redis lock

## Load-test notes
- Target: p99 create-order < 300ms locally with LocMem/SQLite is not representative
- Use k6/Locust against Compose stack; watch Postgres locks on `ordering_order`
