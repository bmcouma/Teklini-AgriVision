from dataclasses import dataclass
from pathlib import Path
from typing import Protocol


@dataclass(frozen=True)
class DetectionResult:
    class_name: str
    confidence: float
    bbox: list[float]
    track_id: int | None = None
    frame_index: int = 0


class Detector(Protocol):
    version: str

    def detect(self, source: str | Path, confidence: float) -> list[DetectionResult]: ...


class Classifier(Protocol):
    def classify(self, class_name: str, confidence: float) -> tuple[str, float]: ...


class Tracker(Protocol):
    def aggregate(self, detections: list[DetectionResult]) -> list[DetectionResult]: ...
