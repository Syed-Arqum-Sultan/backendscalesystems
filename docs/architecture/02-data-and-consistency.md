# Data Design & Consistency

## Order state machine

`created → payment_pending → paid → accepted → preparing → ready → assigned → picked_up → delivered`
Cancel allowed from most pre-delivery states.

Transitions enforced in domain services, not ad-hoc status patches.

## Consistency matrix

| Concern | Approach | Consistency |
|---------|----------|-------------|
| Duplicate order submit | Idempotency-Key unique per customer | Strong |
| Menu price mid-checkout | Snapshot line items on order | Strong (historical) |
| Driver double-assign | Unique constraint + Redis lock | Strong |
| Payment webhooks | Unique `provider_event_id` | Exactly-once effect |
| Notifications | Outbox + at-least-once queue | Eventual |

## Transactional outbox

Write domain row + outbox row in the same DB transaction. A publisher relays to RabbitMQ.
Survives process crash between commit and publish.

## Interview Q

**Q:** Strong vs eventual here?
**A:** Money and assignment need strong invariants; notifications and ETA can be eventual with retries/idempotency.
