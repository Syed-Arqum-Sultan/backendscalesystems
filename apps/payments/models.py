from django.db import models


class PaymentStatus(models.TextChoices):
    REQUIRES_PAYMENT = "requires_payment", "Requires Payment"
    SUCCEEDED = "succeeded", "Succeeded"
    FAILED = "failed", "Failed"
    REFUNDED = "refunded", "Refunded"


class PaymentIntent(models.Model):
    order_id = models.IntegerField(unique=True, db_index=True)
    customer_id = models.IntegerField(db_index=True)
    amount_cents = models.PositiveIntegerField()
    status = models.CharField(
        max_length=32, choices=PaymentStatus.choices, default=PaymentStatus.REQUIRES_PAYMENT
    )
    provider_intent_id = models.CharField(max_length=128, unique=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        db_table = "payments_payment_intent"


class WebhookEvent(models.Model):
    provider_event_id = models.CharField(max_length=128, unique=True)
    event_type = models.CharField(max_length=64)
    payload = models.JSONField()
    processed = models.BooleanField(default=False)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        db_table = "payments_webhook_event"
