from prometheus_client import CONTENT_TYPE_LATEST, Counter, generate_latest
from django.http import HttpResponse
from rest_framework.decorators import api_view, permission_classes
from rest_framework.permissions import AllowAny

ORDER_TRANSITIONS = Counter(
    "scaleeats_order_transitions_total",
    "Order state transitions",
    ["from_status", "to_status"],
)


@api_view(["GET"])
@permission_classes([AllowAny])
def metrics_view(request):
    return HttpResponse(generate_latest(), content_type=CONTENT_TYPE_LATEST)
