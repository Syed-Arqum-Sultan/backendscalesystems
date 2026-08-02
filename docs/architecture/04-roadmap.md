# Phased Roadmap

| Phase | Focus | Status target |
|-------|--------|---------------|
| 0 | Architecture docs | Done |
| 1 | Docker Compose + Django scaffold + CI + health | Implement |
| 2 | Identity + Catalog | Implement |
| 3 | Ordering + Payments + outbox | Implement |
| 4 | Dispatch + Notifications | Implement |
| 5 | Caching, rate limits, indexes, failure notes | Implement |
| 6 | Service extraction docs + Nginx/K8s/observability | Implement |
| 7 | Full CI/CD + Terraform skeleton | Implement |

## Interview checkpoints after full build

1. Why modular monolith before microservices
2. Order FSM + idempotency + outbox
3. Strong vs eventual consistency map
4. What breaks at 10x traffic and what you extract first
