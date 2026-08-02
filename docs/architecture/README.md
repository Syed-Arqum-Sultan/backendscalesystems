# ScaleEats Architecture

Living design notes for the ScaleEats food delivery backend.

## Documents

| Doc | Purpose |
|-----|---------|
| [00-overview.md](00-overview.md) | Domain choice, principles, high-level system |
| [01-bounded-contexts.md](01-bounded-contexts.md) | Module boundaries and communication rules |
| [02-data-and-consistency.md](02-data-and-consistency.md) | Order FSM, idempotency, outbox, consistency |
| [03-api-surface.md](03-api-surface.md) | REST API contracts |
| [04-roadmap.md](04-roadmap.md) | Phased delivery and interview checkpoints |
| [05-distributed-evolution.md](05-distributed-evolution.md) | Service extraction guidance |
| [06-hardening.md](06-hardening.md) | Caching, rate limits, failure drills |

## Teaching rule

For every feature: problem, alternatives, trade-offs, failure modes, scaling limits, interview Q&A.
See [PROJECT_SPEC.md](../../PROJECT_SPEC.md).
