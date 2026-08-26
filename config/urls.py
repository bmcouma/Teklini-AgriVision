from django.contrib import admin
from django.urls import include, path

urlpatterns = [
    path("admin/", admin.site.urls),
    path("api/", include("apps.api.urls")),
    path("reports/", include("apps.reports.urls")),
    path("farms/", include("apps.farms.urls")),
    path("monitoring/", include("apps.monitoring.urls")),
    path("", include("apps.analytics.urls")),
    path("accounts/", include("apps.accounts.urls")),
]
