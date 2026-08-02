from django.urls import path

from apps.payments.views import PaymentWebhookView

urlpatterns = [
    path("webhooks/payments", PaymentWebhookView.as_view(), name="payments-webhook"),
]
