from dataclasses import dataclass


@dataclass(frozen=True)
class Prediction:
    category: str
    confidence: float
    factors: dict


class HarvestPredictionEngine:
    def __init__(self, rules=None):
        self.rules = rules or {"fully_ripened": 0, "half_ripened": 4, "green": 10}

    def predict(
        self,
        ripeness: str,
        detection_confidence: float,
        crop_age_days: int | None = None,
        history: list[str] | None = None,
    ) -> Prediction:
        days = self.rules.get(ripeness)
        factors = {
            "ripeness": ripeness,
            "detection_confidence": detection_confidence,
            "crop_age_days": crop_age_days,
            "history": history or [],
            "rule_days": days,
        }
        if days == 0:
            category = "ready_now"
        elif days is None:
            category = "monitor"
        elif days <= 3:
            category = "within_1_3_days"
        elif days <= 7:
            category = "within_4_7_days"
        elif days <= 14:
            category = "within_7_14_days"
        else:
            category = "not_ready"
        confidence = max(0.0, min(1.0, detection_confidence * (1.0 if crop_age_days is not None else 0.8)))
        return Prediction(category, confidence, factors)
