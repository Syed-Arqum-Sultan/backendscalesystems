import hashlib
import hmac
import uuid

from django.conf import settings
from django.db import transaction

from apps.payments.models import PaymentIntent, PaymentStatus, WebhookEvent


class MockPaymentProvider:
    """Stripe-like adapter (sandbox). Swap for real Stripe client later."""

    @staticmethod
    def create_intent(amount_cents: int, metadata: dict) -> str:
        return f"pi_mock_{uuid.uuid4().hex}"


class PaymentService:
    @staticmethod
    def create_intent(*, order_id: int, amount_cents: int, customer_id: int) -> PaymentIntent:
        existing = PaymentIntent.objects.filter(order_id=order_id).first()
        if existing:
            return existing
        provider_id = MockPaymentProvider.create_intent(
            amount_cents, {"order_id": order_id, "customer_id": customer_id}
        )
        return PaymentIntent.objects.create(
            order_id=order_id,
            customer_id=customer_id,
            amount_cents=amount_cents,
            provider_intent_id=provider_id,
        )

    @staticmethod
    def verify_signature(raw_body: bytes, signature: str) -> bool:
        expected = hmac.new(
            settings.PAYMENT_WEBHOOK_SECRET.encode(),
            raw_body,
            hashlib.sha256,
        ).hexdigest()
        return hmac.compare_digest(expected, signature or "")

    @staticmethod
    @transaction.atomic
    def handle_webhook(*, provider_event_id: str, event_type: str, payload: dict) -> dict:
        existing = WebhookEvent.objects.filter(provider_event_id=provider_event_id).first()
        if existing:
            return {"status": "duplicate", "processed": existing.processed}

        event = WebhookEvent.objects.create(
            provider_event_id=provider_event_id,
            event_type=event_type,
            payload=payload,
        )

        intent_id = payload.get("provider_intent_id")
        intent = PaymentIntent.objects.select_for_update().filter(
            provider_intent_id=intent_id
        ).first()
        if not intent:
            event.processed = True
            event.save(update_fields=["processed"])
            return {"status": "ignored", "reason": "unknown_intent"}

        if event_type == "payment_intent.succeeded":
            intent.status = PaymentStatus.SUCCEEDED
            intent.save(update_fields=["status", "updated_at"])
            from apps.ordering.services import OrderingService

            OrderingService.mark_paid(intent.order_id)
        elif event_type == "payment_intent.failed":
            intent.status = PaymentStatus.FAILED
            intent.save(update_fields=["status", "updated_at"])

        event.processed = True
        event.save(update_fields=["processed"])
        return {"status": "ok", "order_id": intent.order_id}
