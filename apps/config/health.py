from django.db import connection
from django.http import JsonResponse
from rest_framework.decorators import api_view, permission_classes
from rest_framework.permissions import AllowAny


@api_view(["GET"])
@permission_classes([AllowAny])
def health(request):
    return JsonResponse({"status": "ok", "service": "scaleeats"})


@api_view(["GET"])
@permission_classes([AllowAny])
def ready(request):
    try:
        connection.ensure_connection()
        return JsonResponse({"status": "ready"})
    except Exception as exc:  # noqa: BLE001
        return JsonResponse({"status": "not_ready", "error": str(exc)}, status=503)
