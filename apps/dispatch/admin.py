from django.contrib import admin

from apps.dispatch.models import DeliveryAssignment, DriverProfile


@admin.register(DriverProfile)
class DriverProfileAdmin(admin.ModelAdmin):
    list_display = ("user_id", "is_available", "latitude", "longitude", "updated_at")


@admin.register(DeliveryAssignment)
class DeliveryAssignmentAdmin(admin.ModelAdmin):
    list_display = ("id", "order_id", "driver_id", "status", "created_at")
