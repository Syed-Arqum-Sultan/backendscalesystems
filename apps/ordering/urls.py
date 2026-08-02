from django.urls import path

from apps.ordering.views import (
    CartView,
    OrderCancelView,
    OrderCreateView,
    OrderDetailView,
    RestaurantOrderTransitionView,
)

urlpatterns = [
    path("carts/me", CartView.as_view(), name="cart-me"),
    path("orders", OrderCreateView.as_view(), name="order-create"),
    path("orders/<int:pk>", OrderDetailView.as_view(), name="order-detail"),
    path("orders/<int:pk>/cancel", OrderCancelView.as_view(), name="order-cancel"),
    path(
        "orders/<int:pk>/restaurant-status",
        RestaurantOrderTransitionView.as_view(),
        name="order-restaurant-status",
    ),
]
