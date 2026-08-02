# API Surface (v1)

## Auth
- `POST /v1/auth/register`
- `POST /v1/auth/login`
- `POST /v1/auth/refresh`

## Catalog
- `GET /v1/restaurants`
- `GET /v1/restaurants/{id}`
- `GET /v1/restaurants/{id}/menu`
- `POST /v1/restaurants` (restaurant owner / admin)
- Menu item CRUD under restaurant ownership

## Ordering
- Cart endpoints under `/v1/carts`
- `POST /v1/orders` (header: `Idempotency-Key`)
- `GET /v1/orders/{id}`
- `POST /v1/orders/{id}/cancel`
- Restaurant transitions: accept / preparing / ready

## Payments
- `POST /v1/webhooks/payments` (signature verified)

## Dispatch
- `POST /v1/drivers/location`
- `POST /v1/deliveries/{order_id}/claim`
- `POST /v1/deliveries/{order_id}/complete`

## Ops
- `GET /v1/admin/orders` (cursor pagination)

## Standards

Versioned paths, cursor pagination, structured errors, RBAC scopes, rate limits at Nginx + app.
