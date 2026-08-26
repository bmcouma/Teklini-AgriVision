from pathlib import Path

from django.conf import settings

from .base import DetectionResult, Detector
from .classifier import RipenessClassifier
from .detector import UltralyticsDetector
from .model_registry import ModelRecord, ModelRegistry
from .tracker import MajorityClassTracker


def get_model_registry() -> ModelRegistry:
    model_path = Path(settings.AI_MODEL_PATH)
    return ModelRegistry(
        [
            ModelRecord(
                model_path.stem, model_path, "Self-reported Laboro Tomato provenance; see THIRD_PARTY_NOTICES.md."
            )
        ]
    )


def get_detector() -> Detector:
    return UltralyticsDetector(settings.AI_MODEL_PATH, settings.AI_TRACKER)


def analyze_source(source: str | Path, confidence: float) -> tuple[list[DetectionResult], str]:
    detector = get_detector()
    classifier = RipenessClassifier()
    normalized = [
        DetectionResult(
            *classifier.classify(item.class_name, item.confidence), item.bbox, item.track_id, item.frame_index
        )
        for item in detector.detect(source, confidence)
    ]
    return MajorityClassTracker().aggregate(normalized), detector.version


def get_vision_model() -> Detector:
    return get_detector()
