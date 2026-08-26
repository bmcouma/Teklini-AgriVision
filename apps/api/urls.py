from django.urls import path
from rest_framework.routers import DefaultRouter

from .views import (
    AnalyticsSummaryView,
    CropBatchViewSet,
    CropTypeViewSet,
    FarmViewSet,
    FieldViewSet,
    MonitoringSessionViewSet,
)

router = DefaultRouter()
router.register("farms", FarmViewSet, basename="farm")
router.register("fields", FieldViewSet, basename="field")
router.register("crop-types", CropTypeViewSet, basename="crop-type")
router.register("crop-batches", CropBatchViewSet, basename="crop-batch")
router.register("monitoring-sessions", MonitoringSessionViewSet, basename="monitoring-session")
urlpatterns = router.urls + [path("analytics/summary/", AnalyticsSummaryView.as_view(), name="analytics-summary")]
