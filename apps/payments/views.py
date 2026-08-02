import json

from rest_framework import permissions, status
from rest_framework.response import Response
from rest_framework.views import APIView

from apps.payments.services import PaymentService


class PaymentWebhookView(APIView):
    permission_classes = [permissions.AllowAny]
    authentication_classes = []

    def post(self, request):
        raw = request.body
        signature = request.headers.get("X-Payment-Signature", "")
        if not PaymentService.verify_signature(raw, signature):
            return Response(
                {"error": {"code": "invalid_signature", "message": "Bad signature"}},
                status=status.HTTP_401_UNAUTHORIZED,
            )
        try:
            payload = json.loads(raw.decode() or "{}")
        except json.JSONDecodeError:
            return Response(
                {"error": {"code": "invalid_json", "message": "Invalid JSON"}},
                status=status.HTTP_400_BAD_REQUEST,
            )
        result = PaymentService.handle_webhook(
            provider_event_id=payload.get("id", ""),
            event_type=payload.get("type", ""),
            payload=payload.get("data", {}),
        )
        return Response(result)
