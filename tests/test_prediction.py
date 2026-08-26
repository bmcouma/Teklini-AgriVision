from apps.ai_engine.prediction import HarvestPredictionEngine


def test_prediction_uses_configured_rules_and_factors():
    result = HarvestPredictionEngine({"ripe": 2}).predict("ripe", 0.9, crop_age_days=80)
    assert result.category == "within_1_3_days"
    assert result.factors["crop_age_days"] == 80
    assert result.confidence == 0.9


def test_unknown_stage_is_monitor():
    result = HarvestPredictionEngine({}).predict("unknown", 0.8)
    assert result.category == "monitor"
