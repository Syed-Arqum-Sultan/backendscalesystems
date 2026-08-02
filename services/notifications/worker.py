"""
Extracted notifications worker skeleton (Phase 6).

In the monolith, Celery tasks live in apps.notifications.
When extracted, this package becomes the deployable entrypoint that
consumes the same outbox/event contract over RabbitMQ.
"""

from __future__ import annotations

import json
import logging

logger = logging.getLogger("notifications_service")


def handle_event(raw: bytes) -> None:
    payload = json.loads(raw.decode())
    logger.info("handled_event type=%s id=%s", payload.get("event_type"), payload.get("event_id"))


if __name__ == "__main__":
    logging.basicConfig(level=logging.INFO)
    handle_event(b'{"event_type":"order.paid","event_id":"demo"}')
