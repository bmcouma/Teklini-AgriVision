from django.urls import path

from .views import monitoring_analyze, monitoring_detail, monitoring_list

urlpatterns = [
    path("", monitoring_list, name="monitoring-list"),
    path("<uuid:session_id>/", monitoring_detail, name="monitoring-detail"),
    path("<uuid:session_id>/analyze/", monitoring_analyze, name="monitoring-analyze"),
]