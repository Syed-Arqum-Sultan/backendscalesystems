from django.urls import path

from apps.dispatch.views import ClaimDeliveryView, CompleteDeliveryView, DriverLocationView

urlpatterns = [
    path("drivers/location", DriverLocationView.as_view(), name="driver-location"),
    path("deliveries/<int:order_id>/claim", ClaimDeliveryView.as_view(), name="delivery-claim"),
    path(
        "deliveries/<int:order_id>/complete",
        CompleteDeliveryView.as_view(),
        name="delivery-complete",
    ),
]
