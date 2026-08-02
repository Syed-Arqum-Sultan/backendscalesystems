from django.core.exceptions import ValidationError
from rest_framework import permissions, status
from rest_framework.response import Response
from rest_framework.serializers import BooleanField, DecimalField, Serializer
from rest_framework.views import APIView

from apps.dispatch.services import DispatchService
from apps.identity.permissions import IsDriver


class LocationSerializer(Serializer):
    latitude = DecimalField(max_digits=9, decimal_places=6)
    longitude = DecimalField(max_digits=9, decimal_places=6)
    is_available = BooleanField(required=False, default=True)


class DriverLocationView(APIView):
    permission_classes = [permissions.IsAuthenticated, IsDriver]

    def post(self, request):
        serializer = LocationSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        profile = DispatchService.upsert_location(
            request.user.id,
            serializer.validated_data["latitude"],
            serializer.validated_data["longitude"],
            serializer.validated_data.get("is_available", True),
        )
        return Response(
            {
                "user_id": profile.user_id,
                "latitude": profile.latitude,
                "longitude": profile.longitude,
                "is_available": profile.is_available,
            }
        )


class ClaimDeliveryView(APIView):
    permission_classes = [permissions.IsAuthenticated, IsDriver]

    def post(self, request, order_id):
        try:
            assignment = DispatchService.claim_order(order_id, request.user.id)
        except ValidationError as exc:
            return Response(
                {"error": {"code": "validation_error", "message": str(exc)}},
                status=status.HTTP_400_BAD_REQUEST,
            )
        return Response(
            {
                "id": assignment.id,
                "order_id": assignment.order_id,
                "driver_id": assignment.driver_id,
                "status": assignment.status,
            },
            status=status.HTTP_201_CREATED,
        )


class CompleteDeliveryView(APIView):
    permission_classes = [permissions.IsAuthenticated, IsDriver]

    def post(self, request, order_id):
        try:
            assignment = DispatchService.complete_delivery(order_id, request.user.id)
        except Exception as exc:  # noqa: BLE001
            return Response(
                {"error": {"code": "validation_error", "message": str(exc)}},
                status=status.HTTP_400_BAD_REQUEST,
            )
        return Response(
            {
                "id": assignment.id,
                "order_id": assignment.order_id,
                "status": assignment.status,
            }
        )
