import uuid

from django.conf import settings
from django.db import models

from apps.farms.models import CropBatch


class MonitoringSession(models.Model):
    class Status(models.TextChoices):
        QUEUED = "queued", "Queued"
        PROCESSING = "processing", "Processing"
        COMPLETED = "completed", "Completed"
        FAILED = "failed", "Failed"

    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    crop_batch = models.ForeignKey(CropBatch, on_delete=models.CASCADE, related_name="monitoring_sessions")
    created_by = models.ForeignKey(
        settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="monitoring_sessions"
    )
    source = models.FileField(upload_to="monitoring/sources/%Y/%m/")
    annotated_result = models.FileField(upload_to="monitoring/results/%Y/%m/", blank=True)
    status = models.CharField(max_length=20, choices=Status.choices, default=Status.QUEUED)
    error_message = models.TextField(blank=True)
    confidence_threshold = models.FloatField(default=0.25)
    model_version = models.CharField(max_length=120, default="unregistered")
    created_at = models.DateTimeField(auto_now_add=True)
    completed_at = models.DateTimeField(null=True, blank=True)

    def __str__(self):
        return f"{self.crop_batch} / {self.created_at:%Y-%m-%d %H:%M}"


class Detection(models.Model):
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    session = models.ForeignKey(MonitoringSession, on_delete=models.CASCADE, related_name="detections")
    track_id = models.PositiveIntegerField(null=True, blank=True)
    class_name = models.CharField(max_length=80)
    confidence = models.FloatField()
    frame_index = models.PositiveIntegerField(default=0)
    bbox = models.JSONField(default=list)
    observed_at = models.DateTimeField(auto_now_add=True)


class HarvestPrediction(models.Model):
    class Category(models.TextChoices):
        READY = "ready_now", "Ready now"
        DAYS_1_3 = "within_1_3_days", "Harvest within 1-3 days"
        DAYS_4_7 = "within_4_7_days", "Harvest within 4-7 days"
        DAYS_7_14 = "within_7_14_days", "Harvest within 7-14 days"
        MONITOR = "monitor", "Monitor"
        NOT_READY = "not_ready", "Not ready"

    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    session = models.ForeignKey(MonitoringSession, on_delete=models.CASCADE, related_name="predictions")
    category = models.CharField(max_length=30, choices=Category.choices)
    confidence = models.FloatField()
    factors = models.JSONField(default=dict)
    created_at = models.DateTimeField(auto_now_add=True)
