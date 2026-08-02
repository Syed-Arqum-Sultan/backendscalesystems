from rest_framework import serializers

from apps.catalog.models import MenuItem, Restaurant


class RestaurantSerializer(serializers.ModelSerializer):
    class Meta:
        model = Restaurant
        fields = (
            "id",
            "owner_id",
            "name",
            "description",
            "is_active",
            "latitude",
            "longitude",
            "created_at",
        )
        read_only_fields = ("id", "owner_id", "created_at")


class MenuItemSerializer(serializers.ModelSerializer):
    class Meta:
        model = MenuItem
        fields = (
            "id",
            "restaurant",
            "name",
            "description",
            "price_cents",
            "is_available",
            "version",
            "updated_at",
        )
        read_only_fields = ("id", "version", "updated_at")
