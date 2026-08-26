from .base import Classifier


class RipenessClassifier(Classifier):
    def classify(self, class_name: str, confidence: float) -> tuple[str, float]:
        return class_name.strip().lower(), max(0.0, min(1.0, confidence))
