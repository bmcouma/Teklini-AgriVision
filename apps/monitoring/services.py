from django.db import transaction

from apps.ai_engine.prediction import HarvestPredictionEngine
from apps.ai_engine.services import analyze_source

from .models import Detection, HarvestPrediction, MonitoringSession


@transaction.atomic
def process_session(session: MonitoringSession):
    session.status = MonitoringSession.Status.PROCESSING
    session.save(update_fields=["status"])
    try:
        detections, model_version = analyze_source(session.source.path, session.confidence_threshold)
        Detection.objects.bulk_create(
            [
                Detection(
                    session=session,
                    track_id=item.track_id,
                    class_name=item.class_name,
                    confidence=item.confidence,
                    bbox=item.bbox,
                    frame_index=item.frame_index,
                )
                for item in detections
            ]
        )
        engine = HarvestPredictionEngine()
        for class_name in {item.class_name for item in detections}:
            sample = max(
                (item for item in detections if item.class_name == class_name), key=lambda item: item.confidence
            )
            prediction = engine.predict(class_name, sample.confidence)
            HarvestPrediction.objects.create(
                session=session,
                category=prediction.category,
                confidence=prediction.confidence,
                factors=prediction.factors,
            )
        session.status = MonitoringSession.Status.COMPLETED
        session.model_version = model_version
        session.save(update_fields=["status", "model_version"])
    except Exception as exc:
        session.status = MonitoringSession.Status.FAILED
        session.error_message = str(exc)
        session.save(update_fields=["status", "error_message"])
        raise
    return session
