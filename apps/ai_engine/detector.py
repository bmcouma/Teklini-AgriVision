from importlib import import_module
from pathlib import Path

from .base import DetectionResult


class UltralyticsDetector:
    def __init__(self, model_path: str | Path, tracker: str = "bytetrack.yaml"):
        self.model_path = str(model_path)
        self.tracker = tracker
        self._model = None
        self.version = Path(model_path).name

    def _load(self):
        if self._model is None:
            self._model = import_module("ultralytics").YOLO(self.model_path)
        return self._model

    def detect(self, source: str | Path, confidence: float) -> list[DetectionResult]:
        model = self._load()
        detections = []
        for frame_index, result in enumerate(
            model.track(
                source=str(source), conf=confidence, tracker=self.tracker, persist=True, stream=True, verbose=False
            )
        ):
            if result.boxes is None:
                continue
            ids = (
                result.boxes.id.cpu().numpy().astype(int).tolist()
                if result.boxes.id is not None
                else [None] * len(result.boxes)
            )
            for box, track_id, cls_index, score in zip(
                result.boxes.xyxy.cpu().numpy(),
                ids,
                result.boxes.cls.cpu().numpy().astype(int),
                result.boxes.conf.cpu().numpy(),
            ):
                detections.append(
                    DetectionResult(model.names[int(cls_index)], float(score), box.tolist(), track_id, frame_index)
                )
        return detections
