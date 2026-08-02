import logging

from apps.notifications.models import NotificationLog

logger = logging.getLogger(__name__)


class NotificationAdapter:
    """At-least-once delivery with dedupe by event_id."""

    @staticmethod
    def send(*, event_id: str, recipient: str, channel: str, payload: dict) -> bool:
        if NotificationLog.objects.filter(event_id=event_id).exists():
            return False
        NotificationLog.objects.create(
            event_id=event_id,
            channel=channel,
            recipient=recipient,
            payload=payload,
        )
        logger.info(
            "notification_sent",
            extra={"event_id": event_id, "channel": channel, "recipient": recipient},
        )
        return True
