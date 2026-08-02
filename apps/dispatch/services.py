from django.core.cache import cache
from django.core.exceptions import ValidationError
from django.db import IntegrityError, transaction

from apps.dispatch.models import AssignmentStatus, DeliveryAssignment, DriverProfile
from apps.ordering.models import Order, OrderStatus
from apps.ordering.services import OrderingService


class DispatchService:
    LOCK_TTL = 5

    @staticmethod
    def upsert_location(user_id: int, latitude, longitude, is_available: bool = True) -> DriverProfile:
        profile, _ = DriverProfile.objects.update_or_create(
            user_id=user_id,
            defaults={
                "latitude": latitude,
                "longitude": longitude,
                "is_available": is_available,
            },
        )
        return profile

    @staticmethod
    @transaction.atomic
    def claim_order(order_id: int, driver_id: int) -> DeliveryAssignment:
        lock_key = f"dispatch:claim:{order_id}"
        if not cache.add(lock_key, driver_id, timeout=DispatchService.LOCK_TTL):
            raise ValidationError("Order claim in progress")

        try:
            order = Order.objects.select_for_update().get(pk=order_id)
            if order.status != OrderStatus.READY:
                raise ValidationError("Order is not ready for assignment")

            existing = DeliveryAssignment.objects.filter(
                order_id=order_id, status=AssignmentStatus.ACTIVE
            ).first()
            if existing:
                raise ValidationError("Order already assigned")

            assignment = DeliveryAssignment.objects.create(
                order_id=order_id,
                driver_id=driver_id,
                status=AssignmentStatus.ACTIVE,
            )
            OrderingService.transition(order_id, OrderStatus.ASSIGNED)
            DriverProfile.objects.filter(user_id=driver_id).update(is_available=False)
            return assignment
        except IntegrityError as exc:
            raise ValidationError("Order already assigned") from exc
        finally:
            cache.delete(lock_key)

    @staticmethod
    @transaction.atomic
    def complete_delivery(order_id: int, driver_id: int) -> DeliveryAssignment:
        assignment = DeliveryAssignment.objects.select_for_update().get(
            order_id=order_id, driver_id=driver_id, status=AssignmentStatus.ACTIVE
        )
        order = Order.objects.get(pk=order_id)
        if order.status == OrderStatus.ASSIGNED:
            OrderingService.transition(order_id, OrderStatus.PICKED_UP)
        OrderingService.transition(order_id, OrderStatus.DELIVERED)
        assignment.status = AssignmentStatus.COMPLETED
        assignment.save(update_fields=["status", "updated_at"])
        DriverProfile.objects.filter(user_id=driver_id).update(is_available=True)
        return assignment
