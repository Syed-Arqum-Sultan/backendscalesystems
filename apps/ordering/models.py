from django.db import models


class OrderStatus(models.TextChoices):
    CREATED = "created", "Created"
    PAYMENT_PENDING = "payment_pending", "Payment Pending"
    PAID = "paid", "Paid"
    ACCEPTED = "accepted", "Accepted"
    PREPARING = "preparing", "Preparing"
    READY = "ready", "Ready"
    ASSIGNED = "assigned", "Assigned"
    PICKED_UP = "picked_up", "Picked Up"
    DELIVERED = "delivered", "Delivered"
    CANCELLED = "cancelled", "Cancelled"


ALLOWED_TRANSITIONS = {
    OrderStatus.CREATED: {OrderStatus.PAYMENT_PENDING, OrderStatus.CANCELLED},
    OrderStatus.PAYMENT_PENDING: {OrderStatus.PAID, OrderStatus.CANCELLED},
    OrderStatus.PAID: {OrderStatus.ACCEPTED, OrderStatus.CANCELLED},
    OrderStatus.ACCEPTED: {OrderStatus.PREPARING, OrderStatus.CANCELLED},
    OrderStatus.PREPARING: {OrderStatus.READY, OrderStatus.CANCELLED},
    OrderStatus.READY: {OrderStatus.ASSIGNED, OrderStatus.CANCELLED},
    OrderStatus.ASSIGNED: {OrderStatus.PICKED_UP, OrderStatus.CANCELLED},
    OrderStatus.PICKED_UP: {OrderStatus.DELIVERED},
    OrderStatus.DELIVERED: set(),
    OrderStatus.CANCELLED: set(),
}


class Cart(models.Model):
    customer_id = models.IntegerField(unique=True, db_index=True)
    restaurant_id = models.IntegerField(null=True, blank=True)
    updated_at = models.DateTimeField(auto_now=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        db_table = "ordering_cart"


class CartItem(models.Model):
    cart = models.ForeignKey(Cart, on_delete=models.CASCADE, related_name="items")
    menu_item_id = models.IntegerField()
    quantity = models.PositiveIntegerField(default=1)
    name_snapshot = models.CharField(max_length=200)
    price_cents_snapshot = models.PositiveIntegerField()

    class Meta:
        db_table = "ordering_cart_item"
        unique_together = ("cart", "menu_item_id")


class Order(models.Model):
    customer_id = models.IntegerField(db_index=True)
    restaurant_id = models.IntegerField(db_index=True)
    status = models.CharField(max_length=32, choices=OrderStatus.choices, default=OrderStatus.CREATED)
    idempotency_key = models.CharField(max_length=128)
    total_cents = models.PositiveIntegerField(default=0)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        db_table = "ordering_order"
        constraints = [
            models.UniqueConstraint(
                fields=["customer_id", "idempotency_key"],
                name="uniq_order_customer_idempotency",
            )
        ]
        indexes = [
            models.Index(fields=["status", "created_at"]),
            models.Index(fields=["restaurant_id", "status"]),
        ]


class OrderItem(models.Model):
    order = models.ForeignKey(Order, on_delete=models.CASCADE, related_name="items")
    menu_item_id = models.IntegerField()
    name_snapshot = models.CharField(max_length=200)
    price_cents_snapshot = models.PositiveIntegerField()
    quantity = models.PositiveIntegerField()
    menu_version = models.PositiveIntegerField(default=1)

    class Meta:
        db_table = "ordering_order_item"


class OutboxEvent(models.Model):
    """Transactional outbox — written in same TX as domain changes."""

    event_type = models.CharField(max_length=128)
    aggregate_type = models.CharField(max_length=64)
    aggregate_id = models.CharField(max_length=64)
    payload = models.JSONField()
    published = models.BooleanField(default=False)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        db_table = "ordering_outbox_event"
        indexes = [
            models.Index(fields=["published", "created_at"]),
        ]
