from django.contrib import admin

from apps.ordering.models import Order, OutboxEvent


@admin.register(Order)
class OrderAdmin(admin.ModelAdmin):
    list_display = ("id", "customer_id", "restaurant_id", "status", "total_cents", "created_at")


@admin.register(OutboxEvent)
class OutboxEventAdmin(admin.ModelAdmin):
    list_display = ("id", "event_type", "aggregate_id", "published", "created_at")
