from rest_framework import serializers

from apps.farms.models import CropBatch, CropType, Farm, Field
from apps.monitoring.models import Detection, HarvestPrediction, MonitoringSession


class FarmSerializer(serializers.ModelSerializer):
    class Meta:
        model = Farm
        fields = ["id", "name", "location", "created_at"]
        read_only_fields = ["id", "created_at"]

    def create(self, validated_data):
        return Farm.objects.create(owner=self.context["request"].user, **validated_data)


class FieldSerializer(serializers.ModelSerializer):
    class Meta:
        model = Field
        fields = ["id", "farm", "name", "area_hectares", "is_active"]
        read_only_fields = ["id"]

    def validate_farm(self, farm):
        if farm.owner_id != self.context["request"].user.id:
            raise serializers.ValidationError("You do not own this farm.")
        return farm


class CropTypeSerializer(serializers.ModelSerializer):
    class Meta:
        model = CropType
        fields = ["id", "name", "variety"]


class CropBatchSerializer(serializers.ModelSerializer):
    class Meta:
        model = CropBatch
        fields = ["id", "field", "crop_type", "name", "planting_date", "expected_harvest_date", "is_active"]
        read_only_fields = ["id"]

    def validate_field(self, field):
        if field.farm.owner_id != self.context["request"].user.id:
            raise serializers.ValidationError("You do not own this field.")
        return field


class DetectionSerializer(serializers.ModelSerializer):
    class Meta:
        model = Detection
        fields = ["id", "track_id", "class_name", "confidence", "frame_index", "bbox", "observed_at"]


class HarvestPredictionSerializer(serializers.ModelSerializer):
    class Meta:
        model = HarvestPrediction
        fields = ["id", "category", "confidence", "factors", "created_at"]


class MonitoringSessionSerializer(serializers.ModelSerializer):
    detections = DetectionSerializer(many=True, read_only=True)
    predictions = HarvestPredictionSerializer(many=True, read_only=True)

    class Meta:
        model = MonitoringSession
        fields = [
            "id",
            "crop_batch",
            "source",
            "annotated_result",
            "status",
            "error_message",
            "confidence_threshold",
            "model_version",
            "created_at",
            "completed_at",
            "detections",
            "predictions",
        ]
        read_only_fields = [
            "id",
            "annotated_result",
            "status",
            "error_message",
            "model_version",
            "created_at",
            "completed_at",
            "detections",
            "predictions",
        ]

    def create(self, validated_data):
        return MonitoringSession.objects.create(created_by=self.context["request"].user, **validated_data)

    def validate_crop_batch(self, crop_batch):
        if crop_batch.field.farm.owner_id != self.context["request"].user.id:
            raise serializers.ValidationError("You do not own this crop batch.")
        return crop_batch
