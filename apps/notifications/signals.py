from django.db.models.signals import post_save
from django.dispatch import receiver

from apps.ordering.models import OutboxEvent


@receiver(post_save, sender=OutboxEvent)
def enqueue_outbox_on_create(sender, instance: OutboxEvent, created, **kwargs):
    if created and not instance.published:
        from apps.notifications.tasks import deliver_notification

        deliver_notification.delay(instance.id)
