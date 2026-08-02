from django.db import models


class DriverProfile(models.Model):
    user_id = models.IntegerField(unique=True, db_index=True)
    is_available = models.BooleanField(default=True)
    latitude = models.DecimalField(max_digits=9, decimal_places=6, null=True, blank=True)
    longitude = models.DecimalField(max_digits=9, decimal_places=6, null=True, blank=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        db_table = "dispatch_driver_profile"
        indexes = [
            models.Index(fields=["is_available", "updated_at"]),
        ]


class AssignmentStatus(models.TextChoices):
    ACTIVE = "active", "Active"
    COMPLETED = "completed", "Completed"
    CANCELLED = "cancelled", "Cancelled"


class DeliveryAssignment(models.Model):
    order_id = models.IntegerField(db_index=True)
    driver_id = models.IntegerField(db_index=True)
    status = models.CharField(
        max_length=32, choices=AssignmentStatus.choices, default=AssignmentStatus.ACTIVE
    )
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        db_table = "dispatch_delivery_assignment"
        constraints = [
            models.UniqueConstraint(
                fields=["order_id"],
                condition=models.Q(status="active"),
                name="uniq_active_assignment_per_order",
            )
        ]
