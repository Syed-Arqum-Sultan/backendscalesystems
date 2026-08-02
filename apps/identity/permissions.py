from rest_framework.permissions import BasePermission

from apps.identity.models import Role


class IsRole(BasePermission):
    allowed_roles: tuple[str, ...] = ()

    def has_permission(self, request, view):
        user = request.user
        if not user or not user.is_authenticated:
            return False
        if user.is_superuser or user.role == Role.ADMIN:
            return True
        return user.role in self.allowed_roles


class IsCustomer(IsRole):
    allowed_roles = (Role.CUSTOMER,)


class IsRestaurant(IsRole):
    allowed_roles = (Role.RESTAURANT,)


class IsDriver(IsRole):
    allowed_roles = (Role.DRIVER,)


class IsAdmin(IsRole):
    allowed_roles = (Role.ADMIN,)
