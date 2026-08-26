from collections import Counter, defaultdict

from .base import DetectionResult


class MajorityClassTracker:
    """Stabilize ripeness labels for each object track across frames."""

    def aggregate(self, detections: list[DetectionResult]) -> list[DetectionResult]:
        histories = defaultdict(Counter)
        latest = {}
        for detection in detections:
            if detection.track_id is None:
                continue
            histories[detection.track_id][detection.class_name] += 1
            latest[detection.track_id] = detection
        return [
            DetectionResult(
                histories[track_id].most_common(1)[0][0],
                detection.confidence,
                detection.bbox,
                track_id,
                detection.frame_index,
            )
            for track_id, detection in latest.items()
        ]
