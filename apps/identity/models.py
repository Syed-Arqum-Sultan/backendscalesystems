from django.contrib.auth.models import AbstractUser
from django.db import models


class Role(models.TextChoices):
    CUSTOMER = "customer", "Customer"
    RESTAURANT = "restaurant", "Restaurant"
    DRIVER = "driver", "Driver"
    ADMIN = "admin", "Admin"


class User(AbstractUser):
    role = models.CharField(max_length=32, choices=Role.choices, default=Role.CUSTOMER)

    class Meta:
        db_table = "identity_user"

    @property
    def is_customer(self):
        return self.role == Role.CUSTOMER

    @property
    def is_restaurant_user(self):
        return self.role == Role.RESTAURANT

    @property
    def is_driver(self):
        return self.role == Role.DRIVER

    @property
    def is_platform_admin(self):
        return self.role == Role.ADMIN or self.is_superuser
