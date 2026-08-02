from rest_framework import serializers

from apps.ordering.models import Cart, CartItem, Order, OrderItem


class CartItemSerializer(serializers.ModelSerializer):
    class Meta:
        model = CartItem
        fields = ("id", "menu_item_id", "quantity", "name_snapshot", "price_cents_snapshot")


class CartSerializer(serializers.ModelSerializer):
    items = CartItemSerializer(many=True, read_only=True)

    class Meta:
        model = Cart
        fields = ("id", "customer_id", "restaurant_id", "items", "updated_at")


class AddCartItemSerializer(serializers.Serializer):
    menu_item_id = serializers.IntegerField()
    quantity = serializers.IntegerField(min_value=1, default=1)


class OrderItemSerializer(serializers.ModelSerializer):
    class Meta:
        model = OrderItem
        fields = (
            "menu_item_id",
            "name_snapshot",
            "price_cents_snapshot",
            "quantity",
            "menu_version",
        )


class OrderSerializer(serializers.ModelSerializer):
    items = OrderItemSerializer(many=True, read_only=True)

    class Meta:
        model = Order
        fields = (
            "id",
            "customer_id",
            "restaurant_id",
            "status",
            "idempotency_key",
            "total_cents",
            "items",
            "created_at",
            "updated_at",
        )
