from rest_framework import permissions
from rest_framework.generics import ListAPIView

from apps.identity.permissions import IsAdmin
from apps.ordering.models import Order
from apps.ordering.serializers import OrderSerializer


class AdminOrderListView(ListAPIView):
    permission_classes = [permissions.IsAuthenticated, IsAdmin]
    serializer_class = OrderSerializer
    queryset = Order.objects.all().order_by("-created_at")
