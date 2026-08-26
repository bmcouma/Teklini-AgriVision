from rest_framework import viewsets
from rest_framework.decorators import action
from rest_framework.response import Response
from rest_framework.views import APIView

from apps.analytics.services import build_analytics_payload
from apps.farms.models import CropBatch, CropType, Farm, Field
from apps.monitoring.models import MonitoringSession
from apps.monitoring.services import process_session

from .permissions import RolePermission
from .serializers import (
    CropBatchSerializer,
    CropTypeSerializer,
    FarmSerializer,
    FieldSerializer,
    MonitoringSessionSerializer,
)


class OwnedQuerysetMixin:
    def get_queryset(self):
        return super().get_queryset().filter(**self.owner_filter)


class FarmViewSet(viewsets.ModelViewSet):
    serializer_class = FarmSerializer
    owner_filter = {"owner": None}

    def get_queryset(self):
        return Farm.objects.filter(owner=self.request.user)


class FieldViewSet(viewsets.ModelViewSet):
    serializer_class = FieldSerializer

    def get_queryset(self):
        return Field.objects.filter(farm__owner=self.request.user)


class CropTypeViewSet(viewsets.ModelViewSet):
    serializer_class = CropTypeSerializer
    queryset = CropType.objects.all()

    def get_permissions(self):
        if self.action in {"create", "update", "partial_update", "destroy"}:
            return [RolePermission("agronomist", "manager")]
        return super().get_permissions()


class CropBatchViewSet(viewsets.ModelViewSet):
    serializer_class = CropBatchSerializer

    def get_queryset(self):
        return CropBatch.objects.filter(field__farm__owner=self.request.user)


class MonitoringSessionViewSet(viewsets.ModelViewSet):
    serializer_class = MonitoringSessionSerializer

    def get_queryset(self):
        return MonitoringSession.objects.filter(created_by=self.request.user).select_related("crop_batch")

    @action(detail=True, methods=["post"])
    def analyze(self, request, pk=None):
        session = self.get_object()
        process_session(session)
        return Response(self.get_serializer(session).data)


class AnalyticsSummaryView(APIView):
    def get(self, request):
        days = request.query_params.get("days", 30)
        try:
            days = max(7, min(int(days), 90))
        except (TypeError, ValueError):
            days = 30
        return Response(build_analytics_payload(request.user, days=days))
