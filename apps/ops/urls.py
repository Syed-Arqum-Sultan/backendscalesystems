from django.urls import path

from apps.ops.views import AdminOrderListView

urlpatterns = [
    path("admin/orders", AdminOrderListView.as_view(), name="admin-orders"),
]
