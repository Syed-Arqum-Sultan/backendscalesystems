from celery import shared_task

from apps.notifications.adapters import NotificationAdapter
from apps.ordering.models import OutboxEvent


@shared_task(bind=True, max_retries=3, default_retry_delay=5)
def publish_outbox_batch(self, limit: int = 100):
    events = list(
        OutboxEvent.objects.filter(published=False).order_by("created_at")[:limit]
    )
    for event in events:
        deliver_notification.delay(event.id)
        event.published = True
        event.save(update_fields=["published"])
    return {"published": len(events)}


@shared_task(bind=True, max_retries=5, default_retry_delay=2)
def deliver_notification(self, outbox_id: int):
    try:
        event = OutboxEvent.objects.get(pk=outbox_id)
    except OutboxEvent.DoesNotExist:
        return {"status": "missing"}

    recipient = str(event.payload.get("customer_id") or event.payload.get("order_id") or "ops")
    NotificationAdapter.send(
        event_id=f"outbox:{event.id}",
        recipient=recipient,
        channel="log",
        payload={"event_type": event.event_type, **event.payload},
    )
    if not event.published:
        event.published = True
        event.save(update_fields=["published"])
    return {"status": "ok", "outbox_id": outbox_id}
