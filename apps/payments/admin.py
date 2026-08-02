from django.contrib import admin

from apps.payments.models import PaymentIntent, WebhookEvent


@admin.register(PaymentIntent)
class PaymentIntentAdmin(admin.ModelAdmin):
    list_display = ("id", "order_id", "amount_cents", "status", "provider_intent_id")


@admin.register(WebhookEvent)
class WebhookEventAdmin(admin.ModelAdmin):
    list_display = ("id", "provider_event_id", "event_type", "processed", "created_at")
