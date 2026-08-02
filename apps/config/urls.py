from django.contrib import admin
from django.urls import include, path
from drf_spectacular.views import SpectacularAPIView, SpectacularSwaggerView

from apps.config.health import health, ready
from apps.config.metrics import metrics_view

urlpatterns = [
    path("admin/", admin.site.urls),
    path("health/", health, name="health"),
    path("ready/", ready, name="ready"),
    path("metrics/", metrics_view, name="metrics"),
    path("api/schema/", SpectacularAPIView.as_view(), name="schema"),
    path("api/docs/", SpectacularSwaggerView.as_view(url_name="schema"), name="swagger"),
    path("v1/auth/", include("apps.identity.urls")),
    path("v1/", include("apps.catalog.urls")),
    path("v1/", include("apps.ordering.urls")),
    path("v1/", include("apps.payments.urls")),
    path("v1/", include("apps.dispatch.urls")),
    path("v1/", include("apps.ops.urls")),
]
