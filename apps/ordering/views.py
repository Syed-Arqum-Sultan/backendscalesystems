from django.core.exceptions import ValidationError
from rest_framework import permissions, status
from rest_framework.response import Response
from rest_framework.views import APIView

from apps.identity.permissions import IsCustomer, IsRestaurant
from apps.ordering.models import Order, OrderStatus
from apps.ordering.serializers import (
    AddCartItemSerializer,
    CartSerializer,
    OrderSerializer,
)
from apps.ordering.services import OrderingService


class CartView(APIView):
    permission_classes = [permissions.IsAuthenticated, IsCustomer]

    def get(self, request):
        cart = OrderingService.get_or_create_cart(request.user.id)
        return Response(CartSerializer(cart).data)

    def post(self, request):
        serializer = AddCartItemSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        try:
            cart = OrderingService.add_to_cart(
                request.user.id,
                serializer.validated_data["menu_item_id"],
                serializer.validated_data["quantity"],
            )
        except ValidationError as exc:
            return Response(
                {"error": {"code": "validation_error", "message": str(exc)}},
                status=status.HTTP_400_BAD_REQUEST,
            )
        return Response(CartSerializer(cart).data)


class OrderCreateView(APIView):
    permission_classes = [permissions.IsAuthenticated, IsCustomer]

    def post(self, request):
        key = request.headers.get("Idempotency-Key")
        if not key:
            return Response(
                {"error": {"code": "missing_idempotency_key", "message": "Idempotency-Key required"}},
                status=status.HTTP_400_BAD_REQUEST,
            )
        try:
            order = OrderingService.create_order_from_cart(request.user.id, key)
        except ValidationError as exc:
            return Response(
                {"error": {"code": "validation_error", "message": str(exc)}},
                status=status.HTTP_400_BAD_REQUEST,
            )
        return Response(OrderSerializer(order).data, status=status.HTTP_201_CREATED)


class OrderDetailView(APIView):
    permission_classes = [permissions.IsAuthenticated]

    def get(self, request, pk):
        try:
            order = Order.objects.prefetch_related("items").get(pk=pk)
        except Order.DoesNotExist:
            return Response(status=status.HTTP_404_NOT_FOUND)
        user = request.user
        if not (
            user.is_platform_admin
            or order.customer_id == user.id
            or user.is_restaurant_user
            or user.is_driver
        ):
            return Response(status=status.HTTP_403_FORBIDDEN)
        return Response(OrderSerializer(order).data)


class OrderCancelView(APIView):
    permission_classes = [permissions.IsAuthenticated, IsCustomer]

    def post(self, request, pk):
        try:
            order = OrderingService.cancel(pk, customer_id=request.user.id)
        except Order.DoesNotExist:
            return Response(status=status.HTTP_404_NOT_FOUND)
        except ValidationError as exc:
            return Response(
                {"error": {"code": "validation_error", "message": str(exc)}},
                status=status.HTTP_400_BAD_REQUEST,
            )
        return Response(OrderSerializer(order).data)


class RestaurantOrderTransitionView(APIView):
    permission_classes = [permissions.IsAuthenticated, IsRestaurant]

    def post(self, request, pk):
        to_status = request.data.get("status")
        allowed = {
            OrderStatus.ACCEPTED,
            OrderStatus.PREPARING,
            OrderStatus.READY,
        }
        if to_status not in allowed:
            return Response(
                {"error": {"code": "invalid_status", "message": "Invalid restaurant transition"}},
                status=status.HTTP_400_BAD_REQUEST,
            )
        try:
            order = OrderingService.transition(pk, to_status)
        except Order.DoesNotExist:
            return Response(status=status.HTTP_404_NOT_FOUND)
        except ValidationError as exc:
            return Response(
                {"error": {"code": "validation_error", "message": str(exc)}},
                status=status.HTTP_400_BAD_REQUEST,
            )
        return Response(OrderSerializer(order).data)
