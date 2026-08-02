from django.db import models


class NotificationLog(models.Model):
    event_id = models.CharField(max_length=64, unique=True)
    channel = models.CharField(max_length=32, default="log")
    recipient = models.CharField(max_length=255)
    payload = models.JSONField()
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        db_table = "notifications_notification_log"
