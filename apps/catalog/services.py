from django.core.cache import cache
from django.shortcuts import get_object_or_404

from apps.catalog.models import MenuItem, Restaurant


class CatalogService:
    """Public interface for other modules — no cross-app model imports elsewhere."""

    CACHE_TTL = 60

    @staticmethod
    def list_restaurants(*, active_only=True):
        qs = Restaurant.objects.all()
        if active_only:
            qs = qs.filter(is_active=True)
        return qs.order_by("name")

    @staticmethod
    def get_restaurant(restaurant_id: int) -> Restaurant:
        return get_object_or_404(Restaurant, pk=restaurant_id)

    @staticmethod
    def get_menu(restaurant_id: int, *, available_only=True):
        cache_key = f"menu:{restaurant_id}:{available_only}"
        cached = cache.get(cache_key)
        if cached is not None:
            return cached
        qs = MenuItem.objects.filter(restaurant_id=restaurant_id)
        if available_only:
            qs = qs.filter(is_available=True)
        items = list(qs.order_by("name"))
        cache.set(cache_key, items, CatalogService.CACHE_TTL)
        return items

    @staticmethod
    def invalidate_menu_cache(restaurant_id: int):
        cache.delete(f"menu:{restaurant_id}:True")
        cache.delete(f"menu:{restaurant_id}:False")

    @staticmethod
    def get_items_by_ids(item_ids: list[int]) -> dict[int, MenuItem]:
        items = MenuItem.objects.filter(id__in=item_ids, is_available=True).select_related(
            "restaurant"
        )
        return {item.id: item for item in items}
