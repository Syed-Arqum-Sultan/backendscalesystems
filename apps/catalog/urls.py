from django.urls import path

from apps.catalog.views import MenuItemDetailView, MenuListCreateView, RestaurantDetailView, RestaurantListCreateView

urlpatterns = [
    path("restaurants", RestaurantListCreateView.as_view(), name="restaurant-list"),
    path("restaurants/<int:pk>", RestaurantDetailView.as_view(), name="restaurant-detail"),
    path("restaurants/<int:restaurant_id>/menu", MenuListCreateView.as_view(), name="menu-list"),
    path("menu-items/<int:pk>", MenuItemDetailView.as_view(), name="menu-item-detail"),
]
