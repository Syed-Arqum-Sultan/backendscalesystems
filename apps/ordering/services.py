from django.core.exceptions import ValidationError
from django.db import transaction

from apps.catalog.services import CatalogService
from apps.config.metrics import ORDER_TRANSITIONS
from apps.ordering.models import (
    ALLOWED_TRANSITIONS,
    Cart,
    CartItem,
    Order,
    OrderItem,
    OrderStatus,
    OutboxEvent,
)


class OrderingService:
    @staticmethod
    def get_or_create_cart(customer_id: int) -> Cart:
        cart, _ = Cart.objects.get_or_create(customer_id=customer_id)
        return cart

    @staticmethod
    def add_to_cart(customer_id: int, menu_item_id: int, quantity: int = 1) -> Cart:
        items = CatalogService.get_items_by_ids([menu_item_id])
        item = items.get(menu_item_id)
        if not item:
            raise ValidationError("Menu item unavailable")
        cart = OrderingService.get_or_create_cart(customer_id)
        if cart.restaurant_id and cart.restaurant_id != item.restaurant_id:
            raise ValidationError("Cart can only contain items from one restaurant")
        cart.restaurant_id = item.restaurant_id
        cart.save(update_fields=["restaurant_id", "updated_at"])
        cart_item, created = CartItem.objects.get_or_create(
            cart=cart,
            menu_item_id=menu_item_id,
            defaults={
                "quantity": quantity,
                "name_snapshot": item.name,
                "price_cents_snapshot": item.price_cents,
            },
        )
        if not created:
            cart_item.quantity += quantity
            cart_item.price_cents_snapshot = item.price_cents
            cart_item.name_snapshot = item.name
            cart_item.save()
        return cart

    @staticmethod
    @transaction.atomic
    def create_order_from_cart(customer_id: int, idempotency_key: str) -> Order:
        existing = Order.objects.filter(
            customer_id=customer_id, idempotency_key=idempotency_key
        ).first()
        if existing:
            return existing

        cart = OrderingService.get_or_create_cart(customer_id)
        cart_items = list(cart.items.all())
        if not cart_items or not cart.restaurant_id:
            raise ValidationError("Cart is empty")

        total = sum(ci.price_cents_snapshot * ci.quantity for ci in cart_items)
        order = Order.objects.create(
            customer_id=customer_id,
            restaurant_id=cart.restaurant_id,
            status=OrderStatus.PAYMENT_PENDING,
            idempotency_key=idempotency_key,
            total_cents=total,
        )
        OrderItem.objects.bulk_create(
            [
                OrderItem(
                    order=order,
                    menu_item_id=ci.menu_item_id,
                    name_snapshot=ci.name_snapshot,
                    price_cents_snapshot=ci.price_cents_snapshot,
                    quantity=ci.quantity,
                )
                for ci in cart_items
            ]
        )
        OutboxEvent.objects.create(
            event_type="order.payment_pending",
            aggregate_type="order",
            aggregate_id=str(order.id),
            payload={"order_id": order.id, "customer_id": customer_id, "total_cents": total},
        )
        cart.items.all().delete()
        cart.restaurant_id = None
        cart.save(update_fields=["restaurant_id", "updated_at"])

        # Lazy import to avoid circular module coupling at import time
        from apps.payments.services import PaymentService

        PaymentService.create_intent(order_id=order.id, amount_cents=total, customer_id=customer_id)
        return order

    @staticmethod
    @transaction.atomic
    def transition(order_id: int, to_status: str) -> Order:
        order = Order.objects.select_for_update().get(pk=order_id)
        allowed = ALLOWED_TRANSITIONS.get(order.status, set())
        if to_status not in allowed:
            raise ValidationError(f"Cannot transition {order.status} → {to_status}")
        from_status = order.status
        order.status = to_status
        order.save(update_fields=["status", "updated_at"])
        ORDER_TRANSITIONS.labels(from_status=from_status, to_status=to_status).inc()
        OutboxEvent.objects.create(
            event_type=f"order.{to_status}",
            aggregate_type="order",
            aggregate_id=str(order.id),
            payload={"order_id": order.id, "status": to_status, "from_status": from_status},
        )
        return order

    @staticmethod
    def mark_paid(order_id: int) -> Order:
        return OrderingService.transition(order_id, OrderStatus.PAID)

    @staticmethod
    def cancel(order_id: int, customer_id: int | None = None) -> Order:
        order = Order.objects.get(pk=order_id)
        if customer_id is not None and order.customer_id != customer_id:
            raise ValidationError("Not your order")
        return OrderingService.transition(order_id, OrderStatus.CANCELLED)
