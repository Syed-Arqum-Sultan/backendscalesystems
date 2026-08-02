# Bounded Contexts

| Module | Owns | Key invariants |
|--------|------|----------------|
| `identity` | Users, roles, JWT sessions | AuthN/AuthZ only |
| `catalog` | Restaurants, menus, items | Availability/prices at browse time |
| `ordering` | Cart, Order, line items, FSM | Idempotent create; valid transitions |
| `payments` | PaymentIntent, refunds, webhook receipts | Exactly-once effect via unique provider event ids |
| `dispatch` | Drivers, location, assignment | One active assignment per order |
| `notifications` | Outbox consumers, adapters | At-least-once; dedupe by event id |
| `ops` | Admin queries, feature flags | Read-heavy; no cross-domain writes |

## Communication rules

1. **Sync (monolith):** call public service interfaces only — no cross-app model imports.
2. **Async:** transactional outbox → RabbitMQ → Celery.
3. **Never:** FK joins that blur ownership across apps.

## Interview Q

**Q:** How do you avoid a distributed monolith?
**A:** Enforce module APIs, own data per context, async for cross-context side effects, extract only when metrics/team boundaries demand it.
